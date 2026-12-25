"""Calibration data pipeline (harness/calib.py): parsing, answer checks, anonymity, consistency gates and the
sealed headless runner. Everything runs against a throwaway calibration directory; no real session runs."""
from __future__ import annotations

import contextlib
import importlib
import io
import json
import os
import stat
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "harness"))

FAKE = textwrap.dedent("""\
    import json, os, sys
    args = sys.argv[1:]
    for flag in ("--restricted", "--safe-mode", "--strict-mcp-config", "--no-session-persistence"):
        assert flag in args, flag
    sid = args[args.index("--session-id") + 1]
    tools = [t for t in args[args.index("--tools") + 1].split(",") if t]
    print(json.dumps({{"type": "system", "subtype": "init", "session_id": os.environ.get("FAKE_SID", sid),
                      "model": "claude-opus-5-5", "tools": tools + ["StructuredOutput"] + os.environ.get("FAKE_EXTRA_TOOL", "").split(",")[:1 if os.environ.get("FAKE_EXTRA_TOOL") else 0],
                      "apiKeySource": os.environ.get("FAKE_KEYSRC", "none"), "claude_code_version": "test"}}))
    if os.environ.get("FAKE_READ"):
        print(json.dumps({{"type": "assistant", "message": {{"content": [{{"type": "tool_use", "name": "Read",
                          "input": {{"file_path": os.environ["FAKE_READ"]}}}}]}}}}))
    print(json.dumps({{"type": "result", "is_error": False, "num_turns": 2, "total_cost_usd": 0.01,
                      "structured_output": json.loads(os.environ["FAKE_OUT"])}}))
""")


class CalibCase(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="calib-test-"))
        self.env_before = dict(os.environ)
        os.environ["IBEE_CALIB"] = str(self.tmp / "calibration")
        os.environ["IBEE_SANDBOX"] = str(self.tmp / "sandbox")  # never the real sandbox or its lock
        (self.tmp / "fake_claude.py").write_text(FAKE.format())  # format() turns the {{ }} escapes into braces
        fake = self.tmp / "fake_claude"  # a shell wrapper: the interpreter's path may contain spaces
        fake.write_text(f'#!/bin/sh\nexec "{sys.executable}" "{self.tmp / "fake_claude.py"}" "$@"\n')
        fake.chmod(fake.stat().st_mode | stat.S_IEXEC)
        os.environ["IBEE_CLAUDE"] = str(fake)
        import calib
        self.c = importlib.reload(calib)

    def tearDown(self):
        os.environ.clear()
        os.environ.update(self.env_before)
        import shutil
        shutil.rmtree(self.tmp, ignore_errors=True)


class Parsing(CalibCase):
    def test_schema_errors_nested(self):
        schema = self.c.outcome_schema(["mit-2026-F-P1"], ["Ada Lovelace"])
        good = {"integrals": [{"problem_id": "mit-2026-F-P1", "chapter": "Problem 1", "start_sec": 1.0,
                               "verdict_sec": 300.0, "limit_sec": 300, "confidence": "high", "notes": "",
                               "players": [{"name": "Ada Lovelace", "board": 0, "result": "correct"}]}],
                "matches": [], "unmatched_names": [], "notes": ""}
        self.assertEqual(self.c.schema_errors(good, schema), [])
        bad = json.loads(json.dumps(good))
        bad["integrals"][0]["problem_id"] = "mit-1999-F-P9"
        bad["integrals"][0]["players"][0]["name"] = "Somebody Else"
        bad["integrals"][0]["players"][0]["board"] = 7
        bad["integrals"][0]["extra"] = 1
        errs = self.c.schema_errors(bad, schema)
        self.assertEqual(len(errs), 4, errs)

    def test_ids_and_limits(self):
        self.assertEqual(self.c.problem_id(2026, "SF", 2, "main", 1), "mit-2026-SF2-P1")
        self.assertEqual(self.c.problem_id(2024, "F", 0, "lightning", 3), "mit-2024-F-L3")
        self.assertEqual(self.c.problem_id(2025, "RS", 0, "tiebreaker", 1), "mit-2025-RS-TB1")
        self.assertEqual(self.c.limit_for(2023, "QF", "main"), 120)
        self.assertEqual(self.c.limit_for(2023, "F", "tiebreaker"), 240)
        self.assertEqual(self.c.limit_for(2025, "SF", "main"), 240)
        self.assertEqual(self.c.limit_for(2026, "F", "main"), 300)
        self.assertEqual(self.c.limit_for(2024, "QF", "lightning"), 60)

    def test_captions_and_start_cues(self):
        d = self.c.MEDIA / "vid1"
        d.mkdir(parents=True)
        events = [{"tStartMs": 1000, "segs": [{"utf8": "okay both players ready?"}]},
                  {"tStartMs": 5000, "segs": [{"utf8": "Three,"}]},
                  {"tStartMs": 6000, "segs": [{"utf8": "two, one, integrate."}]},
                  {"tStartMs": 7000},
                  {"tStartMs": 200000, "segs": [{"utf8": "this integral is"}, {"utf8": " nice"}]},
                  {"tStartMs": 400000, "segs": [{"utf8": "3, 2, 1, integrate!"}]}]
        (d / "captions.json3").write_text(json.dumps({"events": events}))
        lines = self.c.caption_lines("vid1")
        self.assertEqual(lines[3], (200.0, "this integral is nice"))
        self.assertEqual(self.c.start_cues(lines), [6.0, 400.0])

    def test_rosters(self):
        self.c.PDFS.mkdir(parents=True)
        (self.c.PDFS / "pastresults.html").write_text(
            "<h2>2025 Results</h2><p>The 44th Annual Integration Bee took place on a Wednesday. Eight advanced:</p>"
            "<p>The top four students in 2025 were (pictured):</p><ul><li>Ada Lovelace (Grand Integrator)</li>"
            "<li>Bo Li</li><li>Cy Young</li><li>Di Wu</li></ul><p>From left to right: Bo Li, Ada Lovelace.</p>"
            "<h3>2025 Qualifiers</h3><p>The following students qualified for the 2025 bee (in alphabetical order):</p>"
            "<ul><li>Ada Lovelace</li><li>Bo Li</li></ul><h2>2024 Results</h2>")
        r = self.c.rosters()
        self.assertEqual(r[2025]["top4"], ["Ada Lovelace", "Bo Li", "Cy Young", "Di Wu"])
        self.assertEqual(r[2025]["champion"], "Ada Lovelace")
        self.assertEqual(r[2025]["qualifiers"], ["Ada Lovelace", "Bo Li"])
        self.assertEqual(r[2024]["qualifiers"], [])


class Answers(CalibCase):
    def row(self, **kw):
        base = {"kind": "definite", "var": "x", "integrand_sympy": "x**2", "lower_sympy": "0", "upper_sympy": "3",
                "answer_sympy": "9", "breakpoints_sympy": "", "domain_sympy": ""}
        base.update(kw)
        return base

    def test_definite_pass_and_fail(self):
        self.assertEqual(self.c.check_answer("", self.c._verification(self.row()))[0], "pass")
        self.assertEqual(self.c.check_answer("", self.c._verification(self.row(answer_sympy="10")))[0], "fail")

    def test_indefinite_pass_fail_and_infinite_domain(self):
        ok = self.row(kind="indefinite", integrand_sympy="1/x", answer_sympy="log(x)", domain_sympy="0,oo")
        v = self.c._verification(ok)
        self.assertEqual(v["domain"], ["0.5", "2.5"])  # never sample at infinity
        self.assertEqual(self.c.check_answer("", v)[0], "pass")
        wrong = self.c._verification(dict(ok, answer_sympy="log(x) + x/1000"))
        self.assertEqual(self.c.check_answer("", wrong)[0], "fail")

    def test_other_kinds_are_manual(self):
        v = self.c._verification(self.row(kind="other", integrand_sympy="", lower_sympy="", upper_sympy=""))
        self.assertEqual(v["method"], "manual")
        self.assertEqual(self.c.check_answer("", v)[0], "manual")

    def test_second_transcription_comparison(self):
        n = self.c.norm_latex
        self.assertEqual(n(r"\int_{0}^{\infty} \left( \frac{1}{x} \right)\,\mathrm{d}x"),
                         n(r"\int_0^\infty (\dfrac{1}{x}) dx"))
        self.assertNotEqual(n(r"\int_0^1 x^2\,dx"), n(r"\int_0^1 x^3\,dx"))
        first = {"answer": r"\frac{\pi^2-9}{3}", "var": "x", "sympy": {"answer": "(pi**2 - 9)/3"}}
        self.assertTrue(self.c.same_answer(first, {"answer_latex": r"\frac{\pi^{2}}{3}-3", "answer_sympy": "",
                                                   "var": "x"}))
        self.assertTrue(self.c.same_answer(first, {"answer_latex": "?", "answer_sympy": "pi**2/3 - 3", "var": "x"}))
        self.assertFalse(self.c.same_answer(first, {"answer_latex": r"\frac{\pi^{2}}{3}-2",
                                                    "answer_sympy": "pi**2/3 - 2", "var": "x"}))

    def test_usable_needs_a_check_or_a_second_reading(self):
        u = self.c.problem_usable
        self.assertTrue(u({"check": {"status": "pass"}}))
        self.assertFalse(u({"check": {"status": "fail"}}))
        self.assertFalse(u({"check": {"status": "manual"}, "second": {"agree": False}}))
        self.assertTrue(u({"check": {"status": "unstable"}, "second": {"agree": True}}))
        self.assertTrue(u({"check": {"status": "fail"}, "accepted": {"by": "user", "note": "read the PDF"}}))

    def test_finite_domain(self):
        f = self.c.finite_domain
        self.assertEqual(f("1, oo"), ["1.5", "3.5"])
        self.assertEqual(f("-oo,0"), ["-2.5", "-0.5"])
        self.assertIsNone(f("-oo,oo"))
        self.assertIsNone(f("2,1"))
        self.assertIsNone(f("nonsense"))


class Anonymity(CalibCase):
    def test_solver_ids_are_salted_and_stable(self):
        a = self.c.solver_id("Kurt  Gödel")       # letters that no hexadecimal hash can hold by chance
        self.assertEqual(a, self.c.solver_id("kurt gödel"))
        self.assertNotIn("kurt", a.lower())
        self.c.SALT.write_text("another-salt")
        self.assertNotEqual(a, self.c.solver_id("Kurt Gödel"))

    def test_notes_carry_no_names(self):
        pairs = {"s-1": "Ada Lovelace"}
        out = self.c._scrub("Ada answered first; lovelace boxed it, then Ada erased it", pairs)
        self.assertNotIn("Ada", out)
        self.assertNotIn("ovelace", out)


def _rs_integrals(c, year):
    """20 regular-season integrals, 16 players x 5 appearances on boards 1-4."""
    players = [c.solver_id(f"Player {k}") for k in range(16)]
    out = []
    for j in range(20):
        four = [players[(4 * j + b) % 16] for b in range(4)]
        out.append({"problem": f"mit-{year}-RS-P{j + 1}", "chapter": f"Problem {j + 1}", "start_sec": 100.0 + 300 * j,
                    "verdict_sec": 225.0 + 300 * j, "limit_stated_sec": 120, "confidence": "high", "notes": "",
                    "players": [{"solver": s, "board": b + 1, "result": "correct" if b < 2 else "incorrect"}
                                for b, s in enumerate(four)]})
    return players, out


def _rs_problems(year):
    return [{"id": f"mit-{year}-RS-P{j + 1}", "year": year, "round": "RS", "item": "main", "limit_sec": 120,
             "check": {"status": "pass", "message": ""}} for j in range(20)]


class Gates(CalibCase):
    def seed(self, year=2026):
        c = self.c
        c.save(c.PROBS / f"{year}_regular_season.yaml", {"duplicate_ids": [], "problems": _rs_problems(year)})
        for r in ("quarterfinal", "semifinal", "finals"):
            c.save(c.PROBS / f"{year}_{r}.yaml", {"duplicate_ids": [], "problems": []})
        for y in c.YEARS:
            if y != year:
                for r in c.ROUNDS:
                    c.save(c.PROBS / f"{y}_{r}.yaml", {"duplicate_ids": [], "problems": []})
        players, ints = _rs_integrals(c, year)
        c.save(c.VIDEOS, [{"id": "rs", "year": year, "round": "regular_season", "title": f"{year} RS"}])
        c.save(c.OUTCOMES / "rs.yaml", {"video": "rs", "year": year, "round": "regular_season", "start_cues": 20,
                                       "integrals": ints, "matches": []})
        return players, ints

    def test_clean_regular_season_passes(self):
        self.seed()
        fails, warns = self.c.check_report()
        self.assertEqual(fails, [])

    def test_regular_season_structure_failures(self):
        players, ints = self.seed()
        ints[0]["players"][3]["board"] = 2
        ints[1]["players"][0]["solver"] = self.c.solver_id("Gate Crasher")
        self.c.save(self.c.OUTCOMES / "rs.yaml", {"video": "rs", "year": 2026, "round": "regular_season",
                                                  "start_cues": 20, "integrals": ints, "matches": []})
        fails, _ = self.c.check_report()
        self.assertTrue(any("boards [1, 2, 2, 3]" in f for f in fails), fails)
        self.assertTrue(any("want 16 players x 5" in f for f in fails), fails)

    def test_unnamed_players_stay_anonymous(self):
        c = self.c
        players, ints = self.seed()
        ghost = players[15]  # the captions never name this player: all 5 of their slots are "unknown"
        for i in ints:
            for pl in i["players"]:
                if pl["solver"] == ghost:
                    pl["solver"] = "unknown"
        c.save(c.OUTCOMES / "rs.yaml", {"video": "rs", "year": 2026, "round": "regular_season", "start_cues": 20,
                                       "integrals": ints, "matches": []})
        fails, warns = c.check_report()
        self.assertEqual(fails, [])
        self.assertIn("2026 RS: 1 player(s) never named; their 5 results count as anonymous", warns)
        rows = c.observations()
        anon = [r for r in rows if r["solver"].startswith("anon-")]
        self.assertEqual((len(rows), len(anon), len({r["solver"] for r in anon})), (80, 5, 5))  # one-off solvers
        ints[0]["players"][0]["solver"] = "unknown"  # a sixth unnamed slot cannot be a 16th player's five
        c.save(c.OUTCOMES / "rs.yaml", {"video": "rs", "year": 2026, "round": "regular_season", "start_cues": 20,
                                       "integrals": ints, "matches": []})
        self.assertTrue(any("6 unnamed slots" in f for f in c.check_report()[0]))

    def test_link_joins_one_person_across_years(self):
        c = self.c
        players, ints = self.seed(2026)
        heard = {players[0]: "Kay", players[1]: "Bee"}  # outcomes store the hash of the name as heard
        for i in ints:
            for pl in i["players"]:
                pl["solver"] = c.solver_id(heard[pl["solver"]]) if pl["solver"] in heard else pl["solver"]
        c.save(c.OUTCOMES / "rs.yaml", {"video": "rs", "year": 2026, "round": "regular_season", "start_cues": 20,
                                       "integrals": ints, "matches": []})
        c.remember_names({c.solver_id(n): n for n in heard.values()})
        quiet = contextlib.redirect_stdout(io.StringIO())
        with quiet:
            c.main(["link", "Kay", "Kay Fullname"])
        rows = c.observations()
        self.assertIn(c.solver_id("Kay Fullname"), {r["solver"] for r in rows})
        self.assertNotIn(c.solver_id("Kay"), {r["solver"] for r in rows})
        with self.assertRaises(SystemExit), quiet:  # both names play in 2026: two different people
            c.main(["link", "Bee", "Player 2"])
        with self.assertRaises(SystemExit), quiet:
            c.main(["link", "Nobody Heard", "Kay Fullname"])

    def test_fit_exclusions(self):
        c = self.c
        p = {"id": "x", "limit_sec": 180, "check": {"status": "pass"}}
        i = {"confidence": "high", "limit_stated_sec": 180, "start_sec": 100, "verdict_sec": 290, "notes": ""}
        self.assertIsNone(c.excluded(i, p))
        self.assertEqual(c.excluded(i, None), "not in the round PDFs")
        self.assertIn("bell or early stop", c.excluded({**i, "verdict_sec": 220}, p))
        self.assertIn("low-confidence", c.excluded({**i, "confidence": "low"}, p))
        self.assertIn("stated limit 120s", c.excluded({**i, "limit_stated_sec": 120}, p))
        self.assertIn("not confirmed", c.excluded(i, {**p, "check": {"status": "fail"}}))
        players, ints = self.seed()
        ints[0]["confidence"] = "low"
        ints[1]["players"][0]["result"] = "unknown"
        c.save(c.OUTCOMES / "rs.yaml", {"video": "rs", "year": 2026, "round": "regular_season", "start_cues": 20,
                                       "integrals": ints, "matches": []})
        rows = c.observations()
        self.assertEqual(len(rows), 80 - 4 - 1)
        self.assertNotIn("mit-2026-RS-P1", {r["problem"] for r in rows})
        self.assertEqual(sum(r["solved"] for r in rows), 2 * 19 - 1)

    def test_answer_fail_blocks(self):
        c = self.c
        self.seed()
        data = c.load(c.PROBS / "2026_regular_season.yaml")
        data["problems"][0]["check"] = {"status": "fail", "message": "quad=1 answer=2"}
        c.save(c.PROBS / "2026_regular_season.yaml", data)
        fails, _ = c.check_report()
        self.assertIn("mit-2026-RS-P1: not confirmed (answer check fail; second pass not run)", fails)
        data["problems"][0]["second"] = {"agree": True}  # an independent transcription agrees: usable
        c.save(c.PROBS / "2026_regular_season.yaml", data)
        self.assertEqual(c.check_report()[0], [])

    def test_bracket_consistency(self):
        c = self.c
        players, _ = self.seed()
        a, b, x, y = players[:4]
        qf = {"video": "qf", "year": 2026, "round": "semifinal", "start_cues": 1, "matches": [
            {"chapter": "Semifinal 1", "players": [a, b], "winner": a, "final_score": "2-1"},
            {"chapter": "Semifinal 2", "players": [x, y], "winner": x, "final_score": "1-0"}],
            "integrals": [{"problem": "unlisted", "chapter": "Semifinal 1", "start_sec": 0, "verdict_sec": 250,
                           "limit_stated_sec": 0, "confidence": "high", "notes": "",
                           "players": [{"solver": a, "board": 0, "result": "correct"},
                                       {"solver": b, "board": 0, "result": "incorrect"}]},
                          {"problem": "unlisted", "chapter": "Semifinal 2", "start_sec": 0, "verdict_sec": 250,
                           "limit_stated_sec": 0, "confidence": "high", "notes": "",
                           "players": [{"solver": x, "board": 0, "result": "correct"},
                                       {"solver": y, "board": 0, "result": "incorrect"}]}]}
        fin = {"video": "f", "year": 2026, "round": "finals", "start_cues": 1,
               "matches": [{"chapter": "Final", "players": [a, y], "winner": a, "final_score": "3-2"}],
               "integrals": [{"problem": "unlisted", "chapter": "Final", "start_sec": 0, "verdict_sec": 300,
                              "limit_stated_sec": 0, "confidence": "high", "notes": "",
                              "players": [{"solver": a, "board": 0, "result": "correct"},
                                          {"solver": y, "board": 0, "result": "correct"}]}]}
        c.save(c.OUTCOMES / "qf.yaml", qf)
        c.save(c.OUTCOMES / "f.yaml", fin)
        c.save(c.VIDEOS, c.load(c.VIDEOS) + [{"id": "qf", "year": 2026, "round": "semifinal", "title": "SF"},
                                             {"id": "f", "year": 2026, "round": "finals", "title": "F"}])
        fails, _ = c.check_report()
        self.assertIn("2026: semifinal winners are not the finals players", fails)


class Runner(CalibCase):
    schema = {"type": "object", "additionalProperties": False, "required": ["n"],
              "properties": {"n": {"type": "integer"}}}

    def test_clean_run(self):
        os.environ["FAKE_OUT"] = json.dumps({"n": 5})
        out, info = self.c.headless("q", self.schema)
        self.assertEqual(out, {"n": 5})
        self.assertEqual(info["model"], "claude-opus-5-5")

    def test_api_key_stops_everything(self):
        os.environ.update(FAKE_OUT=json.dumps({"n": 5}), FAKE_KEYSRC="ANTHROPIC_API_KEY")
        with self.assertRaises(self.c.CalibStop):
            self.c.headless("q", self.schema)

    def test_invalid_runs(self):
        cases = [dict(FAKE_OUT=json.dumps({"n": "five"})),
                 dict(FAKE_OUT=json.dumps({"n": 5}), FAKE_EXTRA_TOOL="Bash"),
                 dict(FAKE_OUT=json.dumps({"n": 5}), FAKE_SID="00000000-0000-0000-0000-000000000000")]
        for env in cases:
            for k in ("FAKE_EXTRA_TOOL", "FAKE_SID"):
                os.environ.pop(k, None)
            os.environ.update(env)
            with self.assertRaises(self.c.CalibInvalid, msg=str(env)):
                self.c.headless("q", self.schema)

    def test_read_outside_the_box_is_invalid(self):
        box = self.tmp / "box"
        box.mkdir()
        os.environ.update(FAKE_OUT=json.dumps({"n": 5}), FAKE_READ=str(ROOT / "problems" / "ib-0001.yaml"))
        with self.assertRaises(self.c.CalibInvalid):
            self.c.headless("q", self.schema, box=box, tools="Read")
        os.environ["FAKE_READ"] = str(box / "round.pdf")
        out, _ = self.c.headless("q", self.schema, box=box, tools="Read")
        self.assertEqual(out, {"n": 5})
        os.environ["FAKE_READ"] = "./round.pdf"  # relative to the session's own directory: inside
        self.assertEqual(self.c.headless("q", self.schema, box=box, tools="Read")[0], {"n": 5})
        for outside in ("../secret.txt", str(self.tmp / "box2" / "x.pdf")):  # a sibling that shares the prefix
            os.environ["FAKE_READ"] = outside
            with self.assertRaises(self.c.CalibInvalid, msg=outside):
                self.c.headless("q", self.schema, box=box, tools="Read")


class SpotCheck(CalibCase):
    def test_sample_confirm_and_purge_gate(self):
        c = self.c
        _, ints = _rs_integrals(c, 2025)
        c.save(c.PROBS / "2025_regular_season.yaml", {"duplicate_ids": [], "problems": _rs_problems(2025)})
        c.save(c.OUTCOMES / "rs.yaml", {"video": "rs", "year": 2025, "round": "regular_season", "integrals": ints,
                                       "matches": []})
        (c.MEDIA / "rs").mkdir(parents=True)
        quiet = contextlib.redirect_stdout(io.StringIO())
        quiet.__enter__()
        self.addCleanup(quiet.__exit__, None, None, None)
        c.main(["spotcheck"])
        items = c.load(c.SPOT)["items"]
        self.assertEqual(len(items), c.SPOT_N)
        self.assertEqual(len({i["key"] for i in items}), c.SPOT_N)
        with self.assertRaises(SystemExit):
            c.main(["purge"])  # not confirmed yet
        self.assertTrue(c.MEDIA.exists())
        c.main(["spotcheck", "--confirm", "all"])
        c.main(["spotcheck", "--wrong", items[0]["key"]])
        self.assertFalse(c.spotcheck_passed())
        c.main(["spotcheck", "--confirm", items[0]["key"]])
        self.assertTrue(c.spotcheck_passed())
        # a wrong item passes only once a correction for that integral is recorded, and the data then reflects it
        it = items[1]
        c.main(["spotcheck", "--wrong", it["key"]])
        self.assertFalse(c.spotcheck_passed())
        name = "Player %d" % next(k for k in range(16) if c.solver_id(f"Player {k}") == it["players"][0]["solver"])
        flip = "incorrect" if it["players"][0]["result"] == "correct" else "correct"
        c.main(["correct", it["video"], it["problem"], "--player", name, "--result", flip, "--by", "user",
                "--note", "board read on video"])
        self.assertTrue(c.spotcheck_passed())
        got = [i for d in c.all_outcomes() for i in d["integrals"]
               if i["problem"] == it["problem"] and abs(i["start_sec"] - it["start_sec"]) < 5][0]
        self.assertEqual(got["players"][0]["result"], flip)
        self.assertTrue(got["corrected"])
        self.assertEqual(c.load(c.OUTCOMES / "rs.yaml")["integrals"][0]["players"][0]["result"],
                         ints[0]["players"][0]["result"])  # the extracted file itself is untouched
        # names reach free text in many spellings; purge keeps none of them, and the data itself is unchanged
        c.remember_names({c.solver_id(f"Player {k}"): f"Player {k}" for k in range(16)} |
                         {c.solver_id("Zed Quorra"): "Zed Quorra"})
        data = c.load(c.OUTCOMES / "rs.yaml")
        data["integrals"][0]["notes"] = "Captions say 'Zeddo' for Zed Quorra; Quorra was right, Zedd Qora not"
        data["notes"] = "garbled: Quora / Zedqora"
        data["matches"] = [{"chapter": "QF1", "players": [], "winner": "x", "final_score": "2-1; Zed won the tiebreak"}]
        c.save(c.OUTCOMES / "rs.yaml", data)
        c.save(c.CORRECTIONS, [dict(c.load(c.CORRECTIONS)[0], note="Zed Quorra's board was right")])
        c.save(c.VIDEOS, [{"id": "rs", "year": 2025, "round": "regular_season", "title": "2025 RS"}])
        before = c.observations()
        self.assertEqual(len(before), 80)
        self.assertTrue(any(r["solved"] for r in before) and not all(r["solved"] for r in before))
        c.save(c.VIDEOS, [{"id": "rs", "year": 2025, "round": "regular_season", "title": "with zed quorra"}])
        with self.assertRaises(SystemExit):
            c.main(["purge"])  # a name outside the free text: refuse, delete nothing
        self.assertTrue(c.MEDIA.exists() and c.NAMES.exists())
        c.save(c.VIDEOS, [{"id": "rs", "year": 2025, "round": "regular_season", "title": "2025 RS"}])
        c.main(["purge"])
        self.assertFalse(c.MEDIA.exists())
        self.assertFalse(c.NAMES.exists())
        out = c.load(c.OUTCOMES / "rs.yaml")
        self.assertEqual((out["integrals"][0]["notes"], out["notes"], out["matches"][0]["final_score"]), ("", "", "2-1"))
        for f in c.NAMED_FILES():
            if f.exists():
                for word in ("Zed", "Quorra", "Zeddo", "Qora", "Quora", "Player"):
                    self.assertNotIn(word, f.read_text(), f"{word} in {f.name}")
        self.assertEqual(c.observations(), before)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            c.main(["status"])
        self.assertIn("captions purged", buf.getvalue())  # gone on purpose, not missing


if __name__ == "__main__":
    unittest.main()
