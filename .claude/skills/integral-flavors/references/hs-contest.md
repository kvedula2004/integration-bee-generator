# Flavor `hs-contest`: SMT / BMT / HMMT / CMIMC-style high-school calculus

Source: `research/high-school-bees.md` §1.3–1.7, §5, §6; `research/us-college-bees.md` (Caltech Math
Meet, a college-written HS bee).

## Audience and format
- Strong HS students (top olympiad/tournament crowd): AP-BC plus bee culture. `audience: high-school`.
- **Calculus subject tests:** SMT 10 short-answer / 50 min; BMT 10 / 60 min (+ 3-question 15-min
  live-submit tiebreaker); old HMMT Feb Calculus 10 weighted / 50 min (≈1998–2010); JHMT 10
  integer-answer / 60 min. Only ~30–60% of items are integrals; the rest are limits, series, ODEs,
  calculus-flavoured probability. Items are ordered by difficulty; **#10 is the showpiece**.
- **SMT Integration Bee (2025):** qualification set of 27, live set of 20; +C on indefinite.
- **Caltech Math Meet bee:** 15-integral AB/BC qualifier, then a 16-person chalkboard bracket with
  tiered (incl. "Hard") finals. CMIMC lists an integration bee as a mini-event (no archive).

## Notation quirks
- `\ln`, `\arctan` or `\tan^{-1}`; integrals often embedded in a short word problem or an encoding:
  "the answer is \frac{a\pi+b}{c}; compute a+b+c", "e^T = ?".
- φ, e, π appear as bounds (`\int_0^{\varphi}`), nested radicals/continued fractions/power towers written
  with `\cdots`; floors and fractional parts; sums inside integrals.
- Hints supplied for non-BC facts (Σ1/n² = π²/6, ∫₀^∞ sin x/x = π/2).

## Answer forms and constants
- **Exact, simplest form.** BMT rules (2024+): π, e, ln 2, sin 10° allowed; rationals in lowest terms;
  pull square factors out of radicals; denominators need not be rationalised; **no Σ or Π in answers**.
  Some years encode every answer as a positive integer (m+n).
- Allowed constants: π, e, ln, √, φ, π²/6 (ζ(2)), occasionally a hinted ζ(3) or Γ fact.
- Never: G, γ, Li₂(x), erf, Si, elliptic, contour-only results.
- `answer_form` typical: `rational`, `pi`, `log-pi`, `sqrt`, `pi-power` (ζ(2)), `e`, `integer` (encoded).

## Technique mix (IDs)
| Family | Share |
|---|---|
| `u-sub`, `algebraic-simplification`, `hidden-perfect-square`, `chain-recognition` (visible) | ~35% |
| `trig-identities`, `trig-powers`, `orthogonality` | ~15% |
| Symmetry: `king-property` (incl. double King), `symmetry-odd-even`, `exp-odd-symmetry`, `reciprocal-sub` | ~15% |
| `product-rule-reverse`, `quotient-rule-reverse`, `log-diff-reverse` | ~7–10% |
| `floor-ceiling`, `fractional-part` → telescoping / ζ(2) / Leibniz π/4 | ~7% |
| `infinite-expression` + `inverse-function-integral` | ~4% |
| Quoted known integrals: `gaussian`, `dirichlet-integral`, `log-sine` | ~6% |
| `series-expansion` (hard tier), `limits-riemann-sum`, `limit-of-integrals` | ~6% |
| `feynman` (hardest tier, elementary alternative exists), `beta-gamma` (integer) | ≤ 5% |

## Difficulty (unified scale)
Test #1–3: D2–3. Middle: D4–6. #9–10 / bee finals: D6–8 (HMMT 2007/2008 #10 are D7–8 — the HS
ceiling; 8 only with a hint or a quotable fact). Bee qualification sets span D1–7.

## Shock habits
Moderate-high in bee sets: infinite nested radicals giving x^{e−2}, φ-bounds making x − 1/x = 1,
floor-of-fractional-part towers with answer ½. Written tests are calmer (shock 1–3) and reward
clean execution. Watch real errata: SMT 2025 Qual #13 printed a divergent `x e^{x}\sin x`.

## Do
- Make answers exact and "nice"; for written tests, consider an integer encoding.
- Build hard items as a **chain of two HS moves** (fixed point → inverse-function area; floor →
  telescoping → ζ(2); King → harmonic addition).
- Use special numbers as limits (φ, ln√3, π/4) so a clean identity triggers.
- Put the needed non-BC fact into the statement as a hint.
- Order a written set by expected solve rate; make #10 a memorable showpiece.

## Don't
- Don't exceed one bee trick per item below #8.
- Don't require Γ at non-integer arguments, polylogs, Catalan, contour.
- Don't print an answer that is an unsummed series or product.
- Don't leave convergence/ambiguity issues (infinite radicals at x = 0, divergent typos) unverified.

## Exemplars (real; for imitation, never copying)
| Source | Problem | Answer | D |
|---|---|---|---|
| SMT Bee Qual 2025 #2 | `\int\sec^4x\,dx` | `\tan x+\tfrac13\tan^3x+C` | 2 |
| BMT 2022 Calc #3 | `\int_0^1 e^{x+e^x+e^{e^x}}\,dx` | `e^{e^e}-e^e` | 2 |
| SMT 2023 Calc #6 | `\int_{-1}^{1}\frac{1+\cos x}{1+3^x}dx` | `1+\sin 1` | 4 |
| SMT Bee Qual 2025 #20 | `\int(\cos x)^x(x\ln\cos x-x^2\tan x+1)\,dx` | `x(\cos x)^x+C` | 5 |
| SMT Bee 2025 #18 | `\int_0^{\varphi}e^{x-1/x}(x+1)^2\,dx` | `\varphi^2e` | 5 |
| BMT 2025 Calc #5 | `\int_0^\infty\frac{(-1)^{\lfloor x\rfloor}}{\lceil x\rceil^2-\lfloor x\rfloor^2}dx` | `\frac{\pi}{4}` | 5 |
| SMT Bee 2025 #10 | `\int_0^{3/2}\sqrt{1+x\sqrt{1+x\sqrt{1+\cdots}}}\,dx` | `\frac32+\ln2` | 6 |
| SMT Bee 2025 #20 | `\int_0^{\pi/4}\frac{dx}{\sqrt[4]2+\sqrt{1+\tan x}}` | `\frac{\pi}{8\sqrt[4]{2}}` | 6 |
| HMMT Feb 2007 Calc #10 | `\int_0^\infty\frac{e^{-x}\sin x}{x}dx` | `\frac{\pi}{4}` | 7 |
| HMMT Feb 2008 Calc #10 | `\int_0^1\ln x\,\ln(1-x)\,dx` | `2-\frac{\pi^2}{6}` | 8 |

## Recipes for an original hs-contest problem
1. **Fixed point + inverse area (D5–6).** Choose y(x) defined by an infinite radical/continued fraction
   whose fixed-point equation is polynomial in y and linear in x (y² = 1 + xy ⇒ x = y − 1/y). Pick
   x-bounds where y takes integer values, then integrate y dx = [xy] − ∫x dy. Answer: rational + ln.
2. **Floor to a famous series (D4–6).** Make the integrand constant (or simple) on [n, n+1) with value
   giving (−1)ⁿ/(2n+1), 1/(n(n+1)), or 1/(n+1)². Answer π/4, 1, π²/6 combinations; state ζ(2) as a hint
   if needed.
3. **Showpiece #10 (D7–8).** Combine a BC move with one quotable fact: IBP into ∫ln sin, a series
   expansion ending in Σ1/(n(n+1)²), or ∫ln(a + b cos θ). Supply the fact as a hint and encode the
   answer (a + b + c) if writing BMT-style.
