# Online Community Integration-Bee Content: AoPS "Integration Bee Kaizo" and Beyond

Research notes for building Claude Code skills that **generate** new integration-bee problems.
Scope: AoPS (Kaizo series, MIT-bee discussion threads), Math StackExchange, YouTube creators, Reddit, Brilliant.
Compiled 2026-10-11.

**Sources and access.** I read the primary Kaizo PDFs (problems and answer keys) directly from AoPS attachments. I read thread posts in a browser. I also queried the Math StackExchange API. Reddit and Brilliant could not be reached: Reddit blocks both fetch and browser access from this environment, and web search returned no Brilliant pages. Statements about those two sites therefore come from general knowledge and are marked **[unverified]**.

**Numerical verification.** "Verified" means I checked the value with `mpmath` quadrature in Python. Agreement was 1e-6 relative or better unless a looser tolerance is noted. Some items were instead derived by hand, and those are noted as such.

---

## 1. What the Integration Bee Kaizo is

### 1.1 Origin and organizer
- **Author:** AoPS user **Calcul8er**. The opening post says he has competed in integration bees since 2017 and has been writing problems seriously "over the last couple of years". He describes Kaizo I as a collection of his favourite and most evil integrals. A YouTube creator ("Silver") credits the problems to "Homo_morph", which may be another handle; that attribution is unverified.
- **Venue:** the AoPS **College Math** forum (category c7). The event is a PDF problem set posted in a thread. It has no live competition and no time limits. Participants post solutions in the thread over the following weeks, and Calcul8er later posts an answer key with answers only, no worked solutions.
- **Name:** "Kaizo" comes from *Kaizo Mario*, the Super Mario World ROM hacks designed to be brutally, deliberately unfair. The name signals "a bee set past what a live bee would allow".

| Edition | Thread | Problems posted | Answer key posted | Notes |
|---|---|---|---|---|
| Kaizo I | `artofproblemsolving.com/community/c7h3518439_integration_bee_kaizo` | 2025-03-01 | 2025-03-24 (post #49) | ~89 replies. Year motif: 2025 |
| Kaizo II ("Electric Boogaloo") | `.../c7h3636806_integration_bee_kaizo_ii` | 2025-08-26 | 2025-09-24 (post #24) | ~43 replies; user kheer257 posted a 15-page community solutions PDF |
| Kaizo III | `.../c7h3766042_integration_bee_kaizo_iii` | 2026-02-08 | 2026-05-18 (post #38) | Author: Kaizo II "was solved a lot quicker than expected", so he raised the difficulty. Year motif: 2026 |

### 1.2 Format
Each edition copies the **MIT Integration Bee round structure**:
- **Qualifying Round:** 20 problems (MIT's qualifier has 20).
- **Quarter Finals:** 15 problems.
- **Semi Finals:** 15 problems.
- **Finals:** 15 problems.
- Indefinite and definite integrals are mixed. Limits of integrals, floors and ceilings, fractional parts, products, nested radicals and continued constructions, and named special functions (Li₂, Si, Fresnel C/S, Legendre χ₂, Γ, Lambert W) all appear.
- **Answer keys** use compact closed forms. Indefinite answers omit +C. For some problems the key gives two equivalent forms (e.g. Kaizo II F11).

### 1.3 Difficulty relative to MIT
This calibration is my own judgment from working through and verifying the problems.
- **Kaizo Qualifying ≈ MIT Quarterfinal to Semifinal level.** Most problems take one clever substitution or symmetry, and a few are "spot the trap" items. Example: Kaizo III Q2 has upper limit 2026, but the geometric series converges only on [0,1), so the answer is 1/2.
- **Kaizo QF/SF ≈ MIT Finals to "harder than any MIT Final".** Typical tools: Feynman's trick, Frullani, Glasser, Dirichlet, contour-style reasoning, polylog/zeta evaluations, and floor-function sums.
- **Kaizo Finals ≈ well beyond MIT Finals.** Several need two or three nested ideas, such as an iterated-function product equal to ln 2, ∫₀^∞ Re Γ(ix) dx, or ln³ integrals involving ζ(3). Under a 4–5 minute live limit few people could do them, and that difficulty is the point of the name.
- The **year number** (2025, 2026, 2^2025, …) is used constantly as a "large parameter". This is MIT-bee culture: the parameter forces a general-n insight rather than brute computation.

### 1.4 How the thread works (community norms in action)
- Solvers post spoiler-hidden solutions labelled by problem ("QF12", "SF7"). Some users post every problem of a round in one post.
- **Calcul8er actively enforces rigor and engagement:**
  - When a solver quoted Gradshteyn–Ryzhik 4.511 for QF14, he asked them to prove it rather than "just announce the general result". **Norm: citing a table is not a solution.**
  - He corrected a contour attempt on SF8 (`cos x cos√(x²+2)/(x²+1)`). The square root has **branch cuts**, and the integrand is **unbounded on the semicircular arc**. **Norm: naive contour work gets called out.**
  - He flagged that a posted solution for SF4 "had some issues" and left the problem open.
  - On Kaizo III, he flagged a **Maths 505 YouTube video** that a solver cited for F8. That video's integral diverges because of a pole at 0, and its answer gives the wrong result when transplanted.
  - He posted a "partial-fraction-free" telescoping solution for QF12 and said the problem should probably have been placed later in the bee. **Norm: placement in the difficulty ladder matters.**
- Other users enforce rigor too. On Kaizo III SF13 (Fresnel integrals), SHARKYKESA pointed out that an integration-by-parts solution wrongly assumed the boundary term vanishes; for oscillatory components it does not. SHARKYKESA appears to be the same person MSE credits with a Cambridge bee problem; this is plausible but unconfirmed.

### 1.5 Answer-key errors I found (cautionary data for a generator)
Even a careful setter ships wrong keys. This is why a generator must verify numerically.
- **Kaizo I QF5:** the key says ∫_{−∞}^{∞} sech¹⁰⁰x dx = 2¹⁰⁰ / C(100,50). The true value is B(50, ½) = **2¹⁰⁰ / (50·C(100,50)) ≈ 0.25129**, so the key is off by a factor of 50. Sanity check with n = 1: ∫sech² = 2 = 2²/(1·C(2,1)).
- **Kaizo III F8:** the key says ∫₀^∞ Re Γ(ix) dx = π/2 − π/e. Numerically and analytically the value is **π/e − π/2 ≈ −0.41507**, so the sign is flipped. Derivation: Re Γ(ix) = Im Γ(1+ix)/x, and ∫₀^∞ sin(x ln t)/x dx = (π/2)·sgn(ln t), which gives (π/2)(e^{−1} − (1 − e^{−1})).
- **Historical, MIT 2015:** the announced answer to ∫₀^{π/4} tan²x/(1+x²) dx was 1/3. The integrand is bounded by tan²x, so the value must be at most 1 − π/4 ≈ 0.215. The true value is ≈ 0.156504, and there is no known closed form; it was almost certainly a typo. This is MSE's top "integration bee" question (68 votes).

### 1.6 Other community events and content
- **AoPS MIT-bee threads** (College Math forum): yearly "MIT Integration Bee (Final Round)" and "Semifinals/Finals" threads.
  - In the **2025 Final Round** thread, **chronondecay**, who proposed 4 of the 5 final problems, posted long design commentary. It is summarized in §4.
  - In the same thread, user Silver08 objected that a disguised floor-sum (∫₀^{10} ⌊φ^{⌊x⌋}⌋ dx = Σ⌊φⁿ⌋) "should not be acceptable in an integration bee". chronondecay answered with a slick Lucas-number solution.
- **Cambridge / UK university bees** (integration.soc.srcf.net hosts a UK techniques guide and sample solutions). MSE threads 4858632 and 5139873 discuss the Cambridge problem ∫₀^π arctan(1+cos x) dx = π·arccot√φ. The poster says the team guessed the answer with numerical reverse-engineering software, which shows inverse symbolic calculators are part of the culture. The problem relates to Cleo's integral.
- **Other bees with public sets** (outside this file's scope but referenced in community threads): CMIMC Integration Bee, UC Berkeley, Bonn (bibee.rocks), UF, UConn, Melbourne, Heidelberg (whose integration guide lists "King's rule").
- **YouTube:**
  - **Silver** (@Silver-cu5up): "I Tried Kaizo Integration Bee QUALifiers / Quarterfinals", "Integration Bee Tricks Tier List", "Integration Bee Training for Intermediates/Advanced" series (e.g. #7 "Loophole Log Trick", #10.1 "Intro to Periodicity", #17.2 "Laplace Differentiation Property"), and MIT-bee walkthroughs. chronondecay's commentary mentions a Silver video about max/min tricks.
  - **blackpenredpen:** "100 integrals (world record?)" (2019-03-01, ~6 h), a speed-run of bread-and-butter calculus integrals that is the canonical warm-up bank.
  - **Maths 505:** high-volume "insane integral" videos (polylogs, Feynman, contour). The Kaizo author flagged one for a divergent integral, so the community treats it as a source of ideas, not of answers.
  - **Papa Flammy / Flammable Maths:** a solver cited a Papa Flammy video for Σ(−1)ᵏ/(2k+1)³ = π³/32 in Kaizo III QR20.
  - **Michael Penn, Dr. Peyam, Kamaal Mirza, "MIT integration bee solutions" channels:** walkthroughs of MIT bee problems [titles not individually verified].
- **Math StackExchange:** no dedicated "integration-bee" tag was found. Questions are titled "from MIT Integration Bee 20xx …". The highest-voted include the 2015 typo, ∫₀¹(x⁷−1)/ln x, ∫₀^{2π}cos x cos 2x cos 3x, a nested-radical integral, the 2023 floor-series final (27/32), Glasser's master theorem for sech²(x+tan x), and the 2025 QF Poisson-kernel limit.
- **Reddit** (r/calculus, r/math) **[unverified, inaccessible here]:** from general knowledge, the common threads are MIT bee results, "hardest integral you've seen", and "is the integration bee useful" debates. Nothing citable was retrieved.
- **Brilliant** **[unverified]:** wiki pages on integration tricks (King's property, Feynman's trick, Frullani). These are useful as technique glossaries, not as a problem source.

---

## 2. Taxonomy of "beautiful / cursed / troll / shock" integrals

Community vocabulary, as used on AoPS, MSE and YouTube:
- **Beautiful:** a short idea leads to a surprisingly clean constant.
- **Cursed:** the integrand looks like a horror (towers, nested radicals, floors inside special functions), but one idea collapses it. Also used for integrals whose answers are hideous.
- **Troll:** a trap. The integral is trivial, zero, or not what it seems; or a hint misleads.
- **Shock:** the answer or route surprises.

Shock factor (1–5) is used in §5.

### 2.1 Looks impossible, is trivial (the strongest "shock")
| Mechanism | Example | Why it works |
|---|---|---|
| Odd symmetry kills it | ∫_{−1/3}^{1/3} cot(3 arccos x) dx = 0 (Kaizo I Q1) | arccos(−x) = π − arccos x, which makes the integrand odd |
| Pairing f(x) + f(−x) = const | ∫_{−1}^{1} dx/(e^{∛x} − 1) = −1 (Kaizo I Q6) | 1/(e^u − 1) + 1/(e^{−u} − 1) = −1 |
| King's property / a + b − x | ∫₀^{π/2} dx/(1 + tan^{√2}x) = π/4 | f(x) + f(π/2 − x) = 1 |
| Domain trap | ∫₀^{2026} dx/(1 + x + x² + ⋯) = ½ (Kaizo III Q2) | The series diverges for x ≥ 1, so the integrand is 0 there (author's convention) |
| Inverse-function pair | ∫₀¹(√(1/(4x²) + 1/x − x) − √(x⁴/4 − x + 1) − 1/(2x)) dx = −1/6 (MIT 2025 F5) | The two radicals are branches of one curve F(x,y) = 0 |
| max·min = product | MIT 2025 F4 = π | max(f,g)·min(f,g) = fg; the max and min are pure distraction |
| Integrand is secretly a derivative | ∫(ln x)^{ln x}ln(ln x)/x² dx = (ln x)^{ln x}/x (Kaizo I Q14) | Quotient-rule reverse-engineering |
| Telescoping product | lim ∫₀¹(2x² + 2x − 1)/(x+1)·[nested 1 + 1/(x^{2^k} + 1)] dx = ½ (Kaizo I F14) | The nested sum collapses to a rational function |
| Shift-Frullani | ∫_{−∞}^{∞}(e^{−e^{−e^{e−x}}} − e^{−e^{−e^{−x}}}) dx = e − 1 (Kaizo I QF11) | ∫[g(x − a) − g(x)] dx = a·(g(−∞) − g(∞)) |

### 2.2 Looks trivial, is deep
- **∫₀^{π/4} tan²x/(1+x²) dx:** looks like homework, has no known closed form (MIT 2015 typo).
- **∫₀^π arctan(1 + cos x) dx = π·arccot√φ:** the golden ratio appears from a one-line integrand (Cambridge).
- **∫₀^{π/2} ln³(sin x) dx:** an innocent power, with an answer involving ζ(3), ln³2 and π³ (Kaizo I SF14).
- **∫₀^∞ Re Γ(ix) dx = π/e − π/2:** a one-symbol integrand with a Dirichlet-integral core (Kaizo III F8, key sign error).
- **Borwein integrals:** ∫₀^∞ Π_{k=0}^{n} sinc(x/(2k+1)) dx equals π/2 for n ≤ 6 and then fails. This is the canonical "pattern breaks" shock. Not bee-usable, but community folklore.

### 2.3 Surprising closed forms (the "constant zoo")
How often each constant appears, from the Kaizo answer keys:
- **π and π² dominate.** Examples: π²/4, π²/8, π²/48, π²/54, 5π²/12 + ln²2, π³/8, π³/16, π⁴/384.
- **ζ(3)** appears often: 2ζ(3); −(π³/8)ln 2 − (π/2)ln³2 − (3π/4)ζ(3); 3ζ(3)/(4π²); 6ζ(3)² − π⁶/105.
- **Catalan's constant G:** ∫₀^{π/4} arccoth(1 + tan x·√cos 2x) dx = G (Kaizo III F12).
- **Golden ratio φ:** π²/12 − ¾ln²φ (Kaizo III F7); π·arccot√φ (Cambridge).
- **Euler–Mascheroni γ:** γ/2 (Kaizo II SF12, a Gumbel-CDF Frullani); πγ (Kaizo III SF9).
- **e mixed with π:** πe, e^{1+π/2}, (π/4)e^{−π/4}, π cos(1)/e, π√e/8, π/2 − π/e.
- **Hyperbolic and trig values at odd arguments:** (π/2)csch(π/2), ½sech(π/2), cosh(2)·arctan(e^{−2}), (π/2)sin 1, 4 sin 1.
- **Central binomials and Wallis-type values:** 2¹⁰⁰/(50·C(100,50)), C(2024,1012)π/2²⁰²⁵, 2⁴⁰⁴⁷/C(4048,2024).
- **Lambert W:** 1/(W(2025) + 1) (Kaizo II F15).
- **Integer or rational answers from big-parameter problems**, e.g. 22, 1012, 45000, 60454350, 2026²·2²⁰²⁶ + 2026. These are "troll-satisfying": the answer is clean even though the integrand is wild.

### 2.4 Troll and cursed sub-genres
- **Floor/ceiling/fractional-part "integrals" that are really sums.** Examples: ∫ min_{n} |nx − 1| dx (Kaizo I SF4); ∫₀^{10}⌊φ^{⌊x⌋}⌋ (MIT 2025). These are controversial (§4).
- **Floor of an integral:** ⌊100∫₀¹cos(2cos πx) dx⌋ = 22. The answer needs only enough precision via an alternating-series error bound, as Calcul8er explained.
- **Year-parameter towers:** sin²[2^{2¹}tan(2^{2²}tan(⋯2^{2^{2025}}tan x))]/x² over ℝ (Kaizo I F10).
- **Limit-of-integral problems:** lim_{n→∞}(∫₀^∞e^{−nx^{1/n}}dx)^{1/n} = 1/e, via Stirling: (n!/nⁿ)^{1/n}.

---

## 3. "Advanced" techniques at Kaizo level and how answers are expressed

### 3.1 Technique inventory (with a Kaizo example each)
| Technique | What triggers it | Kaizo/community example |
|---|---|---|
| Odd/even, King's rule (x → a + b − x), x → 1/x | Symmetric limits, 0..∞ with 1/x structure | I Q1, I Q6, III Q3 (∫₀^{π/2}cos(π/(1+tan x)) = 0) |
| Inverse-function area swap: ∫f + ∫f⁻¹ = bβ − aα | Two radicals or functions that invert each other | MIT 2025 F5; I Q20 ∫₀¹arctan(2^x − 1) = π/8 |
| Feynman's trick (DUTIS) | ln/arctan of a parameterizable expression | Cambridge arctan(1 + cos x) via ∫arctan(sinh a·cos²x) |
| Frullani and shift-Frullani | f(ax) − f(bx) over x; g(x − a) − g(x) | I QF11 (e − 1); II SF12 (γ/2); CMIMC 2020 (ln π) |
| Dirichlet integral and sinc products | sin(…)/x over (0,∞) or ℝ | I SF5 (2025²π/2), I F10, III F3 ((π/2)(cos 6 − cos 7)) |
| Glasser's master theorem | F(x − Σ aₖ/(x − bₖ)) | sech²(x + tan x) (MSE 4700561); I SF3-style |
| Cauchy–Schlömilch / e^{−ax² − b/x²} | x² + c/x² in an exponent | I SF3 (√π/(2e√2)·cos(√3 + π/12)), done with complex a, b |
| Ramanujan master theorem / Mellin transforms | Power series inside ∫₀^∞ x^{s−1} | Kaizo III Q11-type; Laplace/Mellin pairs [community usage; not in keys] |
| Laplace-transform swap | ∫₀^∞ f(x)/x or e^{−x}·(…)/x² | III QF10: ∫e^{−x}(cosh x − cos x)/x² = π/4 + ½ln 2 |
| Beta/Gamma functions | x^a(1 − x)^b, sin^p cos^q, sech^{2n} | I QF5 (B(50, ½)); II F4; I QF10 (2^{2/3}π/√3) |
| Polylogs and ζ values | ln(1 − x), ln x powers, Li₂ explicitly | I QF13 (2ζ(3)), II SF8, III SF10 |
| Fourier/Jacobi–Anger series, mean-value property | e^{cos x}cos(sin x), e^{cos(cos x)cosh(sin x)}… | I QF15 (πe), I F3 ((e² − 1)/2): Re of e^{e^{iz}} |
| Contour integration | Rational × cos, cosh denominators | I SF8 (π cos 1/e, branch-cut pitfall), I F6 (8 − π³/4), III F4 |
| Telescoping / partial fractions over a series | {x}/(x·C(x+4,4)), floor pieces | I QF12 = 3 ln(32/27) |
| Iterated functions / fixed points | f(f(f(x)))… | I F12 = ln 2; MIT 2026 F3 nested log (MSE 5121718) |
| Generating functions / digit expansions | ⌊bᵏx⌋ − b⌊b^{k−1}x⌋ = k-th digit | I SF11 (2025!/2025²⁰²⁵), III QF8 (Cantor-set Λ), III F9 |
| Asymptotics / dominated convergence in limits | lim ∫ (…)ⁿ | II QF14 (e^{−1/4}), III QF3 (½sech(π/2)) |

### 3.2 Answer-expression conventions (from the keys)
- **Simplest closed form, with named constants allowed:** ζ(3), G, γ, φ, W(·), C(n,k), Li₂ (only when stated in the problem). Elementary combinations come first, e.g. "3 ln(32/27)", not "ln(32768/19683)".
- Prefer **factored forms that show the structure**: (1 − 1/420⁶⁸)ζ(69), (π/4)(e² − 1), 2026²·2²⁰²⁶ + 2026.
- **Inverse trig and hyperbolic functions are fine:** arccot, sech, csch, coth, sec⁻¹, cosh⁻¹.
- Indefinite answers: +C omitted, any valid antiderivative accepted. Absolute values in logs are sometimes kept, e.g. ln|x cos x + x sin x − sin x|. Piecewise or sign factors are given where needed, e.g. sgn(x)·arctan√(x² − x⁻²).
- Multiple equivalent forms may be listed (Kaizo II F11). For grading, a generator should store a numeric value with tolerance plus one canonical form, and accept anything numerically equal.
- Floor-of-integral and limit problems have integer or rational answers.

---

## 4. What makes a GOOD bee problem vs a bad one (community norms and setter craft)

### 4.1 Positive criteria (consensus across AoPS threads, MSE, setter commentary)
1. **One key idea, short execution.** The best problems have a "click" moment, after which the work is 2–5 lines. chronondecay describes deliberately "tweaking a known fact to be just one step less obvious" (MIT 2025 F4, the max·min product).
2. **Clean, simple statement.** chronondecay strips coefficients: he makes the proposal "as simple and clean as possible", setting as many coefficients to 0 as possible. Kaizo uses minimal-looking integrands with deep answers, e.g. ∫₀^∞ Re Γ(ix) dx and ∫₀^{π/2} ln³(sin x) dx.
3. **A surprising but recognizable answer**, i.e. a recognizable constant (see §2.3). A random-looking decimal is never acceptable.
4. **The disguise is fair.** The intended route must be discoverable from the statement's structure. In chronondecay's F1, a 3-layer nested radical leaves "only one plausible way forward".
5. **Rewards insight over stamina.** Kaizo I QF12 can be done by brute partial fractions, but the author posted a telescoping solution and regretted placing it early. The implication: if brute force works, the problem belongs in an earlier round.
6. **Callbacks and humor are valued.** chronondecay built 2025 F2 as a callback to the Regular Season Q1 by inserting a floor. He asked for it to appear early in the finals so the joke would land. Year numbers (2025/2026) are another standing joke.
7. **Robust under rigor.** The thread culture punishes divergent integrals, illegitimate contour arcs, ignored branch cuts, and dropped oscillatory boundary terms. A good problem has a rigorous intended solution.

### 4.2 Negative criteria (what gets criticized)
- **Sum-in-disguise floor problems with no slick route.** Silver08 on MIT 2025 F3 said this should not be acceptable in a bee. The rebuttal showed a slick route exists (Lucas numbers L_n = φⁿ + φ̄ⁿ), and the community accepted the problem once that was clear. **Rule: a floor or sum problem needs a structural shortcut, not term-by-term bashing.**
- **Tedium:** long partial fractions, high-degree polynomial division, or repeated integration by parts with no idea.
- **CAS-only results:** "announcing" a Gradshteyn–Ryzhik formula is frowned upon, and problems whose only route is a table lookup are weak.
- **Ambiguous answer forms:** answers whose branch, sign or constant depends on convention, such as arctan branches or log-of-absolute-value domains. Kaizo II F11 needed two listed forms, and the sign error on Kaizo III F8 shows how easily the "obvious" form goes wrong.
- **Typos and unverified answers:** MIT 2015 (announced 1/3, true ≈ 0.1565); the two Kaizo key errors in §1.5.
- **Divergent or ill-posed integrals:** the Maths 505 video integral that Calcul8er flagged; integrands with non-integrable singularities hidden inside floors.
- **Misplaced difficulty:** a hard problem placed early, or an easy one late (Calcul8er's QF12 comment).

### 4.3 How setters design problems (observed recipes)
1. **Mine CAS stress-test suites for elementary-but-ugly antiderivatives.** chronondecay cites Sam Blake's integral list on GitHub and Nasser M. Abbasi's CAS integration test suites. He found a 3-level nested radical with an elementary antiderivative and wrote "his own version" (MIT 2025 F1: ∫tan x·√(2 + √(4 + cos x)) dx).
2. **Reverse-engineer from a known olympiad fact.** For MIT 2025 F2 he started from the classic "sequence of non-squares aₙ = n + ⟨√n⟩". That suggested functions cx + d + ⌊√((x − a)/b)⌋, which skip unit intervals. He then tuned a, b, c, d for a clean answer (2π²/3 − 73/12).
3. **Hide inverse functions inside an implicit curve.** Choose F(x,y) with nonnegative coefficients except the constant, and F(1,0) = F(0,1) = 0. Solve for x(y) and y(x), and present the difference so the area-swap trick applies (MIT 2025 F5).
4. **Disguise an identity behind distractors:** max/min wrappers, Arg, |·|, floor of something that is always in [0,1), or a nested sum or product that telescopes.
5. **Plant a known integral under a substitution.** Take a known value such as ∫₀^∞sin x/x, ∫ln sin, Beta values, or Cauchy–Schlömilch. Then apply x → tan x, e^{−x}, 1/x, x^{1/n}, or a Möbius map so the result looks foreign. Many Kaizo items reduce to ∫₀^{π/2} ln sin, Dirichlet, or B(a,b) after one substitution.
6. **Parameter inflation:** replace 2 by 2025 or n by 2^{2025}. The solver then must find the general-n pattern.
7. **Pair symmetry by construction:** write f(x) + f(a − x) = const and present only one f (King's rule), or build an odd function plus a constant.
8. **Numerical sanity check and inverse symbolic recognition.** Contestants use this to guess answers (the MSE Cambridge thread), so setters should assume the answer is "guessable" and make the route the real test.

---

## 5. Representative problem bank

Fields per item: **Source** · **Answer** · **Check** · **Technique(s)** · **Difficulty (1–10)** · **Est. time (live)** · **Key idea** · **Shock (1–5)**.

- Difficulty and time are my calibration, where MIT qualifier ≈ 2–3 and MIT final ≈ 6–7.
- **Check** values:
  - **num** means numerically verified to ≤1e-6 relative.
  - **num≈** means agreement within 1e-3 to 1e-4 on hard oscillatory or singular quadratures.
  - **analytic** means derived by hand here.
  - **key** means taken from the official key and not independently checked.

### Kaizo I (March 2025)

**P01** $\displaystyle\int_{-1/3}^{1/3}\cot\!\big(3\cos^{-1}x\big)\,dx$
Source Kaizo I Q1 · Ans $0$ · analytic · odd symmetry · D2 · 30 s · arccos(−x) = π − arccos x makes cot(3·) odd · Shock 4

**P02** $\displaystyle\int_0^1\frac{dx}{\sqrt{2\sqrt x-x}+\sqrt{\sqrt x-x}}$
Kaizo I Q3 · $\pi/4$ · num · rationalize, then x = t⁴ and trig substitution · D4 · 3 min · multiply by the conjugate; the difference of radicands is √x · Shock 2

**P03** $\displaystyle\int_{-\infty}^{\infty}\left\lfloor\frac{3}{x^2+1}\right\rfloor dx$
Kaizo I Q4 · $3\sqrt2$ · num · level sets of a floor · D2 · 1 min · the floor equals 2 on |x| ≤ 1/√2 and 1 on |x| ≤ √2 · Shock 2

**P04** $\displaystyle\int_{-1}^{1}\frac{dx}{e^{\sqrt[3]{x}}-1}$
Kaizo I Q6 · $-1$ · num · pairing f(x) + f(−x) · D2 · 45 s · 1/(e^u − 1) + 1/(e^{−u} − 1) = −1 · Shock 4

**P05** $\displaystyle\int_0^\infty e^{-|\ln(e^x-1)|}\,dx$
Kaizo I Q8 · $1$ · num · split at x = ln 2 · D3 · 2 min · the integrand is e^x − 1, then 1/(e^x − 1) · Shock 3

**P06** $\displaystyle\int_0^1 e^{\sin^{-1}x}\ln\!\big(x+\sqrt{1-x^2}\big)\,dx$
Kaizo I Q9 · $\tfrac12$ · num · x = sin θ, then King's rule on [0, π/2] · D4 · 3 min · ln(sin θ + cos θ) pairs with e^θ cos θ · Shock 3

**P07** $\displaystyle\int_0^\pi\sqrt{2+\cos x+\sqrt{5+4\cos x}}\,dx$
Kaizo I Q16 · $2\pi$ · num · denest: 2 + cos x + √(5 + 4cos x) = ½|1 + 2e^{ix}|² + … (u = √(5 + 4cos x)) · D4 · 3 min · the radicand is a perfect square in disguise · Shock 3

**P08** $\displaystyle\int_0^1\tan^{-1}\!\big(2^x-1\big)\,dx$
Kaizo I Q20 · $\pi/8$ · num · symmetry x → 1 − x: arctan a + arctan b with (2^x − 1)(2^{1−x} − 1) structure · D3 · 2 min · f(x) + f(1 − x) = π/4 · Shock 4

**P09** $\displaystyle\int_0^\infty\frac{dx}{x^{\log_2 x}+x^{\log_2(2x)}}$
Kaizo I QF1 · $\tfrac{\sqrt{\pi\ln 2}}{2}$ · num · x = 2^t turns it into a Gaussian · D4 · 3 min · x^{log₂x} = 2^{t²} · Shock 3

**P10** $\displaystyle\int_0^{\pi/2}\Big(\big(\tan^{-1}(\pi\tan x)\big)^2+2x\tan^{-1}\!\big(\tfrac1\pi\tan x\big)\Big)dx$
Kaizo I QF3 · $\pi^3/8$ · num · arctan(1/u) = π/2 − arctan u, then an inverse-function swap · D6 · 4 min · the two pieces are areas of a function and its inverse · Shock 4

**P11** $\displaystyle\int_{-\infty}^{\infty}\operatorname{sech}^{100}x\,dx$
Kaizo I QF5 · **true value** $B(50,\tfrac12)=\dfrac{2^{100}}{50\binom{100}{50}}\approx0.25129$. The key says $2^{100}/\binom{100}{50}$, which is a **key error**. · num · Beta function / Wallis · D4 · 2 min · u = tanh x gives ∫(1 − u²)^{49} du · Shock 2

**P12** $\displaystyle\lim_{n\to\infty}\Big(\int_0^\infty e^{-nx^{1/n}}\,dx\Big)^{1/n}$
Kaizo I QF6 · $e^{-1}$ · analytic (inner integral = n!/nⁿ) · Gamma function plus Stirling · D4 · 2 min · substitute x = tⁿ · Shock 3

**P13** $\displaystyle\int_{-\infty}^{\infty}\Big(e^{-e^{-e^{e-x}}}-e^{-e^{-e^{-x}}}\Big)dx$
Kaizo I QF11 · $e-1$ · num · shift-Frullani: ∫[g(x − a) − g(x)] dx = a[g(−∞) − g(∞)] with a = e · D5 · 2 min · the first term is the second shifted by e · Shock 5

**P14** $\displaystyle\int_0^\infty\frac{\{x\}}{x\binom{x+4}{4}}\,dx$
Kaizo I QF12 · $3\ln\frac{32}{27}$ · analytic (author's solution) · split on unit intervals, telescope the 1/[(x+k)…(x+k+4)] terms · D6 · 5 min · the sum over k telescopes to 6/(x(x+1)(x+2)(x+3)) · Shock 3

**P15** $\displaystyle\int_0^\infty\Big(\frac{\pi^2}{6}-\operatorname{Li}_2(1-e^{-x})\Big)dx$
Kaizo I QF13 · $2\zeta(3)$ · analytic (num quad unstable near Li₂(1)) · Euler reflection Li₂(1 − t) = π²/6 − ln t ln(1 − t) − Li₂(t), then series · D6 · 4 min · both pieces give ζ(3) · Shock 3

**P16** $\displaystyle\int_0^\infty\cot^{-1}(x)\cot^{-1}(2x)\,dx$
Kaizo I QF14 · $\frac\pi4\ln\frac{27}{4}$ · num · Feynman (parameterize the 2), or integration by parts plus partial fractions · D6 · 5 min · G&R 4.511, but the thread required a proof · Shock 2

**P17** $\displaystyle\int_0^\pi e^{\cos(\cos x)\cosh(\sin x)}\cos\!\big[\sin(\cos x)\sinh(\sin x)\big]dx$
Kaizo I QF15 · $\pi e$ · num · Re of e^{cos(e^{ix})} plus the mean-value property / constant term of the Fourier series · D7 · 4 min · cos(cos x + i sin x) = cos(e^{ix}) · Shock 5

**P18** $\displaystyle\int_0^\infty e^{-\sqrt3x^2}\cos\!\Big(x^2+\frac{1}{2x^2}\Big)dx$
Kaizo I SF3 · $\frac{\sqrt\pi}{2e\sqrt2}\cos\!\big(\sqrt3+\tfrac{\pi}{12}\big)$ · num≈ plus analytic · complex Cauchy–Schlömilch: ∫e^{−ax² − b/x²} = ½√(π/a)·e^{−2√(ab)} with a = √3 − i, b = −i/2 · D8 · 6 min · ab = e^{i4π/3}, so 2√(ab) = 1 − √3 i · Shock 4

**P19** $\displaystyle\Big\lfloor100\int_0^1\cos\!\big(2\cos(\pi x)\big)\,dx\Big\rfloor$
Kaizo I SF7 · $22$ · num · Bessel J₀(2) = Σ(−1)ᵏ/(k!)² with an alternating-series error bound · D5 · 3 min · ∫₀¹cos(2cos πx) dx = J₀(2) ≈ 0.2239 · Shock 3

**P20** $\displaystyle\int_{-\infty}^{\infty}\frac{\cos x\,\cos\!\sqrt{x^2+2}}{x^2+1}\,dx$
Kaizo I SF8 · $\pi\cos(1)/e$ · num · the naive contour fails (branch cuts, unbounded arc). Intended route: product-to-sum, then the even-function trick in √(x² + 2) [route uncertain] · D9 · — · Shock 4

**P21** $\displaystyle\int_0^\infty\frac{\cos\!\big(\frac\pi4(x^2+1)\big)}{x^4+1}\,dx$
Kaizo I SF12 · $\frac\pi4e^{-\pi/4}$ · num · write as Re of e^{iπ(x²+1)/4}/(x⁴ + 1), then contour or Fourier · D8 · 6 min · x⁴ + 1 and the phase e^{iπx²/4} interact at the poles e^{iπ/4} · Shock 4

**P22** $\displaystyle\int_0^{\pi/2}\ln^3(\sin x)\,dx$
Kaizo I SF14 · $-\frac{\pi^3}{8}\ln2-\frac\pi2\ln^32-\frac{3\pi}{4}\zeta(3)$ · num · third derivative of the Beta function at (½, ½) / polygamma · D7 · 6 min · ∫sin^{2a−1} = ½B(a, ½), differentiated 3 times · Shock 2

**P23** $\displaystyle\int_0^{\pi/2}\Big(\frac{\sin2x}{x}-e^{-\pi\tan x}\Big)dx$
Kaizo I SF15 · $\pi/2$ · num · Laplace/Dirichlet pairing with x → arctan substitution · D7 · 5 min · each piece is individually "unsolvable" but the difference is clean · Shock 4

**P24** $\displaystyle\int_{-\infty}^{\infty}\sinh(\operatorname{sech}x)\cos(\tanh x)\,dx$
Kaizo I F1 · $\pi\sin1$ · num · Im of e^{i(tanh x + i sech x)}-type complexification, then Glasser/contour · D8 · 6 min · tanh x + i sech x lies on the unit circle · Shock 5

**P25** $\displaystyle\int_0^\infty e^{\cos x+e^{-x}-x}\cos(\sin x)\,dx$
Kaizo I F3 · $\frac{e^2-1}{2}$ · num · series in e^{−x}e^{ix}: Re Σ e^{−nx}e^{inx}/n!… · D8 · 5 min · the integrand is Re[e^{e^{ix}}]·e^{e^{−x}}·e^{−x}, a double series with cancellation · Shock 4

**P26** $\displaystyle\int_0^1\frac{x^2}{1+x^6}\tan^{-1}\!\Big(\frac{x^{\sqrt3}}{1-x^{2\sqrt3}}\Big)dx$
Kaizo I F4 · $\pi^2/48$ · num · u = x³ plus x → 1/x symmetry; arctan sum identity · D7 · 5 min · the irrational exponent is a decoy for a self-reciprocal pairing · Shock 4

**P27** $\displaystyle\int_0^{\pi/2}\frac{\cos x\cos3x}{\cosh(\pi\tan x)}\,dx$
Kaizo I F6 · $8-\frac{\pi^3}{4}$ · num · t = tan x, then the Fourier transform of sech · D8 · 6 min · cos x cos 3x·sec²x is rational in tan x · Shock 3

**P28** $\displaystyle\int_0^\infty\ln\!\Big(1+\frac1x\Big)\ln\!\Big(1+\frac2x\Big)dx$
Kaizo I F7 · $\frac{5\pi^2}{12}+\ln^22$ · num · Feynman on both parameters / dilogarithm · D7 · 6 min · differentiate in a and b of ln(1 + a/x)ln(1 + b/x) · Shock 2

**P29** $\displaystyle\int_0^1\frac{\ln(1-x^{2\pi})}{x}\ln\!\Big(1+\frac{1}{\ln^2x}\Big)dx$
Kaizo I F9 · $-\pi/2$ · num · x = e^{−t}, series in e^{−2πnt}, then the Frullani/Laplace transform of ln(1 + 1/t²) · D9 · 6 min · the 2π exponent makes the series sum telescope against π cot-type identities · Shock 5

**P30** $\displaystyle\int_0^1 f(x)\,f(f(x))\,f(f(f(x)))\cdots dx,\quad f(x)=\sqrt{\tfrac{2x}{1+x}}$
Kaizo I F12 (as discussed on MSE 5058616) · $\ln2$ · num · conjugation of f to a simpler map; the product telescopes · D8 · 5 min · iterates converge to 1 fast; the product equals a closed function · Shock 5

**P31** $\displaystyle\lim_{n\to\infty}\int_0^1\frac{2x^2+2x-1}{x+1}\Big(1+\frac{1}{x^2+1}\Big(1+\frac{1}{x^4+1}\Big(\cdots\Big(1+\frac{1}{x^{2^n}+1}\Big)\Big)\Big)\Big)dx$
Kaizo I F14 · $\tfrac12$ · num · nested sum Σ Π 1/(x^{2^k} + 1) telescopes via Π(1 + x^{2^k}) = (1 − x^{2^{n+1}})/(1 − x) · D7 · 4 min · · Shock 5

**P32** $\displaystyle\int_0^\infty\Big(e^{1-x+\cot^{-1}(e^{e^{1-x}})}+e^{\cot^{-1}(e^{-x})}-e^{\cot^{-1}(e^{e-x})}\Big)dx$
Kaizo I F15 · $e^{1+\pi/2}$ · num · recognize d/dx of e^{cot⁻¹(e^{e^{1−x}})} plus a shift-Frullani on the other two · D8 · 4 min · first term is (essentially) a derivative; the last two are shifts by e · Shock 5

### Kaizo II (Aug 2025)

**P33** $\displaystyle\int_0^{2025\pi}\sin^{-1}(\sin x)\,dx$
Kaizo II Q3 · $\pi^2/4$ · num · periodicity: full periods cancel, leaving ∫₀^π · D2 · 45 s · triangle wave · Shock 3

**P34** $\displaystyle\int_0^{\pi/2}\tan^{-1}\!\left(\frac{2\tan^{-1}\!\big(\frac{2x}{\pi-2x}\big)}{\pi-2\tan^{-1}\!\big(\frac{2x}{\pi-2x}\big)}\right)dx$
Kaizo II Q6 · $\pi^2/8$ · num · the map g(x) = arctan(2x/(π − 2x)) is an involution-like self-map; apply the inverse-function swap · D5 · 3 min · · Shock 4

**P35** $\displaystyle\int_0^1(1-x)^{1-x}(1+x)^{1+x}\tanh^{-1}x\,dx$
Kaizo II Q15 · $\tfrac32$ · num · the integrand is a derivative: d/dx[(1 − x)^{1−x}(1 + x)^{1+x}] = (…)·ln((1 + x)/(1 − x)) = 2 artanh(x)·(…) · D4 · 2 min · · Shock 4

**P36** $\displaystyle\int_0^\infty\big(1-e^{-x^2}\big)\big(1-e^{-x^{-2}}\big)dx$
Kaizo II QF2 · $\frac{\sqrt\pi}{2}(1+e^{-2})$ · num · expand; Cauchy–Schlömilch ∫e^{−x² − 1/x²} = (√π/2)e^{−2} · D5 · 3 min · · Shock 3

**P37** $\displaystyle\int_{-1}^{1}\frac{dx}{(\sqrt2-1)^x+(2-\sqrt2)^x+(\sqrt2+1)^x+(2+\sqrt2)^x}$
Kaizo II QF3 · $\frac{\pi}{8\ln(\sqrt2+1)}$ · num · (√2 − 1)(√2 + 1) = 1 and (2 − √2)(2 + √2) = 2; factor into (aˣ + a⁻ˣ)(1 + 2ˣ)/… and use x → −x pairing · D7 · 5 min · · Shock 4

**P38** $\displaystyle\int_{-\pi}^{\pi}\sin\!\big(|x|-|\sin x|+|\cos x|\big)\,dx$
Kaizo II QF7 · $4\sin1$ · num · evenness plus x → π − x pairing on [0, π] · D4 · 3 min · · Shock 3

**P39** $\displaystyle\lim_{n\to\infty}\Big(\int_0^1\cos\!\Big(\frac{\cos\pi x}{\sqrt n}\Big)dx\Big)^n$
Kaizo II QF14 · $e^{-1/4}$ · num · Taylor: 1 − ⟨cos²⟩/(2n) with ⟨cos²πx⟩ = ½ · D4 · 2 min · · Shock 2

**P40** $\displaystyle\int_0^\infty x\tan^{-1}(\operatorname{csch}x)\,dx$
Kaizo II SF3 · $\pi^3/16$ · num · arctan(csch x) = gd⁻¹-type identity: arctan(csch x) = 2arctan(e^{−x})-ish series in odd powers · D7 · 5 min · series Σ(−1)ᵏe^{−(2k+1)x}/(2k+1), then ∫x e^{−ax} · Shock 3

**P41** $\displaystyle\int_0^\infty\sqrt[3]{\sqrt{\coth x}-\sqrt{\tanh x}}\,dx$
Kaizo II SF7 · $\pi/\sqrt[3]4$ · num · u = tanh x, then a Beta function · D6 · 4 min · · Shock 3

**P42** $\displaystyle\int_{-\infty}^{\infty}\Big(e^{-e^{-2x}}-e^{-e^{-x}}\Big)dx$
Kaizo II SF12 · $\gamma/2$ · num · scaled Frullani on ℝ with the Gumbel CDF; ∫u·g′(u) du = γ · D7 · 3 min · · Shock 5

**P43** $\displaystyle\int_0^{\pi/2}\Big(e^{-\frac{x^2}{\pi}}+e^{-\frac\pi4\sec^2x}\Big)dx$
Kaizo II SF15 · $\pi/2$ · num · each piece is a "half" of the Gaussian integral (polar-coordinates proof of ∫e^{−x²}) · D6 · 3 min · · Shock 5

**P44** $\displaystyle\int_0^\infty\tanh\!\frac1x\tanh\!\frac2x\tanh\!\frac3x\,dx$
Kaizo II F7 · $\ln\frac{27}{4}$ · num · tanh product identity tanh a·tanh b·tanh(a+b) = tanh(a+b) − tanh a − tanh b, then Frullani · D7 · 4 min · · Shock 4

**P45** $\displaystyle\int_0^{\pi}\frac{\ln(5+4\cos x)\tan^{-1}\!\big(\frac{\sin x}{2+\cos x}\big)}{\sin x}\,dx$
Kaizo II F10 · $\frac\pi2\ln^23$ · num · ln(5 + 4cos x) = 2Re ln(2 + e^{ix}) and arctan(…) = Im ln(2 + e^{ix}); combine as Im(ln²(2 + e^{ix}))/2 · D8 · 5 min · · Shock 4

**P46** $\displaystyle\int_0^{\pi/2}\tan^{-1}\!\big(\cos(\tan x)\big)dx$
Kaizo II F11 · $\pi\tan^{-1}\!\big(\tfrac{\sqrt2-1}{e}\big)$ (key also gives an equivalent tanh form) · num · t = tan x, then the Fourier series of arctan(cos t) and Poisson kernel ∫cos(kt)/(1+t²) = (π/2)e^{−k} · D8 · 5 min · · Shock 4

**P47** $\displaystyle\int_0^\infty\frac{(2025x)^{-x}}{\Gamma(1-x)}\,dx$
Kaizo II F15 · $\frac{1}{W(2025)+1}$ · num · Hankel/inverse-Laplace representation of 1/Γ; a Lambert W appears from solving s·e^{s} = 2025 · D9 · 6 min · · Shock 5

### Kaizo III (Feb 2026)

**P48** $\displaystyle\int_0^{2026}\frac{dx}{1+x+x^2+x^3+\cdots}$
Kaizo III Q2 · $\tfrac12$ (the author treats the divergent series as giving 0 for x ≥ 1; flag as convention-dependent) · analytic · domain trap · D2 · 20 s · · Shock 5 (troll)

**P49** $\displaystyle\int_0^{\pi/2}\cos\!\Big(\frac{\pi}{1+\tan x}\Big)dx$
Kaizo III Q3 · $0$ · num · King's rule: π/(1 + tan(π/2 − x)) = π − π/(1 + tan x) · D3 · 1 min · · Shock 4

**P50** $\displaystyle\int_0^\infty e^{-\sqrt x}\tan^{-1}\!\big(\sqrt[4]{x}\big)dx$
Kaizo III Q13 · $\sqrt\pi$ · num · x = t⁴, then integration by parts collapses to a Gaussian · D5 · 3 min · · Shock 4

**P51** $\displaystyle\lim_{n\to\infty}\int_0^1\frac{dx}{1+x\,e^{n\cos(\ln x)}}$
Kaizo III QF3 · $\tfrac12\operatorname{sech}\frac\pi2$ · analytic plus num≈ · dominated convergence: the integrand tends to the indicator of {cos ln x < 0}, then a geometric series of interval lengths · D5 · 3 min · · Shock 4

**P52** $\displaystyle\int_0^1\cos\!\big(\tanh^{-1}x\big)dx$
Kaizo III SF1 · $\frac\pi2\operatorname{csch}\frac\pi2$ · num · x = tanh u, then ∫cos(u)sech²u du via the Fourier transform of sech² · D6 · 3 min · · Shock 3

**P53** $\displaystyle\int_0^\infty\sin(\operatorname{csch}x)\sin(\coth x)\,dx$
Kaizo III SF2 · $\frac\pi2\sin1$ · num≈ (1e-6) · coth²x − csch²x = 1: product-to-sum, then cos(coth x − csch x) and cos(coth x + csch x) as e^{∓x}-type arguments · D7 · 4 min · · Shock 4

**P54** $\displaystyle\int_0^1\frac{\ln^3x\,\ln^2(1-x)}{x}\,dx$
Kaizo III SF10 · $6\zeta(3)^2-\frac{\pi^6}{105}$ · num · second derivative in b of the Beta function / Euler sums · D7 · 6 min · · Shock 3

**P55** $\displaystyle\int_0^\infty\big(C(x)^2-S(x)^2\big)dx$ (normalized Fresnel C, S)
Kaizo III SF13 · $\frac{1}{\pi\sqrt2}$ · num · C² − S² = Re(C + iS)²; integrate by parts carefully (the oscillatory boundary term does not vanish trivially) · D8 · 5 min · · Shock 3

**P56** $\displaystyle\int_{-\infty}^{\infty}\frac{\sin x\,\sin(x-6)\,\sin(x-7)}{(x-6)(x-7)}\,dx$
Kaizo III F3 · $\frac\pi2(\cos6-\cos7)$ · num · product-to-sum plus shifted Dirichlet integrals · D7 · 4 min · · Shock 3

**P57** $\displaystyle\int_0^1\frac{\cos^{-1}x}{\sqrt{\varphi^2-x^2}}\,dx,\ \varphi=\tfrac{1+\sqrt5}{2}$
Kaizo III F7 · $\frac{\pi^2}{12}-\frac34\ln^2\varphi$ · num · x = cos θ plus Feynman in the parameter, giving a dilogarithm at the golden-ratio-special point (Li₂(φ⁻²) = π²/15 − ln²φ) · D9 · 6 min · · Shock 5

**P58** $\displaystyle\int_0^\infty\operatorname{Re}\Gamma(ix)\,dx$
Kaizo III F8 · **true value** $\frac\pi e-\frac\pi2\approx-0.41507$. The key says π/2 − π/e, which is a **sign error**. · num plus analytic · Γ(1 + ix) = ∫tⁱˣe^{−t}dt, swap the order, Dirichlet: ∫sin(x ln t)/x dx = (π/2)sgn ln t · D8 · 4 min · · Shock 5

**P59** $\displaystyle\int_0^{\pi/4}\coth^{-1}\!\Big(1+\tan x\sqrt{\cos2x}\Big)dx$
Kaizo III F12 · $G$ (Catalan) · num · arccoth(y) = ½ln((y + 1)/(y − 1)), then substitution to ∫arctan(t)/t · D8 · 5 min · · Shock 5

**P60** $\displaystyle\int_0^\infty\sin\!\Big(\frac{4\pi}{x}\Big)\tan\!\Big(\frac{\pi}{\sqrt x}\Big)\tanh\!\Big(\frac{\pi}{\sqrt x}\Big)dx$
Kaizo III F15 · $\pi^3$ · num≈ (3e-4) · u = π/√x; sin(4u²)·tan u·tanh u: tan u·tanh u has the partial fractions of a Gaussian-sum kernel; residues/Fresnel · D10 · — · Shock 5

### Non-Kaizo community classics (for calibration and genre coverage)
- **C1** $\int_0^\pi\tan^{-1}(1+\cos x)\,dx=\pi\cot^{-1}\sqrt\varphi$. Cambridge bee (MSE 4858632). num. Feynman via ∫arctan(sinh a·cos²x). D7. Shock 5.
- **C2** $\int_0^\infty\frac{dx}{(x+1+\lfloor2\sqrt x\rfloor)^2}=\frac{2\pi^2}{3}-\frac{73}{12}$. MIT 2025 F2 (chronondecay). num. The map skips unit intervals. D7. Shock 4.
- **C3** $\int_0^\pi\max(|2\sin x|,|2\cos2x-1|)^2\min(|\sin2x|,|\cos3x|)^2dx=\pi$. MIT 2025 F4. num. max·min = product. D5. Shock 5.
- **C4** $\int_0^1\big(\sqrt{\tfrac1{4x^2}+\tfrac1x-x}-\sqrt{\tfrac{x^4}{4}-x+1}-\tfrac1{2x}\big)dx=-\tfrac16$. MIT 2025 F5. num. Inverse pair from F(x,y) = y²x + x² + y − 1. D7. Shock 5.
- **C5** $\int_{-\infty}^{\infty}\frac{dx}{x^4+x^3+x^2+x+1}=\frac{\pi}{5}\sqrt{10+2\sqrt5}$. MIT 2024 (MSE 4867248). num (closed form identified here). Cyclotomic partial fractions. D5. Shock 3.
- **C6** $\int_0^\infty\big(\sin\frac1x-\frac{\sin(\pi/x)}{\pi}\big)dx=\ln\pi$. CMIMC 2020 (MSE 3539750). analytic. u = 1/x, then Frullani with f(u) = sin u/u. D5. Shock 4.
- **C7** $\int_0^1\frac{\ln(1+x)}{1+x^2}dx=\frac\pi8\ln2$. Serret, folklore. num. x = (1 − t)/(1 + t). D4. Shock 3.
- **C8** $\int_0^1\frac{x^7-1}{\ln x}dx=\ln8$. MSE 566475. num. Feynman. D3. Shock 2.
- **C9** $\int_0^1\Big(\sum_{n\ge0}\frac{\lfloor2^nx\rfloor}{3^n}\Big)^2dx=\frac{27}{32}$. MIT 2023 final (MSE 4642139). key. Binary digits with an independence / self-similarity argument. D8. Shock 4.
- **C10** $\int_0^{\pi/4}\frac{\tan^2x}{1+x^2}dx\approx0.156503$. MIT 2015 (MSE 2138866). num. **An anti-example:** no closed form, and the announced answer of 1/3 is wrong.

---

## 6. Implications for a problem-generator skill (distilled)
1. **Always verify numerically.** Both the Kaizo and MIT keys contain errors. Store (statement, canonical answer, numeric value to ≥15 digits, tolerance). Reject a problem if quadrature and the closed form disagree.
2. **Generate by reverse-engineering.** Start from a known identity (Dirichlet, Beta, ln-sin, Frullani, Glasser, inverse pair, King's rule, telescoping product). Then apply one or two disguising transformations: substitution, a parameter set to the current year, a floor or max/min wrapper, a nested iterate.
3. **One idea per problem.** For later rounds, compose at most 2–3 ideas. Ladder: Qual = 1 idea, visible; QF = 1 idea, hidden; SF = 2 ideas; Finals = 2–3 ideas or one non-standard idea.
4. **Each problem needs a rigorous intended route.** Check convergence, branch cuts and boundary terms. Avoid problems whose only route is a table lookup or a CAS.
5. **Floor/sum problems need a structural shortcut** (Lucas numbers, telescoping, digit independence), not bashing.
6. **Aim for named-constant answers** (π, e, ln 2, ζ(3), G, γ, φ, W) or a clean integer, and record equivalent forms.
7. **Placement:** if brute force works in under 5 minutes, demote the problem to an earlier round.

---

## 7. Source links
- AoPS, Integration Bee Kaizo (I): https://artofproblemsolving.com/community/c7h3518439_integration_bee_kaizo
  - Problems PDF: https://cdn.artofproblemsolving.com/attachments/5/5/df4e20dbc8c8abee22ff82e13ce83825bc28f1.pdf
  - Answers PDF: https://cdn.artofproblemsolving.com/attachments/7/1/c6cd30ddf057c9ab47cba0a0b2a04157b4d812.pdf
- AoPS, Integration Bee Kaizo II: https://artofproblemsolving.com/community/c7h3636806_integration_bee_kaizo_ii
  - Problems PDF: https://cdn.artofproblemsolving.com/attachments/2/9/7db515bab96835945477eed5d8ed415e66187b.pdf
  - Problems + answer key PDF: https://cdn.artofproblemsolving.com/attachments/c/2/f5b64990f05fdc76bb94f0740fc8665c0522c2.pdf
  - Community solutions by kheer257: https://cdn.artofproblemsolving.com/attachments/5/a/9469e538866e38d4a51e5c80a93582762a8142.pdf
- AoPS, Integration Bee Kaizo III: https://artofproblemsolving.com/community/c7h3766042_integration_bee_kaizo_iii
  - Problems PDF: https://cdn.artofproblemsolving.com/attachments/4/e/6cc7f9ee153ffa08c57164d4e7b4d386f2071b.pdf
  - Answers PDF: https://cdn.artofproblemsolving.com/attachments/2/7/a5a232bb3ce785d9693632bfdf408e40d0e3f8.pdf
- AoPS, 2025 MIT Integration Bee (Final Round), with chronondecay's setter commentary in post #9: https://artofproblemsolving.com/community/c7h3485938_2025_mit_integration_bee_final_round
- AoPS, 2023 MIT Integration Bee Semifinals/Finals: https://artofproblemsolving.com/community/c7h3003240_2023_mit_integration_bee_semifinalsfinals
- MSE, 2015 MIT typo: https://math.stackexchange.com/questions/2138866
- MSE, Cambridge arctan(1 + cos x): https://math.stackexchange.com/questions/4858632 and https://math.stackexchange.com/questions/5139873
- MSE, iterated f(f(x)) product: https://math.stackexchange.com/questions/5058616
- MSE, MIT 2023 final floor series: https://math.stackexchange.com/questions/4642139
- MSE, Glasser for x + tan x: https://math.stackexchange.com/questions/4700561
- MSE, CMIMC 2020: https://math.stackexchange.com/questions/3539750
- MSE, MIT 2026 nested log: https://math.stackexchange.com/questions/5121718
- MSE, MIT 2026 SF: https://math.stackexchange.com/questions/5129783
- MSE search API used: `api.stackexchange.com/2.3/search/advanced?q="integration bee"&site=math`
- YouTube, Silver, "I Tried Kaizo Integration Bee QUALifiers": https://www.youtube.com/watch?v=oDA7y-941BE
- YouTube, Silver, Kaizo Quarterfinals: https://www.youtube.com/watch?v=r8k4CIzh6tg
- YouTube, Silver, Tricks Tier List 2: https://www.youtube.com/watch?v=QigJF-W3CxA
- YouTube, blackpenredpen, "100 integrals (world record?)": https://www.youtube.com/watch?v=dgm4-3-Iv3s
- YouTube, Papa Flammy, Σ(−1)ᵏ/(2k+1)³ (cited in Kaizo III): https://www.youtube.com/watch?v=LQi7BMWU_1Y
- UK University Integration Bee techniques guide: https://integration.soc.srcf.net/UK_University_Integration_Bee_Techniques_Guide.pdf
- Heidelberg integration guide: https://www.dpg-physik.de/vereinigungen/fachuebergreifend/ak/akjdpg/regional/rg-heidelberg/heidelberg-integration-bee/integration-guide.pdf
- John D. Cook, "Riff on an integration bee integral": https://www.johndcook.com/blog/2025/05/16/riff-on-an-integration-bee-integral/
- Kaizo (game-design term): https://en.wikipedia.org/wiki/Kaizo
- Sam Blake integral list / Nasser M. Abbasi CAS integration test suites (cited by chronondecay; not fetched): https://www.12000.org/my_notes/CAS_integration_tests/

### Uncertainty notes
- Reddit and Brilliant were not reachable. Statements about them are general knowledge only.
- The routes (key ideas) for P10, P20, P23–P27, P29, P34, P37, P40, P45–P47, P53, P57 and P60 are my reconstructions and may differ from the setters' intended solutions. The answers themselves are numerically verified.
- P48's answer depends on the convention for a divergent series; the key's value ½ follows the setter's convention.
- The "Homo_morph" attribution in the Silver videos is unexplained.
