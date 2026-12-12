"""Calibration fit and report (harness/calib_fit.py, `calib report`): the Gibbs sampler recovers known
parameters, the time-link and band math, R-hat, anchor parsing, and the report never touches 2026."""
from __future__ import annotations

import contextlib
import io
import json
import math
import os
import sys
import unittest
from pathlib import Path

import numpy as np
from scipy.stats import norm

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "harness"))
import calib_fit as cf  # noqa: E402
from test_calib import CalibCase, _rs_integrals, _rs_problems  # noqa: E402


def synthetic(seed, P=120, S=60, delta=0.3, sigma=0.8, tau_u=0.4, tau_b=0.5):
    rng = np.random.default_rng(seed)
    L = rng.choice([120, 180, 240, 300], P)
    T = L * np.exp(rng.normal(0, 0.6, P))
    theta = (np.log(L / T) - delta) / sigma + rng.normal(0, tau_u, P)
    beta = rng.normal(0, tau_b, S)
    rows = [{"problem": f"p{j:03d}", "solver": f"s{s:03d}", "solved": bool(rng.random() < norm.cdf(theta[j] + beta[s]))}
            for j in range(P) for s in rng.choice(S, size=rng.choice([3, 4]), replace=False)]
    feats = {f"p{j:03d}": [1.0, float(np.log(L[j] / T[j]))] for j in range(P)}
    return rows, feats, theta


class Sampler(unittest.TestCase):
    def test_recovers_the_time_link(self):
        rows, feats, _ = synthetic(3)
        r = cf.fit(rows, feats, draws=800, burn=400)
        self.assertLess(max(r["rhat"].values()), 1.1)
        tl = cf.time_link(r)
        self.assertGreater(tl["slope_positive"], 0.99)
        for name, true in (("delta", 0.3), ("sigma", 0.8)):
            s = tl[name]
            self.assertLess(abs(s["median"] - true), 3 * s["sd"] + 0.05, (name, s))

    def test_recovers_the_rater_correction(self):
        """Real median time t = exp(alpha) T^beta for a rater's T. With sigma known, the offset log(L)/sigma and
        features [1, log T] recover alpha and beta, even when harder integrals get longer limits."""
        rng = np.random.default_rng(11)
        P, S, alpha, beta, sigma, tau_u, tau_b = 200, 60, 0.7, 0.6, 0.6, 0.4, 0.5
        log_t = rng.normal(5.0, 0.7, P)                      # real median times, about 150 s
        L = np.exp(log_t + rng.normal(0.1, 0.3, P))          # limits track difficulty, as at MIT
        T = np.exp((log_t - alpha - rng.normal(0, 0.3, P)) / beta)  # so log t = alpha + beta log T + noise
        theta = (np.log(L) - log_t) / sigma + rng.normal(0, tau_u, P)
        ab = rng.normal(0, tau_b, S)
        rows = [{"problem": f"p{j:03d}", "solver": f"s{s:03d}", "solved": bool(rng.random() < norm.cdf(theta[j] + ab[s]))}
                for j in range(P) for s in rng.choice(S, size=4, replace=False)]
        feats = {f"p{j:03d}": [1.0, float(np.log(T[j]))] for j in range(P)}
        offs = {f"p{j:03d}": float(np.log(L[j])) / sigma for j in range(P)}
        r = cf.fit(rows, feats, {p: 0 for p in feats}, draws=800, burn=400, offsets=offs)
        self.assertLess(max(r["rhat"].values()), 1.1)
        k = cf.correction(r, sigma, group=0)
        self.assertGreater(k["beta_positive"], 0.99)
        for name, true in (("alpha", alpha), ("beta", beta)):
            q = k[name]
            self.assertLess(abs(q["median"] - true), 3 * q["sd"] + 0.05, (name, q))
        # the corrected times then check out as unbiased through fixed_link
        corr = {f"p{j:03d}": float(np.log(L[j]) - (k["alpha"]["median"] + k["beta"]["median"] * np.log(T[j])))
                for j in range(P)}
        r2 = cf.fit(rows, {p: [1.0] for p in feats}, {p: 0 for p in feats}, draws=600, burn=300,
                    offsets={p: v / sigma for p, v in corr.items()})
        fl = cf.fixed_link(r2, sigma, group=0)
        self.assertLess(fl["bias_factor"]["lo80"], 1.0)
        self.assertGreater(fl["bias_factor"]["hi80"], 1.0)

    def test_problem_intervals_cover(self):
        rows, _, theta = synthetic(4)
        r = cf.fit(rows, draws=600, burn=300)
        cover = np.mean([r["problems"][f"p{j:03d}"]["lo80"] <= theta[j] <= r["problems"][f"p{j:03d}"]["hi80"]
                         for j in range(len(theta))])
        self.assertGreater(cover, 0.65)
        self.assertLess(cover, 0.95)

    def test_extreme_problems_stay_finite(self):
        rows = [{"problem": "all", "solver": f"s{k}", "solved": True} for k in range(4)]
        rows += [{"problem": "none", "solver": f"s{k}", "solved": False} for k in range(4)]
        r = cf.fit(rows, draws=300, burn=200)
        self.assertGreater(r["problems"]["all"]["median"], r["problems"]["none"]["median"])
        self.assertTrue(all(math.isfinite(p["median"]) for p in r["problems"].values()))

    def test_time_link_and_band_math(self):
        # gamma = (a, b) fixed: delta = -a/b, sigma = 1/b; theta = a + b x exactly, so bands sit on the line
        n = 50
        g = np.tile([[-0.5, 1.25]], (n, 1))
        x = {"p": 0.2, "q": 1.0}
        theta = np.tile([[-0.5 + 1.25 * 0.2, -0.5 + 1.25 * 1.0]], (n, 1))
        res = {"_draws": {"gamma": g, "tau_u": np.full((n, 1), 0.4), "theta": theta, "problems": ["p", "q"]}}
        tl = cf.time_link(res)
        self.assertAlmostEqual(tl["delta"]["median"], 0.4)
        self.assertAlmostEqual(tl["sigma"]["median"], 0.8)
        self.assertAlmostEqual(tl["bias_factor"]["median"], math.exp(0.4))
        self.assertAlmostEqual(tl["residual_factor"]["median"], math.exp(0.4 * 0.8))
        absolute, relative = cf.band_factor(res, ["p", "q"], x)
        self.assertAlmostEqual(absolute["median"], math.exp(0.4))
        self.assertAlmostEqual(relative["median"], 1.0)
        res["_draws"]["theta"] = theta - 0.5  # the band is solved less than its times predict: times too short
        absolute, relative = cf.band_factor(res, ["p", "q"], x)
        self.assertAlmostEqual(relative["median"], math.exp(0.5 * 0.8))
        self.assertAlmostEqual(absolute["median"], math.exp(0.4 + 0.5 * 0.8))

    def test_rhat_and_rate_interval(self):
        rng = np.random.default_rng(0)
        same = [rng.normal(0, 1, 2000), rng.normal(0, 1, 2000)]
        self.assertLess(cf.rhat(same), 1.01)
        self.assertGreater(cf.rhat([rng.normal(0, 1, 2000), rng.normal(2, 1, 2000)]), 1.2)
        self.assertEqual(cf.rate_interval(0, 4)[0], 0.0)
        self.assertEqual(cf.rate_interval(4, 4)[1], 1.0)
        lo, hi = cf.rate_interval(2, 4)
        self.assertAlmostEqual(lo, 1 - hi)


RESEARCH = """\
| # | Year/Rd | Problem | Answer | Technique | D | T | Key idea | ✓ |
|---|---|---|---|---|---|---|---|---|
| 20 | 2022 RS16 | old | 1 | x | 5 | 90 s | not a calibration year | ✔ |
{rows}
| 99 | 2026 RS3 | held out | 1 | x | 4 | 60 s | test year | ✔ |
"""
TIMING = """\
- `\\int x` · MIT 2025 RS2 · `1` · D3 · **45 s** · a timed MIT anchor.
- `\\int y` · FAMAT 2022 / CMU-Q 2024 F1 · `2` · D5 · **120 s** (HS) · not MIT.
- `\\int z` · MIT 2025 Final P2 · `3` · D8–9 · **300 s** · a range.
"""


class Report(CalibCase):
    def setUp(self):
        super().setUp()
        c = self.c
        for year in (2025, 2026):
            _, ints = _rs_integrals(c, year)
            c.save(c.PROBS / f"{year}_regular_season.yaml", {"duplicate_ids": [], "problems": _rs_problems(year)})
            c.save(c.OUTCOMES / f"rs{year}.yaml", {"video": f"rs{year}", "year": year, "round": "regular_season",
                                                   "start_cues": 20, "integrals": ints, "matches": []})
        for y in c.YEARS:
            for r in c.ROUNDS:
                if not (c.PROBS / f"{y}_{r}.yaml").exists():
                    c.save(c.PROBS / f"{y}_{r}.yaml", {"duplicate_ids": [], "problems": []})
        c.save(c.VIDEOS, [{"id": f"rs{y}", "year": y, "round": "regular_season", "title": f"{y} RS"}
                          for y in (2025, 2026)])
        rows = "\n".join(f"| {k} | 2025 RS{k} | p | a | t | {1 + k % 8} | {30 + 10 * k} s | idea | ✔ |"
                         for k in range(1, 13))
        research = self.tmp / "research.md"
        research.write_text(RESEARCH.format(rows=rows))
        timing = self.tmp / "timing.md"
        timing.write_text(TIMING)
        c.ANCHOR_FILES = {"research": research, "integral-timing": timing}

    def test_labels(self):
        cases = {"2023 RS4": "mit-2023-RS-P4", "2024 QF2P2": "mit-2024-QF2-P2", "2024 QF-TB2": "mit-2024-QF-TB2",
                 "2025 F2": "mit-2025-F-P2", "MIT 2025 Finals P2": "mit-2025-F-P2", "2026 SF1P1": "mit-2026-SF1-P1",
                 "MIT 2025 RS17": "mit-2025-RS-P17", "2022 RS16": None, "MIT 2025 Q6": None}
        for text, want in cases.items():
            self.assertEqual(self.c.label_id(text), want, text)

    def test_anchor_parsing(self):
        got = {(a["source"], a["id"]): a for a in self.c.anchors()}
        self.assertNotIn(("research", None), got)
        self.assertEqual(got[("research", "mit-2025-RS-P3")]["T"], 60)
        self.assertIn(("research", "mit-2026-RS-P3"), got)  # parsed; the report drops it
        self.assertEqual(got[("integral-timing", "mit-2025-RS-P2")]["T"], 45)
        self.assertEqual(got[("integral-timing", "mit-2025-F-P2")]["D"], 8.5)
        self.assertNotIn(("integral-timing", "mit-2024-F-P1"), got)  # CMU-Q, not MIT

    def test_report_runs_and_holds_out_2026(self):
        text, gate = self.c.build_report(draws=200)
        self.assertIn("## 5. Benefit gate", text)
        self.assertIsInstance(gate["recalibrate"], bool)
        self.assertNotIn("2026 RS3", text)
        self.assertNotIn("| 2026", text)
        self.assertIn("80 results on 20 integrals", text)  # 2025 only


FAKE_CLAUDE = Path(__file__).resolve().parent / "fake_claude.py"


class Bench(CalibCase):
    """`calib splits`, `rate` and `bench` against the ibee fake CLI (harness/tests/fake_claude.py)."""

    def setUp(self):
        super().setUp()
        c = self.c
        for year in (2025, 2026):
            _, ints = _rs_integrals(c, year)
            probs = _rs_problems(year)
            for k, p in enumerate(probs, 1):
                p.update(kind="definite", statement=rf"\int_0^1 x^{{{k}}}\,dx", answer=rf"\frac{{1}}{{{k + 1}}}",
                         verification={"method": "definite", "var": "x", "integrand": f"x**{k}", "lower": "0",
                                       "upper": "1", "answer": f"1/{k + 1}"})
            c.save(c.PROBS / f"{year}_regular_season.yaml", {"duplicate_ids": [], "problems": probs})
            c.save(c.OUTCOMES / f"rs{year}.yaml", {"video": f"rs{year}", "year": year, "round": "regular_season",
                                                   "start_cues": 20, "integrals": ints, "matches": []})
        for y in c.YEARS:
            for r in c.ROUNDS:
                if not (c.PROBS / f"{y}_{r}.yaml").exists():
                    c.save(c.PROBS / f"{y}_{r}.yaml", {"duplicate_ids": [], "problems": []})
        c.save(c.VIDEOS, [{"id": f"rs{y}", "year": y, "round": "regular_season", "title": f"{y} RS"} for y in (2025, 2026)])
        c._skill_statements = lambda: []  # the real analysis takes minutes; the MIT-label rule still runs
        c.DEV_N, c.TRAIN_N = 8, 6
        claude = self.tmp / "claude"
        claude.write_text(f'#!/bin/sh\nexec "{sys.executable}" "{FAKE_CLAUDE}" "$@"\n')
        claude.chmod(0o755)
        os.environ.update(IBEE_CLAUDE=str(claude), FAKE_STATE=str(self.tmp / "fake"))
        self.quiet = contextlib.redirect_stdout(io.StringIO())
        self.quiet.__enter__()
        self.addCleanup(self.quiet.__exit__, None, None, None)

    def calls(self):
        return [json.loads(x) for x in (self.tmp / "fake" / "calls.jsonl").read_text().splitlines()]

    def test_splits_rate_and_bench(self):
        c = self.c
        c.main(["splits"])
        sp = c.load(c.SPLITS)
        self.assertEqual((len(sp["dev"]), len(sp["train"]), len(sp["test"])), (8, 6, 20))
        # the real skills name MIT 2025 RS8 and RS17: the rater could look them up, so they stay out
        self.assertIn("mit-2025-RS-P17", sp["excluded_in_skills"])
        self.assertFalse({"mit-2025-RS-P17", "mit-2025-RS-P8"} & set(sp["dev"] + sp["train"]))
        with self.assertRaises(SystemExit):
            c.main(["rate", "--split", "test"])  # only `calib eval`, once
        os.environ["FAKE_RATE_D"] = "4"
        c.main(["rate", "--split", "dev"])
        tag = c.ibee.rater_sandbox_hash()
        rated = c.load_ratings(tag)
        self.assertEqual(sorted(rated), sp["dev"])
        self.assertEqual(rated[sp["dev"][0]]["difficulty"], 4)
        calls = self.calls()
        self.assertEqual(len(calls), 16)  # blind + reveal per integral
        for call in calls:
            self.assertEqual(call["files"], ["py", "skills"])
            for leak in ("mit-", "2025", "regular", "limit", "120"):
                self.assertNotIn(leak, call["prompt"].lower(), leak)
        c.main(["rate", "--split", "dev"])  # nothing left under this rubric
        self.assertEqual(len(self.calls()), 16)
        text = c.bench_report("dev", tag, draws=200)
        self.assertIn("Rated: 8 of 8", text)
        self.assertIn("Spearman(rater D, solvability)", text)
        # the skill edits never see a dev integral or 2026
        rows = c.skill_rows()
        self.assertTrue(rows)
        self.assertFalse({r["problem"] for r in rows} & set(sp["dev"]))
        self.assertEqual({r["year"] for r in rows}, {2025})
        self.assertEqual(len({r["problem"] for r in rows}), 20 - len(sp["dev"]))

    def test_calibrate_and_the_one_shot_eval(self):
        c = self.c
        cal_file = self.tmp / "calibration.json"  # never the committed harness/calibration.json
        old = c.ibee.CALIBRATION_FILE
        c.ibee.CALIBRATION_FILE = cal_file
        self.addCleanup(setattr, c.ibee, "CALIBRATION_FILE", old)
        c.main(["splits"])
        sp = c.load(c.SPLITS)
        with self.assertRaises(SystemExit):
            c.main(["eval"])  # no correction yet
        with self.assertRaises(SystemExit):
            c.main(["calibrate", "--draws", "200"])  # train not rated
        c.main(["rate", "--split", "train"])
        c.main(["rate", "--split", "dev"])
        c.CALIBRATE_MIN = 4
        research = self.tmp / "research.md"  # sigma comes from the research bank's timed anchors
        research.write_text(RESEARCH.format(rows="\n".join(
            f"| {k} | 2025 RS{k} | p | a | t | {1 + k % 8} | {30 + 10 * k} s | idea | ✔ |" for k in range(1, 21))))
        c.ANCHOR_FILES = {"research": research}
        c.main(["calibrate", "--draws", "200"])
        cal = json.loads(cal_file.read_text())
        tag = c.ibee.rater_sandbox_hash()
        self.assertEqual((cal["rubric"], cal["n_integrals"]), (tag, len(sp["train"])))
        self.assertEqual(cal["n_results"], 4 * (20 - len(sp["dev"])))  # dev results never enter the fit
        self.assertTrue(all(math.isfinite(cal[k]) for k in ("alpha", "beta", "sigma", "tau_u")))
        self.assertEqual(cal["n_sigma_anchors"], 20 - len(sp["dev"]))  # anchors outside dev only
        self.assertNotIn("d_map", cal)  # the fake rater gives every integral the same D: no line to fit
        bank = {f"mit-2025-RS-P{k}": 1 + k % 8 for k in range(1, 21)}
        rated = c.load_ratings(tag)
        for k, pid in enumerate(sorted(rated)):  # give the ratings a spread: D = (bank D - 1) / 2 + noise
            if pid in bank:
                c.save(c.RATINGS / tag / f"{pid}.yaml", {**rated[pid], "difficulty": (bank[pid] - 1) / 2 + (k % 3 - 1) * 0.1})
        dm = c.d_map(tag)
        self.assertEqual(dm["n"], len(sp["dev"]) + len(sp["train"]))  # 2023-2025 ratings only, never 2026
        self.assertAlmostEqual(dm["b"], 2.0, delta=0.2)
        self.assertAlmostEqual(dm["a"], 1.0, delta=0.3)
        self.assertEqual(c.ibee.calibrated_time(60)[0], math.exp(cal["alpha"]) * 60 ** cal["beta"])
        self.assertIn("Dev check (8 integrals", (c.CALIB / f"calibrate-{tag}.md").read_text())
        n = len(self.calls())
        c.main(["eval", "--draws", "200"])
        self.assertEqual(len(self.calls()) - n, 2 * len(sp["test"]))  # every test integral, once
        state = c.load(c.EVAL)
        self.assertEqual((state["rubric"], state["runs"]), (tag, 1))
        text = (c.CALIB / f"eval-{tag}.md").read_text()
        self.assertIn("One-shot test: MIT 2026", text)
        self.assertIn(f"{len(sp['test'])} rated integrals", text)
        self.assertIn("Brier", text)
        with self.assertRaises(SystemExit):
            c.main(["eval"])  # once
        n = len(self.calls())
        c.main(["eval", "--again", "--draws", "200"])  # recorded, and nothing is re-rated under the same rubric
        self.assertEqual(len(self.calls()), n)
        state = c.load(c.EVAL)
        self.assertEqual((state["runs"], len(state["history"])), (2, 1))
        cal["rubric"] = "000000000000"
        cal_file.write_text(json.dumps(cal))
        with self.assertRaises(SystemExit):
            c.main(["eval", "--again"])  # the correction must come from the current rubric


if __name__ == "__main__":
    unittest.main()
