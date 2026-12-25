"""Sealed difficulty rater (`review-run --block difficulty_review`) against the fake `claude` CLI: the sandbox
holds only the rubrics, the packets never show metadata, ids or the solution, and the record is independent."""
from __future__ import annotations

import json
import subprocess
import sys
import math

import yaml

from support import ROOT, SPEC, CliCase, fixture


class RaterTest(CliCase):
    def setUp(self):
        super().setUp()
        self.write(fixture("ib-0001", 0, author="claude-gen-b",
                           solution="SECRET-SOLUTION-TEXT", meta={**fixture("x")["meta"], "difficulty": 1,
                                                                   "est_time_sec": 20, "inspiration": "SECRET-META"}))

    def checked(self):
        self.ibee("verify", "ib-0001", ok=None)

    def test_needs_the_machine_checks_first_and_comes_before_the_reviews(self):
        r = self.ibee("review-run", "ib-0001", "--block", "difficulty_review", ok=False)
        self.assertIn("not ready for a rating (state needs-verify", r.stderr)
        self.checked()
        r = self.ibee("review-run", "ib-0001", "--block", "novelty_review", ok=False)
        self.assertIn("not ready for novelty_review (state rate)", r.stderr)
        self.assertEqual(self.calls(), [])

    def test_sealed_rating_blind_then_reveal(self):
        self.checked()
        n = len(self.calls())
        r = self.ibee("review-run", "ib-0001", "--block", "difficulty_review",
                      env={"FAKE_RATE_T": "90", "FAKE_RATE_D": "4.5", "FAKE_SECRET": "SECRET-SOLUTION-TEXT"})
        self.assertIn("ib-0001: difficulty_review D4.5, 90s", r.stdout)
        self.assertIn("disagrees with meta", r.stdout)  # 90 s vs 20 s; D4.5 vs D1
        blind, reveal = self.calls()[n:]
        self.assertEqual(blind["sid"], reveal["sid"])
        self.assertEqual(blind["files"], ["py", "skills"])  # no research/, bank search, statements or calibration
        self.assertEqual((blind["model"], reveal["model"]), ("claude-opus-5-5",) * 2)  # the calibration was fitted to it
        self.assertNotIn("Bash(./lookup *)", blind["allowed"])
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
        self.assertTrue((self.db / "review-logs" / f"ib-0001-difficulty_review-{blind['sid']}.jsonl").exists())
        r = self.ibee("review-run", "ib-0001", "--block", "difficulty_review", ok=False)
        self.assertIn("already rated", r.stderr)
        out = self.ibee("review-stats").stdout
        self.assertIn("difficulty ratings: 1 (1 current and clean)", out)
        self.assertIn("disagrees: ib-0001: time: rater 90s (raw, uncalibrated) vs meta 20s; difficulty: rater D4.5 vs meta D1",
                      out)

    def test_invalid_rating_is_not_written(self):
        self.checked()
        r = self.ibee("review-run", "ib-0001", "--block", "difficulty_review", ok=False, env={"FAKE_RATE_D": "4.3"})
        self.assertIn("difficulty_review INVALID", r.stderr)
        self.assertNotIn("difficulty_review", self.read())

    def test_tool_call_reaching_for_the_database_voids_the_rating(self):
        self.checked()
        r = self.ibee("review-run", "ib-0001", "--block", "difficulty_review", ok=False,
                      env={"FAKE_TOOL_1": "./py -c \"open('../calibration/outcomes/x.yaml')\""})
        self.assertIn("difficulty_review VOID", r.stderr)
        self.assertNotIn("difficulty_review", self.read())

    def test_a_changed_statement_voids_the_rating(self):
        self.checked()
        self.ibee("review-run", "ib-0001", "--block", "difficulty_review")
        p = self.read()
        p["statement"] = fixture("x", 1)["statement"]
        self.write(p)
        self.assertIn("difficulty ratings: 1 (0 current and clean)", self.ibee("review-stats").stdout)
        r = self.ibee("review-run", "ib-0001", "--block", "difficulty_review", ok=False)
        self.assertIn("not ready for a rating (state needs-verify", r.stderr)

    def test_rater_must_be_its_own_session(self):
        self.checked()
        self.rate()
        self.review("novelty_review")
        self.review("final_audit")
        p = self.read()
        p["difficulty_review"]["runner"]["session_id"] = p["final_audit"]["runner"]["session_id"]
        self.write(p)
        self.assertIn("difficulty ratings: 1 (0 current and clean)", self.ibee("review-stats").stdout)

    def test_batch_mode_rates_every_checked_problem(self):
        self.ibee("batch-start", "b", "--count", "2", *SPEC)
        (self.db / "ib-0001.yaml").unlink()
        for variant in (0, 1):
            pid = self.ibee("new", "--batch", "b").stdout.split("reserved ")[1].split()[0]
            self.write(fixture(pid, variant, author="claude-gen-b", batch="b"))
        r = self.ibee("review-run", "--batch", "b", "--block", "difficulty_review", ok=False)
        self.assertIn("no problem waiting for a difficulty rating", r.stderr)  # not verified yet
        self.ibee("verify", "ib-0001", "ib-0002", ok=False)
        r = self.ibee("review-run", "--batch", "b", "--block", "difficulty_review")
        self.assertIn("-- difficulty_review: 2 written", r.stdout)
        self.assertEqual(self.read("ib-0002")["difficulty_review"]["by"], "claude-difficulty-rater-b")



class RatingGateTest(CliCase):
    """The rating as a gate: `next` asks for it before the reviews, verify promotes only rated problems, and a
    disagreement with the metadata is a fix (edit the metadata, or explain it in meta.calibration_note)."""

    def setUp(self):
        super().setUp()
        self.ibee("batch-start", "g", "--count", "1", *SPEC)
        self.ibee("new", "--batch", "g")
        self.write(fixture("ib-0001", 0, author="claude-gen-g", batch="g"))
        (self.db / "tests" / "t.yaml").write_text(yaml.safe_dump(
            {"title": "T", "style": "written", "format": "practice", "problems": ["ib-0001"]}))
        self.ibee("verify", "ib-0001", ok=False)

    def reviews(self):
        self.review("novelty_review")
        self.review("final_audit")
        self.ibee("verify", "ib-0001")

    def plan(self) -> dict:
        return json.loads(self.ibee("next", "g", "--json").stdout)

    def test_rate_comes_before_the_reviews(self):
        self.assertEqual(self.plan()["phase"], "rate")
        r = self.ibee("verify", "ib-0001", ok=False)
        self.assertIn("RATING     MISSING/FAIL  difficulty_review missing", r.stdout)
        self.rate()
        self.assertEqual(self.plan()["phase"], "review-1")
        self.review("novelty_review")
        self.assertEqual(self.plan()["phase"], "review-2")
        self.review("final_audit")
        self.assertEqual(self.plan()["phase"], "verify")
        self.assertEqual(self.read()["status"], "draft")
        self.ibee("verify", "ib-0001")
        self.assertEqual(self.read()["status"], "verified")
        self.assertEqual(self.plan()["phase"], "finish")
        out = self.ibee("test-stats", "t").stdout
        self.assertIn("not ready  none", out)
        self.assertIn("rater      1 of 1 rated: 20s by the sealed rater (raw, uncalibrated) vs 20s", out)

    def test_disagreement_is_a_fix_until_the_metadata_or_a_note_settles_it(self):
        self.rate(t=120, d=4)  # fixture metadata: 20 s, D1
        plan = self.plan()
        self.assertEqual(plan["phase"], "fix")
        why = plan["detail"]["ib-0001"]
        self.assertIn("time: rater 120s (raw, uncalibrated) vs meta 20s", why)
        self.assertIn("difficulty: rater D4 vs meta D1", why)
        p = self.read()
        p["meta"].update(est_time_sec=110, difficulty=3)  # the author takes the rater's numbers
        self.write(p)
        self.assertEqual(self.plan()["phase"], "review-1")
        p["meta"].update(est_time_sec=20, difficulty=1, calibration_note="timed by hand: one line once seen")
        self.write(p)
        self.assertEqual(self.plan()["phase"], "review-1")  # or explains why its own numbers stand
        self.reviews()
        self.assertIn("not ready  none", self.ibee("test-stats", "t").stdout)
        p = self.read()
        del p["meta"]["calibration_note"]
        self.write(p)
        self.assertEqual(self.plan()["phase"], "fix")
        self.assertIn("not ready  ib-0001", self.ibee("test-stats", "t").stdout)  # a dispute keeps it out of tests

    def test_a_problem_too_long_for_one_round_can_be_adopted_by_another(self):
        limit = lambda sec: [str(sec) if k and SPEC[k - 1] == "--time-limit" else v for k, v in enumerate(SPEC)]  # noqa: E731
        self.rate(t=200, d=1)
        p = self.read()
        p["meta"].update(est_time_sec=180)
        self.write(p)
        for name, sec in (("short", 150), ("long", 250)):
            self.ibee("batch-start", name, "--count", "1", *limit(sec))
        self.assertIn("not in the archive", self.ibee("adopt", "ib-0001", "--batch", "long", ok=False).stderr)
        self.ibee("feedback", "ib-0001", "--status", "rejected", "--by", "claude-gen-g", "--comment", "too long")
        self.ibee("settle", "g")
        self.assertIn("rater", self.ibee("adopt", "ib-0001", "--batch", "short", ok=False).stderr)
        self.assertIn("ib-0001 -> ib-0002", self.ibee("adopt", "ib-0001", "--batch", "long").stdout)
        self.assertIn("already went on as ib-0002", self.ibee("adopt", "ib-0001", "--batch", "long", ok=False).stderr)
        self.ibee("verify", "ib-0002", ok=False)
        q = self.read("ib-0002")
        self.assertNotEqual(q["checks"]["novelty"]["status"], "block")      # it is not a copy of its own earlier self
        self.assertEqual(q["difficulty_review"]["est_time_sec"], 200)        # and it is not rated twice
        self.assertEqual(json.loads(self.ibee("next", "long", "--json").stdout)["phase"], "review-1")

    def test_a_reviewed_problem_cannot_be_adopted(self):
        self.rate()
        self.review("novelty_review", verdict="duplicate")
        self.ibee("settle", "g")
        self.ibee("batch-start", "other", "--count", "1", *SPEC)
        self.assertIn("never repeated", self.ibee("adopt", "ib-0001", "--batch", "other", ok=False).stderr)

    def test_verified_before_the_gate_is_sent_to_rate(self):
        self.rate()
        self.reviews()
        p = self.read()
        del p["difficulty_review"]  # as a problem verified before ratings existed
        self.write(p)
        self.assertEqual(self.plan()["phase"], "rate")
        self.assertIn("difficulty_review missing", self.ibee("test-stats", "t").stdout)
        self.rate()
        self.assertEqual(self.plan()["phase"], "finish")

    def test_with_a_fit_the_band_and_the_corrected_d_decide(self):
        """With rater_error_factor 2, a meta time agrees within 2**1.2816 = 2.43x of the calibrated time; with
        d_map D -> 1 + D, the corrected D is compared."""
        (self.tmp / "calibration.json").write_text(json.dumps(
            {"alpha": 0.0, "beta": 1.0, "rater_error_factor": 2.0, "d_map": {"a": 1.0, "b": 1.0}}))
        self.rate(t=45, d=1)  # 45 / 20 = 2.25x, inside the band; corrected D 2 vs meta D1
        self.assertEqual(self.plan()["phase"], "review-1")
        p = self.read()
        p["meta"].update(est_time_sec=10, difficulty=4)  # 4.5x outside the band; corrected 2 vs 4
        self.write(p)
        why = self.plan()["detail"]["ib-0001"]
        self.assertIn("time: rater 45s (calibrated, 80% band 19-109s) vs meta 10s", why)
        self.assertIn("difficulty: rater D1 (corrected D2.0) vs meta D4", why)
        self.assertIn("rater D (corrected) - meta D: mean -2.00", self.ibee("review-stats").stdout)

    def test_the_fitted_correction_is_applied_before_comparing(self):
        (self.tmp / "calibration.json").write_text(json.dumps({"alpha": math.log(2.0), "beta": 1.0}))
        self.rate(t=20, d=1)  # raw 20 s agrees with the metadata, but the rater runs 2x short
        why = self.plan()["detail"]["ib-0001"]
        self.assertIn("time: rater 40s (calibrated) vs meta 20s", why)


    def test_a_rating_neutral_rubric_edit_is_recorded_instead_of_a_refit(self):
        cal = self.tmp / "calibration.json"
        cal.write_text(json.dumps({"alpha": 0.0, "beta": 1.0, "rubric": "000000000000"}))
        self.rate()
        self.assertIn("fitted under rubric 000000000000", self.ibee("review-stats").stdout)
        calib = lambda *a, ok=True: self.assertEqual(subprocess.run(
            [sys.executable, str(ROOT / "harness" / "calib.py"), *a], cwd=ROOT, capture_output=True, text=True,
            env={**self.env, "IBEE_CALIB": str(self.tmp / "calib")}).returncode == 0, ok)
        calib("neutral", "--reason", "  ", ok=False)
        calib("neutral", "--reason", "round-fit text only")
        rec = json.loads(cal.read_text())["rubric_equivalent"]
        self.assertEqual((len(rec), rec[0]["fitted_under"], rec[0]["reason"]), (1, "000000000000", "round-fit text only"))
        self.assertEqual(rec[0]["rubric"], self.read()["difficulty_review"]["runner"]["rubric_hash"])
        self.assertNotIn("fitted under rubric", self.ibee("review-stats").stdout)
        calib("neutral", "--reason", "again", ok=False)  # already covered


if __name__ == "__main__":
    import unittest
    unittest.main()
