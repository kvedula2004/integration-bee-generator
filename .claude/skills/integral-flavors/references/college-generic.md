# Flavor `college-generic`: typical non-MIT US school bee

Source: `research/us-college-bees.md` (Scranton 2012–2017, UW–Madison 2004–05, CMU-Qatar 2024,
UF 2021–2025, plus format notes for Texas A&M, UConn, Pitt, Columbia, UIUC, USC×UCLA, etc.).

## Audience and format
- Undergraduates who have taken (or are taking) Calc II; often open to grads, faculty, HS students
  in separate divisions. `audience: college`.
- **Written qualifier**, then **live chalkboard duels**. Paces vary: UW 50 in 60 min; UIUC 15 in 45;
  UConn 8 in 20; UF 25–30 in 90 min (difficulty-tagged; ties by hard-problem count; last item a
  decimal-estimate tiebreaker). Texas A&M uses on-screen integrals answered by MC clicker (2–4 min).
- Live: usually 2–5 min per integral. Scranton R1: 15 definite integrals, 2 min each, one at a time;
  finals 2.5 min per indefinite integral, one contestant at a time, out on a miss. Pitt: cascading
  2 min / 1 min / 30 s. CMU-Q: groups of 4 at 2 min, SF 3 min, F 4 min (first to two).

## Notation quirks
- Plain Stewart notation: `\ln`, `\arctan`, `\sec`, `dx`. Year as a constant or exponent
  (`1600x^3+300x^2+1000x+1017` → 2017; x^{2023}, x^{2024}).
- Jokes are notation puns: `\int 100\$\,d\$ = 50\$^2+¢`, `\int_0^1 UMS\,dx`, `\int\frac{x^2+3}{x^2-3}dy`.

## Answer forms and constants
- Clean **elementary** antiderivatives; definite answers with π, ln, √, e.
- Conventions vary — state one: +C optional (UF, UConn) or required (Fresno); Scranton demands strict
  simplification (no negative exponents, evaluated trig values); UConn accepts an answer valid on
  some open interval (ln x for 1/x). UF: closed form only, no infinite series.
- Gaussian/Γ/Frullani values only in the UF-strong tier.
- `answer_form` typical: `elementary-fn`, `log`, `pi`, `rational`, `sqrt`, `integer`.

## Technique mix (IDs)
| Family | Typical Calc II bee | Strong school bee (UF hard third, CMU-Q finals) |
|---|---|---|
| `u-sub` incl. visible spot-the-derivative | **40–50%** | 15% |
| `algebraic-simplification`, `conjugate-multiply`, `add-subtract-split` | 15% | 5% |
| `ibp`, `ibp-tabular`, `ibp-cyclic` | 10% | 8% |
| `partial-fractions`, `complete-the-square` | 10% | 5% |
| `trig-identities`, `trig-powers` | 10% | 8% |
| `trig-sub`, `hyperbolic-sub`, `weierstrass`, `rationalizing-sub` | 5% | 7% |
| `product-rule-reverse`, `quotient-rule-reverse` | 3% | 10% |
| Symmetry: `king-property`, `exp-odd-symmetry`, `reciprocal-sub` | 2% | **15%** |
| `gaussian`, `beta-gamma`, `wallis`, `frullani`, `feynman`, `series-expansion` | ~1% | ~20% |
| Floor/abs/max, jokes | 4% | 7% |

## Difficulty (unified scale)
Typical school bee: qualifier D1–3, middle rounds D2–4, final D3–5 ("a school final ≈ an MIT
qualifier's middle"). Strong school bee (UF, CMM Hard, CMU-Q finals): D2–8, finals D5–7.
Times (est, `integral-timing`): 65 s–8.5 min.

## Shock habits
Low to moderate. Mostly honest drills (shock 1–2) with a few jokes and one or two "looks bad, is
easy" items per event (infinite radical √(x√(x…)) = x, sec⁶ − tan⁶ = 1 + 3tan²sec²). Shock 1–3.

## Do
- Make half the set u-sub/algebra with clean elementary answers; tricks only late.
- Use "nice" limits (ln√3, π/3) and year-number constants.
- Finals: longer Calc II computations (LCM-root subs, IBP + log rule) or one visible trick.
- Include one joke/notation pun per event at most.
- State the answer convention (+C, simplification) in the test header.

## Don't
- Don't need Feynman, Frullani, Γ, series or named constants in the typical tier (that's UF-strong
  or `mit`/`uk`).
- Don't use floor-function sums or limit-of-integral problems outside the strong tier.
- Don't write integrals whose only difficulty is an unrecognised trick at D1–3; keep cues visible.
- Don't produce answers that depend on a branch choice when strict simplification is enforced.

## Exemplars (real; for imitation, never copying)
| Source | Problem | Answer | D |
|---|---|---|---|
| Scranton 2017 R1 #1 | `\int_0^1(1600x^3+300x^2+1000x+1017)\,dx` | `2017` | 1 |
| UW 2004 Prelim #45 | `\int 100\$\,d\$` | `50\$^2+¢` | 1 |
| Scranton 2017 R1 #4 | `\int_0^{\ln\sqrt3}\frac{e^x}{e^{2x}+1}dx` | `\frac{\pi}{12}` | 2 |
| CMU-Q 2024 R1 #1 | `\int\frac{dx}{\sqrt{x+1}+\sqrt x}` | `\tfrac23\big[(x+1)^{3/2}-x^{3/2}\big]` | 2 |
| Scranton 2014 Final #15 | `\int\ln\sqrt{x^2+1}\,dx` | `\tfrac x2\ln(x^2+1)-x+\arctan x` | 3 |
| CMU-Q 2024 R2 #1 | `\int\frac{1+2x^{2023}}{x+x^{2024}}dx` | `\ln\lvert x\rvert+\tfrac1{2023}\ln\lvert1+x^{2023}\rvert` | 4 |
| UW 2005 Prelim #50 | `\int x\sec x\,(x\tan x+2)\,dx` | `x^2\sec x` | 4 |
| CMU-Q 2024 SF #8 | `\int\frac{dx}{x\sqrt{x^{2024}-1}}` | `\tfrac1{1012}\arctan\sqrt{x^{2024}-1}` | 5 |
| UF 2023 #19 | `\int_{-1}^{1}\frac{x^{2022}}{1+3^{\tan^{2023}x}}dx` | `\frac{1}{2023}` | 5 |
| CMU-Q 2024 Final #3 | `\int\sin(101x)\sin^{99}x\,dx` | `\tfrac1{100}\sin(100x)\sin^{100}x` | 7 |

## Recipes for an original college-generic problem
1. **Calc II drill with a year (D2–3).** Pick a standard form (u = a + sec x, conjugate, shift sub
   u = x + c), choose bounds that make the arithmetic close (√3, π/3, ln√3), and optionally hide the
   year as a coefficient sum. One technique, visible cue, est ≤ 190 s.
2. **Final-round grind (D3–5).** Indefinite integral needing two routine steps (rationalising sub then
   long division; log rule then IBP; split numerator then two u-subs with x^{N}). Answer ≤ 3 terms;
   verify the antiderivative by differentiation.
3. **Strong-tier spotlight (D5–7).** A single named trick with visible cue (King on [0, π], Frullani with
   arctan, Gaussian after completing the square, ∫(xᵃ−xᵇ)/ln x). Keep the answer elementary or
   √π-type.
