"""Gate tests for harness/ibee.py: run the real CLI against a throwaway database.

Run from the repo root:  .venv/bin/python -m unittest discover -s harness/tests -v
The private database (problems/) is never touched: IBEE_DB, IBEE_ARCHIVE and IBEE_OUT point at a
temporary directory for every test.
"""
from __future__ import annotations

import os
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
IBEE = ROOT / "harness" / "ibee.py"

FIXTURE = {
    "id": "ib-0001",
    "created": "2026-12-11",
    "status": "draft",
    "kind": "definite",
    "statement": r"\int_1^2\frac{x^3+5x}{7}\,dx",
    "answer": r"\frac{45}{28}",
    "solution": r"Integrate term by term: $\frac17\big(\frac{15}{4}+\frac{15}{2}\big)=\frac{45}{28}$.",
    "verification": {"method": "definite", "var": "x", "integrand": "(x**3 + 5*x)/7",
                     "lower": "1", "upper": "2", "answer": "45/28", "status": "unverified"},
    "meta": {"audience": "college", "difficulty": 1, "est_time_sec": 20, "techniques": ["power-rule"],
             "flavor": ["college-generic"], "format": ["practice"], "shock_factor": 1,
             "answer_form": "rational", "tags": [], "inspiration": "test fixture"},
    "novelty_note": "test fixture: a deliberately plain integral; any WARN is a shared value, not a match",
    "author": "test-author",
    "novelty_review": {}, "final_audit": {}, "feedback": [],
}


class GateTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="ibee-test-"))
        self.db = self.tmp / "db"
        (self.db / "tests").mkdir(parents=True)
        (self.tmp / "archive").mkdir()
        (self.tmp / "out").mkdir()
        self.env = {**os.environ, "IBEE_DB": str(self.db), "IBEE_ARCHIVE": str(self.tmp / "archive"),
                    "IBEE_OUT": str(self.tmp / "out")}

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    # -- helpers
    def ibee(self, *args, ok=True):
        r = subprocess.run([sys.executable, str(IBEE), *args], env=self.env, cwd=ROOT,
                           capture_output=True, text=True, timeout=300)
        if ok is not None:
            self.assertEqual(r.returncode == 0, ok, f"ibee {' '.join(args)}\n{r.stdout}\n{r.stderr}")
        return r

    def write(self, p: dict, pid="ib-0001"):
        (self.db / f"{pid}.yaml").write_text(yaml.safe_dump(p, sort_keys=False, allow_unicode=True))

    def read(self, pid="ib-0001") -> dict:
        return yaml.safe_load((self.db / f"{pid}.yaml").read_text())

    def review(self, block, by, verdict="novel", ok=True):
        return self.ibee("review-write", "ib-0001", "--block", block, "--by", by, "--verdict", verdict,
                         "--closest", "none found", "--reason", "test", "--score", "3", "--math", "test", ok=ok)

    def verified_fixture(self):
        self.write(dict(FIXTURE))
        self.review("novelty_review", "rev-a")
        self.review("final_audit", "rev-b")
        self.ibee("verify", "ib-0001")
        self.assertEqual(self.read()["status"], "verified")

    # -- tests
    def test_reviews_carry_content_hash_and_promote(self):
        self.verified_fixture()
        p = self.read()
        self.assertTrue(p["novelty_review"]["content_hash"])
        self.assertEqual(p["novelty_review"]["content_hash"], p["final_audit"]["content_hash"])

    def test_editing_statement_voids_reviews(self):
        self.verified_fixture()
        p = self.read()
        p["statement"] = r"\int_1^3\frac{x^3+5x}{7}\,dx"
        self.write(p)
        r = self.ibee("verify", "ib-0001", ok=False)
        self.assertIn("content hash mismatch", r.stdout)
        self.assertIn("verified -> draft", r.stdout)
        self.assertEqual(self.read()["status"], "draft")

    def test_editing_solution_keeps_reviews(self):
        self.verified_fixture()
        p = self.read()
        p["solution"] += " (typo fixed)"
        p["meta"]["difficulty"] = 2
        self.write(p)
        self.ibee("verify", "ib-0001")
        self.assertEqual(self.read()["status"], "verified")

    def test_final_audit_requires_novel_first_review(self):
        self.write(dict(FIXTURE))
        r = self.review("final_audit", "rev-b", ok=False)
        self.assertIn("needs a current novelty_review", r.stderr)
        self.review("novelty_review", "rev-a", verdict="duplicate")
        self.review("final_audit", "rev-b", ok=False)

    def test_feedback_cannot_skip_gates(self):
        self.write(dict(FIXTURE))
        for status, needle in (("verified", "only by `verify`"), ("used", "only by `render --mark-used`"),
                               ("approved", "only a verified problem")):
            r = self.ibee("feedback", "ib-0001", "--status", status, "--comment", "x", ok=False)
            self.assertIn(needle, r.stderr)
        self.assertEqual(self.read()["status"], "draft")
        self.assertEqual(self.read()["feedback"], [])
        self.ibee("feedback", "ib-0001", "--status", "rejected", "--comment", "bad")
        self.assertEqual(self.read()["status"], "rejected")

    def test_feedback_can_approve_verified(self):
        self.verified_fixture()
        self.ibee("feedback", "ib-0001", "--status", "approved", "--comment", "good")
        self.assertEqual(self.read()["status"], "approved")
        self.ibee("verify", "ib-0001")  # still passes: approved stays approved
        self.assertEqual(self.read()["status"], "approved")

    def test_feedback_import_is_all_or_nothing(self):
        self.verified_fixture()
        sheet = self.tmp / "out" / "sheet-feedback.yaml"
        sheet.write_text(yaml.safe_dump({"by": "user", "problems": [
            {"id": "ib-0001", "rating": 5, "status": "used"}]}))
        r = self.ibee("feedback-import", str(sheet), ok=False)
        self.assertIn("nothing imported", r.stderr)
        self.assertEqual(self.read()["feedback"], [])

    def test_render_and_test_stats_need_ready_problems(self):
        self.write(dict(FIXTURE))
        (self.db / "tests" / "t.yaml").write_text(yaml.safe_dump(
            {"title": "T", "style": "written", "problems": ["ib-0001"]}))
        r = self.ibee("render", "t", "--tex-only", ok=False)
        self.assertIn("status is 'draft'", r.stderr)
        r = self.ibee("test-stats", "t")
        self.assertIn("not ready  ib-0001", r.stdout)
        self.review("novelty_review", "rev-a")
        self.review("final_audit", "rev-b")
        self.ibee("verify", "ib-0001")
        self.ibee("render", "t", "--tex-only")
        self.assertIn("not ready  none", self.ibee("test-stats", "t").stdout)

    def test_stamp_legacy_respects_cutoff(self):
        old = {**FIXTURE, "created": "2026-12-01",
               "novelty_review": {"by": "rev-a", "verdict": "novel", "closest_known": "x", "why_different": "x",
                                  "novelty_score": 3, "math_check": "x"},
               "final_audit": {"by": "rev-b", "verdict": "novel", "closest_known": "x", "reason": "x",
                               "novelty_score": 3, "math_check": "x"}}
        self.write(old)
        newer = {**old, "id": "ib-0002", "created": "2026-12-11", "statement": r"\int_0^{\pi}\sin^3 t\,dt",
                 "answer": r"\frac43",  # distinct statement and integrand, so the novelty check passes ib-0001
                 "verification": {"method": "definite", "var": "t", "integrand": "sin(t)**3", "lower": "0",
                                  "upper": "pi", "answer": "4/3", "status": "unverified"}}
        self.write(newer, pid="ib-0002")
        self.assertIn("has no content_hash", self.ibee("lint", ok=False).stdout)
        r = self.ibee("stamp-legacy")
        self.assertIn("stamped 1 problem", r.stdout)
        self.assertIn("ib-0002: created after", r.stdout)
        p = self.read()
        self.assertTrue(p["novelty_review"]["legacy"] and p["final_audit"]["legacy"])
        self.ibee("verify", "ib-0001")
        self.assertEqual(self.read()["status"], "verified")
        self.assertNotIn("legacy", self.read("ib-0002")["novelty_review"])

    def test_save_is_atomic_and_keeps_mode(self):
        self.write(dict(FIXTURE))
        path = self.db / "ib-0001.yaml"
        path.chmod(0o640)
        self.review("novelty_review", "rev-a")
        self.assertEqual(stat.S_IMODE(path.stat().st_mode), 0o640)
        self.assertEqual([f.name for f in self.db.iterdir() if f.name.endswith(".tmp")], [])


if __name__ == "__main__":
    unittest.main()
