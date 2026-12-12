"""Bayesian probit item-response fit for the MIT bee calibration data (see harness/calib.py).

Each row of the data is one player on one live integral: solved within the limit or not. The model is

    P(solved_ij) = Phi(theta_j + beta_i),      theta_j = x_j . gamma + u_j

theta_j is how solvable integral j is within its own limit; beta_i is player i's ability (0 = an average
MIT top-16 qualifier); x_j are optional problem features with coefficients gamma; u_j ~ N(0, tau_u^2) is what
the features do not explain; beta_i ~ N(0, tau_b^2). Priors: gamma ~ N(0, 3^2), tau_u and tau_b uniform on
(0, 3).

It is fitted by the Albert-Chib Gibbs sampler (latent normal per result; every other conditional is Gaussian
or a truncated inverse-gamma), two chains. With 2-4 players per integral, tau_u is weakly identified and point
estimates understate the uncertainty, so everything is reported as posterior medians and 80% intervals.

Time enters only through a feature: with x_j = [1, log(L_j / T_j)] for a time estimate T_j,
theta_j = (log L_j - log T_j - delta) / sigma + u_j: the average qualifier's solve time is log-normal with
median T_j * exp(delta) and log-sd sigma, so gamma = (-delta/sigma, 1/sigma). This is a model, not a
measurement: the recordings never show solve times.
"""
from __future__ import annotations

import math

import numpy as np
from scipy.linalg import cho_factor, cho_solve, solve_triangular
from scipy.special import ndtr, ndtri
from scipy.stats import beta as beta_dist
from scipy.stats import spearmanr

GAMMA_SD = 3.0
TAU_MAX = 3.0
CHAINS, DRAWS, BURN = 2, 3000, 1000


class FitError(Exception):
    pass


def _design(rows, features):
    probs = sorted({r["problem"] for r in rows})
    solvers = sorted({r["solver"] for r in rows})
    pj = {p: k for k, p in enumerate(probs)}
    si = {s: k for k, s in enumerate(solvers)}
    j = np.array([pj[r["problem"]] for r in rows])
    i = np.array([si[r["solver"]] for r in rows])
    y = np.array([1.0 if r["solved"] else 0.0 for r in rows])
    if features is None:
        X = np.ones((len(probs), 1))
    else:
        missing = [p for p in probs if p not in features]
        if missing:
            raise FitError(f"no features for {len(missing)} problem(s), e.g. {missing[:3]}")
        X = np.array([np.asarray(features[p], float) for p in probs])
    return probs, solvers, j, i, y, X


def _tau_draw(rng, ss: float, m: int) -> float:
    """tau | u for a uniform(0, TAU_MAX) prior on tau: tau^2 ~ InvGamma((m-1)/2, ss/2) truncated to tau < TAU_MAX."""
    for _ in range(1000):
        t2 = (ss / 2) / rng.gamma((m - 1) / 2)
        if t2 < TAU_MAX ** 2:
            return math.sqrt(t2)
    return TAU_MAX


def _chain(j, i, y, X, grp, P, S, draws, burn, seed, o):
    rng = np.random.default_rng(seed)
    n, K = len(y), X.shape[1]
    d = K + P + S
    G = int(grp.max()) + 1
    J = np.zeros((n, d))
    J[:, :K] = X[j]
    J[np.arange(n), K + j] = 1.0
    J[np.arange(n), K + P + i] = 1.0
    JtJ = J.T @ J
    w = np.zeros(d)
    tu, tb = rng.uniform(0.3, 1.2, G), rng.uniform(0.3, 1.2)
    out = {"w": np.empty((draws, d)), "tau_u": np.empty((draws, G)), "tau_b": np.empty(draws)}
    members = [np.where(grp == g)[0] for g in range(G)]
    sgn = 2 * y - 1
    for it in range(burn + draws):
        eta = J @ w + o
        # latent z ~ N(eta, 1) truncated to z > 0 (solved) or z < 0 (missed). With s = +-1, the excess
        # e = s * (z - eta) is a standard normal truncated to e > -s * eta; sample it as -ndtri(U * Phi(s * eta)).
        e = -ndtri(rng.random(n) * ndtr(sgn * eta))
        z = eta + sgn * e
        prec = np.concatenate([np.full(K, GAMMA_SD ** -2), tu[grp] ** -2, np.full(S, tb ** -2)])
        c, low = cho_factor(JtJ + np.diag(prec), lower=True)
        mean = cho_solve((c, low), J.T @ (z - o))
        w = mean + solve_triangular(c, rng.standard_normal(d), lower=True, trans="T")
        for g, m in enumerate(members):
            tu[g] = _tau_draw(rng, float(np.sum(w[K + m] ** 2)), len(m))
        tb = _tau_draw(rng, float(np.sum(w[K + P:] ** 2)), S)
        # Joint rescaling moves (tau, block) -> (c tau, c block): the Gibbs steps above mix slowly along this
        # funnel when tau is small. The block's prior density is invariant under the move, so the Metropolis
        # ratio is the latent likelihood ratio times c (the log-scale proposal's Jacobian for a uniform prior).
        eta = J @ w + o
        blocks = [(K + m, np.isin(j, m), g) for g, m in enumerate(members)] + [(K + P + np.arange(S), None, -1)]
        for widx, rows_in, g in blocks:
            for _ in range(3):
                cc = math.exp(rng.normal(0, 0.3))
                tau = tu[g] if g >= 0 else tb
                if cc * tau >= TAU_MAX:
                    continue
                full = np.zeros(d)
                full[widx] = w[widx]
                shift = (cc - 1) * (J @ full)
                llr = -0.5 * np.sum((z - eta - shift) ** 2) + 0.5 * np.sum((z - eta) ** 2)
                if math.log(rng.random()) < llr + math.log(cc):
                    w[widx] *= cc
                    eta = eta + shift
                    if g >= 0:
                        tu[g] *= cc
                    else:
                        tb *= cc
        if it >= burn:
            k = it - burn
            out["w"][k], out["tau_u"][k], out["tau_b"][k] = w, tu, tb
    return out


def rhat(chains: list[np.ndarray]) -> float:
    """Split R-hat over chains of one scalar."""
    halves = []
    for c in chains:
        h = len(c) // 2
        halves += [c[:h], c[h:2 * h]]
    n = len(halves[0])
    means = np.array([h.mean() for h in halves])
    W = np.mean([h.var(ddof=1) for h in halves])
    B = n * means.var(ddof=1)
    return float(math.sqrt(((n - 1) / n * W + B / n) / W)) if W > 0 else float("nan")


def _summary(v: np.ndarray) -> dict:
    return {"median": float(np.median(v)), "lo80": float(np.quantile(v, 0.1)), "hi80": float(np.quantile(v, 0.9)),
            "mean": float(v.mean()), "sd": float(v.std())}


def _factor(logv: np.ndarray) -> dict:
    """Summary of a positive factor from its log draws (quantiles commute with exp; no overflow)."""
    q = np.quantile(logv, [0.1, 0.5, 0.9])
    return {"median": float(np.exp(q[1])), "lo80": float(np.exp(q[0])), "hi80": float(np.exp(q[2])),
            "log_sd": float(logv.std())}


def fit(rows, features=None, groups=None, draws=DRAWS, burn=BURN, chains=CHAINS, seed=2026, offsets=None):
    """Fit the model. rows: dicts with problem, solver, solved. features: {problem: vector} or None.
    groups: {problem: 0..G-1} giving each group its own tau_u (e.g. anchors vs the rest), or None.
    offsets: {problem: value} added to theta with a fixed coefficient of 1 (a known part of x . gamma), or None."""
    if not rows:
        raise FitError("no data")
    probs, solvers, j, i, y, X = _design(rows, features)
    P, S, K = len(probs), len(solvers), X.shape[1]
    grp = np.array([int((groups or {}).get(p, 0)) for p in probs])
    off = np.array([float((offsets or {}).get(p, 0.0)) for p in probs])
    runs = [_chain(j, i, y, X, grp, P, S, draws, burn, seed + 1000 * c, off[j]) for c in range(chains)]
    W = np.concatenate([r["w"] for r in runs])
    tu = np.concatenate([r["tau_u"] for r in runs])
    tb = np.concatenate([r["tau_b"] for r in runs])
    gamma = W[:, :K]
    theta = gamma @ X.T + W[:, K:K + P] + off                    # (draws, P)
    beta = W[:, K + P:]
    field = ndtr(theta / np.sqrt(1 + tb ** 2)[:, None])
    n = np.bincount(j, minlength=P)
    solved = np.bincount(j, y, minlength=P)
    diag = {f"gamma{k}": rhat([r["w"][:, k] for r in runs]) for k in range(K)}
    diag.update({f"tau_u{g}": rhat([r["tau_u"][:, g] for r in runs]) for g in range(tu.shape[1])})
    diag.update(tau_b=rhat([r["tau_b"] for r in runs]))
    return {
        "problems": {p: {**_summary(theta[:, k]), "n": int(n[k]), "solved": int(solved[k]),
                         "p_avg": float(ndtr(theta[:, k]).mean()), "p_field": float(field[:, k].mean())}
                     for k, p in enumerate(probs)},
        "solvers": {s: {**_summary(beta[:, k]), "n": int(np.sum(i == k))} for k, s in enumerate(solvers)},
        "gamma": [_summary(gamma[:, k]) for k in range(K)],
        "tau_u": [_summary(tu[:, g]) for g in range(tu.shape[1])], "tau_b": _summary(tb), "rhat": diag,
        "n_rows": int(len(y)), "n_draws": int(len(tb)),
        "_draws": {"gamma": gamma, "tau_u": tu, "tau_b": tb, "theta": theta, "problems": probs},
    }


def time_link(result, a: int = 0, b: int = 1, group: int = 0) -> dict:
    """delta, sigma and the residual factor from a fit with features [1, log(L/T)], from the posterior draws.

    gamma = (a, b), a = -delta/sigma, b = 1/sigma. Draws with b <= 0 (times uninformative) are reported as
    the share `slope_positive`; the rest summarize delta (log-time bias: the average qualifier's median time is
    T * exp(delta)), sigma (log-sd of solve times) and the residual factor exp(tau_u * sigma), the typical
    factor by which one problem's T is off beyond what binomial noise explains."""
    g, tu = result["_draws"]["gamma"], result["_draws"]["tau_u"][:, group]
    pos = g[:, b] > 0
    aa, bb, t = g[pos, a], g[pos, b], tu[pos]
    return {"slope_positive": float(pos.mean()), "delta": _summary(-aa / bb), "sigma": _summary(1 / bb),
            "residual_factor": _factor(t / bb), "bias_factor": _factor(-aa / bb)}


def correction(result, sigma: float, c: int = 0, t: int = 1, group: int = 1) -> dict:
    """The rater's time correction from a fit with offset log(L_j) / sigma and features [1, log T_rater]:
    theta_j = (log L_j - log t_j) / sigma + u_j with log t_j = alpha + beta log T_rater, so
    gamma = (-alpha/sigma, -beta/sigma). sigma (the spread of one qualifier's time around an integral's median)
    is fixed from elsewhere: log L alone cannot identify it, because harder integrals get longer limits.
    Returns alpha, beta, tau_u of `group` (the rated integrals), P(beta > 0) and the rater's per-integral error
    factor exp(tau_u * sigma)."""
    d = result["_draws"]
    g, tu = d["gamma"], d["tau_u"][:, group]
    beta = -g[:, t] * sigma
    return {"alpha": _summary(-g[:, c] * sigma), "beta": _summary(beta), "beta_positive": float((beta > 0).mean()),
            "tau_u": _summary(tu), "tau_b": _summary(d["tau_b"]), "error_factor": _factor(tu * sigma)}


def fixed_link(result, sigma: float, c: int = 0, group: int = 1) -> dict:
    """Check of time estimates T from a fit with offset log(L/T) / sigma and an intercept: theta_j =
    (log L_j - log T_j - delta) / sigma + u_j, gamma_c = -delta/sigma. Returns the bias factor exp(delta) (real
    median time ÷ T; 1 = unbiased) and the typical per-integral error factor exp(tau_u * sigma)."""
    d = result["_draws"]
    return {"bias_factor": _factor(-d["gamma"][:, c] * sigma), "error_factor": _factor(d["tau_u"][:, group] * sigma)}


def implied_time(result, pid: str, limit: float, b: int = 1) -> dict:
    """Problem pid's implied median time to a correct answer for the average qualifier, from a fit with the time
    link: theta_j = (log L - log t_j) / sigma, so log t_j = log L - sigma * theta_j (draws with a positive slope).
    It combines the anchor's T (through the link) with its own results."""
    d = result["_draws"]
    keep = d["gamma"][:, b] > 0
    j = d["problems"].index(pid)
    return _factor(math.log(limit) - d["theta"][keep, j] / d["gamma"][keep, b])


def band_factor(result, members: list[str], x: dict, a: int = 0, b: int = 1) -> tuple[dict, dict]:
    """(absolute, relative) time factors for a band of anchors, from the draws. x: {problem: log(L/T)}.

    Problem j's implied median time for the average qualifier is T_j * exp(delta - sigma * u_j). The absolute
    factor exp(delta - sigma * mean u) is real / T for the band (above 1: its times are too short); the relative
    factor exp(-sigma * mean u) is the band against the overall bias."""
    d = result["_draws"]
    idx = [d["problems"].index(p) for p in members]
    g = d["gamma"]
    keep = g[:, b] > 0
    ga, gb = g[keep, a], g[keep, b]
    resid = d["theta"][keep][:, idx] - (ga[:, None] + gb[:, None] * np.array([x[p] for p in members]))
    rel = -resid.mean(axis=1) / gb
    return _factor(-ga / gb + rel), _factor(rel)


def spearman(a, b) -> float:
    """Rank correlation; NaN when either side is constant (no ranking to compare)."""
    if len(set(a)) < 2 or len(set(b)) < 2:
        return float("nan")
    return float(spearmanr(a, b).statistic)


def rate_interval(k: int, n: int, level: float = 0.8) -> tuple[float, float]:
    """Jeffreys interval for a binomial rate k/n."""
    tail = (1 - level) / 2
    lo = 0.0 if k == 0 else float(beta_dist.ppf(tail, k + 0.5, n - k + 0.5))
    hi = 1.0 if k == n else float(beta_dist.ppf(1 - tail, k + 0.5, n - k + 0.5))
    return lo, hi
