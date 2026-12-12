"""Gate tests for harness/ibee.py: run the real CLI against a throwaway database.

Run from the repo root:  .venv/bin/python -m unittest discover -s harness/tests -v
The private database (problems/) is never touched: IBEE_DB, IBEE_ARCHIVE and IBEE_OUT point at a
temporary directory for every test.
"""
from __future__ import annotations

import stat
import unittest

import yaml

from support import FIXTURE, CliCase


class GateTest(CliCase):
    def verified_fixture(self):
        self.write(dict(FIXTURE))
        self.review("novelty_review")
        self.review("final_audit")
        self.ibee("verify", "ib-0001", ok=False)  # the rating is still missing
        self.assertEqual(self.read()["status"], "draft")
        self.rate()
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
        r = self.review("final_audit", ok=False)
        self.assertIn("needs a current novelty_review", r.stderr)
        self.review("novelty_review", verdict="duplicate")
        self.review("final_audit", ok=False)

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
        self.review("novelty_review")
        self.review("final_audit")
        self.rate()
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
        self.rate()  # legacy reviews still need a rating
        self.ibee("verify", "ib-0001")
        self.assertEqual(self.read()["status"], "verified")
        self.assertNotIn("legacy", self.read("ib-0002")["novelty_review"])

    def test_save_is_atomic_and_keeps_mode(self):
        self.write(dict(FIXTURE))
        path = self.db / "ib-0001.yaml"
        path.chmod(0o640)
        self.review("novelty_review")
        self.assertEqual(stat.S_IMODE(path.stat().st_mode), 0o640)
        self.assertEqual([f.name for f in self.db.iterdir() if f.name.endswith(".tmp")], [])


if __name__ == "__main__":
    unittest.main()
