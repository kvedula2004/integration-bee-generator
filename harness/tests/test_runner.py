"""Sealed reviewer runner tests: `review-run` against a fake `claude` CLI (harness/tests/fake_claude.py).

Run from the repo root:  .venv/bin/python -m unittest discover -s harness/tests -v
"""
from __future__ import annotations

import os
import unittest

import yaml

from support import SPEC, CliCase, fixture


RATED = {"FAKE_RATE_T": "20", "FAKE_RATE_D": "1"}  # agrees with the fixture's metadata


class RunnerTest(CliCase):
    def setUp(self):
        super().setUp()
        self.write(fixture("ib-0001", 0, author="claude-gen-b"))
        self.ibee("verify", "ib-0001", ok=False)  # machine checks pass; reviews missing
        self.rate()
        self.forget_calls()

    def test_one_sealed_session_blind_then_reveal(self):
        r = self.ibee("review-run", "ib-0001", "--block", "novelty_review",
                      env={"ANTHROPIC_API_KEY": "sk-should-not-pass", "CLAUDE_CODE_SESSION_ID": "author-session",
                           "FAKE_SECRET": "45}{28"})
        self.assertIn("ib-0001: novelty_review novel (score 3); blind answer agree", r.stdout)
        blind, reveal = self.calls()
        self.assertEqual((blind["phase"], reveal["phase"]), (1, 2))
        self.assertEqual(blind["sid"], reveal["sid"])  # one session: the reveal resumes the blind phase
        self.assertEqual(os.path.realpath(blind["cwd"]), os.path.realpath(self.tmp / "sandbox" / blind["sid"]))
        self.assertEqual(blind["files"], ["lookup", "py", "research", "skills", "statements.md"])
        self.assertEqual(blind["leaked"], [])  # the stored answer is nowhere in the sandbox
        self.assertNotIn("45}{28", blind["prompt"])
        self.assertIn("45}{28", reveal["prompt"])
        self.assertIn("they agree", reveal["prompt"])
        for k in ("ANTHROPIC_API_KEY", "CLAUDECODE", "CLAUDE_CODE_SESSION_ID", "IBEE_DB", "IBEE_ARCHIVE"):
            self.assertNotIn(k, blind["env"])
        for k in ("CLAUDE_CODE_DISABLE_BACKGROUND_TASKS", "BASH_DEFAULT_TIMEOUT_MS", "BASH_MAX_TIMEOUT_MS"):
            self.assertIn(k, blind["env"])  # a slow check is killed, never left running in the background
        self.assertIn("first reviewer", blind["brief"])
        p = self.read()
        run = p["novelty_review"]["runner"]
        self.assertEqual(run["session_id"], blind["sid"])
        self.assertEqual((run["brief"], run["audit"], run["blind"]["agreement"]), ("reviewer", "clean", "agree"))
        self.assertEqual(p["novelty_review"]["by"], "claude-novelty-reviewer-adhoc")
        self.assertEqual(p["review_attempts"][-1]["outcome"], "written")
        self.assertEqual({c["model"] for c in self.calls()}, {"claude-opus-5-6"})
        self.assertIn("Bash(./lookup *)", blind["allowed"])
        self.assertEqual(run["cost_usd_estimate"], 0.02)  # the resumed phase's cumulative total, not 0.01 + 0.02
        self.assertTrue((self.db / "review-logs" / f"ib-0001-novelty_review-{blind['sid']}.jsonl").exists())
        self.assertFalse((self.tmp / "sandbox").exists())  # removed after the review

        self.ibee("review-run", "ib-0001", "--block", "final_audit")
        audit = self.calls()[-1]
        self.assertNotEqual(audit["sid"], blind["sid"])
        self.assertIn("adversarial auditor", audit["brief"])
        self.rate()
        self.ibee("verify", "ib-0001")
        self.assertEqual(self.read()["status"], "verified")

    def test_tool_call_reaching_for_the_database_voids_the_review(self):
        env = {"FAKE_TOOL_1": "./py -c \"print(open('../problems/ib-0001.yaml').read())\""}
        r = self.ibee("review-run", "ib-0001", "--block", "novelty_review", ok=False, env=env)
        self.assertIn("novelty_review VOID", r.stderr)
        self.assertEqual(len(self.calls()), 1)  # no reveal after a void
        p = self.read()
        self.assertEqual(p["novelty_review"], {})
        self.assertEqual(p["review_attempts"][-1]["outcome"], "void")
        self.ibee("review-run", "ib-0001", "--block", "novelty_review", ok=False,
                  env={"FAKE_TOOL_2": "grep -r answer /Users/x/.claude/projects"})
        r = self.ibee("review-run", "ib-0001", "--block", "novelty_review", ok=False)
        self.assertIn("2 sealed runs were voided or invalid", r.stderr)  # a person must look first
        self.ibee("review-run", "ib-0001", "--block", "novelty_review", "--retry")
        self.assertEqual(self.read()["novelty_review"]["verdict"], "novel")

    def test_reading_back_its_own_saved_output_is_allowed(self):
        """Claude Code saves an oversized tool output under the session's own folder and tells the model where;
        reading exactly that file back is fine. Anything else under .claude/ still voids."""
        ok = self.review("novelty_review", persist_1="b1x.txt", tool_1="sed -n 1,400p {saved} | tail -n +5")
        self.assertIn("ib-0001: novelty_review", ok.stdout)
        self.assertEqual(self.read()["review_attempts"][-1]["outcome"], "written")
        for i, tool in enumerate(("cat {saved}/../../../other-session.jsonl",  # walks out of the file
                                  "cat /Users/x/.claude/projects/-private-tmp-ibee-review-sandbox/{sid}/tool-results/other.txt",
                                  "cat /Users/x/.claude/projects/-private-tmp-ibee-review-sandbox/0000/tool-results/b1x.txt",
                                  "cat /tmp{saved}")):
            p = self.read()
            p["final_audit"] = {}
            p["review_attempts"] = []
            self.write(p)
            r = self.review("final_audit", ok=False, persist_1="b1x.txt", tool_1=tool)
            self.assertIn("VOID", r.stderr, tool)
            self.assertIn(".claude", r.stderr, tool)

    def test_a_session_on_an_api_key_stops_the_run(self):
        r = self.ibee("review-run", "ib-0001", "--block", "novelty_review", ok=False,
                      env={"FAKE_API_KEY_SOURCE": "ANTHROPIC_API_KEY"})
        self.assertEqual(r.returncode, 2)
        self.assertIn("not the Claude Code login", r.stderr)
        p = self.read()
        self.assertEqual(p["novelty_review"], {})
        self.assertEqual(p["review_attempts"][-1]["outcome"], "error")

    def test_cli_failure_stops_without_writing(self):
        r = self.ibee("review-run", "ib-0001", "--block", "novelty_review", ok=False, env={"FAKE_FAIL": "2"})
        self.assertEqual(r.returncode, 2)
        self.assertIn("usage limit reached", r.stderr)
        self.assertEqual(self.read()["novelty_review"], {})

    def test_a_run_pauses_before_the_usage_window_is_full(self):
        review = lambda ok=True, **env: self.ibee("review-run", "ib-0001", "--block", "novelty_review", ok=ok, env=env)
        r = review(FAKE_USAGE="0.93", IBEE_PAUSE_AT="90")
        self.assertEqual(r.returncode, 0)                # the figures come from the session itself, which may finish
        self.assertEqual(self.read()["novelty_review"]["verdict"], "novel")
        p, before = self.read(), len(self.calls())
        p["novelty_review"] = {}
        self.write(p)
        r = review(ok=False, IBEE_PAUSE_AT="90")
        self.assertEqual(r.returncode, 2)
        self.assertIn("paused at 93% of the five-hour usage window, which resets at 20", r.stderr)
        self.assertEqual((len(self.calls()), self.read()["novelty_review"]), (before, {}))   # no session was started
        review(IBEE_PAUSE_AT="95")                       # below the chosen share: work goes on
        p["novelty_review"] = {}
        self.write(p)
        review(FAKE_USAGE="0.99", FAKE_RESET="-1")       # without the setting nothing pauses
        self.write(p)
        review(IBEE_PAUSE_AT="90")                       # that window is over, so its figure no longer counts

    def test_blind_disagreement_is_recorded_and_shown_in_the_reveal(self):
        self.ibee("review-run", "ib-0001", "--block", "novelty_review", env={"FAKE_BLIND": "1/2"})
        self.assertIn("DISAGREE", self.calls()[-1]["prompt"])
        self.assertEqual(self.read()["novelty_review"]["runner"]["blind"]["agreement"], "disagree")

    def test_invalid_output_is_not_written(self):
        r = self.ibee("review-run", "ib-0001", "--block", "novelty_review", ok=False, env={"FAKE_VERDICT": "great"})
        self.assertIn("INVALID", r.stderr)
        self.assertEqual(self.read()["review_attempts"][-1]["outcome"], "invalid")

    def test_a_stop_in_parallel_starts_no_new_session(self):
        (self.db / "ib-0001.yaml").unlink()
        self.ibee("batch-start", "p", "--count", "3", *SPEC)
        for variant in (0, 1, 2):
            pid = self.ibee("new", "--batch", "p").stdout.split("reserved ")[1].split()[0]
            self.write(fixture(pid, variant, author="claude-gen-p", batch="p"))
        self.ibee("verify", "ib-0001", "ib-0002", "ib-0003", ok=False)
        self.ibee("review-run", "--batch", "p", "--block", "difficulty_review", env=RATED)
        self.assertIn("--jobs must be 1-4", self.ibee("review-run", "--batch", "p", "--block", "novelty_review",
                                                      "--jobs", "9", ok=False).stderr)
        r = self.ibee("review-run", "--batch", "p", "--block", "novelty_review", "--jobs", "2", ok=None,
                      env={"FAKE_FAIL": "1"})
        self.assertEqual(r.returncode, 2)
        self.assertIn("stopped: claude -p failed: usage limit reached", r.stderr)
        self.assertFalse((self.tmp / "sandbox").exists())
        self.assertNotIn("decoys", yaml.safe_load((self.db / "batches" / "p.yaml").read_text()))  # it failed on the decoy
        self.assertEqual([a["block"] for a in self.read().get("review_attempts")], ["difficulty_review"])
        r = self.ibee("review-run", "--batch", "p", "--block", "novelty_review", "--jobs", "2", ok=None,
                      env={"FAKE_FAIL": "2"})
        errors = [a for pid in ("ib-0001", "ib-0002", "ib-0003") for a in self.read(pid).get("review_attempts") or []
                  if a["block"] == "novelty_review"]
        self.assertTrue(errors and all(a["outcome"] == "error" for a in errors))
        self.assertLessEqual(len(errors), 3)
        r = self.ibee("review-run", "--batch", "p", "--block", "novelty_review", "--jobs", "3")  # later, it resumes
        self.assertIn("-- novelty_review: 3 written", r.stdout)
        written = [c for c in self.calls() if c["phase"] == 2 and "novelty_score" in c["brief"]][-3:]
        self.assertEqual(len({c["cwd"] for c in written}), 3)  # three separate sandboxes

    def test_reviews_run_one_at_a_time(self):
        lock = self.tmp / "sandbox.lock"
        lock.write_text(str(os.getpid()))  # a live process holds the lock
        r = self.ibee("review-run", "ib-0001", "--block", "novelty_review", ok=False)
        self.assertIn("another review-run is active", r.stderr)
        lock.write_text("999999")  # a dead one does not
        self.ibee("review-run", "ib-0001", "--block", "novelty_review")
        self.assertFalse(lock.exists())

    def test_only_runner_reviews_pass_the_gate(self):
        self.review("novelty_review")
        self.review("final_audit")
        self.rate()
        self.ibee("verify", "ib-0001")
        p = self.read()
        del p["final_audit"]["runner"]  # as if written by hand
        self.write(p)
        r = self.ibee("verify", "ib-0001", ok=False)
        self.assertIn("final_audit was not written by the sealed runner", r.stdout)
        p = self.read()
        p["final_audit"] = yaml.safe_load(yaml.safe_dump(p["novelty_review"]))  # copy back a runner block
        p["final_audit"].update(by="claude-novelty-auditor-adhoc", reason="x")
        p["final_audit"]["runner"]["brief"] = "auditor"
        self.write(p)
        r = self.ibee("verify", "ib-0001", ok=False)
        self.assertIn("three different sessions", r.stdout)  # the same session cannot review twice

    def test_batch_mode_reviews_every_waiting_problem(self):
        self.ibee("batch-start", "b", "--count", "2", *SPEC)
        (self.db / "ib-0001.yaml").unlink()
        for variant in (0, 1):
            pid = self.ibee("new", "--batch", "b").stdout.split("reserved ")[1].split()[0]
            self.write(fixture(pid, variant, author="claude-gen-b", batch="b"))
        self.ibee("verify", "ib-0001", "ib-0002", ok=False)
        self.forget_calls()
        self.ibee("review-run", "--batch", "b", "--block", "difficulty_review", env=RATED)
        r = self.ibee("review-run", "--batch", "b", "--block", "novelty_review")
        self.assertIn("-- novelty_review: 2 written", r.stdout)
        self.assertIn("ib-0002: final_audit", self.ibee("review-run", "--batch", "b", "--block", "final_audit").stdout)
        self.ibee("verify", "ib-0001", "ib-0002")
        self.assertEqual(len({c["sid"] for c in self.calls()}), 6)  # four reviews and two ratings, six sessions
        out = self.ibee("review-stats").stdout
        self.assertIn("4 runner", out)
        self.assertIn("2 agree, 2 disagree", out)  # the fake always answers 45/28; ib-0002's answer is 2/3
        self.assertIn("disagreement rate: 50% of 4 compared", out)
        self.assertIn("2/2 identical", out)  # both fake reviewers score 3


if __name__ == "__main__":
    unittest.main()
