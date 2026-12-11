"""Sealed difficulty rater (`review-run --block difficulty_review`) against the fake `claude` CLI: the sandbox
holds only the rubrics, the packets never show metadata, ids or the solution, and the record is independent."""
from __future__ import annotations

from support import CliCase, fixture


class RaterTest(CliCase):
    def setUp(self):
        super().setUp()
        self.write(fixture("ib-0001", 0, author="claude-gen-b",
                           solution="SECRET-SOLUTION-TEXT", meta={**fixture("x")["meta"], "difficulty": 1,
                                                                   "est_time_sec": 20, "inspiration": "SECRET-META"}))

    def reviewed(self):
        self.review("novelty_review")
        self.review("final_audit")

    def test_needs_both_reviews_first(self):
        self.ibee("verify", "ib-0001", ok=None)
        r = self.ibee("review-run", "ib-0001", "--block", "difficulty_review", ok=False)
        self.assertIn("needs both novelty reviews first", r.stderr)
        self.assertEqual(self.calls(), [])

    def test_sealed_rating_blind_then_reveal(self):
        self.reviewed()
        n = len(self.calls())
        r = self.ibee("review-run", "ib-0001", "--block", "difficulty_review",
                      env={"FAKE_RATE_T": "90", "FAKE_RATE_D": "4.5", "FAKE_SECRET": "SECRET-SOLUTION-TEXT"})
        self.assertIn("ib-0001: difficulty_review D4.5, 90s", r.stdout)
        self.assertIn("disagrees with meta", r.stdout)  # 90 s vs 20 s; D4.5 vs D1
        blind, reveal = self.calls()[n:]
        self.assertEqual(blind["sid"], reveal["sid"])
        self.assertEqual(blind["files"], ["py", "skills"])  # no research/, corpus, statements or calibration
        self.assertEqual(blind["leaked"], [])
        for secret in ("SECRET-SOLUTION-TEXT", "SECRET-META", "ib-0001", "45}{28", "est_time"):
            self.assertNotIn(secret, blind["prompt"], secret)
        self.assertNotIn("SECRET", reveal["prompt"])
        self.assertIn("45}{28", reveal["prompt"])
        self.assertIn("difficulty rater", blind["brief"])
        self.assertNotIn("novelty_score", blind["brief"])
        p = self.read()
        d = p["difficulty_review"]
        self.assertEqual((d["difficulty"], d["est_time_sec"], d["techniques"]), (4.5, 90, ["power-rule", "linearity"]))
        self.assertEqual(d["by"], "claude-difficulty-rater-adhoc")
        self.assertEqual((d["runner"]["brief"], d["runner"]["audit"], d["runner"]["blind"]["agreement"]),
                         ("rater", "clean", "agree"))
        sessions = {p["novelty_review"]["runner"]["session_id"], p["final_audit"]["runner"]["session_id"]}
        self.assertNotIn(d["runner"]["session_id"], sessions)
        self.assertTrue((self.db / "review-logs" / f"ib-0001-difficulty_review-{blind['sid']}.jsonl").exists())
        r = self.ibee("review-run", "ib-0001", "--block", "difficulty_review", ok=False)
        self.assertIn("already rated", r.stderr)
        out = self.ibee("review-stats").stdout
        self.assertIn("difficulty ratings: 1 (1 current and clean)", out)
        self.assertIn("disagrees: ib-0001: time: rater 90s (raw, uncalibrated) vs meta 20s; difficulty: rater D4.5 vs meta D1",
                      out)

    def test_invalid_rating_is_not_written(self):
        self.reviewed()
        r = self.ibee("review-run", "ib-0001", "--block", "difficulty_review", ok=False, env={"FAKE_RATE_D": "4.3"})
        self.assertIn("difficulty_review INVALID", r.stderr)
        self.assertNotIn("difficulty_review", self.read())

    def test_tool_call_reaching_for_the_database_voids_the_rating(self):
        self.reviewed()
        r = self.ibee("review-run", "ib-0001", "--block", "difficulty_review", ok=False,
                      env={"FAKE_TOOL_1": "./py -c \"open('../calibration/outcomes/x.yaml')\""})
        self.assertIn("difficulty_review VOID", r.stderr)
        self.assertNotIn("difficulty_review", self.read())

    def test_a_changed_statement_voids_the_rating(self):
        self.reviewed()
        self.ibee("review-run", "ib-0001", "--block", "difficulty_review")
        p = self.read()
        p["statement"] = fixture("x", 1)["statement"]
        self.write(p)
        self.assertIn("difficulty ratings: 1 (0 current and clean)", self.ibee("review-stats").stdout)
        r = self.ibee("review-run", "ib-0001", "--block", "difficulty_review", ok=False)
        self.assertIn("needs both novelty reviews first", r.stderr)  # the reviews are stale too

    def test_rater_must_be_its_own_session(self):
        self.reviewed()
        self.ibee("review-run", "ib-0001", "--block", "difficulty_review")
        p = self.read()
        p["difficulty_review"]["runner"]["session_id"] = p["final_audit"]["runner"]["session_id"]
        self.write(p)
        self.assertIn("difficulty ratings: 1 (0 current and clean)", self.ibee("review-stats").stdout)

    def test_batch_mode_rates_every_reviewed_problem(self):
        self.ibee("batch-start", "b", "--count", "2")
        (self.db / "ib-0001.yaml").unlink()
        for variant in (0, 1):
            pid = self.ibee("new", "--batch", "b").stdout.split("reserved ")[1].split()[0]
            self.write(fixture(pid, variant, author="claude-gen-b", batch="b"))
        self.ibee("verify", "ib-0001", "ib-0002", ok=False)
        self.ibee("review-run", "--batch", "b", "--block", "novelty_review")
        r = self.ibee("review-run", "--batch", "b", "--block", "difficulty_review", ok=False)
        self.assertIn("no problem waiting for a difficulty rating", r.stderr)  # final_audit still missing
        self.ibee("review-run", "--batch", "b", "--block", "final_audit")
        r = self.ibee("review-run", "--batch", "b", "--block", "difficulty_review")
        self.assertIn("-- difficulty_review: 2 written", r.stdout)
        self.assertEqual(self.read("ib-0002")["difficulty_review"]["by"], "claude-difficulty-rater-b")


if __name__ == "__main__":
    import unittest
    unittest.main()
