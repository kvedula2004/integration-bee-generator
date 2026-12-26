"""The matching engine: disguised copies of real problems are recognized, different problems are not.

Every statement here is public (MIT and UK Integration Bee papers) or made up for the test.
"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np  # noqa: E402

import dedupe  # noqa: E402
import texmath  # noqa: E402

TANH = r"\int_0^\infty \frac{\tanh x}{x\cosh 2x}\,dx"   # MIT 2023, Semifinal 2, Problem 3: once handed out as new
KNOWN = {
    "mit-2023-sf2-3": TANH,
    "mit-2018-q-17": r"\int \frac{dx}{(1+x^2)^{3/2}}",
    "sine-power": r"\int_0^{\pi/2} \frac{\sin^{2018} x}{\sin^{2018}x+\cos^{2018}x}\,dx",
    "log-quadratic": r"\int_0^\infty \frac{dx}{(x+1)\left(\log^2 x+\pi^2\right)}",
    "trig-product": r"\int \sin^4 x\cos^4 x(\cos x+\sin x)(\cos x-\sin x)\,dx",
    "two-integrals": r"\int_0^1 \frac{\ln(1+x)}{1+x^2}\,dx + \int_0^1 \frac{\arctan x}{1+x}\,dx",
    "general-n": r"\lim_{n\to\infty} n\int_0^1 (1-x^3)^n\,dx",
    "short": r"\int_0^1 \frac{dx}{1+x^2}",
}
INDEX = None


def index():
    global INDEX
    if INDEX is None:
        INDEX = dedupe.Index([{"src": k, "statement": s} for k, s in KNOWN.items()],
                             [dedupe.analyze(s) for s in KNOWN.values()])
    return INDEX


def hits(statement: str) -> dict:
    found = dedupe.analyze(statement)
    assert found, f"not readable: {statement}"
    return {h.src: h for h in dedupe.compare(index(), statement, found, [a["value"] for a in found if a["value"]])}


class RealMisses(unittest.TestCase):
    """The two copies that passed every gate before this engine existed."""

    def test_a_verbatim_copy_is_blocked(self):
        for s in (TANH, r"\int_{0}^{\infty}\dfrac{\tanh(t)}{t\,\cosh(2t)}\;\mathrm{d}t"):
            self.assertEqual(hits(s)["mit-2023-sf2-3"].level, "block", s)

    def test_a_generalized_exponent_goes_to_the_reviewers(self):
        """The same one-line trick with 2 made into 50: too short a formula to block by code, so it must be shown."""
        s = r"\int_0^1 \frac{dx}{(1+x^{50})^{51/50}}"
        self.assertEqual(hits(s)["mit-2018-q-17"].level, "adjudicate")


class Disguises(unittest.TestCase):
    def blocked(self, src, *statements):
        for s in statements:
            h = hits(s).get(src)
            self.assertIsNotNone(h, f"missed: {s}")
            self.assertEqual(h.level, "block", f"{s}: {h}")

    def test_substitutions_of_the_copied_problem(self):
        self.blocked("mit-2023-sf2-3",
                     r"\int_0^\infty \frac{\tanh 3x}{x\cosh 6x}\,dx",                                # x -> 3x
                     r"\int_0^\infty \frac{\tanh(1/x)}{x\cosh(2/x)}\,dx",                            # x -> 1/x
                     r"\int_0^\infty \frac{\tanh(x^2)}{x\cosh(2x^2)}\,dx",                           # x -> x^2
                     r"\int_1^\infty \frac{x^2-1}{x^2+1}\cdot\frac{2x}{(x^4+1)\ln x}\,dx",           # x -> ln x, simplified
                     r"\int_{-\infty}^{\infty} \frac{\tanh(e^x)}{\cosh(2e^x)}\,dx",                  # x -> e^x
                     r"\int_{-\infty}^{\infty} \frac{\tanh x}{x\cosh 2x}\,dx")                       # the even extension

    def test_a_changed_year_is_blocked(self):
        self.blocked("sine-power", r"\int_0^{\pi/2} \frac{\sin^{2026} x}{\sin^{2026}x+\cos^{2026}x}\,dx")

    def test_an_indefinite_problem_is_matched_without_bounds(self):
        self.blocked("trig-product", r"\int \sin^4(3x)\cos^4(3x)\left(\cos^2(3x)-\sin^2(3x)\right)dx",
                     r"\int \frac{x^4(1-x^2)}{(1+x^2)^6}\,dx")                                       # x -> tan x

    def test_new_bounds_do_not_hide_an_integrand(self):
        self.blocked("log-quadratic", r"\int_1^e \frac{dx}{(x+1)(\pi^2+\ln^2 x)}")

    def test_one_half_of_a_two_integral_statement(self):
        self.blocked("two-integrals", r"\int_0^1 \frac{\arctan x}{1+x}\,dx")

    def test_a_general_exponent_against_a_printed_one(self):
        self.assertIn("general-n", hits(r"\int_0^1 (1-x^3)^{2026}\,dx"))


    def test_tails_that_die_out_slowly(self):
        """x -> ln x or e^x turns a power tail into a logarithmic one, which plain quadrature never finishes."""
        for known, copy in ((r"\int_0^\infty \frac{1}{(1+x)(1+(\ln x)^2)}\,dx", r"\int_{-\infty}^{\infty} \frac{e^x}{(1+e^x)(1+x^2)}\,dx"),
                            (r"\int_0^\infty \frac{\sqrt[3]{x}}{1+x^2}\,dx", r"\int_1^\infty \frac{\sqrt[3]{\ln x}}{x(\ln^2 x+1)}\,dx"),
                            (r"\int_1^\infty \ln\left(1+\frac{1}{x}\right)-\frac{1}{x+1}\,dx",
                             r"\int_0^\infty e^x\ln(1+e^{-x})-\frac{e^x}{e^x+1}\,dx"),
                            (r"\int_0^\infty \frac{d}{dx}\left[e^{1+x-x^2}\right]dx", r"\int_0^\infty (1-2x)e^{1+x-x^2}\,dx")):
            a, b = dedupe.analyze(known), dedupe.analyze(copy)
            index = dedupe.Index([{"src": "k", "statement": known, "tier": "bee"}], [a])
            self.assertAlmostEqual(a[0]["value"], b[0]["value"], 10, copy)
            self.assertIn("block", [h.level for h in dedupe.compare(index, copy, b, [])], copy)


class NotTheSame(unittest.TestCase):
    def test_a_shared_standard_kernel_is_not_a_copy(self):
        """Both are du/u^3 after one substitution; that is a familiar trick, not the same problem."""
        known = [r"\int_1^4 \frac{6}{\sqrt{x}\,(1+\sqrt{x})^3}\,dx", r"\int_1^2 \frac{dx}{x^3}"]
        index = dedupe.Index([{"src": f"k{i}", "statement": s, "tier": "bee"} for i, s in enumerate(known)], [dedupe.analyze(s) for s in known])
        s = r"\int_0^{\pi/2} \frac{18\cos x}{(1+\sin x)^3}\,dx"
        self.assertNotIn("block", [h.level for h in dedupe.compare(index, s, dedupe.analyze(s), [])])

    def test_one_family_cannot_fill_the_line_up(self):
        many = [dedupe.Hit("adjudicate", "fingerprint", f"f{i}", "", "", 3, group=i, family="f") for i in range(30)]
        shown = dedupe.lineup([*many, dedupe.Hit("adjudicate", "structure", "other", "", "", 1, group="o")])
        self.assertEqual([h.src for h in shown], ["f0", "f1", "f2", "other"])
        self.assertEqual(shown[0].more, 27)

    def test_nearby_but_different_problems_pass(self):
        for s in (r"\int_0^\infty \frac{\tanh x}{x\cosh^2 x+x}\,dx", r"\int_0^1 \frac{x\,\ln(1+x)}{(1+x^2)\sqrt{1-x^2}}\,dx",
                  r"\int_0^{\pi} \frac{x\sin x}{1+\cos^2 x+\sin^4 x}\,dx"):
            self.assertEqual([h for h in hits(s).values() if h.level == "block"], [], s)

    def test_a_small_formula_goes_to_the_reviewers_instead(self):
        h = hits(r"\int_0^2 \frac{dx}{1+x^2}")["short"]
        self.assertEqual(h.level, "adjudicate")

    def test_a_constant_integrand_has_no_fingerprint(self):
        self.assertEqual([a["rows"] for a in dedupe.analyze(r"\int_0^1 5\,dx")], [])

    def test_a_plain_power_never_blocks(self):
        for s in (r"\int_0^3 (2x+1)\,dx", r"\int_0^2 x^5\,dx"):
            self.assertEqual([h for h in hits(s).values() if h.level == "block"], [], s)


class Problems(unittest.TestCase):
    def problem(self, statement, **v):
        return {"id": "ib-9001", "statement": statement, "verification": {"var": "x", **v}}

    def test_the_answer_check_is_compared_too(self):
        """A statement in words cannot hide the integrand its own answer check evaluates."""
        p = self.problem(r"\text{Evaluate the area under } y=\frac{\tanh x}{x\cosh 2x}\text{ for }x>0",
                         method="definite", integrand="tanh(x)/(x*cosh(2*x))", lower="0", upper="oo", answer="log(2)")
        self.assertEqual(dedupe.check_problem(p, index()).status, "block")

    def test_a_known_integrand_cannot_hide_behind_its_series(self):
        known = r"\int_0^{1/2} \frac{\ln(1+x)}{(1+x)\sqrt{1+x^3}}\,dx"
        index = dedupe.Index([{"src": "k", "statement": known, "tier": "bee"}], [dedupe.analyze(known)])
        p = self.problem(r"\int_0^{1/2} \frac{\sum_{k=1}^{\infty}\frac{(-1)^{k+1}x^k}{k}}{(1+x)\sqrt{1+x^3}}\,dx", method="definite", lower="0",
                         upper="Rational(1,2)", integrand="Sum((-1)**(k+1)*x**k/k,(k,1,oo))/((1+x)*sqrt(1+x**3))", answer="0")
        self.assertEqual(dedupe.check_problem(p, index).status, "block")
        for series, plain in (("Sum(x**k/k,(k,1,oo))", "-log(1 - x)"), ("Product(cos(k*x),(k,1,2))", "cos(x)*cos(2*x)"),
                              ("Sum(x**(k**2),(k,0,oo))", None)):     # no closed form: compared as printed
            self.assertEqual(dedupe.summed(series), plain)

    def test_a_closed_form_with_thousands_of_digits_does_not_stop_the_check(self):
        """Python refuses to write out an integer of more than 4300 digits; the printed form is still compared."""
        hidden = "Sum(x**k,(k,0,3))**0*2026**2026"
        self.assertIsNone(dedupe.summed(hidden))
        p = self.problem(r"\int_0^{\infty} \frac{\tanh x}{x\cosh 2x}\,dx", method="definite", lower="0", upper="1", integrand=hidden, answer="1")
        self.assertEqual(dedupe.check_problem(p, index()).status, "block")

    def test_what_cannot_be_read_is_not_waved_through(self):
        self.assertEqual(dedupe.check_problem(self.problem(r"\text{Find the integral.}"), index()).status, "uncheckable")

    def test_a_problem_is_not_compared_with_itself(self):
        s = r"\int_0^1 \frac{x^2\,e^{x}}{(x^3+2)\sqrt{1+x}}\,dx"
        me, twin = {"id": "ib-9001", "statement": s}, {"id": "ib-9002", "statement": s.replace("x", "u").replace("e^{u}", "e^{u}")}
        self.assertNotEqual(dedupe.check_problem(me, index(), dedupe.database_index([me])).status, "block")
        self.assertEqual(dedupe.check_problem(me, index(), dedupe.database_index([me, twin])).status, "block")

    def test_the_lineup_is_short_and_ordered(self):
        r = dedupe.check_problem(self.problem(TANH), index())
        self.assertLessEqual(len(r.lineup), dedupe.LINEUP)
        self.assertEqual(r.lineup[0].src, "mit-2023-sf2-3")


class Reading(unittest.TestCase):
    def test_powers_of_functions(self):
        import sympy as sp
        x = dedupe.X
        for s, want in ((r"\int \log^2 x\,dx", sp.log(x) ** 2), (r"\int \log{\left(x\right)}^{2}\,dx", sp.log(x) ** 2),
                        (r"\int (\ln(x))^2\,dx", sp.log(x) ** 2), (r"\int \sin^{-1} x\,dx", sp.asin(x)),
                        (r"\int \operatorname{acot}{\left(x\right)}\,dx", sp.acot(x)),
                        (r"\int \sin 2x\cos x\,dx", sp.sin(2 * x) * sp.cos(x))):
            self.assertEqual(sp.simplify(texmath.parse_integral(s).f - want), 0, s)




class SameFunctionIsNotSameProblem(unittest.TestCase):
    """Found in the first live run: new problems were blocked by the drill they end in."""

    def level(self, known: list[str], new: str) -> list[str]:
        ix = dedupe.Index([{"src": str(k), "statement": s} for k, s in enumerate(known)], [dedupe.analyze(s) for s in known])
        found = dedupe.analyze(new)
        return [h.level for h in sorted(dedupe.compare(ix, new, found, []), key=lambda h: h.src)]

    def test_a_problem_that_ends_in_a_drill_is_not_the_drill(self):
        new = r"\int \left(\sin 3x\cos x-\cos 3x\sin x\right)\left(\cos^2 5x+\sin^2 5x\right)dx"
        self.assertEqual(self.level([r"\int \sin 2x\,dx"], new), ["adjudicate"])

    def test_nor_is_another_long_way_to_the_same_drill(self):
        new = r"\int \left(\sin 3x\cos x-\cos 3x\sin x\right)\left(\cos^2 5x+\sin^2 5x\right)dx"
        other = r"\int \frac{2\tan x}{1+\tan^2 x}\cdot\frac{1+\cos^2 7x+\sin^2 7x}{2}\,dx"
        self.assertNotIn("block", self.level([r"\int \sin 2x\,dx", other], new))

    def test_functions_must_agree_on_every_range(self):
        """Above 1 the 60th power hides everything else."""
        self.assertNotIn("block", self.level([r"\int \left(x^{60}+\frac{3}{(x^2+2)(x+5)}\right)dx"],
                                             r"\int \left(x^{60}-\frac{7\cos x}{(x^3+4)}\right)dx"))

    def test_the_outline_of_a_series_proves_nothing(self):
        self.assertNotIn("block", self.level([r"\int_0^1 \sum_{n=0}^{\infty}\left(\frac{x^n}{(2n)!}+\frac{x^{2n}}{n!}\right)dx"],
                                             r"\int_0^1 \sum_{n=0}^{\infty}\left(\frac{x^{3n}}{(n+1)!}+\frac{x^{n^2}}{(n+4)!}\right)dx"))

    def test_two_new_problems_may_share_a_standard_kernel(self):
        """Among a few siblings a kernel looks rare, so the bank says whether it is one."""
        kernel, rare = r"\int_0^1 x^4\,dx", r"\int_0^3 \frac{\ln(1+x)}{(x+2)\sqrt{x+7}}\,dx"
        bank = dedupe.Index([{"src": "drill", "statement": kernel}], [dedupe.analyze(kernel)])
        def level(old, new):
            ix = dedupe.Index([{"src": "sibling", "statement": old}], [dedupe.analyze(old)])
            return [[h.level for h in dedupe.compare(ix, new, dedupe.analyze(new), [], bank=b)] for b in (None, bank)]
        self.assertEqual(level(r"\int_0^{\pi/2} \sin^4 x\cos x\,dx", r"\int_0^1 \frac{(e^x-1)^4 e^x}{(e-1)^5}\,dx"), [["block"], ["adjudicate"]])
        copy = r"\int_0^{\sqrt3} \frac{2x\ln(1+x^2)}{(x^2+2)\sqrt{x^2+7}}\,dx"
        self.assertEqual(level(rare, copy), [["block"], ["block"]])

    def test_a_map_that_folds_the_range_is_no_substitution(self):
        """x^2 sends every even hump to the same row of ones, and so does cos x with any whole period."""
        self.assertNotIn("block", self.level([r"\int_0^{2\pi} (1+2\cos x)(3+\cos 3x)\cos 4x\,dx"], r"\int (x\cos x+7\sin x)\,dx"))
        rows = dedupe.fingerprint_rows(np.linspace(-1, 1, 11)[1:-1])
        self.assertNotIn("x^2", rows)
        self.assertIn("x^3", rows)

    def test_an_area_squeezed_into_a_spike_says_nothing(self):
        self.assertEqual(dedupe._rows(0.001 + 1e-9 * dedupe.LEVELS ** 2, "between zeros"), [])
        self.assertTrue(dedupe._rows(0.001 + dedupe.LEVELS ** 2, "between zeros"))

    def test_a_substantial_function_in_other_clothes_is_still_blocked(self):
        self.assertEqual(self.level([r"\int \frac{\ln(1+x)\,\arctan x}{(1+x)\sqrt{x+3}}\,dx"],
                                    r"\int \frac{(1-x)\ln(1+x)\arctan x}{(1-x^2)\sqrt{x+3}}\,dx"), ["block"])


class Numbers(unittest.TestCase):
    def one(self, tex):
        return dedupe.analyze_integral(texmath.parse_integral(tex), True)

    def test_odd_roots_of_negative_numbers_are_real(self):
        self.assertAlmostEqual(self.one(r"\int_{-1}^{1} (1+\sqrt[3]{x})^3\,dx")["value"], 5.6, places=9)

    def test_the_size_of_a_half_power_has_a_fingerprint(self):
        a = self.one(r"\int_0^{1/2} \frac{1}{\left|(x-1)^{\frac{3}{2}}\right|}\,dx")
        self.assertAlmostEqual(a["value"], 2 * (2 ** 0.5 - 1), places=9)
        self.assertTrue(a["rows"])

    def test_a_year_in_a_power_does_not_stop_the_analysis(self):
        a = dedupe.analyze("", {"integrand": "frac(2031*x)*(3*cos(2*pi*x))**2031", "lower": "0", "upper": "1"}, "x", True)
        self.assertTrue(any("small case" in label for label, *_ in a[0]["rows"]))

    def test_a_named_function_is_not_a_product(self):
        for tex in (r"\int_7^{20} \nu(x)\,dx", r"\int_0^1 f(2x)\,dx", r"\int_0^1 g(t)\,dt"):
            with self.assertRaises(texmath.TexError, msg=tex):
                texmath.parse_integral(tex)
        self.assertEqual(str(texmath.parse_integral(r"\int_0^1 a(x+1)\,dx").f.expand()), "a*x + a")

    def test_a_large_whole_number_is_a_telling_value(self):
        self.assertFalse(dedupe.simple_ratio(1001000.0, 400))
        self.assertFalse(dedupe.simple_ratio(88913.0, 400))
        for plain in (1.0, 0.75, 1000.0, 2000.0, 12.5):
            self.assertTrue(dedupe.simple_ratio(plain, 400), plain)


if __name__ == "__main__":
    unittest.main()
