"""Workflow tests: `ibee next` drives a batch from start to finish, `test-next` drives a test, and
`next --feedback` lists the feedback work, all against a throwaway database.

Run from the repo root:  .venv/bin/python -m unittest discover -s harness/tests -v
"""
from __future__ import annotations

import json
import shutil
import unittest

import yaml

from support import CliCase, fixture


class BatchTest(CliCase):
    def next(self, batch="b1") -> dict:
        return json.loads(self.ibee("next", batch, "--json").stdout)

    def batch(self, name="b1") -> dict:
        return yaml.safe_load((self.db / "batches" / f"{name}.yaml").read_text())

    def test_batch_runs_to_finish_with_a_replacement(self):
        self.ibee("batch-start", "b1", "--count", "2", "--max-attempts", "2")
        self.ibee("batch-start", "b1", "--count", "2", ok=False)  # names are unique
        plan = self.next()
        self.assertEqual(plan["phase"], "write")
        self.assertEqual(plan["commands"], ["ibee new --batch b1"] * 2)

        self.assertIn("reserved ib-0001", self.ibee("new", "--batch", "b1").stdout)
        out = self.ibee("new", "--batch", "b1").stdout
        self.assertIn("reserved ib-0002", out)
        self.assertIn("author: claude-gen-b1", out)
        self.assertIn("no open slot", self.ibee("new", "--batch", "b1", ok=False).stderr)
        self.assertIn("id: ib-0003", self.ibee("new").stdout)  # reserved ids are never handed out twice
        self.assertEqual(self.next()["ids"], ["ib-0001", "ib-0002"])  # reserved, not yet written

        for pid, variant in (("ib-0001", 0), ("ib-0002", 1)):
            self.write(fixture(pid, variant, author="claude-gen-b1", batch="b1"))
        self.assertEqual(self.next()["phase"], "verify")
        self.ibee("verify", "ib-0001", "ib-0002", ok=False)  # exit 1: reviews still missing
        plan = self.next()
        self.assertEqual((plan["phase"], plan["ids"]), ("review-1", ["ib-0001", "ib-0002"]))
        self.assertEqual(plan["commands"], ["ibee review-run --batch b1 --block novelty_review"])

        self.review("novelty_review", pid="ib-0001")
        self.review("novelty_review", verdict="duplicate", pid="ib-0002")
        plan = self.next()
        self.assertEqual((plan["phase"], plan["ids"]), ("settle", ["ib-0002"]))
        out = self.ibee("settle", "b1").stdout
        self.assertIn("ib-0002: rejected and archived (duplicate); slot 2 reopened (1 attempt(s) left)", out)
        self.assertTrue((self.tmp / "archive" / "ib-0002.yaml").exists())
        self.assertEqual(self.batch()["rejections"][0]["by"], "claude-novelty-reviewer-b1")

        plan = self.next()
        self.assertEqual((plan["phase"], plan["commands"]), ("write", ["ibee new --batch b1"]))
        self.assertIn("reserved ib-0003", self.ibee("new", "--batch", "b1").stdout)  # plain `new` only suggests
        self.assertEqual(self.batch()["slots"], [["ib-0001"], ["ib-0002", "ib-0003"]])
        self.write(fixture("ib-0003", 2, author="claude-gen-b1", batch="b1"))
        self.ibee("verify", "ib-0003", ok=False)
        # the replacement's first review comes before anyone's second review
        self.assertEqual((self.next()["phase"], self.next()["ids"]), ("review-1", ["ib-0003"]))
        self.review("novelty_review", pid="ib-0003")
        plan = self.next()
        self.assertEqual((plan["phase"], plan["ids"]), ("review-2", ["ib-0001", "ib-0003"]))
        self.assertEqual(plan["commands"], ["ibee review-run --batch b1 --block final_audit"])
        for pid in ("ib-0001", "ib-0003"):
            self.review("final_audit", pid=pid)
        plan = self.next()
        self.assertEqual((plan["phase"], plan["ids"]), ("rate", ["ib-0001", "ib-0003"]))
        self.assertEqual(plan["commands"], ["ibee review-run --batch b1 --block difficulty_review"])
        self.ibee("review-run", "--batch", "b1", "--block", "difficulty_review",
                  env={"FAKE_RATE_T": "20", "FAKE_RATE_D": "1"})
        self.assertEqual(self.next()["phase"], "verify")  # promotion
        self.ibee("batch-finish", "b1", ok=False)  # not yet
        self.ibee("verify", "ib-0001", "ib-0003")
        self.assertEqual(self.next()["phase"], "finish")
        out = self.ibee("batch-finish", "b1").stdout
        self.assertIn("| 1 | ib-0001 | verified |", out)
        self.assertIn("| 2 | ib-0003 | verified |", out)
        self.assertIn("rejected ib-0002 (slot 2): duplicate", out)
        self.assertNotIn("45}{28}", out)  # answers are never printed
        self.assertEqual(self.next()["phase"], "complete")

    def test_fix_phase_and_exhausted_slot(self):
        self.ibee("batch-start", "b2", "--count", "1", "--max-attempts", "1")
        self.ibee("new", "--batch", "b2")
        bad = fixture("ib-0001", 0, author="claude-gen-b2")
        bad["verification"]["answer"] = "46/28"  # wrong answer: the answer check fails
        self.write(bad)
        self.ibee("verify", "ib-0001", ok=False)
        plan = self.next("b2")
        self.assertEqual(plan["phase"], "fix")
        self.assertIn("answer check FAIL", plan["detail"]["ib-0001"])
        self.ibee("feedback", "ib-0001", "--status", "rejected", "--by", "claude-gen-b2", "--comment", "cannot fix")
        self.assertEqual(self.next("b2")["phase"], "settle")
        self.assertIn("exhausted", self.ibee("settle", "b2").stdout)
        self.assertEqual(self.next("b2")["phase"], "finish")
        self.assertIn("| 1 | — | exhausted |", self.ibee("batch-finish", "b2").stdout)

    def test_edit_after_review_moves_to_a_new_id(self):
        self.ibee("batch-start", "b3", "--count", "1")
        self.ibee("new", "--batch", "b3")
        self.write(fixture("ib-0001", 0, author="claude-gen-b3"))
        self.ibee("verify", "ib-0001", ok=False)
        self.review("novelty_review")
        p = self.read()
        p["answer"] = r"\frac{45}{28}\;"  # any change to the answer voids the review
        self.write(p)
        plan = self.next("b3")
        self.assertEqual(plan["phase"], "settle")
        self.assertIn("changed after review", plan["detail"]["ib-0001"])
        self.assertIn("moved to ib-0002 in slot 1", self.ibee("settle", "b3").stdout)
        old = yaml.safe_load((self.tmp / "archive" / "ib-0001.yaml").read_text())
        self.assertEqual((old["status"], old["superseded_by"]), ("rejected", "ib-0002"))
        new = self.read("ib-0002")
        self.assertEqual((new["status"], new["supersedes"], new["novelty_review"]), ("draft", "ib-0001", {}))
        self.assertEqual(new["answer"], p["answer"])  # the edited content carries over
        self.assertEqual(self.batch("b3")["slots"], [["ib-0001", "ib-0002"]])
        self.assertEqual(self.next("b3")["phase"], "verify")
        self.ibee("verify", "ib-0002", ok=False)  # reviews missing, but no NOVELTY BLOCK from its own old id
        self.assertIn(self.read("ib-0002")["checks"]["novelty"]["status"], ("pass", "warn-justified"))
        plan = self.next("b3")
        self.assertEqual((plan["phase"], plan["ids"]), ("review-1", ["ib-0002"]))


    def test_invalid_review_is_a_fix_not_a_verify_loop(self):
        self.ibee("batch-start", "b4", "--count", "1")
        self.ibee("new", "--batch", "b4")
        self.write(fixture("ib-0001", 0, author="claude-gen-b4"))
        self.ibee("verify", "ib-0001", ok=False)
        self.review("novelty_review")
        self.review("final_audit")
        p = self.read()
        p["final_audit"]["by"] = p["novelty_review"]["by"]  # hand edit: the same reviewer twice
        self.write(p)
        self.ibee("verify", "ib-0001", ok=False)
        plan = self.next("b4")
        self.assertEqual(plan["phase"], "fix")
        self.assertIn("review gate: final_audit.by must differ", plan["detail"]["ib-0001"])


class TestNextTest(CliCase):
    def ready(self, pid, variant):
        self.write(fixture(pid, variant))
        self.review("novelty_review", pid=pid)
        self.review("final_audit", pid=pid)
        self.rate(pid)
        self.ibee("verify", pid)

    def test_test_next_walks_spec_select_render_inspect_complete(self):
        out = lambda: self.ibee("test-next", "t").stdout
        self.assertIn("next: spec", out())
        (self.db / "tests" / "t.yaml").write_text(yaml.safe_dump(
            {"title": "T", "style": "written", "problems": ["ib-0001"], "spares": ["ib-0002"]}))
        self.assertIn("not in the database: ib-0001", out())
        self.write(fixture("ib-0001", 0))
        self.ready("ib-0002", 1)
        self.assertIn("next: select", out())  # ib-0001 is still a draft
        self.assertIn("ib-0001: status is 'draft'", out())
        self.review("novelty_review")
        self.review("final_audit")
        self.rate()
        self.ibee("verify", "ib-0001")
        if not shutil.which("latexmk"):
            self.skipTest("latexmk not installed")
        self.assertIn("next: render", out())
        self.ibee("render", "t")
        self.assertIn("next: inspect", out())
        self.ibee("render", "t", "--mark-used")
        self.assertIn("next: complete", out())  # marking used does not make the PDF stale
        p = self.read()
        p["solution"] += " Edited."
        self.write(p)
        self.assertIn("next: render", out())  # but editing a rendered problem does


class FeedbackNextTest(CliCase):
    def test_feedback_next_lists_work_in_order(self):
        self.assertIn("nothing to do", self.ibee("next", "--feedback").stdout)
        self.write(fixture("ib-0001", 0))
        self.review("novelty_review")
        self.review("final_audit")
        self.rate()
        self.ibee("verify", "ib-0001")
        self.write(fixture("ib-0002", 1, status="rejected"))
        sheet_dir = self.tmp / "out" / "t"
        sheet_dir.mkdir()
        sheet = sheet_dir / "t-feedback.yaml"
        sheet.write_text("# filled in by the user\nby: user\nproblems:\n  - id: ib-0001\n    difficulty: 5\n")
        out = self.ibee("next", "--feedback").stdout
        self.assertIn("[import]", out)
        self.assertIn("[archive] ib-0002", out)
        self.ibee("feedback-import", str(sheet))
        self.assertIn("imported:", sheet.read_text())
        self.assertIn("# filled in by the user", sheet.read_text())  # comments survive
        self.assertIn("already imported", self.ibee("feedback-import", str(sheet), ok=False).stderr)
        out = self.ibee("next", "--feedback").stdout
        self.assertNotIn("[import]", out)
        self.assertIn("[recalibrate] ib-0001: difficulty 1 vs observed 5", out)
        self.ibee("feedback", "ib-0001", "--by", "claude", "--comment", "kept: fixture")
        self.assertNotIn("[recalibrate]", self.ibee("next", "--feedback").stdout)
        p = self.read()
        p["statement"] = r"\int_1^3\frac{x^3+5x}{7}\,dx"
        self.write(p)
        self.assertIn("[revise] ib-0001", self.ibee("next", "--feedback").stdout)
        self.assertIn("ib-0001 -> ib-0003 (batch revise-ib-0001)", self.ibee("supersede", "ib-0001").stdout)
        self.assertEqual(json.loads(self.ibee("next", "revise-ib-0001", "--json").stdout)["phase"], "verify")
        self.assertNotIn("[revise]", self.ibee("next", "--feedback").stdout)
        self.ibee("supersede", "ib-0003", ok=False)  # nothing stale to supersede

    def test_calibration_is_due_every_25_ratings(self):
        notes = [{"date": "2026-12-11", "by": "harness", "comment": "settle note"}] * 30  # not ratings
        self.write(fixture("ib-0001", 0, feedback=notes))
        self.assertNotIn("[calibrate]", self.ibee("next", "--feedback").stdout)
        p = self.read()
        p["feedback"] += [{"date": "2026-12-11", "by": "user", "rating": 4}] * 25
        self.write(p)
        self.assertIn("[calibrate] 25 feedback entries", self.ibee("next", "--feedback").stdout)
        self.ibee("next", "--feedback", "--calibrated")
        self.assertNotIn("[calibrate]", self.ibee("next", "--feedback").stdout)


if __name__ == "__main__":
    unittest.main()
