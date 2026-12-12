# Flavor `famat`: FAMAT Student Delegates Integration Bee (+ Mu Alpha Theta Mu tests)

Source: `research/high-school-bees.md` §1.1–1.2, §5, §6 (FAMAT SD Bee 2021–2023 qualifiers and
finals decks; FAMAT Calculus Standards; MAΘ National Mu Integration 2023/2025).

## Audience and format
- Florida "Mu" (calculus) division high-schoolers: AP Calc BC and post-BC. `audience: high-school`.
- **Bee qualifier:** written, short answer, no calculators, **20 integrals / 30 min** (~90 s each);
  ties by FAMAT-style sudden death.
- **Bee live rounds:** integral projected (Beamer slides), whiteboards. **90 s per integral** with 45 s
  and 15 s warnings; elimination rounds best of 3; **final best of 5 at 180 s**; sudden death if needed.
  Host checks answers yes/no. Decks hold ~45–50 integrals and **alternate easy and hard**.
  Winner = "Grand Integrator" (magical hat).
- **FAMAT/MAΘ topic tests** (the other FAMAT integration format): **30 multiple-choice / 60 min**,
  choice **E = "None of These Answers" (NOTA)**; MAΘ Nationals also uses "DNE"/"Divergent" choices.
  FAMAT standards quota per 30 questions: 10 Easy, 5 Mod-Easy, 5 Moderate, 5 Mod-Hard, 5 Hard.
  Solutions must use only curriculum content.

## Notation quirks
- US AP notation: `\ln`, `\arctan`/`\tan^{-1}` both seen, `dx` explicit (and occasionally a *wrong*
  differential as a gotcha: `\int_0^1\sin(x^3)\,dn`).
- `\binom{x}{3}` as a polynomial, `\{x\}`, `\lfloor x\rfloor`, `\lceil x\rceil`; φ, e and year numbers
  appear as bounds or exponents.
- Hints are written into the statement when a non-BC fact is needed ("given Γ(x)Γ(1−x)=π csc πx",
  "given Σ1/n³ = ζ(3)").

## Answer forms and constants
- Exact closed forms: integers, rationals, π multiples, ln of integers, √, e. **Indefinite answers
  must include +C** in live rounds.
- Allowed: π, e, ln, radicals, φ, π²/6 (ζ(2) evaluated). ζ(3) or Γ values only when hinted.
- Never as an answer: G, γ, Li₂, erf, Si, non-integer Γ (unless hinted on a MAΘ-style hard item).
- MC tests: four near-miss distractors + NOTA (see `integral-audience-format`).
- `answer_form` typical: `integer`, `rational`, `pi`, `log`, `log-pi`, `sqrt`, `elementary-fn`.

## Technique mix (IDs)
| Family | Share |
|---|---|
| `u-sub`, `algebraic-simplification`, `basic-antiderivative` | ~35% |
| `trig-identities`, `trig-powers`, `dirichlet-kernel` (sin(21x/2)/sin(x/2)) | ~15% |
| Symmetry: `king-property`, `symmetry-odd-even`, `reciprocal-sub`, `exp-odd-symmetry`, `periodicity` | ~15% (in nearly every set) |
| `ibp`, `ibp-tabular`, `ibp-cyclic` | ~10% |
| `product-rule-reverse`, `quotient-rule-reverse` | ~7% |
| `floor-ceiling`, `fractional-part` (→ telescoping, π²/6), `min-max-piecewise` | ~7% |
| `partial-fractions`, `weierstrass`, `trig-sub` | ~10% |
| Bee-culture tier: `x-f-sin-x`, `beta-gamma` (integer), `infinite-expression`, `limit-of-integrals`, `feynman` ((x^a−1)/ln x only) | ≤ 6% |
| `notation-trap` / gotchas | ~4% |

## Difficulty (unified scale)
Qualifier 1–5 (median 3; last 2–3 may reach 6). Live elims 1–5 (~50% ≤ 3). Final 3–6.
MAΘ hard items 6–7, 8 with a hint. HS ceiling: 7 (8 hinted). Times (est, `integral-timing`): 20 s–6.5 min.

## Shock habits
Moderate and playful: year-themed one-liners (2023x^{118} → 17), wrong-variable gotchas,
"looks scary, collapses" algebra ((x²−1)/(x⁻²−1) = −x²), symmetry zeros (∫₀²C(x,3) = 0). Shock 2–4.

## Do
- Keep every problem solvable by an AP-BC student plus **at most one** bee trick.
- Use nice symmetric limits: 0..π/2, 0..π, −a..a, 1/a..a, 0..∞.
- Plant year numbers (2022–2026) in bounds/exponents/coefficients, with arithmetic that comes out
  clean (2023 = 7·17²).
- Live: a quick "aha", then est ≤ 125 s of clean algebra; answer short enough for a yes/no check.
- Alternate easy and hard when ordering a live deck; keep +C in every indefinite answer.
- Put the needed fact in the statement as a hint if it is beyond BC (Γ reflection, ζ(3)).
- For MC versions, make distractors realistic near-misses (π/4 vs π/8, sign, factor 2, missing |·|).

## Don't
- Don't use contour, polylogs, G, Glasser, non-integer Γ, or answers with special functions.
- Don't make Feynman the *only* route; an elementary route must exist.
- Don't use "0 by symmetry" with non-integrable poles in the interval (real FAMAT/SMT errata:
  ∫₋₅⁵ x⁵ sec x; ∫₀^π dx/(tan x + 1)). Run the pole scan.
- Don't stack two bee tricks below the final.
- Don't ship sign errors (FAMAT 2023 #38 had −π²/12 keyed as π²/12): verify numerically.

## Exemplars (real; for imitation, never copying)
| Source | Problem | Answer | D |
|---|---|---|---|
| SD Finals 2023 #1 | `\int_0^1 2023x^{118}\,dx` | `17` | 1 |
| SD Finals 2022 | `\int_0^{2022}\{x\}\,dx` | `1011` | 1 |
| SD Qual 2023 #19 | `\int_0^1\sin(x^3)\,dn` | `\sin(x^3)` | 1 |
| SD Finals 2022 | `\int_0^{\pi/2}\frac{\sin^3x}{\sin^3x+\cos^3x}dx` | `\frac{\pi}{4}` | 4 |
| SD Finals 2023 #9 | `\int_0^{\pi/2}\frac{dx}{2+\cos x}` | `\frac{\pi}{3\sqrt3}` | 4 |
| SD Finals 2023 #15 | `\int_0^\infty\frac{dx}{(1+x^2)(1+x^e)}` | `\frac{\pi}{4}` | 4 |
| SD Finals 2022 | `\int\frac{\csc^2x-2022}{\cos^{2022}x}dx` | `-\frac{\cot x}{\cos^{2022}x}+C` | 5 |
| SD Finals 2022 | `\int_0^\pi\frac{x\sin x}{1+\sin x}dx` | `\frac{\pi^2}{2}-\pi` | 5 |
| SD Finals 2022 | `\int_0^\infty\frac{\{x\}^{\lfloor x\rfloor}}{\lceil x\rceil}dx` | `\frac{\pi^2}{6}` | 5 |
| SD Qual 2021 #19 | `\int_0^1\frac{x^{2020}-1}{\ln x}dx` | `\ln 2021` | 6 |
| MAΘ Nat'l 2025 #16 | `\int_0^1\ln\Gamma(x)\,dx`, given Γ(x)Γ(1−x)=π csc πx | `\tfrac12\ln(2\pi)` | 7 |

## Recipes for an original FAMAT-style problem
1. **Year one-liner (D1–2, live opener).** Choose N = this year and a factorisation (2025 = 3⁴·5²,
   2026 = 2·1013). Build ∫ of a monomial, {x}, a midpoint-width integral or a polynomial whose integral
   lands on a small integer. Add +C if indefinite.
2. **Textbook King with a twist (D4).** f(x)/(f(x)+f(a+b−x)) on [0, π/2] or [0, π] with powers like
   sin^{2025}, or 1/((1+x²)(1+x^{year})) on (0, ∞); answer π/4 or half the interval. Keep the trick
   visible — this is a "recognise it" item.
3. **Reverse product rule with a year (D5, final).** Pick F = (trig or log)·(power with exponent N),
   differentiate, rewrite with csc/sec so the derivative is not obvious; answer F + C. Check that the
   integrand looks natural and that no simpler u-sub exists.
