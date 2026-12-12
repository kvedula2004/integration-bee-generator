---
name: integral-techniques
description: Canonical technique vocabulary for integration bee problems. Load whenever you choose, label, or search by technique — filling `meta.techniques` in a problems/<id>.yaml file, running `ibee.py query --technique`, picking which trick a new problem should test, or checking whether a technique is in-syllabus for a high-school (FAMAT/SMT), college (MIT/UK), or kaizo audience.
---

# Integral techniques: canonical IDs

> **House rules (override anything below, including real-contest data):** generated problems must
> have **elementary answers** (no G, γ, ζ(3)/odd ζ, Γ(p/q), Li, erf, Si, W, elliptic — π², √π, φ are fine),
> must print a **single integral** (never a double, triple or multiple integral, or an integral nested
> inside another's integrand; Feynman, Frullani and Fubini swaps are fine as solution routes)
> and must be **novel** (not an **exact match** of a known contest/research/exemplar problem or database
> problem: verbatim, or with only a rename, rescale, reflection or changed constant/year/bound). Real-contest material here is for calibration only. Details and enforcement:
> `integral-construction` → House rules; `ibee.py verify` runs all three checks.

`meta.techniques` is a **controlled vocabulary**. Use only the IDs in this file, spelled exactly
(kebab-case). They match `research/techniques-and-construction.md`; never rename one. Full entries
with recognition cues, canonical examples and verified answers are in
[references/catalog.md](references/catalog.md). Read the entry before building a problem on an
unfamiliar technique.

## Tagging rules

1. **Primary technique first**, the one the solver must spot. Then up to 3 secondary IDs for
   steps that cost real time. Do not tag trivial final steps (a closing `basic-antiderivative`).
2. Tag what the **intended solution** uses, not every route that works. If a faster unintended
   route exists, fix the problem (see `integral-construction`) or retag and re-rate it.
3. Need a technique that isn't listed? Prefer the nearest existing ID. Add a new one only if no
   ID fits after checking the catalog. Then add a row here and an entry in `references/catalog.md`
   in the same change, and never reuse or repurpose an old ID.
4. Construction methods (`C-…` IDs, see `integral-construction`) are **not** techniques. Put
   them in `meta.tags` as `construction:C-…`.
5. Level and time below are defaults. `meta.difficulty` and `meta.est_time_sec` describe the
   specific problem and can differ.
6. **Statements are single integrals (house rules).** Never tag a generated problem
   `multiple-integral`: its statement would be banned. Techniques that bring in a second integral
   (`feynman`, `frullani`, `fubini-swap`, `laplace-transform`, `limits-riemann-sum` read as a double
   integral) are solution routes and stay allowed, because the printed problem is still one integral.

Legend: **Lvl** HS = AP Calc BC / A-level, C = college bee (MIT regular season, UK R1), K = kaizo
(MIT finals and beyond). **Time** = live solve time for a strong solver who spots the trick.

## 1A. Foundations: substitution and algebra

| ID | Recognition cue | Lvl | Time |
|---|---|---|---|
| `basic-antiderivative` | sum of table forms, maybe after expanding | HS | 10–40 s |
| `algebraic-simplification` | ugly product/quotient that cancels; "secretly constant" | HS | 20–85 s |
| `exp-log-simplification` | exponent contains a log: x^{1/ln x}, a^{log_b x} | HS | 20–65 s |
| `u-sub` | a function together with its derivative | HS | 20–85 s |
| `log-derivative` | numerator is (a multiple of) the derivative of the denominator | HS | 10–40 s |
| `complete-the-square` | irreducible quadratic in a denominator or under a root | HS | 40–95 s |
| `add-subtract-split` | numerator nearly equals the denominator or its derivative; long division | HS | 30–125 s |
| `conjugate-multiply` | 1 ± sin x, 1 ± cos x, √a − √b in a denominator | HS | 40–95 s |
| `rationalizing-sub` | mixed radicals √x, ∛x; √(ax+b) | HS/C | 95–250 s |
| `trig-sub` | √(a²−x²), √(a²+x²), √(x²−a²) | HS | 65–190 s |
| `hyperbolic-sub` | √(x²±a²) where sec³ would be painful | C | 65–190 s |
| `euler-sub` | √(ax²+bx+c) together with 1/x or similar | C | 4–8.5 min |
| `reciprocal-pair` | palindromic numerator/denominator, x⁴+1; divide by x² | C | 2–4 min |
| `partial-fractions` | rational function with a factorable denominator | HS | 95 s–6.5 min |
| `hermite-ostrogradsky` | repeated factors (x²+1)ⁿ in a denominator | K | 4–10.5 min |
| `sophie-germain-factor` | x⁴+4, x⁴+1 in a denominator | C | 2–6.5 min |
| `chebyshev-binomial` | x^m (a+bxⁿ)^p | C/K | 2–6.5 min |

## 1B. Trigonometric and hyperbolic

| ID | Recognition cue | Lvl | Time |
|---|---|---|---|
| `trig-identities` | mixed frequencies, sin 3x next to sin x, product-to-sum | HS | 40–190 s |
| `trig-powers` | sin^m cos^n monomials | HS | 65–190 s |
| `wallis` | definite sinⁿ/cosⁿ over [0, π/2] (or a multiple) | HS/C | 30–85 s |
| `sec-tan-identities` | odd powers of sec, mixed sec/tan | HS/C | 40–190 s |
| `weierstrass` | a + b cos x + c sin x in a denominator | C (HS hard) | 2–6.5 min |
| `hidden-perfect-square` | √(1 ± sin 2x), √(1+cos x), nested radical | HS/C | 40–125 s |
| `orthogonality` | products of sin/cos with integer frequencies over a period | HS/C | 10–65 s |
| `dirichlet-kernel` | sin(nx)/sin x over [0, π] | C | 65–190 s |
| `trig-sum-identities` | arguments shifted by 2π/3, 2π/n | C | 40–125 s |
| `inverse-trig-identities` | arctan of a rational function; arctan x + arctan 1/x | C | 2–4 min |
| `hyperbolic` | sinh, cosh, sech; exponentials that combine into them | C | 65–250 s |

## 1C. Integration by parts family

| ID | Recognition cue | Lvl | Time |
|---|---|---|---|
| `ibp` | algebraic × (exp, trig or log) | HS | 65–125 s |
| `ibp-times-one` | a lone ln, arctan or arcsin | HS | 40–95 s |
| `ibp-tabular` | xⁿ × (eˣ, sin, cos) with n ≥ 2 | HS | 65–190 s |
| `ibp-cyclic` | eᵃˣ sin bx, sec³x: the integral returns | HS | 95–190 s |
| `reduction-formula` | large integer parameter n; Iₙ in terms of Iₙ₋₁ | C | 2–6.5 min |
| `self-referential` | I and a companion J with I ± J easy: sin/(sin+cos) | C | 95–250 s |
| `product-rule-reverse` | eˣ(f + f′), e^{g}(g′f + f′) | C (HS bee staple) | 40–190 s |
| `quotient-rule-reverse` | squared denominator, cross-term numerator | C (HS bee staple) | 40–190 s |
| `log-diff-reverse` | x^x or f^g times a (1 + ln x)-type factor | C | 30–95 s |
| `cancelling-nonelementary` | e^{x²}, sin x/x, 1/ln x with an extra factor that cancels | C/K | 95–250 s |
| `chain-recognition` | integrand is exactly (F∘g)′ for a nontrivial F | C/K | 2–6.5 min |

## 1D. Symmetry and reflection

| ID | Recognition cue | Lvl | Time |
|---|---|---|---|
| `symmetry-odd-even` | [−a, a] with odd garbage terms | HS | 10–65 s |
| `king-property` | x → a+b−x makes the denominator symmetric; [0, π/2] sin↔cos | HS/C | 65–190 s |
| `x-f-sin-x` | x · f(sin x) over [0, π] | C | 95–190 s |
| `exp-odd-symmetry` | even f / (1 + a^{odd g}) on [−a, a] | C (HS bee staple) | 65–125 s |
| `reciprocal-sub` | (0, ∞) or [1/a, a] with ln x, 1/(1+x²), 1/(1+xⁿ) | C | 65–190 s |
| `periodicity` | long intervals [0, nT]; \|sin\|, {x} | HS | 15–45 s |
| `geometric-area` | √(r²−(x−a)²), piecewise linear | HS | 20–65 s |
| `inverse-function-integral` | inverse with no closed form; ∫f + ∫f⁻¹ | C | 2–4 min |
| `lambert-w` | W(x) explicit, inverse of x eˣ — **only if W cancels/evaluates (e.g. W(e)=1) so the answer is elementary** | K | 2–4 min |

## 1E. Piecewise, discrete and non-smooth

| ID | Recognition cue | Lvl | Time |
|---|---|---|---|
| `abs-value-splitting` | \|polynomial\|, \|sin x\|, \|ln x\| | HS | 30–90 s |
| `floor-ceiling` | ⌊x⌋, ⌈x⌉, ⌊x²⌋, ⌊1/x⌋, ⌊log₂ x⌋ | HS→K | 2–8.5 min |
| `fractional-part` | {x}, {1/x}, {nx}; sums giving γ or ζ | C/K | 2–6.5 min |
| `min-max-piecewise` | max/min, sgn, piecewise definitions | HS→K | 2–10.5 min |
| `binomial-floor` | C(⌊x⌋, k), φ^{⌊x⌋}: integral is a finite sum | C/K | 2–6.5 min |

## 1F. Parameters, series and limits

| ID | Recognition cue | Lvl | Time |
|---|---|---|---|
| `feynman` | (xᵃ−1)/ln x, ln(1+ax²), parameter kills a log | C/K | 4–8.5 min |
| `parameter-differentiation-of-known` | xⁿ × a standard kernel (Gaussian, e^{−ax}) | C | 65–190 s |
| `laplace-transform` | sin x/x or (1−cos x)/x² with e^{−x} | K | 4–8.5 min |
| `fubini-swap` | difference of similar functions over a power of x (single-integral statement; the double integral appears only in the solution) | K | 4–8.5 min |
| `frullani` | (f(ax) − f(bx))/x on (0, ∞) | C | 40–125 s |
| `dirichlet-integral` | sin(ax)/x, sin²x/x², sin³x/x on (0, ∞) | C | 30–190 s |
| `gaussian` | e^{−ax²+bx} | C | 40–125 s |
| `beta-gamma` | xᵃ(1−x)ᵇ, (ln 1/x)ˢ, xⁿe^{−x}, fractional sin/cos powers | C/K | 65–250 s |
| `series-expansion` | ln(1±x)/x, arctan x/x, x^{−x}, an explicit Σ | C/K | 2–6.5 min |
| `geometric-series-swap` | 1/(eˣ∓1), ln x/(1−x) | C/K | 2–6.5 min |
| `limits-riemann-sum` | Σ f(k/n)/n, (n!/nⁿ)^{1/n} | HS/C | 65–190 s |
| `limit-of-integrals` | lim n∫xⁿ…, mass concentrating at an endpoint | C | 65–190 s |
| `ftc-leibniz` | derivative of an integral, nested integral sign | HS/C | 40–125 s |
| `infinite-expression` | "…": nested radicals, power towers, continued fractions | HS/C | 65–190 s |
| `telescoping-product` | ∏ cos(x/2ᵏ), telescoping sums of functions | K | 2–4 min |
| `functional-equation` | f given by a relation f(x) + 2f(1/x) = x | C | 2–4 min |

## 1G. Complex, special-function and kaizo methods

| ID | Recognition cue | Lvl | Time |
|---|---|---|---|
| `complex-exponential` | eᵃˣ cos bx; e^{cos x}cos(sin x) over [0, 2π] | C/K | 65–250 s |
| `contour` | rational × cos on ℝ, x^{s−1}/(1+x) | K | 2–6.5 min |
| `poisson-kernel` | ln(1 − 2a cos x + a²), 1/(1 − 2a cos x + a²) | K | 65–190 s |
| `log-sine` | ln sin, ln cos, ln tan on [0, π/2] or [0, π] | C/K | 2–6.5 min |
| `catalan` | arctan x/x, ln tan on [0, π/4], x/cosh x — **recognition/label only: never as a generated answer** | K | 2–4 min |
| `polylog` | ln x ln(1−x), ln²x/(1−x) — **generate only when the result is elementary (π² / π⁴ combos)** | K | 4–10.5 min |
| `glasser` | F(x − 1/x) or F(x − a/x) with an even kernel | K (UK: C) | 65–190 s |
| `hyperbolic-kernel` | xⁿ/sinh x, xⁿ/cosh x on (0, ∞) | K | 2–6.5 min |
| `ramanujan-mellin` | power series inside ∫₀^∞ x^{s−1}(…) | K | 4–10.5 min |
| `special-function-answer` | answer needs erf, Si, Li₂, Ei, W, elliptic K — **labels research problems only; forbidden for generation** | K | n/a |

## 1H. Extensions (beyond the research taxonomy; use sparingly)

| ID | Recognition cue | Lvl | Time |
|---|---|---|---|
| `notation-trap` | wrong differential (∫ f(x) dn), integrand constant in the variable | HS/C | 10–40 s |
| `digit-expansion` | ⌊bᵏx⌋ − b⌊b^{k−1}x⌋, binary-digit functions | K | 4–8.5 min |
| `iterated-function` | f(f(f(x))) or nested logs with a fixed point | K | 4–8.5 min |
| `multiple-integral` | ∬ or ∭ (polar/spherical, probability E[max]) — **labels research problems only: a generated statement is never a double/multiple integral** | n/a | n/a |

## Syllabus by audience

Use this to set `meta.audience` and to decide whether a technique is allowed.

**High school (FAMAT, SMT, BMT, Pitt; `audience: high-school`).** An AP-BC student plus at most
**one** bee-culture trick. Answers are elementary.
- *Core:* all of 1A except `euler-sub`, `hermite-ostrogradsky`, `chebyshev-binomial`. 1B except
  `dirichlet-kernel`, `trig-sum-identities` (OK at the hard tier). All of 1C except
  `cancelling-nonelementary` and `chain-recognition` (hard tier only). `symmetry-odd-even`,
  `king-property`, `periodicity`, `geometric-area`, `abs-value-splitting`, easy `floor-ceiling`,
  `min-max-piecewise`, `limits-riemann-sum`, `ftc-leibniz`, `notation-trap`.
- *Bee-culture tier (D4–6):* `exp-odd-symmetry`, `reciprocal-sub`, `x-f-sin-x`, `weierstrass`,
  `product-rule-reverse`, `quotient-rule-reverse`, `log-diff-reverse`, `inverse-function-integral`,
  `infinite-expression`, `limit-of-integrals`, `fractional-part` (telescoping/ζ(2) only),
  `beta-gamma` with **integer** parameters, `wallis`.
- *Allowed only as quoted facts, or with a hint:* `gaussian`, `dirichlet-integral`, `log-sine`,
  ζ(2). `feynman` only at the hardest tier, and only when an elementary route also exists.
- *Never:* `contour`, `polylog` (beyond ζ(2)), `catalan`, `glasser`, `hyperbolic-kernel`,
  `ramanujan-mellin`, `lambert-w`, `special-function-answer`, non-integer Γ values.

**College (MIT regular season through semis, UK R1/R3; `audience: college`).** Everything in HS
plus `euler-sub`, `reciprocal-pair`, `sophie-germain-factor`, `chebyshev-binomial`, `hyperbolic`,
`dirichlet-kernel`, `inverse-trig-identities`, `cancelling-nonelementary`, `chain-recognition`,
`feynman`, `frullani`, `dirichlet-integral`, `gaussian`, `beta-gamma` (non-integer, with Γ values),
`series-expansion`, `geometric-series-swap`, `log-sine`, `complex-exponential`, `binomial-floor`,
`functional-equation`, `reduction-formula`.
- *MIT style:* many indefinite problems, spot-the-derivative, about 1 min each in qualifiers.
  Elementary answers, plus G, γ and ζ(3) late in the bracket.
- *UK style:* about 80–90% definite. The syllabus names Γ, B, ζ, G, γ, floor/frac, DUTIS
  (Feynman), Weierstrass, series swaps, King. Use more `floor-ceiling`/`fractional-part`
  (~15%) and `king-property` (~15–25%). `glasser` and `catalan` are fair game here.

**Kaizo (MIT finals and beyond; `audience: open`, `flavor: [kaizo]`).** Anything, with 2–3
stacked ideas. Kaizo-only IDs: `hermite-ostrogradsky`, `lambert-w`, `laplace-transform`,
`fubini-swap`, `telescoping-product`, `contour`, `poisson-kernel`, `catalan` (outside UK),
`polylog`, `hyperbolic-kernel`, `ramanujan-mellin`, `special-function-answer`, `digit-expansion`,
`iterated-function`. Even here, `contour` should be a shortcut, never the only route. Any problem
tagged `special-function-answer` must name the function in the statement or in `meta.tags`.

**Every audience:** `multiple-integral` and `special-function-answer` label real problems in
`research/` only. No generated problem uses either.

## Frequency targets (for balancing a set)

| Family | HS bee | Calc-II school bee | MIT/UK college |
|---|---|---|---|
| u-sub + algebraic simplification | ~35% | 40–50% | 15–25% |
| Trig identities / powers | ~15% | ~10% | ~8% |
| Symmetry (odd/even, King, 1/x, exp-odd) | ~15% | ~2% | 15–25% |
| IBP family | ~10% | ~10% | ~8% |
| Reverse product/quotient rule | ~7% | ~3% | 8–15% |
| Floor / frac / piecewise | ~7% | ~2% | 5–15% |
| Feynman / Frullani / series / Γ-B | ≤ 6% | ~1% | 15–25% |

Run `.venv/bin/python harness/ibee.py stats` to see current technique counts. Generate toward
under-represented IDs.
