"""Workflow tests: `ibee next` drives a batch from start to finish, `test-next` drives a test, and
`next --feedback` lists the feedback work, all against a throwaway database.

Run from the repo root:  .venv/bin/python -m unittest discover -s harness/tests -v
"""
from __future__ import annotations

import json
import math
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

from support import ROOT, SPEC, CliCase, fixture


RATED = {"FAKE_RATE_T": "20", "FAKE_RATE_D": "1"}  # agrees with the fixture's metadata


class BatchTest(CliCase):
    def next(self, batch="b1") -> dict:
        return json.loads(self.ibee("next", batch, "--json").stdout)

    def batch(self, name="b1") -> dict:
        return yaml.safe_load((self.db / "batches" / f"{name}.yaml").read_text())

    def test_batch_runs_to_finish_with_a_replacement(self):
        self.ibee("batch-start", "b1", "--count", "2", *SPEC, "--max-attempts", "2")
        self.ibee("batch-start", "b1", "--count", "2", *SPEC, ok=False)  # names are unique
        plan = self.next()
        self.assertEqual(plan["phase"], "write")
        self.assertEqual(plan["commands"], ["ibee new --batch b1"])  # one problem at a time
        self.assertIn("2 problem(s) to write, one at a time", plan["action"])

        self.assertIn("reserved ib-0001", self.ibee("new", "--batch", "b1").stdout)
        out = self.ibee("new", "--batch", "b1").stdout
        self.assertIn("reserved ib-0002", out)
        self.assertIn("author: claude-gen-b1", out)
        self.assertIn("no open slot", self.ibee("new", "--batch", "b1", ok=False).stderr)
        self.assertIn("id: ib-0003", self.ibee("new").stdout)  # reserved ids are never handed out twice
        plan = self.next()
        self.assertEqual(plan["ids"], ["ib-0001", "ib-0002"])  # reserved, not yet written
        self.assertEqual(plan["commands"], [])  # finish a reserved problem before reserving another
        self.assertIn("Write problems/ib-0001.yaml", plan["action"])

        for pid, variant in (("ib-0001", 0), ("ib-0002", 1)):
            self.write(fixture(pid, variant, author="claude-gen-b1", batch="b1"))
        self.assertEqual(self.next()["phase"], "verify")
        self.ibee("verify", "ib-0001", "ib-0002", ok=False)  # exit 1: reviews still missing
        plan = self.next()
        self.assertEqual((plan["phase"], plan["ids"]), ("rate", ["ib-0001", "ib-0002"]))
        self.assertEqual(plan["commands"], ["ibee review-run --batch b1 --block difficulty_review"])
        self.ibee("review-run", "--batch", "b1", "--block", "difficulty_review", env=RATED)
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
        self.assertEqual((self.next()["phase"], self.next()["ids"]), ("rate", ["ib-0003"]))
        self.rate("ib-0003")
        # the replacement's first review comes before anyone's second review
        self.assertEqual((self.next()["phase"], self.next()["ids"]), ("review-1", ["ib-0003"]))
        self.review("novelty_review", pid="ib-0003")
        plan = self.next()
        self.assertEqual((plan["phase"], plan["ids"]), ("review-2", ["ib-0001", "ib-0003"]))
        self.assertEqual(plan["commands"], ["ibee review-run --batch b1 --block final_audit"])
        for pid in ("ib-0001", "ib-0003"):
            self.review("final_audit", pid=pid)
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
        self.ibee("batch-start", "b2", "--count", "1", *SPEC, "--max-attempts", "1")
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
        self.ibee("batch-start", "b3", "--count", "1", *SPEC)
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
        self.assertIn(self.read("ib-0002")["checks"]["novelty"]["status"], ("pass", "adjudicate"))
        self.rate("ib-0002")
        plan = self.next("b3")
        self.assertEqual((plan["phase"], plan["ids"]), ("review-1", ["ib-0002"]))


    def test_invalid_review_is_a_fix_not_a_verify_loop(self):
        self.ibee("batch-start", "b4", "--count", "1", *SPEC)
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


class TimeLimitTest(CliCase):
    """A batch's --time-limit and a live test's time_limit_sec cap every problem's meta.est_time_sec, and the
    rest of the batch spec (audience, flavor, format, difficulty range) holds each problem to it."""

    def next(self, batch="tl") -> dict:
        return json.loads(self.ibee("next", batch, "--json").stdout)

    def start(self, limit="300", **over):
        spec = dict(zip(SPEC[::2], SPEC[1::2]), **{"--time-limit": limit},
                    **{f"--{k.replace('_', '-')}": v for k, v in over.items()})
        self.ibee("batch-start", "tl", "--count", "1", *[x for kv in spec.items() for x in kv])
        self.ibee("new", "--batch", "tl")
        self.write(fixture("ib-0001", 0, author="claude-gen-tl", batch="tl"))  # est 20 s, D1, college/practice

    def test_batch_start_needs_an_explicit_spec(self):
        r = self.ibee("batch-start", "x", "--count", "1", ok=False)
        for flag in ("--audience", "--flavor", "--format", "--time-limit", "--min-diff", "--max-diff"):
            self.assertIn(flag, r.stderr)
        spec = list(SPEC)
        spec[spec.index("--time-limit") + 1] = "5"
        self.assertIn("--time-limit is the round's limit", self.ibee("batch-start", "x", "--count", "1", *spec, ok=False).stderr)
        spec[spec.index("--time-limit") + 1] = "300"
        spec[spec.index("--min-diff") + 1] = "6"
        self.assertIn("1 <= min <= max <= 10", self.ibee("batch-start", "x", "--count", "1", *spec, ok=False).stderr)
        spec[spec.index("--min-diff") + 1] = "1"
        self.assertIn("0 <= min <= max <= count", self.ibee("batch-start", "x", "--count", "1", *spec, "--indefinite", "1", "2", ok=False).stderr)
        spec[spec.index("--flavor") + 1] = "mit-ish"
        self.ibee("batch-start", "x", "--count", "1", *spec, ok=False)  # flavor must be a known style
        spec[spec.index("--flavor") + 1] = "mit"
        out = self.ibee("batch-start", "x", "--count", "1", *spec).stdout
        self.assertIn("est_time_sec <= 300s per integral", out)
        spec_saved = yaml.safe_load((self.db / "batches" / "x.yaml").read_text())["spec"]
        self.assertEqual((spec_saved["time_limit_sec"], spec_saved["min_diff"], spec_saved["max_diff"]), (300, 1, 5))

    def test_over_the_limit_is_a_fix_before_any_review(self):
        self.start(limit="15")
        r = self.ibee("verify", "ib-0001", ok=False)
        self.assertIn("TIME       FAIL  meta.est_time_sec 20s is over the batch's 15s limit per integral", r.stdout)
        plan = self.next()
        self.assertEqual(plan["phase"], "fix")
        self.assertIn("TIME FAIL: meta.est_time_sec 20s is over the batch's 15s limit", plan["detail"]["ib-0001"])
        p = self.read()
        p["meta"]["est_time_sec"] = 15  # e.g. after making the problem shorter
        self.write(p)
        self.ibee("verify", "ib-0001", ok=False)  # reviews still missing
        self.assertIn("TIME       PASS", self.ibee("verify", "ib-0001", ok=False).stdout)
        self.assertEqual(self.next()["phase"], "rate")

    def test_metadata_outside_the_spec_is_a_fix(self):
        self.start(audience="high-school", min_diff="2")
        self.ibee("verify", "ib-0001", ok=False)
        why = self.next()["detail"]["ib-0001"]
        self.assertIn("SPEC FAIL: meta.audience is 'college'; the batch asks for 'high-school'", why)
        self.assertIn("SPEC FAIL: meta.difficulty 1 is outside the batch's D2-5", why)

    def test_shock_below_the_spec_is_a_fix(self):
        self.start(min_shock="3")
        p = self.read()
        for shock, fits in ((2, False), (3, True)):
            p["meta"]["shock_factor"] = shock
            self.write(p)
            self.ibee("verify", "ib-0001", ok=False)
            plan = self.next()
            self.assertEqual(plan["phase"], "rate" if fits else "fix")
            self.assertEqual("SPEC FAIL: meta.shock_factor 2 is below the batch's 3" in str(plan.get("detail")), not fits)

    def test_verify_never_promotes_a_problem_over_its_batch_limit(self):
        self.start(limit="300")
        self.review("novelty_review")
        self.review("final_audit")
        self.rate()
        p = self.read()
        p["meta"]["est_time_sec"] = 400  # raised after review, e.g. toward a rater's longer estimate
        self.write(p)
        r = self.ibee("verify", "ib-0001", ok=False)
        self.assertIn("TIME       FAIL", r.stdout)
        self.assertEqual(self.read()["status"], "draft")
        self.assertEqual(self.next()["phase"], "fix")
        p["meta"]["est_time_sec"] = 20
        self.write(p)
        self.ibee("verify", "ib-0001")
        self.assertEqual(self.read()["status"], "verified")
        p = self.read()
        p["meta"]["est_time_sec"] = 400  # an edit after promotion sends it back to fix as well
        self.write(p)
        plan = self.next()
        self.assertEqual(plan["phase"], "fix")
        self.assertIn("over the batch's 300s limit", plan["detail"]["ib-0001"])

    def test_the_raters_calibrated_time_must_fit_the_limit_too(self):
        self.start(limit="250")
        p = self.read()
        p["meta"]["est_time_sec"] = 200
        self.write(p)
        self.ibee("verify", "ib-0001", ok=False)
        self.rate(t=290)  # within the band around 200 s, but over the 250 s limit (no calibration: raw = calibrated)
        r = self.ibee("verify", "ib-0001", ok=False)
        self.assertIn("TIME       FAIL  the sealed rater's calibrated time 290s (raw 290s) is over the batch's 250s", r.stdout)
        self.assertEqual(self.read()["status"], "draft")
        plan = self.next()
        self.assertEqual(plan["phase"], "fix")
        self.assertIn("a shorter version is a new problem, so reject this one", plan["detail"]["ib-0001"])
        path = self.db / "tests" / "f.yaml"  # the test side applies the same rule
        path.write_text(yaml.safe_dump({"title": "F", "style": "live", "format": "practice", "time_limit_sec": 250, "problems": ["ib-0001"]}))
        self.assertIn("rater's calibrated time 290s", self.ibee("render", "f", "--tex-only", ok=False).stderr)

    def test_the_write_step_names_the_raters_time_ceiling(self):
        (self.tmp / "calibration.json").write_text(json.dumps({"alpha": math.log(2), "beta": 1.0}))  # calibrated = 2 x raw
        self.ibee("batch-start", "c", "--count", "1", *SPEC)
        self.assertIn("a problem it times above about 150s raw fails", self.next("c")["action"])

    def test_live_test_needs_a_limit_and_every_problem_must_fit_it(self):
        self.write(fixture("ib-0001", 0))
        self.review("novelty_review")
        self.review("final_audit")
        self.rate()
        self.ibee("verify", "ib-0001")
        test = {"title": "F", "style": "live", "format": "practice", "problems": ["ib-0001"]}
        path = self.db / "tests" / "f.yaml"
        path.write_text(yaml.safe_dump(test))
        out = self.ibee("test-next", "f").stdout
        self.assertIn("next: spec", out)
        self.assertIn("a live test needs time_limit_sec", out)
        self.assertIn("a live test needs time_limit_sec", self.ibee("render", "f", ok=False).stderr)
        path.write_text(yaml.safe_dump({**test, "time_limit_sec": 15}))
        out = self.ibee("test-next", "f").stdout
        self.assertIn("next: select", out)
        self.assertIn("ib-0001: meta.est_time_sec 20s is over the round's 15s limit per integral", out)
        self.assertIn("not ready  ib-0001", self.ibee("test-stats", "f").stdout)
        self.assertIn("over the round's 15s limit", self.ibee("render", "f", ok=False).stderr)
        path.write_text(yaml.safe_dump({**test, "time_limit_sec": 300}))
        self.assertIn("next: render", self.ibee("test-next", "f").stdout)
        self.assertIn("limit 300s per integral, longest est 20s", self.ibee("test-stats", "f").stdout)
        self.ibee("render", "f", "--tex-only")
        tex = (self.tmp / "out" / "f" / "f.tex").read_text()
        self.assertIn("time limit 5:00", tex)  # slides show the round's limit, never the estimate
        self.assertNotIn("suggested time", tex)
        written = self.db / "tests" / "w.yaml"
        written.write_text(yaml.safe_dump({"title": "W", "style": "written", "format": "practice", "problems": ["ib-0001"]}))
        self.assertIn("next: render", self.ibee("test-next", "w").stdout)  # written tests need no per-integral limit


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
            {"title": "T", "style": "written", "format": "practice", "problems": ["ib-0001"], "spares": ["ib-0002"]}))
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


    def test_live_slides_show_the_clock_and_open_each_group(self):
        for i, v in ((1, 0), (2, 1)):
            self.ready(f"ib-000{i}", v)
        def test_file(**extra):
            (self.db / "tests" / "g.yaml").write_text(yaml.safe_dump(
                {"title": "G", "style": "live", "format": "practice", "time_limit_sec": 900,
                 "problems": ["ib-0001", "ib-0002"], **extra}))
        out = lambda: self.ibee("test-next", "g").stdout
        for bad, why in (({"clock_sec": 901}, "clock_sec"), ({"clock_sec": "2:00"}, "clock_sec"), ({"clock_sec": True}, "clock_sec"),
                         ({"groups": 3}, "groups must be"), ({"groups": 1}, "groups must be"), ({"groups": "two"}, "groups must be"),
                         ({"matches": 3}, "matches must be"), ({"matches": 2, "groups": 2}, "not both")):
            test_file(**bad)
            self.assertIn("next: spec", out(), bad)
            self.assertIn(why, out())
            self.assertIn(why, self.ibee("render", "g", "--tex-only", ok=False).stderr)
        test_file(clock_sec=120, groups=2)
        self.assertIn("next: render", out())
        self.ibee("render", "g", "--tex-only")
        tex = (self.tmp / "out" / "g" / "g.tex").read_text()
        body = tex[tex.index(r"\begin{document}"):]
        self.assertEqual(body.count("time limit 2:00"), 2)
        self.assertNotIn("time limit 15:00", body)
        places = [body.index(x) for x in (r"\groupdivider{Group 1}{Problem 1}", "{Problem 1}{", r"\groupdivider{Group 2}{Problem 2}", "{Problem 2}{")]
        self.assertEqual(places, sorted(places))
        test_file()                                      # neither set: one run of problems, showing the limit itself
        self.ibee("render", "g", "--tex-only")
        body = (self.tmp / "out" / "g" / "g.tex").read_text().split(r"\begin{document}")[1]
        self.assertEqual((body.count("time limit 15:00"), body.count(r"\groupdivider")), (2, 0))
        test_file(matches=2)
        self.ibee("render", "g", "--tex-only")
        body = (self.tmp / "out" / "g" / "g.tex").read_text().split(r"\begin{document}")[1]
        self.assertLess(body.index(r"\groupdivider{Match 2}{Problem 1}"), body.index("{Match 2, Problem 1}{"))


    def test_backups_are_marked_used_only_on_request(self):
        for i, v in ((1, 0), (2, 1)):
            self.ready(f"ib-000{i}", v)
        (self.db / "tests" / "b.yaml").write_text(yaml.safe_dump(
            {"title": "B", "style": "live", "format": "practice", "time_limit_sec": 900, "problems": ["ib-0001"], "spares": ["ib-0002"]}))
        used = lambda: [(p["status"], p.get("used_in")) for p in (self.read("ib-0001"), self.read("ib-0002"))]
        self.assertIn("goes with --mark-used", self.ibee("render", "b", "--tex-only", "--with-backups", ok=False).stderr)
        self.ibee("render", "b", "--tex-only", "--mark-used")
        self.assertEqual(used(), [("used", ["b"]), ("verified", None)])
        self.ibee("render", "b", "--tex-only", "--mark-used", "--with-backups")
        self.assertEqual(used(), [("used", ["b"]), ("used", ["b"])])      # the main problem is not listed twice


class KeyLayoutTest(unittest.TestCase):
    def test_a_condition_is_never_followed_by_an_equals_sign(self):
        sys.path.insert(0, str(ROOT / "harness"))
        import ibee
        p = {"id": "x", "kind": "definite", "answer": "3", "statement": r"\int_0^1 f(x)\,dx,\quad \text{where } f(0)=1"}
        self.assertNotIn(r"=1 = \boxed", ibee._key_item(p, False, False))
        self.assertIn(r"\textbf{Answer:} $\displaystyle \boxed{3}$", ibee._key_item(p, False, False))
        self.assertIn(r"dx = \boxed{3}$", ibee._key_item({**p, "statement": r"\int_0^1 9x^2\,dx"}, False, False))

    def test_a_condition_can_move_to_lines_of_its_own(self):
        sys.path.insert(0, str(ROOT / "harness"))
        import ibee
        lines = ibee.statement_lines
        self.assertEqual(lines(r"\int_0^1 9x^2\,dx"), [[r"\int_0^1 9x^2\,dx"]])
        self.assertEqual(lines(r"\int x\,dx,\qquad x>0")[1:], [[r"\int x\,dx,", "x>0"]])
        # a space inside brackets, braces or an environment is not a break
        for s in (r"\int\left(x\quad y\right)dx", r"\int\sqrt{x\quad y}\,dx", r"\int\begin{cases}1,\quad x>0\end{cases}dx"):
            self.assertEqual(lines(s), [[s]])
        # the condition itself breaks between two conditions or after a run of words, never inside a list of names
        self.assertEqual(lines(r"\int h\,dx,\quad\text{where } p,q\text{ stand for any two numbers } k\text{ with } k^2=9")[2][1:],
                         [r"\text{where } p,q\text{ stand for any two numbers }", r"k\text{ with } k^2=9"])
        self.assertEqual(lines(r"\int h\,dx,\quad h(5)=2,\text{ and nothing else is known}")[2][1:], ["h(5)=2,", r"\text{and nothing else is known}"])
        self.assertEqual(len(lines(r"\int a\,dx,\quad\text{where } a,b>0")), 2)

    def test_a_long_statement_keeps_its_size_on_the_slide_and_fits_the_key(self):
        if not shutil.which("latexmk"):
            self.skipTest("latexmk not installed")
        sys.path.insert(0, str(ROOT / "harness"))
        import ibee
        words = r"\int_0^1 h(x)\,dx,\quad\text{where } h(x)\text{ stands for the largest of these four different numbers: } 2+x,\ 3-x,\ \sqrt{x^2+x+4},\ 1"
        ps = [{"id": "ib-0001", "kind": "definite", "answer": "3", "statement": s} for s in (words, r"\int_0^1 h(x)\,dx,\quad\text{where } h(x)=x")]
        out, ibee.OUT = ibee.OUT, Path(tempfile.mkdtemp())
        try:
            ibee.render("T", ps, "live", "t")
            self.assertEqual(json.loads((ibee.OUT / "t" / "t.layout.json").read_text())["overfull"], [])
            pages = subprocess.run(["pdftotext", "-layout", ibee.OUT / "t" / "t.pdf", "-"], capture_output=True, text=True).stdout.split("\f")
        finally:
            shutil.rmtree(ibee.OUT); ibee.OUT = out
        row = lambda page, word: next((i for i, l in enumerate(page.splitlines()) if word in l), None)
        self.assertNotEqual(row(pages[1], "dx"), row(pages[1], "where"))      # too long for one line: the condition moves down
        self.assertIsNotNone(row(pages[2], "where"))
        self.assertEqual(row(pages[2], "dx"), row(pages[2], "where"))         # short: still one line

    def test_every_match_starts_again_at_problem_1(self):
        sys.path.insert(0, str(ROOT / "harness"))
        import ibee
        ps = [{"id": f"ib-000{i}", "kind": "definite", "answer": str(i), "statement": rf"\int_0^{i} dx"} for i in range(1, 6)]
        out, ibee.OUT = ibee.OUT, Path(tempfile.mkdtemp())
        try:
            tex = ibee.render("M", ps[:4], "live", "m", spares=ps[4:], matches=2, compile_pdf=False).read_text()
        finally:
            shutil.rmtree(ibee.OUT); ibee.OUT = out
        slides, key = tex.split(r"\begin{document}")[1].split("Answers and Solutions")
        places = [slides.index(x) for x in (r"\groupdivider{Match 1}{Problems 1--2}", "{Match 1, Problem 1}{", "{Match 1, Problem 2}{",
                                            r"\groupdivider{Match 2}{Problems 1--2}", "{Match 2, Problem 1}{", "{Match 2, Problem 2}{", "{Backup 1}{")]
        self.assertEqual(places, sorted(places))
        self.assertEqual(slides.count(r"\liveproblem{"), 5)
        parts = key.split(r"\begin{enumerate}")           # one list per match, each under its heading and counting from 1, then the backups
        self.assertEqual([p.count(r"\item ") for p in parts], [0, 2, 2, 1])
        for part, heading in zip(parts, ("Match 1}", "Match 2}", "Backup problems}")):
            self.assertIn(heading, part)

    def test_straight_quotes_print_as_opening_and_closing_marks(self):
        sys.path.insert(0, str(ROOT / "harness"))
        import ibee
        p = {"statement": r"\int_0^1 9x^2\,dx", "answer": "3", "kind": "definite",
             "solution": '"Same base", said twice: "$x^2$ here" and ("there"). An accent: M\\"obius.'}
        self.assertIn("``Same base'', said twice: ``$x^2$ here'' and (``there''). An accent: M\\\"obius.",
                      ibee._key_item(p, True, False))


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
