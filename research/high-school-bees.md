# High-School Integration Bees and Calculus-Contest Integration Rounds

Research notes for building skills that **generate** high-school-level integration-bee problems.
Compiled 2026-10-11. Primary sources were downloaded and read: official PDFs from SMT, BMT, HMMT, Mu Alpha Theta National, the FAMAT Student Delegates, and the FAMAT standards (links in §7).
Every answer in §6 marked "num-verified" or "sym-verified" was checked with mpmath (30 digits) or sympy. Statements I could not confirm are marked **(uncertain)**.

---

## 1. Catalog of contests

There are two kinds of HS integration event, and the generator should treat them separately:

- **(A) Integration bees** are dedicated events with a written qualifier and then a live bracket.
- **(B) Calculus subject tests** are general calculus tests where roughly 30–60% of the questions are integrals. They are written, timed and individual.

### 1.1 FAMAT Student Delegates Integration Bee (Florida Association of Mu Alpha Theta)
- **Type:** a true bee, run by the FAMAT *Student Delegate Board* (students write the problems). It is held at the FAMAT State Convention (April) and listed among the Student Delegate events. Editions: Jan 2021 (1st, online over Zoom), Apr 8 2022 (2nd), Apr 15 2023 (3rd). Later editions probably exist but are not archived **(uncertain)**.
- **Qualifier:** written, short-answer, no calculators. The 2021 qualifier was **20 integrals in 30 minutes** (about 90 s each), proctored online, with ties broken by FAMAT-style "sudden death". The 2023 qualifier had 20 integrals (time limit not printed).
- **Live rounds:** contestants work on whiteboards with the integral projected on a slide.
  - 2022 rules: **90 seconds per integral**, with 45 s and 15 s warnings, best-of-3 elimination rounds. The **final is best-of-5 at 180 s per integral**.
  - Answers are checked yes/no by the host, and **indefinite integrals must include +C**.
  - 2023 rules: the first three elimination rounds are best of 3 and the final is best of 5, with sudden death if needed. The winner is the "Grand Integrator" and gets a "magical hat".
  - Decks hold **about 45–50 integrals** per final. Answers are exact closed forms (π, ln, √, e).
- **Audience:** Florida "Mu" (calculus) division students, mostly AP Calc BC and post-BC. Some tricks go beyond BC (King's rule, Dirichlet kernel, ∫e^{-x²}cos, ζ hints).

### 1.2 FAMAT / Mu Alpha Theta calculus topic tests (written)
- **Florida (FAMAT) regionals, statewides, invitationals and state convention:**
  - "Mu" division individual tests have **30 multiple-choice questions in 60 minutes**, no calculators, with **E = NOTA** ("None of These Answers").
  - Current scoring: 5 × correct, and a blank counts 1 point. Ties are broken by sudden death from Q1.
  - State convention topic tests include **"Integration (Calculus)"**, "Calculus Applications" and "Sequences and Series".
  - Ciphering (4 questions at 3 min each) and team rounds (12 + 1 questions) are free response in "generally accepted forms" (rationalized denominators, simplest radical form, fractions).
- **Mu Alpha Theta National Convention:** has a **"Mu Integration" topic test** (2003 through 2025 archived), 30 MC questions with NOTA, plus "DNE" choices and "Divergent" choices.
  - The 2025 test went far beyond BC: ln Γ with the reflection formula *given as a hint*, ∫ln²tan with a series hint, Dirichlet-beta values, and "limit of n∫…".
  - The 2023 test was much tamer: Riemann sums, |quadratic|, a PDF normalization, Buffon's needle, average value, Wallis.
  - Time is 60 min, the standard length for MAΘ topic tests **(uncertain: not printed on the test)**.
- **FAMAT Calculus Standards (2014, still posted):** these are the official syllabus.
  - AP Calc AB topics, then a "Section 13: Calculus BC Topics" (L'Hôpital, polar/parametric, **IBP and partial fractions**, improper integrals, series/Taylor).
  - Difficulty quota per 30-question test: **10 Easy (≥75% correct), 5 Moderate-Easy, 5 Moderate, 5 Moderate-Hard (5–25%), 5 Hard (≤5%)**.
  - Solutions "must use only content that is in the Curriculum". A problem that becomes trivial with outside knowledge should not be placed among the Hard questions.

### 1.3 Stanford Math Tournament (SMT)
- **Calculus subject test:** 10 short-answer questions in 50 minutes, no calculators. Archived 2011–2014, 2018–2020 and 2022–2025 (no calculus test in 2021). It has a separate 3-question tiebreaker, and 2025 used an estimation tiebreaker instead (∫_π^{2025π} sin²x/ln x to 4 decimals).
- **SMT Integration Bee (April 12, 2025):** a mini-event with two archived sets, each with problems and solutions.
  - The **"Integration Bee Qualification"** set has 27 integrals.
  - The **"Integration Bee"** set has 20 integrals, used in live rounds.
  - Time limits and bracket rules were not published **(uncertain)**.
  - Indefinite answers are given "+C". The style mixes AP-level drill with shock/trick problems (floor functions, infinite nested radicals, power towers, telescoping sums inside integrals).

### 1.4 Berkeley Math Tournament (BMT)
- **Calculus "Focus Test":** 10 short-answer questions in 60 minutes, no calculators. Archived 2020–2025, with a 3-question/15-minute live-submit **Calculus Tiebreaker**.
- **Answer-format rules (2024+):**
  - Exact answers.
  - Constants like π, e, sin 10°, ln 2 are allowed.
  - Rationals in lowest terms; exact decimals are OK.
  - Square factors must be pulled out of radicals; denominators need not be rationalized.
  - **No repeated sums or products** in answers.
  - In 2020 every answer was a positive integer, using "write as m/n, compute m+n" encodings.
- BMT has run an informal integration bee: there is a YouTube "hardest integral from the BMT integration bee" from Fall 2023 **(uncertain: no official archive found)**.
- Content: about 40% integrals. The rest is limits, series, differential equations, optimization and calculus-flavored probability.

### 1.5 HMMT February: Calculus subject test (historical)
- 10 questions, weighted [3]–[8] points, in 50 min. It ran in **about 1998–2010** and was then **eliminated** (HMMT's own November-vs-February page notes this).
- Only about 2–3 of the 10 questions are pure integrals, but they include very hard ones: ∫₀^∞ e^{-x} sin x / x and ∫₀¹ ln x ln(1−x).
- HMMT has no current calculus or integration round.

### 1.6 CMIMC (Carnegie Mellon)
- The CMIMC FAQ lists **integration bees among past "mini-events"** (with Tetris, Estimathon and similar). No problem archive or rules were found **(uncertain)**.
- CMU-Qatar runs a separate bee that mixes university and HS students.

### 1.7 Other events
- **PUMaC (Princeton):** no calculus round. Its subjects are Algebra, Combinatorics, Geometry and Number Theory. No integration bee found.
- **Rice RMT:** historically had a Calculus subject test and collaborated with SMT on its format. No current online archive of RMT calculus tests was found **(uncertain)**.
- **JHMT (Johns Hopkins):** an individual **Calculus round of 10 integer-answer questions in 60 min** (2019–2021 PDFs). The archive site `math.jhu.edu/~mathclub` now returns HTML instead of PDFs, so it could not be downloaded.
- **University-hosted HS bees.** These are typically live, whiteboard-based and single-elimination:
  - **Pitt HS Integration Bee** (16th annual in 2024): 2 min for the first contestant on an integral, then 1 min for the next and 30 s for the third. A miss eliminates you, followed by lightning rounds where the first correct answer wins.
  - **Scranton HS bee:** a definite-integral round, then an indefinite final at about **2–3 min per integral** on a whiteboard. It is explicitly pitched as AP prep.
  - **West Chester Univ.** (HS division).
  - **WVU:** HS students are eligible, with a written qualifier and then a blackboard bracket.
  - **Fresno State Central Valley bee:** local HS students.
- **TJHSST / Texas / India:** no dedicated HS integration bee with archives was found. Indian JEE Advanced definite-integration problems are the closest analogue in style: heavy King's rule, periodicity, floor/fractional parts, Leibniz rule and Wallis. They are not a bee **(general knowledge, not sourced here)**.

### 1.8 Format summary

| Event | Mode | # problems | Time | Response | Answer form |
|---|---|---|---|---|---|
| FAMAT SD Bee qualifier | written | 20 | 30 min | free | exact, +C |
| FAMAT SD Bee live | whiteboard bracket | ~45–50 per deck | 90 s (finals 180 s) | free | exact, +C mandatory |
| SMT Bee (2025) | qual + live | 27 + 20 | n/a | free | exact, +C |
| Pitt HS Bee | live, cascading | n/a | 2 min / 1 min / 30 s | free | exact |
| Scranton HS Bee | live | n/a | ~2–3 min | free | exact |
| FAMAT Mu tests | written | 30 | 60 min | MC + NOTA | choices |
| MAΘ Nat'l Mu Integration | written | 30 | 60 min (likely) | MC + NOTA / DNE | choices |
| SMT Calculus | written | 10 | 50 min | free | simplest exact |
| BMT Calculus | written | 10 (+3 TB in 15 min) | 60 min | free | exact; no Σ/Π in answers |
| HMMT Calc (≤2010) | written | 10 | 50 min | free | exact |

---

## 2. Assumed syllabus

**Always assumed (AP Calc AB/BC):**
- u-substitution, including "spot the derivative" and composite-chain recognition.
- Integration by parts, including tabular and cyclic IBP for e^{ax}cos bx.
- Partial fractions with linear and irreducible quadratic factors.
- Trig powers and identities.
- Trig substitution (taught in BC-adjacent courses, and universally expected at bees).
- Improper integrals.
- FTC / Leibniz for variable limits.
- Areas, volumes, average value.
- Basic series manipulation.

**Expected at HS bees and the harder written tests. Beyond AP, but the culture treats these as standard:**
- **King's rule** (x → a+b−x), including "double King" (SMT 2025 Q22). Also odd/even symmetry and periodicity.
- **Pairing tricks:** f(x)+f(−x) for 1/(1+e^{g(x)}) with g odd; x → 1/x; and self-maps u → c/u (MAΘ 2025 Q20).
- **Reverse product/quotient rule:** "the integrand is (F)′". Examples: e^x(f+f′), x^x-type, (cos x)^x(…), d/dx[tan⁻¹x / x³].
- **Weierstrass t = tan(x/2)** and the standard result ∫₀^{2π} dx/(a+b cos x) = 2π/√(a²−b²).
- **Floor and fractional-part integrals** that become series: telescoping, ζ(2), Leibniz π/4.
- **Infinite nested radicals, continued fractions and power towers** inside integrals. Solve the fixed-point equation, then use the inverse-function area trick (∫f + ∫f⁻¹ = bF(b) − aF(a)).
- **Limits of integrals:** n∫tanⁿ, (sinⁿ+cosⁿ)^{1/n} → max, Riemann sums.
- **Disguised Beta integrals** with integer parameters: binomial(22,2)·∫x²(1−x)^{20} = 1/23.
- **"Known" integrals quoted as facts:** Gaussian √π, Dirichlet ∫sin x/x = π/2, ∫₀^{π/2} ln sin = −(π/2)ln 2, ∫₀^∞ 1/(1+x⁴) = π/(2√2), ∫₀^∞ dx/((1+x²)(1+x^a)) = π/4.
- **Feynman / differentiation under the integral:**
  - Used in official BMT solutions (BMT 2020 #10 ∫x/tan x is solved "using the Feynman trick").
  - FAMAT 2021: ∫₀¹(x^{2020}−1)/ln x and ∫₀^∞ e^{-x} sin x / x.
  - **Expected at the hardest tier only**, and always with an elementary alternative (substitution plus a known integral).

**Occasionally appearing, usually with a hint (top of HS range):**
- ζ(2), ζ(3) values given as hints (FAMAT 2021 Q20).
- Γ reflection formula given (MAΘ 2025 Q16–17).
- Dirichlet β(3) = π³/32 given (MAΘ 2025 Q24).
- ∫₀¹ ln x ln(1−x) (HMMT 2008, needing Σ1/n² = π²/6).
- ∫₀^∞ e^{-x²}cos 5x.

**Never needed / effectively absent at HS level:**
- Contour integration and residues. No HS source required them, though some answers *could* be obtained that way.
- Polylogs beyond the dilogarithm at 1 or −1.
- Elliptic integrals.
- Non-elementary closed forms such as Si, erf or Li₂(x) for general x.
- Catalan's constant as an answer.
- Multivariable or polar-coordinates Gaussian derivations. √π is quoted, not derived.

**Rule of thumb for the generator:**
- An HS problem should be solvable by an AP-BC student plus at most **one** "trick from the bee culture" list.
- If a special-function fact is needed, it must be standard (ζ(2), Gaussian, Dirichlet) or supplied in a hint.

---

## 3. Difficulty tiers

Times are estimates for a strong HS bee contestant (top-10 FAMAT Mu or SMT/BMT calculus finisher) working by hand on a whiteboard.

| Tier | HS-bee label | Typical content | Est. time | Rough college-bee equivalent |
|---|---|---|---|---|
| 1 | warm-up | Power rule; ∫₀¹2023x^{118}; ∫_{4306}^{4316}x dx; odd function on a symmetric interval | 5–20 s | MIT qualifier Q1–3 |
| 2 | easy | One u-sub, simple trig power (sec⁴), definite IBP (x²sin x) | 20–45 s | MIT qualifier easy |
| 3 | medium-easy | Partial fractions, Weierstrass with nice limits, cyclic IBP, basic King's rule (π/4 answers) | 45–90 s | MIT qualifier middle |
| 4 | medium | Reverse product rule, telescoping inside the integral, floor-function sums, ∫₀^∞1/(1+x⁴), ∫₀^π x sin x/(1+sin x) | 60–120 s | MIT qualifier hard / regular-season early rounds |
| 5 | hard (HS final) | Double King, nested radical with the inverse-function trick, ∫ln(1+x²), (x²−1)/ln x via Feynman, n∫tanⁿ limits | 1.5–3 min | MIT regular season mid |
| 6 | HS ceiling | ∫₀^π ln(a+b cos x), ∫₀¹ ln x ln(1−x), ln Γ with a hint, ∫ln²tan with a series hint, floor nested inside floor (SMT Q26) | 3–6 min | MIT quarterfinal level |

**Contrast with college bees (MIT, Caltech, UCLA and similar):**
- College finals sit at roughly tiers 6–9 at 4–5 minutes each. They freely use:
  - Feynman with nontrivial parameters, and series-interchange with ζ(3).
  - Gamma/Beta with non-integer arguments, and Fourier/Frullani.
  - Answers involving Catalan's G or ln Γ(1/4).
  - Multiple substitutions chained under time pressure.
- HS bees put far more weight on tiers 1–4. Each FAMAT live deck is about 50% tier ≤ 3.
- HS bees rely on **recognition tricks rather than heavy machinery**.
- HS answers are almost always "nice": π/4, ln 2, 1/23, e^e − e.

---

## 4. Technique frequency estimates

These are hand-tallied over about 150 HS problems: FAMAT bee 2021–2023, SMT bee 2025, MAΘ Nat'l Integration 2023/2025, and the integral items in BMT, SMT and HMMT calculus. Problems with several techniques were counted under all of them, so the column sums to more than 100%. Treat the numbers as ±5 percentage points.

| Technique | Share of problems | Notes |
|---|---|---|
| u-substitution, algebraic simplification first | ~35% | Often after rewriting (x^{-2}−1 = (1−x²)/x²; √(s⁴+4c²) = 1+c²) |
| Trig identities and trig powers | ~15% | sin3x/sin x; sin⁴+cos⁴; sec⁶; Dirichlet kernel |
| Symmetry: odd/even, King's, x→1/x, pairing | ~15% | **The signature bee trick.** Appears in nearly every set |
| Integration by parts (incl. tabular, cyclic) | ~10% | x²sin x, e^{-3x}cos 4x, x tan²x |
| Reverse product/quotient rule (spot F′) | ~7% | e^x(ln x + …), (cos x)^x(…), tan⁻¹x/x³ |
| Floor / fractional part / piecewise | ~7% | Usually reduces to telescoping or ζ(2) or π/4 |
| Partial fractions | ~6% | Often with a cubic/quartic that factors nicely |
| Known definite integrals (Gaussian, Dirichlet, ln sin, Euler) | ~6% | Quoted as facts |
| Series inside or outside the integral (Taylor, telescoping, geometric) | ~6% | e.g. exponent e−2 from nested radicals |
| Trig substitution / Weierstrass | ~5% | ∫dx/(2+cos x), ∫₁^∞1/(x²√(x²−1)) |
| Limits with integrals / Riemann sums / dominated limits | ~4% | n∫tanⁿ, (sinⁿ+cosⁿ)^{1/n} |
| Feynman / parameter differentiation | ~3% | (x^a−1)/ln x; e^{-x}sin x/x |
| Inverse-function area trick | ~2% | Nested radicals, BMT 2021 #7 |
| Beta/Gamma (disguised or hinted) | ~2% | Integer Beta; Γ only with hints (MAΘ) |
| "Gotcha" / shock (divergent, wrong variable, zero by symmetry) | ~4% | See §5 |

---

## 5. Flavor and style

### Written qualifiers and tests (FAMAT bee qualifier, SMT qualification, MAΘ, BMT, SMT)
- About 60–90 s per problem. They are **monotone-increasing** in difficulty, often ordered exactly by expected solve rate (the FAMAT standards encode this explicitly).
- Many **indefinite** integrals at the easy end.
- Definite integrals with **"nice" endpoints** chosen to make symmetry work (0..π/2, 0..π, −a..a, 1/a..a, 0..∞).
- **MC tests** (FAMAT/MAΘ) use NOTA as a weapon. The printed choices are often *near-misses*: π/4 vs π/8, missing factors of 2, the right magnitude with the wrong sign.
  - The correct answer is frequently E when the integral **diverges** (MAΘ 2025 Q15), or when the true value differs from every choice by a factor (MAΘ 2025 Q22 and Q28).
- **Short-answer tests** (BMT/SMT) bury the integral inside a word problem or an "m+n" encoding. They mix integrals with series and limits.
- Year numbers are pervasive in the integrand and answer: 2020, 2021, 2022, 2023, 2025.

### Live rounds (FAMAT finals, SMT bee, Pitt, Scranton)
- **Faster, punchier, more recognition-based.** A good live integral has a 5-second "aha", then 30–60 s of clean algebra.
- Ideal answers are short, so the host can verify yes/no instantly.
- Integrals are shown one at a time on a slide (FAMAT used Beamer).
- Decks **alternate easy and hard**: ∫₀¹2023x^{118} sits next to ∫ln Γ-level items. Indefinite answers must include +C.
- Finals get longer time (180 s) and harder items, but still elementary at heart.
- Recurring live tropes:
  - **Year-themed:** ∫₀¹ 2023x^{118} dx = 17 (2023 = 7·17², and 119 = 7·17); ∫₀^{2022}{x}dx = 1011; ∫_{1/2022}^{2022} arctan x/x dx = (π/2)ln 2022; ∫(csc²x − 2022)/cos^{2022}x dx.
  - **"Looks scary, collapses":** ∫₂⁴(x²−1)/(x^{-2}−1) dx = −56/3; ∫√(sin⁴x+4cos²x) − √(cos⁴x+4sin²x) dx = ½sin 2x.
  - **Symmetry kills it:** ∫₀² binom(x,3) dx = 0; ∫_{−π}^{π} x⁶cos(…)/(…odd…) = 0; ∫_{−5}^{5} x⁵ sec x dx = 0.
  - **Gotchas:** ∫₀¹ sin(x³) **dn** = sin(x³) (wrong differential, FAMAT 2023 qualifier); integrals that **diverge** (MAΘ 2025 Q15); ∫₀^π dx/(tan x + 1) (FAMAT 2021, which has a non-integrable singularity at 3π/4; the intended answer is probably π/2 as a principal value **(uncertain)**).
  - **Infinite objects:** nested radicals √(x∛(x∜(x…)))) → x^{e−2}; continued fractions; power towers; Σ inside ∫ that telescopes.

### Shock-factor examples suited to HS (all appear in §6)
- ∫₀¹ x^{e−2} dx hidden as an infinite nested radical, giving 1/(e−1).
- ∫₀^∞ ln x/(1+x²) dx = 0.
- ∫₁^∞ ⌊2/{x}⌋^{−⌊x⌋} dx = 1/2.
- ∫₀² binom(x,3) dx = 0.
- ∫₀^φ e^{x−1/x}(x+1)² dx = φ²e (the golden ratio makes x − 1/x = 1).
- ∫_{−∞}^{∞}(−2x⁸+x⁵)e^{−x⁶+x³+7} dx = −e^{29/4}√π/3.

---

## 6. Representative problem bank (56 problems)

**Field key:**
- **Src:** source, year and round.
- **Ans:** answer.
- **Tech:** technique(s).
- **D:** difficulty on a 1–10 scale (HS-relative; 10 = hardest HS final).
- **T:** estimated solve time for a strong HS student.
- **Key:** the one-line idea.
- **Ver:** num-verified = mpmath quad at 30 digits; sym-verified = sympy derivative check; "logic" = checked by hand.

Problems are transcribed from the PDFs. Where pdftotext lost symbols, the reading was reconstructed and then confirmed numerically against the official answer.

### Warm-up and easy (D 1–3)

1. $\displaystyle\int_0^1 2023x^{118}\,dx$
   - Src: FAMAT SD Bee Finals 2023 #1. Ans: $17$. Tech: power rule. D1, T 10 s. Ver: logic.
   - Key: 2023/119 = 17.
2. $\displaystyle\int_{4306}^{4316} x\,dx$
   - Src: FAMAT SD Bee Finals 2023 #36. Ans: $43110$. Tech: power rule / midpoint. D1, T 15 s. Ver: logic.
   - Key: width 10 × midpoint 4311.
3. $\displaystyle\int_{-5}^{5} x^5\sec x\,dx$
   - Src: SMT Bee Qual 2025 #3. Ans: $0$. Tech: odd symmetry. D1, T 5 s. Ver: logic.
   - Key: odd integrand on a symmetric interval. Note sec has poles at ±π/2 and ±3π/2 inside [−5,5], so strictly the integral diverges; the official answer is 0 **(flag: generator should avoid this flaw)**.
4. $\displaystyle\int_0^2 \binom{x}{3}\,dx$
   - Src: FAMAT SD Bee Finals 2023 #45. Ans: $0$. Tech: symmetry. D2, T 20 s. Ver: num-verified.
   - Key: x(x−1)(x−2)/6 is odd about x = 1.
5. $\displaystyle\int_2^4 \frac{x^2-1}{x^{-2}-1}\,dx$
   - Src: FAMAT SD Bee Finals 2022. Ans: $-\tfrac{56}{3}$. Tech: algebra. D2, T 20 s. Ver: logic.
   - Key: the integrand simplifies to −x².
6. $\displaystyle\int_0^{2022}\{x\}\,dx$
   - Src: FAMAT SD Bee Finals 2022. Ans: $1011$. Tech: periodicity. D1, T 10 s. Ver: logic.
   - Key: 2022 copies of ∫₀¹t dt.
7. $\displaystyle\int_{-2}^{2}\big|\lfloor x\rfloor-2\big|\,dx$
   - Src: FAMAT SD Bee Finals 2023 #19. Ans: $10$. Tech: piecewise. D2, T 20 s. Ver: num-verified.
   - Key: 4+3+2+1.
8. $\displaystyle\int \sec^4 x\,dx$
   - Src: SMT Bee Qual 2025 #2. Ans: $\tan x+\tfrac13\tan^3x+C$. Tech: u = tan x. D2, T 20 s. Ver: logic.
   - Key: sec² = 1 + tan².
9. $\displaystyle\int_{\pi/2}^{3\pi/2}\frac{\sin 3x}{\sin x}\,dx$
   - Src: SMT Bee Qual 2025 #4. Ans: $\pi$. Tech: trig identity. D2, T 30 s. Ver: num-verified.
   - Key: sin3x/sin x = 1 + 2cos 2x.
10. $\displaystyle\int_0^4\big[(x-2)^5+(x-2)^6+(x-2)^7\big]dx$
    - Src: BMT 2023 Calc #2. Ans: $\tfrac{256}{7}$. Tech: shift + odd symmetry. D2, T 30 s. Ver: logic.
    - Key: the odd powers vanish; 2·2⁷/7.
11. $\displaystyle\int_{-1}^{1}\frac{1+\cos x}{1+3^x}\,dx$
    - Src: SMT 2023 Calc #6. Ans: $1+\sin 1$. Tech: f(x)+f(−x) pairing. D3, T 45 s. Ver: num-verified.
    - Key: 1/(1+3^x) + 1/(1+3^{−x}) = 1.
12. $\displaystyle\int_0^1 e^{x+e^x+e^{e^x}}\,dx$
    - Src: BMT 2022 Calc #3; MAΘ Nat'l 2025 #5 is the simpler ∫₀¹e^{x+e^x} = e^e − e. Ans: $e^{e^e}-e^e$. Tech: chain-rule recognition. D2, T 30 s. Ver: num-verified.
    - Key: the integrand is d/dx e^{e^{e^x}}.
13. $\displaystyle\int_0^1 \binom{22}{2}x^2(1-x)^{20}\,dx$
    - Src: FAMAT SD Bee Finals 2022. Ans: $\tfrac{1}{23}$. Tech: Beta / probability. D3, T 45 s. Ver: num-verified.
    - Key: $\binom{n}{k}\int x^k(1-x)^{n-k}=1/(n+1)$.
14. $\displaystyle\int_0^{\pi/2}\frac{\sin^3 x}{\sin^3x+\cos^3x}\,dx$
    - Src: FAMAT SD Bee Finals 2022. Ans: $\tfrac{\pi}{4}$. Tech: King's rule. D2, T 20 s. Ver: logic.
    - Key: add to the x → π/2 − x copy.
15. $\displaystyle\int_1^e \frac{3\ln^2x-4\ln^3x}{x^5}\,dx$
    - Src: FAMAT SD Bee Finals 2023 #16. Ans: $e^{-4}$. Tech: reverse quotient rule. D3, T 45 s. Ver: num-verified.
    - Key: the integrand is (ln³x/x⁴)′.
16. $\displaystyle\int_0^1 \sin(\sqrt[3]{x})\,dx$
    - Src: FAMAT SD Bee Finals 2022. Ans: $6\sin1+3\cos1-6$. Tech: sub + tabular IBP. D3, T 60 s. Ver: num-verified.
    - Key: x = u³ gives 3∫u²sin u.
17. $\displaystyle\int_0^1 \sin(x^3)\,dn$
    - Src: FAMAT SD Bee Qualifier 2023 #19. Ans: $\sin(x^3)$. Tech: read carefully (gotcha). D1, T 5 s. Ver: logic.
    - Key: the integration variable is n.

### Medium (D 4–5)

18. $\displaystyle\int_0^{\pi/2}\frac{dx}{2+\cos x}$
    - Src: FAMAT SD Bee Finals 2023 #9. Ans: $\tfrac{\pi}{3\sqrt3}$. Tech: Weierstrass. D4, T 60 s. Ver: num-verified.
    - Key: t = tan(x/2) gives 2∫₀¹dt/(t²+3).
19. $\displaystyle\int_0^{2\pi}\frac{dx}{\sin^4x+\cos^4x}$
    - Src: FAMAT SD Bee Qual 2021 #2. Ans: $2\sqrt2\,\pi$. Tech: identity + tan sub. D4, T 90 s. Ver: num-verified.
    - Key: sin⁴ + cos⁴ = (3 + cos 4x)/4; use ∫dθ/(a+b cos θ).
20. $\displaystyle\int_0^{2\pi}(\sin x+\cos x)^6\,dx$
    - Src: BMT 2023 Calc #9. Ans: $5\pi$. Tech: (s+c)² = 1 + sin 2x. D4, T 60 s. Ver: num-verified.
    - Key: ∫(1+sin2x)³ keeps only 1 + 3sin²2x.
21. $\displaystyle\int_0^{\pi}\frac{\sin(21x/2)}{\sin(x/2)}\,dx$
    - Src: FAMAT SD Bee Finals 2022. Ans: $\pi$. Tech: Dirichlet kernel. D4, T 45 s. Ver: num-verified.
    - Key: 1 + 2Σ_{k=1}^{10} cos kx.
22. $\displaystyle\int_0^{\infty}\frac{\ln x}{1+x^2}\,dx$
    - Src: FAMAT SD Bee Finals 2022. Ans: $0$. Tech: x → 1/x. D3, T 20 s. Ver: logic.
    - Key: the integral equals its own negative.
23. $\displaystyle\int_{1/e}^{e}\frac{\arctan x}{x}\,dx$
    - Src: BMT 2022 Calc TB #3; FAMAT 2022 has the 1/2022..2022 version. Ans: $\tfrac{\pi}{2}$. Tech: x → 1/x pairing. D4, T 60 s. Ver: num-verified.
    - Key: arctan x + arctan(1/x) = π/2.
24. $\displaystyle\int_0^{\infty}\frac{dx}{(1+x^2)(1+x^e)}$
    - Src: FAMAT SD Bee Finals 2023 #15. Ans: $\tfrac{\pi}{4}$. Tech: x → 1/x. D4, T 45 s. Ver: num-verified.
    - Key: the classic; the exponent is irrelevant.
25. $\displaystyle\int_0^{\pi}\frac{x\sin x}{1+\sin x}\,dx$
    - Src: FAMAT SD Bee Finals 2022. Ans: $\tfrac{\pi^2}{2}-\pi$. Tech: King's + (1−sin)/cos². D5, T 2 min. Ver: num-verified.
    - Key: x → π − x replaces x by π/2.
26. $\displaystyle\int_0^{\pi/2}\frac{\sin^2x}{\sin x+\cos x}\,dx$
    - Src: FAMAT SD Bee Finals 2023 #14. Ans: $\dfrac{\ln(3+2\sqrt2)}{2\sqrt2}$. Tech: King's + harmonic addition. D5, T 2 min. Ver: num-verified.
    - Key: I = ½∫dx/(s+c) = (1/(2√2))∫csc(x+π/4) dx.
27. $\displaystyle\int_0^{\pi/2}\frac{\sin x}{(\sin x+\cos x)^5}\,dx$
    - Src: FAMAT SD Bee Finals 2022. Ans: $\tfrac13$. Tech: King's + tan sub. D5, T 2 min. Ver: num-verified.
    - Key: 2I = ∫dx/(s+c)⁴ = ∫sec²x dx/(1+tan x)⁴.
28. $\displaystyle\int_{-\pi}^{\pi}\frac{dx}{(1+e^{\cos x})(1+e^{x\cos x})}$
    - Src: SMT Bee Qual 2025 #22. Ans: $\tfrac{\pi}{2}$. Tech: double King's. D5, T 2 min. Ver: num-verified.
    - Key: x → −x kills the x·cos x factor; x → π − x kills e^{cos x}.
29. $\displaystyle\int_0^{\pi/4}\frac{dx}{\sqrt[4]{2}+\sqrt{1+\tan x}}$
    - Src: SMT Bee 2025 #20. Ans: $\dfrac{\pi}{8\sqrt[4]{2}}$. Tech: King's rule. D5, T 2 min. Ver: num-verified.
    - Key: 1 + tan(π/4 − u) = 2/(1 + tan u).
30. $\displaystyle\int_0^{\infty}\frac{4x}{1+x^4}\,dx$
    - Src: SMT Bee 2025 #2. Ans: $\pi$. Tech: u = x². D3, T 20 s. Ver: num-verified.
    - Key: 2∫du/(1+u²).
31. $\displaystyle\int_0^{\infty}\Big(2-\frac{x}{\sqrt{x^2+\pi^2}}-\frac{x}{\sqrt{x^2+e^2}}\Big)dx$
    - Src: SMT Bee 2025 #6. Ans: $e+\pi$. Tech: antiderivative + limit. D4, T 60 s. Ver: num-verified.
    - Key: [2x − √(x²+π²) − √(x²+e²)] → 0 at ∞.
32. $\displaystyle\int_1^{\infty}\Big(\ln\big(1+\tfrac1x\big)-\frac{1}{x+1}\Big)dx$
    - Src: SMT Bee 2025 #4. Ans: $1-\ln 2$. Tech: reverse product rule. D4, T 60 s. Ver: num-verified (40 digits).
    - Key: the integrand is (x ln(1+1/x))′.
33. $\displaystyle\int_0^{\phi} e^{x-1/x}(x+1)^2\,dx,\ \phi=\tfrac{1+\sqrt5}{2}$
    - Src: SMT Bee 2025 #18. Ans: $\phi^2 e$. Tech: reverse product rule. D5, T 90 s. Ver: num-verified.
    - Key: the integrand is (x²e^{x−1/x})′, and φ − 1/φ = 1.
34. $\displaystyle\int e^{17x}(\cos^3x-3\sin^2x\cos x)\,dx$
    - Src: SMT Bee 2025 #16. Ans: $\dfrac{e^{17x}(17\cos3x+3\sin3x)}{298}+C$. Tech: triple-angle + cyclic IBP. D4, T 90 s. Ver: sym-verified.
    - Key: cos³x − 3sin²x cos x = cos 3x.
35. $\displaystyle\int\Big(\frac{1}{x^5+x^3}-\frac{3\tan^{-1}x}{x^4}\Big)dx$
    - Src: SMT Bee 2025 #19. Ans: $\dfrac{\tan^{-1}x}{x^3}+C$. Tech: reverse quotient rule. D5, T 90 s. Ver: sym-verified.
    - Key: differentiate the guess tan⁻¹x/x³.
36. $\displaystyle\int (\cos x)^x\big(x\ln\cos x-x^2\tan x+1\big)\,dx$
    - Src: SMT Bee Qual 2025 #20. Ans: $x(\cos x)^x+C$. Tech: reverse product rule. D5, T 90 s. Ver: sym-verified.
    - Key: ((cos x)^x)′ = (cos x)^x(ln cos x − x tan x).
37. $\displaystyle\int\Big(\sqrt{\sin^4x+4\cos^2x}-\sqrt{\cos^4x+4\sin^2x}\Big)dx$
    - Src: SMT Bee Qual 2025 #21. Ans: $\tfrac12\sin 2x+C$. Tech: perfect squares. D4, T 60 s. Ver: sym-verified.
    - Key: sin⁴ + 4cos² = (1+cos²)².
38. $\displaystyle\int\frac{\csc^2x-2022}{\cos^{2022}x}\,dx$
    - Src: FAMAT SD Bee Finals 2022. Ans: $-\dfrac{\cot x}{\cos^{2022}x}+C$. Tech: reverse product rule. D5, T 90 s. Ver: sym-verified.
    - Key: (−cot x · sec^{2022}x)′.
39. $\displaystyle\int_0^1\sqrt{x\sqrt[3]{x\sqrt[4]{x\sqrt[5]{x\cdots}}}}\,dx$
    - Src: SMT Bee Qual 2025 #10. Ans: $\dfrac{1}{e-1}$. Tech: series in the exponent. D5, T 90 s. Ver: num-verified.
    - Key: the exponent is 1/2! + 1/3! + ⋯ = e − 2.
40. $\displaystyle\int_0^{3/2}\sqrt{1+x\sqrt{1+x\sqrt{1+\cdots}}}\,dx$
    - Src: SMT Bee 2025 #10. Ans: $\tfrac32+\ln 2$. Tech: fixed point + inverse-function area. D6, T 2.5 min. Ver: num-verified.
    - Key: y² = 1 + xy, so x = y − 1/y with y going from 1 to 2.
41. $\displaystyle\int_0^{3/2}\cfrac{1}{x+\cfrac{1}{x+\cdots}}\,dx$
    - Src: SMT Bee 2025 #11. Ans: $\tfrac38+\ln 2$. Tech: fixed point + ∫√(x²+4). D6, T 2.5 min. Ver: num-verified (the printed answer is garbled in the PDF; this is the computed value).
    - Key: u = (√(x²+4) − x)/2.
42. $\displaystyle\int_0^{\pi/4}\sum_{n=2}^{\infty}\Big(\frac{1}{\sqrt{n-\sec^2x}}-\frac{1}{\sqrt{n-\tan^2x}}\Big)dx$
    - Src: SMT Bee 2025 #14. Ans: $\dfrac{\pi}{2\sqrt2}$. Tech: telescoping + tan sub. D6, T 3 min. Ver: num-verified (reduced integral).
    - Key: sec² = 1 + tan², so the sum telescopes to 1/√(1 − tan²x).
43. $\displaystyle\int_0^{\infty}\frac{\lfloor x\rfloor}{(x+1)^3}\,dx$
    - Src: SMT Bee Qual 2025 #16. Ans: $\tfrac{\pi^2}{12}-\tfrac12$. Tech: floor → series. D5, T 2 min. Ver: num-verified.
    - Key: Σn/2·(1/(n+1)² − 1/(n+2)²) telescopes to ζ(2)-type terms.
44. $\displaystyle\int_0^{\infty}\frac{(-1)^{\lfloor x\rfloor}}{\lceil x\rceil^2-\lfloor x\rfloor^2}\,dx$
    - Src: BMT 2025 Calc #5. Ans: $\tfrac{\pi}{4}$. Tech: floor → Leibniz series. D4, T 60 s. Ver: num-verified.
    - Key: on (n, n+1) the denominator is 2n+1.
45. $\displaystyle\int_0^{\infty}\frac{\{x\}^{\lfloor x\rfloor}}{\lceil x\rceil}\,dx$
    - Src: FAMAT SD Bee Finals 2022. Ans: $\tfrac{\pi^2}{6}$. Tech: floor → Basel. D5, T 90 s. Ver: num-verified.
    - Key: each unit interval gives 1/(n+1)².

### Hard / HS ceiling (D 6–9)

46. $\displaystyle\int_1^{\infty}\Big\lfloor \tfrac{2}{\{x\}}\Big\rfloor^{-\lfloor x\rfloor}dx$
    - Src: SMT Bee Qual 2025 #26. Ans: $\tfrac12$. Tech: floor + geometric + telescoping. D8, T 4 min. Ver: num-verified.
    - Key: Σ_n k^{−n} = 1/(k−1), then Σ 2/((k−1)k(k+1)) = 1/2. (pdftotext renders the integrand ambiguously; this reading reproduces the official answer.)
47. $\displaystyle\int_{-\infty}^{\infty}(-2x^8+x^5)\,e^{-x^6+x^3+7}\,dx$
    - Src: SMT Bee Qual 2025 #15. Ans: $-\dfrac{e^{29/4}\sqrt\pi}{3}$. Tech: IBP + complete the square + Gaussian. D7, T 3 min. Ver: num-verified.
    - Key: −2x⁸+x⁵ = x³(−2x⁵+x²) splits as x³·(derivative of the exponent)/3; after IBP, u = x³ leaves e^{−u²+u+7}.
48. $\displaystyle\int_0^1\frac{x^{2020}-1}{\ln x}\,dx$
    - Src: FAMAT SD Bee Qual 2021 #19. Ans: $\ln 2021$. Tech: Feynman. D5, T 90 s. Ver: num-verified.
    - Key: I′(a) = 1/(a+1).
49. $\displaystyle\int_0^{\infty}\frac{e^{-x}\sin x}{x}\,dx$
    - Src: HMMT Feb 2007 Calc #10. Ans: $\tfrac{\pi}{4}$. Tech: Feynman or ∫₀^∞e^{−tx}dt. D7, T 3 min. Ver: num-verified.
    - Key: I(a) = arctan(1/a).
50. $\displaystyle\int_0^1\ln x\,\ln(1-x)\,dx$
    - Src: HMMT Feb 2008 Calc #10. Ans: $2-\tfrac{\pi^2}{6}$. Tech: series + IBP. D8, T 4 min. Ver: num-verified.
    - Key: ln(1−x) = −Σxⁿ/n, ∫xⁿln x = −1/(n+1)², Σ1/(n(n+1)²).
51. $\displaystyle\int_0^{\pi/2}\cot x\,\ln(\cos x)\,dx$
    - Src: BMT 2022 Calc #9. Ans: $-\tfrac{\pi^2}{24}$. Tech: sub u = cos²x, then ∫ln u/(1−u). D7, T 3 min. Ver: num-verified.
    - Key: reduces to −¼·ζ(2).
52. $\displaystyle\int_0^{\pi/2}\frac{x}{\tan x}\,dx$
    - Src: BMT 2020 Calc #10. Ans: $\tfrac{\pi}{2}\ln 2$. Tech: IBP → −∫ln sin x (official solution uses Feynman). D6, T 2 min. Ver: num-verified.
    - Key: the known ∫₀^{π/2}ln sin x.
53. $\displaystyle\int_0^{\pi/2}\ln(\sin^4x+\cos^4x)\,dx$
    - Src: BMT 2025 Calc #10. Ans: $\tfrac{\pi}{2}\ln\!\dfrac{3+2\sqrt2}{8}$. Tech: identity + ∫ln(a+b cos θ). D8, T 4 min. Ver: num-verified.
    - Key: sin⁴ + cos⁴ = (3 + cos 4x)/4, and (1/π)∫₀^π ln(a+b cos θ) dθ = ln((a+√(a²−b²))/2).
54. $\displaystyle\int_0^{\infty}\frac{\sin x}{x^2}\sum_{n=1}^{\infty}\frac{\sin nx}{n!}\,dx$
    - Src: BMT 2023 Calc #10. Ans: $\tfrac{\pi}{2}(e-1)$. Tech: ∫sin ax sin bx/x² = π·min(a,b)/2. D8, T 4 min. Ver: num-verified (n = 2 term).
    - Key: each term contributes π/(2·n!).
55. $\displaystyle\int_0^{\ln 2}\arctan(1+e^x)\,dx$
    - Src: MAΘ Nat'l 2025 Mu Integration #20. Ans: $\tfrac{3\pi\ln 2}{8}$. Tech: self-map u → 2/u. D7, T 3 min. Ver: num-verified (30 digits).
    - Key: with u = e^x ∈ [1,2], arctan(1+u) + arctan(1+2/u) = 3π/4 and du/u is invariant.
56. $\displaystyle\int_0^1\ln\Gamma(x)\,dx$, given $\Gamma(x)\Gamma(1-x)=\pi\csc\pi x$
    - Src: MAΘ Nat'l 2025 Mu Integration #16. Ans: $\tfrac12\ln(2\pi)$. Tech: King's + ∫ln sin. D7, T 2.5 min. Ver: num-verified.
    - Key: 2I = ∫ln(π/sin πx) = ln π + ln 2.

### Bonus items (verified; usable as additional seeds)

- MAΘ 2025 #17: $\int_0^1\frac{dx}{\Gamma(x)^2+\Gamma(x)\Gamma(1-x)}=\frac{1}{\pi^2}$. Key: f(x)+f(1−x) = 1/(Γ(x)Γ(1−x)) = sin(πx)/π. Num-verified. D7.
- MAΘ 2025 #19: $\int_3^7\frac{\ln(x+2)}{\ln(24+10x-x^2)}dx=2$. Key: 24+10x−x² = (x+2)(12−x), then King's rule. Num-verified. D4.
- MAΘ 2025 #24: $\int_0^{\pi/2}\ln^2(\tan x)\,dx=\frac{\pi^3}{8}$, with the hint Σ(−1)ⁿ/(2n+1)³ = π³/32. Num-verified. D8.
- MAΘ 2025 #26: $\int_0^1\frac{x\ln(1+x)}{1+x^2}dx=\frac{12\ln^2 2+\pi^2}{96}$, so a+b+c+d = 111. Num-verified. D8.
- MAΘ 2025 #18: $\int_1^9\big(\sqrt[3]{x-\sqrt{x^2-1}}+\sqrt[3]{x+\sqrt{x^2-1}}\big)dx=\frac{165}{8}$. Key: the sum s satisfies s³ − 3s = 2x; substitute in s. Num-verified. D6.
- FAMAT 2021 Qual #20: $\int_1^\infty\frac{x-\lfloor x\rfloor}{x^4}dx=\frac12-\frac{\zeta(3)}{3}$ (ζ hint given). Num-verified. D7.
- FAMAT 2021 Qual #7: $\int_0^\pi\ln(21+20\cos x)\,dx=\pi\ln\frac{21+\sqrt{41}}{2}$. Num-verified for this reading; the original constants are possibly garbled **(uncertain)**. D7.
- FAMAT 2023 #42: $\int_0^1\frac{1+x^2+x^4+x^8}{1+x^4}dx=\frac15+\frac{\pi\sqrt2}{4}$. Key: split off x⁴, then ∫₀¹(1+x²)/(1+x⁴) = π/(2√2). Logic. D5.
- HMMT 2008 #8: $T=\int_0^{\ln 2}\frac{2e^{3x}+e^{2x}-1}{e^{3x}+e^{2x}-e^x+1}dx$ gives $e^T=\frac{11}{4}$. Key: divide by eˣ, and the numerator becomes the derivative of the denominator. Num-verified. D5.
- SMT 2022 Calc #4: $\int_{\pi^2/4}^{4\pi^2}\sin\sqrt x\,dx=-4\pi-2$. Num-verified. D3.
- SMT 2025 Calc #2: $\int_0^\pi f'g'$ with $f=e^{\cos^2x}$ and $g=e^{\sin^2x}$ equals $-\frac{\pi e}{2}$. Num-verified. D4.
- MAΘ 2023 #3 / #7 / #18: $\int_0^1x\sqrt{1-x^4}=\frac{\pi}{8}$; $\int_0^1\frac{x^6}{\sqrt{1-x^2}}=\frac{5\pi}{32}$ (official answer NOTA); $\int_0^\infty\frac{dx}{x^6+x^4+x^2+1}=\frac{\pi}{4}$. All num-verified. D2–4.

### Errata found while verifying (warn the generator about these failure modes)

- **FAMAT SD Bee Finals 2023 #38:** the slide shows $\int_{-1}^{0}\frac{\ln(1-x)}{x}dx$ with official answer π²/12. The true value is **−π²/12** (num-verified; the integrand is negative on (−1, 0)). This is a sign error.
- **SMT Bee Qual 2025 #13:** printed as $\int_0^\infty xe^{x}\sin x\,dx$ (divergent) with answer 1/2. It was almost certainly meant to be $xe^{-x}\sin x$.
- **SMT Bee Qual 2025 #3:** $\int_{-5}^5 x^5\sec x$ is "0 by symmetry", but sec x has non-integrable poles in [−5, 5].
- **FAMAT 2021 Qual #16:** $\int_0^\pi\frac{dx}{\tan x+1}$ has a non-integrable singularity at 3π/4.
- **Lesson:** a generator should run the same numeric checks used here (quad, pole scan, sign check) before emitting a problem.

---

## 7. Sources

**FAMAT / Mu Alpha Theta**
- FAMAT Student Delegates, Results & Resources (bee archives): https://www.famatdelegates.org/results-and-resources/
  - 2021 Bee Qualifier: https://www.famatdelegates.org/wp-content/uploads/2022/08/2021-Integration-Bee-Qualifier.pdf
  - 2021 Bee Finals: https://www.famatdelegates.org/wp-content/uploads/2022/08/2021-Integration-Bee-Finals.pdf
  - 2022 Bee Finals (contains the rules): https://www.famatdelegates.org/wp-content/uploads/2022/08/2022-Integration-Bee-Finals.pdf
  - 2023 Bee Qualifier: https://www.famatdelegates.org/wp-content/uploads/2024/04/Student_Delegates_2023_Qualifier.pdf
  - 2023 Bee Finals: https://www.famatdelegates.org/wp-content/uploads/2024/04/Student_Delegates_Finals_2023-1.pdf
- FAMAT Calculus Test Standards: https://famat.org/downloads/Calculus%20Test%20Standards.pdf
- FAMAT Sponsors' Guide 2026–27 (scoring, topic-test list, ciphering rules): https://famat.org/downloads/Sponsors'%20Guide%202026-2027.pdf
- FAMAT 2023 State Convention, Mu Integration results: https://famat.org/results/static/reports/Full_Mu%20Integration_Indv_State%20Convention%202023.html
- Mu Alpha Theta past tests index: https://mualphatheta.org/past_tests
  - 2025 Nat'l Mu Integration test: https://mualphatheta.org/sites/default/files/convention_past_tests/2025_Nationals_Mu_Integration.pdf
  - 2025 solutions: https://mualphatheta.org/sites/default/files/convention_past_tests/2025_Nationals_Mu_Integration_Solutions.pdf
  - 2023 Nat'l Mu Integration test: https://mualphatheta.org/sites/default/files/convention_past_tests/mu_integration.pdf
  - 2023 solutions: https://mualphatheta.org/sites/default/files/convention_past_tests/mu_integration_solutions.pdf
  - 2003 convention test list: https://mualphatheta.org/node/542299

**SMT**
- Past tests: https://www.stanfordmathtournament.org/past-tests/problems
- 2025 Integration Bee: https://www.stanfordmathtournament.org/pdfs/smt2025/integrationbee-problems.pdf and `integrationbee-solutions.pdf`
- 2025 Bee qualification: `integrationbeequalification-problems.pdf` and `-solutions.pdf` (same directory)
- Calculus tests: `https://www.stanfordmathtournament.org/pdfs/smt{YEAR}/calculus-{problems|solutions}.pdf` for 2011–14, 2018–20, 2022–25
- SMT 2026 format page: https://www.stanfordmathtournament.org/competitions/smt-2026

**BMT**
- Archives: https://berkeley.mt/archives/
- Calculus tests: `https://berkeley.mt/archives/bmt-{YEAR}/calculus-{problems|solutions|tiebreaker-problems|tiebreaker-solutions}.pdf` for 2020–2025
- Format: https://berkeley.mt/events/bmt-2025/

**HMMT**
- February 2008 archive: https://www.hmmt.org/www/archive/112
- Calculus tests: `https://hmmt-archive.s3.amazonaws.com/tournaments/{YEAR}/feb/calc/{problems|solutions}.pdf` (2005, 2007, 2008 and 2010 read)
- Calculus test elimination: https://www.hmmt.org/www/tournaments/novfeb

**Others**
- CMIMC FAQ (integration bee mini-event): https://cmimc.math.cmu.edu/about/faq
- JHMT archive (now broken): https://math.jhu.edu/~mathclub/archive.html
- Pitt HS Integration Bee rules: https://sites.pitt.edu/~rop42/IntegrationBee.html
- Scranton HS bee: https://www.scranton.edu/academics/cas/math/bee.shtml and https://news.scranton.edu/articles/2024/06/news-math0integration-bee2024.shtml
- WVU bee (HS-eligible): https://mathanddata.wvu.edu/news-and-events/other-recurring-events/integration-bee
- West Chester / Westtown: https://www.westtown.edu/?p=312909
- Fresno State Central Valley bee: https://csm.fresnostate.edu/math/activities-and-events/news-and-events/integration-bee
- MIT Integration Bee, for college contrast: https://math.mit.edu/~yyao1/integrationbee.html
