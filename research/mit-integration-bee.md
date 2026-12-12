# MIT Integration Bee: Research Notes for Problem Generation

Scope: the MIT Integration Bee. Sources: the official archive (qualifying tests 2010–2026; live-round slides 2022–2026), archived organizer pages from 2011–2014, and press coverage (see §8).

What was read: every official PDF, i.e. 16 qualifying tests with answers (2010–2020 and 2022–2026; there was no 2021 bee) and 20 live-round decks (Regular Season, Quarterfinal, Semifinal and Finals for 2022–2026). That is about 340 qualifier integrals and about 230 live-round integrals.

How answers were checked: about 110 answers were confirmed numerically with mpmath/scipy, or by differentiating the antiderivative. Where a check depended on reading a garbled PDF, I rendered the slide to an image and read it directly. Anything not checked is marked *(unverified)*.

---

## 1. Overview & audience

**Origin.** The bee was started in **1981 by Andy Bernoff**, then an applied-math student at MIT. It is billed as "the longest running integration bee." It is held every January during IAP (Independent Activities Period). 2026 was the **45th** edition. **2021 was cancelled** (COVID).

**Who competes.**
- Only MIT students may compete, mostly undergraduates. Outsiders may watch in person, and the event is live-streamed and recorded on YouTube.
- The field is strong. Recent top-4 finishers include olympiad medalists and HMMT/Putnam regulars: Ashwin Sah (2018 and 2019 winner), Luke Robitaille (2023), Brian Liu (2024), Carl Schildkraut, Shengtong Zhang, and Karthik Vedula (2025 and 2026).
- The 2025 winner had prepared on 10 years of MIT qualifiers plus the CMU and Caltech bees, after competing in the HMMT high-school bee.

**Organizers.** MIT Math graduate students write the problems.
- 2011–12: Abhinav Kumar and Sriram Krishnan.
- 2013: Zachary Abel and Samuel Watson.
- 2014: John Lesieutre, Ewain Gwynne and Samuel Watson, with integrals contributed by Tiankai Liu.
- About 2022–2026: Yuan (Yannick) Yao and others. The archive lives on his page, math.mit.edu/~yyao1.

**Results (2016–2026).**

| Year | Grand Integrator | Runner-up |
|---|---|---|
| 2016 | Saranesh Prembabu | Nicholas Klugman |
| 2017 | Jack Spilecki | Saranesh Prembabu |
| 2018 | Ashwin Sah | Saranesh Prembabu |
| 2019 | Ashwin Sah | Yannick Yao |
| 2020 | Saaketh Vedantam | Yan Sheng Ang |
| 2022 | Shengtong Zhang | Saaketh Vedantam |
| 2023 | Luke Robitaille | Maxim Li |
| 2024 | Brian Liu | Brandon Wang |
| 2025 | Karthik Vedula | Brian Liu |
| 2026 | Karthik Vedula | Tristan Chaang |

Earlier winners: Justin Brereton (2012 and 2013) and Carl Lian (2014).

### Qualifying test format

| Era | # integrals | Time | Scoring |
|---|---|---|---|
| 2010–2013 | **25** | 20 min | 1 pt each, no partial credit, answer circled |
| 2014–2026 | **20** | 20 min | 1 pt each, no partial credit |

**Standing rules.** These appear verbatim on the 2010–2015 cover sheets.
- Give indefinite integrals in terms of x. Give definite integrals as simplified closed forms.
- "log" means the natural log.
- No +C is needed, and no absolute values inside logs.
- In 2010–2012 the sheet added: "The problems are not arranged in order of difficulty. Budget your time carefully!"

**Logistics.** The qualifier is a drop-in: any 20-minute block inside a 2-hour window (e.g. 4–6 pm), usually the day before the bee.

**Statistics (2025, from The Tech).**
- 53 takers, with a mean of **11.37/20**.
- The qualifying cutoff was **14/20**, and 3 people scored 20/20.

**Cut.** The top 16 advance (2020 took 18). In practice a qualifier must solve about 70% at **≤1 minute per integral**.

### Live bee format (2022–2026, current)

Contestants work on chalkboards in front of an audience (100+ in person plus a stream). Each integral is revealed with "3, 2, 1, Integrate!"

| Round | Structure | Time per integral (2022–23) | Time per integral (2024–26) |
|---|---|---|---|
| Regular Season | 16 players in 4 groups of 4. 20 integrals in total, each group gets 5. Zero-sum points (if everyone solves it, nobody gains). Top 8 advance by points, with ties broken by number solved. | 2 min | 2 min |
| Quarterfinal | 1-v-1, seeded, best of 3 | 2 min | 3 min |
| Semifinal | 1-v-1, best of 4 | 3 min | 4 min |
| Final | 1-v-1, 5 integrals, most correct wins | 4 min | 5 min |
| Tiebreakers | Extra integrals at the same time limit, then a **"Lightning Round"** (1 min per integral). Lightning rounds appear in the 2024 Finals and the 2025 QF. | — | — |

**Older format (about 2011–2014).**
- Four-round seeded bracket: first to 2 / 2 / 3 / 3 wins, with time limits of **1 / 2 / 3 / 4 minutes**.
- Circling an answer stops the clock while judges check it.
- A wrong answer restarts the clock, and either player may then answer. Each player gets at most 2 attempts per integral.
- If nobody solves it, the players move to a new integral.
- Earlier decades used "traditional round-robin" and "NHL-style playoff" formats (per the organizer pages).

**Note on difficulty.** Many live problems go unsolved by both players. In the 2025 Finals, one of the five integrals was solved by neither finalist. Organizers clearly calibrate finals so that 2–3 of 5 solved wins.

---

## 2. Evolution over the years

**2010–2013 (Kumar/Krishnan, then Abel/Watson): textbook speed tests.**
- The 25-question qualifiers are almost entirely Calc II drills: partial fractions, trig powers, Weierstrass, trig substitution, IBP, and reduction formulas. Examples: $\int \cos^6 x\,dx$, $\int \frac{dx}{9\cos^2x+4\sin^2x}$, $\int\sec^5x\tan^3x\,dx$.
- The challenge is pure volume (≤48 s per integral).
- Tricks are occasional: $\int x^x(1+\log x)$, $\int (2\ln x+\ln^2x)\,dx$, and King's-rule definite integrals.
- The 2012 bee's published "harder" live examples were $\int \frac{169\sin x}{5\sin x+12\cos x}dx$ and $\int x\sqrt{\frac{1-x^2}{1+x^2}}dx$. Both are mild by today's standards.

**2014–2015 (Watson/Lesieutre/Gwynne): first gimmicks.**
- Nested radicals appear: $\int_0^2\sqrt{x+\sqrt{x+\cdots}}$.
- So do floors: $\int_0^1 \frac{dx}{\lfloor 1-\log_2(1-x)\rfloor}=\log 2$, and $\int_0^{256}\{x\}^2$.
- So do "derivative-of-a-product" integrands and traps such as $\int_0^{5\pi/2}\frac{dx}{2+\cos x}$, where Weierstrass breaks across the discontinuity.

**2016–2020: year numbers and pattern recognition.**
- The year appears as an exponent everywhere: $\int_0^{\pi/2}\frac{dx}{1+\tan^{2017}x}$, $\arctan(x^{2018}+x^{2017})$, $\cos^{2020}x$.
- Reverse product/chain rule dominates: $e^x(f+f')$, $x^{2x}(2\log x+2)$, $\cos^{x}x(\log\cos x - x\tan x)$.
- Definite integrals use symmetry: oddness, King's rule, and $\int_0^{2\pi}\tan(\cos x)=0$.

**2022–2026 (Yao era): published live rounds, much more inventive and "olympiad-flavored".** Hallmarks:
- **Discrete/real hybrids.** Floor, ceiling and fractional part, often nested and often combined with sums. Examples: $\lfloor x\lfloor x\rfloor\rfloor$, $\{\sqrt{x}\}$, $\lceil 2025/\lfloor x\rfloor\rceil$, set cardinality $|\{\lfloor\sin x\rfloor,\dots\}|$, and $(-1)^{\sum_k\lfloor x/k\rfloor}$.
- **Infinite constructions** solved by fixed points: nested radicals, continued fractions, power towers $x^{x^{x\cdots}}$, iterated logs, iterated sines, and nested absolute values.
- **Limits of integrals:** Laplace's method, Dirac-delta limits, Riemann sums turned into double integrals, $n$-th-root/$L^\infty$ limits, and equidistribution.
- **"Analysis-lite" tools:** Glasser's master theorem and Boole's theorem, Parseval for lacunary series, Fejér/Dirichlet kernels, Riemann–Stieltjes integrals, Frullani/Laplace transforms, and zeta values ($\pi^2/6$, $\pi^2/12$, $7\pi^4/120$).
- **Big-number / floor-of-an-answer problems:** $\lfloor 10^{20}\int\cdots\rfloor=10000003333335333$, $\lfloor\log_{10}\int_{2022}^\infty 10^{-x^3}dx\rfloor$, $\lfloor\int\cdots\rfloor = 400$.
- **Year numbers remain ubiquitous** (2022…2026, plus 1013 = 2026/2 and 2024!, 2025e, 2027·2026·2025).
- **Qualifiers in this era** are still mostly ≤1-minute tricks. But each year includes 2–4 "gimmick" items: nested abs with 2026 copies, $\sqrt{x^2+x+\sqrt{x^2+x+\cdots}}$, floor/ceil/frac soup, and $\cos^2(\tfrac\pi2\cos^2(\tfrac\pi2\cos^2x))$.

**Difficulty trend.**
- Qualifiers became *trickier but not longer*. Since about 2016 the average item is a "spot it in 20 s or burn 2 min" problem rather than a grind.
- Live-round difficulty rose sharply after 2022: 2024–2026 semis and finals regularly need named theorems (Glasser, Boole, Laplace) or 3–4 chained insights.
- Time limits were extended in 2024 (QF 2→3, SF 3→4, F 4→5 min), which is consistent with that rise.

---

## 3. Difficulty tiers (times are for a strong, well-prepared competitor)

| Tier | Where it appears | Typical time | What it looks like |
|---|---|---|---|
| **Easy** | Qualifier #1–10; RS warm-ups | 10–40 s | One observation or one substitution. Trig identity collapse ($\sin\cos\tan\cot\sec\csc=1$), $u$-sub with the derivative in plain sight, odd function over a symmetric interval, $a^{\log b}=b^{\log a}$, $\int_0^{10}x(x-\frac12)(x-1)=2025$. |
| **Medium** | Qualifier hard half; Regular Season | 40 s–2 min | One clever idea plus some routine computation: King's rule, $x\to1/x$, reverse product rule with a hidden $e^x(f+f')$, fixed point of a nested expression, floor sums done by counting, product-to-sum orthogonality, small partial fractions, Gamma moments. |
| **Hard** | Quarterfinal; RS closers | 1.5–3 min | Two ideas chained, or one "named" fact: a $\zeta(2)$ series, Dirac-limit residue sum, Parseval, inverse-function integration, Stieltjes, Chebyshev/$2\cos\theta$ substitution, the $\log(1-x^k)$ factorization trick, determinant/tridiagonal recursions. |
| **Final-round** | Semifinal/Final | 3–5 min (often unsolved) | Three-step constructions where *recognizing the structure* is most of the work: Glasser/Boole level-set measure, Laplace's method with normalization, Riemann-sum → double integral, equidistribution of $2^n\theta$, counting sign patterns in $\prod\cos(a_kx)$, fixed point plus inverse-function integration with nasty limits, max/min of trig functions over $[0,\pi]$, asymptotics feeding into a floor. Answers can be ugly but are always exact closed forms. |

---

## 4. Technique frequency

These are estimates from the ~570 problems read. The live-round column covers ~230 problems from 2022–2026; the qualifier column covers ~340 problems from 2010–2026. A problem can count under more than one technique.

| Technique | Qualifier (2016–26) | Qualifier (2010–13) | Live rounds (2022–26) | Notes |
|---|---|---|---|---|
| Standard machinery (partial fractions, trig powers, IBP, trig/Euler sub, reduction) | ~30% | ~70% | ~20% | Live: mostly RS and tiebreakers ($\int\sec^5x$, $\int\frac{dx}{x^8-x^6}$) |
| "Spot the derivative" / reverse product–quotient–chain rule | ~25% | ~10% | ~12% | $e^x(f+f')$, $\frac{f'g-fg'}{g^2}$, $\frac{d}{dx}[\sin(\sin x)\cos(\cos x)]$ |
| Algebraic/trig identity that collapses the integrand | ~15% | ~5% | ~8% | $a^3+b^3+c^3-3abc$, telescoping products, $\prod\frac1{1+x^{2^k}}$ |
| Symmetry (odd/even, King $x\to a+b-x$, $x\to1/x$, $f(x)+f(-x)$) | ~12% | ~5% | ~10% | $\int\frac{e^{-x^2}}{1+e^{2x}}$, $\int_{1/2}^{2}\frac{x^8}{\dots}$ |
| Floor/ceil/frac/abs/max/min/sign (piecewise counting) | ~10% | ~2% | **~22%** | The single most characteristic modern MIT device |
| Infinite nested expressions → fixed point (often + inverse-function integration) | ~5% | ~1% | ~7% | Radicals, continued fractions, towers, iterated $\log$, $\sin$, abs |
| Series ↔ integral, zeta/Bose–Fermi values | ~5% | 0% | ~9% | $\int\frac{x^3}{e^x+1}=\frac{7\pi^4}{120}$, $\int_0^{1/2}\frac{\log(1-x)}x$ |
| Product-to-sum / Fourier orthogonality / Dirichlet–Fejér kernels / sign-pattern counting | ~5% | ~4% | ~8% | $\int\prod\cos(p_kx)$, $\frac{\sin(23x)}{\sin x}$ |
| Limits of integrals (Laplace, delta, Riemann sum, $L^\infty$/$n$-th root, DCT) | ~1% | 0% | ~8% | QF and later |
| Gamma/Beta/Gaussian moments | ~4% | ~2% | ~5% | $\int(80x^3-\dots)e^{-x}=0$, $\int x^{1/3}(1-x)^{2/3}$ |
| Glasser / Boole / argument-principle level-set integrals | 0% | 0% | ~4% | Almost exclusively SF/F and RS closers |
| Feynman / Frullani / Laplace transform / Dirichlet integral | ~1% | 0% | ~4% | $\int\frac{e^{-2x}\sin3x}x$, $\int\frac{\sin^3x}x$ |
| Polynomial structure (Chebyshev $x=2\cos\theta$, determinants, cyclotomic factoring) | ~1% | 0% | ~5% | $((x^2-2)^2-2)^2\cdots$ |
| Stieltjes / set-cardinality / exotic notation | 0% | 0% | ~2% | $\int x^2\,d\{x+\frac12\}$, $\lvert\{\lfloor\sin x\rfloor,\dots\}\rvert$ |

Answer types:
- About 45% of qualifier items are indefinite integrals. In live rounds it is about 30%, falling to about 20% in SF/F.
- Definite answers skew toward clean values: integers, a year number, $\pi$-multiples, $\log 2$, $\pi^2/6$-type.

---

## 5. Flavor / stylistic signature

1. **The year is in the problem.** Expect 2022–2026, 1013 (=2026/2), 2024!, $2025e$, $2027\cdot2026\cdot2025$, and "2023 (1−)'s".
   - Sometimes the year is irrelevant (it appears only as an exponent).
   - Sometimes it determines the answer through parity or mod 3 (e.g. the 2023-level continued fraction collapses because the Möbius map $x\mapsto1-1/x$ has period 3).
2. **Deceptive bulk.** Long, symmetric-looking integrands that simplify exactly:
   - nine-factor $\prod\cos(p x)$;
   - rational functions in $2026+2x-x^2$;
   - 2026 nested absolute values;
   - $\log(82+2(\cos x\sqrt{81-\sin^2x}-\sin^2x))$.
3. **Integral-adjacent problems.** Several common forms:
   - limits of integrals, or a $\lim_{n\to\infty}$ outside;
   - $\max$ over permutations of nested-integral limits;
   - **sums of integrals** ($\sum_{n\ge2}\int_0^\infty\cdots$);
   - integrals *inside* a floor or $\log_{10}$;
   - Riemann–Stieltjes $\int x^2\,d\{x+\frac12\}$;
   - integrals whose bounds are themselves integrals (2026 RS4: a 7-level tower of $\int x\,dx$).
4. **Notation quirks.**
   - $\log$ means $\ln$.
   - $\{x\}$ is the fractional part, but braces can also mean a **set** (2024 QF3P1 takes its cardinality).
   - $\lfloor\cdot\rfloor$/$\lceil\cdot\rceil$ are freely composed ($\lfloor\lceil x\rceil\rfloor$, $\{\lfloor x\rfloor\}$).
   - $\max_{a\in\{0,1\}}$ appears inside the integrand.
   - Underbraces count repetitions ("$n$ squares", "2026 $x$'s", "$n$ logs").
   - Answers are often given without absolute values. Inverse hyperbolic functions (arcsinh, arctanh) are used freely in answers.
5. **Answer forms.**
   - Indefinite answers are compact, "designed" antiderivatives: $\arctan(\sin x+\cos x)$, $x-\log x$, $\frac16(3\cos x+4\sin x)^{2/3}e^{x/2}\cdot\frac{6}{25}\cdot\ldots$
   - Definite answers combine exactly one or two "constants of nature": $\pi$, $\log 2$, $\sqrt3$, $\pi^2$, $e$.
   - Large exact integers are popular: 1001000, 59730, 24997500, 6144.
6. **Piecewise worlds.**
   - $\max(x,x^2,x^3)$, $\min(2x,\frac{5-x}{2})$, and signs $\frac{|f|}{f}$.
   - $\min\max\min$ over Boolean parameters.
   - $\max_n(\dots)$ of sawtooth functions.
7. **Two-minute "pattern templates" recur:**
   - $\int_0^\infty P(x)e^{-x}dx=0$ with a polynomial engineered so the Gamma moments cancel (2022, 2024).
   - Chebyshev iterates $((x^2-2)^2-2)\cdots$ on $[-2,2]$ (2022, 2023, 2026).
   - $\int\frac{\cos\cdot\cos\cdots}{\ }$ and $\prod\cos$ sign counting (2023, 2025, 2026).
   - Gaussian with a rational weight (2024, 2025).
   - Glasser rational-shift integrals (2023, 2024, 2026).

---

## 6. Shock factor: looks vs reality

**Looks terrifying, collapses:**
- **2026 RS19.** $\int_0^1\frac{1+((2026+2x-x^2)^2-2)(2026+4x-4x^2)^2}{(2025+2x-x^2)(2027+2x-x^2)(2025+4x-4x^2)(2027+4x-4x^2)}dx=1$.
  - Let $A=2026+2x-x^2$ and $B=2026+4x-4x^2$. The integrand is $1+\frac1{B^2-1}-\frac1{A^2-1}$.
  - $B(x)=A(2x)$, and $A$ is symmetric about $x=1$, so the two correction terms integrate to the same value and cancel.
- **2026 SF2P3.** $\int_0^\pi\prod_{p\in\{2,3,5,\dots,23\}}\cos(px)\,dx=\frac{5\pi}{256}$. Expand the product and count the sign choices with $\pm2\pm3\pm\cdots\pm23=0$.
- **2025 SF1P2.** $\int_{-\pi}^{\pi}\log\big(82+2(\cos x\sqrt{81-\sin^2x}-\sin^2x)\big)dx=2\pi\log 80$.
- **2024 SF1P1.** $\int_{-\infty}^{\infty}\frac{(x^3-4x)\sin x+(3x^2-4)\cos x}{(x^3-4x)^2+\cos^2x}dx=-3\pi$. It is $\frac{d}{dx}\arctan\frac{x^3-4x}{\cos x}$ summed over branches.
- **2023 RS4.** A 2023-level continued fraction $1-\frac1{1-\frac1{\ddots 1-\frac1x}}$ equals $1-\frac1x$ because $T(x)=1-1/x$ has $T^3=\mathrm{id}$.
- **2022 F1.** $\int\sqrt{(\sin20x+3\sin21x+\sin22x)^2+(\cos20x+3\cos21x+\cos22x)^2}\,dx=3x+2\sin x$. The square root is $|e^{20ix}+3e^{21ix}+e^{22ix}|=3+2\cos x$.
- **2026 Q4.** 2026 nested absolute values. The integrand is $2026x$ on $[0,1]$ and $0$ on $[-1,0]$.
- **2023 RS18.** $\int_0^\infty\prod\frac{x+2k-1}{x+2k}dx=0$. The infinite product is identically 0.

**Looks easy, is a trap:**
- **2014 Q20.** $\int_0^{5\pi/2}\frac{dx}{2+\cos x}=\frac{7\sqrt3\pi}{9}$. Naive Weierstrass gives a wrong value because $\tan(x/2)$ jumps at $\pi$.
- **2026 RS9.** $\int_0^\pi\frac{|S|}{S}$ with $S=\sum_{k=1}^4\sin kx$. It looks like "= π". The answer is $2\pi/5$ because of the sign changes at $2\pi/5$, $\pi/2$ and $4\pi/5$.
- **2025 RS8.** $\int_0^{2\pi}|\sin x+\tfrac12|dx=2\sqrt3+\frac\pi3$, not $\pi$.
- **2026 SF1P4.** $\lfloor\int_0^2 100(\sqrt{-4x^2+8x+16}-\sqrt{-x^2-2x+9})dx\rfloor=400$. The integral is *exactly* 4, so a sloppy numeric estimate risks 399.
- **2026 Q16.** $\sqrt{\frac{\cos x\cot x\csc x}{\sin x\tan x\sec x}}=|\cot x|$. The official answer $-x-\cot x$ treats the root as $\cot^2x$ under the root, i.e. $\int \cot^2 x$. The square root is a decoy.
- **2025 QF2P3.** $\int_1^{2025}\left(\left\lceil\frac{2025}{\lfloor x\rfloor}\right\rceil-\left\lfloor\frac{2025}{\lceil x\rceil}\right\rfloor\right)dx=4034$. Without the outer ceil/floor it would telescope to 2024. The extra brackets change everything.

---

## 7. Representative problem bank (60 problems)

Columns: **D** = difficulty 1–10; **T** = estimated time for a strong competitor (pre-calibration: MIT 2023–2025 live results put real times at about 2.1× T; the skills use the calibrated scale, `integral-timing` → Calibration and recalibration).

Verification marks: ✔ = numerically or symbolically verified by me; ○ = official answer, checked by reasoning only.

Round codes: Q = qualifier, RS = Regular Season, QF = Quarterfinal, SF = Semifinal, F = Final, TB = tiebreaker.

### Qualifier tier

| # | Year/Rd | Problem | Answer | Technique | D | T | Key idea | ✓ |
|---|---|---|---|---|---|---|---|---|
| 1 | 2011 Q2 | $\int (2\ln x+\ln^2x)\,dx$ | $x\ln^2x$ | reverse product rule | 1 | 10 s | $(x\ln^2x)'=\ln^2x+2\ln x$ | ○ |
| 2 | 2012 Q9 | $\int_1^{2011}\frac{\sqrt x}{\sqrt{2012-x}+\sqrt x}dx$ | $1005$ | King's rule | 2 | 20 s | $f(x)+f(2012-x)=1$ | ○ |
| 3 | 2014 Q20 | $\int_0^{5\pi/2}\frac{dx}{2+\cos x}$ | $\frac{7\sqrt3\pi}{9}$ | Weierstrass + periodicity | 4 | 60 s | full period $2\pi/\sqrt3$ plus $\int_0^{\pi/2}$; beware the $\tan(x/2)$ jump | ✔ |
| 4 | 2017 Q18 | $\int_0^{\pi/2}\frac{dx}{1+\tan^{2017}x}$ | $\frac\pi4$ | King's rule | 2 | 15 s | $f(x)+f(\frac\pi2-x)=1$ | ○ |
| 5 | 2018 Q13 | $\int\frac{2017x^{2016}+2018x^{2017}}{1+x^{4034}+2x^{4035}+x^{4036}}dx$ | $\arctan(x^{2018}+x^{2017})$ | spot $u'/(1+u^2)$ | 3 | 30 s | denominator is $1+(x^{2017}+x^{2018})^2$ | ○ |
| 6 | 2019 Q12 | $\lim_{n\to\infty}\int_{-\infty}^{\infty}e^{-x^{2n}}dx$ | $2$ | limit / DCT | 2 | 20 s | integrand → indicator of $[-1,1]$ | ○ |
| 7 | 2023 Q8 | $\int_0^{2\pi}\lfloor 2023\sin x\rfloor dx$ | $-\pi$ | floor symmetry | 3 | 30 s | $\lfloor y\rfloor+\lfloor -y\rfloor=-1$ a.e.; pair $x\leftrightarrow x+\pi$ | ○ |
| 8 | 2023 Q10 | $\int\big[(1-x)^3+(x-x^2)^3+(x^2-1)^3-3(1-x)(x-x^2)(x^2-1)\big]dx$ | $0$ | identity collapse | 2 | 20 s | $a+b+c=0\Rightarrow a^3+b^3+c^3=3abc$ | ○ |
| 9 | 2023 Q17 | $\int_0^1\prod_{k\ge0}\frac1{1+x^{2^k}}dx$ | $\frac12$ | telescoping product | 3 | 30 s | $\prod(1+x^{2^k})=\frac1{1-x}$ | ○ |
| 10 | 2024 Q2 | $\int\frac{(x-1)^{\log(x+1)}}{(x+1)^{\log(x-1)}}dx$ | $x$ | log identity | 2 | 15 s | $a^{\log b}=b^{\log a}$, so the integrand is 1 | ○ |
| 11 | 2024 Q6 | $\int\frac{\cos x+\cot x+\csc x+1}{\sin x+\tan x+\sec x+1}dx$ | $\log\sin x$ | trig collapse | 3 | 30 s | ratio $=\cot x$ (multiply through by $\sin x\cos x$) | ○ |
| 12 | 2025 Q6 | $\int_0^{2\pi}\sin x\cos x\tan x\cot x\sec x\csc x\,dx$ | $2\pi$ | identity | 1 | 5 s | product $\equiv1$ a.e. | ○ |
| 13 | 2025 Q4 | $\int_1^{e^e}\frac{\log(x^{\log(x^x)})}{x^2}dx$ | $\frac{e^3}{3}$ | log algebra | 2 | 25 s | integrand $=\frac{\log^2x}{x}$ | ○ |
| 14 | 2026 Q4 | $\int_{-1}^{1}\underbrace{|x+|x+\cdots+|x+|x||\cdots||}_{2026\ x\text{'s}}dx$ | $1013$ | nested abs | 3 | 40 s | equals $2026x$ for $x\ge0$ and $0$ for $x<0$ | ✔ |
| 15 | 2026 Q12 | $\int_0^1\sqrt{x^2+x+\sqrt{x^2+x+\sqrt{\cdots}}}\,dx$ | $\frac32$ | fixed point | 2 | 20 s | $y^2-y=x^2+x\Rightarrow y=x+1$ | ○ |
| 16 | 2026 Q15 | $\int_0^{1000}\big(\lfloor\lceil x\rceil\rfloor+\lceil\lfloor x\rfloor\rceil+\lfloor\{x\}\rfloor+\{\lfloor x\rfloor\}+\lceil\{x\}\rceil+\{\lceil x\rceil\}\big)dx$ | $1001000$ | floor soup | 3 | 45 s | a.e. it equals $\lceil x\rceil+\lfloor x\rfloor+1=2\lfloor x\rfloor+2$ | ✔ |
| 17 | 2026 Q17 | $\int_{-\infty}^{\infty}\frac{e^{-x^2}}{1+e^{2x}}dx$ | $\frac{\sqrt\pi}{2}$ | $f(x)+f(-x)$ | 2 | 20 s | $\frac1{1+e^{2x}}+\frac1{1+e^{-2x}}=1$ | ✔ |
| 18 | 2026 Q20 | $\int_0^{\pi/2}\cos^2\!\big(\tfrac\pi2\cos^2(\tfrac\pi2\cos^2x)\big)dx$ | $\frac\pi4$ | nested King's rule | 4 | 60 s | $A(x)=\cos^2(\frac\pi2\cos^2x)$ satisfies $A(\frac\pi2-x)=1-A(x)$ | ✔ |
| 19 | 2026 Q3 | $\int_0^{2026}\left\{\frac{\lfloor x\rfloor}{3}\right\}dx$ | $675$ | floor counting | 2 | 30 s | cycle $0,\frac13,\frac23$ repeated; $2026=3\cdot675+1$ | ✔ |

### Regular Season (2-minute)

| # | Year/Rd | Problem | Answer | Technique | D | T | Key idea | ✓ |
|---|---|---|---|---|---|---|---|---|
| 20 | 2022 RS16 | $\int_0^{10}\lceil x\rceil\max_{k\in\mathbb Z_{\ge0}}\frac{x^k}{k!}dx$ | $\frac{10^{10}}{9!}$ | piecewise + telescoping | 5 | 90 s | max at $k=\lfloor x\rfloor$; integrand $=\frac{d}{dx}\frac{x^n}{(n-1)!}$ on $(n-1,n)$; telescopes | ✔ |
| 21 | 2022 RS14 | $\sum_{n\ge2}\int_0^\infty\frac{(x-1)x^n}{1+x^n+x^{n+1}+x^{2n+1}}dx$ | $\frac\pi2-1$ | factor + sum swap | 5 | 2 min | denominator $(1+x^n)(1+x^{n+1})$; partial fractions telescope in $n$ | ✔ |
| 22 | 2023 RS4 | $\int 1-\cfrac{1}{1-\cfrac{1}{\ddots\,1-\frac1x}}\,dx$ (2023 "1−"s) | $x-\log x$ | Möbius period 3 | 4 | 60 s | $T(x)=1-\frac1x$, $T^3=\mathrm{id}$, $2023\equiv1\pmod 3$ | ○ |
| 23 | 2023 RS13 | $\int_0^{\pi/2+1}\sin(x-\sin(x-\sin(x-\cdots)))dx$ | $\frac32$ | fixed point + inverse function | 5 | 90 s | $y=\sin(x-y)\Rightarrow x=y+\arcsin y$; $\int y\,dx$ by parts | ✔ |
| 24 | 2023 RS15 | $\int_{-\infty}^{\infty}\frac{\frac1{(x-1)^2}+\frac3{(x-3)^4}+\frac5{(x-5)^6}}{1+\left(\frac1{x-1}+\frac1{(x-3)^3}+\frac1{(x-5)^5}\right)^2}dx$ | $3\pi$ | $-g'/(1+g^2)$ over branches | 5 | 90 s | $-\arctan g$ jumps: $\frac\pi2+\pi+\pi+\frac\pi2$ | ○ |
| 25 | 2023 RS17 | $\int_0^5(-1)^{\lfloor x\rfloor+\lfloor x/\sqrt2\rfloor+\lfloor x/\sqrt3\rfloor}dx$ | $8\sqrt2+6\sqrt3-21$ | sign counting | 5 | 2 min | merge breakpoints $\{k,k\sqrt2,k\sqrt3\}$ | ✔ |
| 26 | 2023 RS19 | $\int_0^{\pi/2}\frac{\sin 23x}{\sin x}dx$ | $\frac\pi2$ | Dirichlet kernel | 3 | 40 s | $\frac{\sin(2m+1)x}{\sin x}=1+2\sum\cos 2kx$ | ✔ |
| 27 | 2024 RS10 | $\int_0^{10}\lfloor x\lfloor x\rfloor\rfloor dx$ | $303$ | floor counting | 4 | 90 s | on $[k,k+1)$: $\int\lfloor kx\rfloor=k^2+\frac{k-1}{2}$ | ✔ |
| 28 | 2024 RS12 | $\int_1^3\cfrac{1+\frac{1+\cdots}{x+\cdots}}{x+\frac{1+\cdots}{x+\cdots}}dx$ | $\sqrt2-1+\log(1+\sqrt2)$ | fixed point | 5 | 2 min | $y=\frac{1+y}{x+y}\Rightarrow y^2+(x-1)y-1=0$ | ✔ |
| 29 | 2024 RS20 | $\int_0^\infty(80x^3-60x^4+14x^5-x^6)e^{-x}dx$ | $0$ | Gamma moments | 2 | 30 s | $80\cdot3!-60\cdot4!+14\cdot5!-6!=0$ | ✔ |
| 30 | 2025 RS6 | $\int_{-2}^{2}\max(x,x^2,x^3)dx$ | $\frac{83}{12}$ | piecewise | 2 | 40 s | $x^2$ on $[-2,1]$, $x^3$ on $[1,2]$ | ✔ |
| 31 | 2025 RS14 | $\int\big(\sin x\sin(\sin x)\sin(\cos x)+\cos x\cos(\sin x)\cos(\cos x)\big)dx$ | $\sin(\sin x)\cos(\cos x)$ | reverse product rule | 3 | 30 s | differentiate $\sin(\sin x)\cos(\cos x)$ | ○ |
| 32 | 2025 RS17 | $\int_0^{7/2}\sqrt{x+\frac1{\sqrt{x+\frac1{\sqrt{x+\cdots}}}}}\,dx$ | $\frac{14}{3}+\log2$ | fixed point + inverse function | 5 | 2 min | $y^2=x+\frac1y\Rightarrow x=y^2-\frac1y$; $y$ goes from 1 to 2 | ✔ |
| 33 | 2025 RS19 | $\int_0^{\pi/2}\cos3x\cos5x\cos7x\,dx$ | $\frac{14}{45}$ | product-to-sum | 3 | 60 s | sum of four cosines with frequencies 1, 9, 5, 15 | ✔ |
| 34 | 2026 RS9 | $\int_0^\pi\frac{|\sin x+\sin2x+\sin3x+\sin4x|}{\sin x+\sin2x+\sin3x+\sin4x}dx$ | $\frac{2\pi}5$ | sign function | 4 | 60 s | $S=\frac{\sin2x\sin(5x/2)}{\sin(x/2)}$; sign changes at $\frac{2\pi}5,\frac\pi2,\frac{4\pi}5$ | ✔ |
| 35 | 2026 RS12 | $\int_{1/2}^{2}\frac{x^8}{x^8-x^6+x^4-x^2+1}dx$ | $\frac32$ | $x\to1/x$ | 4 | 60 s | averaged integrand $=\frac12(1+x^{-2})$ since $x^{10}+1=(x^2+1)(\cdots)$ | ✔ |
| 36 | 2026 RS17 | $\int_0^1\sin((x-1)(5x-1))\sin(x(3x-2))dx$ | $0$ | product-to-sum + completing the square | 4 | 90 s | both cosines reduce to $\frac12\int_{-1}^1\cos(2u^2-1)du$ | ✔ |
| 37 | 2026 RS18 | $\int_{1/4}^{\sqrt2}\frac{dx}{x(x^{x^{x^{\cdots}}}\log x-1)}$ | $-\frac32$ | power tower, change variable | 6 | 2 min | $y=x^y$: $\frac{dx}x=d\frac{\log y}{y}$ gives $-\frac{dy}{y^2}$, $y\in[\frac12,2]$ | ✔ |
| 38 | 2026 RS19 | (see §6) rational function in $2026+2x-x^2$, $2026+4x-4x^2$ | $1$ | algebra + substitution symmetry | 6 | 2 min | $1+\frac1{B^2-1}-\frac1{A^2-1}$ with $B(x)=A(2x)$ | ✔ |

### Quarterfinal (2–3 min)

| # | Year/Rd | Problem | Answer | Technique | D | T | Key idea | ✓ |
|---|---|---|---|---|---|---|---|---|
| 39 | 2022 QF2P3 | $\lim_{n\to\infty}\sqrt[n]{\int_0^2(1+6x-7x^2+4x^3-x^4)^n dx}$ | $3$ | $L^n\to L^\infty$ | 4 | 60 s | answer = max of the polynomial on $[0,2]$ | ✔ |
| 40 | 2022 QF3P2 | $\int_0^\infty\left\lceil\frac1{\lceil x\rceil-x}\right\rceil^{-\lceil x\rceil}dx$ | $\frac{\pi^2}6-1$ | floor + double series | 6 | 3 min | $\sum_k\sum_{m\ge2}\frac{m^{-k}}{m(m-1)}=\sum_m\frac1{m(m-1)^2}$ | ✔ |
| 41 | 2023 QF3P2 | $\int_0^\infty\operatorname{sech}^2(x+\tan x)dx$ | $1$ | Glasser's master theorem | 6 | 2 min | $\tan x=-\sum\frac1{x-(k+\frac12)\pi}$; full line gives $\int\operatorname{sech}^2=2$, halve by oddness | ○ |
| 42 | 2024 QF2P2 | $\int_0^1\frac{\log(1+x^2+x^3+x^4+x^5+x^6+x^7+x^9)}{x}dx$ | $\frac{13\pi^2}{144}$ | cyclotomic factoring | 7 | 3 min | write as $\prod(1-x^a)^{\pm1}$; $\int_0^1\frac{\log(1-x^k)}x=-\frac{\pi^2}{6k}$ | ✔ |
| 43 | 2024 QF3P1 | $\int_0^{2\pi}\big|\{\lfloor\sin x\rfloor,\lfloor\cos x\rfloor,\lfloor\tan x\rfloor,\lfloor\cot x\rfloor\}\big|dx$ | $\frac{11\pi}{2}$ | set cardinality | 5 | 2 min | octant-by-octant count of distinct values | ✔ |
| 44 | 2024 QF-TB2 | $\lim_{t\to\infty}\int_0^2 x^{-2024t}\prod_{n=1}^{2024}\sin(nx^t)dx$ | $2024!$ | pointwise limit | 5 | 90 s | on $(0,1)$, $\sin(nx^t)\sim nx^t$; on $(1,2)$ it tends to 0 | ○ |
| 45 | 2025 QF2P1 | $\lim_{A\to\infty}\int_{-\infty}^{\infty}\frac{A}{A^2(x^3-3x)^2+1}dx$ | $\frac{2\pi}3$ | Dirac delta | 5 | 90 s | $\pi\sum_{f(r)=0}\frac1{|f'(r)|}=\pi(\frac13+\frac16+\frac16)$ | ✔ |
| 46 | 2025 QF3P3 | $\int_0^{2\pi}\Big(\sum_{n\ge0}\frac{\cos(2^nx)}{2^n}\Big)^2dx$ | $\frac{4\pi}3$ | Parseval | 4 | 60 s | lacunary, so orthogonal: $\pi\sum4^{-n}$ | ✔ |
| 47 | 2025 QF4P1 | $\int_{x=0}^{x=10}x^2\,d\{x+\tfrac12\}$ | $\frac56$ | Riemann–Stieltjes | 6 | 2 min | $d\{u\}=dx-d\lfloor u\rfloor$: $\frac{1000}3-\sum_{k=1}^{10}(k-\frac12)^2$ | ✔ |
| 48 | 2026 QF3P2 | $\int_1^\infty\frac{(-1)^{\lfloor x\rfloor+\lfloor x/2\rfloor+\lfloor x/3\rfloor+\cdots}}{x^2}dx$ | $1-\frac{\pi^2}6$ | number theory + series | 7 | 3 min | $\sum_k\lfloor n/k\rfloor=\sum_{m\le n}d(m)\equiv\lfloor\sqrt n\rfloor\pmod 2$ | ✔ |
| 49 | 2026 QF4P2 | $\int_0^\infty\frac{4\cos 4x}{x^4+4}dx$ | $\frac{\pi}{2e^4}(\sin4+\cos4)$ | residues / known transform | 6 | 3 min | $x^4+4=(x^2+2x+2)(x^2-2x+2)$; poles at $\pm1+i$ | ✔ |

### Semifinal & Final (4–5 min)

| # | Year/Rd | Problem | Answer | Technique | D | T | Key idea | ✓ |
|---|---|---|---|---|---|---|---|---|
| 50 | 2022 SF2P3 | $\int_{-\infty}^{\infty}\frac{dx}{x^2-2x\cot x+\csc^2x}$ | $\pi$ | Glasser | 6 | 2 min | denominator $=1+(x-\cot x)^2$, and $\cot x=\sum\frac1{x-k\pi}$ | ✔ |
| 51 | 2022 F1 | $\int\sqrt{(\sin20x+3\sin21x+\sin22x)^2+(\cos20x+3\cos21x+\cos22x)^2}\,dx$ | $3x+2\sin x$ | complex modulus | 4 | 90 s | $|e^{20ix}(1+3e^{ix}+e^{2ix})|=|3+2\cos x|$ | ○ |
| 52 | 2022 F5 | $\left\lfloor\log_{10}\int_{2022}^\infty10^{-x^3}dx\right\rfloor$ | $-2022^3-8$ | asymptotics | 7 | 4 min | $\approx\frac{10^{-a^3}}{3a^2\ln10}$; $\log_{10}(3\cdot2022^2\ln10)\approx7.45$ | ○ |
| 53 | 2023 F2 | $\int_0^\pi\Big(\frac{\sin2x\sin3x\sin5x\sin30x}{\sin x\sin6x\sin10x\sin15x}\Big)^2dx$ | $7\pi$ | Dirichlet-kernel algebra | 8 | 5 min | the ratio is a trig polynomial; Parseval counts its coefficients | ✔ |
| 54 | 2023 F4 | $\left\lfloor10^{20}\int_2^\infty\frac{x^9}{x^{20}-48x^{10}+575}dx\right\rfloor$ | $10^{16}+\frac{10^{10}-1}{3}+\frac{10^4}5=10000003333335333$ | sub $u=x^{10}$ + expansion | 8 | 5 min | $\frac1{20}\log\frac{u-23}{u-25}$ at $u=1024$, then a series in $1/1024$ | ○ |
| 55 | 2023 F5 | $\int_0^1\Big(\sum_{n\ge1}\frac{\lfloor2^nx\rfloor}{3^n}\Big)^2dx$ | $\frac{27}{32}$ | binary digits / self-similarity | 8 | 5 min | write in terms of binary digits; independent bits | ✔ |
| 56 | 2024 F3 | $\int_{-\infty}^{\infty}\frac{dx}{x^4+x^3+x^2+x+1}$ | $\frac{\sqrt{10+2\sqrt5}}{5}\pi$ | residues at 5th roots of unity | 7 | 4 min | $\frac{1-x}{1-x^5}$; residues at $e^{2\pi i/5},e^{4\pi i/5}$ | ✔ |
| 57 | 2024 F4 | $\int_{-1/3}^{1}\Big(\sqrt[3]{1+\sqrt{1-x^3}}+\sqrt[3]{1-\sqrt{1-x^3}}\Big)dx$ | $\frac{14}9+\frac23\log2$ | Cardano / inverse function | 8 | 5 min | $y^3-3xy-2=0$ (since $ab=x$), so $x=\frac{y^3-2}{3y}$; integrate inverse | ✔ |
| 58 | 2025 F2 | $\int_0^\infty\frac{dx}{(x+1+\lfloor2\sqrt x\rfloor)^2}$ | $\frac{2\pi^2}3-\frac{73}{12}$ | floor + series | 8 | 5 min | on $[\frac{k^2}4,\frac{(k+1)^2}4)$, sum closed forms in $\zeta(2)$ | ✔ |
| 59 | 2025 F5 | $\int_0^1\Big(\sqrt{\frac1{4x^2}+\frac1x-x}-\sqrt{\frac{x^4}4-x+1}-\frac1{2x}\Big)dx$ | $-\frac16$ | inverse-function pairing | 8 | 5 min | the two radicals are inverse curves of each other on $[0,1]$ (area swap) | ✔ |
| 60 | 2026 SF1P1 | $\lim_{n\to\infty}\int_0^\infty\sqrt n\Big(\frac{e^{x-1}}{x^x}\Big)^n dx$ | $\sqrt{2\pi}$ | Laplace's method | 6 | 2 min | $\phi=x-1-x\log x$, max at $x=1$, $\phi''(1)=-1$ | ✔ |
| 61 | 2026 SF2P1 | $\lim_{n\to\infty}\int_{-2}^{2}\big(\underbrace{(\cdots((x^2-2)^2-2)^2\cdots-2)}_{n\text{ squares}}\big)^4dx$ | $24$ | Chebyshev + equidistribution | 7 | 3 min | $x=2\cos\theta$ gives $2\cos(2^n\theta)$; average of $16\cos^4=6$, times $\int_0^\pi 2\sin\theta\,d\theta=4$ | ✔ |
| 62 | 2026 SF2P2 | $\int_{-\infty}^{\infty}\left\lfloor\sqrt{\left|\frac{(x-1)(x+1)}{(x-2)x(x+2)}\right|}\right\rfloor dx$ | $\frac{\pi^2}3$ | Boole's theorem | 8 | 4 min | $r=\frac{1/4}{x}+\frac{3/8}{x-2}+\frac{3/8}{x+2}$; $\mathrm{meas}\{|r|\ge t\}=\frac2t$; $\sum_k\frac2{k^2}$ | ✔ |
| 63 | 2026 SF2P3 | $\int_0^\pi\cos2x\cos3x\cos5x\cos7x\cos11x\cos13x\cos17x\cos19x\cos23x\,dx$ | $\frac{5\pi}{256}$ | sign-pattern counting | 6 | 3 min | $\frac{\pi}{2^9}\cdot\#\{\pm2\pm3\cdots\pm23=0\}$, which is 10 patterns | ✔ |
| 64 | 2026 F1 | $\lim_{n\to\infty}\int_0^1\sum_{k=1}^n\frac{dx}{nx^2+kx+n}$ | $\frac{5\pi^2}{72}$ | Riemann sum → double integral | 8 | 5 min | $\int_0^1\!\int_0^1\frac{dt\,dx}{x^2+tx+1}$; swap order, then $\arctan$ identities | ✔ |
| 65 | 2026 F3 | $\lim_{n\to\infty}\int_0^{2026}\underbrace{\log_{\sqrt2}(x+\log_{\sqrt2}(x+\cdots\log_{\sqrt2}(x+2026)\cdots))}_{n\text{ logs}}dx$ | $44806-\frac{4088}{\log2}$ | fixed point + inverse function | 8 | 5 min | $x=2^{y/2}-y$; $y$ runs $4\to22$ ($2^{11}-22=2026$) | ✔ |
| 66 | 2026 F4 | $\int_0^{1/4}\Big(\big\lfloor\sqrt[4]{\tfrac1x-4}\big\rfloor^2+\big\lfloor\sqrt[4]{\tfrac1x-4}\big\rfloor\Big)dx$ | $\frac34$ | level-set telescoping | 7 | 4 min | $k^2+k$ jumps by $2k$ at $x=\frac1{k^4+4}$; $\frac{2k}{k^4+4}$ telescopes (Sophie Germain) | ✔ |
| 67 | 2026 F5 | $\int_{-\infty}^{\infty}\Big(\big(\tfrac1{x-2}+\tfrac3{x-4}+\tfrac5{x-6}\big)^{-2}+1\Big)^{-1}dx$ | $9\pi$ | Boole's theorem | 8 | 5 min | integrand $=\phi(|g|)$, $\phi(t)=\frac{t^2}{1+t^2}$; $\mathrm{meas}\{|g|>t\}=\frac{18}t$; $18\int_0^\infty\frac{2\,dt}{(1+t^2)^2}=9\pi$ | ✔ |

The bank has 67 entries, a few more than the 60 requested, so that every year and round type is covered.

Notes and uncertainties:
- #18: the official key gives $\pi/4$. It is verified numerically and by the pairing argument.
- #40: the 2022 slide shows exactly the expression above. I verified it numerically to $5\times10^{-8}$, with the error coming from series truncation.
- #41: plain numerical quadrature struggles near the poles of $\tan x$. The value 1 rests on Glasser's theorem.
- #52 and #54 are official answers. I did not fully reproduce the asymptotic expansions.
- The Tech's 2025 report says the deciding 5th final integral had answer "0". The official 2025 Finals P5 answer is $-\frac16$. This is unresolved: either the slide order differs from the order played, or the reporter erred.

---

## 8. Sources

- Official site (format, results, all PDFs): https://math.mit.edu/~yyao1/integrationbee.html
  - Past results 2016–2025: https://math.mit.edu/~yyao1/pastresults.html
  - PDFs: `https://math.mit.edu/~yyao1/pdf/qualifying_round_{2010..2026}_{test,answers}.pdf` (no 2021) and `https://math.mit.edu/~yyao1/pdf/{2022..2026}_{regular_season,quarterfinal,semifinal,finals}.pdf`
  - YouTube recordings: 2026 https://www.youtube.com/playlist?list=PLL2kM_tcSHFpIyu21Nb_PNtvdVDKSeqtz ; 2025 https://www.youtube.com/playlist?list=PLL2kM_tcSHFoP0f9_vSBwp-Ahyx-8OUTz ; 2024 https://www.youtube.com/playlist?list=PLL2kM_tcSHFoZLE5s5WNwYROcefFdexle ; 2023 https://www.youtube.com/playlist?list=PLL2kM_tcSHFryncBkm_hGdfCCXxBWOccx
- 2011/2012 organizer page (old bracket rules and time limits): https://web.mit.edu/abhinavk/www/integrationbee/index.html
- 2013 and 2014 organizer pages (Watson), via the Wayback Machine:
  - http://web.archive.org/web/2014/http://math.mit.edu/~sswatson/integrationbee2013.html
  - http://web.archive.org/web/20140210102308/http://math.mit.edu:80/~sswatson/integrationbee.html
- The Tech, "MIT Integration Bee Hosts 44th Annual Competition" (Feb 6, 2025): https://thetech.com/2025/02/06/44th-integration-bee (2025 statistics, scoring, round structure)
- Wikipedia, "Integration Bee" (founding by Andy Bernoff in 1981): https://en.wikipedia.org/wiki/Integration_Bee
- Boston Globe, "An integral part of MIT life" (Jan 20, 2012): https://www.bostonglobe.com/metro/2012/01/20/mit-math-competition-creates-bmoc/trfE61Cv1V4F3LvWr0eqaL/story.html (cited, not read in full)

**Gaps:**
- Live-round problems before 2022 are not officially archived. The only pre-2022 live examples are the six on the 2013/2014 pages.
- No useful AoPS or Reddit threads specific to the MIT bee turned up in searches.
- YouTube videos were not transcribed.
