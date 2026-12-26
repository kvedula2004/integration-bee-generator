"""Seeds, idea contest, judge, sealed writers and the taste check, with a stand-in for Claude.

Run from the repo root:  .venv/bin/python -m unittest discover -s harness/tests -v
"""
from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

import yaml

from support import SPEC, CliCase, make_bank

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
SEALED = tuple("sealed" if a == "hand" else a for a in SPEC)
FINAL = tuple("live-final" if a == "practice" else a for a in SEALED)
SOLUTION = r"""\textbf{Key idea.} Integrate the power rule term by term.
\begin{steps}
\item Raise each power by one:
\[ F(x)=\text{the sum of the raised powers}. \]
\item Put in the bounds.
\end{steps}
So the value follows."""


def idea(k: int, **over) -> dict:
    """int_0^1 x^k (1+x)^(k+1) dx-like problems: right answers, all different."""
    import sympy as sp
    x = sp.Symbol("x")
    f = x ** k + (k + 2) * x ** (2 * k + 3) * sp.exp(x ** (2 * k + 4))
    ans = sp.Rational(1, k + 1) + sp.Rational(1, 2) * (sp.E - 1)
    return {"title": f"idea {k}", "from_seed": "fake", "kind": "definite",
            "statement_latex": rf"\int_0^1 \left(x^{{{k}}}+{k + 2}x^{{{2 * k + 3}}}e^{{x^{{{2 * k + 4}}}}}\right)dx",
            "integrand_sympy": str(f), "lower_sympy": "0", "upper_sympy": "1", "answer_latex": sp.latex(ans), "answer_sympy": str(ans),
            "domain_sympy": "", "path": "1. split\n2. substitute", "mechanism": "u-sub", "setting": "exponential", "surprise": "none",
            "nearest_known": "none", "difficulty": 2, "priced_steps": [{"step": "all of it", "sec": 20}], "est_time_sec": 20, **over}


def odd_ones() -> list[dict]:
    """Ideas whose integrals are not each other's copies with other numbers."""
    rows = [(r"\int_0^1 \frac{x^2+\cos x}{3}\,dx", "(x**2+cos(x))/3", "(1/3+sin(1))/3", "trigonometric"),
            (r"\int_0^2 \left(x\sqrt{4-x^2}+\sinh x\right)dx", "x*sqrt(4-x**2)+sinh(x)", "8/3+cosh(2)-1", "radical"),
            (r"\int_1^2 \left(\frac{\ln x}{x}+x^3\right)dx", "log(x)/x+x**3", "log(2)**2/2+15/4", "logarithmic"),
            (r"\int_0^1 \left(\frac{x}{1+x^4}+e^{2x}\right)dx", "x/(1+x**4)+exp(2*x)", "pi/8+(exp(2)-1)/2", "rational")]
    return [idea(1, title=f"odd {k}", statement_latex=s, integrand_sympy=f, upper_sympy=s.split("^")[1][0], lower_sympy=s.split("_")[1][0],
                 answer_sympy=a, answer_latex=a, setting=t) for k, (s, f, a, t) in enumerate(rows)]


def draft(i: dict, **over) -> dict:
    return {"kind": "definite", "statement": "IDEA", "answer": "", "solution": SOLUTION, "verification_json": json.dumps(
        {"method": "definite", "var": "x", "integrand": i["integrand_sympy"], "lower": i["lower_sympy"], "upper": i["upper_sympy"],
         "answer": i["answer_sympy"]}), "difficulty": 2, "est_time_sec": 20, "shock_factor": 1, "techniques": "u-sub, basic-antiderivative",
        "answer_form": "elementary", "inspiration": "fake family", "changed": "", **over}


class CreativityCase(CliCase):
    def setUp(self):
        super().setUp()
        self.bank = self.tmp / "bank"
        make_bank(self.bank, "v1")
        self.env["IBEE_BANK"] = str(self.bank)
        self.give(odd_ones())
        self.taste()

    def give(self, *lists):
        (self.tmp / "ideas.json").write_text(json.dumps(lists))
        self.env["FAKE_IDEAS"] = str(self.tmp / "ideas.json")

    def drafts(self, *turns):
        (self.tmp / "drafts.json").write_text(json.dumps(turns))
        self.env["FAKE_DRAFTS"] = str(self.tmp / "drafts.json")

    def taste(self, **over):
        pair = {"A": {"src": "a", "statement": r"\int A"}, "B": {"src": "b", "statement": r"\int B"}, "pick": "A"}
        (self.bank / "taste.yaml").write_text(json.dumps({"pairs": [pair] * 15, "agreed": 9, "tested": 10, **over}))

    def start(self, count=1, spec=SEALED, attempts="3"):
        self.ibee("batch-start", "b", "--count", str(count), *spec, "--max-attempts", attempts)

    def plan(self) -> dict:
        return json.loads(self.ibee("next", "b", "--json").stdout)

    def ideas(self) -> dict:
        return yaml.safe_load((self.db / "ideas" / "b.yaml").read_text())

    def status(self) -> list[str]:
        return [i["status"] for i in self.ideas()["ideas"]]


class PipelineTest(CreativityCase):
    def test_from_seeds_to_a_saved_problem(self):
        self.start()
        self.assertEqual(self.plan()["phase"], "ideate")
        self.assertIn("written by sealed sessions", self.ibee("new", "--batch", "b", ok=False).stderr)
        self.assertIn("4 idea(s) passed", self.ibee("ideate", "--batch", "b").stdout)
        call = self.calls()[-1]
        for text in ("where it comes from:", "constraint:", "rare combination", "Hard limit"):
            self.assertIn(text, call["prompt"])
        self.assertIn("Your role: inventor", call["brief"])
        self.assertEqual(self.plan()["phase"], "judge")
        self.ibee("judge", "--batch", "b", env={"FAKE_JUDGE": json.dumps({"sinh": 5, "cos": 2})})
        self.assertIn("more creative: \\int A", self.calls()[-1]["prompt"])      # the user's taste reaches the judge
        self.assertNotIn("from_seed", self.calls()[-1]["prompt"])
        self.assertEqual(self.plan()["phase"], "write")
        best = odd_ones()[1]
        self.drafts(draft(best))
        self.assertIn("written as ib-0001", self.ibee("write-run", "--batch", "b").stdout)
        p = self.read()
        self.assertEqual((p["statement"], p["batch"], p["idea"], p["status"]), (best["statement_latex"], "b", "idea-002", "draft"))
        self.assertEqual(p["author_session"], self.calls()[-1]["sid"])
        self.assertEqual(self.plan()["phase"], "rate")          # already verified while it was written
        self.assertEqual(self.status().count("written"), 1)

    def test_wrong_known_and_long_ideas_are_dropped_at_once(self):
        known = idea(1, statement_latex=r"\int_0^{\infty} \frac{\tanh 3x}{x\cosh 6x}\,dx", integrand_sympy="tanh(3*x)/(x*cosh(6*x))",
                     lower_sympy="0", upper_sympy="oo", answer_sympy="log(2)", answer_latex=r"\ln 2")
        self.give([idea(1, answer_sympy="7"), known, idea(2, est_time_sec=9999), idea(3, answer_sympy="Catalan", answer_latex="G")])
        self.start()
        self.assertIn("0 idea(s) passed the machine checks, 4 dropped", self.ibee("ideate", "--batch", "b").stdout)
        why = [" ".join(i["dropped"]) for i in self.ideas()["ideas"]]
        for text, reason in zip(why, ("answer check", "novelty block", "too long", "answer")):
            self.assertIn(reason, text)
        self.assertEqual(self.plan()["phase"], "ideate")

    def test_a_small_round_uses_fewer_inventors(self):
        self.give(odd_ones()[:2], odd_ones()[2:])
        self.start(count=5)
        self.assertIn("needs at least 1", self.ibee("ideate", "--batch", "b", "--sessions", "0", ok=False).stderr)
        self.ibee("ideate", "--batch", "b", "--sessions", "2")
        self.assertEqual([len(r["hands"]) for r in self.ideas()["rounds"]], [2])

    def test_ideas_with_a_general_n_are_checked_through_small_cases(self):
        import creativity
        def check(statement, f, answer, lo="0", hi="1", method="definite"):
            v = {"method": method, "var": "x", "integrand": f, "lower": lo, "upper": hi, "answer": answer}
            if method == "indefinite":
                v = {"method": method, "var": "x", "integrand": f, "antiderivative": answer}
            return creativity.verify({"statement": statement, "verification": v}, idea=True)[0]
        limit = r"\lim_{n\to\infty} n\int_0^1 x^n e^x\,dx"
        self.assertEqual(check(limit, "n*x**n*exp(x)", "E"), "pass")
        self.assertEqual(check(limit, "n*x**n*exp(x)", "2*E"), "fail")
        self.assertEqual(check(r"\int_0^1 x^n\,dx", "x**n", "1/(n+1)"), "pass")
        self.assertEqual(check(r"\int_0^1 x^n\,dx", "x**n", "1/(n+2)"), "fail")
        self.assertEqual(check(r"\int nx^{n-1}\,dx", "n*x**(n-1)", "x**n", method="indefinite"), "pass")
        self.assertEqual(check(r"\int_0^1 x^n\,dx", "x**n", "1"), "unstable")        # no limit is printed: the writer decides
        self.assertEqual(check(r"\int_0^1 x^2\,dx", "x**2", "1/3"), "pass")

    def test_a_finished_draft_gets_the_check_it_declares(self):
        """A family block in another variable was called unstable, and one in x was passed on n = 2 and 5 instead of its own instances."""
        import creativity
        for var in "xt":
            v = {"method": "family", "var": var, "param": "n", "target": 2025, "instances": [3, 5, 7], "integrand": f"{var}**n",
                 "lower": "0", "upper": "1", "answer": "1/(n+1)"}
            p = {"statement": r"\int_0^1 x^{2025}\,dx", "verification": v}
            status, msg = creativity.verify(p)
            self.assertEqual(status, "pass")
            self.assertIn("n = 3, 5, 7", msg)
            right_at_2_and_5 = {**v, "answer": "1/(n+1)+(n-2)*(n-5)"}
            self.assertEqual(creativity.verify({**p, "verification": right_at_2_and_5})[0], "fail")

    def test_the_winners_cover_the_difficulty_range(self):
        import creativity
        def judged(k, difficulty, points):
            return {"id": f"i{k}", "status": "judged", "difficulty": difficulty, "mechanism": f"m{k}", "setting": f"s{k}",
                    "scores": {"originality": 3, "aha": points, "naturalness": 3, "fit": 3}}
        d = {"ideas": [judged(k, 6, 5) for k in range(6)] + [judged(10, 2, 4), judged(11, 4, 4), judged(12, 3, 1)]}
        spec = {"format": "written-qualifier", "count": 6, "min_diff": 2, "max_diff": 6}
        chosen = [i["difficulty"] for i in creativity.pick(d, spec, 6)]
        self.assertEqual(sorted(set(chosen)), [2, 4, 6])       # but a weak idea is not taken for its level alone
        self.assertEqual(chosen.count(6), 4)

    def test_only_a_clear_miss_counts_against_an_idea(self):
        import creativity
        for msg, left_open in (("quad=3.1464142605207 answer=3.14159265358979 err=0.00482", True), ("ZeroDivisionError: ", True),
                               ("quad=3.3 answer=3.14159265358979 err=0.16", False), ("quad=nan answer=1.0 err=nan", False),
                               ("SympifyError: x**", False), ("quad=0.001 answer=0 err=0.001", False)):
            self.assertEqual(creativity.undecided(msg), left_open, msg)
        self.assertEqual(creativity.verify({"statement": r"\lim_{n\to\infty}\int_0^1 \frac{n}{2026+n}\,dx", "verification": {
            "method": "definite", "var": "x", "integrand": "n/(2026+n)", "lower": "0", "upper": "1", "answer": "1"}}, idea=True)[0], "unstable")

    def test_recheck_applies_the_same_rules_to_every_unjudged_idea(self):
        self.start()
        self.ibee("ideate", "--batch", "b")
        path = self.db / "ideas" / "b.yaml"
        d = self.ideas()
        d["ideas"][0] |= {"status": "dropped", "dropped": ["novelty block: an engine fault"]}
        d["ideas"][1] |= {"answer_sympy": "7"}
        path.write_text(yaml.safe_dump(d))
        out = self.ibee("recheck", "--batch", "b").stdout
        self.assertIn("idea-001: dropped -> candidate", out)
        self.assertIn("idea-002: candidate -> dropped: answer check", out)
        self.assertEqual(self.status(), ["candidate", "dropped", "candidate", "candidate"])
        self.assertNotIn("dropped", self.ideas()["ideas"][0])

    def test_two_inventors_with_the_same_idea_count_once(self):
        self.give(odd_ones()[:1])
        self.start(2)
        self.ibee("ideate", "--batch", "b")
        self.assertEqual(sorted(self.status()), ["candidate", "dropped"])

    def test_cards_do_not_repeat_and_a_hand_is_reproducible(self):
        self.start(3)
        self.ibee("ideate", "--batch", "b")
        hands = self.ideas()["rounds"][0]["hands"]
        for deck in ("origin", "object", "constraint", "surprise"):
            self.assertEqual(len({h[deck] for h in hands}), 3)
        self.assertEqual([h["difficulty"] for h in hands], sorted(h["difficulty"] for h in hands))

    def test_unoriginal_ideas_lead_to_another_round_and_then_to_the_user(self):
        self.start(spec=FINAL)
        low = {"FAKE_JUDGE": json.dumps({"int": 3})}      # finals write only ideas of originality 4 or more
        for k in range(5):
            self.assertEqual(self.plan()["phase"], "ideate")
            self.give([idea(1, statement_latex=rf"\int_0^{k + 2} \left(\cos x+x^{{{k}}}\right)dx", integrand_sympy=f"cos(x)+x**{k}", upper_sympy=str(k + 2),
                            answer_sympy=f"sin({k + 2})+{(k + 2) ** (k + 1)}/{k + 1}")] if k == 0 else [idea(1, answer_sympy="7")])
            self.ibee("ideate", "--batch", "b")
            if self.plan()["phase"] == "judge":
                self.assertIn("below the 4", self.ibee("judge", "--batch", "b", env=low).stdout)
        plan = self.plan()
        self.assertEqual(plan["phase"], "out-of-ideas")
        self.assertIn("not out-of-ideas" if False else "Tell the user", plan["action"])
        self.ibee("ideate", "--batch", "b", ok=False)
        self.ibee("ideate", "--batch", "b", "--more")
        self.assertIn("SHORTFALL: 1 slot(s) stayed empty", self.ibee("batch-finish", "b").stdout)


class WriterTest(CreativityCase):
    def ready(self):
        self.start()
        self.ibee("ideate", "--batch", "b")
        self.ibee("judge", "--batch", "b", env={"FAKE_JUDGE": json.dumps({"sinh": 5})})
        return odd_ones()[1]

    def test_a_writer_may_repair_what_the_checks_found(self):
        i = self.ready()
        wrong = json.dumps({"method": "definite", "var": "x", "integrand": i["integrand_sympy"], "lower": "0", "upper": "2", "answer": "5"})
        self.drafts(draft(i, verification_json=wrong, techniques="made-up-id"), draft(i))
        self.assertIn("1 written", self.ibee("write-run", "--batch", "b").stdout)
        second = self.calls()[-1]
        self.assertEqual(second["phase"], 2)
        self.assertIn("unknown technique id made-up-id", second["prompt"])
        self.assertIn("answer check FAIL", second["prompt"])

    def test_a_writer_that_cannot_repair_it_leaves_no_problem(self):
        i = self.ready()
        self.drafts(draft(i, verification_json="{}"))
        self.assertIn("1 failed", self.ibee("write-run", "--batch", "b").stdout)
        self.assertEqual(sum(c["sid"] == self.calls()[-1]["sid"] for c in self.calls()), 3)      # one draft, two repairs
        self.assertEqual(list(self.db.glob("ib-*.yaml")), [])
        self.assertIn("failed", self.status())
        self.assertEqual(self.plan()["phase"], "write")                                          # the next best idea

    def test_a_session_that_reaches_for_the_database_is_void(self):
        i = self.ready()
        self.drafts(draft(i))
        r = self.ibee("write-run", "--batch", "b", env={"FAKE_TOOL_1": "cat ../../problems/ib-0001.yaml"})
        self.assertIn("void", r.stderr)
        self.assertEqual(list(self.db.glob("ib-*.yaml")), [])

    def test_a_usage_limit_keeps_the_idea(self):
        i = self.ready()
        self.drafts(draft(i))
        self.assertIn("stopped", self.ibee("write-run", "--batch", "b", ok=False, env={"FAKE_FAIL": "1"}).stderr)
        self.assertEqual(self.plan()["phase"], "write")
        self.assertIn("1 written", self.ibee("write-run", "--batch", "b").stdout)


class RunJobsTest(unittest.TestCase):
    def test_an_error_in_one_session_does_not_lose_the_work_of_the_others(self):
        import argparse
        import tempfile
        from unittest import mock
        import creativity
        kept, broken = [], {"indefinite": 5}        # kind_room cannot index a number
        with tempfile.TemporaryDirectory() as t, mock.patch.object(creativity.ibee, "sandbox_dir", lambda: Path(t) / "box"):
            with self.assertRaises(TypeError), mock.patch.object(creativity.cf, "as_completed", list):     # the broken one comes first
                creativity.run_jobs("kind_room", [broken, {}], argparse.Namespace(jobs=2), lambda job, result: kept.append(result))
            self.assertEqual(kept, [{}])
            self.assertEqual(list(Path(t).iterdir()), [])       # the lock is free again


class PickTest(unittest.TestCase):
    def test_variety_beats_a_small_lead(self):
        import creativity
        mk = lambda k, o, m, s: {"id": f"i{k}", "status": "judged", "mechanism": m, "setting": s, "difficulty": 2 * k,  # noqa: E731
                                 "scores": {"originality": o, "aha": 3, "naturalness": 3, "fit": 3}}
        d = {"ideas": [mk(1, 5, "u-sub", "radical"), mk(2, 5, "u-sub", "radical"), mk(3, 4, "ibp", "rational"), mk(4, 2, "floor-ceiling", "other")]}
        self.assertEqual([i["id"] for i in creativity.pick(d, {"format": "written-qualifier"}, 3)], ["i2", "i3", "i1"])
        self.assertEqual([creativity.floor_for(f) for f in ("live-final", "written-qualifier", "practice")], [4, 3, 1])


    def test_the_mix_of_definite_and_indefinite_holds(self):
        import creativity
        mk = lambda k, kind, o: {"id": f"i{k}", "status": "judged", "kind": kind, "mechanism": f"m{k}", "setting": f"s{k}", "difficulty": 5,  # noqa: E731
                                 "scores": {"originality": o, "aha": 3, "naturalness": 3, "fit": 3}}
        d = {"ideas": [mk(1, "indefinite", 5), mk(2, "indefinite", 5), mk(3, "definite", 4), mk(4, "definite", 4), mk(5, "definite", 4)]}
        kinds = lambda spec: sorted(i["kind"] for i in creativity.pick(d, {"format": "live-final", "count": 3, **spec}, 3))  # noqa: E731
        self.assertEqual(kinds({}).count("indefinite"), 2)
        self.assertEqual(kinds({"indefinite": [0, 1]}).count("indefinite"), 1)
        for i in d["ideas"][2:]:
            i["scores"]["originality"] = 5
            i["scores"]["aha"] = 5
        self.assertEqual(kinds({}).count("indefinite"), 0)
        self.assertEqual(kinds({"indefinite": [1, 2]}).count("indefinite"), 1)      # the least is kept free for it
        self.assertEqual(len(kinds({"indefinite": [3, 3]})), 2)                       # a slot stays open rather than break the mix
        said = lambda mix: "".join(creativity.mix_lines({"spec": {"count": 3, "indefinite": mix}}, d))  # noqa: E731
        self.assertIn("room for 1 more indefinite and 3 more definite.", said([0, 1]))
        self.assertIn("so every idea must be an indefinite integral.", said([3, 3]))
        self.assertEqual(said(None), "")


class ClockTest(CreativityCase):
    """The rater's clock is slower than the inventors': 17 of the first 20 qualifier problems were too long."""

    def test_an_idea_too_long_at_the_measured_pace_is_not_picked(self):
        import tempfile
        from pathlib import Path as P
        from unittest import mock
        import creativity
        def judged(k, sec, rnd, status="judged", **over):
            return {"id": f"i{k}", "status": status, "round": rnd, "difficulty": 3, "est_time_sec": sec, "mechanism": f"m{k}",
                    "setting": f"s{k}", "scores": {"originality": 3, "aha": 3, "naturalness": 3, "fit": 3}, **over}
        with tempfile.TemporaryDirectory() as t, mock.patch.object(creativity.ibee, "PROBLEMS", P(t)), \
                mock.patch.object(creativity.ibee, "ARCHIVE", P(t) / "gone"), mock.patch.object(creativity.ibee, "rater_raw_ceiling", lambda lim: 80.0):
            for k in range(4):
                (P(t) / f"ib-000{k}.yaml").write_text(yaml.safe_dump({"difficulty_review": {"est_time_sec": 100}}))
            d = {"ideas": [judged(k, 50, 1, "written", problem=f"ib-000{k}") for k in range(4)]
                 + [judged(10, 60, 1), judged(11, 35, 1), judged(12, 60, 2), judged(13, 30, 2, difficulty=6)]}
            self.assertEqual((creativity.pace(d, 1), creativity.pace(d, 2)), (2.0, 1.0))
            spec = {"format": "written-qualifier", "count": 8, "min_diff": 2, "max_diff": 4, "time_limit_sec": 120}
            self.assertEqual({i["id"] for i in creativity.pick(d, spec, 4)}, {"i11", "i12"})

    def test_the_packet_shows_real_problems_with_the_raters_times(self):
        from unittest import mock
        import creativity
        rows = [(40, 2, "short one"), (70, 3, "just fits"), (120, 3, "too long"), (60, 8, "another level")]
        with mock.patch.object(creativity, "timed_real_problems", lambda: rows):
            text = "\n".join(creativity.clock_lines({"spec": {"min_diff": 2, "max_diff": 4}}, 78))
        self.assertLess(text.index("just fits"), text.index("Too long"))
        self.assertLess(text.index("Too long"), text.index("too long"))
        self.assertNotIn("another level", text)
        with mock.patch.object(creativity, "timed_real_problems", lambda: []):
            self.assertEqual(creativity.clock_lines({"spec": {"min_diff": 2, "max_diff": 4}}, 78), [])

    def test_an_ideas_time_is_the_sum_of_its_priced_steps(self):
        steps = [{"step": "read", "sec": 15}, {"step": "find it", "sec": 9000}]
        self.give([{**odd_ones()[0], "priced_steps": steps}, odd_ones()[1]])
        self.start()
        self.ibee("ideate", "--batch", "b")
        first, second = self.ideas()["ideas"]
        self.assertEqual((first["est_time_sec"], first["status"], second["est_time_sec"]), (9015, "dropped", 20))
        self.assertIn("too long: 9015 s", " ".join(first["dropped"]))

    def test_the_judge_and_the_writer_see_the_priced_steps(self):
        import creativity
        i = {**odd_ones()[0], "id": "idea-001", "priced_steps": [{"step": "read", "sec": 5}, {"step": "integrate", "sec": 15}]}
        b = {"name": "b", "spec": {"audience": "college", "flavor": "mit", "format": "practice", "min_diff": 1, "max_diff": 4}}
        from unittest import mock
        with mock.patch.object(creativity, "taste_lines", lambda: []), mock.patch.object(creativity, "load_ideas", lambda n: {"ideas": []}):
            self.assertIn("20 s: read 5, integrate 15", creativity.judge_packet(b, [i]))
        self.assertIn("20 s: read 5, integrate 15", creativity.write_packet(b, i))

    def test_levels_the_clock_rarely_allows_are_not_aimed_at(self):
        from unittest import mock
        import creativity
        rows = [(50, 3, "")] * 6 + [(50, 4, "")] * 3 + [(200, 4, "")] * 5 + [(200, 5, "")] * 9 + [(200, 9, "")]
        with mock.patch.object(creativity, "timed_real_problems", lambda: rows):
            self.assertEqual(creativity.reach(3, 5, 90), 4)          # 3 of 8 fit at level 4, none at 5
            self.assertEqual(creativity.reach(3, 5, 300), 5)
            self.assertEqual(creativity.reach(8, 9, 90), 9)          # one real problem is too few to tell
            self.assertEqual(creativity.reach(3, 5, float("inf")), 5)
            with mock.patch.object(creativity.ibee, "rater_raw_ceiling", lambda lim: 90.0), mock.patch.object(creativity, "atlas", lambda: {"gaps": []}):
                b = {"name": "b", "spec": {"min_diff": 3, "max_diff": 5, "time_limit_sec": 150}}
                aims = [h["difficulty"] for h in creativity.deal(b, {"rounds": [], "drawn": {}}, 4)]
        self.assertEqual((min(aims), max(aims)), (3.1, 3.9))

    def test_a_later_round_learns_the_raters_clock_from_this_batch(self):
        import tempfile
        from pathlib import Path as P
        from unittest import mock
        import creativity
        with tempfile.TemporaryDirectory() as t, mock.patch.object(creativity.ibee, "PROBLEMS", P(t)), \
                mock.patch.object(creativity.ibee, "ARCHIVE", P(t) / "gone"):
            d = {"ideas": [{"id": "i9", "statement_latex": "not written", "est_time_sec": 50}]}
            self.assertEqual(creativity.rated_lines(d, 80), [])
            for k, sec in enumerate((75, 100, 150)):
                (P(t) / f"ib-000{k}.yaml").write_text(yaml.safe_dump({"difficulty_review": {
                    "est_time_sec": sec, "runner": {"blind": {"route": f"1. Read ({sec - 60} s)."}}}}))
                d["ideas"].append({"id": f"i{k}", "statement_latex": f"problem {k}", "est_time_sec": 50, "problem": f"ib-000{k}"})
            text = "\n".join(creativity.rated_lines(d, 80))
            for k, diff in enumerate((5, 5.5, 3)):
                q = yaml.safe_load((P(t) / f"ib-000{k}.yaml").read_text())
                q["difficulty_review"]["difficulty"] = diff
                (P(t) / f"ib-000{k}.yaml").write_text(yaml.safe_dump(q))
                d["ideas"][k + 1]["difficulty"] = 6
            levels = "\n".join(creativity.rated_lines(d, 200, 5))
            self.assertNotIn("easier than", "\n".join(creativity.rated_lines(d, 200, 3)))
        for part in ("timed 3 problems of this batch, and 1 fit its 80 s", "2.0 times", "75 s, its inventor said 50 s: problem 0", "1. Read (15 s).",
                     "150 s, its inventor said 50 s: problem 2"):
            self.assertIn(part, text)
        self.assertNotIn("not written", text)
        for part in ("found 1 of them easier than D5", "100 s, D5.5, its inventor said 50 s, D6: problem 1", "150 s, D3, its inventor said 50 s, D6: problem 2"):
            self.assertIn(part, levels)      # it learns the rater's difficulty scale too


class TasteTest(CreativityCase):
    def test_the_judge_waits_for_the_users_taste(self):
        self.start()
        self.ibee("ideate", "--batch", "b")
        (self.bank / "taste.yaml").unlink()
        self.assertIn("has not judged the taste pairs", self.ibee("judge", "--batch", "b", ok=False).stderr)
        self.taste(agreed=5)
        self.assertIn("only 5 of 10", self.ibee("judge", "--batch", "b", ok=False).stderr)
        self.ibee("taste", "accept")
        self.ibee("judge", "--batch", "b")

    def test_picks_are_recorded_and_compared_with_the_judge(self):
        self.taste(agreed=0)
        self.assertIn("needs 15 letters", self.ibee("taste", "record", "--picks", "AB", ok=False).stderr)
        self.ibee("taste", "record", "--picks", "ABABA" + "AAAAAAABBS")
        self.assertIn("7 of 9 pairs", self.ibee("taste", "test").stdout)
        self.assertIn("ready", self.ibee("taste", "status").stdout)
        self.assertIn("already tested", self.ibee("taste", "test", ok=False).stderr)
        prompt = self.calls()[-1]["prompt"]
        self.assertEqual(prompt.count("more creative: "), 5)
        self.taste(likes=["A one-line kill."])
        self.assertIn("A one-line kill.", self.show_taste())

    def show_taste(self) -> str:
        import creativity
        from unittest import mock
        with mock.patch.object(creativity, "TASTE", self.bank / "taste.yaml"):
            return "\n".join(creativity.taste_lines())


if __name__ == "__main__":
    unittest.main()
