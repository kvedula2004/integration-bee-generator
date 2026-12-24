"""Gate tests for harness/ibee.py: run the real CLI against a throwaway database.

Run from the repo root:  .venv/bin/python -m unittest discover -s harness/tests -v
The private database (problems/) is never touched: IBEE_DB, IBEE_ARCHIVE and IBEE_OUT point at a
temporary directory for every test.
"""
from __future__ import annotations

import json
import shutil
import stat
import sys
import unittest
from pathlib import Path

import yaml

from support import FIXTURE, SPEC, CliCase


class GateTest(CliCase):
    def verified_fixture(self):
        self.write(dict(FIXTURE))
        self.ibee("verify", "ib-0001", ok=False)  # nothing is reviewed or rated yet
        self.assertEqual(self.read()["status"], "draft")
        self.review("novelty_review")
        self.review("final_audit")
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
            {"title": "T", "style": "written", "format": "practice", "problems": ["ib-0001"]}))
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
        self.ibee("verify", "ib-0001", ok=False)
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



READABLE = (r"\textbf{Key idea.} Integrate term by term." "\n"
            r"\begin{steps}" "\n"
            r"\item Split the integrand: \[ \frac{x^3+5x}{7}=\frac{x^3}{7}+\frac{5x}{7}. \]" "\n"
            r"\item Integrate each piece from $1$ to $2$: \[ \frac{1}{7}\cdot\frac{15}{4}+\frac{5}{7}\cdot\frac{3}{2}=\frac{45}{28}. \]" "\n"
            r"\end{steps}" "\n"
            r"So the integral is $\dfrac{45}{28}$." "\n"
            r"\textit{Why it's legal.} The integrand is a polynomial, so nothing can go wrong.")


class PrintedSumTest(unittest.TestCase):
    """sympy's own numeric code crashes on a sum that ends at floor(x) or infinity, and on every product."""

    def check(self, integrand, lower, upper, answer, **more):
        sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
        import ibee
        return ibee.verify_problem({"statement": r"\int f(x)\,dx", "verification": {
            "method": "definite", "var": "x", "integrand": integrand, "lower": lower, "upper": upper, "answer": answer, **more}})

    def test_sums_and_products_are_evaluated(self):
        for args, more in ((("Sum(x**k/factorial(k),(k,0,oo))", "0", "1", "E-1"), {}),
                           (("Sum(x**k*3**(-k),(k,0,oo))", "0", "1", "3*log(Rational(3,2))"), {}),      # 3**(-k) at full precision
                           (("Sum(k,(k,0,floor(x)))", "0", "4", "10"), {"breakpoints": ["1", "2", "3"]}),
                           (("Sum(Sum(x**j,(j,0,k)),(k,0,2))", "0", "1", "Rational(13,3)"), {}),        # an end that is another index
                           (("Product(cos(k*x),(k,1,3))", "0", "2*pi", "pi/2"), {}),
                           (("Product(1+x**(2**k),(k,0,oo))", "0", "Rational(1,2)", "log(2)"), {})):
            self.assertEqual(self.check(*args, **more)[0], "pass", args)

    def test_a_wrong_answer_still_fails(self):
        self.assertEqual(self.check("Sum(x**k/factorial(k),(k,0,oo))", "0", "1", "E-2")[0], "fail")

    def test_what_cannot_be_added_up_never_passes(self):
        for f, upper in (("Sum(1/(k**2+x),(k,1,oo))", "1"), ("Sum((-1)**k*exp(-k*x),(k,0,floor(x)))", "oo")):
            status, msg = self.check(f, "0", upper, "1")
            self.assertIn(status, ("unstable", "error"))
            self.assertRegex(msg, "too slowly|too many terms")


class SolutionFormatTest(CliCase):
    """Readable solutions: lint and verify warn (never block) on a draft without a Key idea line and numbered
    steps, and refuse a solution that would break the PDF."""

    def test_unreadable_draft_warns_but_is_not_blocked(self):
        self.write(dict(FIXTURE))  # its solution is one plain line
        r = self.ibee("lint", "ib-0001")  # exit 0: warnings only
        self.assertIn("warn: solution has no \\textbf{Key idea.} line", r.stdout)
        self.assertIn("warn: solution has fewer than 2 numbered steps", r.stdout)
        self.assertIn("1 files, 0 issues, 2 warnings", r.stdout)
        self.assertIn("SOLUTION   WARN", self.ibee("verify", "ib-0001", ok=False).stdout)
        (self.db / "ib-0001.yaml").unlink()  # so the batch reserves ib-0001 again
        self.ibee("batch-start", "sw", "--count", "1", *SPEC)
        self.assertIn("reserved ib-0001", self.ibee("new", "--batch", "sw").stdout)
        self.write(dict(FIXTURE, batch="sw"))
        self.ibee("verify", "ib-0001", ok=False)
        self.assertIn("next: rate", self.ibee("next", "sw").stdout)  # a warning is not a fix
        self.write(dict(FIXTURE, solution=READABLE))
        r = self.ibee("lint", "ib-0001")
        self.assertNotIn("warn:", r.stdout)
        self.write(dict(FIXTURE, status="verified"))  # stored problems are not re-checked for format
        self.assertNotIn("warn:", self.ibee("lint", "ib-0001").stdout)

    def test_a_solution_that_would_break_the_pdf_is_a_lint_error(self):
        broken = READABLE.replace(r"\end{steps}", "").replace(r"\]", "", 1)
        self.write(dict(FIXTURE, solution=broken))
        r = self.ibee("lint", "ib-0001", ok=False)
        self.assertIn("solution: \\begin{steps} and \\end{steps} do not balance", r.stdout)
        self.assertIn("solution: \\[ and \\] do not balance", r.stdout)
        self.write(dict(FIXTURE, solution="Cost \\$5 and $x$ then $y"))
        self.assertIn("odd number of $ signs", self.ibee("lint", "ib-0001", ok=False).stdout)

    def test_readable_solutions_compile_in_every_template(self):
        if not shutil.which("latexmk"):
            self.skipTest("latexmk not installed")
        self.write(dict(FIXTURE, solution=READABLE))
        self.review("novelty_review")
        self.review("final_audit")
        self.rate()
        self.ibee("verify", "ib-0001")
        for style in ("written", "live", "calibration"):
            self.ibee("render", "--ids", "ib-0001", "--style", style, "--out", f"s-{style}", "--time-limit", "60")
            self.assertTrue((self.tmp / "out" / f"s-{style}" / f"s-{style}.pdf").exists())
            self.assertIn(r"\begin{steps}", (self.tmp / "out" / f"s-{style}" / f"s-{style}.tex").read_text())
            layout = json.loads((self.tmp / "out" / f"s-{style}" / f"s-{style}.layout.json").read_text())
            self.assertEqual(layout["overfull"], [])

    def test_a_formula_running_off_the_page_is_placed_at_its_problem(self):
        if not shutil.which("latexmk"):
            self.skipTest("latexmk not installed")
        wide = READABLE.replace(r"\end{steps}", r"\item Wide: \[ " + "+".join([r"\frac{x^{2}}{1+x^{4}}"] * 14)
                                + r" \] \end{steps}")
        self.write(dict(FIXTURE, solution=wide))
        self.review("novelty_review")
        self.review("final_audit")
        self.rate()
        self.ibee("verify", "ib-0001")
        r = self.ibee("render", "--ids", "ib-0001", "--style", "live", "--out", "w", "--time-limit", "60")
        self.assertIn("layout: overfull by", r.stderr)
        boxes = json.loads((self.tmp / "out" / "w" / "w.layout.json").read_text())["overfull"]
        self.assertTrue(boxes)
        self.assertEqual({b["where"] for b in boxes}, {"key entry ib-0001"})


if __name__ == "__main__":
    unittest.main()
