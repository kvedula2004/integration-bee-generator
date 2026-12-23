# Flavor `uk`: UK University Integration Bee

Source: `research/uk-and-international-bees.md` (official Resource Pack: R1 2020–2025, R2 2021–2025,
R3 2024 with mark schemes and solutions).

## Audience and format
- Undergraduates at ~20 UK/Irish/Singapore universities (+ an open online R1). **Teams of up to 3.**
  `audience: college`.
- **R1 (qualifier):** 30 problems / 2 h (40 / 2 h in 2020–21), sat as a team, **in difficulty order**.
  Q1–10 aimed at beginners (with trap openers and one "teaching" DUTIS); Q20–30 Putnam/STEP III-level.
  1 mark each; **half marks** for specified near misses (sign, factor 2, Γ(3/2) unevaluated). A
  formula sheet is provided (standard series, ζ(2), G as a series, Wallis, Euler's formula,
  Weierstrass, King's rule, DUTIS, π/e/γ decimals).
- **R2:** Group (10 problems / 60 min, rising difficulty), Crossnumber (digit answers, split team),
  Relay (20 problems / 45 min, one at a time, skips allowed; ~3 min each per team).
- **R3 grand final:** Chainlink (8-problem ladders), Dichotomy (paired choices), Tournament —
  MIT-style head-to-head at whiteboards, **2.5 min (B1–B2), 3 min (B3), 4 min (B4 final)**, two
  attempts, boxed answer, plus tiebreakers.

## Notation quirks
- British/IB notation: `\tan^{-1}`, `\sin^{-1}`, `\cosh^{-1}`, `\sinh^{-1}`, `\operatorname{cosec}`/`\csc`, `\sec^{-1}`; `\ln`.
- ⌊x⌋, ⌈x⌉, {x} everywhere. Named functions used freely, sometimes defined in the statement: Γ, ln Γ,
  W (Lambert), Si, Li₂, sech/csch, indicator `\mathbf 1_{\mathbb Q}`.
- **Invented operators with definitions** are part of the style: mean-value integral ⨍, "discrete
  multiplicative integral" ∏ₓ, recursively defined fₙ with f_∞ = sgn.
- Integral-adjacent: limits of integrals, multiple integrals (∫⋯∫ max(x₁,…,x₂₀₂₅)), floor/ceiling of
  an integral (crossnumber digits). Multiple integrals are real UK items for calibration only: a
  generated statement is always a single integral (house rules).
- Solution vocabulary: "King's rule", "border flip" (x ↦ 1/x, x ↦ −x), "T sub", DUTIS, "Glasser's
  master theorem", "partial IBP". Solutions are chatty (":)").

## Answer forms and constants
- Closed form only; **infinite sums/products rejected**. +C optional on the (rare) indefinite ones.
- Named constants are normal: **G, γ, ζ(3), ζ(4), Γ(¼)-type values, π coth π, sech(π/2),
  sinh⁻¹ b, ln Γ values**. Examples: `G/n`, `1-\gamma-\frac{\pi^2}{6}`, `\ln(13824\pi)-7`, `\frac{\pi}{2}\sinh^{-1}b`.
- Year-number rationals/exacts are common: 2025/2026, 4049/(2√3), 675/2.
- `answer_form` typical: `catalan`, `euler-gamma`, `zeta`, `gamma-fn`, `log-pi`, `pi-power`, `hyperbolic`, `rational`.
- **Project rule (overrides the above for generation):** generated UK-style problems keep the UK
  *depth* (series swaps, DUTIS, floor→series, King) but must land on an **elementary** answer:
  π²/6, π²/12, π⁴/90, ln-of-rational, π·ln 2, sinh⁻¹ of algebraic, year-number rationals, etc.

## Technique mix (IDs)
| Family | R1 share | R3 live share |
|---|---|---|
| A-level manipulation: `u-sub`, `trig-identities`, `partial-fractions`, `algebraic-simplification` | ~25% | ~35% |
| **`king-property`** (incl. `exp-odd-symmetry`, "King's in disguise") | ~15% | ~25% |
| `reciprocal-sub` ("border flip"), `glasser` | ~8% | ~10% |
| **`floor-ceiling` / `fractional-part`** → telescoping, γ, ζ(2) | ~15% | ~15% |
| `series-expansion`, `geometric-series-swap` → ζ, G, η | ~15% | ~5% |
| **`feynman`** (DUTIS) | ~10% | ~3% |
| `beta-gamma`, `gaussian` (incl. reflection, Raabe) | ~10% | ~5% |
| `product-rule-reverse` / `quotient-rule-reverse` (mostly the indefinite ones) | ~8% | ~15% |
| `weierstrass`; `complex-exponential`; `infinite-expression`; `frullani`/`dirichlet-integral`; `limit-of-integrals` | ~5% each | ~3–5% |
| `contour` essential | < 3% (syllabus avoids it) | 0% |
| `multiple-integral` (probability E[max]) | ~2% | ~0% |

## Difficulty (unified scale)
R1: Q1–10 D1–4, Q10–20 D4–6, Q20–30 D6–9. Hardest R1 items take a strong individual 10.5–31.5 min by `integral-timing`'s calibrated scale (team
has ~12 min of person-time per problem). R2 relay 3–9 (18–20 near the top). R3 B1–B2 D3–6,
B3–B4 D5–8 at 2.5–4 min.

## Shock habits
Heavy trolling, 2–4 per paper: wrong differential (`\int 2x\,dX`), `\int\sin^2+\cos^2\,ds` read as
letters, `\int_0^a e^{i\pi/2}dz = ai` ("AI"), meme numbers (420, 69, 1672). Ominous-but-trivial:
`(\ln\ln x)^{\ln\ln x/\ln\ln\ln x}` = ln x. Shock 1 (honest series grinds) to 5 (trolls).

## Do
- Order a paper strictly easy→hard; open with 1–2 trap/troll items at D1.
- Make the hard third **evaluations to named constants** via series swaps, floor→series, DUTIS, Γ/B.
- Use reflections that the solver has to discover: of one factor, about a hidden centre, or two that combine.
- Use floor/frac integrands as disguised series that telescope or give γ/ζ.
- Use the year (2024/2025/2026) in bounds, exponents, counts; meme numbers are on-brand.
- Write `\tan^{-1}`, `\ln`, and define any invented operator in one line of the statement.
- In R3 tournament style: 2.5–4 min, clean answer, often a disguised King or floor telescoping.
- State half-mark near-misses in the solution when writing R1-style answer keys.

## Don't
- Don't make answers infinite sums/products or decimals.
- Don't require contour integration as the only route (series should reach residue-type answers).
- Don't use vector calculus (excluded by syllabus).
- Don't leave special functions undefined unless they are in the syllabus (Γ, B, ζ, G, γ, floor).
- Don't put a 10-minute evaluation in a live (R3) slot — that belongs in R1 #25–30 or a group round.

## Exemplars (real; for imitation, never copying)
| Source | Problem | Answer | D |
|---|---|---|---|
| 2025 R1 #1 | `\int_0^{\pi/4}\frac{dx}{x^2+1}` | `\tan^{-1}(\pi/4)` | 1 |
| 2023 R1 #12 | `\int_{420}^{1672}\frac{\sqrt{\ln(2023-x)}}{\sqrt{\ln(2023-x)}+\sqrt{\ln(x-69)}}dx` | `626` | 4 |
| 2024 R1 #14 | `\int_0^1\frac{\tan^{-1}(x^n)}{x}dx` | `G/n` | 5 |
| R3-T B1F2 #3 | `\int_0^{2\pi}\frac{dx}{(1+2^{\sin x})(1+2^{\cos x})}` | `\frac{\pi}{2}` | 5 |
| 2025 R1 #10 | `\int_0^{\pi/2}\frac{\tan^{-1}(b\sin x)}{\sin x}dx` | `\frac{\pi}{2}\sinh^{-1}b` | 6 |
| 2024 R1 #7 | `\int_0^1\sqrt[3]{x}\,\lfloor 1/\sqrt[3]{x}\rfloor\,dx` | `\frac{\pi^4}{120}` | 6 |
| 2021 R1 #38 | `\int_3^5\ln\Gamma(x)\,dx` | `\ln(13824\pi)-7` | 6 |
| R3-CL5 #4 | `\int_0^1\Big(\frac1x-\lfloor\frac1x\rfloor-\frac{1}{x^2}\lfloor\frac1x\rfloor^{-2}\Big)dx` | `1-\gamma-\frac{\pi^2}{6}` | 7 |
| 2025 R1 #26 | `\int_0^1\frac{x(x-1)}{(x+1)\ln x}dx` | `\ln\frac{4}{\pi}` | 8 |
| 2021 R1 #36 | `\int_0^1\frac{(\tan^{-1}x)^2}{x}dx` | `\frac{\pi G}{2}-\frac78\zeta(3)` | 9 |

## Recipes for an original UK-style problem
1. **Floor → constant (R1 #10–25, D5–7).** Pick an elementary target (π²/6, π⁴/90, π²/12, ln 2, ½) — never 1−γ. Choose a step function
   whose value on [1/(n+1), 1/n) or [n, n+1) makes the per-interval integral a telescoping or ζ-type
   term (e.g. a power of x times ⌊1/x^{1/k}⌋). Let the step function count something real. Check the
   sum in closed form; verify with explicit breakpoints or by summing the exact series.
2. **DUTIS family with a teaching parameter (D5–8).** Find a parameter that means something in your own integrand and has a clean I′(b).
   The families tan⁻¹(b·g)/g, ln(1+b cos x)/cos x and (x^b−1)/ln x are known problems. Fix b to a year-ish or meme value or
   leave it symbolic, so the answer uses sinh⁻¹, ln of a Wallis product, or ln of a ratio. Make sure
   the boundary value I(0) is obvious.
3. **A reflection of your own (R1 #5–15 or R3 B1–B3, D4–6).** Build f with f(x)+f(a+b−x) constant for a reason the solver has to see, not by dividing h by h + h̃. For example, using
   logs of linear factors summing to the year and meme bounds (e.g. a+b = 2023+69), or a ratio
   1/(1+c^{odd}) on a shifted interval. The answer is half the interval length (or a π multiple).
