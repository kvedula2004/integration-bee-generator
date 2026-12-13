# Flavor `mit`: MIT Integration Bee

Source: `research/mit-integration-bee.md` (16 qualifiers 2010–2026, live decks 2022–2026).

## Audience and format
- MIT undergrads; strong field (olympiad medalists, Putnam regulars). `audience: college`.
- **Qualifier:** 20 integrals / 20 min (25 before 2014), 1 pt each, no partial credit. Top 16 advance;
  cutoff ≈ 14/20, mean ≈ 11/20. Needs ~70% solved at ≤ 1 min each.
- **Live (2024–26):** Regular Season 2 min (16 players, 4 groups, 20 integrals, zero-sum points);
  QF 3 min (best of 3); SF 4 min (best of 4); Final 5 min (5 integrals, most correct wins);
  tiebreakers at the same limit, then a **Lightning Round** at 1 min. Finals are calibrated so that
  2–3 of 5 solved wins; one is often unsolved by both.
- Problems are revealed on a projector ("3, 2, 1, Integrate!") and worked on chalkboards.

## Notation quirks
- `\log` means natural log. Inverse trig as `\arctan`, `\arcsin`; arcsinh/arctanh fine in answers.
- `\{x\}` = fractional part, but braces may also denote a **set** (2024 QF: cardinality of a set of floors).
- Floors/ceilings compose freely (`\lfloor\lceil x\rceil\rfloor`); `\max_{k}` inside integrands;
  underbraces count copies ("2026 $x$'s", "$n$ logs", "$n$ squares").
- Integral-adjacent statements are normal: `\lim_{n\to\infty}\int`, `\sum_n\int`, `\lfloor 10^{20}\int\cdots\rfloor`,
  `\lfloor\log_{10}\int\cdots\rfloor`, Riemann–Stieltjes `\int x^2\,d\{x+\tfrac12\}`, bounds that are integrals.
  Each still prints a single integral; never a double or nested one (house rules).

## Answer forms and constants
- Indefinite: no +C, **no absolute values in logs**; compact "designed" antiderivatives
  (`\arctan(x^{2018}+x^{2017})`, `x-\log x`, `\sin(\sin x)\cos(\cos x)`).
- Definite: one or two "constants of nature" (π, log 2, √3, π², e) or a **large exact integer**
  (1001000, 303, 1013, 4034). ζ(2)/ζ(4)-type (π²/6, 7π⁴/120) in live rounds. G, γ, ζ(3) are rare —
  only late bracket. Answers may be ugly but always exact closed forms.
- `answer_form` typical: `integer`, `pi`, `log`, `log-pi`, `sqrt`, `pi-power`, `elementary-fn`.

## Technique mix (IDs)
| Family | Qualifier | Live |
|---|---|---|
| Standard machinery: `partial-fractions`, `trig-powers`, `ibp`, `trig-sub`, `reduction-formula` | ~30% | ~20% (RS, tiebreakers) |
| Spot-the-derivative: `product-rule-reverse`, `quotient-rule-reverse`, `chain-recognition`, `log-diff-reverse` | ~25% | ~12% |
| Identity collapse: `algebraic-simplification`, `exp-log-simplification`, `trig-identities` | ~15% | ~8% |
| Symmetry: `symmetry-odd-even`, `king-property`, `reciprocal-sub`, `exp-odd-symmetry` | ~12% | ~10% |
| Piecewise: `floor-ceiling`, `fractional-part`, `abs-value-splitting`, `min-max-piecewise` | ~10% | **~22%** |
| `infinite-expression` (+ `inverse-function-integral`) | ~5% | ~7% |
| `series-expansion`, `geometric-series-swap` (ζ values) | ~5% | ~9% |
| `orthogonality`, `dirichlet-kernel`, product-to-sum sign counting | ~5% | ~8% |
| `limit-of-integrals`, `limits-riemann-sum` (Laplace, Dirac, Lⁿ→L^∞) | ~1% | ~8% |
| `beta-gamma`, `gaussian` moments | ~4% | ~5% |
| `glasser` / Boole level sets, `feynman`, `frullani`, `dirichlet-integral`, `contour` (shortcut) | ~1% | ~8% |

## Difficulty (unified scale)
Qualifier 2–6 (median 4; Q1 trivial, last few 5–6). RS 4–7. QF 6–7. SF 7–8. Final 7–9 (one D6
callback fine). Times (est, `integral-timing`): qualifier items 20–125 s; live problems are capped at
their round's limit (house rule est ≤ L): RS ≤ 120 s, QF ≤ 180 s, SF ≤ 240 s, final ≤ 300 s. Real MIT
finals ran est 6.5–10.5 min; this project makes finals hard through the idea, not length.

## Shock habits
High. Qualifiers carry 2–4 "gimmick" items per year (nested abs ×2026, floor soup, six trig
functions → 1). Live favourites: deceptive bulk that cancels exactly (2026 RS19 → 1), "looks like
π but isn't" traps (sign of a trig sum → 2π/5), year-number answers. Typical shock 3–5.

## Do
- Put the **year** in: exponent, bound, count of nested layers, coefficient (2026, 1013 = 2026/2, 2025e).
- Make long, symmetric-looking integrands that collapse exactly (identity, telescoping, King).
- Use piecewise worlds: floor/ceil/frac composed, `max(x,x^2,x^3)`, `|f|/f`, nested abs.
- Design indefinite answers as single compact expressions; differentiate them to build the integrand
  (`C-differentiate-answer`).
- Qualifier: ≤ 1 minute once spotted; spread ~45% indefinite.
- Finals: one structural recognition (Glasser/Boole, fixed point + inverse function, Laplace's method,
  a Riemann sum the solver reads as a double integral) with an exact answer. The double integral
  lives in the solution: the statement stays a single integral.
- Include a trap that punishes autopilot: Weierstrass across a discontinuity, a sign change, outer
  floors that break a telescoping.

## Don't
- Don't print a double, triple or nested integral (∬, ∫∫ … dx dy, ∫₀¹(∫₀ˣ…)dx, or f defined by an
  integral and then integrated). Statements are single integrals (house rules). Feynman, Frullani,
  Fubini swaps and Riemann sums that become double integrals stay fine as solution routes.
- Don't need G, γ, Γ(¼) or special-function answers before SF (that's `uk`/`kaizo`).
- Don't write 5–10 minute evaluations; MIT problems are short once seen.
- Don't use pure partial-fraction slogs except as RS/tiebreak filler (D3, long time).
- Don't add +C or |·| in answers.
- Don't make floor problems that are only term-by-term bashing; give them a structural shortcut.

## Exemplars (real; for imitation, never copying)
| Source | Problem | Answer | D |
|---|---|---|---|
| 2025 Q6 | `\int_0^{2\pi}\sin x\cos x\tan x\cot x\sec x\csc x\,dx` | `2\pi` | 4 |
| 2017 Q18 | `\int_0^{\pi/2}\frac{dx}{1+\tan^{2017}x}` | `\frac{\pi}{4}` | 4 |
| 2018 Q13 | `\int\frac{2017x^{2016}+2018x^{2017}}{1+x^{4034}+2x^{4035}+x^{4036}}dx` | `\arctan(x^{2018}+x^{2017})` | 4 |
| 2026 Q4 | `\int_{-1}^{1}\lvert x+\lvert x+\cdots+\lvert x+\lvert x\rvert\rvert\cdots\rvert\rvert\,dx` (2026 x's) | `1013` | 3 |
| 2025 Q13 | `\int\frac{e^{2x}(x^2+x)}{(xe^x)^4+1}dx` | `\tfrac12\arctan(x^2e^{2x})` | 7 |
| 2024 RS10 | `\int_0^{10}\lfloor x\lfloor x\rfloor\rfloor\,dx` | `303` | 5 |
| 2023 RS4 | `\int 1-\cfrac{1}{1-\cfrac{1}{\ddots 1-\frac1x}}\,dx` (2023 "1−"s) | `x-\log x` | 5 |
| 2025 QF2P1 | `\lim_{A\to\infty}\int_{-\infty}^{\infty}\frac{A}{A^2(x^3-3x)^2+1}dx` | `\frac{2\pi}{3}` | 6 |
| 2026 SF2P1 | `\lim_{n\to\infty}\int_{-2}^{2}\big((\cdots((x^2-2)^2-2)^2\cdots-2)\big)^4dx` (n squares) | `24` | 8 |
| 2025 F2 | `\int_0^\infty\frac{dx}{(x+1+\lfloor2\sqrt x\rfloor)^2}` | `\frac{2\pi^2}{3}-\frac{73}{12}` | 9 |

## Recipes for an original MIT-style problem
1. **Qualifier collapse (D2–4, shock 4–5).** Take a trivial integrand (1, x, √x, cot²x). Rewrite it as
   a product of reciprocal trig functions, an `a^{\log b}` identity, a telescoping infinite product, or
   an a³+b³+c³−3abc expression with a+b+c=0. Put a year number somewhere harmless. Choose bounds that
   give an integer or a π multiple. Check for hidden |·| or domain gaps.
2. **Piecewise counting (RS, D4–6).** Pick a step function from floors/ceilings of x and the year
   (⌊x⌊x⌋⌋, ⌈N/⌊x⌋⌉, (−1)^{Σ⌊x/k⌋}). Make sure a counting identity gives a closed form (sum of
   k², divisor parity ≡ ⌊√n⌋, telescoping). Tune bounds so the answer is a clean integer or ζ(2)
   expression. Verify with explicit breakpoints.
3. **Finals structure (D7–9).** Start from a named structural fact: Glasser/Boole (measure of
   {|Σaₖ/(x−bₖ)| > t} = Σaₖ·2/t), fixed point + inverse-function area, or Laplace's method. Wrap it in a
   self-similar or limit statement with year-number constants, so that recognising the structure is
   most of the work and est stays within the round's limit (est ≤ L, `integral-timing` → Round fit). Apply the
   shortcut audit: no brute-force route under ~4 min.
