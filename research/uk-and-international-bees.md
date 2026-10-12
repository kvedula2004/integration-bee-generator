# UK and International University Integration Bees: Research Notes

Purpose: reference material for Claude Code skills that **generate** new integration bee problems, covering
the UK University Integration Bee and other non-MIT university bees.

Research date: 2026-10-11. Main primary source: the official **Resource Pack** zip at
`https://integration.soc.srcf.net/Resource pack.zip` (about 27 MB). It holds every past paper, mark scheme and
worked-solution booklet from 2020 to 2025 (R1, R2 and the 2024 R3), plus the syllabus, formula sheet and
techniques guide. All problem statements and official answers below were transcribed from those PDFs.
Each answer marked **[num OK]** was also checked numerically with mpmath (see §6.0).

Confidence key: **[confirmed]** means read directly from an official document. **[est.]** means my estimate or
judgement. **[unverified]** means a secondary source only.

---

## 1. Overview per competition

### 1.1 UK University Integration Bee (UKUIB): the main subject

- **Organiser:** started by Vishal Gupta (Cambridge) in 2020 as the "Cambridge Integration Bee". It has run
  through the Archimedeans (Cambridge maths society) since 2021 and has been sponsored by Jane Street since 2021.
  Problem committee in 2025: Camille Mau, Finn Hogan, Kevin Barreto, Sharvil Kesarwani, Vishal Gupta and Yuepeng
  Alex Yang. [confirmed]
- **Audience:** undergraduates (and some others) at participating universities.
  - 2021: Cambridge, Oxford, Imperial, Durham, Warwick.
  - 2022: added St Andrews, Manchester, UCL, Bath.
  - 2023: NUS (Singapore) joined.
  - 2024: added Surrey, LSE, KCL, NTU.
  - 2025: added QMUL, Southampton, UEA, Trinity College Dublin, UCD.
  - Participants: about 65 (2020), over 400 (2023), over 500 (2024), over 1000 (2025/26).
  - A Discord online Round 1 is open to anyone, including non-university students. [confirmed]
- **Team format:** teams of up to 3. **This is the biggest structural difference from MIT, which is individual.**
  [confirmed]

**Year-by-year format [confirmed, from pastcomp.html]**

| Year (season) | Round 1 | Round 2 | Round 3 |
|---|---|---|---|
| 2020 (Discord) | 40 problems / 2 h, teams of 3 | none | none |
| 2021/22 | 40 problems / 2 h, at each university | Cambridge: Group (10 problems / 1 h), Crossintegral (crossnumber), Shuttle (4 shuttles × 4 quick problems that pass numbers along) | none |
| 2022/23 | **30 problems / 2 h**, in difficulty order. The first 10 are aimed at beginners, including one "teaching" DUTIS (differentiation under the integral sign). Oxford sat a separate paper. Some sites had an MIT-style head-to-head tiebreaker at 2–5 min per problem. | Cambridge: Group, Crossnumber, Relay | none |
| 2023/24 | 30 / 2 h | Group, Crossnumber, Relay | none |
| 2024/25 | 30 / 2 h | at Oxford (UK) and NUS | **Finals at Cambridge, 1 Mar 2025:** Chainlink, Dichotomy, Tournament |
| 2025/26 | 30 / 2 h, plus an online round in Dec | at Imperial and NUS | at UCL, 19 Mar 2026 (winners: Aiden, Isaac, Eaton, Cambridge) |

**Round 1 (qualifier) details [confirmed]**
- 30 problems in 2 hours, team of up to 3. Held in early November at each university.
- The online Discord version runs mid-to-late December.
- Mostly definite integrals ("only the numerical answer matters"), with some indefinite ones (+C optional).
- 1 mark each. Mark schemes award **"Half"** credit for specific near-misses, for example:
  - a wrong sign or a factor-of-2 error;
  - Γ(3/2) left unsimplified;
  - a correct alternating-harmonic-series answer left unevaluated;
  - 2024/2025 instead of 2025/2026.
- Answers must be in closed form. Infinite sums and products are rejected.
- A formula sheet is provided: standard series, ζ(2), Catalan's G as a series, Wallis, Euler's formula, the
  Weierstrass substitution, King's rule, DUTIS, and π, e, γ to a few decimal places.
- Tie-breakers are a further paper in the same format. Some sites used an MIT-style live tiebreaker.

**Round 2 [confirmed, 2025 participant guide]**
- **Group round:** 10 problems in 60 minutes, 6 points each, roughly increasing difficulty.
- **Crossnumber round:** 60 minutes, about 45–50 points.
  - The team splits into two halves; one half gets the ACROSS clues and the other gets DOWN.
  - Communication is restricted. Some clues depend on other clues, and not every clue is an integral.
  - Scoring is 1 point per correct digit, with one attempt per square.
- **Relay round:** 20 problems in 45 minutes, handed out one at a time, with skips allowed and no going back.
  - 3 points for a correct first attempt, 1 point for a later attempt.
  - Bonus: 5 points (β) for 10 or more solves, 10 points (α) for 15 or more.
- Throughput: about 3 minutes per relay problem and about 6 minutes per group problem, per team.

**Round 3: grand final, from 2024/25 [confirmed, R3 participant guide]**
- **Chainlink (120 min, max 150 points):** a "Who Wants to Be a Millionaire"-style round.
  - 5 games, each with 8 problems of increasing difficulty. Teams may bank or continue after each solve.
  - Points ladder for 0–8 solves: 0, 2, 4, 7, 11, 15, 20, 25, 30.
  - Safety nets at 1, 3 and 6 solves. Lifelines: "Stop Loss", "Take the Money and Run", "This Problem is Dread".
  - A second half recycles the unused problems.
- **Dichotomy (80 min, max 140 points):** 3 segments of 25 minutes, each with 7 pairs of problems.
  - Two "selectors" choose one problem from each pair for the "solver", without communicating.
  - 6 points for a first-try solve, 2 points for a later solve. Bonus 8 points (β) for 10 solves, 14 (α) for 15.
- **Tournament (140 min, max 169 points):** MIT-style head-to-head at whiteboards, adapted for 11 teams.
  - 4 battles. Each battle has 3 "fights" (one per team member A, B, C), with 3 problems per fight.
  - **2.5 min per problem in Battles 1–2, 3 min in Battle 3, 4 min in Battle 4 (final).**
  - Two attempts per problem, and the answer must be boxed.
  - "Score Gamble" (double or nothing, one attempt) and "Redemption" (eliminated teams solve on paper for
    points) add strategy.
- **Implication for generators:** UK live-round problems are budgeted at **2.5–4 minutes**. That is comparable to
  MIT quarterfinals and semifinals but shorter than MIT finals.

**Years and materials available [confirmed]**

| Year | R1 | R2 | R3 |
|---|---|---|---|
| 2020 | 40 problems, answers, worked answers | n/a | n/a |
| 2021 | 40 problems, mark scheme, solutions | Group, Crossnumber, Shuttle, mark scheme | n/a |
| 2022 | 30 problems, mark scheme, solutions; Oxford paper and mark scheme; tiebreaker; MIT-style tiebreaker | Group, Crossnumber, Relay, mark scheme | n/a |
| 2023 | 30 problems, mark scheme, worked answers | Group, Crossnumber, Relay, mark scheme | n/a |
| 2024 | 30 problems, mark scheme, solutions | Group, Crossnumber, Relay, mark scheme, solutions | Chainlink (5 games), Dichotomy (3 segments), Tournament (4 battles plus tiebreakers), all with full solutions |
| 2025 | Online R1, mark scheme, solutions | UK and SG versions: Group, Crossnumber, Relay, mark scheme | not in the pack as of Oct 2026 |

Separately, there are sample problems (40) with hints, answers and solutions, and a Techniques Guide.

**Total archive:** roughly 600 or more problems with official answers. Most also have worked solutions.

### 1.2 Oxford Integration Bee (Invariants Society) [secondary source]
- Run by Invariants (Oxford's student maths society). The 2023 edition was on 22 Feb 2023, in lecture room L1.
- Format:
  - 30-minute qualifying test (18:00–18:30);
  - live final for the **top 8** (19:00–20:30, a single-elimination bracket like MIT's);
  - £150 in prizes.
- Advertised as "solvable with A-level maths".
- Oxford also hosts UKUIB rounds (its own R1 paper in 2022; R2 in 2024).
- No public problem archive found. The invariants.org.uk page now returns 404.

### 1.3 Cambridge, Imperial, Warwick, Durham, Manchester, etc.
- No separate public archives were found. These universities run **UKUIB Round 1 locally**.
- Durham's "Mathematical Problem Solving Society" and Manchester's "Competitive Integration Society" were set up
  because of the UKUIB. [confirmed, pastcomp.html]

### 1.4 NUS / NTU (Singapore)
- NUS has hosted UKUIB R1 and R2 locally since 2023/24. NTU joined in 2024/25.
- Top Singapore teams fly to the UK for R3 (Cambridge in 2025, London in 2026).
- R2 has a separate "SG version" of the papers (in the pack).

### 1.5 Continental Europe [mostly secondary sources]

| Bee | Since | Format notes | Problems public? |
|---|---|---|---|
| **Bonn Integration Bee** (Univ. Bonn) | WS 2024/25 | Kahoot-quiz qualification, then 1-v-1 knockout duels | Problems and solutions for 2025 and 2026 were indexed at bibee.rocks/static/assets/other/integrals/. **The domain is NXDOMAIN as of 2026-10-11; not retrieved.** |
| **Heidelberg Integration Bee** (DPG regional group) | May 2024 | Qualifier → quarterfinals → semifinals → final, 1-v-1 at blackboards. In 2025 the semifinal included the winner of the Karlsruhe preliminary; there is also a professors' duel. | `competition_integrals_2025-2-1.pdf` on dpg-physik.de (Cloudflare 403 for scripts; not retrieved) |
| **EPFL Integration Bee** (Students 4 Students) | 2023 | In 2026 co-organised with ETH Zürich's Math Olympiad Club and live-streamed | Not found. **No standalone ETH bee found.** |
| **Grand Integration Tournament UW** (Warsaw) | 2022 | Jane Street sponsorship; 3D-printed medals | Not found |
| Integration Bee Vienna | May 2024 | n/a | Not found |
| UPC Barcelona | 2023 | Over 50 participants | Not found |
| Complutense Madrid | 2025 | n/a | Not found |
| IST Lisbon | 2025 | Written phase, then live semifinals and finals; individuals or pairs | Not found |
| **TU Delft** | n/a | **No evidence found of a TU Delft integration bee.** | n/a |

### 1.6 Canada / Australia / India

| Bee | Format | Problems public? |
|---|---|---|
| **U of Toronto Mississauga** (UTM Math Club), first held 3 Apr 2023 | **Teams of 3, 45 minutes, 9 integrals plus 3 tie-breakers**; work must be shown; no calculators | Problem sheet with solutions retrieved [confirmed]. Level: first-year calculus (MAT136) plus a few tricks. |
| Waterloo, McGill | Nothing found | n/a |
| AARMS / St. FX (Atlantic Canada) | Some head-to-head "integration competitions" exist (2024) | No details retrieved |
| UNSW (Australia) | Has group and individual events | No problems found |
| UWA, Melbourne (MUMS, 2026) | Events exist | No problems found |
| IISER Pune, IISER Kolkata, IIT Guwahati (in the "RIC" fest) | Run bees | No archives retrieved |

**Bottom line:** the UKUIB is by far the best-documented non-MIT university bee. It is the only one with a
large, public, answer-keyed archive across multiple rounds. Treat it as the canonical "UK/international style".
The UTM sheet is a useful calibration point for an "easy university" tier.

---

## 2. How the UK bee's style differs from the MIT Integration Bee

| Dimension | MIT Integration Bee | UK University Integration Bee |
|---|---|---|
| Unit | Individual | **Teams of up to 3** (R1 and R2); individuals at the board in the R3 tournament |
| Qualifier | 20 integrals / 20 min | **30 integrals / 2 h** (2020–21: 40 / 2 h), in difficulty order. Explicit design goal from the founder: "I don't really like high speed high pressure type competitions … the techniques can be a lot deeper." |
| Live time per integral | ~2–5 min (finals longer) | 2.5–4 min in the R3 tournament. R2 relay is about 2–3 min per problem for a team. |
| Definite vs indefinite | Mixed, many indefinite | **Mostly definite** (about 80–90% in R1). Indefinite ones are usually "spot the derivative" designs. |
| Syllabus framing | Implicit, Putnam/calculus-course flavour | **Explicit syllabus:** "everything on A-Level and **STEP** Maths & Further Maths" plus DUTIS (Feynman), the Weierstrass t-substitution, series swaps, King's rule, and odd/even symmetry. Vector calculus is excluded. |
| Special functions | Occasional | **Expected and named in the syllabus:** Γ, the Euler reflection formula, B, ζ, floor/ceiling/fractional part, γ, Catalan's G, Wallis, the sine product, Σ1/(n²+1) = π coth π. Also seen: **Lambert W, Si(x), Li₂, ln Γ, sech/csch, the indicator 1_ℚ, and invented operators** (mean-value ⨍, "discrete multiplicative integral" ∏ₓ, custom "mrt"). |
| Answer forms | Closed forms, often elementary | Closed forms that freely use **G, γ, ζ(3), ζ(4), Γ(¼)-type values, sinh⁻¹, csch/sech, π coth π**. Answers like **"G/n", "1−γ", "πG/2 − 7ζ(3)/8", "ln(13824π)−7"** are normal. Exact numeric bounds like 2024/2025 are also common. Infinite sums are rejected. |
| Notation | US: arctan, ln, dx | **British/IB-ish:** tan⁻¹, sin⁻¹, cosh⁻¹, sec⁻¹, csc and cosec; frequent ⌊x⌋, ⌈x⌉, {x}; "d*x*" upright. Papers set in LaTeX with `\int` → ˆ glyph in pdftotext. |
| Terminology in solutions | "u-sub", "Feynman" | **"King's rule" / "King's property"**, **"border flip"** (x ↦ 1/x or x ↦ −x), **"Glasser's master theorem"**, **DUTIS**, **"T sub"**, "reverse product rule", "partial IBP". |
| Difficulty curve | Qualifier mostly moderate; finals very hard | **R1 deliberately graded:** Q1–10 at A-level or near-trivial (with *trap* problems); Q20–30 often Putnam/STEP III–level **series + special-function** evaluations. The hardest UK R1 problems are **longer** than MIT live problems (5–15 min for a strong team member). |
| Humour/trolls | Some | **Heavy**, roughly 2–4 per paper (see §5). |
| Year numbers | Occasionally | **Almost every paper**: 2022, 2023, 2024, 2025 and 2026 appear as exponents, limits, coefficients or counts. |

**Summary:** MIT style is about **speed on calculus-course integrals with clever tricks**. UK style is about
**depth**: A-level/STEP fluency at the bottom, and at the top **series manipulation and special constants**
(Catalan, γ, ζ, Γ/B), floor/fractional-part summation, and DUTIS. UK problems are also more likely to be
"integrals" only nominally: limits of integrals, max over parameters, multi-dimensional integrals, sums of
integrals, and floor of an integral.

---

## 3. Difficulty tiers with estimated solve times [est.]

Times are for **one strong university contestant working alone**, without a computer algebra system.
For R1, a team of 3 has about 12 minutes of team time per problem.

| Tier | Label | Typical source position | Example | Est. time |
|---|---|---|---|---|
| 1 | Trap / one-liner | R1 Q1–5 | ∫₀^{π/4} 1/(x²+1) dx = tan⁻¹(π/4) (not π/4); ∫ 2x dX = 2xX + C; ∫ sin²+cos² ds | 10–60 s |
| 2 | A-level standard | R1 Q1–10, Relay 1–5 | ∫_{-1}^1 √(1−x²); ∫_{π/6}^{π/3} sec x; ∫ x⁴⁴ ln x | 0.5–2 min |
| 3 | One classic trick | R1 Q5–15, Tournament B1–B2 | King's rule, 1/(1+aˣ) symmetry, x↦1/x, a reverse-product-rule derivative | 1–3 min |
| 4 | Trick + computation | R1 Q10–20, Tournament B3–B4 | Floor-function telescoping sums; Frullani; Fresnel / Glasser | 2–5 min |
| 5 | Feynman / series standard | R1 Q15–25 | ∫ tan⁻¹(b sin x)/sin x = (π/2) sinh⁻¹ b; ∫ x³/(eˣ+1) = 7π⁴/120 | 3–6 min |
| 6 | Special-constant evaluation | R1 Q20–28 | Answers with G, γ, ζ(3), ln Γ (Raabe) | 5–10 min |
| 7 | Multi-stage / hard series | R1 Q26–30, Group 8–10 | ∫₀¹ tan⁻¹²x/x = πG/2 − 7ζ(3)/8; floor-of-1/x sums with ζ(2) | 8–15 min |
| 8 | Very hard / research-flavoured | R1 Q30, R2 relay 18–20 | Li₂ symmetry, fₙ Chebyshev-type orthogonality, nested floor log sums | 10–25 min |

**Mapping to a 1–10 generator scale (used in §6):**
- 1–2: tier 1
- 3: tier 2
- 4–5: tiers 3–4
- 6–7: tiers 5–6
- 8–9: tier 7
- 10: tier 8

---

## 4. Technique frequency estimates [est.]

Based on hand-classifying the 2022–2025 R1 papers (120 problems), the 2025 R2 group and relay (30) and the 2024 R3
tournament (about 39). Problems often carry 2 tags, so percentages are "share of problems where the technique is
essential". Treat them as ±5 percentage points.

| Technique | R1 share | Live-round (R3 tournament) share | Notes |
|---|---|---|---|
| Plain substitution / A-level manipulation | ~25% | ~35% | Includes trig identities and partial fractions ("how fast can you do partial fractions") |
| **King's rule / reflection** (x↦a+b−x), including the 1/(1+aˣ) or 1/(1+e^{1/x}) even/odd trick | ~15% | ~25% | The single most characteristic UK trick. Often "King's in disguise". |
| **x↦1/x "border flip"**, Glasser's master theorem | ~8% | ~10% | ∫₀^∞ f(x − 1/x) and tan⁻¹x + tan⁻¹(1/x) = π/2 patterns |
| **Floor / ceiling / fractional part** → sum, often telescoping or producing γ or ζ(2) | ~15% | ~15% | Far more frequent than at MIT. Year-number bounds. |
| **Series expansion + swap** (geometric, log, arctan series) → ζ, G, η | ~15% | ~5% | The syllabus explicitly allows swapping without checking convergence |
| **DUTIS / Feynman** | ~10% | ~3% | Classic families: tan⁻¹(b sin x)/sin x, (x−1)/((x+1)ln x), ln(1+k cos x)/cos x |
| **Γ / B functions**, including Gaussian, Raabe and reflection | ~10% | ~5% | e.g. ∫√(−ln x), ∫(1/x−1)^{1/4}, ∫ e^{−x−1/x}/√x |
| Reverse product/quotient rule ("spot the derivative") | ~8% | ~15% | Often the indefinite integrals: d/dx[x^x], [(xe)^x], sin x^{tan x} |
| Weierstrass t-substitution / rational trig | ~5% | ~5% | |
| Complex exponentials (Re e^{(a+i)x}, e^{e^{ix}}) | ~5% | ~3% | ∫ e^{cos x}cos(nx − sin x) = 2π/n! |
| Nested radicals / continued expressions / infinite products (self-similar) | ~5% | ~3% | Nested radical to quadratic; Viète-type cos product |
| Frullani / Dirichlet / Fresnel / Laplace-type | ~5% | ~5% | |
| Recurrence / limit of integrals (lim n∫…) | ~3% | ~5% | |
| Contour integration (essential) | <3% | 0% | The syllabus avoids it; residue-type answers like π sech(π/2) are reachable by series |
| Multiple integrals / probability (E[max]) | ~2% | ~0% | 2025: ∫⋯∫ max(x₁..x₂₀₂₅); ∬ sin(x²+y²); ∭⌈x²+y²+z²⌉ |

---

## 5. Flavour / stylistic signature

1. **Graded papers with trap openers.** Q1 is often a deliberately "too easy" problem that punishes autopilot:
   - 2025 Q1: ∫₀^{π/4} dx/(x²+1) = tan⁻¹(π/4). The solution says "Be careful not to accidentally 'simplify'".
   - 2025 Q4: ∫₀^a e^{iπ/2} dz = *ai*. Organisers: "We just wanted an answer that was AI."
   - 2023 Q4: ∫ 2x dX = 2xX + C.
   - 2024 Q4: ∫ sin² + cos² ds. With no argument, the letters are treated as variables (s·i·n², c·o·s²), giving
     s²in²/2 + cos³/3 + C. [confirmed from mark scheme]
2. **Year numbers everywhere.** Examples: x^{2024}, sin(sin x + 2025x), max(x₁…x₂₀₂₅), 2023ˣ/(2023ˣ+2024ˣ),
   bounds −2024..2025, 4049/(2√3), the "2048 = 2^{11}" exponent.
3. **Ominous-looking but trivial ("shock factor") integrands.**
   - 2023 Q14: (ln ln x)^{ln ln x / ln ln ln x} = ln x, so the answer is −1.
   - 2023 Q12: a King's-rule log-ratio over [420, 1672], answer 626.
   - 2024 Q21: a Fibonacci-denominator product that turns out to be 0.
   - 2025 Q24: an enormous rational-exponential expression with answer 0.
   - 2024 R3: ∫ sin²x / (45x² + x² tan⁻¹x + x²√(2025 + tan⁻¹²x)) = π/90.
4. **Invented notation and operators** that must be read carefully:
   - the mean-value integral ⨍;
   - the indicator 1_ℚ(eπ) in the limits (answer 0, because both limits are 0);
   - the "mrt" root-distance function;
   - the discrete multiplicative integral ∏ₓ(2025x + 2026) (answer C·2025ˣΓ(x + 2026/2025));
   - fₙ defined by recursion with f_∞ = sgn;
   - Si(x) and Li₂ supplied with definitions.
5. **Answers built around named constants:** Catalan's G, γ, ζ(3), ζ(4), π coth π, csch, sinh⁻¹, ln Γ (Raabe:
   ∫₃⁵ ln Γ = ln(13824π) − 7). Organisers clearly enjoy answers like "1 − γ − π²/6".
6. **Floor-function integrals as disguised series.** Examples: ∫₀^∞ ⌊x⌋/(1+⌊x⌋²+⌊x⌋⁴) = ½ (telescoping), and
   ∫ 2^{⌊2ˣ⌋+x}/(3^{2^{⌊2ˣ⌋}}+1) = 1/(2 ln 2). Generators should produce many "piecewise-constant integrand → series
   → telescoping/known constant" items.
7. **Final answer can be an integer from a crossnumber.** R2 crossnumber clues need integer or digit answers,
   for example floor/ceiling of an integral: ⌈∫…⌉ = 1, and ⌊∫…⌋ = 1999.
8. **Friendly, chatty solutions** (":)" endings, "Weierstrass works too. But can you do that in four minutes?",
   "It's a bit cursed that way though"). Useful as a tone template.
9. **Self-similar constructions:**
   - nested radicals √(x + √(x + …)) and differences of nested radicals;
   - nested fractional parts {x{x{x}}};
   - nested absolute values |x − |x² − |x³ − …||| (limit 1 − ln 2);
   - Ramanujan's radical √(1 + x√(1 + (x+1)√…)) = x + 1;
   - infinite products ∏cos(x/2ⁱ) = sin x / x.

---

## 6. Representative problem bank

### 6.0 How answers were verified

- **[num OK]**: I evaluated the integral numerically with mpmath (quadrature, or nsum after reducing a floor
  integral to its exact series) and it matched the official answer to at least 6 significant figures.
  Parametric problems were checked at a sample parameter value, noted in the entry.
- Otherwise the entry carries the official answer only.
- Script: `/private/tmp/claude-501/ukbee/scripts/verify.py` (scratch, not in repo).

**Abbreviations:**
- Sources: R1 = Round 1, R2G = Round 2 Group, R2R = Round 2 Relay, R3-T Bb Ff = Round 3 Tournament Battle b
  Fight f, R3-CL g = Chainlink Game g.
- Diff = difficulty on a 1–10 scale.

**Summary of checks:**
- About 70 answers were checked numerically.
- The first pass flagged 9 mismatches. Every one was a quadrature or numerical artefact (slowly decaying or
  oscillatory tails, or cancellation near 0), or my own transcription or reduction error. All 9 matched once
  rewritten (substitution x = eᵗ, splitting off the non-oscillatory part, or the stable algebraic form).
- 25R2R-19 used a finite n of 10⁶ and gave 1.2499986, consistent with the limit 5/4.
- One exception: 2022 R1 #25, ∫₀^∞ ln x sin x/x dx = −γπ/2. This is a standard result, but my oscillatory
  quadrature only reached about 3 digits.
- **No official answer was found to be wrong.**

#### A. Round 1 (qualifier) — UKUIB

1. **2025 R1 #1** (trap): $\displaystyle\int_0^{\pi/4}\frac{dx}{x^2+1}$
   - Answer: $\tan^{-1}(\pi/4)$
   - Technique: direct (trap)
   - Diff 1, ~15 s
   - Key: the bound is π/4, not 1. Do not "simplify" to π/4.
2. **2025 R1 #4** (pun): $\displaystyle\int_0^{a} e^{i\pi/2}\,dz$
   - Answer: $ai$ ("an answer that was AI")
   - Technique: constant integrand
   - Diff 1, 10 s
   - Key: e^{iπ/2} = i.
3. **2023 R1 #4** (trap): $\displaystyle\int 2x\,dX$
   - Answer: $2xX + C$
   - Technique: reading the variable
   - Diff 1, 10 s
   - Key: the variable of integration is capital X.
4. **2024 R1 #4** (troll): $\displaystyle\int \sin^2+\cos^2\,ds$
   - Official answer: $\frac{s^2 i n^2}{2}+\frac{c o s^3}{3}+C$
   - Technique: notation joke
   - Diff 1, 30 s
   - Key: with no argument, "sin²" is read as the product s·i·n² of variables, and ds makes s the variable.
5. **2023 R1 #5**: $\displaystyle\int_{\mathbf 1_{\mathbb Q}(e+\pi)}^{\mathbf 1_{\mathbb Q}(e\pi)}\cos(\pi x)\,dx$
   - Official answer: 0
   - Technique: troll
   - Diff 2, 30 s
   - Key: the official answer takes both limits as 0. Whether e+π and eπ are rational is an open problem, so the
     answer rests on the standard conjecture that both are irrational. A deliberately cheeky problem.
6. **2025 R1 #3**: $\displaystyle\int_0^\infty \operatorname{sech}(2\ln x)\,dx$
   - Answer: $\pi/\sqrt2$ **[num OK]**
   - Technique: exponential form + Glasser / x − 1/x
   - Diff 4, 2 min
   - Key: sech(2 ln x) = 2/(x² + x⁻²) = 2/((x − 1/x)² + 2).
7. **2025 R1 #5**: $\displaystyle\int_{-\pi/2}^{\pi/2}\frac{\cos x}{1+\sqrt[x]{e}}\,dx$
   - Answer: 1 **[num OK]**
   - Technique: x ↦ −x
   - Diff 3, 1 min
   - Key: $f(x)/(1+g)+f(x)/(1+1/g)=f(x)$ when g(−x) = 1/g(x).
8. **2025 R1 #6**: $\displaystyle\int_0^1\sqrt{-\ln x}\,dx$
   - Answer: $\tfrac{\sqrt\pi}{2}$ (half marks for Γ(3/2) left unevaluated) **[num OK]**
   - Technique: x = e^{−t} → Γ
   - Diff 3, 1 min
9. **2025 R1 #8**: $\displaystyle\int_0^\infty\Bigl(1-\tfrac{x}{1}\bigl(1-\tfrac{x}{2}(1-\tfrac{x}{3}(1-\tfrac x4(\cdots)))\bigr)\Bigr)dx$
   - Answer: 1
   - Technique: recognise the series
   - Diff 3, 1 min
   - Key: the nested expression is $\sum (-x)^n/n! = e^{-x}$.
10. **2025 R1 #10** (= **2022 R1 #9**, a repeated problem): $\displaystyle\int_0^{\pi/2}\frac{\tan^{-1}(b\sin x)}{\sin x}\,dx$
    - Answer: $\frac{\pi}{2}\sinh^{-1} b$ **[num OK, b = 2]**
    - Technique: DUTIS
    - Diff 5, 4 min
    - Key: differentiating in b gives $\int dx/(1+b^2\sin^2x)=\frac{\pi}{2\sqrt{1+b^2}}$.
11. **2025 R1 #12**: $\displaystyle\lim_{n\to\infty}\int_0^1 \bigl|x-|x^2-|x^3-|\cdots-|x^{n-1}-|x^n||\cdots|||\bigr|\,dx$
    - Answer: $1-\ln 2$
    - Technique: unravel absolute values
    - Diff 6, 6 min
    - Key: on [0,1] the powers decrease, so the expression is an alternating sum $x-x^2+x^3-\cdots$, whose
      integral is the alternating harmonic tail.
12. **2025 R1 #13**: $\displaystyle\iiint_{|x|+|y|+|z|\le1}\lceil x^2+y^2+z^2\rceil\,dV$
    - Answer: 4/3
    - Technique: troll / geometry
    - Diff 3, 1 min
    - Key: r² ≤ 1 on the octahedron, so the ceiling is 1 almost everywhere. Integrate 1 over a volume of 4/3.
13. **2025 R1 #14**: $\displaystyle\int_0^{2\pi}\sin(\sin x+2025x)\,dx$
    - Answer: 0 **[num OK]**
    - Technique: symmetry x ↦ 2π − x
    - Diff 3, 1 min
    - Key: the integrand is odd about π.
14. **2025 R1 #16**: $\displaystyle\int_0^\infty\frac{dx}{(x^4+1)^2}$
    - Answer: $\frac{3\pi}{8\sqrt2}$ **[num OK]**
    - Technique: Beta function or reduction
    - Diff 5, 4 min
    - Key: $\frac14 B(\tfrac14,\tfrac74)$; reflection gives π/sin(π/4).
15. **2025 R1 #18**: $\displaystyle\int_0^{\pi/2}\frac{x}{\tan x}\,dx$
    - Answer: $\frac{\pi}{2}\ln2$ **[num OK]**
    - Technique: IBP + $\int\ln\sin$
    - Diff 4, 2 min
16. **2025 R1 #19**: $\displaystyle\int_0^{2025}\Bigl(\frac{x}{\sqrt{x+\sqrt{x+\sqrt{x+\cdots}}}}-\sqrt{x-\sqrt{x-\sqrt{x-\cdots}}}\Bigr)dx$
    - Answer: 0
    - Technique: nested radicals
    - Diff 4, 2 min
    - Key: let f = (1+√(1+4x))/2 and g = (√(1+4x)−1)/2. Then x/f = g.
17. **2025 R1 #20**: $\displaystyle\int_0^{\pi/2}\!\int_0^1 \exp\!\bigl(t+t^{\tan\theta}\bigr)\,dt\,d\theta$
    - Answer: $\frac{\pi}{4}(e^2-1)$ **[num OK]**
    - Technique: symmetry θ ↦ π/2 − θ
    - Diff 7, 6 min
    - Key: pair $t^{\tan\theta}$ with $t^{\cot\theta}$, swap the order of integration, and use u = t^{tan θ}
      substitution symmetry.
18. **2025 R1 #21**: $\displaystyle\int_0^1\!\cdots\!\int_0^1\max(x_1,\dots,x_{2025})\,dx_1\cdots dx_{2025}$
    - Answer: $\frac{2025}{2026}$
    - Technique: probability (expected value of the maximum)
    - Diff 3, 1 min
    - Key: the max has density $n x^{n-1}$, so its mean is n/(n+1).
19. **2025 R1 #22**: $\displaystyle\int_0^\infty\Bigl(\frac{x}{(2^x-1)^2}-\frac{4x}{(4^x-1)^2}\Bigr)dx$
    - Answer: $\frac{1}{\ln2}$ **[num OK]**
    - Technique: algebra / scaling
    - Diff 6, 5 min
    - Key: set a = 2ˣ. The difference simplifies to $x\frac{a+3}{(a-1)(a+1)^2}$. Alternatively, subtract the
      x ↦ 2x rescaled copy and telescope.
20. **2025 R1 #23**: $\displaystyle\int_1^e\Bigl(\sqrt{\ln x}+\tfrac{1}{e-1}\exp\bigl((\tfrac{x-1}{e-1})^2\bigr)\Bigr)dx$
    - Answer: e **[num OK]**
    - Technique: integral of the inverse function (the two terms are inverse functions after rescaling)
    - Diff 6, 5 min
21. **2025 R1 #25**: $\displaystyle\int_0^{25}\sqrt{1+x\sqrt{1+(x+1)\sqrt{1+(x+2)\sqrt{\cdots}}}}\,dx$
    - Answer: 675/2
    - Technique: Ramanujan's nested radical
    - Diff 4, 1 min
    - Key: the integrand equals x + 1.
22. **2025 R1 #26**: $\displaystyle\int_0^1\frac{x(x-1)}{(x+1)\ln x}\,dx$
    - Answer: $\ln\frac4\pi$ **[num OK]**
    - Technique: DUTIS + Wallis
    - Diff 7, 8 min
    - Key: $I(a)=\int\frac{x^a(x-1)}{(x+1)\ln x}$, so $I'(a) = \int x^a\frac{x-1}{x+1}$, which leads to a log of a
      Wallis-type product.
23. **2025 R1 #29**: $\displaystyle\int_0^{124}f(x)^2\,dx$, where $f^3+xf=125$
    - Answer: 812 **[num OK]**
    - Technique: implicit / inverse substitution
    - Diff 5, 4 min
    - Key: parametrise by y = f, so x = (125 − y³)/y and integrate $y^2\,dx$ for y from 5 down to 1.
24. **2025 R1 #30**: $\displaystyle\int_1^2\frac{\tan^{-1}(1+x)}{x}\,dx$
    - Answer: $\frac{3\pi\ln2}{8}$ **[num OK]**
    - Technique: x ↦ 2/x pairing
    - Diff 7, 7 min
    - Key: $\tan^{-1}(1+x)+\tan^{-1}(1+2/x)=3\pi/4$, and the map x ↦ 2/x sends [1,2] to itself.
25. **2024 R1 #2**: $\displaystyle\int(1+2024x^{2024})e^{x^{2024}}dx$
    - Answer: $xe^{x^{2024}}+C$
    - Technique: reverse product rule
    - Diff 2, 30 s
26. **2024 R1 #3**: $\displaystyle\int\frac{\ln x+1}{x^x+x^{-x}}\,dx$
    - Answer: $\tan^{-1}(x^x)+C$
    - Technique: u = xˣ
    - Diff 3, 1 min
27. **2024 R1 #6**: $\displaystyle\int_{-\infty}^\infty\frac{e^{-x^2}}{e^x+1}\,dx$
    - Answer: $\frac{\sqrt\pi}{2}$ **[num OK]**
    - Technique: x ↦ −x pairing
    - Diff 3, 1 min
28. **2024 R1 #7**: $\displaystyle\int_0^1\sqrt[3]{x}\,\Bigl\lfloor\frac{1}{\sqrt[3]{x}}\Bigr\rfloor dx$
    - Answer: $\frac{\pi^4}{120}=\frac34\zeta(4)$ **[num OK]**
    - Technique: floor → series → ζ
    - Diff 6, 5 min
    - Key: on $[1/(n+1)^3,1/n^3)$ the floor equals n. The resulting sum telescopes into a ζ(4) term.
29. **2024 R1 #8**: $\displaystyle\int_0^\infty\frac{dx}{(x+1)(\ln^2x+1)}$
    - Answer: π/2 **[num OK, via x = eᵗ]**
    - Technique: x ↦ 1/x
    - Diff 4, 2 min
    - Key: after x = eᵗ, $\frac{e^t}{e^t+1}+\frac{e^{-t}}{e^{-t}+1}=1$.
30. **2024 R1 #9**: $\displaystyle\int_0^{2\pi}\frac{dx}{1+\sqrt{1-\sin^2x}}$
    - Answer: 4 **[num OK]**
    - Technique: |cos| trap + t-sub
    - Diff 4, 3 min
    - Key: $\sqrt{1-\sin^2x}=|\cos x|$, not cos x.
31. **2024 R1 #11**: $\displaystyle\int_0^\infty\frac{\operatorname{Si}(x)\sin x}{x}\,dx$
    - Answer: $\frac{\pi^2}{8}$ **[num OK]**
    - Technique: recognise f′f, since Si′ = sin x / x
    - Diff 3, 1 min
    - Key: the integral is $[\operatorname{Si}^2/2]_0^\infty = \frac12 (\pi/2)^2$.
32. **2024 R1 #12**: $\displaystyle\int_{-\infty}^\infty\frac{dx}{(e^x+e^{-x}+2)^2}$
    - Answer: 1/6 **[num OK]**
    - Technique: algebra
    - Diff 3, 2 min
    - Key: $e^x+e^{-x}+2=4\cosh^2(x/2)$, so the integrand is $\frac1{16}\operatorname{sech}^4(x/2)$.
33. **2024 R1 #14**: $\displaystyle\int_0^1\frac{\tan^{-1}(x^n)}{x}\,dx$
    - Answer: $G/n$ **[num OK, n = 3]**
    - Technique: u = xⁿ + Catalan
    - Diff 4, 1.5 min
34. **2024 R1 #16**: $\displaystyle\int_0^\infty\frac{e^{-px^2}-e^{-qx^2}}{x^2}\,dx$
    - Answer: $\sqrt\pi(\sqrt q-\sqrt p)$ **[num OK, p = 1, q = 4]**
    - Technique: DUTIS or IBP → Gaussian
    - Diff 4, 3 min
35. **2024 R1 #19**: $\displaystyle\int_0^{\pi/4}\tan^{-1}\!\Bigl(\frac{1+\tan x}{\sqrt2}\Bigr)dx$
    - Answer: $\frac{\pi^2}{16}$ **[num OK]**
    - Technique: King's rule
    - Diff 5, 4 min
    - Key: after King's rule, the two arctan arguments multiply to 1, so the terms sum to π/2.
36. **2024 R1 #25**: $\displaystyle\int_0^1\sin(\pi x)\ln\Gamma(x)\,dx$
    - Answer: $\frac{\ln\pi-\ln2+1}{\pi}$ **[num OK]**
    - Technique: King's rule + reflection formula
    - Diff 6, 5 min
    - Key: averaging x and 1 − x gives $\ln(\pi/\sin\pi x)$.
37. **2024 R1 #27**: $\displaystyle\int_0^\infty\frac{e^{-x}}{\sqrt x\,\sqrt[x]{e}}\,dx$
    - Answer: $\frac{\sqrt\pi}{e^2}$ **[num OK]**
    - Technique: Glasser / Cauchy–Schlömilch
    - Diff 6, 5 min
    - Key: the integrand is $x^{-1/2}e^{-(x+1/x)}$. Substitute x = u² and use $(u-1/u)^2$.
38. **2024 R1 #28**: $\displaystyle\int_0^1\frac{\sin^{-1}(x^2)+\sin^{-1}(\sqrt x)}{\sqrt{1-x^2}}\,dx$
    - Answer: $\frac{\pi^2}{4}$ **[num OK]**
    - Technique: x = sin θ + inverse-function pairing
    - Diff 7, 7 min
39. **2024 R1 #30**: $\displaystyle\int_0^{\pi/2}\cosh^{-1}(\sin x+\cos x)\,dx$
    - Answer: $\frac{\pi}{2}\ln2$ **[num OK]**
    - Technique: algebra + King's rule
    - Diff 7, 6 min
40. **2023 R1 #12**: $\displaystyle\int_{420}^{1672}\frac{\sqrt{\ln(2023-x)}}{\sqrt{\ln(2023-x)}+\sqrt{\ln(x-69)}}\,dx$
    - Answer: 626
    - Technique: King's rule
    - Diff 3, 1 min
    - Key: 420 + 1672 = 2023 + 69, so the answer is half the interval length. The numbers are memes.
41. **2023 R1 #14**: $\displaystyle\int_0^1(\ln\ln x)^{\frac{\ln\ln x}{\ln\ln\ln x}}\,dx$
    - Answer: −1
    - Technique: shock simplification
    - Diff 3, 1 min
    - Key: the base to that exponent collapses to $e^{\ln\ln x}=\ln x$. This is a formal manipulation that
      ignores domain issues, and is part of the joke.
42. **2023 R1 #18**: $\displaystyle\int_0^1\frac{dx}{\Gamma(x)^2+\pi\csc(\pi x)}$
    - Official answer: $1/\pi^2$ **[num OK]**
    - Technique: reflection formula, then King's rule
    - Diff 6, 5 min
    - Key: π csc(πx) = Γ(x)Γ(1−x). The 1/π² comes from a non-obvious pairing, and I did not reconstruct the
      exact steps; see the 2023 worked answers.
43. **2023 R1 #22**: $\displaystyle\int_0^\infty\frac{x+\sin x}{\sqrt{e^x}}\,dx$
    - Answer: 24/5 **[num OK]**
    - Technique: Laplace transforms
    - Diff 2, 1 min
    - Key: the integral is 4 + 4/5.
44. **2023 R1 #25**: $\displaystyle\int_0^{e^{1+e}}\frac{W(W(x))}{x}\,dx$
    - Answer: $e+\tfrac12$ **[num OK]**
    - Technique: substitute through W twice
    - Diff 6, 5 min
45. **2023 R1 #28**: $\displaystyle\int_0^7\Bigl(\sqrt[3]{\sqrt{x^2+1}+x}-\sqrt[3]{\sqrt{x^2+1}-x}\Bigr)dx$
    - Answer: 9 **[num OK]**
    - Technique: Cardano / inverse function
    - Diff 6, 5 min
    - Key: the integrand y satisfies $y^3+3y=2x$, so $\int y\,dx$ can be done via x(y).
46. **2023 R1 #30**: $\displaystyle\int_0^1\frac{1}{1-x}\sqrt{\frac{\{1/x\}}{1-\{1/x\}}}\,dx$
    - Answer: π **[num OK]**
    - Technique: floor → series → telescoping
    - Diff 8, 10 min
47. **2022 R1 #2**: $\displaystyle\int_0^{100}\lceil x\rceil\lfloor x\rfloor\,dx$
    - Answer: 333300
    - Technique: floor sum
    - Diff 2, 1 min
    - Key: the integral is $\sum_{k=0}^{99}k(k+1)$.
48. **2022 R1 #7**: $\displaystyle\int_0^{\pi/2}x\prod_{i=1}^\infty\cos\frac{x}{2^i}\,dx$
    - Answer: 1
    - Technique: Viète product
    - Diff 3, 1 min
    - Key: the product equals sin x / x.
49. **2022 R1 #10**: $\displaystyle\int_0^\infty\frac{x^3}{e^x+1}\,dx$
    - Answer: $\frac{7\pi^4}{120}$
    - Technique: series → η(4)Γ(4)
    - Diff 5, 3 min
50. **2022 R1 #17**: $\displaystyle\int_{-\infty}^\infty\frac{\cos t}{\cosh t}\,dt$
    - Answer: $\pi\operatorname{sech}\frac{\pi}{2}$ **[num OK]**
    - Technique: series or contour
    - Diff 7, 6 min
51. **2022 R1 #20**: $\displaystyle\int_0^1\frac{\ln(1+x+x^2)}{x}\,dx$
    - Answer: $\frac{\pi^2}{9}$ **[num OK]**
    - Technique: factor
    - Diff 5, 4 min
    - Key: $1+x+x^2=\frac{1-x^3}{1-x}$, which reduces to ζ(2) terms.
52. **2022 R1 #28**: $\displaystyle\int_0^1\frac{1}{\sqrt{1-x^2}}\ln\frac{\sqrt{1+x}+1}{\sqrt{1+x}-1}\,dx$
    - Answer: 4G **[num OK]**
    - Technique: trig sub → Catalan
    - Diff 7, 8 min
53. **2021 R1 #8**: $\displaystyle\int_{-\infty}^\infty\frac{dx}{(x^3+x^{-3})^2}$
    - Answer: π/9 **[num OK]**
    - Technique: u = x³
    - Diff 4, 3 min
    - Key: the integrand is x⁶/(x⁶+1)², and u = x³ reduces it to $\int u^2/(u^2+1)^2$-type terms.
54. **2021 R1 #14**: $\displaystyle\int_0^{\pi/2}\ln(7997\sin^2\theta+7945\cos^2\theta)\,d\theta$
    - Answer: $\pi\ln\frac{\sqrt{7997}+\sqrt{7945}}{2}$ **[num OK]**
    - Technique: known formula or DUTIS
    - Diff 5, 3 min
55. **2021 R1 #16**: $\displaystyle\int_0^{\pi/2}\frac{\{\tan x\}}{\tan x}\,dx$
    - Answer: $\frac12\bigl(\pi-\ln\frac{\sinh\pi}{\pi}\bigr)$ **[num OK]**
    - Technique: floor + the sine-product formula
    - Diff 8, 10 min
56. **2021 R1 #36**: $\displaystyle\int_0^1\frac{(\tan^{-1}x)^2}{x}\,dx$
    - Answer: $\frac{\pi G}{2}-\frac78\zeta(3)$ **[num OK]**
    - Technique: IBP + log-sin integrals
    - Diff 9, 12 min
57. **2021 R1 #38**: $\displaystyle\int_3^5\ln\Gamma(x)\,dx$
    - Answer: $\ln(13824\pi)-7$ **[num OK]**
    - Technique: Raabe's formula
    - Diff 6, 4 min
    - Key: reduce to $\int_0^1 \ln\Gamma = \ln\sqrt{2\pi}$ via Γ(x+1) = xΓ(x).
58. **2020 R1 #21**: $\displaystyle\int_0^\pi\ln(1-2\pi\cos x+\pi^2)\,dx$
    - Answer: $2\pi\ln\pi$ **[num OK]**
    - Technique: Poisson / known log integral
    - Diff 5, 3 min
    - Key: use the |a| > 1 branch, since a = π > 1.
59. **2020 R1 #39**: $\displaystyle\int_0^1\ln\frac{2+x}{2-x}\,\frac{dx}{x\sqrt{1-x^2}}$
    - Answer: $\frac{\pi^2}{6}$ **[num OK]**
    - Technique: DUTIS in the "2"
    - Diff 7, 7 min

#### B. Round 2 (Group, Relay) — UKUIB 2025/26

60. **2025 R2G #1**: $\displaystyle\int_0^\pi\ln\bigl(\cos x+\sqrt{1+\cos^2x}\bigr)dx$
    - Answer: 0 **[num OK]**
    - Technique: King's rule
    - Diff 3, 1 min
    - Key: x ↦ π − x turns the integrand into sinh⁻¹ of −cos x, which is odd.
61. **2025 R2G #2**: $\displaystyle\int_0^1\frac{dx}{\sqrt[3]{\sqrt[3]{x}-x}}$
    - Answer: $\pi/\sqrt3$ **[num OK]**
    - Technique: Beta function
    - Diff 5, 4 min
62. **2025 R2G #5**: $\displaystyle\int_0^{\pi/2}(\sin x+\cos x)\tan^{-1}(\sin x)\,dx$
    - Answer: $\frac{\pi}{\sqrt2}-\frac{\pi}{4}-\frac{\ln2}{2}$ **[num OK]**
    - Technique: IBP on both pieces
    - Diff 5, 5 min
63. **2025 R2G #7**: $\displaystyle\int_{-\infty}^\infty\frac{dx}{(e+e^x)(x^4-4x^3+6x^2-4x+2)}$
    - Answer: $\frac{\pi}{2\sqrt2\,e}$ **[num OK]**
    - Technique: shift x = 1 + u + the 1/(1+eᵘ) trick
    - Diff 6, 4 min
    - Key: the quartic is (x − 1)⁴ + 1.
64. **2025 R2R #9**: $\displaystyle\int_0^\infty\frac{\sin x}{x(\cosh x+\cos x)}\,dx$
    - Answer: π/4 **[num OK]**
    - Technique: hard (series or contour)
    - Diff 9, 10+ min
65. **2025 R2R #10**: $\displaystyle\prod_x(2025x+2026)$, where ∏ₓ inverts $f\mapsto f(x+1)/f(x)$
    - Answer: $C\cdot2025^x\,\Gamma\!\bigl(x+\tfrac{2026}{2025}\bigr)$
    - Technique: invented operator → Γ
    - Diff 5, 3 min
66. **2025 R2R #13**: $\displaystyle\int_{-\infty}^\infty e^{x-\sinh^2x}\,dx$
    - Answer: √π **[num OK]**
    - Technique: split eˣ = cosh x + sinh x
    - Diff 5, 3 min
    - Key: the sinh part is odd and drops out; for the cosh part, u = sinh x gives a Gaussian.
67. **2025 R2R #14**: $\displaystyle\int_0^\infty\frac{x^{e/2-1}(1+\ln x)}{x^e+1}\,dx$
    - Answer: π/e **[num OK]**
    - Technique: x ↦ 1/x kills the ln term
    - Diff 4, 2 min
68. **2025 R2R #17**: $\displaystyle\int_1^\infty\frac{dx}{\lfloor x+\lfloor x\rfloor\rfloor^2}$
    - Answer: $\frac{\pi^2}{24}$ **[num OK]**
    - Technique: floor → $\sum1/(4n^2)$
    - Diff 3, 1.5 min
69. **2025 R2R #20**: $\displaystyle\Bigl\lfloor\int_2^{2025}\frac{dx}{\lfloor2\log_x5+4\log_x3\rfloor}\Bigr\rfloor$
    - Answer: 1999
    - Technique: floor in logs
    - Diff 6, 5 min
    - Key: $2\log_x5+4\log_x3=\log_x 2025$.

#### C. Round 3 (Grand Final, 2024/25) — live, 2.5–4 minutes per problem

70. **R3-T B1F1 #1**: $\displaystyle\int_0^\infty\frac{\lfloor x\rfloor}{1+\lfloor x\rfloor^2+\lfloor x\rfloor^4}\,dx$
    - Answer: 1/2 **[num OK]**
    - Technique: floor → telescoping
    - Diff 4, 2 min
    - Key: $1+n^2+n^4=(n^2-n+1)(n^2+n+1)$.
71. **R3-T B1F1 #2**: $\displaystyle\int_0^{\pi/4}(4\cos^2x-1)\sqrt{\tan x}\,dx$
    - Answer: 1 **[num OK]**
    - Technique: partial IBP
    - Diff 5, 2.5 min
    - Key: the √tan pieces cancel.
72. **R3-T B1F2 #2**: $\displaystyle\int_1^\infty\frac{dx}{x(x^{\ln 2048}+1)}$
    - Answer: 1/11
    - Technique: factor $x^{-k}$
    - Diff 3, 1.5 min
    - Key: ln 2048 = 11 ln 2.
73. **R3-T B1F2 #3**: $\displaystyle\int_0^{2\pi}\frac{dx}{(1+2^{\sin x})(1+2^{\cos x})}$
    - Answer: π/2 **[num OK]**
    - Technique: King's rule twice
    - Diff 5, 2.5 min
74. **R3-T B1F3 #1**: $\displaystyle\int_{-1}^1\frac{2025+e^x+e^{-x}}{1+2025^x}\,dx$
    - Answer: $2025+e-\frac1e$
    - Technique: even/(1 + b^{odd})
    - Diff 3, 1 min
75. **R3-T B1F3 #2**: $\displaystyle\int_0^\infty\frac{dx}{\sinh\sqrt x+\operatorname{csch}\sqrt x}$
    - Answer: π **[num OK]**
    - Technique: u = √x + IBP
    - Diff 5, 2.5 min
76. **R3-T B1F3 #3**: $\displaystyle\int_0^1\sqrt{x+x^3}+\sqrt{x+\sqrt[3]{x}}\,dx$
    - Answer: $\frac{4\sqrt2}{3}$
    - Technique: u³ = x on the second term
    - Diff 4, 2 min
    - Key: the two terms combine into an exact derivative.
77. **R3-T B2F1 #2**: $\displaystyle\int_0^\infty\frac{\tan^{-1}x}{x(\ln^2x+1)}\,dx$
    - Answer: $\frac{\pi^2}{4}$ **[num OK]**
    - Technique: border flip x ↦ 1/x
    - Diff 4, 2 min
78. **R3-T B2F1 #3**: $\displaystyle\int_1^\infty\frac{dx}{x\sqrt{\sqrt[e]{x}-1}}$
    - Answer: eπ **[num OK]**
    - Technique: $u=\sqrt{x^{1/e}-1}$
    - Diff 3, 1.5 min
79. **R3-T B2F2 #1**: $\displaystyle\int\frac{x^2-1}{x^3+x}\ln\Bigl(x^3+\frac1{x^3}+3\bigl(x+\frac1x\bigr)\Bigr)dx$
    - Answer: $\frac32\ln^2\!\bigl(x+\frac1x\bigr)+C$
    - Technique: (x + 1/x)³ identity
    - Diff 4, 2 min
80. **R3-T B2F2 #3**: $\displaystyle\int_{-2024}^{2025}f_\infty(x)\,dx$, where $f_0=\frac{2x}{1+x^2}$ and $f_n=f_{n-1}\circ f_{n-1}$
    - Answer: 1
    - Technique: fixed points
    - Diff 4, 2 min
    - Key: $f_\infty = \operatorname{sgn}$.
81. **R3-T B3F1 #1**: $\displaystyle\int\frac{\ln x+2}{(xe)^{-x}+2}\,dx$
    - Answer: $\frac12\ln\bigl(1+2(xe)^x\bigr)+C$
    - Technique: spot the derivative
    - Diff 5, 2.5 min
    - Key: $[(xe)^x]'=(xe)^x(\ln x+2)$.
82. **R3-T B3F1 #2**: $\displaystyle\int_0^\infty\frac{\tan^{-1}\frac{x}{1+2x^2}-\tan^{-1}\frac{x}{1+12x^2}}{x}\,dx$
    - Answer: $\frac{\pi}{2}\ln\frac32$ **[num OK]**
    - Technique: arctan subtraction + Frullani
    - Diff 6, 3 min
83. **R3-T B3F2 #1**: $\displaystyle\int_{-\infty}^\infty\frac{2^{\lfloor2^x\rfloor+x}}{3^{2^{\lfloor2^x\rfloor}}+1}\,dx$
    - Answer: $\frac1{2\ln2}$
    - Technique: y = 2ˣ → floor sum → telescoping
    - Diff 7, 3 min
    - Key: $\frac{2^n}{3^{2^n}+1}=\frac{2^n}{3^{2^n}-1}-\frac{2^{n+1}}{3^{2^{n+1}}-1}$.
84. **R3-T B3F3 #1**: $\displaystyle\int_0^\infty\cos\Bigl(x^2+\frac1{x^2}\Bigr)dx$
    - Answer: $\frac{\sqrt{2\pi}}{4}(\cos2-\sin2)$ **[num OK]**
    - Technique: Glasser + Fresnel
    - Diff 6, 3 min
85. **R3-T B3F3 #2**: $\displaystyle\int_0^1x^e(e^x+e^{-x})+x^{e-1}(e^{x+1}-e^{1-x})\,dx$
    - Answer: $e-\frac1e$
    - Technique: double reverse product rule
    - Diff 4, 2 min
86. **R3-T B4F1 #1** (final): $\displaystyle\int_0^\infty\frac{3^{-\lfloor x\rfloor}\tan(3^{-\lfloor x\rfloor})}{3-\tan^2(3^{-\lfloor x\rfloor})}\,dx$
    - Answer: $\frac{1-3\cot3}{8}$ **[num OK]**
    - Technique: tan 3θ identity → telescoping
    - Diff 8, 4 min
87. **R3-T B4F1 #3** (final): $\displaystyle\lim_{n\to\infty}n\int_0^{\pi/4}\tan^nx\,dx$
    - Answer: 1/2
    - Technique: $I_n+I_{n+2}=\frac1{n+1}$ + squeeze
    - Diff 5, 2.5 min
88. **R3-T B4F2 #2** (final): $\displaystyle\int\frac{e^{W(x)}}{x^2}\,dx$
    - Answer: $\ln|W(x)|-\frac{1}{W(x)}+C$
    - Technique: w = W(x)
    - Diff 5, 3 min
89. **R3-T B4F2 #3** (final): $\displaystyle\int_{-\infty}^\infty\frac{\sin^2x}{45x^2+x^2\tan^{-1}x+x^2\sqrt{2025+(\tan^{-1}x)^2}}\,dx$
    - Answer: π/90 **[num OK]**
    - Technique: generalised x ↦ −x
    - Diff 6, 4 min
    - Key: $\int\frac{e(x)}{b+o(x)+\sqrt{b^2+o(x)^2}}=\frac1b\int_0^a e$, where e is even and o is odd.
90. **R3-T B4F3 #1** (final): $\displaystyle\int_0^{\pi/4}\frac{dx}{\sqrt[4]2+\sqrt{1+\tan x}}$
    - Answer: $\frac{\pi}{8\sqrt[4]2}$ **[num OK]**
    - Technique: King's rule in disguise
    - Diff 6, 4 min
    - Key: $(1+\tan x)(1+\tan(\pi/4-x))=2$.
91. **R3-T B4F3 #2** (final): $\displaystyle\int_0^\infty\frac{\lfloor x\rfloor!\,(2\lfloor x\rfloor)!!}{(2\lceil x\rceil-1)!}\,dx$
    - Answer: π/2 **[num OK]**
    - Technique: floor → Beta → geometric series
    - Diff 7, 4 min
92. **R3-T B4F3 #3** (final): $\displaystyle\int_1^3\frac{\ln x}{x^2+3}\,dx$
    - Answer: $\frac{\pi\ln3}{12\sqrt3}$ **[num OK]**
    - Technique: split at √3 + x ↦ 3/x
    - Diff 5, 3 min
93. **R3-T tiebreaker**: $\displaystyle\int_{-2024}^{2025}\frac{dx}{3^x+\sqrt3}$
    - Answer: $\frac{4049}{2\sqrt3}$
    - Technique: reflection about x = 1/2
    - Diff 4, 2 min
94. **R3-CL5 #4**: $\displaystyle\int_0^1\frac1x-\Bigl\lfloor\frac1x\Bigr\rfloor-\frac1{x^2}\Bigl\lfloor\frac1x\Bigr\rfloor^{-2}dx$
    - Answer: $1-\gamma-\frac{\pi^2}{6}$ **[num OK]**
    - Technique: floor → γ and ζ(2)
    - Diff 6, 4 min
95. **R3-CL5 #8**: $\displaystyle\int\frac{\cos x+1-x^2}{(x\sin x+1)\sqrt{1-x^2}}\,dx$
    - Answer: $\sin^{-1}\frac{x+\sin x}{x\sin x+1}+C$
    - Technique: spot the derivative (the hardest problem of its game)
    - Diff 8, 5 min

#### D. Other bees (for calibration)

96. **UTM (Toronto) 2023 #4** (teams, 45 min, 9 problems): $\displaystyle\int_1^{10}\lfloor\ln\lfloor x\rfloor\rfloor\,dx$
    - Answer: 9
    - Technique: floor case split
    - Diff 2, 1.5 min
97. **UTM 2023 #8**: $\displaystyle\int\sqrt{x+\sqrt{x+\sqrt{x+\cdots}}}\,dx$
    - Answer: $\frac x2+\frac1{12}(4x+1)^{3/2}+C$
    - Technique: nested radical → quadratic
    - Diff 2, 1 min
98. **UTM 2023 tie-breaker 3**: $\displaystyle\int_1^3f^{-1}(y)\,dy$ for $f(x)=x^3+x+1$
    - Answer: 5/4
    - Technique: integral of the inverse function
    - Diff 3, 1.5 min
    - Key: $\int_a^b f^{-1}=[xf(x)]-\int f$ over x ∈ [0, 1].

**Calibration note:** the UTM sheet sits at about UKUIB R1 positions 1–10 (difficulty 2–3). By contrast, UKUIB
R1 positions 25–30 and the 2025 R2 relay problems 9 and 12 sit above typical MIT qualifier level and around MIT
final-round difficulty, but they allow more time.


---

## 7. Sources

**UK University Integration Bee (primary)**
- Home: https://integration.soc.srcf.net/
- History and past competitions (format per year, winners): https://integration.soc.srcf.net/pastcomp.html
- Resource pack (all papers 2020–2025): https://integration.soc.srcf.net/Resource%20pack.zip
- Syllabus: https://integration.soc.srcf.net/UK_University_Integration_Bee_Syllabus.pdf
- Techniques guide: https://integration.soc.srcf.net/UK_University_Integration_Bee_Techniques_Guide.pdf
- Sample problems:
  - Problems: https://integration.soc.srcf.net/Integration_Competition_Sample_problems.pdf
  - Hints: https://integration.soc.srcf.net/Virtual_integration_competition_sample_hints.pdf
  - Answers: https://integration.soc.srcf.net/Integration_bee_sample_problems_answers.pdf
- Files inside the pack used here:
  - Round 1: `Round 1/{2020..2025}/…`
  - Round 2: `Round 2/2025/UK Version/{Group, Relay, Mark Scheme, Participation Guide}`
  - Round 3: `Round 3/2024/Round 3 Integration Bee Participant Guide.pdf` and
    `Round 3/2024/Problems & Solutions/{Tournament Solutions, Chainlink Game 5, Chainlink Answers}`
- NUS news on participation: https://www.math.nus.edu.sg/?p=37300 (the page body was empty when fetched)

**Other bees**
- Oxford Integration Bee 2023 (Invariants): https://www.invariants.org.uk/2023/02/oxford-integration-bee/ (now
  404; details are from the search snippet)
- Wikipedia list of bees: https://en.wikipedia.org/wiki/Integration_Bee
- UTM (Toronto) 2023:
  - Event page: https://utm.utoronto.ca/math-cs-stats/news/utm-math-club-inaugural-integration-bee
  - Problem sheet: https://utm.utoronto.ca/math-cs-stats/media/1984/download?inline
- Bonn: https://bibee.rocks/ (rules: /static/assets/other/rule_set_en.pdf; problems:
  /static/assets/other/integrals/problems_2025.pdf; **domain dead as of 2026-10-11**)
- Heidelberg (DPG): https://www.dpg-physik.de/vereinigungen/fachuebergreifend/ak/akjdpg/regional/rg-heidelberg/heidelberg-integration-bee
- IST Lisbon: https://tecnico.ulisboa.pt/en/events/mathematical-competition-focused-on-integral-calculus-integration-bee/
- UPC Barcelona: https://www.fib.upc.edu/en/node/25330
- UNSW: https://www.joomla.asoc.unsw.edu.au/events/social/53-integration-bee

**Gaps / not found**
- ETH standalone bee, TU Delft, Waterloo and McGill archives.
- Public problems from Warsaw, Vienna, EPFL and the Indian bees.
- YouTube recordings of the UKUIB finals; none were surfaced by search.
