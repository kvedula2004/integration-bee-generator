"""The matching engine: is this integral, in any disguise, already in the known-problem bank?

Four signals, from the surest to the weakest:

  text         the same statement, or the same one with other digits in it
  structure    the integrand as a tree with its numbers masked. Other coefficients, exponents, years or bounds leave the
               tree unchanged, so it finds a changed-number copy
  fingerprint  equal under a substitution. If x = phi(t) turns one integral into the other, equal shares of the area under
               |integrand| end at points x_i = phi(t_i), whatever phi is. The cross-ratios of h(x_i) are the same for
               every fractional-linear change of h(x), so comparing them for a small library of functions h (x, x^2, ln x,
               e^x, tan x, ...) on both sides recognizes scalings, shifts, reflections, inversions, powers,
               exponentials, trigonometric and hyperbolic substitutions, and their combinations, without trying any
  value        the same exact value up to a small rational factor. A substitution never changes a value, so this catches
               what the others miss; many unrelated integrals equal pi/4, so it only counts for uncommon values

A match is BLOCK (the same problem: redesign) or ADJUDICATE (a sealed reviewer rules on it, because short formulas share a
structure with unrelated problems). UNCHECKABLE means the engine could not read the problem; that fails too.
"""
from __future__ import annotations

import difflib
import hashlib
import json
import math
import multiprocessing as mp
import os
import pickle
import re
import signal
import sys
import time
import warnings
import zlib
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import sympy as sp
from sympy.codegen.cfunctions import log1p

sys.path.insert(0, str(Path(__file__).resolve().parent))
import texmath  # noqa: E402

ENGINE = 7            # raise it when an analysis changes, so cached ones are computed again
X = sp.Symbol("x", real=True)

BLOCK_TEXT = 0.94     # same statement (digits included), when the known problem's formula could not be read
NEAR_TEXT = 0.82      # similar statement: a reviewer looks
BLOCK_SIZE = 7        # a structure or fingerprint match on a formula at least this large is the same problem
KERNEL_SIZE = 5          # smaller formulas are standard kernels: many unrelated problems reduce to them
COMMON_KERNEL = 8        # and so is anything that more known problems than this reduce to
FP_TOL = 2e-5
VALUE_TOL = 2e-10
COMMON_VALUE = 12     # a value more known integrals than this share says nothing
OFFICIAL = ("bee", "calibration", "contest", "guide")   # real papers come first in a line-up
LINEUP = 10           # known problems shown to each reviewer
FAMILY = 3               # of the known problems that all equal the new one by the same signal, how many a line-up shows


# ---------------------------------------------------------------- numbers under the curve
_GX, _GW = np.polynomial.legendre.leggauss(10)
_NODE, _WT = (_GX + 1) / 2, _GW / 2
LEVELS = np.array([0.04, 0.12, 0.25, 0.38, 0.5, 0.62, 0.75, 0.88, 0.96])


def _edge_weights(t: float) -> np.ndarray:
    """Lagrange weights that extrapolate the panel's nodes to its edge t (0 or 1)."""
    return np.array([np.prod([(t - _NODE[k]) / (_NODE[j] - _NODE[k]) for k in range(10) if k != j]) for j in range(10)])


_EDGE = np.stack([_edge_weights(0.0), _edge_weights(1.0)])


def _line(a: float, b: float):
    """A map from u in [-U, U] onto (a, b) that squeezes endpoint singularities and infinite tails (double exponential)."""
    P = np.pi / 2
    if np.isfinite(a) and np.isfinite(b):
        h = (b - a) / 2

        def go(u):
            s = P * np.sinh(u)
            return (np.where(u < 0, a + 2 * h / (1 + np.exp(-2 * s)), b - 2 * h / (1 + np.exp(2 * s))),
                    h * P * np.cosh(u) / np.cosh(s) ** 2)
        return go, 4.0
    if np.isfinite(a):
        return (lambda u: (a + np.exp(P * np.sinh(u)), np.exp(P * np.sinh(u)) * P * np.cosh(u))), 4.4
    if np.isfinite(b):
        return (lambda u: (b - np.exp(-P * np.sinh(u)), np.exp(-P * np.sinh(u)) * P * np.cosh(u))), 4.4
    return (lambda u: (np.sinh(P * np.sinh(u)), np.cosh(P * np.sinh(u)) * P * np.cosh(u))), 4.4


def _panels(f, go, lo, hi):
    """Integral of |f| and f over each panel, and whether f behaves like a polynomial up to the panel's edges."""
    w = (hi - lo)[:, None]
    x, jac = go(lo[:, None] + w * _NODE)
    y = np.broadcast_to(np.asarray(f(x), dtype=complex), x.shape) * jac
    y = np.where(np.isfinite(y), y, 0)
    if np.abs(y.imag).max(initial=0) > 1e-9 * max(np.abs(y.real).max(initial=0), 1e-300):
        raise ValueError("not real")
    y = y.real
    return (np.abs(y) * _WT).sum(1) * w[:, 0], (y * _WT).sum(1) * w[:, 0], y


def area(f, a: float, b: float):
    """(points where |f|'s area reaches each LEVEL, integral of f, integral of |f|), or None if |f| has no finite area."""
    go, U = _line(a, b)
    e = np.linspace(-U, U, 129)
    lo, hi = e[:-1], e[1:]
    v, s, y = _panels(f, go, lo, hi)
    total = v.sum()
    if not np.isfinite(total) or total <= 0:
        return None
    done, evaluated = [], 0
    for _ in range(46):
        mid = (lo + hi) / 2
        vl, sl, yl = _panels(f, go, lo, mid)
        vr, sr, yr = _panels(f, go, mid, hi)
        # a jump between a panel's last node and its edge is invisible to the quadrature: compare the two halves' edges
        gap = np.abs(yl @ _EDGE[1] - yr @ _EDGE[0]) * (hi - lo)
        bad = (np.abs(vl + vr - v) > 1e-12 * total) | (gap > 1e-12 * total) & (hi - lo > 1e-14)
        ok = ~bad
        done.append(np.stack([lo[ok], mid[ok], vl[ok], sl[ok]], 1))
        done.append(np.stack([mid[ok], hi[ok], vr[ok], sr[ok]], 1))
        evaluated += len(lo)
        if not bad.any():
            break
        if evaluated > 9000:
            return None
        lo, hi = np.r_[lo[bad], mid[bad]], np.r_[mid[bad], hi[bad]]
        v = np.r_[vl[bad], vr[bad]]
    else:
        vv, ss, _ = _panels(f, go, lo, hi)
        done.append(np.stack([lo, hi, vv, ss], 1))
    D = np.concatenate(done)
    D = D[np.argsort(D[:, 0])]
    c = np.r_[0, np.cumsum(D[:, 2])]
    total = c[-1]
    if D[0, 2] + D[-1, 2] > 1e-6 * total:      # it has not died out at the ends: the area is infinite
        return None
    goal = LEVELS * total
    k = np.minimum(np.searchsorted(c, goal) - 1, len(D) - 1)
    start, l, h = D[k, 0], D[k, 0], D[k, 1]
    for _ in range(50):
        m = (l + h) / 2
        short = _panels(f, go, start, m)[0] < goal - c[k]
        l, h = np.where(short, m, l), np.where(short, h, m)
    return go((l + h) / 2)[0].astype(float), float(D[:, 3].sum()), float(total)


LIB = {"x": lambda x: x, "x^2": lambda x: x * x, "x^3": lambda x: x ** 3, "sqrt(x)": np.sqrt, "ln x": np.log, "e^x": np.exp,
       "e^2x": lambda x: np.exp(2 * x), "tan x": np.tan, "tan(x/2)": lambda x: np.tan(x / 2), "sin x": np.sin, "cos x": np.cos,
       "cos 2x": lambda x: np.cos(2 * x), "sinh x": np.sinh, "cosh x": np.cosh, "arctan x": np.arctan, "arcsin x": np.arcsin}
LIB_NAMES = list(LIB)


def cross_ratios(z: np.ndarray) -> np.ndarray:
    """Unchanged by every map z -> (pz+q)/(rz+s)."""
    a, b, c = z[0], z[4], z[8]
    o = z[[1, 2, 3, 5, 6, 7]]
    return (o - a) * (b - c) / ((o - c) * (b - a))


PLAIN = cross_ratios(LEVELS)   # what a constant integrand gives


def one_to_one(z: np.ndarray) -> bool:
    """Do the points keep their order, up to one jump through infinity (tan x across a pole)? A map that folds the range is no
    substitution, and x^2 folds every even hump into the same row of ones."""
    up = np.diff(z, append=z[0]) > 0
    return min(up.sum(), (~up).sum()) == 1


def fingerprint_rows(points: np.ndarray) -> dict[str, np.ndarray]:
    out = {}
    for name, h in LIB.items():
        z = h(points)
        if np.isfinite(z).all() and np.ptp(z) > 1e-7 * np.abs(z).max() and one_to_one(z):
            r = cross_ratios(z)
            if np.isfinite(r).all():
                out[name] = r
    return out


def close(u, v) -> bool:
    return bool(np.all(np.abs(u - v) <= FP_TOL * (0.05 + np.abs(v))))


# ---------------------------------------------------------------- structure
_TAME = {sp.tan: lambda a: sp.sin(a) / sp.cos(a), sp.cot: lambda a: sp.cos(a) / sp.sin(a), sp.sec: lambda a: 1 / sp.cos(a),
         sp.csc: lambda a: 1 / sp.sin(a), sp.tanh: lambda a: sp.sinh(a) / sp.cosh(a), sp.coth: lambda a: sp.cosh(a) / sp.sinh(a),
         sp.sech: lambda a: 1 / sp.cosh(a), sp.csch: lambda a: 1 / sp.sinh(a)}


def skeleton(e, fine: bool) -> str:
    """The expression with its numbers and parameters masked. `fine` keeps the small exponents (squares, roots)."""
    if e == X:
        return "x"
    if X not in e.free_symbols:
        return "#"
    if isinstance(e, sp.exp):
        return f"exp({skeleton(e.args[0], fine)})"
    if isinstance(e, sp.Pow):
        if X not in e.base.free_symbols:
            return f"exp({skeleton(e.exp, fine)})"
        ex = str(e.exp) if fine and e.exp.is_Rational and abs(e.exp) <= 4 and e.exp.q <= 3 else skeleton(e.exp, fine)
        return f"pow({skeleton(e.base, fine)},{ex})"
    if isinstance(e, (sp.Add, sp.Mul)):
        parts = sorted(skeleton(a, fine) for a in e.args)
        rest = [p for p in parts if p != "#"]
        if isinstance(e, sp.Mul):
            return rest[0] if len(rest) == 1 else f"*({','.join(rest)})"
        rest = sorted(set(rest)) if not fine else rest
        return rest[0] if len(rest) == 1 and len(rest) == len(parts) else f"+({','.join(rest + ['#'] * (len(rest) < len(parts)))})"
    name = type(e).__name__
    return f"{name}({','.join(skeleton(a, fine) for a in e.args)})"


def size(skel: str) -> int:
    """How much there is to a structure: its functions, powers, sums and variables."""
    return len(re.findall(r"[a-zA-Z+*]+", skel))


def _within(seconds: int, fn, *args):
    """fn(*args), or None when it takes too long. Keeps any alarm that is already running."""
    def ring(*_):
        raise TimeoutError()
    left, old = signal.alarm(0), signal.signal(signal.SIGALRM, ring)
    start = time.monotonic()
    signal.alarm(seconds)
    try:
        return fn(*args)
    except Exception:  # noqa: BLE001 - too long, or sympy cannot do it: the other forms remain
        return None
    finally:
        signal.alarm(0)
        signal.signal(signal.SIGALRM, old)
        if left:
            signal.alarm(max(1, left - int(time.monotonic() - start)))


def structures(f, deep: bool = False) -> list[str]:
    """Fine skeletons of the integrand as written and in a common normal form."""
    forms = [f]
    g = f
    for head, rule in _TAME.items():
        g = g.replace(head, rule)
    try:
        g = sp.factor_terms(sp.powsimp(sp.together(g)))
    except Exception:  # noqa: BLE001 - a normal form is a bonus; the form as written is always there
        pass
    if g != f:
        forms.append(g)
    try:
        inner = sorted(g.atoms(sp.Function), key=sp.default_sort_key)
        outer = [a for a in inner if not any(a != b and b.has(a) for b in inner)]
        names = {a: sp.Dummy(f"f{k}") for k, a in enumerate(outer)}
        r = g.xreplace(names)
        big = max((abs(int(n)) for n in r.atoms(sp.Integer)), default=0)
        if r.is_rational_function(*names.values(), X) and big <= 60:
            r = sp.factor_terms(sp.cancel(r)).xreplace({d: a for a, d in names.items()})
            if r not in forms:
                forms.append(r)
    except Exception:  # noqa: BLE001 - also a bonus
        pass
    if deep:   # real papers and the problem under test: also as sympy would simplify and expand it
        for e in (_within(4, sp.simplify, f), _within(2, sp.expand, f)):
            if e is not None and X in e.free_symbols and e not in forms and not e.has(sp.nan, sp.zoo) and size(skeleton(e, True)) <= 60:
                forms.append(e)
    return list(dict.fromkeys(skeleton(e, True) for e in forms)) + ["|"] + list(dict.fromkeys(skeleton(e, False) for e in forms))


# ---------------------------------------------------------------- one integral
SAMPLES = (np.array([0.13, 0.29, 0.41, 0.58, 0.73, 0.89]), np.array([1.17, 1.45, 1.83, 2.21, 2.6, 2.92]))


_HOLD = sp.Function("hold")


def _exact_log(e):
    """ln(1+1/x) and ln((x+1)/x) as log1p(1/x), so that they stay exact far out."""
    a = e.args[0]
    if a.is_Add and sp.S.One in a.args:
        return log1p(a - 1)
    n, d = sp.fraction(a)
    if d != 1 and n.is_Add and X in d.free_symbols:
        rest = sp.expand(n - d)
        if len(sp.Add.make_args(rest)) < len(sp.Add.make_args(sp.expand(n))):
            return log1p(rest / d)
    return e


def _real_power(e):
    """An odd root of a negative number is negative in every contest, not complex; and |u^r| is |u|^r."""
    if isinstance(e, sp.Abs):
        return sp.Abs(e.args[0].base) ** e.args[0].exp
    return sp.sign(e.base) ** e.exp.p * sp.Abs(e.base) ** e.exp


def _numeric(f, **over):
    f = f.replace(lambda e: isinstance(e, sp.Abs) and e.args[0].is_Pow and e.args[0].exp.is_Rational, _real_power)
    f = f.replace(lambda e: e.is_Pow and e.exp.is_Rational and e.exp.q > 1 and e.exp.q % 2 == 1 and not e.base.is_nonnegative, _real_power)
    f = f.replace(lambda e: isinstance(e, sp.log), _exact_log)
    rates = [abs(float(e.args[0].coeff(X))) for e in f.atoms(sp.exp) if e.args[0].is_polynomial(X)
             and sp.degree(e.args[0], X) == 1 and e.args[0].coeff(X).is_number]
    if rates:   # e^x/(1+e^x) must settle at 1 far out, not overflow: hold x still inside the exponentials there
        far = 650 / max(rates)
        f = f.replace(lambda e: isinstance(e, sp.exp) and e.args[0].is_polynomial(X) and sp.degree(e.args[0], X) == 1,
                      lambda e: sp.exp(e.args[0].subs(X, _HOLD(X)), evaluate=False))
        over["hold"] = lambda t: np.clip(np.real(t), -far, far)
    own = {"sech": lambda t: 1 / np.cosh(t), "csch": lambda t: 1 / np.sinh(t), **over}
    return sp.lambdify(X, f, modules=[own, "numpy", "scipy"] if _HAS_SCIPY else [own, "numpy"])


try:
    import scipy  # noqa: F401
    _HAS_SCIPY = True
except ImportError:
    _HAS_SCIPY = False


def _bound(z) -> float:
    return math.inf if z == sp.oo else -math.inf if z == -sp.oo else float(sp.N(z, 17))


def slow_area(f, a, b):
    """area() for a tail that dies out only like 1/(x ln^2 x): the same integral on a logarithmic scale.

    x = e^t on (a, oo) with a >= 0, and x = (a + b e^t)/(1 + e^t) between finite ends, put in symbolically so that ln x
    becomes t itself.
    """
    a, b = (sp.sympify(z) for z in ((a, b) if _bound(a) < _bound(b) else (b, a)))
    T = sp.Symbol("t", real=True)
    if a.is_negative and b == sp.oo or a == -sp.oo:
        return None
    x = sp.exp(T) if b == sp.oo else (a + b * sp.exp(T)) / (1 + sp.exp(T))
    y = f.subs(X, x) * sp.diff(x, T)
    y = y.replace(sp.log, lambda z: sp.expand_log(sp.log(sp.factor(sp.together(z))), force=True))
    y = y.replace(sp.atan, lambda z: sp.atan(sp.cancel(sp.together(z))))
    y = sp.expand_log(sp.powsimp(sp.factor(sp.together(y))), force=True)
    low = _bound(sp.log(a)) if b == sp.oo and a != 0 else -math.inf
    r = area(_numeric(y.subs(T, X)), low, math.inf)
    if r is None:
        return None
    with np.errstate(all="ignore"):
        points = np.asarray(_numeric(x.subs(T, X))(r[0]), dtype=float)
    return (points, *r[1:]) if np.isfinite(points).all() and (np.diff(points) > 0).all() else None


def variants(q: texmath.Integral) -> list[tuple[str, texmath.Integral]]:
    """The integral itself when it has no parameters, and small cases of a general n or of a year-sized number."""
    f = q.f
    scale, rest = f.as_independent(X, as_Add=False)
    if scale.is_number and abs(scale) > 10 ** 6 and rest.has(X):   # (2 sin x)^2027 carries a factor of 610 digits: no pattern in it
        f = rest
    exprs = [f] + [b for b in (q.lower, q.upper) if b is not None]
    big = sorted({int(n) for e in exprs for n in e.atoms(sp.Integer) if abs(int(n)) >= 50})
    params = sorted(q.params, key=str)

    def put(sub):
        f, *b = [e.xreplace(sub) if isinstance(e, sp.Basic) else e for e in exprs]
        return texmath.Integral(sp.sympify(f), X, *(b if b else (None, None)))

    out = [] if params else [("as printed", q)]
    if len(params) <= 2 and (params or big) and len(big) <= 3:
        for vals in ((2, 3), (3, 2), (sp.Rational(1, 2), sp.Rational(1, 3))):
            sub = dict(zip(params, map(sp.sympify, vals)))
            if big:
                if vals[0] == sp.Rational(1, 2):
                    continue
                shift = min(abs(n) for n in big) - vals[0]
                sub |= {sp.Integer(n): sp.Integer((abs(n) - shift) * (1 if n > 0 else -1)) for n in big}
            out.append((f"small case {vals[0]}", put(sub)))
    return out


def _state(f, x: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Sign of f (9 where it is not a real number) and its size, at each point."""
    y = np.broadcast_to(np.asarray(f(x), dtype=complex), x.shape)
    ok = np.isfinite(y) & (np.abs(y.imag) <= 1e-12 * (1e-300 + np.abs(y.real)))
    return np.where(ok, np.sign(y.real), 9), np.where(ok, np.abs(y.real), np.nan)


def _cuts(f, grid: np.ndarray) -> list[tuple[int, float]]:
    """(grid position, point) of every place where f changes sign, touches zero, blows up or stops being real."""
    s, size_ = _state(f, grid)
    k = np.nonzero(s[1:] != s[:-1])[0]
    lo, hi, left = grid[k], grid[k + 1], s[k]
    for _ in range(54 if len(k) else 0):
        mid = (lo + hi) / 2
        same = _state(f, mid)[0] == left
        lo, hi = np.where(same, mid, lo), np.where(same, hi, mid)
    out = list(zip(k.tolist(), ((lo + hi) / 2).tolist()))
    logs = np.log(np.maximum(size_, 1e-300))
    for way in (1, -1):   # +1: a dip that reaches zero, -1: a spike that blows up, both without a change of sign
        z = way * logs
        k = np.nonzero((z[1:-1] < z[:-2]) & (z[1:-1] <= z[2:]) & (s[1:-1] == s[:-2]) & (s[1:-1] == s[2:]))[0] + 1
        if not len(k) or len(k) > 400:
            continue
        lo, hi, start = grid[k - 1], grid[k + 1], z[k]
        for _ in range(70):
            m1, m2 = lo + (hi - lo) * 0.382, lo + (hi - lo) * 0.618
            v1, v2 = (way * np.log(np.maximum(_state(f, m)[1], 1e-300)) for m in (m1, m2))
            v1, v2 = np.where(np.isnan(v1), -np.inf, v1), np.where(np.isnan(v2), -np.inf, v2)
            lo, hi = np.where(v1 <= v2, lo, m1), np.where(v1 <= v2, m2, hi)
        at = (lo + hi) / 2
        depth = way * np.log(np.maximum(np.nan_to_num(_state(f, at)[1], nan=1e-300 if way == 1 else 1e300), 1e-300))
        out += [(int(i), float(c)) for i, c, d, z0 in zip(k, at, depth, start) if d < z0 - 18]
    out = sorted((i, 0.0 if abs(c) < 1e-13 else c) for i, c in out)
    return [w for j, w in enumerate(out) if j == 0 or w[1] - out[j - 1][1] > 1e-9 * max(1, abs(w[1]))]


def stretches(f, a: float | None = None, b: float | None = None) -> list[tuple[float, float]]:
    """Stretches between neighbouring zeros, poles and edges of the domain.

    Any substitution carries these points to the same points of the disguised integrand, so the area over a stretch has the
    same fingerprint whatever the printed bounds, or with none at all. With bounds: the first three from either end, because
    those are the ones a substitution keeps in place. Without: the five nearest the origin.
    """
    if a is not None:
        go, U = _line(a, b)
        u = np.linspace(-U * 0.9, U * 0.9, 1501)
        cuts = _cuts(f, go(u)[0])
        if not cuts:
            return []
        out = []
        for ends, at in (([a] + [c for _, c in cuts[:3]], [0] + [k for k, _ in cuts[:3]]),
                         ([b] + [c for _, c in cuts[::-1][:3]], [1500] + [k for k, _ in cuts[::-1][:3]])):
            for z, w, i, j in zip(ends, ends[1:], at, at[1:]):
                if abs(i - j) < 6:      # finer than the grid: which stretch this is cannot be told
                    break
                out.append((min(z, w), max(z, w)))
        # and the largest by area, which no substitution changes, for an integrand that oscillates at both ends
        x, jac = go(u)
        with np.errstate(all="ignore"):
            y = np.nan_to_num(np.abs(np.asarray(f(x) * jac, dtype=complex)), nan=0, posinf=0, neginf=0)
        inner = [(np.sum(y[i:j]), p, q) for (i, p), (j, q) in zip(cuts, cuts[1:]) if j - i >= 6]
        out += [(p, q) for _, p, q in sorted(inner, reverse=True)[:3]]
        return list(dict.fromkeys(out))
    for width in (14, 1.4, 0.14, 0.014, 0.0014, 400):
        grid = np.sort(np.append(np.linspace(-width, width, 1121) + 0.0000979 * width, 0.0))
        cuts = [c for _, c in _cuts(f, grid)]
        if cuts and len(cuts) <= 80:
            break
    if not cuts or len(cuts) > 80:
        return []
    ends = [-math.inf, *cuts, math.inf]
    spans = [(p, q) for p, q in zip(ends, ends[1:]) if q - p > 1e-9]
    mid = np.array([(max(p, -3 * width) + min(q, 3 * width)) / 2 for p, q in spans])
    real = np.abs(_state(f, mid)[0]) == 1
    return sorted((z for z, ok in zip(spans, real) if ok),
                  key=lambda z: (min(abs(z[0]), abs(z[1])) if z[0] * z[1] > 0 else 0, z[0] < 0))[:5]


def folded(f, a: float, b: float):
    """The integral folded onto half its range (x with a+b-x, or with 1/x), as a competitor using symmetry would write it."""
    if math.isfinite(a) and math.isfinite(b):
        m = (a + b) / 2
        return (lambda t: f(m + t) + f(m - t)), 0.0, (b - a) / 2
    if math.isinf(a) and math.isinf(b):
        return (lambda t: f(t) + f(-t)), 0.0, math.inf
    if a == 0 and math.isinf(b):
        return (lambda t: f(t) + f(1 / t) / t ** 2), 0.0, 1.0
    return None


def _rows(points: np.ndarray, label: str) -> list[tuple]:
    rows = {k: r for k, r in fingerprint_rows(points).items() if not close(r, PLAIN)}   # a plain row says "constant"
    if not rows or len(rows) > 3 and all(close(r, next(iter(rows.values()))) for r in rows.values()):
        return []       # an area squeezed into a spike looks the same through every substitution: it says nothing about the function
    small = lambda d: {k: x.astype(np.float32) for k, x in d.items()}  # noqa: E731
    return [(label, small(rows), small({k: r for k, r in fingerprint_rows(points[::-1]).items() if k in rows}))]


def analyze_integral(q: texmath.Integral, deep: bool = False) -> dict:
    st = structures(q.f, deep)
    cut = st.index("|")
    out = {"fine": st[:cut], "coarse": st[cut + 1:], "size": size(st[0]), "value": None, "rows": [],
           "samples": [None, None], "definite": q.lower is not None}
    with warnings.catch_warnings(), np.errstate(all="ignore"):
        warnings.simplefilter("ignore")
        for label, v in variants(q):
            try:
                f = _numeric(v.f)
                spans = []
                if v.lower is not None:
                    a, b = _bound(v.lower), _bound(v.upper)
                    if a != b:
                        a, b = min(a, b), max(a, b)
                        spans.append((a, b, label))
                        r = area(f, a, b)
                        if r is None and label == "as printed":
                            r = _within(6, slow_area, v.f, v.lower, v.upper)
                            if r is not None and _bound(v.lower) > _bound(v.upper):
                                r = r[0], -r[1], r[2]
                        if r is not None:
                            if label == "as printed":
                                out["value"] = r[1]
                            out["rows"] += _rows(r[0], label)
                            h = folded(f, a, b)
                            r = area(*h) if h else None
                            if r is not None and abs(r[1]) > 1e-9 * r[2]:
                                out["rows"] += _rows(r[0], "folded in half, " + label)
                if label.endswith("3"):
                    continue
                if label == "as printed":
                    for k, pts in enumerate(SAMPLES):
                        y = np.broadcast_to(np.asarray(f(pts), dtype=complex), pts.shape)
                        if np.isfinite(y).all() and np.abs(y.imag).max() < 1e-12 and np.abs(y).max() > 1e-250 and np.ptp(y.real) > 0:
                            out["samples"][k] = y.real / y.real[np.argmax(np.abs(y))]
                seen = [(p, q) for p, q, _ in spans]
                for p, q in [*(stretches(f, *seen[0]) if seen else []), *(stretches(f) if label == "as printed" else [])]:
                    if any((p == c or abs(p - c) < 1e-9) and (q == d or abs(q - d) < 1e-9) for c, d in seen):
                        continue
                    seen.append((p, q))
                    r = area(f, p, q)
                    if r is not None:
                        out["rows"] += _rows(r[0], "between zeros, " + label)
            except TimeoutError:
                raise
            except Exception:  # noqa: BLE001 - a function numpy cannot evaluate just has no fingerprint
                continue
    return out


def read_integrals(statement: str, sympy_fields: dict | None = None, var: str = "x") -> list[texmath.Integral]:
    """The integrals of one known problem: its checked sympy form if there is one, else every one its text prints."""
    if sympy_fields and sympy_fields.get("integrand"):
        import ibee
        try:
            sym, loc = ibee._locals(var.strip() or "x")
            put = lambda s: sp.sympify(ibee._sym(s, loc)).subs(sym, X)  # noqa: E731
            lo, hi = sympy_fields.get("lower"), sympy_fields.get("upper")
            if (lo in (None, "")) != (hi in (None, "")):
                raise ValueError("one bound only: a slip in the transcription, so the printed statement decides")
            q = texmath.Integral(put(sympy_fields["integrand"]), X, put(lo) if lo not in (None, "") else None,
                                 put(hi) if hi not in (None, "") else None)
            params = {s: sp.Symbol(s.name, positive=True) for s in q.params}
            return [texmath.Integral(*(e.xreplace(params) if isinstance(e, sp.Basic) else e for e in q))]
        except TimeoutError:
            raise
        except Exception:  # noqa: BLE001 - fall back to the printed statement
            pass
    out = []
    for piece in (texmath.pieces(statement) or [statement])[:4]:
        try:
            out.append(texmath.parse_integral(piece))
        except (texmath.TexError, ValueError, TypeError, AttributeError, RecursionError, ZeroDivisionError):
            continue
    return out


def analyze(statement: str, sympy_fields: dict | None = None, var: str = "x", deep: bool = False) -> list[dict]:
    """Everything the engine knows about the integrals of one problem; empty when none can be read."""
    return [analyze_integral(q, deep) for q in read_integrals(statement, sympy_fields, var)
            if X in q.f.free_symbols and not q.f.has(sp.zoo, sp.nan)]


# ---------------------------------------------------------------- many at once
def _worker(conn) -> None:
    def ring(*_):
        raise TimeoutError()
    signal.signal(signal.SIGALRM, ring)
    try:
        import resource
        resource.setrlimit(resource.RLIMIT_DATA, (3 << 30, 3 << 30))
    except Exception:  # noqa: BLE001 - not available everywhere; the parent still enforces the time limit
        pass
    while True:
        try:
            item = conn.recv()
        except EOFError:
            return
        signal.alarm(15)
        try:
            out = analyze(*item)
        except BaseException:  # noqa: BLE001 - one hostile formula must not stop the build
            out = []
        signal.alarm(0)
        conn.send(out)


def analyze_many(items: list[tuple], workers: int | None = None, progress=None) -> list[list[dict]]:
    """Analyze many statements in worker processes; one that hangs or dies is replaced and its item left unread."""
    workers = min(workers or max(1, (os.cpu_count() or 4) - 2), max(1, len(items)))
    ctx = mp.get_context("fork")
    results: list = [[] for _ in items]
    pending, done = list(range(len(items)))[::-1], 0

    def start():
        mine, theirs = ctx.Pipe()
        p = ctx.Process(target=_worker, args=(theirs,), daemon=True)
        p.start()
        theirs.close()
        return [p, mine, None, 0.0]

    pool = [start() for _ in range(workers)]
    try:
        while pending or any(w[2] is not None for w in pool):
            for w in pool:
                if w[2] is None and pending:
                    w[2], w[3] = pending.pop(), time.monotonic()
                    w[1].send(items[w[2]])
            mp.connection.wait([w[1] for w in pool if w[2] is not None], timeout=1)
            for k, w in enumerate(pool):
                if w[2] is None:
                    continue
                try:
                    if w[1].poll():
                        results[w[2]] = w[1].recv()
                    elif w[0].is_alive() and time.monotonic() - w[3] < 25:
                        continue
                    else:
                        raise EOFError
                except (EOFError, ConnectionResetError):
                    w[0].kill()
                    pool[k] = start()
                w[2] = None
                done += 1
                if progress and done % 5000 == 0:
                    progress(done)
    finally:
        for w in pool:
            w[0].kill()
    return results


# ---------------------------------------------------------------- text
def plain_text(statement: str) -> str:
    """The statement with typesetting, variable name and spacing removed."""
    s = texmath.clean(str(statement))
    s = re.sub(r"\\(?:" + "|".join(sorted(texmath.DROP)) + r")(?![a-zA-Z])", " ", s)
    found = texmath.differentials(s)
    if found and found[-1][2] != "x":
        name = found[-1][2]
        old = rf"\\{name}(?![a-zA-Z])" if len(name) > 1 else rf"(?<![a-zA-Z\\]){name}(?![a-zA-Z])|(?<=d){name}(?![a-zA-Z])"
        s = re.sub(old, " x ", s)
    s = s.replace(r"\ln", r"\log").replace(r"\lvert", "|").replace(r"\rvert", "|")
    s = re.sub(r"\\(?:cdot|times|text|mathrm|operatorname|quad|qquad)(?![a-z])", "", s)
    return re.sub(r"[{}\s$]", "", s).rstrip(".,;")


def mask(text: str) -> str:
    return re.sub(r"\d+", "#", text)


_PERM = np.random.RandomState(7).randint(1, (1 << 31) - 1, size=(2, 48), dtype=np.int64)


def minhash(masked: str) -> np.ndarray:
    grams = {masked[i:i + 4] for i in range(max(1, len(masked) - 3))}
    h = np.array([zlib.crc32(g.encode()) & 0x7FFFFFFF for g in grams], dtype=np.int64)
    return ((h[:, None] * _PERM[0] + _PERM[1]) % ((1 << 31) - 1)).min(0).astype(np.int32)


# ---------------------------------------------------------------- the index
@dataclass
class Hit:
    level: str       # block | adjudicate | near
    signal: str      # text | structure | fingerprint | value | integrand
    src: str
    statement: str
    why: str
    score: float
    group: object = None   # hits with the same group are one problem printed several times
    more: int = 0          # how many further copies the line-up leaves out
    family: object = None  # hits of one family equal this problem by the same signal, so they equal each other too
    partial: bool = False  # only some stretch of the two problems agrees: the weakest kind of lead


@dataclass
class Report:
    status: str      # block | adjudicate | pass | uncheckable
    hits: list[Hit] = field(default_factory=list)
    lineup: list[Hit] = field(default_factory=list)


class Index:
    """Statements and their analyses, laid out for vectorized search."""

    def __init__(self, entries: list[dict], analyses: list[list[dict]]):
        self.entries = entries
        n = len(entries)
        self.text = [e.get("text") or plain_text(e["statement"]) for e in entries]
        self.masked = [mask(t) for t in self.text]
        self.hashes = np.stack([minhash(m) for m in self.masked]) if n else np.zeros((0, 48), np.int32)
        self.size = np.array([max((a["size"] for a in L), default=0) for L in analyses], dtype=np.int32)
        self.value = np.array([L[0]["value"] if len(L) == 1 and L[0]["value"] else np.nan for L in analyses])
        for i, e in enumerate(entries):
            if np.isnan(self.value[i]) and e.get("value") is not None:
                self.value[i] = e["value"]
        self.group = [L[0]["fine"][0] if len(L) == 1 else m for L, m in zip(analyses, self.masked)]
        self.official = [e.get("tier") in OFFICIAL for e in entries]
        self.definite = [all(a["definite"] for a in L) for L in analyses]
        self.fine, self.coarse = {}, {}
        rows, owner, tag = [], [], []
        samples, self.sample_owner = [[], []], [[], []]
        for i, a in ((i, a) for i, L in enumerate(analyses) for a in L):
            for table, key in ((self.fine, "fine"), (self.coarse, "coarse")):
                for s in a[key]:
                    table.setdefault(s, []).append(i)
            for k in (0, 1):
                if a["samples"][k] is not None:
                    samples[k].append(a["samples"][k])
                    self.sample_owner[k].append(i)
            for label, forward, _ in a["rows"]:
                for name, r in forward.items():
                    rows.append(r)
                    owner.append(i)
                    tag.append((label, name))
        order = np.argsort([r[0] for r in rows]) if rows else np.zeros(0, int)
        self.rows = np.array(rows, dtype=np.float32)[order] if rows else np.zeros((0, 6), np.float32)
        self.owner = np.array(owner, dtype=np.int32)[order] if rows else np.zeros(0, np.int32)
        self.tag = [tag[k] for k in order]
        self.samples = [np.array(z) if z else np.zeros((0, 6)) for z in samples]
        self.parsed = sum(bool(L) for L in analyses)

    # -- one signal each; every method returns {entry number: (score, why)}
    def by_text(self, statement: str) -> dict[int, tuple[float, float]]:
        t, m = plain_text(statement), mask(plain_text(statement))
        if not self.entries:
            return {}
        est = (self.hashes == minhash(m)).mean(1)
        out, matcher = {}, difflib.SequenceMatcher(None, autojunk=False)
        for i in np.argsort(-est)[:60]:
            if est[i] < 0.12:
                break
            matcher.set_seqs(m, self.masked[i])
            r = matcher.ratio()
            if r >= 0.6:
                out[int(i)] = (r, difflib.SequenceMatcher(None, t, self.text[i], autojunk=False).ratio())
        return out

    def by_structure(self, a: dict) -> dict[int, tuple[str, int, str]]:
        out = {}
        for key, table in (("coarse", self.coarse), ("fine", self.fine)):
            for s in a[key]:
                for i in table.get(s, ()):
                    out[i] = (key, size(s), s)
        return out

    def owners(self, r: np.ndarray) -> set[int]:
        """Every entry that has this row."""
        if not len(self.rows):
            return set()
        tol, first = FP_TOL * (0.05 + abs(float(r[0]))) * 1.2, self.rows[:, 0]
        lo, hi = np.searchsorted(first, r[0] - tol), np.searchsorted(first, r[0] + tol)
        near = np.all(np.abs(self.rows[lo:hi] - r) <= FP_TOL * (0.05 + np.abs(r)), axis=1)
        return {int(self.owner[k]) for k in np.nonzero(near)[0] + lo}

    def standard(self, members: set[int]) -> bool:
        """Do these entries, which agree on something, include a drill, or are they simply many? Then it proves no copy."""
        return bool(members) and (min(self.size[i] for i in members) < KERNEL_SIZE or len({self.group[i] for i in members}) > COMMON_KERNEL)

    def by_fingerprint(self, a: dict, bank: Index | None = None) -> dict[int, tuple[str, tuple, int, bool]]:
        """{entry number: (why, which of our stretches equals which of theirs, how many of our stretches have a match,
        is it standard in the bank)}: the most telling match of each entry."""
        out, agree = {}, {}
        first = self.rows[:, 0] if len(self.rows) else None
        if first is None:
            return out
        for label, forward, backward in a["rows"]:
            common = None
            for way, table in (("", forward), ("reversed ", backward)):
                for name, r in table.items():
                    tol = FP_TOL * (0.05 + abs(float(r[0]))) * 1.2
                    lo, hi = np.searchsorted(first, r[0] - tol), np.searchsorted(first, r[0] + tol)
                    if hi > lo:
                        near = np.all(np.abs(self.rows[lo:hi] - r) <= FP_TOL * (0.05 + np.abs(r)), axis=1)
                        for k in np.nonzero(near)[0] + lo:
                            theirs = self.tag[k]
                            i, pair = int(self.owner[k]), (label, theirs[0])
                            agree.setdefault(i, set()).add(label)
                            if bank and common is None:     # does this stretch come down to a standard kernel in any way?
                                common = any(bank.standard(bank.owners(q)) for t in (forward, backward) for q in t.values())
                            rank = (self.whole(pair, i, a), not common)
                            if i not in out or rank > (self.whole(out[i][1], i, a), not out[i][2]):
                                out[i] = (f"{way}{name} here matches {theirs[1]} there"
                                          + ("" if label == theirs[0] == "as printed" else f" ({label}; {theirs[0]})"), pair, common)
        return {i: (why, pair, len(agree[i]), common) for i, (why, pair, common) in out.items()}

    def whole(self, pair: tuple, i: int, a: dict) -> bool:
        """Does this match cover a whole problem, and not just stretches that two problems happen to share?"""
        if any("small case" in label for label in pair):
            return False
        return "as printed" in pair or (not a["definite"] or not self.definite[i]) and not any("folded" in z for z in pair)

    def by_integrand(self, a: dict) -> set[int]:
        """Entries whose integrand is a multiple of ours. Two ranges of x are sampled, and every range that both
        functions can be evaluated on must agree: x^55 swamps any other term above 1, and min(x, 3) is x below 3."""
        agree, differ = set(), set()
        for k in (0, 1):
            if a["samples"][k] is not None:
                near = np.all(np.abs(self.samples[k] - a["samples"][k]) < 1e-9, axis=1)
                for j, same in enumerate(near):
                    (agree if same else differ).add(self.sample_owner[k][j])
        return agree - differ

    def by_value(self, values: list[float]) -> dict[int, str]:
        out = {}
        for v in values:
            if not v or not math.isfinite(v) or abs(v) < 1e-12 or simple_ratio(v, 400):
                continue
            with np.errstate(all="ignore"):
                r = self.value / v
                best = np.zeros(len(r), bool)
                for q in range(1, 13):
                    p = r * q
                    best |= (np.abs(p - np.round(p)) <= VALUE_TOL * np.abs(p) * 5) & (np.abs(np.round(p)) >= 1) & (np.abs(p) <= 60)
            for i in np.nonzero(best)[0]:
                out[int(i)] = f"value {self.value[i]:.12g} = {self.value[i] / v:.6g} x {v:.12g}"
        return out


def simple_ratio(v: float, limit: int) -> bool:
    """A plain fraction: too many integrals share it for the value to mean anything. A number like 1001000 is not plain."""
    if abs(v) > 5 * limit and abs(v - round(v)) <= 1e-10 * abs(v):
        return round(abs(v)) % 1000 == 0 and round(abs(v)) // 1000 <= 10
    for q in range(1, limit + 1):
        p = v * q
        if abs(p - round(p)) <= 1e-10 * max(1, abs(p)):
            return True
    return False


def compare(index: Index, statement: str, analyses: list[dict], values: list[float], skip=lambda src: False, bank: Index | None = None) -> list[Hit]:
    """Every known problem that one of the signals connects to this one. With `bank`, the index holds the other problems of a
    database: too few to show what is standard, so the bank is asked how common an agreement is."""
    hits: dict[int, Hit] = {}

    def add(i, level, signal, why, score, family=None, partial=False):
        e = index.entries[i]
        rank = {"block": 2, "adjudicate": 1, "near": 0}
        old = hits.get(i)
        score += 0.7 * index.official[i]
        if old is None or (rank[level], score) > (rank[old.level], old.score):
            note = f"; also {old.why}" if old and old.signal != signal else ""
            hits[i] = Hit(level, signal, e["src"], e["statement"], why + note, score,
                          index.group[i], family=family, partial=partial)
        elif old.signal != signal and signal not in old.why:
            old.why += f"; also {why}"
            old.score += 0.1

    texts = index.by_text(statement)
    for i, (masked, exact) in texts.items():
        if exact == 1 or exact >= BLOCK_TEXT and not index.size[i]:   # one character can make another integral, so a
            add(i, "block", "text", f"the same statement ({exact:.2f})", 3 + exact)            # near-copy blocks alone only if no formula can be compared
        elif masked >= 0.985:
            add(i, "block" if index.size[i] >= BLOCK_SIZE or not index.size[i] and len(index.masked[i]) > 24 else "adjudicate",
                "text", "the same statement with other numbers", 2.5 + masked)
        elif masked >= NEAR_TEXT:
            add(i, "adjudicate", "text", f"a similar statement ({masked:.2f})", masked)
        else:
            add(i, "near", "text", f"wording {masked:.2f}", masked - 0.5)
    for a in analyses:
        # A long integrand that collapses to sin^2 x is not the drill "integrate sin^2 x": most problems end in a drill. Being
        # the same function is proof only when that function is nobody's drill and the known problem is itself substantial.
        same = index.by_integrand(a)
        telling = a["size"] >= BLOCK_SIZE and not index.standard(same) and not (same and bank and bank.standard(bank.by_integrand(a)))
        for i in same:
            add(i, "block" if telling and index.size[i] >= BLOCK_SIZE else "adjudicate", "integrand",
                "the same integrand up to a constant factor", 3, "integrand")
        for i, (kind, n, shape) in index.by_structure(a).items():
            if kind == "fine":     # the outline of a series hides what its terms depend on, so it proves nothing by itself
                add(i, "block" if n >= BLOCK_SIZE and "Sum(" not in shape else "adjudicate", "structure", "the same formula with other numbers", 2, shape)
            else:
                add(i, "adjudicate", "structure", "the same shape with other numbers and powers", 1.5, shape)
        with np.errstate(all="ignore"):
            prints = index.by_fingerprint(a, bank)
        members: dict[tuple, list[int]] = {}
        for i, (_, family, _, _) in prints.items():
            members.setdefault(family, []).append(i)
        # Two problems that share only part of their area, or that both come down to a standard kernel such as du/u^3, are
        # different problems: reviewers see them, but only a match of the whole printed integrals blocks by itself.
        proof = {f for f, m in members.items() if not index.standard(m)}
        for i, (why, family, agree, common) in prints.items():
            whole = index.whole(family, i, a)
            # A year-sized number is compared through small cases: when several of them agree, so does the pattern.
            pattern = all(label.startswith("small case") for label in family)
            weak = (1.9 + 0.1 * min(agree, 4), "small cases") if pattern else (1.4 + 0.1 * min(agree - 1, 4), None, True)
            add(i, "block" if family in proof and whole and not common and a["size"] >= KERNEL_SIZE else "adjudicate", "fingerprint",
                f"equal after a substitution: {why}", *((2.8, family) if whole else weak))
    equal = {i: w for i, w in index.by_value(values).items() if not skip(index.entries[i]["src"])}
    if len(equal) <= COMMON_VALUE:
        for i, why in equal.items():
            add(i, "adjudicate", "value", f"the same {why}", 2.1)   # few integrals share an exact value, and no disguise changes it
    return sorted((h for h in hits.values() if not skip(h.src)), key=lambda h: ({"block": 0, "adjudicate": 1, "near": 2}[h.level], -h.score))


def lineup(hits: list[Hit], n: int = LINEUP) -> list[Hit]:
    """The hits a reviewer must rule on: the strongest first, each known problem once however often it was printed, and
    at most FAMILY problems that all equal this one by the same signal, so that they cannot crowd out the others."""
    out, first, family, partial = [], {}, {}, 0
    for h in hits:
        if h.group is not None and h.group in first:
            first[h.group].more += 1
        elif h.family is not None and len(family.get(h.family, ())) >= FAMILY:
            family[h.family][0].more += 1
        elif h.partial and partial >= FAMILY and n <= LINEUP:
            continue
        elif len(out) < n:
            partial += h.partial
            first[h.group] = h
            out.append(h)
            if h.family is not None:
                family.setdefault(h.family, []).append(h)
    return out


# ---------------------------------------------------------------- a problem against the bank and the database
def summed(integrand: str, var: str = "x") -> str | None:
    """The integrand with its sums and products worked out, so that a known function cannot hide behind its series.
    None when there is no closed form that is short enough to write out: the powers of a year have thousands of digits."""
    import ibee
    loc = ibee._locals(var)[1]

    def closed(e):      # sympy answers with a Piecewise: take the branch where the series converges
        return e.doit().replace(lambda r: isinstance(r, sp.Piecewise) and r.has(sp.Sum, sp.Product), lambda r: r.args[0].expr)

    def plain():
        f = sp.sympify(ibee._sym(integrand, loc)).replace(lambda e: isinstance(e, (sp.Sum, sp.Product)), closed)
        return str(f) if not f.has(sp.Sum, sp.Product, sp.zoo, sp.nan) and sp.count_ops(f) <= 400 else None
    return _within(15, plain)


def problem_items(p: dict) -> list[tuple]:
    """What to analyze for one problem file: the integrals it prints, and the integrand its answer check uses."""
    st = str(p.get("statement", ""))
    items = [(piece, None, "x", True) for piece in (texmath.integrals_in(st) or texmath.pieces(st))]
    v = p.get("verification") or {}
    if v.get("integrand"):
        fields = {k: str(v[k]) for k in ("integrand", "lower", "upper") if v.get(k) not in (None, "")}
        if v.get("method") == "family" and v.get("param"):
            fields = {k: re.sub(rf"(?<![A-Za-z_]){re.escape(str(v['param']))}(?![A-Za-z_])", f"({v.get('target')})", s)
                      for k, s in fields.items()}
        items.append((st, fields, str(v.get("var") or "x"), True))
        if re.search(r"\b(?:Sum|Product)\(", fields["integrand"]) and (plain := summed(fields["integrand"], str(v.get("var") or "x"))):
            items.append((st, {**fields, "integrand": plain}, str(v.get("var") or "x"), True))
    if v.get("expr"):   # an `expression` check: every integral inside it
        import ibee
        try:
            sym, loc = ibee._locals(str(v.get("var") or "x"))
            for q in ibee._sym(str(v["expr"]), loc).atoms(sp.Integral):
                (var, *bounds) = q.limits[-1]
                if len(q.limits) == 1:
                    items.append((st, {"integrand": str(q.function.subs(var, sym)),
                                       **({"lower": str(bounds[0]), "upper": str(bounds[1])} if len(bounds) == 2 else {})},
                                  str(v.get("var") or "x"), True))
        except Exception:  # noqa: BLE001 - the printed statement is compared anyway
            pass
    return items


def problem_values(p: dict) -> list[float]:
    """The exact answer as a number, when the answer check states one."""
    import ibee
    v = p.get("verification") or {}
    out = []
    try:
        loc = ibee._locals(str(v.get("var") or "x"))[1]
        e = sp.sympify(ibee._sym(v.get("answer", ""), loc))
        if v.get("param"):
            e = e.subs({s: v.get("target") for s in e.free_symbols if s.name == v["param"]})
        if not e.free_symbols and v.get("method") != "indefinite":
            z = complex(sp.N(e, 25))
            if abs(z.imag) < 1e-15 and math.isfinite(z.real):
                out.append(z.real)
    except Exception:  # noqa: BLE001 - no readable value: the integrals' own values are used
        pass
    return out


def check_problem(p: dict, known: Index, others: Index | None = None, analyses: list[list[dict]] | None = None) -> Report:
    """Compare one problem with the bank and with the rest of the database."""
    items = problem_items(p)
    found = [a for L in (analyses if analyses is not None else analyze_many(items, workers=2)) for a in L]
    if not found:
        return Report("uncheckable")
    values = problem_values(p) + [a["value"] for a in found if a["value"]]
    values = [v for i, v in enumerate(values) if all(abs(v - w) > 1e-9 * abs(v) for w in values[:i])]
    hits = compare(known, str(p.get("statement", "")), found, values)
    if others is not None:
        mine = f"database:{p.get('id')}"
        hits += compare(others, str(p.get("statement", "")), found, values, skip=lambda src: src == mine, bank=known)
        hits.sort(key=lambda h: ({"block": 0, "adjudicate": 1, "near": 2}[h.level], -h.score))
    status = next((h.level for h in hits if h.level != "near"), "pass")
    return Report(status, [h for h in hits if h.level != "near"], lineup(hits))


def cached_analyses(items: list[tuple], cache_file=None) -> list[list[dict]]:
    """Analyze, remembering earlier results on disk: a database problem is analyzed once, not at every check."""
    import hashlib
    import pickle
    if cache_file is None:
        return analyze_many(items, workers=4)
    keys = [hashlib.sha256(repr((ENGINE, it)).encode()).hexdigest()[:24] for it in items]
    try:
        cache = pickle.loads(cache_file.read_bytes())
    except Exception:  # noqa: BLE001 - absent or unreadable: start over
        cache = {}
    todo = [k for k, name in enumerate(keys) if name not in cache]
    if todo:
        cache |= {keys[k]: a for k, a in zip(todo, analyze_many([items[k] for k in todo], workers=4))}
        tmp = cache_file.with_name(f"{cache_file.name}.{os.getpid()}.tmp")
        tmp.write_bytes(pickle.dumps(cache, 5))
        os.replace(tmp, cache_file)
    return [cache[k] for k in keys]


def database_index(problems: list[dict], cache_file=None) -> Index:
    """The other problems of the database, searchable like the bank."""
    entries, items = [], []
    for p in problems:
        for it in problem_items(p) or [(str(p.get("statement", "")), None, "x", True)]:
            entries.append({"src": f"database:{p.get('id')}", "statement": str(p.get("statement", "")).strip()})
            items.append(it)
    return Index(entries, cached_analyses(items, cache_file))


# ---------------------------------------------------------------- the recall exam: does the engine see through disguises?
def _change_numbers(q: texmath.Integral, rng) -> texmath.Integral | None:
    """Other coefficients, exponents and years, as in "the same problem with 2026 instead of 3/2"."""
    ints = [n for n in q.f.atoms(sp.Integer) if abs(int(n)) >= 2]
    if not ints:
        return None
    sub = {n: sp.Integer(int(n) + int(math.copysign(rng.choice([1, 2, 3, 5]), int(n)))) for n in ints}
    f = q.f.xreplace(sub)
    return None if f == q.f else q._replace(f=f)


def _through(phi, back):
    """x = phi(x_new); `back` sends the old bounds to the new ones."""
    def go(q: texmath.Integral, rng):
        if q.lower is None:
            return None
        a, b = back(q.lower), back(q.upper)
        if any(z.has(sp.nan, sp.zoo, sp.I) or not z.is_extended_real for z in (a, b)):
            return None
        f = q.f.subs(X, phi) * sp.diff(phi, X)
        if (a > b) == True:  # noqa: E712 - sympy may leave the comparison unevaluated
            a, b, f = b, a, -f
        return texmath.Integral(f, X, a, b)
    return go


def _positive(q):
    return q.lower is not None and q.lower.is_nonnegative


def _reflect(q, rng):
    if q.lower is None:
        return None
    if q.lower.is_finite and q.upper.is_finite:
        return q._replace(f=q.f.subs(X, q.lower + q.upper - X))
    return texmath.Integral(q.f.subs(X, -X), X, -q.upper, -q.lower)


def _scale(q, rng):
    c = sp.Rational(rng.choice([2, 3, 4, 5]), rng.choice([1, 1, 3]))
    c = c if c != 1 else sp.Integer(2)
    b = [None if z is None else z / c for z in (q.lower, q.upper)]
    return texmath.Integral(q.f.subs(X, c * X), X, *b)


DISGUISES = {
    "changed numbers": ("numbers", _change_numbers, lambda q: True),
    "changed bounds": ("numbers", lambda q, rng: q._replace(lower=q.lower, upper=q.upper / 2) if q.lower is not None and
                       q.upper.is_finite and q.lower == 0 else None, lambda q: True),
    "rescaled": ("simple", _scale, lambda q: True),
    "reflected": ("simple", _reflect, lambda q: q.lower is not None),
    "x -> 1/x": ("simple", _through(1 / X, lambda z: sp.oo if z == 0 else 1 / z), _positive),
    "x -> x^2": ("substitution", _through(X ** 2, sp.sqrt), _positive),
    "x -> sqrt x": ("substitution", _through(sp.sqrt(X), lambda z: z ** 2), _positive),
    "x -> e^x": ("substitution", _through(sp.exp(X), lambda z: -sp.oo if z == 0 else sp.log(z)), _positive),
    "x -> ln x": ("substitution", _through(sp.log(X), sp.exp), lambda q: q.lower is not None),
    "x -> tan x": ("substitution", _through(sp.tan(X), sp.atan), lambda q: q.lower is not None),
    "x -> (1-x)/(1+x)": ("substitution", _through((1 - X) / (1 + X), lambda z: sp.Integer(-1) if z == sp.oo else (1 - z) / (1 + z)),
                         _positive),
    "x -> x/(1-x)": ("substitution", _through(X / (1 - X), lambda z: sp.Integer(1) if z == sp.oo else z / (1 + z)), _positive),
}


def to_latex(q: texmath.Integral) -> str:
    bounds = "" if q.lower is None else f"_{{{sp.latex(q.lower)}}}^{{{sp.latex(q.upper)}}}"
    return f"\\int{bounds} {sp.latex(q.f)}\\,dx"


def human(latex: str) -> str:
    """sympy's LaTeX as a person would type it."""
    for a, b in 2 * ((r"\{\\left\(((?:[^()]|\([^()]*\))*?) ?\\right\)\}", r"(\1)"), (r"\\log", r"\\ln"), (r"\\operatorname\{a(sin|cos|tan)\}", r"\\arc\1"),
                 (r"(?<=[_^])\{(\w)\}", r"\1"), (r"\\(ln|sin|cos|tan|sinh|cosh|tanh|arctan|arcsin)\(x\)", r"\\\1 x"), (r" +", " ")):
        latex = re.sub(a, b, latex)
    return latex


def tidy(q: texmath.Integral, seconds: int = 4) -> texmath.Integral:
    """Simplify the disguised integrand the way an author would before printing it."""
    def ring(*_):
        raise TimeoutError()
    old = signal.signal(signal.SIGALRM, ring)
    signal.alarm(seconds)
    try:
        g = sp.simplify(q.f)
        return q._replace(f=g) if not g.has(sp.nan, sp.zoo) else q
    except Exception:  # noqa: BLE001 - too hard to simplify: print it as it is
        return q
    finally:
        signal.alarm(0)
        signal.signal(signal.SIGALRM, old)


def exam_items(entry: dict, seed: int) -> list[tuple[str, str, str]]:
    """(kind, disguise, disguised statement) for one known problem."""
    import random
    rng = random.Random(f"{seed}:{entry['src']}")
    st = entry["statement"]
    pieces = texmath.pieces(st)
    out = [("verbatim", "same text", st)]
    if len(pieces) != 1:
        return out
    try:
        q = texmath.parse_integral(pieces[0])
    except (texmath.TexError, ValueError, TypeError, AttributeError, RecursionError, ZeroDivisionError):
        return out
    if any(p.name in ("x", "u", "e") for p in q.params) or X not in q.f.free_symbols:
        return out      # the letters would collide, or there is nothing to disguise
    u = sp.Symbol("u", real=True)
    out.append(("verbatim", "retyped with another variable", to_latex(q).replace(sp.latex(q.f), sp.latex(q.f.subs(X, u)))[:-1] + "u"))
    for name, (kind, change, applies) in DISGUISES.items():
        try:
            if not applies(q):
                continue
            new = change(q, rng)
            if new is None or new.f == q.f and new.lower == q.lower and new.upper == q.upper:
                continue
            new = new if kind == "numbers" else tidy(new)
            if X not in new.f.free_symbols:
                continue
            shown = to_latex(new)
            if len(shown) <= 400 and not re.search(r"\d{8}", shown):   # nobody prints such a problem
                out.append((kind, name, shown))
        except Exception:  # noqa: BLE001 - this disguise does not apply to this integral
            continue
    return out
