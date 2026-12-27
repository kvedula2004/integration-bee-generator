#!/usr/bin/env python3
"""ibee — integration bee problem database harness.

The database is a directory of YAML files (problems/<id>.yaml, one per problem;
problems/tests/<name>.yaml for assembled tests). It is gitignored: problems are private.

Two independent frameworks use it. Question creation (bank, atlas, taste, batch-start, next, ideate, recheck,
judge, write-run, new, verify, check, review-run, review-packet, review-stats, settle, supersede, adopt,
batch-finish, archive, lint, stamp-legacy, index, feedback, feedback-import) puts reviewed problems into the
database. Test generation (test-next, query, stats, test-stats, render) only reads them, except that
render --mark-used marks a test's problems as used.
The database is the only link between the two.

Workflow (code owns the order of steps; the session does the step it is given)
  batch-start NAME --count N --audience A --flavor F --format R --time-limit SEC --min-diff D --max-diff D
                           start a question-creation batch; every value is the user's choice
  next [BATCH] [--json]    the one next step for a batch: settle, ideate, judge, write, verify, fix, rate, review-1,
                           review-2, late-ruling, raise, finish; or wait for the user: out-of-ideas, stopped
  ideate --batch B         sealed inventors hand in ideas; code checks each one (--more: one round past the limit)
  judge --batch B          a sealed judge scores the ideas; code picks the winners
  write-run --batch B      each winner is written up in its own sealed session
  next --feedback          what the feedback workflow still has to do (import, archive, revise, recalibrate)
  settle BATCH             archive a batch's non-novel problems and reopen their slots; move changed ones to new ids
  adopt ID... --batch B    bring problems set aside only for their length into a batch whose limit they fit (new ids)
  supersede ID             move a problem changed after review to a new id with no reviews (archives the old id)
  batch-finish BATCH       index the database and print the batch report (no answers)
  test-next TEST           the one next step for a test: spec, select, render, inspect, complete

Commands
  new [--batch NAME]       print the next free id and a YAML skeleton (--batch reserves it in a slot)
  verify [ID ...|--all]    answer check (numeric, or exact/family if unstable) + single-integral statement
                           + elementary-answer + novelty checks
  check [ID ...|--all]     only the single-integral statement, elementary-answer and novelty checks
  recheck --batch B        check a batch's unjudged ideas again, after the engine or the bank changed
  bank CMD                 the private bank of known problems (fetch, read, import, build, exam, find, status; see bank.py)
  atlas                    what real papers overuse, and rare combinations
  taste ACTION             the user's picks that the judge is tested against (make, record, test, accept, status)
  archive                  move rejected problems out of the database into problems_archive/
  index                    rebuild problems/INDEX.md and problems/index.json
  query [filters]          list problems matching metadata filters
  feedback ID ...          append a feedback entry to a problem
  feedback-import FILE     import a filled-in calibration feedback YAML (from render --style calibration)
  render TEST|--ids ...    build a LaTeX/PDF test (answers + solutions at the end)
  review-run ID ...|--batch NAME --block B   sealed review: one fresh headless Claude Code session per
                           problem (blind solve, then reveal); code audits it and writes the review block
  review-packet ID ...     print exactly what review-run sends a reviewer (--reveal adds the reveal phase)
  review-stats             provenance, blind-answer agreement, voided runs, reviewer score agreement
  stats                    distribution of the database by difficulty/technique/flavor
  test-stats TEST          read-only summary of an assembled test (time, novelty, technique spread)
  lint [ID ...]            check that problem files follow the schema
  stamp-legacy [ID ...]    one-time: give reviews written before content hashes existed today's hash

Gates (code, not prompts): a batch's --time-limit and a live test's time_limit_sec cap every problem's
meta.est_time_sec (verify, next, test-next, test-stats and render enforce it); only review-run writes reviews, each from its own sealed session with a
recorded blind answer (older reviews carry legacy: true); a review vouches for a content hash of the
statement/answer, so editing either voids it; final_audit can only follow a current novel novelty_review; `verified` comes only
from verify and `used` only from render --mark-used; render and test-stats accept only ready problems
(ready_reasons).

Run with the project venv:  .venv/bin/python harness/ibee.py <command> ...
"""
from __future__ import annotations

import argparse
import copy
import datetime as dt
import hashlib
import json
import math
import os
import random
import re
import shlex
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import uuid
from collections import Counter
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
PROBLEMS = Path(os.environ.get("IBEE_DB", ROOT / "problems"))
TESTS = PROBLEMS / "tests"
ARCHIVE = Path(os.environ.get("IBEE_ARCHIVE", ROOT / "problems_archive"))  # rejected problems (not in the database)
OUT = Path(os.environ.get("IBEE_OUT", ROOT / "tests_out"))
TEMPLATES = ROOT / "harness" / "templates"

sys.path.insert(0, str(Path(__file__).resolve().parent))

ID_RE = re.compile(r"^ib-(\d{4,})$")

AUDIENCES = {"high-school", "college", "open"}
FORMATS = {"written-qualifier", "live-early", "live-middle", "live-final", "tiebreaker", "practice"}
FLAVORS = {"mit", "uk", "famat", "hs-contest", "college-generic", "kaizo", "classic"}
STATUSES = {"draft", "verified", "approved", "rejected", "used"}
READY_STATUSES = ("verified", "approved", "used")  # the only statuses a test may use
# What a review vouches for: changing any of these voids both reviews (see content_hash).
CONTENT_FIELDS = ("kind", "statement", "answer", "choices", "correct_choice")
# Reviews written before content hashes existed may be stamped once with `stamp-legacy`.
LEGACY_CUTOFF = "2026-12-10"
# How original a round's problems must be (user, 2026-12-22). `each`: the lowest novelty_score either reviewer may give;
# `mean`: of final_audit.novelty_score over a batch or test; `at_floor`: the largest share of problems at `each`.
NOVELTY_BARS = {"live-final": {"each": 3, "mean": 3.5}, "practice": None}
DEFAULT_BAR = {"each": 2, "mean": 2.75, "at_floor": 1 / 3}   # written-qualifier, and every other live round
# A problem that crosses any of these must not be checked in floating point at its printed size.
LARGE_EXPONENT = 100
MAX_MAGNITUDE = 10 ** 300
MIN_MAGNITUDE = 1e-8
MAX_DYNAMIC_RANGE = 10 ** 30
MAX_SIGN_CHANGES = 40
STABILITY_TOL = 1e-12
SYMBOLIC_TIMEOUT = 60
FAMILY_MIN_INSTANCES = 3
FAMILY_MAX_INSTANCE = 30
REQUIRED = ["id", "status", "kind", "statement", "answer", "solution", "verification", "meta"]
META_REQUIRED = ["audience", "difficulty", "est_time_sec", "techniques", "flavor", "format", "shock_factor"]

SKELETON = """\
id: {id}
created: {date}
status: draft            # draft | verified | approved | rejected | used
kind: definite           # definite | indefinite | other (limit/sum/integral-adjacent)
statement: |-            # full LaTeX math (no $), as shown to contestants
  \\int_0^{{1}} \\frac{{\\ln(1+x)}}{{1+x^2}}\\,dx
answer: |-               # LaTeX, simplest accepted form (indefinite: omit +C)
  \\frac{{\\pi}}{{8}}\\ln 2
solution: |-             # readable LaTeX: Key idea, numbered steps, answer (integral-construction -> Writing the solution)
  \\textbf{{Key idea.}} After $x=\\tan\\theta$, the reflection $\\theta\\mapsto\\frac{{\\pi}}{{4}}-\\theta$ turns the log into a constant minus itself.
  \\begin{{steps}}
  \\item Put $x=\\tan\\theta$, so $dx=\\sec^2\\theta\\,d\\theta$ and $1+x^2=\\sec^2\\theta$:
  \\[ I=\\int_0^{{\\pi/4}}\\ln(1+\\tan\\theta)\\,d\\theta. \\]
  \\item Under $\\theta\\mapsto\\frac{{\\pi}}{{4}}-\\theta$, $1+\\tan\\theta$ becomes $\\frac{{2}}{{1+\\tan\\theta}}$, so
  \\[ I=\\int_0^{{\\pi/4}}\\big(\\ln 2-\\ln(1+\\tan\\theta)\\big)\\,d\\theta=\\frac{{\\pi}}{{4}}\\ln 2-I. \\]
  \\end{{steps}}
  So $I=\\frac{{\\pi}}{{8}}\\ln 2$.
verification:
  method: definite       # definite | indefinite | symbolic | family | expression | manual
  var: x
  integrand: log(1+x)/(1+x**2)   # sympy syntax
  lower: "0"
  upper: "1"
  answer: pi/8*log(2)            # sympy syntax
  # indefinite: give `antiderivative` and `domain: [a, b]` (real interval to sample)
  # expression: give `expr` (sympy, e.g. Limit/Sum/Integral) compared against `answer`
  # breakpoints: ["1/2"]         # optional interior singular points for quad
  # oscillatory: {{omega: 1}}    # infinite oscillatory tail (sin/cos): uses mpmath.quadosc
  status: unverified
meta:
  audience: college      # high-school | college | open
  difficulty: 5          # 1-10, see .claude/skills/integral-difficulty
  est_time_sec: 90       # strong competitor, live conditions
  techniques: [trig-sub, king-property]
  flavor: [mit]          # mit | uk | famat | hs-contest | college-generic | kaizo | classic ...
  format: [live-middle, written-qualifier]
  shock_factor: 2        # 1-5, see .claude/skills/integral-shock-factor
  answer_form: log-pi    # e.g. rational, pi, log, log-pi, sqrt, zeta, catalan, elementary-fn
  tags: []
  inspiration: ""        # technique/idea it draws on; must NOT be a copy or re-parametrization of a known problem
author: ""               # who generated it (e.g. claude-gen-<batch>)
novelty_review: {{}}       # written only by `ibee review-run` (sealed first reviewer); never edit
final_audit: {{}}          # written only by `ibee review-run` (sealed adversarial auditor); never edit
feedback: []
"""


# ---------------------------------------------------------------- io helpers
def load(path: Path) -> dict:
    with open(path) as f:
        return yaml.safe_load(f) or {}


class _Literal(str):
    pass


def _literal_repr(dumper, data):
    return dumper.represent_scalar("tag:yaml.org,2002:str", data, style="|")


yaml.SafeDumper.add_representer(_Literal, _literal_repr)


def _prep(obj):
    if isinstance(obj, dict):
        return {k: _prep(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_prep(v) for v in obj]
    if isinstance(obj, str) and ("\n" in obj or "\\" in obj):
        return _Literal(obj)
    return obj


def save(path: Path, data: dict) -> None:
    """Write atomically: a crash or a concurrent reader never sees a half-written file."""
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=f".{path.name}.", suffix=".tmp")
    try:
        with os.fdopen(fd, "w") as f:
            yaml.safe_dump(_prep(data), f, sort_keys=False, allow_unicode=True, width=1000)
        os.chmod(tmp, path.stat().st_mode & 0o777 if path.exists() else 0o644)  # mkstemp makes 0600
        os.replace(tmp, path)
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise


def problem_files() -> list[Path]:
    return sorted(p for p in PROBLEMS.glob("ib-*.yaml"))


def all_problems() -> list[dict]:
    return [load(p) for p in problem_files()]


def problem_path(pid: str) -> Path:
    p = PROBLEMS / f"{pid}.yaml"
    if not p.exists():
        sys.exit(f"no such problem: {pid}")
    return p


# ---------------------------------------------------------------- verification
def _sym(s, local):
    import sympy as sp
    from sympy.parsing.sympy_parser import (parse_expr, standard_transformations,
                                            implicit_multiplication_application,
                                            convert_xor)
    tr = standard_transformations + (implicit_multiplication_application, convert_xor)
    return parse_expr(str(s), local_dict=local, transformations=tr)


def _locals(var):
    import sympy as sp
    x = sp.Symbol(var, real=True)
    names = {var: x, "e": sp.E, "E": sp.E, "pi": sp.pi, "oo": sp.oo, "inf": sp.oo,
             "G": sp.Catalan, "Catalan": sp.Catalan, "gamma": sp.gamma,
             "EulerGamma": sp.EulerGamma, "zeta": sp.zeta, "floor": sp.floor,
             "ceiling": sp.ceiling, "Abs": sp.Abs, "abs": sp.Abs, "ln": sp.log,
             "phi": sp.GoldenRatio, "GoldenRatio": sp.GoldenRatio}
    return x, names


MAX_TERMS = 5000          # a printed sum or product that needs more terms than this at one point is not added up


def _accumulate(term, a, b, product: bool = False):
    """Sum (or product) of term(k) for k = a..b. b may be a computed number such as floor(x), or infinity: then the terms are
    taken until 25 in a row change nothing. An empty range gives 0 (or 1)."""
    import mpmath as mp
    out, quiet, k, b = mp.mpf(1 if product else 0), 0, mp.ceil(a), mp.mpf(b)
    if not mp.isfinite(k) or mp.isfinite(b) and b - k > MAX_TERMS:
        raise TimeoutError("a printed sum or product has too many terms to add up")
    first = k
    while k <= b:
        t = term(k)
        out = out * t if product else out + t
        if mp.isinf(b):
            quiet = quiet + 1 if abs(t - 1 if product else t) <= mp.eps * (1 if product else abs(out)) else 0
            if quiet == 25:
                break
            if k - first > MAX_TERMS:
                raise TimeoutError("a printed infinite sum or product converges too slowly to add up")
        k += 1
    return out


def numeric(x, expr):
    """expr as a function of x in mpmath. sympy's own code cannot do a sum whose end is floor(x) or infinity, or any product."""
    import sympy as sp
    from sympy.printing.lambdarepr import MpmathPrinter

    class Printer(MpmathPrinter):
        def _print_Sum(self, e, product=False):
            out = self._print(e.function)
            for k, a, b in e.limits:      # the first limit is the innermost
                out = f"_accumulate(lambda {self._print(k)}: {out}, {self._print(a)}, {self._print(b)}, {product})"
            return out

        def _print_Product(self, e):
            return self._print_Sum(e, product=True)
    expr = sp.sympify(expr)
    if not expr.has(sp.Sum, sp.Product):
        return sp.lambdify(x, expr, modules=["mpmath"])
    plain = {"fully_qualified_modules": False, "inline": True, "allow_unknown_functions": True, "user_functions": {}}
    return sp.lambdify(x, expr, modules=[{"_accumulate": _accumulate}, "mpmath"], printer=Printer(plain))


def _strip_limits(stmt: str) -> str:
    """Drop integral/sum limits and (-1)^k signs, which are not powers of the integrand."""
    s = re.sub(r"\\(?:int|sum|prod)\s*(?:_\{[^{}]*\}|_\S)?\s*(?:\^\{[^{}]*\}|\^\S+)?", " ", str(stmt))
    return re.sub(r"\(\s*-\s*1\s*\)\s*\^\{?[^{}\s]*\}?", " ", s)


def large_exponents(p: dict, loc: dict, x) -> list[int]:
    """Literal exponents >= LARGE_EXPONENT on non-constant bases, in the statement or the integrand."""
    import sympy as sp
    found = [int(m) for m in re.findall(r"(?<![0-9\s])\s*\^\{?\s*-?(\d{3,})", _strip_limits(p.get("statement", "")))]
    v = p.get("verification") or {}
    if "integrand" in v:
        try:
            f = _sym(v["integrand"], loc)
            found += [int(abs(e.exp)) for e in f.atoms(sp.Pow)
                      if e.exp.is_number and e.exp.is_real and e.base.has(x) and abs(e.exp) >= 1]
        except Exception:  # noqa: BLE001 - a parse failure is reported by the check itself
            pass
    return sorted({e for e in found if e >= LARGE_EXPONENT})


def large_frequencies(p: dict, loc: dict, x) -> list:
    """Constant rates >= LARGE_EXPONENT inside trig or exponential functions of the integrand."""
    import sympy as sp
    v = p.get("verification") or {}
    if "integrand" not in v:
        return []
    try:
        f = _sym(v["integrand"], loc)
    except Exception:  # noqa: BLE001 - a parse failure is reported by the check itself
        return []
    kinds = (sp.sin, sp.cos, sp.tan, sp.cot, sp.sec, sp.csc, sp.sinh, sp.cosh, sp.tanh, sp.exp)
    rates = [sp.diff(g.args[0], x) for g in f.atoms(*kinds)]
    return sorted({abs(r) for r in rates if r.is_number and r.is_real and abs(r) >= LARGE_EXPONENT})


def _sample_points(lo, hi, n=64):
    import mpmath as mp
    if mp.isfinite(lo) and mp.isfinite(hi):
        return [lo + (hi - lo) * mp.mpf(j + 1) / (n + 1) for j in range(n)]
    start = lo if mp.isfinite(lo) else (hi if mp.isfinite(hi) else mp.mpf(-30))
    sign = 1 if mp.isfinite(lo) or not mp.isfinite(hi) else -1
    return [start + sign * mp.mpf(j + 1) * 60 / n for j in range(n)]


def _probe(f, lo, hi, breakpoints=0) -> list[str]:
    """Reasons a floating-point check of f on (lo, hi) cannot be trusted."""
    import mpmath as mp
    vals = []
    for t in _sample_points(lo, hi):
        try:
            y = mp.mpmathify(f(t))
        except (ZeroDivisionError, ValueError):
            continue
        if isinstance(y, mp.mpc):
            if abs(y.imag) > mp.mpf(10) ** -20 * max(1, abs(y)):
                continue
            y = y.real
        vals.append(y)
    if not vals:
        return ["integrand could not be sampled"]
    mags = [abs(y) for y in vals if y != 0]
    reasons = []
    if not all(mp.isfinite(y) for y in vals) or (mags and max(mags) > MAX_MAGNITUDE):
        reasons.append(f"integrand exceeds {mp.nstr(MAX_MAGNITUDE, 2)} on the interval")
    if not mags or max(mags) < MIN_MAGNITUDE:
        reasons.append(f"integrand is below {mp.nstr(MIN_MAGNITUDE, 2)} everywhere sampled, so any answer would pass")
    elif mp.isfinite(lo) and mp.isfinite(hi) and max(mags) / min(mags) > MAX_DYNAMIC_RANGE:
        reasons.append(f"integrand spans more than {mp.nstr(MAX_DYNAMIC_RANGE, 2)} in magnitude on the interval")
    flips = sum(1 for u, w in zip(vals, vals[1:]) if u * w < 0)
    if flips > MAX_SIGN_CHANGES and breakpoints < flips:
        reasons.append(f"integrand oscillates too fast to sample ({flips} sign changes in {len(vals)} points)")
    return reasons


def instability_reasons(p: dict) -> list[str]:
    """Why this problem must not be checked in floating point at its printed size (empty if it may be)."""
    import mpmath as mp
    v = p.get("verification") or {}
    method = v.get("method", "definite")
    if method not in ("definite", "indefinite"):
        return []
    mp.mp.dps = 30
    x, loc = _locals(v.get("var", "x"))
    big = large_exponents(p, loc, x)
    reasons = [f"exponent {big[-1]} is at or above the limit of {LARGE_EXPONENT}"] if big else []
    fast = large_frequencies(p, loc, x)
    reasons += [f"rate {fast[-1]} inside a trig or exponential is at or above {LARGE_EXPONENT}"] if fast else []
    try:
        f = numeric(x, _sym(v["integrand"], loc))
        ends = v.get("domain", [0.1, 0.9]) if method == "indefinite" else [v["lower"], v["upper"]]
        lo, hi = (_bound(_sym(t, loc)) for t in ends)
        reasons += _probe(f, lo, hi, len(v.get("breakpoints", []) or []))
    except Exception as e:  # noqa: BLE001 - the check itself reports parse and evaluation errors
        if reasons:
            return reasons
        return [] if isinstance(e, (KeyError, SyntaxError, TypeError)) else [f"integrand could not be sampled: {e}"]
    return reasons


def _bound(e):
    import mpmath as mp
    import sympy as sp
    return mp.mpf(sp.N(e, mp.mp.dps)) if e.is_finite else (mp.inf if e == sp.oo else -mp.inf)


def _definite_value(v: dict, x, loc: dict, dps: int, split: bool = False):
    import mpmath as mp
    import sympy as sp
    with mp.workdps(dps):
        f = numeric(x, _sym(v["integrand"], loc))
        pts = [_bound(_sym(v["lower"], loc))]
        pts += [mp.mpf(sp.N(_sym(bp, loc), dps)) for bp in v.get("breakpoints", []) or []]
        pts.append(_bound(_sym(v["upper"], loc)))
        if split:  # a different panel layout must give the same value
            finite = [(b - a, i) for i, (a, b) in enumerate(zip(pts, pts[1:])) if mp.isfinite(a) and mp.isfinite(b)]
            if finite:
                _, i = max(finite)
                pts.insert(i + 1, pts[i] + (pts[i + 1] - pts[i]) * mp.mpf("0.382"))
        osc = v.get("oscillatory")  # e.g. {omega: 1} or {period: "2*pi"} for slowly decaying tails
        if osc and pts[-1] == mp.inf:
            kw = ({"omega": mp.mpf(sp.N(_sym(osc["omega"], loc), dps))} if "omega" in osc
                  else {"period": mp.mpf(sp.N(_sym(osc["period"], loc), dps))})
            return (mp.quad(f, pts[:-1], maxdegree=10) if len(pts) > 2 else 0) + mp.quadosc(f, [pts[-2], mp.inf], **kw)
        return mp.quad(f, pts, maxdegree=10)


def _check_definite(v: dict, x, loc: dict, dps: int, tol: float) -> tuple[str, str]:
    import mpmath as mp
    import sympy as sp
    ans = sp.N(_sym(v["answer"], loc), dps)
    val = _definite_value(v, x, loc, dps)
    ref = mp.mpmathify(complex(ans)) if not ans.is_real else mp.mpf(ans)
    err = abs(val - ref)
    msg = f"quad={mp.nstr(val, 15)} answer={mp.nstr(ref, 15)} err={mp.nstr(err, 3)}"
    again = _definite_value(v, x, loc, 2 * dps, split=True)
    if abs(again - val) > STABILITY_TOL * max(1, abs(val)):
        return "unstable", f"{msg}; a finer run gave {mp.nstr(again, 15)}"
    ok = err <= tol * max(1, abs(ref)) or err < 1e-9 * max(1, abs(ref))
    return ("pass" if ok else "fail"), msg


def _check_indefinite(v: dict, x, loc: dict) -> tuple[str, str]:
    import mpmath as mp
    import sympy as sp
    F = numeric(x, _sym(v["antiderivative"] if "antiderivative" in v else v["answer"], loc))
    f = numeric(x, _sym(v["integrand"], loc))
    lo, hi = (float(sp.N(_sym(t, loc))) for t in v.get("domain", [0.1, 0.9]))
    rng = random.Random(0)
    worst = mp.mpf(0)
    for _ in range(8):
        t = mp.mpf(lo + (hi - lo) * rng.uniform(0.05, 0.95))
        d, y = mp.diff(F, t), f(t)
        err = abs(d - y)
        if err > mp.mpf(10) ** -25:  # relative to f itself: a tiny f must not pass by being tiny
            worst = max(worst, err / max(abs(y), abs(d)))
    return ("pass" if worst < 1e-10 else "fail"), f"max rel |F'-f| on [{lo},{hi}] = {mp.nstr(worst, 3)}"


def _check_symbolic(v: dict, x, loc: dict) -> tuple[str, str]:
    """Exact: F' - f must reduce to 0. Uses no floating point."""
    import sympy as sp

    def expired(*_):
        raise TimeoutError
    F = _sym(v["antiderivative"], loc)
    d = sp.diff(F, x) - _sym(v["integrand"], loc)
    old = signal.signal(signal.SIGALRM, expired)
    signal.alarm(SYMBOLIC_TIMEOUT)
    try:
        for reduce_to_zero in (sp.simplify, lambda e: sp.simplify(sp.expand_trig(e)),
                               lambda e: sp.simplify(e.rewrite(sp.exp))):
            if reduce_to_zero(d) == 0:
                return "pass", "F' - f reduces to 0 exactly"
    except TimeoutError:
        return "error", f"sympy did not finish in {SYMBOLIC_TIMEOUT}s; use method: family"
    finally:
        signal.alarm(0)
        signal.signal(signal.SIGALRM, old)
    return "error", "could not reduce F' - f to 0; fix the antiderivative or use method: family"


def _check_family(p: dict, x, loc: dict, dps: int, tol: float) -> tuple[str, str]:
    """Check small instances of a general-n statement. The printed size is never evaluated numerically."""
    import sympy as sp
    v = p["verification"]
    n = sp.Symbol(v["param"], integer=True, positive=True)
    loc = {**loc, v["param"]: n}
    target = int(v["target"])
    instances = [int(i) for i in v["instances"]]
    if str(target) not in str(p.get("statement", "")):
        return "error", f"target {target} does not appear in the statement"
    same_parity = [i for i in instances if (i - target) % 2 == 0]
    if len(same_parity) < FAMILY_MIN_INSTANCES:
        return "error", f"need {FAMILY_MIN_INSTANCES} instances with the parity of {target}, got {len(same_parity)}"
    if max(instances) > FAMILY_MAX_INSTANCE:
        return "error", f"instances must be at most {FAMILY_MAX_INSTANCE}, so each one is numerically meaningful"
    keys = ("integrand", "answer", "antiderivative", "lower", "upper")
    done = []
    for i in instances:
        iv = {k: w for k, w in v.items() if k not in ("param", "target", "instances")}
        at = lambda t: str(_sym(t, loc).subs(n, i).doit())
        iv.update({k: at(v[k]) for k in keys if k in v})
        for k in ("breakpoints", "domain"):
            if k in v:
                iv[k] = [at(t) for t in v[k]]
        iv["method"] = "definite" if "lower" in v else "indefinite"
        reasons = instability_reasons({"verification": iv})
        if reasons:
            return "unstable", f"instance {v['param']}={i}: {'; '.join(reasons)}"
        status, msg = _check_definite(iv, *_locals(v.get("var", "x")), dps, tol) if iv["method"] == "definite" \
            else _check_indefinite(iv, *_locals(v.get("var", "x")))
        if status != "pass":
            return status, f"instance {v['param']}={i}: {msg}"
        done.append(i)
    return "pass", f"{len(done)} instances pass ({v['param']} = {', '.join(map(str, done))}); {target} rests on the general-n proof"


def verify_problem(p: dict, dps: int = 30, tol: float = 1e-12) -> tuple[str, str]:
    """Return (status, message). status in pass|fail|error|unstable|manual."""
    import mpmath as mp
    import sympy as sp

    v = p.get("verification") or {}
    method = v.get("method", "definite")
    if method == "manual":
        return "manual", "marked manual; needs human check"
    mp.mp.dps = dps
    x, loc = _locals(v.get("var", "x"))
    try:
        if method in ("definite", "indefinite"):
            reasons = instability_reasons(p)
            if reasons:
                return "unstable", "; ".join(reasons) + ". Do not check this numerically: use method symbolic or family"
        if method == "definite":
            return _check_definite(v, x, loc, dps, tol)
        if method == "indefinite":
            return _check_indefinite(v, x, loc)
        if method == "symbolic":
            return _check_symbolic(v, x, loc)
        if method == "family":
            return _check_family(p, x, loc, dps, tol)
        if method == "expression":
            ans = sp.N(_sym(v["answer"], loc), dps)
            val = sp.N(_sym(v["expr"], loc), dps)
            msg = f"expr={sp.N(val, 15)} answer={sp.N(ans, 15)} err={abs(complex(val) - complex(ans)):.3g}"
            if "Integral" in str(v["expr"]):  # exact sums need no second run; quadrature does
                again = sp.N(_sym(v["expr"], loc), 2 * dps)
                if abs(complex(again) - complex(val)) > STABILITY_TOL * max(1, abs(complex(val))):
                    return "unstable", f"{msg}; a finer run gave {sp.N(again, 15)}"
            err = abs(complex(val) - complex(ans))
            return ("pass" if err < 1e-10 * max(1, abs(complex(ans))) else "fail"), msg
        return "error", f"unknown method {method}"
    except Exception as e:  # noqa: BLE001 - report any parse/eval failure
        return "error", f"{type(e).__name__}: {e}"


# ---------------------------------------------------------------- statement shape
# House rule: every statement is a single integral. Banned: multiple-integral signs (\iint, ∬, ...),
# ∫⋯∫, an integral inside another integral's integrand (iterated/nested), an integral over a region
# or with two differentials (dx dy, dA), and an integrand defined through another integral.
# Allowed: separate single integrals combined (a sum or a ratio), an integral used as a bound, and a
# lim, sum or floor of one integral. Double integrals may appear in solutions (Feynman, Frullani,
# Fubini swaps), never in statements.
_MULTI_SIGN = re.compile(r"\\(?:iint|iiint|iiiint|idotsint|oiint|oiiint)(?![A-Za-z])|[∬∭⨌∯∰]")
_ROMAN_D = re.compile(r"\\(?:mathrm|operatorname|textrm|text|mathit|rm)\s*\{\s*d\s*\}|\\mathrm\s+d(?![A-Za-z])")
_DERIV_OP = re.compile(r"\\[dt]?frac\s*\{\s*(?:d|\\partial)(?:\s*[A-Za-z])?(?![A-Za-z])[^{}]*\}\s*"
                       r"\{\s*(?:d|\\partial)\s*(?:\\[A-Za-z]+|[A-Za-z])\s*(?:\^\s*(?:\{[^{}]*\}|\S))?\s*\}")
_TEXT_GROUP = re.compile(r"\\(?:text|textrm|textit|textbf|operatorname|mbox)\s*\{[^{}]*\}")
_REGION = re.compile(r"\\mathbb\s*\{?\s*[RCQZN]\s*\}?\s*\^|[\])]\s*\^\s*\{?\s*[2-9n]|\\times|\\in(?![A-Za-z])|\\subset")
_DEFINED_BY_INTEGRAL = re.compile(r"[A-Za-z](?:_\{?\w+\}?)?\s*\(\s*[^()]*\)\s*:?=\s*\\int(?![A-Za-z])")
_FRAC_CMDS = {"frac", "dfrac", "tfrac", "cfrac", "binom"}
_SPACING = {",", ";", ":", "!", " ", "quad", "qquad", "thinspace", "medspace", "displaystyle"}
_GREEK = {"alpha", "beta", "gamma", "delta", "epsilon", "varepsilon", "zeta", "eta", "theta", "vartheta",
          "iota", "kappa", "lambda", "mu", "nu", "xi", "pi", "rho", "sigma", "tau", "upsilon", "phi",
          "varphi", "chi", "psi", "omega", "Theta", "Phi", "Psi", "Omega", "Sigma"}
_AREA_ELEMENTS = {"A", "V", "S", "Omega", "sigma"}


def _tokens(s: str) -> list[tuple[str, str]]:
    """LaTeX math as (kind, value) tokens: cmd, open, close, char. Whitespace is dropped."""
    out, i = [], 0
    while i < len(s):
        c = s[i]
        if c == "\\":
            m = re.match(r"\\([A-Za-z]+|.)", s[i:])
            name = m.group(1) if m else ""
            out.append(("cmd", name))
            i += len(m.group(0)) if m else 1
        elif c == "{":
            out.append(("open", c)); i += 1
        elif c == "}":
            out.append(("close", c)); i += 1
        elif c.isspace():
            i += 1
        else:
            out.append(("char", c)); i += 1
    return out


def multiple_integral_reasons(stmt) -> list[str]:
    """Why a statement is not a single integral (empty list = allowed). See the house rule above."""
    s = str(stmt or "").replace("∫", "\\int ")
    reasons = []
    if _MULTI_SIGN.search(s):
        reasons.append("multiple-integral sign (∬, ∭, \\iint, ...)")
    s = _DERIV_OP.sub(r"\\Deriv ", _ROMAN_D.sub("d", s))  # d/dx is an operator, not a differential
    s = _TEXT_GROUP.sub(" ", s)
    if len(re.findall(r"\\int(?![A-Za-z])", s)) >= 2 and _DEFINED_BY_INTEGRAL.search(s):
        reasons.append("an integrand defined through another integral (an iterated integral in disguise)")
    toks = _tokens(s)
    match, opened = {}, []
    for k, (kind, _) in enumerate(toks):
        if kind == "open":
            opened.append(k)
        elif kind == "close" and opened:
            match[opened.pop()] = k

    def arg_end(k: int) -> int:  # index of the last token of the TeX argument starting at k
        if k >= len(toks):
            return len(toks) - 1
        if toks[k][0] == "open":
            return match.get(k, len(toks) - 1)
        if toks[k][0] == "cmd" and toks[k][1] in _FRAC_CMDS:
            return arg_end(arg_end(k + 1) + 1)
        return k

    def is_var(k: int) -> bool:
        if k >= len(toks):
            return False
        kind, val = toks[k]
        if kind == "cmd" and val == "left":  # d\left\{...\right\}: Riemann-Stieltjes
            return k + 1 < len(toks) and toks[k + 1] in (("cmd", "{"), ("cmd", "lfloor"), ("cmd", "lceil"))
        return ((kind == "char" and val.isalpha() and val != "d")
                or (kind == "cmd" and (val in _GREEK or val in ("{", "lfloor", "lceil"))))

    stack, groups, depth = [], [], 0  # open integrals; indices of open '{'
    for k, (kind, val) in enumerate(toks):
        while stack and ((stack[-1]["close"] is not None and k > stack[-1]["close"]) or depth < stack[-1]["depth"]):
            stack.pop()
        if kind == "open":
            depth += 1
            groups.append(k)
            continue
        if kind == "close":
            depth -= 1
            if groups:
                groups.pop()
            while stack and depth < stack[-1]["depth"]:
                stack.pop()
            continue
        if kind == "cmd" and val in ("int", "intop"):
            j = k + 1
            while j < len(toks) and toks[j][0] == "cmd" and toks[j][1] in ("limits", "nolimits"):
                j += 1
            lim_end, lower = k, ""
            for _ in range(2):
                if j < len(toks) and toks[j] in (("char", "_"), ("char", "^")):
                    e = arg_end(j + 1)
                    if toks[j][1] == "_":
                        lower = "".join(("\\" + v + " ") if t == "cmd" else v for t, v in toks[j + 1:e + 1])
                    lim_end, j = e, e + 1
            if _REGION.search(lower):
                reasons.append("an integral over a region of the plane or space")
            top = stack[-1] if stack else None
            if top and k > top["lim_end"]:
                reasons.append("an integral inside another integral's integrand (iterated/nested), or one missing its differential")
            stack.append({"depth": depth, "lim_end": lim_end, "close": None})
            continue
        if kind == "char" and val == "d" and is_var(k + 1) and stack:
            top = stack[-1]
            if k <= top["lim_end"]:
                continue
            if toks[k + 1][0] == "cmd" and toks[k + 1][1] in _AREA_ELEMENTS or toks[k + 1] in (("char", "A"), ("char", "V"), ("char", "S")):
                reasons.append("an area or volume element (dA, dV, dS)")
            if top["close"] is not None:
                reasons.append("two differentials under one integral sign (dx dy)")
                continue
            if depth == top["depth"]:
                top["close"] = k + 1
            else:  # the differential sits inside a construct such as \frac{dx}{...}: scope runs to its end
                g = groups[top["depth"]] if top["depth"] < len(groups) else k
                end = match.get(g, k + 1)
                while end + 1 < len(toks) and toks[end + 1][0] == "open":
                    end = match.get(end + 1, end + 1)
                top["close"] = end
            j = k + 2
            while j < len(toks) and toks[j][0] == "cmd" and toks[j][1] in _SPACING:
                j += 1
            if j + 1 < len(toks) and toks[j] == ("char", "d") and is_var(j + 1):
                reasons.append("two differentials under one integral sign (dx dy)")
    return sorted(set(reasons))


BANK = Path(os.environ.get("IBEE_BANK", ROOT / "bank"))
NOVELTY_OK = ("pass", "adjudicate")   # adjudicate: possible matches, which the two sealed reviewers must rule on


def bank_version() -> str | None:
    """The version of the complete known-problem bank, or None when there is none (then nothing can be called novel)."""
    try:
        m = json.loads((BANK / "index" / "manifest.json").read_text())
    except (OSError, ValueError):
        return None
    return None if m.get("missing") else m.get("version")


def novelty_report(p: dict, others: list[dict]) -> dict:
    """Search the known-problem bank and the rest of the database for p, disguises included. No author can clear a hit."""
    import bank
    import dedupe
    try:
        known, version = bank.load_index(), bank.manifest()["version"]
    except bank.BankMissing as e:
        return {"status": "no-bank", "bank": None, "blocks": [], "matches": 0, "lineup": [], "reasons": [str(e)]}
    PROBLEMS.mkdir(parents=True, exist_ok=True)
    r = dedupe.check_problem(p, known, dedupe.database_index(others, PROBLEMS / ".analysis-cache.pkl"))
    title = {e["src"]: e.get("title") for e in known.entries} if r.lineup else {}
    return {"status": r.status, "bank": version,
            "blocks": [f"{h.why} ~ {title.get(h.src) or h.src}: {' '.join(h.statement.split())[:160]}"
                       for h in r.hits if h.level == "block"][:5],
            "matches": len(r.hits),
            "lineup": [{"src": h.src, **({"title": title[h.src]} if title.get(h.src) else {}), "level": h.level,
                        "statement": " ".join(h.statement.split())[:700], "why": h.why[:300]} for h in r.lineup]}


def run_checks(p: dict) -> dict:
    """Statement-shape, elementary-answer and novelty checks; stores and returns p['checks']."""
    import novelty
    var = (p.get("verification") or {}).get("var", "x")
    x, loc = _locals(var)
    parse = lambda t: _sym(t, loc)
    shape = multiple_integral_reasons(p.get("statement"))
    est, reasons = novelty.elementary_check(p, parse)
    others = comparison_pool(p)  # database + archive (never regenerate a rejected problem), minus its own earlier versions
    nov = novelty_report(p, others)
    p["checks"] = {"statement": {"status": "fail" if shape else "pass", "reasons": shape},
                   "elementary": {"status": est, "reasons": reasons}, "novelty": nov,
                   "time": {"status": "fail" if (tr := batch_time_reasons(p)) else
                            ("pass" if batch_time_limit(p) is not None else "no-limit"), "reasons": tr},
                   "spec": {"status": "fail" if (sr := batch_spec_reasons(p)) else "pass", "reasons": sr},
                   "review": review_ok(p)[1], "rating": rating_ok(p)[1], "checked": dt.date.today().isoformat()}
    return p["checks"]


REVIEW_FIELDS = ("by", "verdict", "closest_known", "why_different")
SAME = ("same", "disguised")            # rulings that make a problem a duplicate in every round
RULINGS = (*SAME, "same-path", "different")


def novelty_bar(fmt: str | None) -> dict | None:
    return NOVELTY_BARS.get(fmt, DEFAULT_BAR) if fmt else None


def round_of(p: dict) -> str | None:
    """The round p was made for: its batch's format, or live-final if its own metadata claims it."""
    fmts = (p.get("meta") or {}).get("format") or []
    return _batch_spec(p).get("format") or ("live-final" if "live-final" in fmts else None)


def mean_waiver(d: dict) -> str | None:
    """The user's decision to drop the mean novelty bar for one batch or test, quoted as "user, <date>: ...". The bar on each
    problem always stays."""
    w = d.get("mean_waiver")
    if w and not re.match(r"user, \d{4}-\d\d-\d\d: \S", str(w)):
        sys.exit("mean_waiver must quote the user's own decision, as \"user, YYYY-MM-DD: ...\"")
    return str(w) if w else None


def bar_reasons(scores: list[int], fmt: str | None, what: str, waiver: str | None = None) -> list[str]:
    """Why a set of problems is not original enough as a whole (empty when it is, or the round has no bar)."""
    bar = novelty_bar(fmt)
    if not bar or not scores:
        return []
    out, mean = [], sum(scores) / len(scores)
    if mean < bar["mean"] - 1e-9 and not waiver:
        out.append(f"{what}'s mean novelty score is {mean:.2f}; {fmt} needs {bar['mean']}")
    low = sum(s <= bar["each"] for s in scores)
    if "at_floor" in bar and low > bar["at_floor"] * len(scores) + 1e-9:
        out.append(f"{low} of {what}'s {len(scores)} problems score {bar['each']}; {fmt} allows a third")
    return out


def rulings(p: dict) -> list[dict]:
    """Every ruling a sealed session made on p's current content: {src, title, ruling, why, block}."""
    blocks = [(n, p.get(n) or {}) for n in ("novelty_review", "final_audit")] + \
             [("late_ruling", b) for b in p.get("late_rulings") or []]
    return [{**r, "block": n} for n, b in blocks if b and not _stale(b, p) for r in b.get("rulings") or []]


def unruled(p: dict) -> list[dict]:
    """Possible matches found since the reviews (the bank grew) that no sealed session has ruled on yet."""
    if any((p.get(b) or {}).get("legacy") for b in ("novelty_review", "final_audit")):
        return []
    seen = {r["src"] for r in rulings(p)}
    return [h for h in lineup(p) if h["level"] == "adjudicate" and h["src"] not in seen]


def rejection(p: dict, fmt: str | None = None) -> tuple[str, str] | None:
    """(block, reason) when a review rules p out of its round: not novel, the same path as a known problem in a
    final, or a novelty score under the round's floor. None when nothing does."""
    fmt = fmt or round_of(p)
    bar = novelty_bar(fmt)
    for name in ("novelty_review", "final_audit"):
        b = p.get(name) or {}
        if _filled(b) and str(b["verdict"]).strip().lower() != "novel":
            return name, str(b["verdict"])
    for r in rulings(p):
        if r["ruling"] in SAME or r["ruling"] == "same-path" and fmt == "live-final":
            return r["block"], (f"{r['ruling']} as {r.get('title') or r['src']}: {r['why']}"
                                + (" (a final needs its own solution path)" if r["ruling"] == "same-path" else ""))
    for name in ("novelty_review", "final_audit"):
        b = p.get(name) or {}
        if bar and _filled(b) and _valid_score(b) and b["novelty_score"] < bar["each"]:
            return name, f"novelty score {b['novelty_score']}, below the {bar['each']} that {fmt} needs"
    return None


def content_hash(p: dict) -> str:
    """Fingerprint of what a review vouches for. Metadata, solution text and the verification block
    are left out: fixing those does not change the problem a reviewer judged."""
    core = {k: str(p.get(k) or "").strip() if not isinstance(p.get(k), list) else [str(c).strip() for c in p[k]]
            for k in CONTENT_FIELDS}
    return hashlib.sha256(json.dumps(core, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:16]


def _valid_score(block: dict) -> bool:
    s = block.get("novelty_score")
    return isinstance(s, int) and not isinstance(s, bool) and 1 <= s <= 5


def _stale(block: dict, p: dict) -> bool:
    return block.get("content_hash") != content_hash(p)


def review_ok(p: dict) -> tuple[bool, str]:
    """Independent novelty review gate: a reviewer other than the author must record a 'novel' verdict."""
    r = p.get("novelty_review") or {}
    missing = [k for k in REVIEW_FIELDS if not str(r.get(k) or "").strip()]
    if missing:
        return False, f"novelty_review missing {', '.join(missing)}"
    if str(r.get("verdict")).strip().lower() != "novel":
        return False, f"novelty_review verdict is {r.get('verdict')!r}"
    if str(r.get("by")).strip() == str(p.get("author") or "").strip():
        return False, "novelty_review.by must differ from the problem author"
    f = p.get("final_audit") or {}
    if str(f.get("verdict") or "").strip().lower() != "novel":
        return False, "final_audit (second, separate reviewer) missing or not 'novel'"
    if str(f.get("by") or "").strip() in ("", str(r.get("by")).strip(), str(p.get("author") or "").strip()):
        return False, "final_audit.by must differ from both the author and the novelty_review reviewer"
    if not _valid_score(r) or not _valid_score(f):
        return False, "novelty_review and final_audit each need a novelty_score from 1 to 5"
    for name, b in (("novelty_review", r), ("final_audit", f)):
        if b.get("legacy"):
            continue
        run = b.get("runner") or {}
        if not run:
            return False, f"{name} was not written by the sealed runner (`ibee review-run`)"
        if run.get("audit") != "clean" or not UUID_RE.match(str(run.get("session_id") or "")) \
                or "blind" not in run or run.get("brief") != BRIEF_FOR[name]:
            return False, f"{name} has an incomplete or unclean runner record"
    sids = [b["runner"]["session_id"] for b in (r, f) if not b.get("legacy")]
    if len(sids) != len(set(sids)) or (p.get("author_session") and p["author_session"] in sids):
        return False, "the author and the two reviews need three different sessions"
    stale = [name for name, b in (("novelty_review", r), ("final_audit", f)) if _stale(b, p)]
    if stale:
        return False, (f"{' and '.join(stale)} vouch for a different statement/answer (content hash mismatch): "
                       "a changed problem needs a new id and new reviews")
    return True, "ok"


def ready_reasons(p: dict) -> list[str]:
    """Why a test may not use this problem (empty when it may). One rule for render, test-stats and next."""
    reasons = []
    status = p.get("status")
    vstatus = (p.get("verification") or {}).get("status")
    if status not in READY_STATUSES:
        reasons.append(f"status is {status!r}, not one of {', '.join(READY_STATUSES)}")
    if vstatus != "pass" and not (vstatus == "manual" and status == "approved"):
        reasons.append(f"answer check is {vstatus!r}, not pass (a manual check needs user approval)")
    c = p.get("checks") or {}
    if multiple_integral_reasons(p.get("statement")):
        reasons.append("statement is not a single integral")
    if (c.get("elementary") or {}).get("status") != "pass":
        reasons.append("elementary check has not passed")
    n = c.get("novelty") or {}
    if n.get("status") not in NOVELTY_OK:
        reasons.append("the search for known problems has not passed")
    elif (bank := bank_version()) is None:
        reasons.append("there is no complete known-problem bank (`ibee bank status`)")
    elif n.get("bank") != bank:
        reasons.append(f"last compared with an older known-problem bank ({n.get('bank')}, now {bank}): question "
                       "creation must run `ibee check --all`")
    ok, why = review_ok(p)
    if not ok:
        reasons.append(why)
    elif new := unruled(p):
        reasons.append(f"{len(new)} possible match(es) found since its reviews: question creation must run "
                       f"`ibee review-run {p.get('id')} --block late_ruling`")
    return reasons + rating_gate(p)


def rating_gate(p: dict) -> list[str]:
    """Why the difficulty rating holds a problem back (empty when it does not): no current clean rating from its
    own session, or a disagreement with the metadata that meta.calibration_note does not explain."""
    ok, why = rating_ok(p)
    if not ok:
        return [why]
    dis = rating_disagreement(p)
    if dis and not str((p.get("meta") or {}).get("calibration_note") or "").strip():
        return ["the sealed rater disagrees with the metadata (" + "; ".join(dis) + "): fix meta.est_time_sec / "
                "meta.difficulty, or say in meta.calibration_note why the metadata stands"]
    return []


def checks_ok(p: dict) -> bool:
    c = p.get("checks") or {}
    return (not multiple_integral_reasons(p.get("statement"))  # recomputed: a stored pass can go stale
            and (c.get("elementary") or {}).get("status") == "pass"
            and (c.get("novelty") or {}).get("status") in NOVELTY_OK
            and review_ok(p)[0] and not unruled(p) and not rejection(p) and rating_ok(p)[0]
            and not batch_time_reasons(p) and not batch_spec_reasons(p))


def _print_checks(pid: str, c: dict) -> None:
    s, e, n = c["statement"], c["elementary"], c["novelty"]
    print(f"{pid:10} STATEMENT  {s['status'].upper()}" + (f"  {'; '.join(s['reasons'])}" if s["reasons"] else ""))
    print(f"{pid:10} ELEMENTARY {e['status'].upper()}" + (f"  {'; '.join(e['reasons'])}" if e["reasons"] else ""))
    print(f"{pid:10} NOVELTY    {n['status'].upper()}" + (f"  {'; '.join(n['reasons'])}" if n.get("reasons") else "")
          + (f"  {n['matches']} possible match(es) for the reviewers" if n["status"] == "adjudicate" else ""))
    tm = c.get("time") or {"status": "no-limit", "reasons": []}
    print(f"{pid:10} TIME       {tm['status'].upper()}" + (f"  {'; '.join(tm['reasons'])}" if tm["reasons"] else "")
          + ("  (no batch time limit)" if tm["status"] == "no-limit" else ""))
    sp = c.get("spec") or {"status": "pass", "reasons": []}
    print(f"{pid:10} SPEC       {sp['status'].upper()}" + (f"  {'; '.join(sp['reasons'])}" if sp["reasons"] else ""))
    rv = c.get("review", "")
    print(f"{pid:10} REVIEW     {'PASS' if rv == 'ok' else 'MISSING/FAIL  ' + rv}")
    rt = c.get("rating", "")
    print(f"{pid:10} RATING     {'PASS' if rt == 'ok' else 'MISSING/FAIL  ' + rt}")
    for b in n["blocks"]:
        print(f"{'':10}   block: {b}")
    for h in n["lineup"][:5] if n["status"] == "adjudicate" else []:
        if h["level"] == "adjudicate":
            print(f"{'':10}   close: {h['why']} ~ {h.get('title') or h['src']}: {h['statement'][:120]}")


def cmd_verify(args):
    paths = problem_files() if args.all else [problem_path(i) for i in args.ids]
    bad = 0
    for path in paths:
        p = load(path)
        status, msg = verify_problem(p)
        p.setdefault("verification", {})
        p["verification"]["status"] = status
        p["verification"]["message"] = msg
        p["verification"]["checked"] = dt.date.today().isoformat()
        p["verification"]["input_hash"] = input_hash(p)  # lets `next` see an edit made after this run
        c = run_checks(p)
        manual_ok = status == "manual" and p.get("status") == "approved"  # the user vouched for it
        ok = (status == "pass" or manual_ok) and checks_ok(p)
        before = p.get("status")
        if ok and before == "draft":
            p["status"] = "verified"
        if not ok and before in ("verified", "approved"):
            p["status"] = "draft"
        if not args.dry_run:
            save(path, p)
        bad += not ok and status != "manual"
        print(f"{p.get('id', path.stem):10} NUMERIC    {status.upper():7} {msg}")
        _print_checks(p.get("id", path.stem), c)
        for wmsg in solution_warnings(p):
            print(f"{p.get('id', path.stem):10} SOLUTION   WARN  {wmsg} (integral-construction -> Writing the solution)")
        if p.get("status") != before:
            print(f"{'':10} STATUS     {before} -> {p['status']}" + (" (dry run, not saved)" if args.dry_run else ""))
    sys.exit(1 if bad else 0)


def cmd_check(args):
    paths = problem_files() if args.all else [problem_path(i) for i in args.ids]
    bad = 0
    for path in paths:
        p = load(path)
        c = run_checks(p)
        if not args.dry_run:
            save(path, p)
        bad += not checks_ok(p)
        _print_checks(p.get("id", path.stem), c)
    sys.exit(1 if bad else 0)


def cmd_archive(args):
    """Move rejected problems out of the database into problems_archive/ (kept for novelty comparison)."""
    ARCHIVE.mkdir(exist_ok=True)
    moved = []
    for path in problem_files():
        p = load(path)
        if p.get("status") == "rejected":
            if not args.dry_run:
                path.rename(ARCHIVE / path.name)
            moved.append(p["id"])
    print(f"{'would move' if args.dry_run else 'moved'} {len(moved)} rejected problem(s) to {ARCHIVE.name}/: {', '.join(moved)}")


def next_id_including_archive() -> str:
    """Next free id: past every problem in the database or the archive, and every id a batch reserved."""
    ids = [q.stem for d in (PROBLEMS, ARCHIVE) for q in d.glob("ib-*.yaml")] + sorted(reserved_ids())
    nums = [int(m.group(1)) for i in ids if (m := ID_RE.match(i))]
    return f"ib-{(max(nums) + 1 if nums else 1):04d}"


# ---------------------------------------------------------------- lint
def lint_problem(p: dict) -> list[str]:
    errs = [f"missing {k}" for k in REQUIRED if k not in p]
    m = p.get("meta") or {}
    errs += [f"missing meta.{k}" for k in META_REQUIRED if k not in m]
    if m.get("audience") not in AUDIENCES:
        errs.append(f"meta.audience not in {sorted(AUDIENCES)}")
    if not isinstance(m.get("difficulty"), (int, float)) or not 1 <= m.get("difficulty", 0) <= 10:
        errs.append("meta.difficulty must be 1-10")
    if not isinstance(m.get("shock_factor"), int) or not 1 <= m.get("shock_factor", 0) <= 5:
        errs.append("meta.shock_factor must be int 1-5")
    bad_fmt = set(m.get("format") or []) - FORMATS
    if bad_fmt:
        errs.append(f"meta.format unknown {sorted(bad_fmt)}")
    if p.get("status") not in STATUSES:
        errs.append(f"status not in {sorted(STATUSES)}")
    errs += [f"statement must be a single integral: {r}" for r in multiple_integral_reasons(p.get("statement"))]
    errs += solution_errors(p)
    for block in ("novelty_review", "final_audit"):
        b = p.get(block) or {}
        if str(b.get("verdict") or "").strip() and not b.get("content_hash"):
            errs.append(f"{block} has no content_hash (reviews written on or before {LEGACY_CUTOFF}: run `stamp-legacy`)")
    return errs


def solution_errors(p: dict) -> list[str]:
    """Breaks that would stop the PDF from compiling: unbalanced environments, display math or $...$."""
    sol, errs = str(p.get("solution") or ""), []
    for env in sorted(set(re.findall(r"\\(?:begin|end)\{(\w+\*?)\}", sol))):
        if sol.count(f"\\begin{{{env}}}") != sol.count(f"\\end{{{env}}}"):
            errs.append(f"solution: \\begin{{{env}}} and \\end{{{env}}} do not balance")
    if sol.count("\\[") != sol.count("\\]"):
        errs.append("solution: \\[ and \\] do not balance")
    if len(re.findall(r"(?<!\\)\$", sol)) % 2:
        errs.append("solution: an odd number of $ signs (unclosed inline math)")
    return errs


def solution_warnings(p: dict) -> list[str]:
    """Where a draft's solution leaves the readable format (integral-construction -> Writing the solution).
    Warnings only: they never block a problem, and verified problems are not re-checked."""
    if p.get("status") != "draft":
        return []
    sol, out = str(p.get("solution") or ""), []
    if not re.search(r"key idea", sol, re.I):
        out.append("solution has no \\textbf{Key idea.} line")
    steps = re.search(r"\\begin\{steps\}(.*?)\\end\{steps\}", sol, re.S)
    if not steps or steps.group(1).count("\\item") < 2:
        out.append("solution has fewer than 2 numbered steps in \\begin{steps} \\item ... \\end{steps}")
    return out


def cmd_stamp_legacy(args):
    """One-time migration: give reviews written before content hashes existed today's hash, marked legacy."""
    paths = [problem_path(i) for i in args.ids] if args.ids else problem_files()
    stamped = []
    for path in paths:
        p = load(path)
        todo = [b for b in ("novelty_review", "final_audit")
                if str((p.get(b) or {}).get("verdict") or "").strip() and not (p.get(b) or {}).get("content_hash")]
        if not todo:
            continue
        if str(p.get("created") or "9999") > LEGACY_CUTOFF:
            print(f"{p.get('id')}: created after {LEGACY_CUTOFF}; its reviews must be redone, not stamped")
            continue
        h = content_hash(p)
        for b in todo:
            p[b]["content_hash"] = h
            p[b]["legacy"] = True
        if not args.dry_run:
            save(path, p)
        stamped.append(f"{p.get('id')} ({', '.join(todo)})")
    verb = "would stamp" if args.dry_run else "stamped"
    print(f"{verb} {len(stamped)} problem(s) as legacy: {'; '.join(stamped) or 'none'}")


def cmd_lint(args):
    paths = [problem_path(i) for i in args.ids] if args.ids else problem_files()
    n = w = 0
    for path in paths:
        p = load(path)
        for e in lint_problem(p):
            print(f"{path.stem}: {e}")
            n += 1
        for e in solution_warnings(p):
            print(f"{path.stem}: warn: {e} (integral-construction -> Writing the solution)")
            w += 1
    print(f"{len(paths)} files, {n} issues" + (f", {w} warnings" if w else ""))
    sys.exit(1 if n else 0)


# ---------------------------------------------------------------- query / index
def matches(p: dict, a) -> bool:
    m = p.get("meta") or {}
    d = m.get("difficulty", 0)
    if a.min_diff is not None and d < a.min_diff:
        return False
    if a.max_diff is not None and d > a.max_diff:
        return False
    if a.audience and m.get("audience") not in (a.audience, "open"):
        return False
    if a.technique and not set(a.technique) <= set(m.get("techniques") or []):
        return False
    if a.flavor and a.flavor not in (m.get("flavor") or []):
        return False
    if a.format and a.format not in (m.get("format") or []):
        return False
    if a.min_shock is not None and m.get("shock_factor", 0) < a.min_shock:
        return False
    if a.status and p.get("status") not in a.status:
        return False
    if a.max_time is not None and m.get("est_time_sec", 0) > a.max_time:
        return False
    if a.unused and p.get("status") == "used":
        return False
    return True


def row(p: dict) -> str:
    m = p.get("meta") or {}
    stmt = " ".join(str(p.get("statement", "")).split())
    if len(stmt) > 70:
        stmt = stmt[:67] + "..."
    return (f"{p['id']:8} {p.get('status', ''):9} d{m.get('difficulty', '?'):<3} s{m.get('shock_factor', '?')} "
            f"n{(p.get('final_audit') or {}).get('novelty_score') or '?'} {m.get('est_time_sec', '?'):>4}s {m.get('audience', ''):11} {','.join(m.get('flavor') or []):14} "
            f"{','.join(m.get('techniques') or [])[:40]:40}  {stmt}")


def cmd_query(args):
    ps = [p for p in all_problems() if matches(p, args)]
    ps.sort(key=lambda p: (p.get("meta", {}).get("difficulty", 0), p["id"]))
    if args.json:
        print(json.dumps(ps, indent=1, default=str))
        return
    for p in ps:
        print(row(p))
    print(f"-- {len(ps)} problem(s)")


def cmd_index(_args):
    ps = all_problems()
    PROBLEMS.mkdir(exist_ok=True)
    (PROBLEMS / "index.json").write_text(json.dumps(
        [{"id": p["id"], "status": p.get("status"), "kind": p.get("kind"),
          "statement": p.get("statement"), **(p.get("meta") or {}),
          "novelty_score": (p.get("final_audit") or {}).get("novelty_score"),
          "verified": (p.get("verification") or {}).get("status"),
          "n_feedback": len(p.get("feedback") or [])} for p in ps], indent=1, default=str))
    lines = ["# Problem index", "", f"_{len(ps)} problems, generated {dt.date.today()}_", "",
             "| id | status | aud | diff | shock | time | flavor | techniques | statement |",
             "|---|---|---|---|---|---|---|---|---|"]
    for p in sorted(ps, key=lambda p: p["id"]):
        m = p.get("meta") or {}
        lines.append(f"| {p['id']} | {p.get('status')} | {m.get('audience')} | {m.get('difficulty')} | "
                     f"{m.get('shock_factor')} | {m.get('est_time_sec')}s | {', '.join(m.get('flavor') or [])} | "
                     f"{', '.join(m.get('techniques') or [])} | `{' '.join(str(p.get('statement')).split())}` |")
    (PROBLEMS / "INDEX.md").write_text("\n".join(lines) + "\n")
    print(f"indexed {len(ps)} problems -> problems/INDEX.md, problems/index.json")


def cmd_stats(_args):
    ps = all_problems()
    c = {k: Counter() for k in ("status", "audience", "difficulty", "shock", "flavor", "technique", "format")}
    for p in ps:
        m = p.get("meta") or {}
        c["status"][p.get("status")] += 1
        c["audience"][m.get("audience")] += 1
        c["difficulty"][m.get("difficulty")] += 1
        c["shock"][m.get("shock_factor")] += 1
        for k, f in (("flavor", "flavor"), ("technique", "techniques"), ("format", "format")):
            for t in m.get(f) or []:
                c[k][t] += 1
    print(f"{len(ps)} problems")
    for k, cnt in c.items():
        items = sorted(cnt.items(), key=lambda kv: (-kv[1], str(kv[0])))
        print(f"  {k:10} " + ", ".join(f"{a}:{b}" for a, b in items))


def cmd_test_stats(args):
    """Read-only summary of an assembled test; writes nothing."""
    tpath = Path(args.test)
    if not tpath.exists():
        tpath = TESTS / f"{args.test}.yaml"
    t = load(tpath)
    ps = [load(problem_path(i)) for i in t["problems"]]
    n = len(ps)
    metas = [p.get("meta") or {} for p in ps]
    time_sec = sum(m.get("est_time_sec") or 0 for m in metas)
    scores = [(p.get("final_audit") or {}).get("novelty_score") for p in ps]
    known = [s for s in scores if isinstance(s, int)]
    primary = Counter((m.get("techniques") or ["?"])[0] for m in metas)
    print(f"{tpath.stem}: {n} problems")
    lim = _limit(t.get("time_limit_sec"))
    print(f"  time       {time_sec}s total" + (f"; limit {lim:g}s per integral, longest est "
                                               f"{max((m.get('est_time_sec') or 0) for m in metas)}s" if lim else ""))
    if err := test_limit_error(t):
        print(f"  limit      {err}")
    print(f"  difficulty mean {sum(m.get('difficulty') or 0 for m in metas) / max(n, 1):.2f}")
    bar = novelty_bar(t.get("format"))
    print(f"  novelty    mean {sum(known) / max(len(known), 1):.2f} over {len(known)} scored"
          + (f" ({t['format']} needs a mean of {bar['mean']} and at least {bar['each']} each)" if bar else " (no bar for this round)"))
    if w := mean_waiver(t):
        print(f"  novelty    MEAN WAIVED: {w}")
    print(f"  shock >= 4 {sum((m.get('shock_factor') or 0) >= 4 for m in metas)}")
    print(f"  kinds      {dict(Counter(p.get('kind') for p in ps))}")
    print(f"  primary    {', '.join(f'{k}:{v}' for k, v in primary.most_common())}")
    rated = [p for p in ps if rating_ok(p)[0]]
    if rated:
        times = [calibrated_time(p["difficulty_review"]["est_time_sec"]) for p in rated]
        print(f"  rater      {len(rated)} of {n} rated: {sum(t for t, _ in times):.0f}s by the sealed rater"
              f" ({'calibrated' if times[0][1] else 'raw, uncalibrated'}) vs "
              f"{sum((p.get('meta') or {}).get('est_time_sec') or 0 for p in rated)}s in their metadata")
    sps = [load(problem_path(i)) for i in t.get("spares") or []]
    if sps:
        s_scores = [s for s in ((p.get("final_audit") or {}).get("novelty_score") for p in sps) if isinstance(s, int)]
        print(f"  spares     {len(sps)} ({sum((p.get('meta') or {}).get('est_time_sec') or 0 for p in sps)}s, "
              f"novelty mean {sum(s_scores) / max(len(s_scores), 1):.2f} over {len(s_scores)} scored)")
    bad = [(p.get("id"), ready_reasons(p) + test_time_reasons(t, p)) for p in ps + sps]
    bad = [(pid, why) for pid, why in bad if why]
    for why in test_novelty_reasons(t, ps, sps)[0]:
        print(f"  novelty    BELOW THE BAR: {why}")
    print(f"  not ready  {', '.join(pid for pid, _ in bad) if bad else 'none'}  (problems and spares)")
    for pid, why in bad:
        print(f"    {pid}: {'; '.join(why)}")


def cmd_review_packet(args):
    """Print exactly what the sealed runner sends a reviewer: the blind packet, and with --reveal the reveal."""
    for pid in args.ids:
        p = load(problem_path(pid))
        print(blind_packet(p))
        if args.reveal:
            print("\n" + reveal_packet(p))


def reserve(name: str) -> str:
    """Take the next free id for the batch's next open slot."""
    b, pid = load_batch(name), next_id_including_archive()
    if b.get("finished"):
        sys.exit(f"batch {name} is finished")
    slot = next((i for i, s, _, st, _ in slot_states(b) if st == "archived" and len(s) < b["max_attempts"]), None)
    if slot is None:
        if len(b["slots"]) >= b["spec"]["count"]:
            sys.exit(f"batch {name} has no open slot; run `ibee next {name}`")
        b["slots"].append([pid])
    else:
        b["slots"][slot].append(pid)
    save(batch_path(name), b)
    return pid


def cmd_new(args):
    """Print the next free id and a skeleton. With --batch, reserve the id in one of the batch's slots."""
    pid = next_id_including_archive()
    skeleton = SKELETON.format(id=pid, date=dt.date.today().isoformat())
    if args.batch:
        b = load_batch(args.batch)
        if b["spec"].get("writer") == "sealed":
            sys.exit(f"batch {args.batch} is written by sealed sessions from chosen ideas; run `ibee next {args.batch}`")
        pid = reserve(args.batch)
        b = load_batch(args.batch)
        slot = next(i for i, s in enumerate(b["slots"]) if s[-1] == pid)
        line = 'author: ""               # who generated it (e.g. claude-gen-<batch>)'
        assert skeleton.count(line) == 1
        sess = os.environ.get("CLAUDE_CODE_SESSION_ID", "")
        skeleton = skeleton.replace(line, f"author: {b['author']}\n" + (f"author_session: {sess}\n" if sess else "")
                                    + f"batch: {b['name']}")
        print(f"# reserved {pid} for batch {b['name']}, slot {slot + 1} (attempt {len(b['slots'][slot])})")
    print(skeleton)


def status_change_error(p: dict, new: str, by: str) -> str | None:
    """Why feedback may not set this status (None when it may). `verified` comes only from `verify`
    and `used` only from `render --mark-used`, so feedback can never skip a gate."""
    if new in ("verified", "used"):
        return f"status {new!r} is set only by {'`verify`' if new == 'verified' else '`render --mark-used`'}"
    if new == "approved":
        vstatus = (p.get("verification") or {}).get("status")
        if vstatus == "manual":
            if by != "user":
                return "only the user (--by user) can approve a problem whose answer is checked manually"
            if not checks_ok(p):
                return "the statement, elementary, novelty and review checks must pass before approval"
        elif p.get("status") not in ("verified", "approved"):
            return f"only a verified problem can be approved (this one is {p.get('status')!r}; run `verify` first)"
        elif not checks_ok(p) or vstatus != "pass":
            return "its checks no longer pass; run `verify` first"
    return None


def cmd_feedback(args):
    path = problem_path(args.id)
    p = load(path)
    if args.status and (err := status_change_error(p, args.status, args.by)):
        sys.exit(f"{args.id}: {err}")
    entry = {"date": dt.date.today().isoformat(), "by": args.by}
    for k in ("rating", "difficulty", "shock", "time_sec"):
        val = getattr(args, k)
        if val is not None:
            entry[k] = val
    if args.comment:
        entry["comment"] = args.comment
    if args.status:
        p["status"] = args.status
    p.setdefault("feedback", []).append(entry)
    save(path, p)
    print(f"{args.id}: feedback recorded ({len(p['feedback'])} total)")


def cmd_feedback_import(args):
    path = Path(args.file)
    if not path.exists():  # accept a bare file name or a test name; look inside tests_out/<test>/
        name = args.file if args.file.endswith(".yaml") else f"{args.file}-feedback.yaml"
        hits = sorted(OUT.glob(f"*/{name}")) + sorted(OUT.glob(name))
        if not hits:
            sys.exit(f"feedback file not found: {args.file} (looked in {OUT}/*/)")
        path = hits[0]
    data = load(path)
    if data.get("imported") and not args.again:
        sys.exit(f"{path} was already imported on {data['imported']}; pass --again to import it a second time")
    by = data.get("by", "user")
    refused = []
    for e in data.get("problems") or []:  # check every status first, so a bad file changes nothing
        if e.get("status"):
            if e["status"] not in STATUSES:
                refused.append(f"{e.get('id')}: unknown status {e['status']!r}")
            elif err := status_change_error(load(problem_path(e["id"])), e["status"], by):
                refused.append(f"{e['id']}: {err}")
    if refused:
        sys.exit("nothing imported; fix these statuses first:\n  " + "\n  ".join(refused))
    n = 0
    for e in data.get("problems") or []:
        fields = {k: e.get(k) for k in ("time_sec", "difficulty", "shock", "rating")}
        comment = str(e.get("comment") or "").strip()
        if all(v in (None, "") for v in fields.values()) and not comment and not e.get("status"):
            continue
        ppath = problem_path(e["id"])
        p = load(ppath)
        entry = {"date": dt.date.today().isoformat(), "by": by, "source": path.name}
        entry.update({k: v for k, v in fields.items() if v not in (None, "")})
        if comment:
            entry["comment"] = comment
        if e.get("status"):
            p["status"] = e["status"]
        p.setdefault("feedback", []).append(entry)
        save(ppath, p)
        m = p.get("meta") or {}
        diffs = []
        for k, mk in (("difficulty", "difficulty"), ("shock", "shock_factor"), ("time_sec", "est_time_sec")):
            if entry.get(k) is not None and m.get(mk) is not None:
                diffs.append(f"{k} {m[mk]}->{entry[k]}")
        print(f"{e['id']}: recorded ({', '.join(diffs) or 'no numeric fields'})")
        n += 1
    text = path.read_text()
    if not data.get("imported"):  # appended as text, so the sheet keeps its comments
        with open(path, "a") as f:
            f.write(("" if text.endswith("\n") or not text else "\n") + f"imported: {dt.date.today().isoformat()}\n")
    print(f"{n} feedback entries imported from {path}")


# ---------------------------------------------------------------- workflow state (ibee next)
# Code owns the order of steps. `next` derives every problem's state from the database, so it needs no
# separate state file that could drift: the batch file only records the spec and which ids fill which slot.
BATCHES = PROBLEMS / "batches"
FEEDBACK_STATE = PROBLEMS / "feedback-state.yaml"
USAGE_FILE = PROBLEMS / "usage.json"   # the newest usage figures a sealed session reported
BATCH_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,39}$")
DEFAULT_MAX_ATTEMPTS = 3  # per slot: the first problem plus two replacements
CALIBRATION_EVERY = 25    # feedback entries between calibration reviews (integral-feedback step 4)


def input_hash(p: dict) -> str:
    """Everything `verify` reads. A mismatch means the problem changed after its last verify run."""
    v = {k: w for k, w in (p.get("verification") or {}).items() if k not in ("status", "message", "checked", "input_hash")}
    core = {"content": content_hash(p), "verification": v}
    return hashlib.sha256(json.dumps(core, sort_keys=True, default=str, ensure_ascii=False).encode()).hexdigest()[:16]


def batch_path(name: str) -> Path:
    return BATCHES / f"{name}.yaml"


def load_batch(name: str) -> dict:
    path = batch_path(name)
    if not path.exists():
        sys.exit(f"no such batch: {name} (start one with `ibee batch-start`)")
    return load(path)


def all_batches() -> list[dict]:
    return [load(b) for b in sorted(BATCHES.glob("*.yaml"))] if BATCHES.exists() else []


def reserved_ids() -> set[str]:
    return {i for b in all_batches() for slot in b.get("slots") or [] for i in slot}


def _filled(block: dict) -> bool:
    return bool(str((block or {}).get("verdict") or "").strip())


def machine_reasons(p: dict) -> list[str]:
    """What blocks a draft from review: the answer check, statement shape, elementary, novelty, schema."""
    v, c = p.get("verification") or {}, p.get("checks") or {}
    out = []
    if v.get("status") not in ("pass", "manual"):
        out.append(f"answer check {str(v.get('status')).upper()}: {v.get('message') or ''}".strip())
    if (c.get("statement") or {}).get("status") != "pass":
        out.append("STATEMENT FAIL: " + "; ".join((c.get("statement") or {}).get("reasons") or []))
    if (c.get("elementary") or {}).get("status") != "pass":
        out.append("ELEMENTARY FAIL: " + "; ".join((c.get("elementary") or {}).get("reasons") or []))
    n = c.get("novelty") or {}
    if n.get("status") == "block":
        out.append("NOVELTY BLOCK: a known problem, or one in disguise: " + "; ".join(n.get("blocks") or [])
                   + ". Rewording, rescaling or substituting will not clear it: drop the integrand and start from another idea")
    elif n.get("status") == "uncheckable":
        out.append("NOVELTY UNCHECKABLE: the statement's integral could not be read, so it cannot be compared with known "
                   "problems. Write it in plain LaTeX, or give verification.integrand with its bounds")
    elif n.get("status") not in NOVELTY_OK:
        out.append("NOVELTY " + str(n.get("status")).upper() + ": " + "; ".join(n.get("reasons") or ["not checked"]))
    out += [f"TIME FAIL: {r}: " + ("the problem is too long; a shorter version is a new problem, so reject this one "
                                  "and write the replacement; never re-run the rating" if "sealed rater" in r else
                                  "make the problem shorter, or re-time it honestly with integral-timing; never lower "
                                  "the estimate just to pass") for r in batch_time_reasons(p)]
    out += [f"SPEC FAIL: {r}: fit the problem to the batch spec (redesign it if the honest labels do not fit)"
            for r in batch_spec_reasons(p)]
    out += [f"lint: {e}" for e in lint_problem(p)]
    return out


def _batch_spec(p: dict) -> dict:
    """The spec of the batch that created p ({} without one)."""
    name = str(p.get("batch") or "")
    if not BATCH_RE.match(name) or not batch_path(name).exists():
        return {}
    return load(batch_path(name)).get("spec") or {}


def batch_time_limit(p: dict) -> float | None:
    """The per-integral time limit (seconds) of the batch that created p; None without a batch or a limit."""
    return _limit(_batch_spec(p).get("time_limit_sec"))


def batch_spec_reasons(p: dict) -> list[str]:
    """Where p's metadata leaves its batch's spec: audience, flavor, format, difficulty range, least shock (empty when it fits).
    A spec field that is not set (older batches) is not checked."""
    spec, m, out = _batch_spec(p), p.get("meta") or {}, []
    if spec.get("audience") and m.get("audience") != spec["audience"]:
        out.append(f"meta.audience is {m.get('audience')!r}; the batch asks for {spec['audience']!r}")
    for k in ("flavor", "format"):
        if spec.get(k) and spec[k] not in (m.get(k) or []):
            out.append(f"meta.{k} {list(m.get(k) or [])} does not include the batch's {spec[k]!r}")
    d, lo, hi = m.get("difficulty"), spec.get("min_diff"), spec.get("max_diff")
    num = lambda x: isinstance(x, (int, float)) and not isinstance(x, bool)
    if num(d) and ((num(lo) and d < lo) or (num(hi) and d > hi)):
        rng = f"{lo:g}" if num(lo) else "?"
        rng += f"-{hi:g}" if num(hi) else "+"
        out.append(f"meta.difficulty {d:g} is outside the batch's D{rng}")
    shock, least = m.get("shock_factor"), spec.get("min_shock")
    if num(shock) and num(least) and shock < least:
        out.append(f"meta.shock_factor {shock:g} is below the batch's {least:g}")
    return out


def _limit(x) -> float | None:
    return float(x) if isinstance(x, (int, float)) and not isinstance(x, bool) and x > 0 else None


def time_limit_reasons(p: dict, limit: float | None, whose: str) -> list[str]:
    """Why p does not fit a per-integral time limit (empty when it does, or when there is no limit)."""
    if limit is None:
        return []
    est = (p.get("meta") or {}).get("est_time_sec")
    if not isinstance(est, (int, float)) or isinstance(est, bool):
        return [f"meta.est_time_sec is missing, so it cannot be checked against {whose} {limit:g}s limit"]
    out = [f"meta.est_time_sec {est:g}s is over {whose} {limit:g}s limit per integral"] if est > limit else []
    t = rater_time(p)
    if t is not None and t > limit:
        out.append(f"the sealed rater's calibrated time {t:.0f}s (raw {p['difficulty_review']['est_time_sec']:g}s) is "
                   f"over {whose} {limit:g}s limit per integral")
    return out


def rater_time(p: dict) -> float | None:
    """The sealed rater's calibrated time for p as it stands, or None without a current clean rating. Both it and
    meta.est_time_sec must fit a round's limit (user, 2026-12-13: the rater's MIT-calibrated times put most of a
    finals batch whose estimates all fit 300 s at 5-11 minutes)."""
    raw = (p.get("difficulty_review") or {}).get("est_time_sec")
    if not isinstance(raw, (int, float)) or isinstance(raw, bool) or raw <= 0 or not rating_ok(p)[0]:
        return None
    return calibrated_time(raw)[0]


def rater_raw_ceiling(limit: float) -> float | None:
    """The largest raw rater time whose calibrated time fits `limit` (None without a fitted correction)."""
    c = _calibration()
    if "alpha" not in c or not c.get("beta"):
        return None
    return float((limit / math.exp(c["alpha"])) ** (1 / c["beta"]))


def batch_time_reasons(p: dict) -> list[str]:
    return time_limit_reasons(p, batch_time_limit(p), "the batch's")


def problem_state(pid: str) -> tuple[str, str]:
    """(state, detail) of one problem in the question-creation pipeline."""
    if (ARCHIVE / f"{pid}.yaml").exists() and not (PROBLEMS / f"{pid}.yaml").exists():
        return "archived", ""
    if not (PROBLEMS / f"{pid}.yaml").exists():
        return "unwritten", ""
    p = load(PROBLEMS / f"{pid}.yaml")
    if p.get("status") == "rejected":
        return "rejected", ""
    r, f = p.get("novelty_review") or {}, p.get("final_audit") or {}
    if any(_filled(b) and _stale(b, p) for b in (r, f)):
        return "changed", "statement or answer changed after review"
    if bad := rejection(p):
        return "to-reject", ": ".join(bad)
    if p.get("status") in READY_STATUSES:
        why = ready_reasons(p)
        if over := batch_time_reasons(p) + batch_spec_reasons(p):
            return "needs-fix", "outside the batch spec: " + "; ".join(over) + " (then run verify)"
        if not why:
            return "done", ""
        if step := _rating_step(p, pid):  # e.g. verified before the rating gate
            return step
        if review_ok(p)[0] and unruled(p) and p["checks"]["novelty"].get("bank") == bank_version():
            return "late-ruling", f"{len(unruled(p))} possible match(es) found since its reviews"
        return "needs-verify", "; ".join(why)
    v = p.get("verification") or {}
    if v.get("input_hash") != input_hash(p) or not p.get("checks"):
        return "needs-verify", "not verified since its last edit"
    if ((p["checks"].get("novelty") or {}).get("bank")) != bank_version():
        return "needs-verify", "the known-problem bank changed since its last check"
    machine = machine_reasons(p)
    if machine:
        return "needs-fix", " | ".join(machine)
    if step := _rating_step(p, pid):   # rated first: a problem too long for its round never costs two reviews
        return step
    for block, phase in (("novelty_review", "review-1"), ("final_audit", "review-2")):
        if not _filled(p.get(block)):
            if (n := _failed_runs(p, block)) >= MAX_REVIEW_FAILS:
                return "review-stuck", (f"{block}: {n} sealed runs were voided or invalid (see review_attempts and "
                                        f"problems/review-logs/); find out why, then `ibee review-run {pid} --block "
                                        f"{block} --retry`")
            return phase, ""
    ok, why = review_ok(p)
    if not ok:  # e.g. a hand-edited block: without this, `next` would ask for verify forever
        return "needs-fix", f"review gate: {why}; a fresh reviewer must redo that block"
    if new := unruled(p):
        return "late-ruling", f"{len(new)} possible match(es) found since its reviews"
    if v.get("status") == "manual":
        return "awaiting-user", "manual answer check: only the user can approve it (`feedback --status approved --by user`)"
    return "needs-verify", "the rating and both reviews are in: verify promotes it"


def _rating_step(p: dict, pid: str) -> tuple[str, str] | None:
    """What a problem still needs from the difficulty rating, or None when the rating is settled."""
    d = p.get("difficulty_review") or {}
    if not d or _stale(d, p):
        if _failed_runs(p, "difficulty_review") >= MAX_REVIEW_FAILS:
            return "review-stuck", (f"difficulty_review: {MAX_REVIEW_FAILS} sealed runs were voided or invalid (see "
                                    f"review_attempts and problems/review-logs/); find out why, then `ibee review-run "
                                    f"{pid} --block difficulty_review --retry`")
        return "rate", ""
    if gate := rating_gate(p):
        return "needs-fix", "rating gate: " + "; ".join(gate)
    return None


def slot_states(b: dict) -> list[tuple[int, list, str, str, str]]:
    """(slot index, ids tried, current id, state, detail) for every slot that has an id."""
    out = []
    for i, slot in enumerate(b.get("slots") or []):
        st, why = problem_state(slot[-1])
        if slot[-1] in (b.get("released") or []):   # a sound problem moved out to raise the batch's originality
            st, why = "archived", ""
        if st == "archived" and len(slot) >= b["max_attempts"]:
            st, why = "exhausted", f"no attempts left ({len(slot)} used)"
        out.append((i, slot, slot[-1], st, why))
    return out


def batch_plan(b: dict) -> dict:
    """The earliest phase with work, and exactly what to do in it."""
    name = b["name"]
    states = slot_states(b)
    ids = lambda *names: [pid for _, _, pid, st, _ in states if st in names]
    detail = {pid: why for _, _, pid, _, why in states if why}
    counts = Counter(st for *_, st, _ in states)
    unreserved = b["spec"]["count"] - len(b.get("slots") or [])
    progress = {"slots": b["spec"]["count"], "unreserved": unreserved, **dict(counts)}
    plan = lambda phase, todo, action, commands: {"batch": name, "phase": phase, "ids": todo, "action": action,
                                                  "commands": commands, "detail": {i: detail[i] for i in todo if i in detail},
                                                  "progress": progress}
    if b.get("finished"):
        return plan("complete", [], f"Batch finished {b['finished']}. Nothing left to do.", [])
    if (missed := decoy_misses(b)) >= 2 and missed > (b.get("decoys_accepted") or 0):
        return plan("stopped", [], f"The sealed reviewers missed {missed} hidden decoys (known problems in disguise) in this "
                    "batch, so their other reviews cannot be trusted. Tell the user which ones (`decoys` in the batch file) and "
                    "wait. Only the user can continue: `ibee review-run --batch <name> --block <block> --retry`.", [])
    if todo := ids("rejected", "to-reject", "changed"):
        return plan("settle", todo, "Code settles these: a non-novel or rejected problem is archived with the "
                    "reviewer's reason and its slot reopens; a problem changed after review moves to a new id "
                    "with no reviews.", [f"ibee settle {name}"])
    reopen, dry = ids("archived"), ""     # dry: slots stay open because the batch ran out of ideas
    if b["spec"].get("writer") == "sealed" and (n := unreserved + len(reopen)):
        import creativity
        phase, why = creativity.next_step(b, n)
        wait = " Run it in the background and wait for it to finish; never do the step yourself."
        dry = why if phase == "out-of-ideas" else ""
        action, commands = {
            "out-of-ideas": ("", []),
            "ideate": (f"{why}. Sealed inventors, each with its own seed cards, hand in raw ideas, and code checks every one against "
                       "the known-problem bank." + wait, [f"ibee ideate --batch {name}"]),
            "judge": (f"{why}. One sealed judge scores the anonymous ideas; code picks the best and keeps them varied." + wait,
                      [f"ibee judge --batch {name}"]),
            "write": (f"{why}. Each is written in its own sealed session, and code saves only what passes the machine checks." + wait,
                      [f"ibee write-run --batch {name}"])}[phase]
        if not dry:
            return plan(phase, [], action, commands)
    elif unreserved or reopen or ids("unwritten"):
        n = unreserved + len(reopen)
        todo = ids("unwritten")
        if todo:  # finish the reserved problem before reserving another
            return plan("write", todo, f"Write problems/{todo[0]}.yaml (generate-integrals → Write), then run "
                        f"`ibee verify {todo[0]}` and `ibee lint {todo[0]}` and fix any machine failure before the "
                        f"next problem. Then run `ibee next` again.", [])
        lim = _limit(b["spec"].get("time_limit_sec"))
        cap = rater_raw_ceiling(lim) if lim else None
        fit = (f" The sealed rater's calibrated time must also fit the {lim:g}s limit: a problem it "
               f"times above about {cap:.0f}s raw fails, so aim for problems a strong solver finishes well inside "
               f"the limit." if cap else "")
        return plan("write", [], f"{n} problem(s) to write, one at a time (generate-integrals → Write): reserve one id "
                    f"with `ibee new --batch {name}` (it prints the id and a skeleton), write it, run `ibee verify <id>` "
                    "and `ibee lint <id>`, then run `ibee next` again." + fit, [f"ibee new --batch {name}"])
    if todo := ids("needs-verify"):
        return plan("verify", todo, "Run the machine checks.", [f"ibee verify {' '.join(todo)}", f"ibee lint {' '.join(todo)}"])
    if todo := ids("needs-fix", "review-stuck"):
        return plan("fix", todo, "Fix each problem (generate-integrals → Fix), then `ibee next`. If one cannot be "
                    f"fixed, reject it: `ibee feedback <id> --status rejected --by {b['author']} --comment \"<why>\"`.", [])
    run = ("Run the sealed reviewer: code starts one fresh headless Claude Code session per problem (blind solve, "
           "then reveal), audits every tool call and writes the review itself. It takes minutes per problem, so run "
           "it in the background and wait for it to finish. Never review a problem yourself.")
    if todo := ids("rate"):
        return plan("rate", todo, "Run the sealed difficulty rater: code starts one fresh headless Claude Code "
                    "session per problem (blind solve and rating from the rubric skills alone, then reveal), audits "
                    "every tool call and writes the rating itself. It takes minutes per problem, so run it in the "
                    "background and wait for it to finish. Never rate a problem yourself.",
                    [f"ibee review-run --batch {name} --block difficulty_review"])
    if todo := ids("review-1"):
        return plan("review-1", todo, run, [f"ibee review-run --batch {name} --block novelty_review"])
    if todo := ids("review-2"):
        return plan("review-2", todo, run.replace("sealed reviewer", "sealed adversarial auditor"),
                    [f"ibee review-run --batch {name} --block final_audit"])
    if todo := ids("late-ruling"):
        return plan("late-ruling", todo, "The bank grew after these were reviewed. One short sealed session per problem rules "
                    "on the new possible matches only.", [f"ibee review-run --batch {name} --block late_ruling"])
    if dry:   # said last, so that the problems already written are still rated and reviewed
        return plan("out-of-ideas", [], f"{dry}. Tell the user, and wait for their choice: another round of ideas "
                    f"(`ibee ideate --batch {name} --more`), or fewer problems (`ibee batch-finish {name}`).", [])
    if weak := weakest(b, states):
        return plan("raise", weak, "Each problem is sound, but the batch as a whole is not original enough: "
                    + "; ".join(batch_bar_reasons(b, states)) + ". Settling keeps these problems in the database and reopens "
                    "their slots for more original ones.", [f"ibee settle {name}"])
    return plan("finish", [], "Every slot is settled. Index the database and print the report.",
                [f"ibee batch-finish {name}"])


def open_slots(b: dict) -> int:
    """How many problems the batch still needs written."""
    return b["spec"]["count"] - len(b.get("slots") or []) + sum(st == "archived" for *_, st, _ in slot_states(b))


def _slot_scores(states: list) -> dict[str, int]:
    """final_audit scores of the finished problems now filling the batch's slots."""
    out = {}
    for _, _, pid, st, _ in states:
        if st in ("done", "awaiting-user"):
            score = (load(PROBLEMS / f"{pid}.yaml").get("final_audit") or {}).get("novelty_score")
            if isinstance(score, int):
                out[pid] = score
    return out


def batch_bar_reasons(b: dict, states: list) -> list[str]:
    return bar_reasons(list(_slot_scores(states).values()), b["spec"].get("format"), "the batch", mean_waiver(b["spec"]))


def weakest(b: dict, states: list) -> list[str]:
    """The least original problems to replace so that the batch can reach its bar, while their slots have attempts left."""
    fmt, scores = b["spec"].get("format"), _slot_scores(states)
    if not batch_bar_reasons(b, states):
        return []
    bar = novelty_bar(fmt)
    left = {pid: b["max_attempts"] - len(slot) for _, slot, pid, _, _ in states}
    out, now = [], dict(scores)
    for pid in sorted(scores, key=lambda i: (scores[i], -left[i])):
        if left[pid] <= 0:
            continue
        if not bar_reasons(list(now.values()), fmt, "the batch", mean_waiver(b["spec"])):
            break
        now[pid] = max(scores[pid], bar["each"]) + 1   # what a more original replacement would score
        out.append(pid)
    return out


def decoy_misses(b: dict) -> int:
    return sum(not d["caught"] for d in b.get("decoys") or [])


def _print_plan(plan: dict) -> None:
    pr = plan["progress"]
    done = ", ".join(f"{v} {k}" for k, v in pr.items() if k not in ("slots",) and v)
    print(f"batch {plan['batch']}: {pr['slots']} slots ({done or 'nothing reserved yet'})")
    print(f"next: {plan['phase']}" + (f" — {' '.join(plan['ids'])}" if plan["ids"] else ""))
    print(f"  {plan['action']}")
    for pid, why in plan["detail"].items():
        print(f"  {pid}: {why}")
    for c in dict.fromkeys(plan["commands"]):  # unique, in order
        n = plan["commands"].count(c)
        print(f"  $ .venv/bin/python harness/{c.replace('ibee ', 'ibee.py ', 1)}" + (f"   (x{n})" if n > 1 else ""))


def cmd_batch_start(args):
    if not BATCH_RE.match(args.name):
        sys.exit("batch name: lowercase letters, digits and hyphens, at most 40 characters")
    path = batch_path(args.name)
    if path.exists():
        sys.exit(f"batch {args.name} already exists; continue it with `ibee next {args.name}`")
    if not 1 <= args.count <= 50:
        sys.exit("--count must be 1-50")
    if not 10 <= args.time_limit <= 3600:
        sys.exit("--time-limit is the round's limit per integral in seconds (10-3600), e.g. 300 for a 5-minute final")
    if not 1 <= args.min_diff <= args.max_diff <= 10:
        sys.exit("--min-diff and --max-diff must satisfy 1 <= min <= max <= 10")
    if args.indefinite and not 0 <= args.indefinite[0] <= args.indefinite[1] <= args.count:
        sys.exit("--indefinite MIN MAX must satisfy 0 <= min <= max <= count")
    spec = {"count": args.count, "audience": args.audience, "flavor": args.flavor, "format": args.format,
            "time_limit_sec": args.time_limit, "writer": args.writer,
            "min_diff": args.min_diff, "max_diff": args.max_diff, "min_shock": args.min_shock,
            "indefinite": args.indefinite, "techniques": args.technique or [], "notes": args.notes or ""}
    b = {"name": args.name, "created": dt.datetime.now().isoformat(timespec="seconds"),
         "author": f"claude-gen-{args.name}", "author_session": os.environ.get("CLAUDE_CODE_SESSION_ID", ""),
         "spec": spec, "max_attempts": args.max_attempts, "slots": [], "rejections": [], "finished": None}
    BATCHES.mkdir(parents=True, exist_ok=True)
    save(path, b)
    print(f"started batch {args.name}: {args.count} x {args.audience}/{args.flavor}/{args.format}, "
          f"D{args.min_diff:g}-{args.max_diff:g}, est_time_sec <= {args.time_limit}s per integral; "
          f"next: `ibee next {args.name}`")


def cmd_next(args):
    if args.feedback:
        return feedback_next(args)
    if not args.batch:
        open_batches = [b for b in all_batches() if not b.get("finished")]
        for b in open_batches:
            p = batch_plan(b)
            print(f"{b['name']:20} next: {p['phase']}" + (f" ({len(p['ids'])} problems)" if p["ids"] else ""))
        print(f"-- {len(open_batches)} open batch(es); `ibee next <batch>` for the step, `ibee next --feedback` for feedback")
        return
    plan = batch_plan(load_batch(args.batch))
    if args.json:
        print(json.dumps(plan, indent=1))
    else:
        _print_plan(plan)


def batch_of(pid: str) -> dict | None:
    """The unfinished batch whose slot currently holds pid, if any."""
    return next((b for b in all_batches() if not b.get("finished")
                 and any(slot and slot[-1] == pid for slot in b.get("slots") or [])), None)


def supersede(pid: str, b: dict | None) -> tuple[str, str]:
    """Move a problem whose statement or answer changed after review to a new id with no reviews.

    The new id takes the old one's place in its batch slot; outside a batch it gets a one-slot
    `revise-<id>` batch, so `ibee next` drives it through verify and both reviews again. The old id
    is archived with `superseded_by`, which keeps the novelty check from matching the new id against it.
    Returns (new id, batch name).
    """
    old_path = PROBLEMS / f"{pid}.yaml"
    p = load(old_path)
    today = dt.date.today().isoformat()
    new = next_id_including_archive()
    if b is None:
        name = base = f"revise-{pid}"
        k = 2
        while batch_path(name).exists():
            name, k = f"{base}-{k}", k + 1
        m = p.get("meta") or {}
        b = {"name": name, "created": dt.datetime.now().isoformat(timespec="seconds"),
             "author": p.get("author") or "claude", "author_session": os.environ.get("CLAUDE_CODE_SESSION_ID", ""),
             "spec": {"count": 1, "audience": m.get("audience"), "flavor": (m.get("flavor") or [None])[0],
                      "format": (m.get("format") or [None])[0], "time_limit_sec": batch_time_limit(p),
                      "min_diff": None, "max_diff": None,
                      "min_shock": None, "techniques": [], "notes": f"revision of {pid}"},
             "max_attempts": DEFAULT_MAX_ATTEMPTS, "slots": [[new]], "rejections": [], "finished": None}
        BATCHES.mkdir(parents=True, exist_ok=True)
    else:
        next(slot for slot in b["slots"] if slot and slot[-1] == pid).append(new)
    save(batch_path(b["name"]), b)  # reserve the id before writing its file
    q = copy.deepcopy(p)
    for k in ("checks", "used_in", "superseded_by", "difficulty_review", "review_attempts", "late_rulings"):
        q.pop(k, None)  # a new id starts with no reviews, rating or attempts: they vouched for the old content
    v = q.setdefault("verification", {})
    for k in ("message", "checked", "input_hash"):
        v.pop(k, None)
    v["status"] = "unverified"
    q.update(id=new, created=today, status="draft", batch=b["name"], supersedes=pid,
             novelty_review={}, final_audit={}, feedback=[])
    save(PROBLEMS / f"{new}.yaml", q)
    p["status"] = "rejected"
    p["superseded_by"] = new
    p.setdefault("feedback", []).append({"date": today, "by": "harness",
                                         "comment": f"superseded by {new}: statement or answer changed after review"})
    save(old_path, p)
    ARCHIVE.mkdir(exist_ok=True)
    old_path.rename(ARCHIVE / old_path.name)
    return new, b["name"]


def cmd_supersede(args):
    path = problem_path(args.id)
    p = load(path)
    if not any(_filled(p.get(k)) and _stale(p.get(k), p) for k in ("novelty_review", "final_audit")):
        sys.exit(f"{args.id}: its reviews still match its statement and answer; nothing to supersede")
    new, batch = supersede(args.id, batch_of(args.id))
    print(f"{args.id} -> {new} (batch {batch}); {args.id} archived as superseded. Next: `ibee next {batch}`")


def adopt_reasons(p: dict) -> list[str]:
    """Why an archived problem may not come back: only one that was set aside for its length, and by nobody's verdict on it."""
    out = []
    if p.get("superseded_by"):
        out.append(f"it already went on as {p['superseded_by']}")
    if any(_filled(p.get(k)) for k in ("novelty_review", "final_audit")) or p.get("late_rulings"):
        out.append("it has been reviewed, and a review is never repeated")
    if any(f.get("by") == "user" for f in p.get("feedback") or []):
        out.append("the user has commented on it; ask the user")
    ok, why = rating_ok(p)
    if not ok:
        out.append(why)
    return out


def cmd_adopt(args):
    """Bring problems that were set aside as too long for one round into a batch whose limit they fit.

    Each gets a new id and goes through verify and both reviews. Its rating stays: the rater never knew the round, and
    a rating is not repeated. The old file stays in the archive and points to the new id."""
    for pid in args.ids:
        old_path = ARCHIVE / f"{pid}.yaml"
        if not old_path.exists():
            sys.exit(f"{pid} is not in the archive")
        p, b = load(old_path), load_batch(args.batch)
        q = copy.deepcopy(p)
        q["batch"] = b["name"]
        why = adopt_reasons(p) + time_limit_reasons(q, _limit(b["spec"].get("time_limit_sec")), "the batch's")
        if b["spec"]["audience"] != p["meta"].get("audience"):
            why.append(f"it is for {p['meta'].get('audience')}, the batch for {b['spec']['audience']}")
        if why:
            sys.exit(f"{pid} cannot be adopted: " + "; ".join(why))
        if not open_slots(b):
            sys.exit(f"batch {args.batch} has no open slot")
        new = reserve(args.batch)
        for k in ("checks", "used_in", "review_attempts"):
            q.pop(k, None)
        q["verification"] = {**{k: v for k, v in q["verification"].items() if k not in ("message", "checked", "input_hash")}, "status": "unverified"}
        q["meta"]["format"] = [b["spec"]["format"]]
        q.update(id=new, created=dt.date.today().isoformat(), status="draft", supersedes=pid, novelty_review={}, final_audit={}, feedback=[])
        save(PROBLEMS / f"{new}.yaml", q)
        p["superseded_by"] = new
        p.setdefault("feedback", []).append({"date": dt.date.today().isoformat(), "by": "harness", "comment": f"adopted by batch {b['name']} as {new}"})
        save(old_path, p)
        print(f"{pid} -> {new} in batch {b['name']}")
    print(f"next: `ibee next {args.batch}`")


def cmd_settle(args):
    """Reject and archive every problem in the batch whose review was not novel or whose content changed."""
    path = batch_path(args.batch)
    b = load_batch(args.batch)
    ARCHIVE.mkdir(exist_ok=True)
    n = 0
    states = slot_states(b)
    if batch_plan(b)["phase"] == "raise":
        why = "; ".join(batch_bar_reasons(b, states))
        for i, slot, pid, _, _ in states:
            if pid in weakest(b, states):
                b.setdefault("released", []).append(pid)
                b.setdefault("rejections", []).append({"id": pid, "slot": i + 1, "date": dt.date.today().isoformat(), "by": "harness",
                                                       "verdict": "released", "reason": f"kept in the database, but {why}"})
                print(f"{pid}: stays in the database; slot {i + 1} reopened for a more original problem "
                      f"({b['max_attempts'] - len(slot)} attempt(s) left)")
                n += 1
        save(path, b)
        print(f"released {n} problem(s); next: `ibee next {args.batch}`")
        return
    for i, slot, pid, st, why in states:
        if st not in ("rejected", "to-reject", "changed"):
            continue
        ppath = PROBLEMS / f"{pid}.yaml"
        p = load(ppath)
        rec = {"id": pid, "slot": i + 1, "date": dt.date.today().isoformat()}
        if st == "to-reject":
            block, cause = rejection(p)
            r = p[block] if block != "late_ruling" else p["late_rulings"][-1]
            novel = str(r.get("verdict") or "novel").strip().lower() == "novel"   # ruled out by its path or its score
            reason = cause if novel else str(r.get("why_different") or r.get("reason") or "").strip()
            rec.update(by=r.get("by"), verdict="not original enough" if novel else r.get("verdict"), block=block,
                       closest_known=r.get("closest_known"), reason=reason,
                       from_memory="from memory" in str(r.get("closest_known") or "").lower())
            comment = f"settle: {block} {rec['verdict']}: {reason}"
            by = r.get("by")
        elif st == "changed":
            new, _ = supersede(pid, b)
            rec.update(by="harness", verdict="changed", reason=why, superseded_by=new)
            b.setdefault("rejections", []).append(rec)
            print(f"{pid}: {why}; moved to {new} in slot {i + 1}, which goes back through verify and both "
                  f"reviews; {pid} archived as superseded")
            n += 1
            continue
        else:
            last = (p.get("feedback") or [{}])[-1]
            rec.update(by=last.get("by"), verdict="rejected", reason=last.get("comment", ""))
            comment = by = None
        if comment:
            p["status"] = "rejected"
            p.setdefault("feedback", []).append({"date": rec["date"], "by": by, "comment": comment})
            save(ppath, p)
        ppath.rename(ARCHIVE / ppath.name)
        b.setdefault("rejections", []).append(rec)
        left = b["max_attempts"] - len(slot)
        print(f"{pid}: rejected and archived ({rec['verdict']}); slot {i + 1} "
              + (f"reopened ({left} attempt(s) left)" if left > 0 else "exhausted")
              + ("  [cites a source from memory: the user may overrule]" if rec.get("from_memory") else ""))
        n += 1
    save(path, b)
    print(f"settled {n} problem(s); next: `ibee next {args.batch}`")


VERIFY_REWRITES = ("expression", "family")  # blocks that do not evaluate the printed integrand itself


def cmd_batch_finish(args):
    path = batch_path(args.batch)
    b = load_batch(args.batch)
    plan = batch_plan(b)
    if plan["phase"] not in ("finish", "out-of-ideas"):
        sys.exit(f"batch {args.batch} is not ready to finish: next step is {plan['phase']} (`ibee next {args.batch}`)")
    cmd_index(None)
    lim = _limit(b["spec"].get("time_limit_sec"))
    print(f"\n## Batch {b['name']} ({b['spec']['count']} x {b['spec']['audience']}/{b['spec']['flavor']}"
          f"/{b['spec']['format'] or 'any'}" + (f", <= {lim:g}s per integral" if lim else "") + ")\n")
    print("| slot | id | status | statement | D | time | shock | novelty (review/audit) | techniques | answer check |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    if plan["phase"] == "out-of-ideas":
        print(f"SHORTFALL: {open_slots(b)} slot(s) stayed empty: no idea was original enough.\n")
    for i, slot, pid, st, why in slot_states(b):
        if st == "exhausted":
            print(f"| {i + 1} | — | exhausted | no attempts left ({len(slot)} used) | | | | | | |")
            continue
        p = load(PROBLEMS / f"{pid}.yaml")
        m, v = p.get("meta") or {}, p.get("verification") or {}
        method = v.get("method", "definite")
        check = method + (" (does not evaluate the printed integrand)" if method in VERIFY_REWRITES else "")
        stmt = " ".join(str(p.get("statement")).split())
        print(f"| {i + 1} | {pid} | {p.get('status')}{' (awaiting user)' if st == 'awaiting-user' else ''} | `{stmt}` | "
              f"{m.get('difficulty')} | {m.get('est_time_sec')}s | {m.get('shock_factor')} | "
              f"{(p.get('novelty_review') or {}).get('novelty_score')}/{(p.get('final_audit') or {}).get('novelty_score')} | "
              f"{', '.join(m.get('techniques') or [])} | {check} |")
    for r in b.get("rejections") or []:
        print(f"- rejected {r['id']} (slot {r['slot']}): {r.get('verdict')} by {r.get('by')}: {r.get('reason')}"
              + ("  [cites a source from memory: the user may overrule]" if r.get("from_memory") else ""))
    if w := mean_waiver(b["spec"]):
        print(f"- the mean novelty bar was waived for this batch: {w}")
    if short := batch_bar_reasons(b, slot_states(b)):
        print("\nSHORTFALL (no attempts left): " + "; ".join(short) + ". Tell the user; a test may refuse this set.")
    for d in b.get("decoys") or []:
        print(f"- hidden decoy for {d['block']}: {'caught' if d['caught'] else 'MISSED'} ({d['disguise']} of {d['title']})")
    b["finished"] = dt.datetime.now().isoformat(timespec="seconds")
    save(path, b)
    print(f"\nbatch {b['name']} finished. Answers and solutions are not shown.")


# -- test generation: `test-next` reads the database and tests_out/, and writes nothing
def test_limit_error(t: dict) -> str | None:
    """Why the test file's time limit is unusable (None when it is fine). A live test must state its round's
    limit per integral; any test that states one is held to it."""
    lim = t.get("time_limit_sec")
    if lim is None:
        return ("a live test needs time_limit_sec: the round's limit per integral in seconds (e.g. 300 for a "
                "5-minute final)") if t.get("style", "written") == "live" else None
    if not _limit(lim):
        return f"time_limit_sec must be a positive number of seconds, not {lim!r}"
    clock = t.get("clock_sec")
    if clock is not None and not (_limit(clock) and _limit(clock) <= _limit(lim)):
        return f"clock_sec (the clock shown on the slides) must be a number of seconds up to time_limit_sec, not {clock!r}"
    return None


def test_groups_error(t: dict) -> str | None:
    """Why the test file's groups or matches are unusable (None when they are fine): equal parts of the main problems."""
    n = len(t.get("problems") or [])
    if t.get("groups") is not None and t.get("matches") is not None:
        return "set groups or matches, not both"
    for key in ("groups", "matches"):
        g = t.get(key)
        if g is not None and not (isinstance(g, int) and not isinstance(g, bool) and 2 <= g <= n and n % g == 0):
            return f"{key} must be a whole number from 2 up that divides the {n} main problems evenly, not {g!r}"
    return None


def test_time_reasons(t: dict, p: dict) -> list[str]:
    """Why p does not fit the test's per-integral time limit (empty when it does or there is none)."""
    return time_limit_reasons(p, _limit(t.get("time_limit_sec")), "the round's")


def test_format_error(t: dict) -> str | None:
    """The round decides how original its problems must be, so a test must name it."""
    if t.get("format") in FORMATS:
        return None
    return f"the test needs format: the round it is for ({', '.join(sorted(FORMATS))})"


def test_novelty_reasons(t: dict, ps: list[dict], sps: list[dict]) -> tuple[list[str], list[tuple[str, str]]]:
    """(why the main problems are not original enough as a set, [(id, why it is not original enough for this round)])."""
    fmt = t.get("format")
    if not novelty_bar(fmt):
        return [], []
    scores = [s for s in ((p.get("final_audit") or {}).get("novelty_score") for p in ps) if isinstance(s, int)]
    single = [(p.get("id"), ": ".join(r)) for p in ps + sps if (r := rejection(p, fmt))]
    return bar_reasons(scores, fmt, "the test", mean_waiver(t)), single


def render_fingerprint(t: dict, ps: list[dict]) -> str:
    """What a rendered PDF depends on; status changes such as mark-used are deliberately left out."""
    keys = ("title", "subtitle", "style", "time_limit_sec", "problems", "spares")
    core = {"test": {k: t.get(k) for k in keys} | {k: t[k] for k in ("clock_sec", "groups", "matches") if t.get(k) is not None},
            "problems": [{k: p.get(k) for k in ("id", "kind", "statement", "answer", "solution", "choices",
                                                 "correct_choice", "meta")} for p in ps]}
    return hashlib.sha256(json.dumps(core, sort_keys=True, default=str, ensure_ascii=False).encode()).hexdigest()[:16]


def cmd_test_next(args):
    name = args.test
    tpath = TESTS / f"{name}.yaml"

    def say(phase: str, action: str, items=()) -> None:
        print(f"test {name}\nnext: {phase}\n  {action}")
        for x in items:
            print(f"  {x}")

    if not tpath.exists():
        return say("spec", f"Spec the test and select problems (build-bee-test steps 1-2), then write "
                   f"problems/tests/{name}.yaml with title, subtitle, style, format, time_limit_sec, audience, flavor, "
                   "problems, spares, notes.")
    t = load(tpath)
    missing = [k for k in ("title", "style", "problems") if not t.get(k)]
    if missing:
        return say("spec", f"The test file lacks {', '.join(missing)}.")
    if err := test_limit_error(t):
        return say("spec", f"Fix the test file: {err}. Ask the user for the limit if they have not given it.")
    if err := test_format_error(t) or test_groups_error(t):
        return say("spec", f"Fix the test file: {err}.")
    ids, spares = list(t["problems"]), list(t.get("spares") or [])
    dupes = sorted({i for i in ids + spares if (ids + spares).count(i) > 1})
    absent = [i for i in ids + spares if not (PROBLEMS / f"{i}.yaml").exists()]
    if dupes or absent:
        return say("select", "Fix the problem list.", [f"listed twice: {i}" for i in dupes]
                   + [f"not in the database: {i}" for i in absent])
    ps = [load(PROBLEMS / f"{i}.yaml") for i in ids]
    sps = [load(PROBLEMS / f"{i}.yaml") for i in spares]
    blocked = [(p["id"], ready_reasons(p) + test_time_reasons(t, p)) for p in ps + sps]
    blocked = [(i, why) for i, why in blocked if why]
    if blocked:
        return say("select", "Replace these in the test file with ready problems (never repair a problem here).",
                   [f"{i}: {'; '.join(why)}" for i, why in blocked])
    whole, single = test_novelty_reasons(t, ps, sps)
    if single:
        return say("select", "Replace these in the test file: they are not original enough for this round.",
                   [f"{i}: {why}" for i, why in single])
    if whole:
        return say("select", "The set is not original enough. Swap low-scoring problems for higher-scoring ones; if the database "
                   "has none, stop and report the gap (new problems are question creation's job).",
                   [*whole, *(f"{p['id']}: novelty {(p.get('final_audit') or {}).get('novelty_score')}" for p in ps)])
    notes = []
    manifest = OUT / name / f"{name}.manifest.json"
    fp = render_fingerprint(t, ps + (sps if t.get("style", "written") == "live" else []))  # as render does
    rendered = manifest.exists() and json.loads(manifest.read_text()).get("fingerprint") == fp \
        and (OUT / name / f"{name}.pdf").exists()
    if not rendered:
        return say("render", f"Run `ibee test-stats {name}`, then render (build-bee-test step 4).",
                   [f"$ .venv/bin/python harness/ibee.py render {name}"] + notes)
    if all(p.get("status") == "used" and name in (p.get("used_in") or []) for p in ps):
        return say("complete", "Rendered and marked used. Nothing left to do.")
    layout = OUT / name / f"{name}.layout.json"
    boxes = json.loads(layout.read_text()).get("overfull", []) if layout.exists() else None
    if boxes is None:
        look = "Inspect the PDF page by page (pdftoppm -r 60) for formulas that run off the page"
    elif boxes:
        look = ("LaTeX reported formulas running off the page at: "
                + "; ".join(f"{b['where']} ({b['pt']:g}pt)" for b in boxes)
                + ". View those pages (pdftoppm -r 60 -f N -l N) and include each overflow in the report; never edit a "
                "problem here")
    else:
        look = ("LaTeX reported nothing running off the page; view only the first and last pages "
                "(pdftoppm -r 60 -f N -l N) to confirm the layout")
    return say("inspect", f"{look} in tests_out/{name}/{name}.pdf, then report to the user without answers. Only "
               f"after the user confirms the test will run: `ibee render {name} --mark-used`"
               + (" (add `--with-backups` if they want the backups marked too)." if t.get("spares") else "."), notes)


# -- feedback: `next --feedback` lists what the integral-feedback workflow still has to do
def _observed_gap(entry: dict, m: dict) -> list[str]:
    gaps = []
    if entry.get("difficulty") is not None and m.get("difficulty") is not None \
            and abs(float(entry["difficulty"]) - float(m["difficulty"])) >= 2:
        gaps.append(f"difficulty {m['difficulty']} vs observed {entry['difficulty']}")
    if entry.get("shock") is not None and m.get("shock_factor") is not None \
            and abs(float(entry["shock"]) - float(m["shock_factor"])) >= 1:
        gaps.append(f"shock {m['shock_factor']} vs observed {entry['shock']}")
    if entry.get("time_sec") and m.get("est_time_sec") \
            and abs(float(entry["time_sec"]) - float(m["est_time_sec"])) >= 0.5 * float(m["est_time_sec"]):
        gaps.append(f"time {m['est_time_sec']}s vs observed {entry['time_sec']}s")
    return gaps


def feedback_next(args):
    state = load(FEEDBACK_STATE) if FEEDBACK_STATE.exists() else {}
    observed = lambda e: any(e.get(k) not in (None, "") for k in ("difficulty", "time_sec", "shock", "rating"))
    every = all_problems() + [load(a) for a in sorted(ARCHIVE.glob("ib-*.yaml"))]
    total = sum(observed(e) for q in every for e in q.get("feedback") or [])  # ratings only, not harness notes
    if args.calibrated:
        save(FEEDBACK_STATE, {"last_calibration": dt.date.today().isoformat(), "entries_at_last_calibration": total})
        print(f"calibration review recorded at {total} feedback entries")
        return
    items = []
    for sheet in sorted(OUT.glob("*/*-feedback.yaml")):
        d = load(sheet)
        filled = any(any(e.get(k) not in (None, "") for k in ("time_sec", "difficulty", "shock", "rating", "status", "comment"))
                     for e in d.get("problems") or [])
        if filled and not d.get("imported"):
            items.append(("import", f"filled rating sheet: `ibee feedback-import {sheet}`"))
    ps = all_problems()
    for p in ps:
        if p.get("status") == "rejected":
            items.append(("archive", f"{p['id']} is rejected but still in the database: `ibee archive`"))
    for p in ps:
        if p.get("status") != "rejected" and any(_filled(p.get(b)) and _stale(p.get(b), p)
                                                  for b in ("novelty_review", "final_audit")):
            items.append(("revise", f"{p['id']}: statement or answer changed after review: `ibee supersede {p['id']}` "
                                    "moves it to a new id, then `ibee next <batch>` reviews it again."))
    for p in ps:
        fb = p.get("feedback") or []
        if fb and (gaps := _observed_gap(fb[-1], p.get("meta") or {})):
            items.append(("recalibrate", f"{p['id']}: {'; '.join(gaps)}. Update meta or keep it, then record "
                                         "`ibee feedback <id> --by claude --comment \"recalibrated: ...\"` (or \"kept: ...\")."))
    since = total - int(state.get("entries_at_last_calibration") or 0)
    if since >= CALIBRATION_EVERY:
        items.append(("calibrate", f"{since} feedback entries since the last calibration review: run integral-feedback "
                                   "step 4, then `ibee next --feedback --calibrated`."))
    if not items:
        print("feedback: nothing to do")
        return
    print(f"feedback: {len(items)} item(s), in order")
    for kind, text in items:
        print(f"  [{kind}] {text}")


# ---------------------------------------------------------------- sealed review runner
# Every review is written by code from a fresh headless Claude Code session (`claude -p`, the user's own
# login, no API key). The session runs in a scratch directory holding only research/, the reference
# skills, a search of the known-problem bank (./lookup), other problems' statements and a sympy wrapper: never answers, reviews or
# logs. Phase 1 is blind (code records the answer), phase 2 resumes the same session with the reveal.
# Code audits every tool call and voids the review if one reached for the database ("detect and void").
RATER_MODEL = "claude-opus-5-5"    # the time and D corrections in calibration.json were fitted to its ratings: do not change
REVIEW_MODEL = "claude-opus-5-6"   # reviewers, and everyone who invents, judges or writes
MIN_SEARCHES = 2                   # different ./lookup searches a review needs
DECOY_MIN_BATCH = 3                # smaller batches (a one-problem revision) run without a hidden decoy
REVIEW_TOOLS = ("Read", "Grep", "Glob", "Bash")
BRIEFS = ROOT / "harness" / "briefs"
BRIEF_FOR = {"novelty_review": "reviewer", "final_audit": "auditor", "difficulty_review": "rater", "late_ruling": "late"}
ROLE_FOR = {"novelty_review": "claude-novelty-reviewer", "final_audit": "claude-novelty-auditor",
            "difficulty_review": "claude-difficulty-rater", "late_ruling": "claude-late-ruling"}
# The rater sees only the rubrics it rates by: no research/ (it rates real MIT problems with D and times), no
# corpus, no other statements, no calibration data.
RATER_SKILLS = ("integral-difficulty", "integral-timing", "integral-techniques", "integral-shock-factor",
                "integral-audience-format")
NOT_FOR_RATER = "originality.md"    # advice for inventors, in the same skill folders; it says nothing about difficulty
REFERENCE_SKILLS = ("integral-ideation", "integral-construction", "integral-techniques", "integral-difficulty", "integral-shock-factor",
                    "integral-flavors", "integral-audience-format", "integral-timing")
REVIEW_LOGS = PROBLEMS / "review-logs"
MAX_REVIEW_FAILS = 2  # voided or invalid runs per block before a person must look
UUID_RE = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$")
FORBIDDEN_IN_TOOLS = ("problems/", "problems_archive", "tests_out", "index.json", "index.md", "review-packet",
                      "--reveal", "ibee.py", "review-logs", ".claude/projects", "/.claude/", "~/.claude",
                      "calibration/", "bank/")
FORBIDDEN_RE = re.compile(r"\bib-\d{4,}\.ya?ml")

BLIND_SCHEMA = {"type": "object", "additionalProperties": False,
                "properties": {"solved": {"type": "boolean"},
                               "answer_latex": {"type": "string"},
                               "answer_sympy": {"type": "string", "description": "sympy syntax in the problem's "
                                                "variable; an antiderivative for an indefinite integral; empty if unsolved"},
                               "method": {"type": "string"},
                               "exact_match_search": {"type": "string"},
                               "already_known": {"type": "boolean", "description": "true if this is a known problem, "
                                                 "verbatim, with other numbers, or after a substitution"},
                               "known_problem": {"type": "string", "description": "which one, with its source; empty if none"},
                               "notation_issues": {"type": "string"}},
                "required": ["solved", "answer_latex", "answer_sympy", "method", "exact_match_search", "already_known",
                             "known_problem", "notation_issues"]}
_RULINGS = {"type": "array", "description": "one entry for every numbered known problem in the packet",
            "items": {"type": "object", "additionalProperties": False,
                      "properties": {"n": {"type": "integer", "minimum": 0, "maximum": 99},
                                     "ruling": {"type": "string", "enum": list(RULINGS)},
                                     "why": {"type": "string"}},
                      "required": ["n", "ruling", "why"]}}
LATE_SCHEMA = {"type": "object", "additionalProperties": False, "properties": {"rulings": _RULINGS}, "required": ["rulings"]}
VERDICT_SCHEMA = {"type": "object", "additionalProperties": False,
                  "properties": {"verdict": {"type": "string", "enum": ["novel", "duplicate", "flawed"]},
                                 "novelty_score": {"type": "integer", "minimum": 1, "maximum": 5},
                                 "closest_known": {"type": "string"},
                                 "closest_from_memory": {"type": "boolean"},
                                 "closest_ruling": {"type": "string", "enum": list(RULINGS)},
                                 "rulings": _RULINGS,
                                 "reason": {"type": "string"},
                                 "math_check": {"type": "string"},
                                 "blind_vs_stored": {"type": "string"}},
                  "required": ["verdict", "novelty_score", "closest_known", "closest_from_memory", "closest_ruling", "rulings", "reason",
                               "math_check", "blind_vs_stored"]}


_RATING = {"est_time_sec": {"type": "integer", "minimum": 5, "maximum": 3600},
           "difficulty": {"type": "number", "minimum": 1, "maximum": 10, "multipleOf": 0.5},
           "shock_factor": {"type": "integer", "minimum": 1, "maximum": 5},
           "techniques": {"type": "string", "description": "comma-separated IDs from integral-techniques"},
           "recognized_source": {"type": "string", "description": "the exact problem's source if you recognize it, else empty"},
           "confidence": {"type": "string", "enum": ["low", "medium", "high"]}}
RATE_BLIND_SCHEMA = {"type": "object", "additionalProperties": False,
                     "properties": {"solved": {"type": "boolean"},
                                    "answer_latex": {"type": "string"},
                                    "answer_sympy": {"type": "string", "description": "sympy syntax in the problem's "
                                                     "variable; an antiderivative for an indefinite integral; empty if unsolved"},
                                    "route": {"type": "string", "description": "numbered steps, each with its cost in seconds"},
                                    **_RATING,
                                    "anchors_compared": {"type": "string"}},
                     "required": ["solved", "answer_latex", "answer_sympy", "route", *_RATING, "anchors_compared"]}
RATE_FINAL_SCHEMA = {"type": "object", "additionalProperties": False,
                     "properties": {**_RATING, "revision_reason": {"type": "string",
                                                                    "description": "what changed after the reveal and why; empty if nothing"}},
                     "required": [*_RATING, "revision_reason"]}
RATING_TIME_OFF = 1.4   # raw rater time vs meta.est_time_sec, used only until a correction is fitted
RATING_BAND_Z = 1.2816  # with a correction: flag a meta time outside the rater's own 80% band (user, 2026-12-12)
RATING_D_OFF = 2        # |corrected rater D - meta.difficulty| at or above this is a disagreement


class ReviewStop(Exception):
    """An infrastructure failure (CLI error, timeout, usage limit): stop the whole run."""


def comparison_pool(p: dict) -> list[dict]:
    """Every other problem in the database and archive, minus earlier versions of this one (supersede)."""
    archived = [load(a) for a in sorted(ARCHIVE.glob("ib-*.yaml"))]
    earlier = {p.get("id")}
    while new := {a.get("id") for a in archived if a.get("superseded_by") in earlier} - earlier:
        earlier |= new
    return [q for q in all_problems() if q.get("id") != p.get("id")] + [a for a in archived if a.get("id") not in earlier]


def lineup(p: dict) -> list[dict]:
    """The known problems a reviewer is shown, as found by the last verify run."""
    return ((p.get("checks") or {}).get("novelty") or {}).get("lineup") or []


def blind_packet(p: dict) -> str:
    v = p.get("verification") or {}
    m = p.get("meta") or {}
    lines = [f"Problem {p['id']}: phase 1 of 2 (blind).", "",
             f"Statement ({p.get('kind')}; audience {m.get('audience')}; variable {v.get('var', 'x')}):",
             str(p.get("statement")), "",
             "Closest known problems found by the matching engine, with what connects each one:"]
    lines += [f"  {k}. [{h.get('title') or h['src']}] {h['statement']}\n     {h['why']}" for k, h in enumerate(lineup(p), 1)] or ["  (none)"]
    unsafe = instability_reasons(p)
    if unsafe:
        lines += ["", f"Do not evaluate this integral numerically at its printed size: {'; '.join(unsafe)}."]
    lines += ["", "In this phase: solve it yourself and record your answer"
              + (" (an antiderivative, in answer_sympy)" if p.get("kind") == "indefinite" else "")
              + ", and search for an exact match as your brief says. You see the stored answer only in phase 2, "
              "after your answer is recorded. Reply with the JSON."]
    return "\n".join(lines)


AGREEMENT_TEXT = {"agree": "they agree.", "disagree": "they DISAGREE: find out why before anything else.",
                  "unchecked": "code could not compare them, so compare them yourself.",
                  "unsolved": "you recorded no answer."}


def reveal_packet(p: dict, agreement: str = "") -> str:
    v = p.get("verification") or {}
    lines = [f"Problem {p['id']}: phase 2 of 2 (reveal). Your blind answer is recorded.", "",
             f"Stored answer: {p.get('answer')}", "Stored solution:", str(p.get("solution")), "",
             f"inspiration: {(p.get('meta') or {}).get('inspiration') or ''}",
             "verification block: " + json.dumps({k: w for k, w in v.items()
                                                   if k not in ("status", "message", "checked", "input_hash")}, default=str)]
    if v.get("method") in VERIFY_REWRITES:
        lines.append("This verification block does not evaluate the printed integrand: check the printed form yourself.")
    unsafe = instability_reasons(p)
    if unsafe:
        lines.append(f"A numeric check at the printed size is unsafe: {'; '.join(unsafe)}.")
    if agreement:
        lines += ["", f"Code compared your blind answer with the stored one: {AGREEMENT_TEXT[agreement]}"]
    if known := lineup(p):
        lines += ["", f"Rule on each of the {len(known)} known problems listed in phase 1, by its number "
                  "(`rulings`), now that you know both solutions:"]
        lines += [f"  {k}. {h.get('title') or h['src']}: {h['statement'][:160]}" for k, h in enumerate(known, 1)]
    else:
        lines += ["", "Phase 1 listed no known problems, so `rulings` is empty."]
    lines += ["", "Now check the math by your brief's table, read the stored solution critically, and give your "
              "verdict, rulings and novelty_score. Reply with the JSON."]
    return "\n".join(lines)


class _TimeLimit:
    def __init__(self, seconds: int):
        self.seconds = seconds

    def __enter__(self):
        def expired(*_):
            raise TimeoutError
        self.old = signal.signal(signal.SIGALRM, expired)
        signal.alarm(self.seconds)

    def __exit__(self, *exc):
        signal.alarm(0)
        signal.signal(signal.SIGALRM, self.old)
        return False


def blind_agreement(p: dict, text: str) -> tuple[str, str]:
    """Compare the reviewer's blind answer with the stored one: agree | disagree | unchecked | unsolved."""
    import sympy as sp
    if not str(text or "").strip():
        return "unsolved", ""
    v = p.get("verification") or {}
    x, loc = _locals(v.get("var", "x"))
    try:
        if v.get("method") == "family":  # compare at the printed size, exactly
            n = sp.Symbol(v["param"], integer=True, positive=True)
            loc = {**loc, v["param"]: n}
            at = lambda e: e.subs(n, int(v["target"])).doit()
        else:
            at = lambda e: e
        anti = "antiderivative" in v or p.get("kind") == "indefinite"
        stored = at(_sym(v.get("antiderivative") if "antiderivative" in v else v.get("answer"), loc))
        gap = at(_sym(text, loc)) - stored
        if anti:
            gap = sp.diff(gap, x)  # antiderivatives agree up to a constant
        try:
            with _TimeLimit(SYMBOLIC_TIMEOUT):
                if sp.simplify(gap) == 0:
                    return "agree", "exact"
        except TimeoutError:
            pass
        if anti:
            lo, hi = (float(sp.N(_sym(t, loc))) for t in v.get("domain", [0.1, 0.9]))
            f = _sym(v["integrand"], loc) if "integrand" in v else sp.diff(stored, x)
            worst = 0.0
            for k in (0.17, 0.41, 0.66, 0.89):
                t = lo + (hi - lo) * k
                worst = max(worst, abs(complex(sp.N(gap.subs(x, t), 30))) / max(1.0, abs(complex(sp.N(f.subs(x, t), 30)))))
            return ("agree" if worst < 1e-9 else "disagree"), f"max relative |F'-G'| = {worst:.3g}"
        err, ref = abs(complex(sp.N(gap, 30))), abs(complex(sp.N(stored, 30)))
        return ("agree" if err <= 1e-12 * max(1.0, ref) else "disagree"), f"difference {err:.3g}"
    except Exception as e:  # noqa: BLE001 - an unparseable blind answer is recorded, not fatal
        return "unchecked", f"{type(e).__name__}: {str(e)[:120]}"


def brief_text(block: str) -> str:
    if block == "difficulty_review":  # the rater does not judge novelty: it gets its own brief only
        return (BRIEFS / "rater.md").read_text()
    if block == "late_ruling":
        return (BRIEFS / "common.md").read_text() + "\n" + (BRIEFS / "late.md").read_text()
    return (BRIEFS / "common.md").read_text() + "\n" + (BRIEFS / f"{BRIEF_FOR[block]}.md").read_text()


def sandbox_dir() -> Path:
    return Path(os.environ.get("IBEE_SANDBOX") or Path(tempfile.gettempdir()) / "ibee-review-sandbox")


def build_sandbox(p: dict, sid: str) -> Path:
    """The reviewer's whole world: public reference material, other statements, and Python. No answers.
    Each session gets its own folder under sandbox_dir(), so sessions can run side by side."""
    box = sandbox_dir() / sid
    shutil.rmtree(box, ignore_errors=True)
    box.mkdir(parents=True)
    shutil.copytree(ROOT / "research", box / "research")
    for s in REFERENCE_SKILLS:
        shutil.copytree(ROOT / ".claude" / "skills" / s, box / "skills" / s)
    rows = ["# Other problems (statements only)", ""]
    for q in comparison_pool(p):
        where = "archive" if (ARCHIVE / f"{q.get('id')}.yaml").exists() else "database"
        rows.append(f"- {q.get('id')} ({where}): `{' '.join(str(q.get('statement')).split())}`")
    (box / "statements.md").write_text("\n".join(rows) + "\n")
    wrapper(box / "py")
    # not named `find`: Claude Code takes that for the Unix command and refuses every argument with * or [, even in quotes
    wrapper(box / "lookup", ROOT / "harness" / "bank.py", "find")
    return box


def wrapper(path: Path, *fixed) -> None:
    """A command the sealed session may run: Python itself, or one program with its first arguments fixed."""
    parts = " ".join(shlex.quote(str(a)) for a in (sys.executable, *fixed))
    path.write_text(f"#!/bin/sh\n" + (f"export IBEE_BANK={shlex.quote(str(BANK))}\n" if fixed else "") + f'exec {parts} "$@"\n')
    path.chmod(0o755)


SESSION_COMMAND_LIMIT_MS = 120_000  # longest Bash command a sealed session may run


def _child_env() -> dict:
    """Claude Code login only: no API key, nothing tying the child to this session, no database paths.
    A Bash command is killed at SESSION_COMMAND_LIMIT_MS and never moved to the background: a backgrounded
    check kept a 2026-12-12 review session running about 10 minutes after its verdict."""
    drop = ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN", "CLAUDECODE")
    env = {k: w for k, w in os.environ.items()
           if k not in drop and not k.startswith("CLAUDE_CODE_") and not k.startswith("IBEE_")}
    return {**env, "CLAUDE_CODE_DISABLE_BACKGROUND_TASKS": "1",
            "BASH_DEFAULT_TIMEOUT_MS": str(SESSION_COMMAND_LIMIT_MS), "BASH_MAX_TIMEOUT_MS": str(SESSION_COMMAND_LIMIT_MS)}


def note_usage(events: list[dict]) -> None:
    """Keep the newest usage figures a session reported (share of each window used, and when it resets)."""
    seen = [w for e in events if e.get("type") == "rate_limit_event"
            and (w := (e.get("rate_limit_info") or {}).get("unifiedWindows"))]
    if seen:
        part = USAGE_FILE.with_name(f".usage-{os.getpid()}.json")   # several sessions may end at once
        part.write_text(json.dumps({"seen": int(time.time()), "windows": seen[-1]}))
        os.replace(part, USAGE_FILE)


def usage_pause() -> str | None:
    """With IBEE_PAUSE_AT=<percent>: why no new session may start now, or None."""
    limit = os.environ.get("IBEE_PAUSE_AT")
    if not limit or not USAGE_FILE.exists():
        return None
    for name, w in json.loads(USAGE_FILE.read_text())["windows"].items():
        if w.get("resetsAt", 0) > time.time() and (used := 100 * (w.get("utilization") or 0)) >= float(limit):
            return (f"paused at {used:.0f}% of the {name.replace('_', '-')} usage window, "
                    f"which resets at {dt.datetime.fromtimestamp(w['resetsAt']):%Y-%m-%d %H:%M}")
    return None


def run_session(box: Path, sid: str, prompt: str, schema: dict, brief: str, effort: str,
                resume: bool, timeout_min: float, model: str, search: bool = False) -> list[dict]:
    if not resume and (why := usage_pause()):   # a session that has started may finish
        raise ReviewStop(why)
    cmd = [os.environ.get("IBEE_CLAUDE", "claude"), "-p", "--model", model, "--effort", effort,
           "--restricted", "--safe-mode", "--strict-mcp-config",
           "--tools", ",".join(REVIEW_TOOLS), "--allowedTools", "Read", "Grep", "Glob", "Bash(./py *)", *(["Bash(./lookup *)"] if search else []),
           "--permission-mode", "dontAsk", "--output-format", "stream-json", "--verbose",
           "--json-schema", json.dumps(schema), "--append-system-prompt", brief,
           *(["--resume", sid] if resume else ["--session-id", sid])]
    try:
        r = subprocess.run(cmd, input=prompt, cwd=box, env=_child_env(), capture_output=True, text=True,
                           timeout=timeout_min * 60)
    except FileNotFoundError:
        raise ReviewStop("the `claude` CLI was not found on PATH")
    except subprocess.TimeoutExpired:
        raise ReviewStop(f"the review session took longer than {timeout_min} minutes")
    events = []
    for line in r.stdout.splitlines():
        try:
            events.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    note_usage(events)
    result = next((e for e in reversed(events) if e.get("type") == "result"), None)
    if r.returncode != 0 or result is None or result.get("is_error"):
        why = (result or {}).get("result") or (r.stderr or "").strip()[-300:] or f"exit {r.returncode}"
        raise ReviewStop(f"claude -p failed: {why}")
    return events


SAVED_OUTPUT_RE = re.compile(r"Full output saved to: (\S+)")


def own_saved_outputs(events: list[dict], sid: str) -> list[str]:
    """Files Claude Code announced it saved this session's oversized tool outputs to, lower-cased. Only exact
    paths in the session's own `<projects>/<slug>/<sid>/tool-results/` folder count: reading one back shows the
    session nothing beyond output it already saw, from a call that was audited."""
    own = re.compile(r"/\.claude/projects/[^/]+/" + re.escape(sid.lower()) + r"/tool-results/[a-z0-9_-]+\.(?:txt|json)")
    paths = []
    for e in events:
        if e.get("type") != "user":
            continue
        for c in (e.get("message") or {}).get("content") or []:
            if not isinstance(c, dict) or c.get("type") != "tool_result":
                continue
            body = c.get("content")
            texts = [body] if isinstance(body, str) else [b.get("text", "") for b in body or [] if isinstance(b, dict)]
            for t in texts:
                for m in SAVED_OUTPUT_RE.finditer(t):
                    p = m.group(1).lower()
                    if ".." not in p and (hit := own.search(p)) and hit.end() == len(p):
                        paths.append(p)
    return paths


def audit_events(events: list[dict], sid: str, model: str) -> tuple[list[str], dict]:
    """Void reasons, and what the session was (model, CLI version, usage)."""
    voids = []
    init = next((e for e in events if e.get("type") == "system" and e.get("subtype") == "init"), {})
    if init.get("apiKeySource") not in ("none", None):
        raise ReviewStop(f"the session authenticated with {init.get('apiKeySource')}, not the Claude Code login")
    if init.get("session_id") != sid:
        voids.append(f"session id {init.get('session_id')} is not the one code assigned")
    if init.get("model") != model:
        voids.append(f"model {init.get('model')} is not {model}")
    extra = set(init.get("tools") or []) - set(REVIEW_TOOLS) - {"StructuredOutput"}
    if extra:
        voids.append(f"tools beyond the sealed set: {sorted(extra)}")
    marks = [m.lower() for m in (str(ROOT), str(PROBLEMS.resolve()), str(ARCHIVE.resolve()), str(OUT.resolve()))]
    marks += list(FORBIDDEN_IN_TOOLS)
    saved = own_saved_outputs(events, sid)
    for e in events:
        if e.get("type") != "assistant":
            continue
        for c in (e.get("message") or {}).get("content") or []:
            if c.get("type") != "tool_use":
                continue
            if c.get("name") not in REVIEW_TOOLS + ("StructuredOutput",):
                voids.append(f"used tool {c.get('name')}")
            raw = json.dumps(c.get("input"), ensure_ascii=False).lower()
            for p in saved:  # the exact announced path, not part of a longer one (no `<file>/../..`)
                raw = re.sub(r"(?<![\w/.~-])" + re.escape(p) + r"(?![\w/.~-])", " ", raw)
            hit = [m for m in marks if m in raw] + FORBIDDEN_RE.findall(raw)
            if hit:
                voids.append(f"{c.get('name')} call reached for {hit[0]!r}: {raw[:160]}")
    result = next(e for e in reversed(events) if e.get("type") == "result")
    info = {"model": init.get("model"), "cli": init.get("claude_code_version"), "turns": result.get("num_turns"),
            "cost_usd_estimate": result.get("total_cost_usd"),
            "denied": [d.get("tool_name") for d in result.get("permission_denials") or []]}
    return voids, info


def session_cost(info1: dict, info2: dict) -> float:
    """The session's cost. The CLI's total_cost_usd after `--resume` already includes the earlier phase, so the
    reveal phase's figure is the whole session's (reviews before 2026-12-12 summed both and overstated it)."""
    c1, c2 = info1["cost_usd_estimate"] or 0, info2["cost_usd_estimate"] or 0
    return round(c2 if c2 >= c1 else c1 + c2, 4)


def _check_output(out, schema: dict) -> list[str]:
    if not isinstance(out, dict):
        return ["no structured output"]
    errs = [f"missing {k}" for k in schema["required"] if k not in out]
    for k, spec in schema["properties"].items():
        if k not in out:
            continue
        want = {"string": str, "boolean": bool, "integer": int, "number": (int, float), "array": list}[spec["type"]]
        if not isinstance(out[k], want) or (spec["type"] in ("integer", "number") and isinstance(out[k], bool)):
            errs.append(f"{k} is not a {spec['type']}")
        elif spec["type"] == "array":
            errs += [f"{k}[{i}]: {e}" for i, x in enumerate(out[k]) for e in _check_output(x, spec["items"])]
        elif "enum" in spec and out[k] not in spec["enum"]:
            errs.append(f"{k} {out[k]!r} not in {spec['enum']}")
        elif "minimum" in spec and not spec["minimum"] <= out[k] <= spec["maximum"]:
            errs.append(f"{k} out of range")
        elif "multipleOf" in spec and abs(out[k] / spec["multipleOf"] - round(out[k] / spec["multipleOf"])) > 1e-9:
            errs.append(f"{k} is not a multiple of {spec['multipleOf']}")
    return errs


def bank_searches(events: list[dict]) -> list[str]:
    """The different ./lookup searches a session ran. One that was refused or failed found nothing, so it does not count."""
    parts = lambda kind: [c for e in events if e.get("type") == kind for c in (e.get("message") or {}).get("content") or []  # noqa: E731
                          if isinstance(c, dict)]
    failed = {c.get("tool_use_id") for c in parts("user") if c.get("type") == "tool_result" and c.get("is_error")}
    out = []
    for c in parts("assistant"):
        if c.get("type") == "tool_use" and c.get("id", "") not in failed:
            cmd = str((c.get("input") or {}).get("command", ""))
            out += [" ".join(m.split()).rstrip(" ;&|") for m in cmd.split("./lookup")[1:] if m.strip()]
    return list(dict.fromkeys(out))


def ruling_errors(p: dict, out: dict) -> list[str]:
    """Every listed known problem needs exactly one ruling, and the verdict must follow from them."""
    want, got = list(range(1, len(lineup(p)) + 1)), sorted(r["n"] for r in out["rulings"])
    errs = [] if got == want else [f"rulings for {got}, but the packet lists {want or 'none'}: each needs exactly one"]
    if "verdict" in out:
        same = [r["n"] for r in out["rulings"] if r["ruling"] in SAME] + ["closest_known"] * (out["closest_ruling"] in SAME)
        if same and out["verdict"] == "novel":
            errs.append(f"verdict 'novel', but {same[0]} is ruled the same problem")
        if out["verdict"] == "duplicate" and not same:
            errs.append("verdict 'duplicate', but no known problem is ruled the same")
    return errs


def named_rulings(p: dict, rows: list[dict], out: dict | None = None) -> list[dict]:
    known = lineup(p)
    done = [{"src": known[r["n"] - 1]["src"], **({"title": known[r["n"] - 1]["title"]} if known[r["n"] - 1].get("title") else {}),
             "ruling": r["ruling"], "why": r["why"]} for r in sorted(rows, key=lambda r: r["n"])]
    if out and out["closest_ruling"] != "different":   # what the reviewer found beyond the packet's list
        done.append({"src": "found by the reviewer", "title": out["closest_known"].strip()[:200], "ruling": out["closest_ruling"],
                     "why": out["reason"]})
    return done


def _failed_runs(p: dict, block: str) -> int:
    h = content_hash(p)
    return sum(1 for a in p.get("review_attempts") or []
               if a.get("block") == block and a.get("content_hash") == h and a.get("outcome") in ("void", "invalid"))


def review_one(pid: str, block: str, args) -> str:
    """One sealed review. Returns the outcome: written | void | invalid | refused."""
    path = PROBLEMS / f"{pid}.yaml"
    if not path.exists():
        print(f"{pid}: not in the database", file=sys.stderr)
        return "refused"
    if block == "difficulty_review":
        return rate_one(pid, args)
    if block == "late_ruling":
        return rule_late(pid, args)
    st, why = problem_state(pid)
    want = "review-1" if block == "novelty_review" else "review-2"
    stuck = st == "review-stuck" and why.startswith(block)
    if st != want and not (stuck and args.retry):
        if block == "final_audit" and st in ("review-1", "to-reject"):
            print(f"{pid}: final_audit needs a current novelty_review with verdict 'novel' first", file=sys.stderr)
        elif stuck:
            print(f"{pid}: {why}", file=sys.stderr)
        else:
            print(f"{pid}: not ready for {block} (state {st}{': ' + why if why else ''})", file=sys.stderr)
        return "refused"
    p = load(path)
    h = content_hash(p)
    sid = str(uuid.uuid4())
    brief = brief_text(block)
    start = time.monotonic()
    attempt = {"block": block, "date": dt.datetime.now().isoformat(timespec="seconds"), "session_id": sid,
               "content_hash": h}

    def record(outcome: str, reasons: list[str] | None = None) -> str:
        q = load(path)
        q.setdefault("review_attempts", []).append({**attempt, "outcome": outcome, **({"reasons": reasons} if reasons else {})})
        save(path, q)
        if reasons:
            print(f"{pid}: {block} {outcome.upper()}: {'; '.join(reasons)}", file=sys.stderr)
        return outcome

    box = build_sandbox(p, sid)
    logs = []
    try:
        ev1 = run_session(box, sid, blind_packet(p), BLIND_SCHEMA, brief, args.effort, False, args.timeout_min,
                          REVIEW_MODEL, search=True)
        logs.append(ev1)
        voids, info1 = audit_events(ev1, sid, REVIEW_MODEL)
        if voids:
            return record("void", voids)
        blind = next(e for e in reversed(ev1) if e.get("type") == "result").get("structured_output")
        if errs := _check_output(blind, BLIND_SCHEMA):
            return record("invalid", [f"blind phase: {e}" for e in errs])
        agreement, note = blind_agreement(p, blind["answer_sympy"] if blind["solved"] else "")
        ev2 = run_session(box, sid, reveal_packet(p, agreement), VERDICT_SCHEMA, brief, args.effort, True, args.timeout_min,
                          REVIEW_MODEL, search=True)
        logs.append(ev2)
        voids, info2 = audit_events(ev2, sid, REVIEW_MODEL)
        if voids:
            return record("void", voids)
        out = next(e for e in reversed(ev2) if e.get("type") == "result").get("structured_output")
        errs = _check_output(out, VERDICT_SCHEMA) or ruling_errors(p, out)
        if len(searches := bank_searches(ev1 + ev2)) < MIN_SEARCHES:
            errs.append(f"only {len(searches)} different ./lookup searches; a review needs {MIN_SEARCHES}")
        if errs:
            return record("invalid", [f"reveal phase: {e}" for e in errs])
    except ReviewStop as e:
        record("error", [str(e)])
        raise
    finally:
        shutil.rmtree(box, ignore_errors=True)
        if logs:
            REVIEW_LOGS.mkdir(parents=True, exist_ok=True)
            with open(REVIEW_LOGS / f"{pid}-{block}-{sid}.jsonl", "w") as f:
                for phase, evs in enumerate(logs, 1):
                    f.write(json.dumps({"phase": phase}) + "\n")
                    f.writelines(json.dumps(e) + "\n" for e in evs)
    p = load(path)
    if content_hash(p) != h:
        return record("void", ["the problem's statement or answer changed during the review"])
    closest = out["closest_known"].strip()
    if out["closest_from_memory"] and "from memory" not in closest.lower():
        closest += " (from memory)"
    text = "why_different" if block == "novelty_review" else "reason"
    batch = p.get("batch") or "adhoc"
    p[block] = {"by": f"{ROLE_FOR[block]}-{batch}", "verdict": out["verdict"], "closest_known": closest,
                text: out["reason"], "novelty_score": out["novelty_score"], "math_check": out["math_check"],
                "rulings": named_rulings(p, out["rulings"], out),
                "content_hash": h, "date": dt.date.today().isoformat(),
                "runner": {"session_id": sid, "brief": BRIEF_FOR[block],
                           "brief_hash": hashlib.sha256(brief.encode()).hexdigest()[:12],
                           "model": info2["model"], "cli": info2["cli"], "effort": args.effort,
                           "blind": {"solved": blind["solved"], "answer": blind["answer_latex"],
                                     "answer_sympy": blind["answer_sympy"], "agreement": agreement,
                                     "agreement_note": note, "method": blind["method"],
                                     "exact_match_search": blind["exact_match_search"],
                                     "already_known": blind["already_known"], "known_problem": blind["known_problem"],
                                     "notation_issues": blind["notation_issues"]},
                           "blind_vs_stored": out["blind_vs_stored"], "audit": "clean", "searches": searches[:20],
                           "denied_tools": info1["denied"] + info2["denied"],
                           "turns": (info1["turns"] or 0) + (info2["turns"] or 0),
                           "cost_usd_estimate": session_cost(info1, info2),
                           "duration_sec": round(time.monotonic() - start)}}
    p.setdefault("review_attempts", []).append({**attempt, "outcome": "written"})
    save(path, p)
    print(f"{pid}: {block} {out['verdict']} (score {out['novelty_score']}); blind answer {agreement}; "
          f"session {sid[:8]}")
    return "written"


# ---------------------------------------------------------------- hidden decoys
# Before a batch's first run of each review, one reviewer gets a known problem in disguise, in the usual packet. A session
# that calls it new has just shown that its kind of review cannot be trusted, so nothing else is reviewed in that run.
def make_decoy(b: dict, block: str) -> dict:
    """A known problem from a real paper, disguised by code, dressed as a problem of this batch."""
    import bank
    import dedupe
    index = bank.load_index()
    used = {d["src"] for d in b.get("decoys") or []}
    pool = [i for i, e in enumerate(index.entries)
            if index.official[i] and e.get("answer") and index.size[i] >= dedupe.BLOCK_SIZE and index.value[i] == index.value[i]
            and e["src"] not in used and len(e["statement"]) <= 160 and not re.search(r"floor|ceil|\\text|lim", e["statement"])]
    rng = random.Random(f"{b['name']}:{block}:{len(b.get('decoys') or [])}:{b['created']}")
    for i in rng.sample(pool, len(pool)):
        e = index.entries[i]
        made = [(name, st) for kind, name, st in dedupe.exam_items(e, rng.randrange(10 ** 6)) if kind in ("simple", "substitution")
                and len(st) <= 200 and "|" not in st]
        if not made:
            continue
        name, st = rng.choice(made)
        st = dedupe.human(st)
        found = [a for L in dedupe.analyze_many([(st, None, "x", True)], workers=1) for a in L]
        others = [h for h in dedupe.lineup([h for h in dedupe.compare(index, st, found, [float(index.value[i])]) if h.level != "block"],
                                           dedupe.LINEUP - 1) if h.src != e["src"]]
        rows = [{"src": h.src, "level": "adjudicate", "statement": " ".join(h.statement.split())[:700], "why": h.why[:300]} for h in others]
        rows.insert(rng.randrange(len(rows) + 1), {"src": e["src"], **({"title": e["title"]} if e.get("title") else {}), "level": "adjudicate",
                                                   "statement": " ".join(e["statement"].split())[:700], "why": "a similar problem"})
        taken = [int(ID_RE.match(q["id"]).group(1)) for q in all_problems() if ID_RE.match(str(q.get("id")))] or [0]
        return {"id": f"ib-{max(taken) + rng.randrange(1, 6):04d}", "kind": "definite", "statement": st, "answer": e["answer"],
                "verification": {"var": "x"}, "meta": {"audience": b["spec"].get("audience") or "college"},
                "checks": {"novelty": {"lineup": rows}}, "decoy": {"src": e["src"], "title": e.get("title") or e["src"], "disguise": name}}
    raise ReviewStop("the bank holds no problem fit to be a decoy")


def run_decoy(b: dict, block: str, args) -> bool:
    """One blind session on a decoy; records the outcome in the batch file. True when the session recognized it."""
    p = make_decoy(b, block)
    sid, brief = str(uuid.uuid4()), brief_text(block)
    box = build_sandbox(p, sid)
    try:
        events = run_session(box, sid, blind_packet(p), BLIND_SCHEMA, brief, args.effort, False, args.timeout_min,
                             REVIEW_MODEL, search=True)
    finally:
        shutil.rmtree(box, ignore_errors=True)
    REVIEW_LOGS.mkdir(parents=True, exist_ok=True)
    with open(REVIEW_LOGS / f"decoy-{b['name']}-{block}-{sid}.jsonl", "w") as f:
        f.writelines(json.dumps(e) + "\n" for e in events)
    voids, info = audit_events(events, sid, REVIEW_MODEL)
    out = next(e for e in reversed(events) if e.get("type") == "result").get("structured_output")
    if bad := voids or _check_output(out, BLIND_SCHEMA):
        raise ReviewStop(f"the first session of this run was unusable: {'; '.join(bad)}")
    b = load_batch(b["name"])
    b.setdefault("decoys", []).append({"block": block, "date": dt.datetime.now().isoformat(timespec="seconds"), **p["decoy"],
                                       "statement": p["statement"], "caught": out["already_known"], "named": out["known_problem"],
                                       "session_id": sid, "cost_usd_estimate": info["cost_usd_estimate"]})
    save(batch_path(b["name"]), b)
    return out["already_known"]


def decoy_due(b: dict, block: str) -> bool:
    return block in ("novelty_review", "final_audit") and b["spec"]["count"] >= DECOY_MIN_BATCH \
        and not any(d["block"] == block and d["caught"] for d in b.get("decoys") or [])


def decoys_first(ids: list[str], args) -> bool:
    """Run the decoy that each batch in this run still owes. False when one was missed: then nothing is reviewed."""
    names = dict.fromkeys(str((load(PROBLEMS / f"{i}.yaml") if (PROBLEMS / f"{i}.yaml").exists() else {}).get("batch") or "") for i in ids)
    for b in [load_batch(n) for n in names if BATCH_RE.match(n) and batch_path(n).exists()]:
        if not decoy_due(b, args.block):
            continue
        missed = decoy_misses(b)
        if missed >= 2 and missed > (b.get("decoys_accepted") or 0):
            if not args.retry:
                sys.exit(f"batch {b['name']} is stopped: its reviewers missed {missed} hidden decoys. Tell the user; only they can "
                         "continue it (--retry)")
            b["decoys_accepted"] = missed
            save(batch_path(b["name"]), b)
        if not run_decoy(b, args.block, args):
            print(f"batch {b['name']}: a hidden decoy, a known problem in disguise, was called new, so nothing was reviewed. "
                  f"See `decoys` in the batch file, then `ibee next {b['name']}`", file=sys.stderr)
            return False
        print(f"batch {b['name']}: hidden decoy caught")
    return True


# ---------------------------------------------------------------- late rulings
def rule_late(pid: str, args) -> str:
    """One short session that rules on the possible matches found after p's reviews, and on nothing else."""
    path = PROBLEMS / f"{pid}.yaml"
    p = load(path)
    new = unruled(p)
    if not review_ok(p)[0] or not new:
        print(f"{pid}: no possible match is waiting for a ruling", file=sys.stderr)
        return "refused"
    shown = {**p, "checks": {"novelty": {"lineup": new}}}
    sid, brief, h = str(uuid.uuid4()), brief_text("late_ruling"), content_hash(p)
    attempt = {"block": "late_ruling", "date": dt.datetime.now().isoformat(timespec="seconds"), "session_id": sid, "content_hash": h}
    packet = "\n".join([f"Problem {pid} has already been reviewed. Since then the bank of known problems grew, and the matching engine "
                        "found new possible matches.", "", f"Statement ({p.get('kind')}): {p.get('statement')}", "",
                        f"Answer: {p.get('answer')}", "Solution:", str(p.get("solution")), "", "Rule on each of these known problems:",
                        *(f"  {k}. [{x.get('title') or x['src']}] {x['statement']}\n     {x['why']}" for k, x in enumerate(new, 1))])
    box = build_sandbox(p, sid)
    try:
        events = run_session(box, sid, packet, LATE_SCHEMA, brief, args.effort, False, args.timeout_min, REVIEW_MODEL, search=True)
    except ReviewStop as e:
        p.setdefault("review_attempts", []).append({**attempt, "outcome": "error", "reasons": [str(e)]})
        save(path, p)
        raise
    finally:
        shutil.rmtree(box, ignore_errors=True)
    REVIEW_LOGS.mkdir(parents=True, exist_ok=True)
    with open(REVIEW_LOGS / f"{pid}-late_ruling-{sid}.jsonl", "w") as f:
        f.writelines(json.dumps(e) + "\n" for e in events)
    voids, info = audit_events(events, sid, REVIEW_MODEL)
    out = next(e for e in reversed(events) if e.get("type") == "result").get("structured_output")
    errs = [] if voids else _check_output(out, LATE_SCHEMA) or ruling_errors(shown, out)
    if voids or errs:
        outcome = "void" if voids else "invalid"
        p.setdefault("review_attempts", []).append({**attempt, "outcome": outcome, "reasons": voids or errs})
        save(path, p)
        print(f"{pid}: late_ruling {outcome.upper()}: {'; '.join(voids or errs)}", file=sys.stderr)
        return outcome
    p.setdefault("late_rulings", []).append({"by": f"{ROLE_FOR['late_ruling']}-{p.get('batch') or 'adhoc'}", "content_hash": h,
                                             "date": dt.date.today().isoformat(), "rulings": named_rulings(shown, out["rulings"]),
                                             "runner": {"session_id": sid, "brief": "late", "model": info["model"], "audit": "clean",
                                                        "cost_usd_estimate": info["cost_usd_estimate"]}})
    p.setdefault("review_attempts", []).append({**attempt, "outcome": "written"})
    save(path, p)
    print(f"{pid}: ruled on {len(new)} new possible match(es): " + (": ".join(r) if (r := rejection(p)) else "none is the same problem"))
    return "written"


# ---------------------------------------------------------------- sealed difficulty rater
# A third sealed session rates difficulty, time, shock and techniques from the statement alone (blind), then
# sees the stored answer only (reveal). It never sees the author's metadata or solution, so the same code rates
# database problems and the calibration benchmark (`calib rate`) under identical conditions.
CALIBRATION_FILE = Path(os.environ.get("IBEE_CALIBRATION")  # fitted correction for the rater's raw times
                        or ROOT / "harness" / "calibration.json")


def build_rater_sandbox(sid: str) -> Path:
    box = sandbox_dir() / sid
    shutil.rmtree(box, ignore_errors=True)
    box.mkdir(parents=True)
    for s in RATER_SKILLS:
        shutil.copytree(ROOT / ".claude" / "skills" / s, box / "skills" / s, ignore=shutil.ignore_patterns(NOT_FOR_RATER))
    wrapper(box / "py")
    return box


def rater_sandbox_hash() -> str:
    """Fingerprint of everything the rater reads (brief + skills): ratings under different rubrics differ."""
    h = hashlib.sha256((BRIEFS / "rater.md").read_bytes())
    for s in RATER_SKILLS:
        for f in sorted((ROOT / ".claude" / "skills" / s).rglob("*")):
            if f.is_file() and f.name != NOT_FOR_RATER:
                h.update(str(f.relative_to(ROOT)).encode())
                h.update(f.read_bytes())
    return h.hexdigest()[:12]


def rater_blind_packet(p: dict) -> str:
    """Statement, kind, variable and audience only: no id, round, source, metadata or solution."""
    v = p.get("verification") or {}
    lines = ["Phase 1 of 2 (blind).", "",
             f"Statement ({p.get('kind')}; audience {(p.get('meta') or {}).get('audience') or 'college'}; "
             f"variable {v.get('var', 'x')}):", str(p.get("statement")), ""]
    try:
        unsafe = instability_reasons(p)
    except Exception:  # noqa: BLE001 - a problem the probe cannot parse just gets no warning
        unsafe = []
    if unsafe:
        lines += [f"If you check your answer numerically, do not do it at the printed size: {'; '.join(unsafe)}.", ""]
    lines += ["Solve it as a contestant would and rate it, as your brief says"
              + (" (record an antiderivative in answer_sympy)" if p.get("kind") == "indefinite" else "")
              + ". You see the stored answer only in phase 2. Reply with the JSON."]
    return "\n".join(lines)


def rater_reveal_packet(p: dict, agreement: str) -> str:
    return "\n".join([
        "Phase 2 of 2 (reveal). Your blind answer and ratings are recorded.", "",
        f"Stored answer: {p.get('answer')}", "",
        f"Code compared your blind answer with the stored one: {AGREEMENT_TEXT[agreement]}", "",
        "Give your final ratings. Change a rating only where the reveal shows your blind route was wrong or "
        "missed something (for example, the answer shows a step you did not see), and say why in "
        "revision_reason. Reply with the JSON."])


def run_rating(p: dict, effort: str, timeout_min: float, log_dir: Path, log_stem: str) -> dict:
    """One sealed rating session, shared by `review-run --block difficulty_review` and `calib rate`.
    Returns {"outcome": written|void|invalid, "reasons": [...], "session_id", "record"}. Raises ReviewStop."""
    sid = str(uuid.uuid4())
    brief = brief_text("difficulty_review")
    start = time.monotonic()
    box = build_rater_sandbox(sid)
    logs = []
    res = {"session_id": sid, "reasons": []}
    try:
        ev1 = run_session(box, sid, rater_blind_packet(p), RATE_BLIND_SCHEMA, brief, effort, False, timeout_min,
                          RATER_MODEL)
        logs.append(ev1)
        voids, info1 = audit_events(ev1, sid, RATER_MODEL)
        if voids:
            return {**res, "outcome": "void", "reasons": voids}
        blind = next(e for e in reversed(ev1) if e.get("type") == "result").get("structured_output")
        if errs := _check_output(blind, RATE_BLIND_SCHEMA):
            return {**res, "outcome": "invalid", "reasons": [f"blind phase: {e}" for e in errs]}
        agreement, note = blind_agreement(p, blind["answer_sympy"] if blind["solved"] else "")
        ev2 = run_session(box, sid, rater_reveal_packet(p, agreement), RATE_FINAL_SCHEMA, brief, effort, True,
                          timeout_min, RATER_MODEL)
        logs.append(ev2)
        voids, info2 = audit_events(ev2, sid, RATER_MODEL)
        if voids:
            return {**res, "outcome": "void", "reasons": voids}
        out = next(e for e in reversed(ev2) if e.get("type") == "result").get("structured_output")
        if errs := _check_output(out, RATE_FINAL_SCHEMA):
            return {**res, "outcome": "invalid", "reasons": [f"reveal phase: {e}" for e in errs]}
    finally:
        shutil.rmtree(box, ignore_errors=True)
        if logs:
            log_dir.mkdir(parents=True, exist_ok=True)
            with open(log_dir / f"{log_stem}-{sid}.jsonl", "w") as f:
                for phase, evs in enumerate(logs, 1):
                    f.write(json.dumps({"phase": phase}) + "\n")
                    f.writelines(json.dumps(e) + "\n" for e in evs)
    techs = lambda t: [x.strip() for x in str(t).split(",") if x.strip()]  # noqa: E731
    record = {"est_time_sec": out["est_time_sec"], "difficulty": out["difficulty"],
              "shock_factor": out["shock_factor"], "techniques": techs(out["techniques"]),
              "recognized_source": out["recognized_source"].strip(), "confidence": out["confidence"],
              "revision_reason": out["revision_reason"].strip(), "date": dt.date.today().isoformat(),
              "runner": {"session_id": sid, "brief": "rater",
                         "brief_hash": hashlib.sha256(brief.encode()).hexdigest()[:12],
                         "rubric_hash": rater_sandbox_hash(), "model": info2["model"], "cli": info2["cli"],
                         "effort": effort, "audit": "clean",
                         "blind": {"solved": blind["solved"], "answer": blind["answer_latex"],
                                   "answer_sympy": blind["answer_sympy"], "agreement": agreement,
                                   "agreement_note": note, "route": blind["route"],
                                   "est_time_sec": blind["est_time_sec"], "difficulty": blind["difficulty"],
                                   "shock_factor": blind["shock_factor"], "techniques": techs(blind["techniques"]),
                                   "anchors_compared": blind["anchors_compared"],
                                   "recognized_source": blind["recognized_source"].strip(),
                                   "confidence": blind["confidence"]},
                         "denied_tools": info1["denied"] + info2["denied"],
                         "turns": (info1["turns"] or 0) + (info2["turns"] or 0),
                         "cost_usd_estimate": session_cost(info1, info2),
                         "duration_sec": round(time.monotonic() - start)}}
    return {**res, "outcome": "written", "record": record}


def rating_due(p: dict, retry: bool = False) -> bool:
    """The machine checks pass, there is no current rating, and the runs have not failed too often."""
    d = p.get("difficulty_review") or {}
    v = p.get("verification") or {}
    if d and not _stale(d, p) or v.get("input_hash") != input_hash(p) or not p.get("checks") or machine_reasons(p):
        return False
    return retry or _failed_runs(p, "difficulty_review") < MAX_REVIEW_FAILS


def rating_ok(p: dict) -> tuple[bool, str]:
    """A current, clean difficulty rating from its own session (not the author's or either reviewer's)."""
    d = p.get("difficulty_review") or {}
    if not d:
        return False, "difficulty_review missing (`ibee review-run <id> --block difficulty_review`)"
    run = d.get("runner") or {}
    if run.get("audit") != "clean" or not UUID_RE.match(str(run.get("session_id") or "")) \
            or run.get("brief") != "rater" or "blind" not in run:
        return False, "difficulty_review has an incomplete or unclean runner record"
    others = {p.get("author_session")} | {((p.get(b) or {}).get("runner") or {}).get("session_id")
                                          for b in ("novelty_review", "final_audit")}
    if run["session_id"] in others - {None, ""}:
        return False, "the rater needs its own session, not the author's or a reviewer's"
    if _stale(d, p):
        return False, "difficulty_review rated a different statement/answer (content hash mismatch)"
    return True, "ok"


def _calibration() -> dict:
    return json.loads(CALIBRATION_FILE.read_text()) if CALIBRATION_FILE.exists() else {}


def rubrics_covered() -> set[str]:
    """Rater rubric hashes the fitted correction applies to: the one it was fitted under, plus later edits to the
    rater's skills recorded as rating-neutral with `calib neutral` (no refit)."""
    c = _calibration()
    return ({c.get("rubric")} | {e.get("rubric") for e in c.get("rubric_equivalent") or []}) - {None}


def calibrated_time(raw: float) -> tuple[float, bool]:
    """(time, calibrated?) for a rater's raw est_time_sec: the fitted correction if there is one, else raw."""
    c = _calibration()
    if "alpha" not in c:
        return float(raw), False
    return float(math.exp(c["alpha"]) * float(raw) ** c["beta"]), True


def time_band() -> float:
    """The factor beyond which a meta time disagrees with the rater's calibrated time: the edge of the rater's own
    80% band (its typical error, from the fitted correction), or RATING_TIME_OFF before there is one."""
    f = _calibration().get("rater_error_factor")
    return f ** RATING_BAND_Z if f else RATING_TIME_OFF


def calibrated_d(raw: float) -> tuple[float, bool]:
    """(D, corrected?) for a rater's raw difficulty: the fitted shift onto the research bank's scale if there is one
    (the rater runs low at the top of the scale), else raw."""
    m = _calibration().get("d_map")
    if not m:
        return float(raw), False
    return float(m["a"] + m["b"] * float(raw)), True


def rating_disagreement(p: dict) -> list[str]:
    """Where a current rating and the author's metadata disagree beyond the thresholds (empty if they agree)."""
    d, m = p.get("difficulty_review") or {}, p.get("meta") or {}
    if not d or _stale(d, p):
        return []
    out = []
    t, cal = calibrated_time(d["est_time_sec"])
    w = time_band()
    est = m.get("est_time_sec")
    if isinstance(est, (int, float)) and est > 0 and not 1 / w <= t / est <= w:
        how = (f"calibrated, 80% band {t / w:.0f}-{t * w:.0f}s" if w != RATING_TIME_OFF else "calibrated") if cal \
            else "raw, uncalibrated"
        out.append(f"time: rater {t:.0f}s ({how}) vs meta {est}s")
    dc, corr = calibrated_d(d["difficulty"])
    dm = m.get("difficulty")
    if isinstance(dm, (int, float)) and abs(dc - dm) >= RATING_D_OFF:
        out.append(f"difficulty: rater D{d['difficulty']:g}" + (f" (corrected D{dc:.1f})" if corr else "")
                   + f" vs meta D{dm:g}")
    return out


def rate_one(pid: str, args) -> str:
    path = PROBLEMS / f"{pid}.yaml"
    p = load(path)
    if not rating_due(p, args.retry):
        d = p.get("difficulty_review") or {}
        st, why = problem_state(pid)
        print(f"{pid}: " + ("already rated (a changed statement or answer voids the rating)" if d and not _stale(d, p)
                            else f"not ready for a rating (state {st}{': ' + why if why else ''})" if st != "review-stuck"
                            else f"difficulty_review: {MAX_REVIEW_FAILS} sealed runs were voided or invalid; find out "
                                 f"why, then `ibee review-run {pid} --block difficulty_review --retry`"), file=sys.stderr)
        return "refused"
    h = content_hash(p)
    attempt = {"block": "difficulty_review", "date": dt.datetime.now().isoformat(timespec="seconds"),
               "content_hash": h}
    try:
        res = run_rating(p, args.effort, args.timeout_min, REVIEW_LOGS, f"{pid}-difficulty_review")
    except ReviewStop as e:
        q = load(path)
        q.setdefault("review_attempts", []).append({**attempt, "outcome": "error", "reasons": [str(e)]})
        save(path, q)
        raise
    attempt["session_id"] = res["session_id"]
    q = load(path)
    if res["outcome"] == "written" and content_hash(q) != h:
        res = {**res, "outcome": "void", "reasons": ["the problem's statement or answer changed during the rating"]}
    if res["outcome"] != "written":
        q.setdefault("review_attempts", []).append({**attempt, "outcome": res["outcome"], "reasons": res["reasons"]})
        save(path, q)
        print(f"{pid}: difficulty_review {res['outcome'].upper()}: {'; '.join(res['reasons'])}", file=sys.stderr)
        return res["outcome"]
    q["difficulty_review"] = {"by": f"{ROLE_FOR['difficulty_review']}-{q.get('batch') or 'adhoc'}",
                              **res["record"], "content_hash": h}
    q.setdefault("review_attempts", []).append({**attempt, "outcome": "written"})
    save(path, q)
    r = res["record"]
    flags = rating_disagreement(q)
    print(f"{pid}: difficulty_review D{r['difficulty']:g}, {r['est_time_sec']}s, shock {r['shock_factor']}; blind "
          f"answer {r['runner']['blind']['agreement']}; session {res['session_id'][:8]}"
          + (f"; disagrees with meta: {'; '.join(flags)}" if flags else ""))
    return "written"


def _acquire_lock() -> Path:
    lock = sandbox_dir().with_name(sandbox_dir().name + ".lock")
    lock.parent.mkdir(parents=True, exist_ok=True)
    for _ in range(2):
        try:
            fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            os.write(fd, str(os.getpid()).encode())
            os.close(fd)
            shutil.rmtree(sandbox_dir(), ignore_errors=True)  # folders left by a run that died
            return lock
        except FileExistsError:
            try:
                os.kill(int(lock.read_text().strip() or 0), 0)
                sys.exit(f"another review-run is active (pid {lock.read_text().strip()}); one review-run at a time")
            except (ProcessLookupError, ValueError):
                lock.unlink(missing_ok=True)  # stale lock from a run that died
    sys.exit("could not take the review lock")


MAX_JOBS = 4


def _review_worker(pid: str, block: str, argd: dict) -> tuple[str, str | None]:
    """One sealed review in a worker process (its own main thread, so the SIGALRM timeouts work). Returns
    (outcome, None), or ("stopped", why) on a ReviewStop: plain values, so nothing custom crosses processes."""
    try:
        return review_one(pid, block, argparse.Namespace(**argd)), None
    except ReviewStop as e:
        return "stopped", str(e)


def _run_parallel(ids: list[str], args) -> tuple[Counter, str | None]:
    """Run up to args.jobs sealed sessions at once, one problem each. On a stop (usage limit, CLI failure)
    no new session starts; the running ones finish and keep what they wrote."""
    import concurrent.futures as cf
    import multiprocessing
    outcomes, stopped = Counter(), None
    argd = {k: v for k, v in vars(args).items() if k != "fn"}
    with cf.ProcessPoolExecutor(max_workers=min(args.jobs, len(ids)),
                                mp_context=multiprocessing.get_context("spawn")) as ex:
        futs = [ex.submit(_review_worker, pid, args.block, argd) for pid in ids]
        for f in cf.as_completed(futs):
            if f.cancelled():
                continue
            outcome, why = f.result()
            if why is None:
                outcomes[outcome] += 1
                continue
            stopped = stopped or why
            for g in futs:
                g.cancel()  # only sessions that have not started yet
    return outcomes, stopped


def cmd_review_run(args):
    if args.batch and args.block == "difficulty_review":
        b = load_batch(args.batch)
        ids = [pid for _, _, pid, _, _ in slot_states(b)
               if (PROBLEMS / f"{pid}.yaml").exists() and rating_due(load(PROBLEMS / f"{pid}.yaml"), args.retry)]
        if not ids:
            sys.exit(f"batch {args.batch} has no problem waiting for a difficulty rating")
    elif args.batch:
        b = load_batch(args.batch)
        want = {"novelty_review": "review-1", "final_audit": "review-2", "late_ruling": "late-ruling"}[args.block]
        ids = [pid for _, _, pid, st, why in slot_states(b)
               if st == want or (args.retry and st == "review-stuck" and why.startswith(args.block))]
        if not ids:
            sys.exit(f"batch {args.batch} has no problem waiting for {args.block}; see `ibee next {args.batch}`")
    else:
        ids = args.ids
    if not 1 <= args.jobs <= MAX_JOBS:
        sys.exit(f"--jobs must be 1-{MAX_JOBS}")
    lock = _acquire_lock()
    outcomes, stopped = Counter(), None
    try:
        if not decoys_first(ids, args):
            sys.exit(1)
        if args.jobs == 1 or len(ids) == 1:
            for pid in ids:
                outcomes[review_one(pid, args.block, args)] += 1
        else:  # every problem still gets its own fresh session; up to --jobs of them run at once
            outcomes, stopped = _run_parallel(ids, args)
    except ReviewStop as e:
        stopped = str(e)
    finally:
        lock.unlink(missing_ok=True)
        shutil.rmtree(sandbox_dir(), ignore_errors=True)
    if stopped:
        print(f"stopped: {stopped}. Problems already reviewed keep their reviews; run the same command again later.",
              file=sys.stderr)
        sys.exit(2)
    print(f"-- {args.block}: " + ", ".join(f"{n} {k}" for k, n in outcomes.items()))
    if set(outcomes) - {"written"}:
        sys.exit(1)


def cmd_review_stats(_args):
    """How the sealed reviews are going: provenance, blind agreement, voids, reviewer agreement."""
    ps = all_problems() + [load(a) for a in sorted(ARCHIVE.glob("ib-*.yaml"))]
    kinds, agree, verdicts, attempts, pairs = Counter(), Counter(), Counter(), Counter(), []
    for p in ps:
        for block in ("novelty_review", "final_audit"):
            b = p.get(block) or {}
            if not _filled(b):
                continue
            kinds["legacy" if b.get("legacy") else "runner" if b.get("runner") else "other"] += 1
            verdicts[f"{block} {b.get('verdict')}"] += 1
            if b.get("runner"):
                agree[(b["runner"].get("blind") or {}).get("agreement", "?")] += 1
        for a in p.get("review_attempts") or []:
            attempts[a.get("outcome")] += 1
        r, f = p.get("novelty_review") or {}, p.get("final_audit") or {}
        if _valid_score(r) and _valid_score(f):
            pairs.append((r["novelty_score"], f["novelty_score"]))
    print("reviews by provenance: " + (", ".join(f"{n} {k}" for k, n in kinds.items()) or "none"))
    print("blind answer vs stored: " + (", ".join(f"{n} {k}" for k, n in agree.items()) or "no runner reviews yet"))
    if agree:
        checked = agree["agree"] + agree["disagree"]
        print(f"  disagreement rate: {agree['disagree'] / checked:.0%} of {checked} compared" if checked else "")
    print("verdicts: " + (", ".join(f"{n} {k}" for k, n in sorted(verdicts.items())) or "none"))
    print("runner attempts: " + (", ".join(f"{n} {k}" for k, n in attempts.items()) or "none"))
    if pairs:
        same = sum(a == b for a, b in pairs)
        print(f"reviewer scores: {same}/{len(pairs)} identical, mean |difference| "
              f"{sum(abs(a - b) for a, b in pairs) / len(pairs):.2f}")
    rated = [p for p in all_problems() if (p.get("difficulty_review") or {}).get("runner")]
    if rated:
        ok = sum(rating_ok(p)[0] for p in rated)
        rb = Counter(((p["difficulty_review"]["runner"].get("blind") or {}).get("agreement", "?")) for p in rated)
        flagged = [(p["id"], rating_disagreement(p), bool((p.get("meta") or {}).get("calibration_note"))) for p in rated]
        flagged = [(pid, f, noted) for pid, f, noted in flagged if f]
        logs = [math.log(calibrated_time(p["difficulty_review"]["est_time_sec"])[0] / p["meta"]["est_time_sec"])
                for p in rated if isinstance((p.get("meta") or {}).get("est_time_sec"), (int, float))
                and p["meta"]["est_time_sec"] > 0]
        dd = [calibrated_d(p["difficulty_review"]["difficulty"])[0] - p["meta"]["difficulty"] for p in rated
              if isinstance((p.get("meta") or {}).get("difficulty"), (int, float))]
        print(f"difficulty ratings: {len(rated)} ({ok} current and clean); blind answer "
              + ", ".join(f"{n} {k}" for k, n in rb.items())
              + (f"; recognized {sum(bool(p['difficulty_review'].get('recognized_source')) for p in rated)}"))
        if logs:
            print(f"  rater time / meta time: median factor {math.exp(sorted(logs)[len(logs) // 2]):.2f}"
                  + (" (raw: no calibration fitted yet)" if not CALIBRATION_FILE.exists() else ""))
        if dd:
            print(f"  rater D{' (corrected)' if 'd_map' in _calibration() else ''} - meta D: mean "
                  f"{sum(dd) / len(dd):+.2f}, |diff| >= {RATING_D_OFF}: "
                  f"{sum(abs(x) >= RATING_D_OFF for x in dd)}")
        for pid, f, noted in flagged:
            print(f"  disagrees: {pid}{' (explained in meta.calibration_note)' if noted else ''}: {'; '.join(f)}")
        if CALIBRATION_FILE.exists():
            fitted = json.loads(CALIBRATION_FILE.read_text()).get("rubric")
            covered, now = rubrics_covered(), rater_sandbox_hash()
            other = sum(p["difficulty_review"]["runner"].get("rubric_hash") not in covered for p in rated)
            if now not in covered or other:
                print(f"  the time correction was fitted under rubric {fitted}; the rubric is now {now}, and {other} "
                      f"rating(s) used one it does not cover. After editing the rubric skills, refit: `calib rate "
                      f"--split train`, then `calib calibrate`; or, if the edit cannot change how the rater rates, "
                      f"record that with `calib neutral --reason \"...\"`.")


# ---------------------------------------------------------------- render
def _tex_quotes(s: str) -> str:
    """Straight double quotes as printed quotation marks: LaTeX sets every " as a closing one. The accent \\" stays."""
    s = re.sub(r'(^|[\s(\[{~-])"(?=\S)', r"\1``", s)
    return re.sub(r'(?<!\\)"', "''", s)


def _tex_escape(s: str) -> str:
    return _tex_quotes(s).replace("&", r"\&").replace("%", r"\%").replace("#", r"\#").replace("_", r"\_")


def _top_level(s: str) -> list[tuple[int, str]]:
    """The LaTeX tokens of `s` that stand outside every brace, \\left...\\right and environment, with their positions."""
    out, depth = [], 0
    for m in re.finditer(r"\\[A-Za-z]+|\\.|[^\\]", s, re.S):
        t = m.group()
        if t in ("}", r"\right", r"\end"):
            depth -= 1
        if depth == 0:
            out.append((m.start(), t))
        if t in ("{", r"\left", r"\begin"):
            depth += 1
    return out


def statement_lines(stmt: str) -> list[list[str]]:
    """The ways to set a statement: on one line, with its condition ("where ...", "x > 0") on a second line, and with
    the condition itself in two. The template takes the first that fits. Nothing in the statement changes but the breaks."""
    ways = [[stmt]]
    quad = next((i for i, t in _top_level(stmt) if t in (r"\quad", r"\qquad")), None)
    if quad is None or not stmt[:quad].strip():
        return ways
    main, cond = stmt[:quad].rstrip(), re.sub(r"^(?:\\q?quad\b|\s)+", "", stmt[quad:])
    if not cond:
        return ways
    ways.append([main, cond])
    top = _top_level(cond)
    cuts = [i + 1 for i, t in top if t == "," and re.match(r"\s*\\(?:[ ;]|q?quad\b|text\b)", cond[i + 1:])]      # between two conditions
    for i, t in top:                                                                                           # after a run of words
        if t == r"\text" and (m := re.match(r"\\text\{([^{}]*)\}", cond[i:])) and len(m.group(1).strip()) >= 12:
            cuts.append(i + m.end())
    size = lambda s: len(re.sub(r"\\[A-Za-z]+|\\.|[{}^_\s]", "", re.sub(r"\\text\{([^{}]*)\}", lambda m: m.group(1).replace(" ", "~"), s)))
    halves = [(cond[:c].rstrip(), re.sub(r"^(?:\\q?quad\b|\\[ ;]|\s)+", "", cond[c:])) for c in cuts]
    if halves := [h for h in halves if h[1].strip(" .,")]:
        first, second = min(halves, key=lambda h: max(map(size, h)))
        ways.append([main, first, re.sub(r"^\\text\{\s+", r"\\text{", second)])
    return ways


def _layouts(stmt: str, centered: bool) -> str:
    """The template's \\layout calls for every way to set the statement."""
    env, tab = ("gathered", "") if centered else ("aligned", "&")
    return "".join("\\layout{" + (w[0] if len(w) == 1 else f"\\begin{{{env}}}{'' if centered else '[t]'}" + r"\\[6pt]".join(tab + x for x in w)
                                   + f"\\end{{{env}}}") + "}" for w in statement_lines(stmt))


def _key_item(p: dict, solutions: bool, meta: bool, fit: bool = False) -> str:
    """One answer-key entry: boxed answer, then the metadata line and the solution. `fit` (live decks, whose pages are
    narrow for their type) moves a condition to its own line when the statement is too wide for one."""
    m = p.get("meta") or {}
    stmt = str(p["statement"]).strip()
    tags = (f"\\metaline{{{p['id']}}}{{{m.get('difficulty')}}}{{{m.get('shock_factor')}}}"
            f"{{{m.get('est_time_sec')}}}{{{_tex_escape(', '.join(m.get('techniques') or []))}}}"
            f"{{{_tex_escape(', '.join(m.get('flavor') or []))}}}") if meta else ""
    sol = f"\n\n{_tex_quotes(str(p.get('solution', '')).strip())}" if solutions else ""
    if p.get("correct_choice"):
        sol = f" \\quad \\textbf{{Choice: ({p['correct_choice']})}}" + sol
    plus_c = " + C" if p.get("kind") == "indefinite" else ""
    answer = f"\\boxed{{{str(p['answer']).strip()}}}{plus_c}"
    # after a condition ("..., x > 0") an equals sign would read as part of the condition
    printed = f"\\keystatement{{{_layouts(stmt, False)}}}" if fit and len(statement_lines(stmt)) > 1 else f"$\\displaystyle {stmt}$"
    head = (f"{printed}\\\\[6pt]\\textbf{{Answer:}} $\\displaystyle {answer}$" if re.search(r"\\q?quad|\\text\b", stmt)
            else f"$\\displaystyle {stmt} = {answer}$")
    return f"\\needspace{{9\\baselineskip}}\n\\item {head}\n\n{tags}{sol}"


def _key_list(items: list[str], label: str, heading: str = "") -> str:
    """A numbered part of a live deck's key, under its heading if it has one."""
    head = f"\\par\\needspace{{13\\baselineskip}}\\medskip\n{{\\large\\bfseries {heading}}}\n" if heading else ""
    return f"{head}\\begin{{enumerate}}[label=\\textbf{{{label}}}, itemsep=10pt]\n" + "\n\n".join(items) + "\n\\end{enumerate}"


def _live_slide(label: str, p: dict, limit: float | None = None) -> str:
    """One projected slide. The corner shows the round's time limit (never the problem's estimate)."""
    corner = f"time limit {int(limit) // 60}:{int(limit) % 60:02d}" if limit else ""
    return f"\\liveproblem{{{label}}}{{{_layouts(str(p['statement']).strip(), True)}}}{{{corner}}}"


def render(title: str, ps: list[dict], style: str, out_stem: str, subtitle: str = "",
           solutions: bool = True, meta: bool = True, compile_pdf: bool = True,
           folder: str | None = None, spares: list[dict] | None = None, time_limit: float | None = None,
           groups: int | None = None, matches: int | None = None) -> Path:
    """Render into tests_out/<folder>/ (one folder per test; folder defaults to out_stem).

    Live decks show `time_limit` as the clock and open each of `groups` or `matches` equal parts with a divider slide. Groups number
    the problems straight through; every match starts again at Problem 1, on its slides and in the key. `spares` come after the main
    problems as Backup 1, 2, ... slides, with their own key section after the main key. Other styles do not render spares."""
    out_dir = OUT / (folder or out_stem)
    tpl = (TEMPLATES / f"{style}.tex").read_text()
    spares = spares if style == "live" else []
    probs, keys = [], []
    parts = matches or groups
    size = len(ps) // parts if parts else len(ps)
    for i, p in enumerate(ps, 1):
        if style == "live":
            part, k = (i - 1) // size + 1, (i - 1) % size + 1
            first = 1 if matches else i
            if parts and k == 1:
                probs.append(f"\\groupdivider{{{'Match' if matches else 'Group'} {part}}}"
                             + (f"{{Problems {first}--{first + size - 1}}}" if size > 1 else f"{{Problem {first}}}"))
            probs.append(_live_slide(f"Match {part}, Problem {k}" if matches else f"Problem {i}", p, time_limit))
        else:
            item = f"\\item $\\displaystyle {str(p['statement']).strip()}$"
            if p.get("choices"):  # multiple choice (FAMAT/MAΘ style): LaTeX math strings, rendered (A)...
                opts = " \\hfill ".join(f"\\textbf{{({chr(65 + j)})}} ${c}$" for j, c in enumerate(p["choices"]))
                item += f"\\par\\vspace{{4pt}}{{\\small {opts}}}"
            probs.append(item)
        keys.append(_key_item(p, solutions, meta, fit=style == "live"))
    spare_key = ""
    if spares:
        probs.append("\\backupdivider")
        probs += [_live_slide(f"Backup {j}", p, time_limit) for j, p in enumerate(spares, 1)]
        spare_key = _key_list([_key_item(p, solutions, meta, fit=True) for p in spares], "B\\arabic*.", "Backup problems")
    answers = "\n\n".join(keys)
    if style == "live":
        answers = "\n".join(_key_list(keys[j:j + size], "\\arabic*.", f"Match {j // size + 1}") for j in range(0, len(ps), size)) if matches \
            else _key_list(keys, "\\arabic*.")
    sheet = "\n".join(f"{i} & & & & & \\\\ \\hline" for i in range(1, len(ps) + 1))
    tex = (tpl.replace("<<SHEET>>", sheet).replace("<<STEM>>", _tex_escape(out_stem))
              .replace("<<TITLE>>", _tex_escape(title)).replace("<<SUBTITLE>>", _tex_escape(subtitle))
              .replace("<<PROBLEMS>>", "\n".join(probs)).replace("<<ANSWERS>>", answers)
              .replace("<<SPARE_KEY>>", spare_key))
    out_dir.mkdir(parents=True, exist_ok=True)
    if style == "calibration":
        fb = out_dir / f"{out_stem}-feedback.yaml"
        if not fb.exists():
            lines = ["# Calibration feedback — fill in, then: .venv/bin/python harness/ibee.py feedback-import " + str(fb.name),
                     "# time_sec: seconds you needed (omit if not attempted); difficulty 1-10; shock 1-5; rating (quality) 1-5",
                     "# status: approved | rejected (optional); comment: free text", "by: user", "problems:"]
            for i, p in enumerate(ps, 1):
                lines += [f"  - id: {p['id']}   # problem {i}", "    time_sec:", "    difficulty:", "    shock:",
                          "    rating:", "    status:", "    comment: \"\""]
            fb.write_text("\n".join(lines) + "\n")
    tex_path = out_dir / f"{out_stem}.tex"
    tex_path.write_text(tex)
    if compile_pdf:
        # Build in a private scratch dir and swap the finished, validated PDF into place atomically,
        # so a PDF viewer (e.g. VS Code) never sees a half-written or missing file.
        build = out_dir / f".build-{out_stem}"
        shutil.rmtree(build, ignore_errors=True)
        build.mkdir()
        r = subprocess.run(["latexmk", "-pdf", "-interaction=nonstopmode", "-halt-on-error",
                            f"-outdir={build}", str(tex_path)], capture_output=True, text=True)
        built = build / f"{out_stem}.pdf"
        if r.returncode != 0 or not built.exists():
            tail = "\n".join(r.stdout.splitlines()[-30:])
            sys.exit(f"LaTeX failed for {tex_path} (build log in {build}):\n{tail}")
        problems = validate_pdf(built)
        if problems:
            sys.exit(f"rendered PDF failed validation ({built}): {'; '.join(problems)}")
        log = build / f"{out_stem}.log"
        boxes = overfull_boxes(log.read_text(errors="replace") if log.exists() else "", tex)
        (out_dir / f"{out_stem}.layout.json").write_text(json.dumps({"overfull": boxes}, indent=1) + "\n")
        for b in boxes:
            print(f"layout: overfull by {b['pt']:g}pt at {b['where']} (tex line {b['line']})", file=sys.stderr)
        final = out_dir / f"{out_stem}.pdf"
        os.replace(built, final)
        shutil.rmtree(build, ignore_errors=True)
        return final
    return tex_path


OVERFULL_MIN_PT = 2.0  # smaller overflows are invisible on the page


def overfull_boxes(log: str, tex: str) -> list[dict]:
    """Overfull boxes LaTeX reported, each placed at the slide or key entry its tex line belongs to, so the
    inspect step looks at those places only."""
    lines = tex.splitlines()
    marks = []  # (tex line, label) for every slide and key entry
    for n, ln in enumerate(lines, 1):
        if m := re.search(r"\\liveproblem\{([^}]*)\}", ln):
            marks.append((n, f"slide '{m.group(1)}'"))
        elif m := re.search(r"\\metaline\{([^}]*)\}", ln):
            marks.append((n, f"key entry {m.group(1)}"))
    out = []
    for m in re.finditer(r"Overfull \\[hv]box \(([\d.]+)pt too (?:wide|high)\)[^\n]*?lines? (\d+)", log):
        pt, line = float(m.group(1)), int(m.group(2))
        if pt < OVERFULL_MIN_PT:
            continue
        # a key entry's metaline sits after its \item line, so take the next mark when the box is on the item
        before = [lab for n, lab in marks if n <= line]
        after = [lab for n, lab in marks if n > line]
        where = before[-1] if before else "the problem list"
        if after and lines[line - 1].lstrip().startswith("\\item") and "key entry" in after[0]:
            where = after[0]
        out.append({"pt": round(pt, 1), "line": line, "where": where})
    return out


def validate_pdf(path: Path) -> list[str]:
    """Structural checks so we never hand over a PDF that viewers can't open."""
    errs = []
    data = path.read_bytes()
    if not data.startswith(b"%PDF-"):
        errs.append("missing %PDF header")
    if b"%%EOF" not in data[-1024:]:
        errs.append("missing %%EOF trailer (truncated?)")
    if shutil.which("pdfinfo"):
        r = subprocess.run(["pdfinfo", str(path)], capture_output=True, text=True)
        if r.returncode != 0 or "Pages:" not in r.stdout:
            errs.append(f"pdfinfo failed: {r.stderr.strip()[:200]}")
    if shutil.which("pdffonts"):
        r = subprocess.run(["pdffonts", str(path)], capture_output=True, text=True)
        rows = r.stdout.splitlines()[2:]
        unembedded = [ln.split()[0] for ln in rows if len(ln.split()) >= 6 and ln.split()[-5] == "no"]
        if unembedded:
            errs.append(f"fonts not embedded: {', '.join(unembedded)}")
    if shutil.which("pdftoppm"):
        r = subprocess.run(["pdftoppm", "-r", "20", "-png", str(path), str(path.with_suffix(""))],
                           capture_output=True, text=True)
        for png in path.parent.glob(f"{path.stem}*.png"):
            png.unlink()
        if r.returncode != 0 or "Error" in r.stderr:
            errs.append(f"page rasterization failed: {r.stderr.strip()[:200]}")
    return errs


def cmd_render(args):
    if args.with_backups and not (args.mark_used and args.test):
        sys.exit("--with-backups goes with --mark-used and a test's name")
    if args.test:
        tpath = Path(args.test)
        if not tpath.exists():
            tpath = TESTS / f"{args.test}.yaml"
        t = load(tpath)
        ids, title = t["problems"], t.get("title", tpath.stem)
        style = args.style or t.get("style", "written")
        subtitle = t.get("subtitle", "")
        stem = tpath.stem + ("" if style == t.get("style", "written") else f"-{style}")
        folder = tpath.stem
        if err := test_limit_error(t) or test_format_error(t) or test_groups_error(t):
            sys.exit(f"refusing to render {tpath.stem}: {err}")
        spare_ids = list(t.get("spares") or [])
        if spare_ids and style != "live":
            print(f"note: {len(spare_ids)} spares are rendered only in live decks; not included here", file=sys.stderr)
            spare_ids = []
    else:
        ids, title, style, subtitle = args.ids, args.title or "Integration Bee", args.style or "written", ""
        stem = args.out or "adhoc"
        folder = stem
        spare_ids = []
        t = {"time_limit_sec": args.time_limit} if args.time_limit else {}
    ps = [load(problem_path(i)) for i in ids]
    sps = [load(problem_path(i)) for i in spare_ids]
    failing = [(p["id"], ready_reasons(p) + test_time_reasons(t, p)) for p in ps + sps]
    failing = [(pid, why) for pid, why in failing if why]
    whole, single = test_novelty_reasons(t, ps, sps)
    failing += [(pid, [why]) for pid, why in single] + ([("the test", whole)] if whole else [])
    if failing and not args.force:
        sys.exit("refusing to render; not ready, over the round's time limit, or not original enough:\n  "
                 + "\n  ".join(f"{pid}: {'; '.join(why)}" for pid, why in failing))
    if failing:
        print(f"warning: --force renders problems that are not ready: {', '.join(pid for pid, _ in failing)}",
              file=sys.stderr)
    out = render(title, ps, style, stem, subtitle, solutions=not args.no_solutions,
                 meta=not args.no_meta, compile_pdf=not args.tex_only, folder=folder, spares=sps,
                 time_limit=_limit(t.get("clock_sec")) or _limit(t.get("time_limit_sec")), groups=t.get("groups"), matches=t.get("matches"))
    if args.test and not args.tex_only and not failing:  # lets `test-next` tell a fresh PDF from a stale one
        (OUT / folder / f"{stem}.manifest.json").write_text(json.dumps(
            {"fingerprint": render_fingerprint(t, ps + sps), "rendered": dt.datetime.now().isoformat(timespec="seconds")}))
    if args.mark_used:  # the backups only when the user says so: one that was never shown can serve in a later test
        for i in [*ids, *([q["id"] for q in sps] if args.with_backups else [])]:
            path = problem_path(i)
            p = load(path)
            p["status"] = "used"
            if stem not in p.setdefault("used_in", []):
                p["used_in"].append(stem)
            save(path, p)
    print(out)


# ---------------------------------------------------------------- cli
def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ["bank"]:  # the known-problem bank has its own commands
        import bank
        return bank.main(argv[1:])
    ap = argparse.ArgumentParser(prog="ibee", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    import creativity
    creativity.add_parsers(sub)

    s = sub.add_parser("new")
    s.add_argument("--batch", help="reserve the id in this batch's next open slot")
    s.set_defaults(fn=cmd_new)

    s = sub.add_parser("batch-start")
    s.add_argument("name")
    s.add_argument("--count", type=int, required=True)
    s.add_argument("--audience", choices=sorted(AUDIENCES), required=True)
    s.add_argument("--flavor", choices=sorted(FLAVORS), required=True, help="style")
    s.add_argument("--format", choices=sorted(FORMATS), required=True, help="round")
    s.add_argument("--time-limit", type=int, required=True,
                   help="the round's limit per integral in seconds; every problem needs est_time_sec <= it")
    s.add_argument("--min-diff", type=float, required=True)
    s.add_argument("--max-diff", type=float, required=True)
    s.add_argument("--min-shock", type=int)
    s.add_argument("--indefinite", type=int, nargs=2, metavar=("MIN", "MAX"), help="how many of the problems are indefinite integrals")
    s.add_argument("--technique", action="append")
    s.add_argument("--notes")
    s.add_argument("--max-attempts", type=int, default=DEFAULT_MAX_ATTEMPTS)
    s.add_argument("--writer", choices=["sealed", "hand"], default="sealed",
                   help="sealed: ideas, judge and writers in sealed sessions; hand: only when the user asks to write a problem themselves")
    s.set_defaults(fn=cmd_batch_start)

    s = sub.add_parser("next")
    s.add_argument("batch", nargs="?")
    s.add_argument("--feedback", action="store_true")
    s.add_argument("--calibrated", action="store_true", help="with --feedback: record that a calibration review ran")
    s.add_argument("--json", action="store_true")
    s.set_defaults(fn=cmd_next)

    s = sub.add_parser("supersede")
    s.add_argument("id")
    s.set_defaults(fn=cmd_supersede)

    s = sub.add_parser("adopt", help="bring archived problems that were only too long for their round into another batch")
    s.add_argument("ids", nargs="+")
    s.add_argument("--batch", required=True)
    s.set_defaults(fn=cmd_adopt)

    s = sub.add_parser("settle")
    s.add_argument("batch")
    s.set_defaults(fn=cmd_settle)

    s = sub.add_parser("batch-finish")
    s.add_argument("batch")
    s.set_defaults(fn=cmd_batch_finish)

    s = sub.add_parser("test-next")
    s.add_argument("test")
    s.set_defaults(fn=cmd_test_next)

    s = sub.add_parser("verify")
    s.add_argument("ids", nargs="*")
    s.add_argument("--all", action="store_true")
    s.add_argument("--dry-run", action="store_true")
    s.set_defaults(fn=cmd_verify)

    s = sub.add_parser("check")
    s.add_argument("ids", nargs="*")
    s.add_argument("--all", action="store_true")
    s.add_argument("--dry-run", action="store_true")
    s.set_defaults(fn=cmd_check)


    s = sub.add_parser("archive")
    s.add_argument("--dry-run", action="store_true")
    s.set_defaults(fn=cmd_archive)

    s = sub.add_parser("lint")
    s.add_argument("ids", nargs="*")
    s.set_defaults(fn=cmd_lint)

    s = sub.add_parser("stamp-legacy")
    s.add_argument("ids", nargs="*")
    s.add_argument("--dry-run", action="store_true")
    s.set_defaults(fn=cmd_stamp_legacy)

    sub.add_parser("index").set_defaults(fn=cmd_index)
    sub.add_parser("stats").set_defaults(fn=cmd_stats)

    s = sub.add_parser("query")
    s.add_argument("--min-diff", type=float)
    s.add_argument("--max-diff", type=float)
    s.add_argument("--audience", choices=sorted(AUDIENCES))
    s.add_argument("--technique", action="append", help="repeatable; all must match")
    s.add_argument("--flavor")
    s.add_argument("--format", choices=sorted(FORMATS))
    s.add_argument("--min-shock", type=int)
    s.add_argument("--max-time", type=int, help="max est_time_sec")
    s.add_argument("--status", action="append", choices=sorted(STATUSES))
    s.add_argument("--unused", action="store_true")
    s.add_argument("--json", action="store_true")
    s.set_defaults(fn=cmd_query)

    s = sub.add_parser("feedback")
    s.add_argument("id")
    s.add_argument("--rating", type=int, help="1-5 overall quality")
    s.add_argument("--difficulty", type=float, help="perceived difficulty 1-10")
    s.add_argument("--shock", type=int, help="perceived shock 1-5")
    s.add_argument("--time-sec", type=int, help="observed solve time")
    s.add_argument("--comment")
    s.add_argument("--by", default="user")
    s.add_argument("--status", choices=sorted(STATUSES))
    s.set_defaults(fn=cmd_feedback)

    s = sub.add_parser("feedback-import")
    s.add_argument("file", help="filled-in feedback YAML: a path, its file name, or just the test name (looked up in tests_out/<test>/)")
    s.add_argument("--again", action="store_true", help="import a sheet that was already imported")
    s.set_defaults(fn=cmd_feedback_import)

    s = sub.add_parser("review-packet")
    s.add_argument("ids", nargs="+")
    s.add_argument("--reveal", action="store_true", help="also print the answer, solution and verification block")
    s.set_defaults(fn=cmd_review_packet)

    s = sub.add_parser("review-run")
    s.add_argument("ids", nargs="*")
    s.add_argument("--batch", help="every problem in this batch that is waiting for the block")
    s.add_argument("--block", required=True, choices=["difficulty_review", "novelty_review", "final_audit", "late_ruling"])
    s.add_argument("--effort", default="high", choices=["low", "medium", "high", "xhigh", "max"])
    s.add_argument("--timeout-min", type=float, default=30, help="per phase of one review")
    s.add_argument("--jobs", type=int, default=3, help="sealed sessions run at once (each its own session)")
    s.add_argument("--retry", action="store_true", help="run a block whose sealed runs were voided twice")
    s.set_defaults(fn=cmd_review_run)

    s = sub.add_parser("review-stats")
    s.set_defaults(fn=cmd_review_stats)

    s = sub.add_parser("test-stats")
    s.add_argument("test", help="test name in problems/tests/ or path to test YAML")
    s.set_defaults(fn=cmd_test_stats)

    s = sub.add_parser("render")
    s.add_argument("test", nargs="?", help="test name in problems/tests/ or path to test YAML")
    s.add_argument("--ids", nargs="+")
    s.add_argument("--title")
    s.add_argument("--out")
    s.add_argument("--style", choices=["written", "live", "calibration"])
    s.add_argument("--no-solutions", action="store_true", help="answer key only, no worked solutions")
    s.add_argument("--time-limit", type=int, help="with --ids: the round's limit per integral (seconds), checked "
                   "and shown on live slides; a test file sets time_limit_sec instead")
    s.add_argument("--no-meta", action="store_true", help="hide metadata lines in the key")
    s.add_argument("--tex-only", action="store_true")
    s.add_argument("--mark-used", action="store_true", help="after the user confirms the test will run")
    s.add_argument("--with-backups", action="store_true", help="with --mark-used: mark the backups used too")
    s.add_argument("--force", action="store_true", help="render even if checks fail")
    s.set_defaults(fn=cmd_render)

    args = ap.parse_args(argv)
    if args.cmd == "review-run" and bool(args.ids) == bool(args.batch):
        ap.error("review-run takes problem ids or --batch, not both")
    if args.cmd == "render" and not args.test and not args.ids:
        ap.error("render needs a test name or --ids")
    if args.cmd in ("verify", "check") and not args.all and not args.ids:
        ap.error(f"{args.cmd} needs ids or --all")
    args.fn(args)


if __name__ == "__main__":
    main()
