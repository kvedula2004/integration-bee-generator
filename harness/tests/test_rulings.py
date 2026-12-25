"""Originality gates: the bank check, rulings on every close known problem, hidden decoys, novelty bars, late rulings.

Run from the repo root:  .venv/bin/python -m unittest discover -s harness/tests -v
"""
from __future__ import annotations

import json
import unittest

import yaml

from support import SPEC, CliCase, fixture, make_bank, write_bank

RATED = {"FAKE_RATE_T": "20", "FAKE_RATE_D": "1"}
FINAL = tuple("live-final" if a == "practice" else a for a in SPEC)
CLOSE = {"src": "uk-close", "tier": "bee", "title": "UK Close #1", "statement": r"\int_0^3 \frac{2x^3+x}{9}\,dx"}


class OriginalityCase(CliCase):
    def setUp(self):
        super().setUp()
        self.bank = self.tmp / "bank"
        make_bank(self.bank, "v1", CLOSE)
        self.env["IBEE_BANK"] = str(self.bank)

    def plan(self, batch="b") -> dict:
        return json.loads(self.ibee("next", batch, "--json").stdout)

    def batch(self, name="b") -> dict:
        return yaml.safe_load((self.db / "batches" / f"{name}.yaml").read_text())

    def start(self, count=1, spec=SPEC, attempts="3"):
        self.ibee("batch-start", "b", "--count", str(count), *spec, "--max-attempts", attempts)
        return [self.add(v, spec) for v in range(count)]

    def add(self, variant, spec=SPEC, rate=True):
        pid = self.ibee("new", "--batch", "b").stdout.split("reserved ")[1].split()[0]
        p = fixture(pid, variant, author="claude-gen-b", batch="b")
        p["meta"]["format"] = [spec[spec.index("--format") + 1]]
        self.write(p)
        self.ibee("verify", pid, ok=False)
        if rate:
            self.rate(pid)
        return pid


class BankGateTest(OriginalityCase):
    def test_a_known_problem_is_blocked_and_no_note_clears_it(self):
        self.write(fixture("ib-0001", 0, statement=r"\int_1^\infty \frac{2\tanh(\ln x)}{x\ln x\,(x^2+x^{-2})}\,dx",
                           answer=r"\ln 2", novelty_note="genuinely different, I promise",
                           verification={"method": "definite", "var": "x", "integrand": "2*tanh(log(x))/(x*log(x)*(x**2+x**(-2)))",
                                         "lower": "1", "upper": "oo", "answer": "log(2)", "status": "unverified"}))
        out = self.ibee("verify", "ib-0001", ok=False).stdout
        self.assertIn("NUMERIC    PASS", out)
        self.assertIn("NOVELTY    BLOCK", out)
        self.assertIn("MIT 2023 Semifinal 2 #3", out)
        self.assertIn("state needs-fix", self.ibee("review-run", "ib-0001", "--block", "novelty_review", ok=False).stderr)

    def test_without_a_complete_bank_nothing_passes(self):
        self.write(fixture("ib-0001", 0))
        for spoil in (lambda: write_bank(self.bank, "v1", missing=["mit-2024"]),
                      lambda: (self.bank / "index" / "manifest.json").unlink()):
            spoil()
            self.assertIn("NOVELTY    NO-BANK", self.ibee("verify", "ib-0001", ok=False).stdout)

    def test_a_new_bank_makes_every_check_stale(self):
        pid = self.start()[0]
        self.review("novelty_review", pid=pid)
        self.review("final_audit", pid=pid)
        self.ibee("verify", pid)
        self.assertEqual(self.plan()["phase"], "finish")
        write_bank(self.bank, "v2")
        self.assertEqual(self.plan()["phase"], "verify")
        (self.db / "tests" / "t.yaml").write_text(yaml.safe_dump(
            {"title": "T", "style": "written", "format": "practice", "problems": [pid]}))
        self.assertIn("older known-problem bank (v1, now v2)", self.ibee("test-stats", "t").stdout)
        self.ibee("verify", pid)
        self.assertEqual(self.plan()["phase"], "finish")


class RulingTest(OriginalityCase):
    def test_every_close_problem_needs_a_ruling(self):
        pid = self.start()[0]
        r = self.review("novelty_review", ok=False, pid=pid, skip_ruling=1)
        self.assertIn("each needs exactly one", r.stderr)
        self.assertEqual(self.read(pid)["novelty_review"], {})
        self.review("novelty_review", pid=pid)
        b = self.read(pid)["novelty_review"]
        self.assertEqual((b["rulings"][0]["src"], b["rulings"][0]["ruling"]), ("uk-close", "different"))
        self.assertEqual(len(b["rulings"]), len(self.read(pid)["checks"]["novelty"]["lineup"]))
        self.assertEqual(len(b["runner"]["searches"]), 2)
        reveal = self.calls()[-1]["prompt"]
        self.assertIn("1. UK Close #1", reveal)

    def test_a_review_that_barely_searched_is_not_written(self):
        pid = self.start()[0]
        r = self.review("novelty_review", ok=False, pid=pid, searches=1)
        self.assertIn("only 1 different ./lookup searches", r.stderr)

    def test_a_refused_search_does_not_count(self):
        pid = self.start()[0]
        r = self.review("novelty_review", ok=False, pid=pid, searches=2, refused=1)
        self.assertIn("only 1 different ./lookup searches", r.stderr)
        self.review("novelty_review", pid=pid, searches=3, refused=1)
        self.assertEqual(len(self.read(pid)["novelty_review"]["runner"]["searches"]), 2)

    def test_the_verdict_must_follow_from_the_rulings(self):
        pid = self.start()[0]
        for wrong in ({"ruling": "disguised"}, {"closest": "same"}):
            p = self.read(pid)
            p["review_attempts"] = []
            self.write(p)
            r = self.review("novelty_review", ok=False, pid=pid, **wrong)
            self.assertIn("is ruled the same problem", r.stderr)

    def test_the_same_path_is_fine_in_a_qualifier_but_not_in_a_final(self):
        for spec, phase in ((SPEC, "review-2"), (FINAL, "settle")):
            pid = self.start(spec=spec)[0]
            self.review("novelty_review", pid=pid, ruling="same-path", score=4)
            plan = self.plan()
            self.assertEqual(plan["phase"], phase)
            if phase == "settle":
                self.assertIn("a final needs its own solution path", plan["detail"][pid])
                self.assertIn("(not original enough)", self.ibee("settle", "b").stdout)
                self.assertIn("same-path as UK Close #1", self.batch()["rejections"][0]["reason"])
            else:
                (self.db / "batches" / "b.yaml").unlink()
                (self.db / f"{pid}.yaml").unlink()


class BarTest(OriginalityCase):
    def test_a_final_needs_three_from_each_reviewer(self):
        pid = self.start(spec=FINAL)[0]
        self.review("novelty_review", pid=pid, score=2)
        self.assertIn("novelty score 2, below the 3 that live-final needs", self.plan()["detail"][pid])
        self.ibee("settle", "b")
        pid = self.add(1, FINAL)
        self.review("novelty_review", pid=pid, score=3)
        self.review("final_audit", pid=pid, score=2)
        self.assertEqual(self.plan()["phase"], "settle")

    def test_the_batch_mean_is_raised_by_replacing_the_weakest(self):
        a, b = self.start(2, FINAL, attempts="2")
        for pid in (a, b):
            self.review("novelty_review", pid=pid, score=3)
            self.review("final_audit", pid=pid, score=3)
        self.ibee("verify", a, b)
        plan = self.plan()
        self.assertEqual((plan["phase"], plan["ids"]), ("raise", [a]))  # 3.0 on average; one 4 is enough for 3.5
        self.assertIn("mean novelty score is 3.00; live-final needs 3.5", plan["action"])
        self.assertIn(f"{a}: stays in the database; slot 1 reopened", self.ibee("settle", "b").stdout)
        self.assertEqual(self.read(a)["status"], "verified")
        self.assertEqual(self.plan()["phase"], "write")
        c = self.add(2, FINAL)
        self.review("novelty_review", pid=c, score=3)
        self.review("final_audit", pid=c, score=3)
        self.ibee("verify", c)
        self.assertEqual((self.plan()["phase"], self.plan()["ids"]), ("raise", [b]))  # slot 1 is out of attempts
        self.ibee("settle", "b")
        self.assertEqual(self.plan()["phase"], "write")

    def test_the_user_can_waive_the_mean_but_not_the_floor(self):
        a, b = self.start(2, FINAL, attempts="2")
        for pid in (a, b):
            self.review("novelty_review", pid=pid, score=3)
            self.review("final_audit", pid=pid, score=3)
        self.ibee("verify", a, b)
        path = self.db / "batches" / "b.yaml"
        def waive(text):
            d = yaml.safe_load(path.read_text())
            d["spec"]["mean_waiver"] = text
            path.write_text(yaml.safe_dump(d))
        waive("it is close enough")
        self.assertIn("must quote the user's own decision", self.ibee("next", "b", ok=False).stderr)
        waive("user, 2026-12-24: at least 3 each, no average")
        self.assertEqual(self.plan()["phase"], "finish")
        self.assertIn("waived for this batch: user, 2026-12-24", self.ibee("batch-finish", "b").stdout)
        import ibee
        self.assertIsNotNone(ibee.rejection({"novelty_review": {"by": "r", "verdict": "novel", "closest_known": "k", "why_different": "w",
                                                                "novelty_score": 2}}, "live-final"))
        test = {"format": "live-final"}
        audited = [{"id": "x", "final_audit": {"novelty_score": 3}}]
        self.assertTrue(ibee.test_novelty_reasons(test, audited, [])[0])
        self.assertEqual(ibee.test_novelty_reasons({**test, "mean_waiver": "user, 2026-12-24: no average"}, audited, [])[0], [])

    def test_a_shortfall_is_reported_and_a_test_refuses_the_set(self):
        pid = self.start(spec=FINAL, attempts="1")[0]
        self.review("novelty_review", pid=pid, score=3)
        self.review("final_audit", pid=pid, score=3)
        self.ibee("verify", pid)
        self.assertEqual(self.plan()["phase"], "finish")  # no attempts left
        self.assertIn("SHORTFALL", self.ibee("batch-finish", "b").stdout)
        path = self.db / "tests" / "f.yaml"
        test = {"title": "F", "style": "live", "time_limit_sec": 300, "problems": [pid]}
        path.write_text(yaml.safe_dump(test))
        self.assertIn("the test needs format", self.ibee("test-next", "f").stdout)
        self.assertIn("the test needs format", self.ibee("render", "f", ok=False).stderr)
        path.write_text(yaml.safe_dump({**test, "format": "live-final"}))
        self.assertIn("The set is not original enough", self.ibee("test-next", "f").stdout)
        self.assertIn("BELOW THE BAR", self.ibee("test-stats", "f").stdout)
        self.assertIn("mean novelty score is 3.00; live-final needs 3.5", self.ibee("render", "f", ok=False).stderr)
        path.write_text(yaml.safe_dump({**test, "format": "live-early"}))
        self.assertIn("next: render", self.ibee("test-next", "f").stdout)


class DecoyTest(OriginalityCase):
    def run_block(self, block, *more, ok=True, **env):
        return self.ibee("review-run", "--batch", "b", "--block", block, *more, ok=ok, env=env)

    def test_one_hidden_decoy_per_review_block(self):
        self.start(3)
        self.forget_calls()
        r = self.run_block("novelty_review")
        self.assertIn("hidden decoy caught", r.stdout)
        first = self.calls()[0]
        self.assertNotIn("decoy", (first["prompt"] + first["brief"]).lower())  # nothing gives it away
        self.assertRegex(first["prompt"], r"Problem ib-\d{4}: phase 1 of 2 \(blind\)")
        self.assertEqual(sum(c["sid"] == first["sid"] for c in self.calls()), 1)  # no reveal: the blind phase decides
        self.assertIn("-- novelty_review: 3 written", r.stdout)
        d = self.batch()["decoys"]
        self.assertEqual([(x["block"], x["src"], x["caught"]) for x in d], [("novelty_review", "mit-2023-sf2-3", True)])
        self.assertNotEqual(d[0]["statement"], r"\int_0^\infty \frac{\tanh x}{x\cosh 2x}\,dx")

    def test_a_missed_decoy_stops_the_run_and_a_second_the_batch(self):
        make_bank(self.bank, "v1", CLOSE, {"src": "uk-y", "tier": "bee", "title": "UK Y", "answer": "1",
                                           "statement": r"\int_0^1 \frac{\sqrt{x}\,e^{x}}{(1+x)(2+x^2)}\,dx"})
        self.start(3)
        r = self.run_block("novelty_review", ok=False, FAKE_DECOY="missed")
        self.assertIn("was called new, so nothing was reviewed", r.stderr)
        self.assertEqual(self.read()["novelty_review"], {})
        self.assertEqual(self.plan()["phase"], "review-1")  # one more chance, with another decoy
        self.run_block("novelty_review", ok=False, FAKE_DECOY="missed")
        self.assertEqual(len({d["src"] for d in self.batch()["decoys"]}), 2)
        self.assertEqual(self.plan()["phase"], "stopped")
        self.assertIn("missed 2 hidden decoys", self.run_block("novelty_review", ok=False).stderr)


class LateRulingTest(OriginalityCase):
    def finished(self):
        pid = self.start()[0]
        self.review("novelty_review", pid=pid)
        self.review("final_audit", pid=pid)
        self.ibee("verify", pid)
        self.ibee("batch-finish", "b")
        make_bank(self.bank, "v2", CLOSE, {"src": "new-paper", "tier": "bee", "title": "New Paper #7",
                                           "statement": r"\int_0^5 \frac{x^3+8x}{3}\,dx"})
        self.ibee("check", pid, ok=False)
        return pid

    def test_new_matches_get_one_short_ruling(self):
        pid = self.finished()
        (self.db / "tests" / "t.yaml").write_text(yaml.safe_dump(
            {"title": "T", "style": "written", "format": "practice", "problems": [pid]}))
        self.assertIn("1 possible match(es) found since its reviews", self.ibee("test-stats", "t").stdout)
        self.forget_calls()
        self.assertIn("none is the same problem", self.ibee("review-run", pid, "--block", "late_ruling").stdout)
        call, = self.calls()
        self.assertIn("New Paper #7", call["prompt"])
        self.assertNotIn("UK Close", call["prompt"])  # already ruled on
        self.assertIn("not ready  none", self.ibee("test-stats", "t").stdout)
        self.assertIn("no possible match is waiting", self.ibee("review-run", pid, "--block", "late_ruling", ok=False).stderr)

    def test_a_late_ruling_can_rule_a_problem_out(self):
        pid = self.finished()
        self.assertIn("same as New Paper #7", self.ibee("review-run", pid, "--block", "late_ruling", env={"FAKE_RULING": "same"}).stdout)
        self.ibee("verify", pid, ok=False)
        self.assertEqual(self.read(pid)["status"], "draft")


if __name__ == "__main__":
    unittest.main()
