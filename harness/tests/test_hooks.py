"""The project hooks, fed sample events on stdin the way Claude Code does.

Run from the repo root:  .venv/bin/python -m unittest discover -s harness/tests -v
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "harness"), str(ROOT / "harness" / "hooks")]
import ibee  # noqa: E402


def fire(script: str, event: dict) -> dict:
    r = subprocess.run([sys.executable, str(ROOT / "harness" / "hooks" / script)], input=json.dumps(event), capture_output=True, text=True, timeout=60)
    assert r.returncode == 0, r.stderr
    return json.loads(r.stdout)["hookSpecificOutput"] if r.stdout.strip() else {}


def bash(command: str) -> str | None:
    return fire("guard.py", {"hook_event_name": "PreToolUse", "tool_name": "Bash", "tool_input": {"command": command}}).get("permissionDecision")


class GuardBash(unittest.TestCase):
    def test_private_files_never_enter_git(self):
        for c in ("git add -f problems/ib-0001.yaml", "git add ./bank", "cd x && git -C . add --force calibration/a", "git add -Af",
                  "git stage submission/x", "true; git add -f .", f"git add '{ROOT}/tests_out/a.pdf'"):
            self.assertEqual(bash(c), "deny", c)

    def test_ordinary_work_goes_through(self):
        for c in ("git add harness .claude", "git add -f harness/x.log", "git status", "ls problems", "cat bank/index/manifest.json",
                  "git commit -F - <<'EOF'\nNever git add -f problems/ again; render --force is refused\nEOF", "git log --grep 'git add bank/'",
                  "ibee render t", ".venv/bin/python harness/ibee.py verify ib-0001", "echo 'it is"):
            self.assertIsNone(bash(c), c)

    def test_no_forced_render_and_no_shell_writes_to_a_problem(self):
        self.assertEqual(bash(".venv/bin/python harness/ibee.py render t --force"), "deny")
        self.assertEqual(bash("echo 'status: verified' >> problems/ib-0001.yaml"), "deny")


class GuardFiles(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.file = Path(self.tmp.name) / "problems" / "ib-0001.yaml"
        self.file.parent.mkdir()
        self.p = {"id": "ib-0001", "status": "draft", "batch": "b", "statement": "x", "novelty_review": {"verdict": "duplicate"}, "final_audit": {}}
        self.file.write_text(yaml.safe_dump(self.p))

    def write(self, path=None, **change) -> str | None:
        return fire("guard.py", {"tool_name": "Write", "tool_input": {"file_path": str(path or self.file), "content": yaml.safe_dump({**self.p, **change})}}).get("permissionDecision")

    def test_review_blocks_and_provenance_belong_to_code(self):
        self.assertEqual(self.write(novelty_review={"verdict": "novel"}), "deny")
        self.assertEqual(self.write(final_audit={"verdict": "novel"}), "deny")
        self.assertEqual(self.write(status="verified"), "deny")
        self.assertEqual(self.write(idea="idea-001"), "deny")
        self.assertIsNone(self.write(novelty_review={}, statement="y"))
        self.assertIsNone(self.write(status="rejected"))

    def test_an_edit_is_judged_by_its_result(self):
        e = {"tool_name": "Edit", "tool_input": {"file_path": str(self.file), "old_string": "duplicate", "new_string": "novel"}}
        self.assertEqual(fire("guard.py", e)["permissionDecision"], "deny")

    def test_ids_are_never_picked(self):
        self.assertEqual(self.write(path=self.file.with_name("ib-0002.yaml")), "deny")
        self.assertIsNone(self.write(path=self.file.with_name("notes.md")))


class Coach(unittest.TestCase):
    def test_cards_come_with_a_creation_skill_only(self):
        ev = lambda s: {"hook_event_name": "PostToolUse", "tool_name": "Skill", "tool_input": {"skill": s}}  # noqa: E731
        self.assertIn("origin:", fire("coach.py", ev("integral-ideation"))["additionalContext"])
        self.assertEqual(fire("coach.py", ev("build-bee-test")), {})

    def test_the_session_starts_with_the_state_of_the_bank(self):
        self.assertIn("known-problem bank", fire("coach.py", {"hook_event_name": "SessionStart"})["additionalContext"])

    def test_a_broken_event_is_silent(self):
        r = subprocess.run([sys.executable, str(ROOT / "harness" / "hooks" / "coach.py")], input="nonsense", capture_output=True, text=True)
        self.assertEqual((r.returncode, r.stdout), (0, ""))

    def test_settings_run_both_scripts(self):
        hooks = json.loads((ROOT / ".claude" / "settings.json").read_text())["hooks"]
        found = {ev: " ".join(h["command"] for g in groups for h in g["hooks"]) for ev, groups in hooks.items()}
        self.assertIn("guard.py", found["PreToolUse"])
        self.assertIn("coach.py", found["PostToolUse"])
        self.assertIn("coach.py", found["SessionStart"])


class RaterSeesNoAdvice(unittest.TestCase):
    def test_originality_notes_change_neither_the_sandbox_nor_the_rubric(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            for s in ibee.RATER_SKILLS:
                (root / ".claude" / "skills" / s / "references").mkdir(parents=True)
                (root / ".claude" / "skills" / s / "SKILL.md").write_text(s)
            with mock.patch.object(ibee, "ROOT", root), mock.patch.object(ibee, "sandbox_dir", lambda: root / "box"), mock.patch.object(ibee, "wrapper"):
                before = ibee.rater_sandbox_hash()
                (root / ".claude" / "skills" / ibee.RATER_SKILLS[0] / "references" / "originality.md").write_text("advice")
                self.assertEqual(ibee.rater_sandbox_hash(), before)
                self.assertEqual(list(ibee.build_rater_sandbox("s").rglob("originality.md")), [])


if __name__ == "__main__":
    unittest.main()
