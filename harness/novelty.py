"""Novelty and elementary-answer checks for the ibee harness.

Known-problem corpus
  Every integral that appears in research/*.md and .claude/skills/**/references/*.md (real contest
  problems, exemplars, anchors) is extracted into harness/known_corpus.json by `ibee.py corpus`.
  Each entry keeps the raw statement, a normalized string, and (when the LaTeX parses) a sympy
  integrand, bounds and numeric value.

A candidate problem is compared against the corpus AND every other problem in the database:
  text    normalized-statement similarity (difflib): >= BLOCK_TEXT blocks, >= WARN_TEXT warns
  shape   integrand fingerprint on the same interval: equal up to a constant factor, or equal after
          the reflection x -> a+b-x  => block (it is the same integral in disguise)
  value   same numeric value as a known definite integral => warn (common for pi/4, ln 2, ...);
          the problem must then carry a `novelty.note` explaining why it is genuinely different.
"""
from __future__ import annotations

import difflib
import json
import math
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CORPUS = ROOT / "harness" / "known_corpus.json"
SOURCES = ["research/*.md", ".claude/skills/*/references/*.md", ".claude/skills/*/SKILL.md"]

BLOCK_TEXT = 0.92
WARN_TEXT = 0.80

# ------------------------------------------------------------------ elementary answers
# Elementary = built from integers/rationals, pi, e (and algebraic numbers such as the golden ratio)
# with + - * / powers/roots, exp, log, trig, inverse trig, hyperbolic and inverse hyperbolic functions.
FORBIDDEN_LATEX = [
    (r"\\zeta", "zeta"), (r"\\Gamma", "Gamma function"), (r"\\gamma\b", "Euler-Mascheroni gamma"),
    (r"\\operatorname\{(Li|li|Si|Ci|Ei|erf|erfi|erfc|W|Shi|Chi|Ai|Bi|sn|cn|dn)\}", "special function"),
    (r"\\mathrm\{(Li|li|Si|Ci|Ei|erf|erfi|erfc|W)\}", "special function"),
    (r"\\text\{(Li|li|Si|Ci|Ei|erf|erfi|erfc|W)\}", "special function"),
    (r"(?<![A-Za-z\\])(Li_?\d?|erf|erfi|erfc|Si|Ci|Ei)\s*\(", "special function"),
    (r"(?<![A-Za-z\\])W\s*\(", "Lambert W"), (r"(?<![A-Za-z\\{])G(?![A-Za-z])", "Catalan's constant G"),
    (r"\\operatorname\{Cl\}|\\mathrm\{Cl\}", "Clausen function"), (r"\\psi", "digamma"),
    (r"\\beta\s*\(|\\mathrm\{B\}\s*\(|\\operatorname\{B\}", "Beta function"),
    (r"\\sum|\\prod", "unevaluated series/product"), (r"\\int", "unevaluated integral"),
    (r"\\approx", "approximate value"),
]


def _allowed_funcs():
    import sympy as sp
    return (sp.exp, sp.log, sp.sin, sp.cos, sp.tan, sp.cot, sp.sec, sp.csc,
            sp.asin, sp.acos, sp.atan, sp.acot, sp.asec, sp.acsc, sp.atan2,
            sp.sinh, sp.cosh, sp.tanh, sp.coth, sp.sech, sp.csch,
            sp.asinh, sp.acosh, sp.atanh, sp.acoth, sp.asech, sp.acsch,
            sp.Abs, sp.sign, sp.Min, sp.Max)


def elementary_problems(expr) -> list[str]:
    """Return reasons a sympy expression is NOT elementary (empty list = elementary)."""
    import sympy as sp
    bad = []
    allowed_consts = (sp.pi, sp.E, sp.GoldenRatio, sp.TribonacciConstant)
    for node in sp.preorder_traversal(expr):
        if isinstance(node, sp.NumberSymbol) and node not in allowed_consts:
            bad.append(f"constant {node}")
        elif isinstance(node, sp.Function) or (isinstance(node, sp.Basic) and node.is_Function):
            if not isinstance(node, _allowed_funcs()):
                bad.append(f"function {type(node).__name__}")
        elif isinstance(node, (sp.Integral, sp.Sum, sp.Product, sp.Limit)):
            bad.append(f"unevaluated {type(node).__name__}")
        elif node in (sp.I, sp.oo, -sp.oo, sp.zoo, sp.nan):
            bad.append(f"non-real/infinite {node}")
    return sorted(set(bad))


def elementary_check(p: dict, sym_parse) -> tuple[str, list[str]]:
    """('pass'|'fail', reasons). Checks both the LaTeX answer and the sympy answer/antiderivative."""
    import sympy as sp
    reasons = []
    latex = str(p.get("answer", ""))
    for pat, what in FORBIDDEN_LATEX:
        if re.search(pat, latex):
            reasons.append(f"answer LaTeX contains {what}")
    v = p.get("verification") or {}
    for key in ("answer", "antiderivative"):
        if key in v:
            try:
                expr = sym_parse(v[key])
                if v.get("method") == "family":  # judge the closed form, not the printed P(x) = sum
                    expr = expr.subs(sp.Symbol(v["param"]), int(v["instances"][0])).doit()
            except Exception as e:  # noqa: BLE001
                reasons.append(f"cannot parse verification.{key}: {e}")
                continue
            reasons += [f"verification.{key}: {r}" for r in elementary_problems(expr)]
    return ("fail" if reasons else "pass"), sorted(set(reasons))


# ------------------------------------------------------------------ normalization / parsing
_UNI = {"∫": r"\int ", "√": r"\sqrt ", "π": r"\pi ", "²": "^2", "³": "^3", "⁴": "^4", "−": "-",
        "·": "*", "∞": r"\infty ", "₀": "_0", "₁": "_1", "θ": r"\theta ", "φ": r"\phi ",
        "⌊": r"\lfloor ", "⌋": r"\rfloor ", "⌈": r"\lceil ", "⌉": r"\rceil ", "ᵏ": "^k", "ⁿ": "^n", "ˣ": "^x"}


def normalize(s: str) -> str:
    for a, b in _UNI.items():
        s = s.replace(a, b)
    s = re.sub(r"\\(displaystyle|left|right|big|Big|bigg|Bigg|limits|nolimits)\b", "", s)
    s = re.sub(r"\\[,;:!> ]|~", "", s)
    s = re.sub(r"\\(d|t)frac", r"\\frac", s)
    s = re.sub(r"\\mathrm\{d\}|\\operatorname\{d\}|\\,d", "d", s)
    s = s.replace(r"\ln", r"\log")
    s = re.sub(r"\\(sin|cos|tan|sec|csc|cot)\^\{?-1\}?", r"\\arc\1", s)
    s = re.sub(r"\\tan\^\{?-1\}?", r"\\arctan", s)
    s = re.sub(r"\s+", "", s)
    s = s.replace("{", "").replace("}", "")
    return s


def _latex_for_parse(s: str) -> str:
    for a, b in _UNI.items():
        s = s.replace(a, b)
    s = re.sub(r"\\(displaystyle|limits|nolimits|big|Big|bigg|Bigg)\b", "", s)
    s = re.sub(r"\\left|\\right", "", s)
    s = re.sub(r"\\[,;:!> ]|~", " ", s)
    s = re.sub(r"\\(d|t)frac", r"\\frac", s)
    s = re.sub(r"\\mathrm\{d\}|\\operatorname\{d\}", "d", s)
    s = re.sub(r"\\sqrt\s*([A-Za-z0-9])", r"\\sqrt{\1}", s)
    s = re.sub(r"\\frac\s*([0-9A-Za-z])\s*([0-9A-Za-z])", r"\\frac{\1}{\2}", s)
    s = re.sub(r"\\frac\s*([0-9A-Za-z])\s*\{", r"\\frac{\1}{", s)
    s = re.sub(r"\\frac\s*(\{[^{}]*\})\s*([0-9A-Za-z])", r"\\frac\1{\2}", s)
    s = re.sub(r"\\(sin|cos|tan|sec|csc|cot)\^\{?-1\}?", r"\\arc\1", s)
    s = re.sub(r"\\operatorname\{arc(sin|cos|tan)\}", r"\\arc\1", s)
    s = s.replace(r"\ln", r"\log").replace(r"\lvert", "|").replace(r"\rvert", "|")
    s = s.replace("\\lfloor", "\\lfloor ").replace("\\rfloor", "\\rfloor ")
    return s.strip().rstrip(".,;")


def parse_integral(stmt: str):
    """Best-effort LaTeX -> (integrand, var, lower, upper) with sympy; None on failure."""
    import sympy as sp
    from sympy.parsing.latex import parse_latex
    try:
        e = parse_latex(_latex_for_parse(stmt))
    except Exception:  # noqa: BLE001
        return None
    if not isinstance(e, sp.Integral) or len(e.limits) != 1:
        return None
    e = e.subs({sp.Symbol("e"): sp.E, sp.Symbol("pi"): sp.pi})
    lim = e.limits[0]
    var = lim[0]
    f = e.function.replace(lambda n: isinstance(n, sp.log) and len(n.args) == 2 and n.args[1] == sp.E,
                           lambda n: sp.log(n.args[0]))
    if len(lim) == 3:
        return f, var, lim[1], lim[2]
    return f, var, None, None


# ------------------------------------------------------------------ fingerprints
_SAMPLES = [0.1234, 0.3141, 0.5, 0.6789, 0.8642]


def _interval_points(a, b):
    import mpmath as mp
    import sympy as sp
    if a is None:  # indefinite: sample a generic positive window
        return [mp.mpf(0.2 + 0.6 * t) for t in _SAMPLES]
    fa = float(sp.N(a)) if a.is_finite else None
    fb = float(sp.N(b)) if b.is_finite else None
    if fa is not None and fb is not None:
        return [mp.mpf(fa + (fb - fa) * t) for t in _SAMPLES]
    if fa is not None:
        return [mp.mpf(fa + t / (1 - t)) for t in _SAMPLES]
    if fb is not None:
        return [mp.mpf(fb - t / (1 - t)) for t in _SAMPLES]
    return [mp.mpf((t - 0.5) * 6) for t in _SAMPLES]


def fingerprint(f, var, a, b):
    """Integrand values at fixed points of the interval (None if not real/finite)."""
    import mpmath as mp
    import sympy as sp
    try:
        g = sp.lambdify(var, f, modules=["mpmath"])
        vals = []
        for t in _interval_points(a, b):
            y = mp.mpmathify(g(t))
            if isinstance(y, mp.mpc):
                if abs(y.imag) > 1e-12:
                    return None
                y = y.real
            if not mp.isfinite(y):
                return None
            vals.append(float(y))
        if not all(math.isfinite(y) for y in vals):  # overflowed floats carry no shape to compare
            return None
        refl = None
        if a is not None and a.is_finite and b.is_finite:
            s = float(sp.N(a + b))
            refl = [float(mp.mpmathify(g(mp.mpf(s) - t)).real) for t in _interval_points(a, b)]
        return {"vals": vals, "refl": refl}
    except Exception:  # noqa: BLE001
        return None


def _has_huge_power(stmt: str) -> bool:
    """A power this large flattens the integrand at the sample points, so its shape says nothing."""
    s = re.sub(r"\\(?:int|sum|prod)\s*(?:_\{[^{}]*\}|_\S)?\s*(?:\^\{[^{}]*\}|\^\S+)?", " ", str(stmt))
    return any(int(m) >= 100 for m in re.findall(r"(?<![0-9\s])\s*\^\{?\s*-?(\d{3,})", s))


def _proportional(u, v, tol=1e-9):
    if not u or not v or len(u) != len(v):
        return False
    if not all(math.isfinite(t) for t in u + v):
        return False
    ratios = []
    for x, y in zip(u, v):
        if abs(x) < 1e-14 and abs(y) < 1e-14:
            continue
        if abs(x) < 1e-14 or abs(y) < 1e-14:
            return False
        ratios.append(y / x)
    # a shape match needs several points; a nearly-zero integrand has too few to compare
    return len(ratios) >= 3 and max(ratios) - min(ratios) <= tol * max(1, abs(ratios[0]))


def _bounds_key(a, b):
    import sympy as sp
    if a is None:
        return "indef"
    def one(z):
        if z == sp.oo:
            return "inf"
        if z == -sp.oo:
            return "-inf"
        return f"{float(sp.N(z)):.10g}"
    return f"{one(a)}|{one(b)}"


def definite_value(f, var, a, b):
    import mpmath as mp
    import sympy as sp
    if a is None:
        return None
    try:
        mp.mp.dps = 20
        g = sp.lambdify(var, f, modules=["mpmath"])
        conv = lambda z: mp.inf if z == sp.oo else (-mp.inf if z == -sp.oo else mp.mpf(sp.N(z, 20)))
        val = mp.quad(g, [conv(a), conv(b)], maxdegree=7)
        if isinstance(val, mp.mpc):
            if abs(val.imag) > 1e-9:
                return None
            val = val.real
        return float(val) if mp.isfinite(val) else None
    except Exception:  # noqa: BLE001
        return None


# ------------------------------------------------------------------ corpus
_MATH = re.compile(r"\$\$?(.+?)\$\$?|`([^`]*\\int[^`]*)`")
_UNI_LINE = re.compile(r"(∫[^=;|]{3,120})")


def extract_statements(text: str) -> list[str]:
    out = []
    for m in _MATH.finditer(text):
        s = m.group(1) or m.group(2) or ""
        if "\\int" in s:
            s = s.split("=")[0] if s.count("\\int") == 1 else s
            out.append(s.strip())
    for m in _UNI_LINE.finditer(text):
        out.append(m.group(1).strip())
    return out


def _analyze(stmt: str) -> dict:
    """Parse + fingerprint + value for one statement (run in a child process)."""
    out = {}
    parsed = parse_integral(stmt)
    if not parsed:
        return out
    f, var, a, b = parsed
    if (f.free_symbols - {var}) or (a is not None and (a.free_symbols | b.free_symbols)):
        return out
    try:
        out["bounds"] = _bounds_key(a, b)
    except (TypeError, ValueError):
        return out
    fp = fingerprint(f, var, a, b)
    if fp:
        out["fp"] = fp
    val = definite_value(f, var, a, b)
    if val is not None:
        out["value"] = val
    return out


def _child(stmt, conn):
    try:
        import resource
        resource.setrlimit(resource.RLIMIT_DATA, (1 << 30, 1 << 30))
    except Exception:  # noqa: BLE001
        pass
    try:
        conn.send(_analyze(stmt))
    except BaseException:  # noqa: BLE001
        conn.send({})
    conn.close()


def _analyze_all(stmts: list[str], timeout=8.0, workers=8) -> list[dict]:
    """Analyze statements in forked children so a pathological integrand can't take down the run."""
    import multiprocessing as mpc
    import time
    ctx = mpc.get_context("fork")
    import mpmath  # noqa: F401  - preload heavy imports once so forked children start instantly
    import sympy  # noqa: F401
    from sympy.parsing.latex import parse_latex
    try:
        parse_latex(r"\int_0^1 x\,dx")
    except Exception:  # noqa: BLE001
        pass
    results: list[dict] = [{} for _ in stmts]
    pending = list(range(len(stmts)))
    running = {}
    while pending or running:
        while pending and len(running) < workers:
            i = pending.pop(0)
            r, w = ctx.Pipe(duplex=False)
            proc = ctx.Process(target=_child, args=(stmts[i], w))
            proc.start()
            w.close()
            running[i] = (proc, r, time.time())
        time.sleep(0.01)
        for i, (proc, r, t0) in list(running.items()):
            if r.poll():
                try:
                    results[i] = r.recv()
                except EOFError:
                    pass
                proc.join(1)
                del running[i]
            elif not proc.is_alive() or time.time() - t0 > timeout:
                proc.kill()
                proc.join()
                del running[i]
    return results


def build_corpus(verbose=False) -> list[dict]:
    seen, entries = set(), []
    for pattern in SOURCES:
        for path in sorted(ROOT.glob(pattern)):
            for lineno, line in enumerate(path.read_text().splitlines(), 1):
                for stmt in extract_statements(line):
                    norm = normalize(stmt)
                    if len(norm) < 8 or norm in seen:
                        continue
                    seen.add(norm)
                    entries.append({"src": f"{path.relative_to(ROOT)}:{lineno}", "raw": stmt, "norm": norm})
    for e, extra in zip(entries, _analyze_all([e["raw"] for e in entries])):
        e.update(extra)
    CORPUS.write_text(json.dumps(entries, indent=0))
    if verbose:
        n_fp = sum("fp" in e for e in entries)
        n_val = sum("value" in e for e in entries)
        print(f"corpus: {len(entries)} known integrals ({n_fp} fingerprinted, {n_val} with values) -> {CORPUS.relative_to(ROOT)}")
    return entries


def load_corpus() -> list[dict]:
    if not CORPUS.exists():
        return build_corpus()
    return json.loads(CORPUS.read_text())


# ------------------------------------------------------------------ novelty check
def problem_signature(p: dict, sym_parse, x):
    """(norm, bounds_key, fingerprint, value) for a database problem using its verification block."""
    import sympy as sp
    v = p.get("verification") or {}
    norm = normalize(str(p.get("statement", "")))
    if "integrand" not in v:
        return norm, None, None, None
    try:
        at_target = {sp.Symbol(v["param"]): int(v["target"])} if v.get("method") == "family" else {}
        f = sym_parse(v["integrand"]).subs(at_target)
        if "lower" not in v:
            a = b = None
        else:
            a, b = sym_parse(v["lower"]).subs(at_target), sym_parse(v["upper"]).subs(at_target)
    except Exception:  # noqa: BLE001
        return norm, None, None, None
    val = None
    if a is not None:
        try:
            val = float(sp.N(sym_parse(v["answer"]).subs(at_target)))
        except Exception:  # noqa: BLE001
            val = definite_value(f, x, a, b)
    return norm, _bounds_key(a, b), fingerprint(f, x, a, b), val


def closest_candidates(p: dict, others: list[dict], k: int = 8) -> list[tuple[float, str, str]]:
    """Top statements by similarity with digits masked, for a reviewer to read by hand.

    Masking makes a changed constant, year or bound score as a near-copy, which grep cannot find.
    """
    mask = lambda s: re.sub(r"\d+", "#", normalize(str(s)))
    target = mask(p.get("statement", ""))
    pool = [(e["src"], e["raw"]) for e in load_corpus()]
    pool += [(f"database:{q.get('id')}", str(q.get("statement", ""))) for q in others]
    matcher = difflib.SequenceMatcher(None, autojunk=False)
    matcher.set_seq2(target)
    scored = []
    for src, raw in pool:
        matcher.set_seq1(mask(raw))
        if matcher.real_quick_ratio() >= 0.3 and matcher.quick_ratio() >= 0.3:
            scored.append((matcher.ratio(), src, " ".join(raw.split())))
    return sorted(scored, reverse=True)[:k]


def novelty_check(p: dict, others: list[dict], sym_parse, x) -> dict:
    """Compare problem p to the known corpus and to `others` (other database problems)."""
    norm, bkey, fp, val = problem_signature(p, sym_parse, x)
    pool = [dict(e, kind="known") for e in load_corpus()]
    for q in others:
        n2, b2, f2, v2 = problem_signature(q, sym_parse, x)
        e = {"src": f"database:{q.get('id')}", "raw": str(q.get("statement", "")).strip(), "norm": n2, "kind": "db"}
        if b2:
            e["bounds"] = b2
        if f2:
            e["fp"] = f2
        if v2 is not None:
            e["value"] = v2
        pool.append(e)
    blocks, warns = [], []
    for e in pool:
        r = difflib.SequenceMatcher(None, norm, e["norm"]).ratio() if e.get("norm") else 0
        if r >= BLOCK_TEXT:
            blocks.append(f"text {r:.2f} ~ {e['src']}: {e['raw'][:90]}")
            continue
        huge = _has_huge_power(p.get("statement", "")) or _has_huge_power(e["raw"])
        if fp and e.get("fp") and e.get("bounds") == bkey and not huge:
            same = _proportional(fp["vals"], e["fp"]["vals"])
            refl = fp.get("refl") and _proportional(fp["refl"], e["fp"]["vals"])
            if same or refl:
                blocks.append(f"same integrand{' (reflected)' if refl and not same else ''} up to scale ~ {e['src']}: {e['raw'][:90]}")
                continue
        if r >= WARN_TEXT:
            warns.append(f"text {r:.2f} ~ {e['src']}: {e['raw'][:90]}")
        if val is not None and e.get("value") is not None and abs(val - e["value"]) <= 1e-9 * max(1, abs(val)):
            warns.append(f"same value {val:.10g} as {e['src']}: {e['raw'][:90]}")
    status = "block" if blocks else ("warn" if warns else "pass")
    return {"status": status, "blocks": blocks[:10], "warns": warns[:15]}
