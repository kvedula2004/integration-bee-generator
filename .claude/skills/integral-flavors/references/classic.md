# Flavor `classic`: textbook and community chestnuts

Source: `research/techniques-and-construction.md` (anchor examples), `research/aops-kaizo-and-community.md`
§5 "Non-Kaizo community classics", `research/us-college-bees.md` (Putnam 1987 B1 at UF; UW/CMM reuse —
"bee writers recycle a shared folklore pool").

## What it is
Integrals famous enough that a prepared competitor may recognise them on sight: Putnam/JEE gems,
Nahin's *Inside Interesting Integrals*, Boros–Moll, blackpenredpen's "100 integrals", MSE favourites.
Bees reuse them constantly (UF 2021 #8 = Putnam 1987 B1; CMM 2025 F3 = UW 2004 #19; UK R1 2022 #9 =
2025 #10). `classic` marks problems whose **core is such a chestnut**.

## Audience and format
- Any audience; the chestnut decides the floor (King/Putnam 1980 A3 is HS-OK; ∫ln sin is college; Coxeter
  is open). Set `meta.audience` from `integral-techniques` syllabus, not from the flavor.
- Best formats: `practice` (teaching sets, drills), `live-early` warm-ups, written-qualifier filler,
  and **callbacks** in finals (a variant the crowd recognises). Avoid stacking many in a qualifier —
  they reward memory over insight.
- Always pair with a venue flavor: `[mit, classic]`, `[famat, classic]`, `[uk, classic]`.

## Notation and answer conventions
Follow the paired venue flavor. The chestnut's canonical answer shape is usually fixed (π/4, π ln2/8,
−(π/2)ln 2, 1 − γ); keep it, or change parameters so the new answer is equally clean.

## Technique mix (IDs) — the usual chestnut families
`king-property` (Putnam 1980 A3, Putnam 1987 B1), `reciprocal-sub` (∫dx/((1+x²)(1+xᵃ))), `x-f-sin-x`,
`feynman` ((xᵃ−1)/ln x, ln(1+x²)/(1+x²)), `log-sine`, `dirichlet-integral`, `gaussian`, `frullani`,
`reciprocal-pair` (∫(x²+1)/(x⁴+1), ∫√tan x), `inverse-trig-identities` (JEE 2016 arctan),
`series-expansion`/`geometric-series-swap` (∫ln(1−x)/x = −π²/6), `fractional-part` (∫{1/x} = 1−γ),
`beta-gamma`, `catalan`, `wallis`.

## Difficulty (unified scale)
Spans 3–10. Apply the **chestnut adjustment (−1)** from `integral-difficulty` only when the variant is
still recognisable; a heavily disguised variant is rated as new. Shock is usually *lower* than the
statement suggests for experienced solvers (they know the punchline): typically 2–4.

## Do
- Change the solution steps, through a new disguise layer, reduction or pairing partner. A changed
  parameter, bound or year alone is an exact match and gets rejected. Keep the chestnut's elegance.
- Record the idea family in `meta.inspiration` (e.g. "King's property", "log-sine reduction"), never
  a source problem.
- Use classics to teach in `practice` sets: chestnut → generalisation → disguised variant.
- Use one recognisable classic as a crowd-pleasing callback in a final.

## Don't
- **Never store an exact match of a chestnut** in the DB (CLAUDE.md: novel problems only).
- Don't call a problem `classic` merely because it uses a common technique — the specific integral (or
  a 1-parameter family of it) must be famous.
- Don't use known anti-examples: ∫₀^{π/4} tan²x/(1+x²) dx (MIT 2015 typo; no closed form, true ≈ 0.156504),
  Sophomore's dream ∫₀¹ x^{−x} dx (answer is a series), Borwein sinc products (pattern breaks).
- Don't put several classics into one qualifier (memorisation contest).

## Exemplars (real; for imitation, never copying)
| Source | Problem | Answer | D |
|---|---|---|---|
| Putnam 1980 A3 | `\int_0^{\pi/2}\frac{dx}{1+\tan^{\sqrt2}x}` | `\frac{\pi}{4}` | 4 |
| Putnam 1987 B1 (= UF 2021 #8) | `\int_2^4\frac{\sqrt{\ln(9-x)}}{\sqrt{\ln(9-x)}+\sqrt{\ln(x+3)}}dx` | `1` | 4 |
| Serret (folklore) | `\int_0^1\frac{\ln(1+x)}{1+x^2}dx` | `\frac{\pi}{8}\ln2` | 5 |
| MSE 566475 (Feynman family) | `\int_0^1\frac{x^7-1}{\ln x}dx` | `\ln 8` | 5 |
| standard | `\int_0^\pi\frac{x\sin x}{1+\cos^2x}dx` | `\frac{\pi^2}{4}` | 5 |
| standard (Dirichlet) | `\int_0^\infty\frac{\sin^2x}{x^2}dx` | `\frac{\pi}{2}` | 5 |
| standard | `\int\frac{x^2+1}{x^4+1}dx` | `\tfrac{1}{\sqrt2}\arctan\frac{x^2-1}{\sqrt2\,x}` | 6 |
| UW 2004 Prelim #16 | `\int\sqrt{\tan x}\,dx` | `\tfrac{1}{2\sqrt2}\Big[\ln\frac{1-\sqrt{2\tan x}+\tan x}{1+\sqrt{2\tan x}+\tan x}+2\arctan\frac{\sqrt{2\tan x}}{1-\tan x}\Big]` | 6 |
| Euler (standard) | `\int_0^{\pi/2}\ln\sin x\,dx` | `-\frac{\pi}{2}\ln2` | 6 |
| JEE Main 2016 / UK guide | `\int_0^1\arctan\frac{1}{x^2-x+1}dx` | `\frac{\pi}{2}-\ln2` | 6 |
| standard | `\int_0^1\{1/x\}\,dx` | `1-\gamma` | 8 |
| Coxeter (= UF 2023 #27) | `\int_0^{\pi/2}\arccos\frac{\cos x}{1+2\cos x}dx` | `\frac{5\pi^2}{24}` | 10 |

## Recipes for an original classic-variant
1. **Parameter swap + venue dressing (D4–5).** Take a family with a free parameter (1/(1+tanᵃx),
   1/((1+x²)(1+xᵃ)), (xᵃ−1)/ln x). Set the parameter to a year, e, π or √2025, change the interval by a
   substitution (x = tan θ, x = e^{−t}) so the familiar form is one step away, and write in the venue's
   notation. Answer unchanged or trivially rescaled.
2. **Chestnut as the last step (D6–7).** Build a problem whose first move (IBP, King, substitution) reduces
   to a chestnut the audience may quote (∫ln sin, ∫sin x/x, Serret). The new part is the reduction;
   the chestnut supplies a clean constant. Tag both technique IDs.
3. **Teaching ladder (practice).** For a `practice` set: chestnut-variant (D4) → same idea with a
   disguise (D5–6) → combined with a second technique (D7). Label all `[classic]` + venue, with the
   same `meta.inspiration`.
