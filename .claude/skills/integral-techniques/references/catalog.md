# Technique catalog (full entries)

Each entry lists: **Lvl** (HS / C / K), **Time** (live, strong solver), **Recognize** (the cue a
contestant sees), **Method**, **Examples** with answers, and **Generate** (how to build a new
problem on it) plus **Pitfalls** where relevant. Answers omit +C. Unless marked otherwise,
examples were numerically verified in `research/techniques-and-construction.md`. Examples
attributed to a contest (MIT 2025 Q7, Putnam 1980 A3, ...) are **known problems: use them for
calibration only, never as database entries** (see the originality rule in `integral-construction`).

Constants: G = Catalan 0.91597, γ = Euler–Mascheroni 0.57722, ζ(3) = 1.20206, φ = (1+√5)/2.

---

## 1A. Foundations

### `basic-antiderivative`
- **Lvl** HS · **Time** 10–40 s
- **Recognize:** a sum of power, exp, sin/cos, sec², 1/(1+x²), 1/√(1−x²) terms, often after expanding.
- **Examples:** ∫ (x+√x)/(1+√x) dx = (2/3)x^{3/2}, because the integrand is √x (MIT 2025 Q1).
- **Generate:** year-number trivia: ∫₀¹ 2023x^{118} dx = 17. Use as warm-ups only (D1).

### `algebraic-simplification`
- **Lvl** HS · **Time** 20–85 s
- **Recognize:** a long product or quotient that collapses, e.g. a numerator that factors through the denominator.
- **Examples:** ∫₀^{2π} sin x cos x tan x cot x sec x csc x dx = 2π (MIT 2025 Q6). ∫ (sec⁴x − tan⁴x) dx = 2 tan x − x. ∫ (sec⁶x − tan⁶x) dx = x + tan³x.
- **Generate:** `C-identity-collapse`. Write 1, x or √x in an elaborate but exactly equal form.
- **Pitfalls:** the "secretly constant" integrand may be undefined at isolated points (fine), or on intervals or at poles (not fine). Check that the original integrand is finite on the whole interval.

### `exp-log-simplification`
- **Lvl** HS · **Time** 20–65 s
- **Recognize:** a log inside an exponent.
- **Examples:** ∫ x^{1/ln x} dx = e·x. ∫ e^{2 ln x} dx = x³/3.

### `u-sub`
- **Lvl** HS · **Time** 20–85 s
- **Recognize:** f(g(x))·g′(x), up to a constant.
- **Examples:** ∫ x e^{x²} dx = e^{x²}/2. ∫ cos x e^{sin x} dx = e^{sin x}. ∫₀¹ x^{2024}(1−x^{2025})^{2025} dx = 1/(2025·2026) (MIT 2025 Q9).
- **Generate:** `C-disguise-substitution`. Stack two layers for D3–4: ∫ cos(sin(sin x)) cos(sin x) cos x dx.

### `log-derivative`
- **Lvl** HS · **Time** 10–40 s
- **Recognize:** numerator ∝ derivative of the denominator, possibly after adding or subtracting terms.
- **Examples:** ∫ (2x+1)/(x²+x+1) dx = ln(x²+x+1). ∫ e^{x+1}/(eˣ+1) dx = e·ln(eˣ+1) (MIT 2025 Q2).

### `complete-the-square`
- **Lvl** HS · **Time** 40–95 s
- **Examples:** ∫ dx/(x²+2x+5) = ½ arctan((x+1)/2).

### `add-subtract-split`
- **Lvl** HS · **Time** 30–125 s
- **Recognize:** numerator almost equal to the denominator or its derivative; improper rational function.
- **Examples:** ∫ x²/(1+x²) dx = x − arctan x.

### `conjugate-multiply`
- **Lvl** HS · **Time** 40–95 s
- **Examples:** ∫ dx/(1+sin x) = tan x − sec x.
- **Pitfalls:** over a definite interval, check for poles where 1 + sin x = 0.

### `rationalizing-sub`
- **Lvl** HS/C · **Time** 95–250 s
- **Examples:** ∫ dx/(√x + ∛x) = 2√x − 3x^{1/3} + 6x^{1/6} − 6 ln(1+x^{1/6}).
- **Pitfalls:** answers get long fast. Keep the root indices small (lcm ≤ 6).

### `trig-sub`
- **Lvl** HS · **Time** 65–190 s
- **Examples:** ∫₀¹ √(1−x²) dx = π/4 (also `geometric-area`).

### `hyperbolic-sub`
- **Lvl** C · **Time** 65–190 s
- **Examples:** ∫ dx/√(x²+1) = arsinh x = ln(x + √(x²+1)).

### `euler-sub`
- **Lvl** C · **Time** 4–8.5 min
- **Method:** √(ax²+bx+c) = t ± √a·x, or √c ± xt, or (x−r)t.
- **Examples:** ∫ dx/(x√(x²+x+1)) = −ln((2 + x + 2√(x²+x+1))/x) for x > 0. sympy cannot do this one, so verify it with the `indefinite` method.

### `reciprocal-pair`
- **Lvl** C · **Time** 2–4 min
- **Recognize:** palindromic structure; divide the numerator and denominator by x² to get d(x ∓ 1/x).
- **Examples:** ∫ (x²+1)/(x⁴+1) dx = (1/√2) arctan((x²−1)/(√2 x)). ∫₀¹ of the same integrand = π/(2√2). ∫ √(tan x) dx reduces to this.
- **Pitfalls:** the arctan antiderivative jumps at x = 0. Do not evaluate definite versions across 0 by plugging in.

### `partial-fractions`
- **Lvl** HS · **Time** 95 s – 6.5 min
- **Examples:** ∫₀¹ dx/(1+x³) = ln2/3 + π/(3√3) (D3/T4: easy idea, long computation).
- **Generate:** choose denominators that factor nicely (x³±1, x⁴−1, year-number exponents like (1+2x^{2023})/(x+x^{2024})).

### `hermite-ostrogradsky`
- **Lvl** K · **Time** 4–10.5 min
- **Examples:** ∫ dx/(x²+1)² = x/(2(x²+1)) + ½ arctan x.

### `sophie-germain-factor`
- **Lvl** C · **Time** 2–6.5 min
- **Method:** x⁴+4 = (x²+2x+2)(x²−2x+2); x⁴+1 = (x²+√2x+1)(x²−√2x+1).
- **Examples:** ∫₀^∞ dx/(1+x⁴) = π/(2√2).

### `chebyshev-binomial`
- **Lvl** C/K · **Time** 2–6.5 min
- **Method:** ∫ x^m(a+bxⁿ)^p is elementary iff p, (m+1)/n, or (m+1)/n + p is an integer. The case tells you the substitution.
- **Examples:** MIT 2025 Q9 (see `u-sub`).
- **Generate:** use it as a filter. Before posing an indefinite binomial integral, check one of the three conditions holds.

---

## 1B. Trigonometric and hyperbolic

### `trig-identities`
- **Lvl** HS · **Time** 40–190 s
- **Examples:** ∫ ∛(3 sin x − sin 3x) dx = −∛4 cos x (MIT 2025 Q3). ∫ sin 4x cos x/(cos 2x sin x) dx = 2x + sin 2x (MIT 2025 Q16).
- **Pitfalls:** odd roots of sign-changing expressions. ∛ is real for negative arguments, but sympy's `**(1/3)` is not; use `real_root(...,3)` or restrict the domain.

### `trig-powers`
- **Lvl** HS · **Time** 65–190 s
- **Examples:** ∫ sin³x dx = −cos x + cos³x/3.

### `wallis`
- **Lvl** HS/C · **Time** 30–85 s
- **Method:** ∫₀^{π/2} sinⁿx dx = ((n−1)!!/n!!)·(π/2 if n even, 1 if n odd).
- **Examples:** ∫₀^{π/2} sin⁶x dx = 5π/32.

### `sec-tan-identities`
- **Lvl** HS/C · **Time** 40–190 s
- **Examples:** ∫ sec³x dx = ½(sec x tan x + ln|sec x + tan x|).

### `weierstrass`
- **Lvl** C (HS hard tier) · **Time** 2–6.5 min
- **Method:** t = tan(x/2): sin x = 2t/(1+t²), cos x = (1−t²)/(1+t²), dx = 2dt/(1+t²).
- **Examples:** ∫₀^{2π} dx/(2+cos x) = 2π/√3. ∫₀^{π/2} dx/(1+sin x+cos x) = ln 2. In general ∫₀^{2π} dx/(a+b cos x) = 2π/√(a²−b²) for a > |b|.
- **Pitfalls:** over [0, 2π] the antiderivative jumps at π. Verify numerically and never by plugging the endpoints into the antiderivative. Require a > |b| so there is no pole.

### `hidden-perfect-square`
- **Lvl** HS/C · **Time** 40–125 s
- **Examples:** ∫₀^{π/2} √(1+sin 2x) dx = 2. Over [0, π] the value is 2√2 (the absolute value matters). √(x + 2√(x−1)) = √(x−1) + 1.
- **Pitfalls:** this is the classic hidden-absolute-value bug. Compare the simplified form to the original at sample points across the whole interval.

### `orthogonality`
- **Lvl** HS/C · **Time** 10–65 s
- **Examples:** ∫_{−π/2}^{π/2} cos 20x sin 25x dx = 0 (also odd; MIT 2025 Q5).

### `dirichlet-kernel`
- **Lvl** C · **Time** 65–190 s
- **Method:** sin((2k+1)x)/sin x = 1 + 2Σ_{j=1}^{k} cos 2jx.
- **Examples:** ∫₀^π sin 5x/sin x dx = π.

### `trig-sum-identities`
- **Lvl** C · **Time** 40–125 s
- **Examples:** cos x + cos(x+2π/3) + cos(x−2π/3) ≡ 0, so the MIT 2025 Q19 integral is 0. cos²x + cos²(x+2π/3) + cos²(x−2π/3) = 3/2.

### `inverse-trig-identities`
- **Lvl** C · **Time** 2–4 min
- **Examples:** ∫₀¹ arctan(1/(x²−x+1)) dx = π/2 − ln 2 (JEE 2016). Write the arctan as arctan x − arctan(x−1), then apply King.
- **Pitfalls:** arctan a + arctan b = arctan((a+b)/(1−ab)) only when ab < 1.

### `hyperbolic`
- **Lvl** C · **Time** 65–250 s
- **Examples:** ∫_{−∞}^{∞} sech x dx = π. ∫ sin x sinh x dx = ½(sin x cosh x − cos x sinh x) (MIT 2025 Q17).

---

## 1C. Integration by parts family

### `ibp`
- **Lvl** HS · **Time** 65–125 s · **Examples:** ∫ x eˣ dx = (x−1)eˣ.

### `ibp-times-one`
- **Lvl** HS · **Time** 40–95 s
- **Examples:** ∫₀¹ arctan x dx = π/4 − ½ ln 2. ∫ arcsin x dx = x arcsin x + √(1−x²).

### `ibp-tabular`
- **Lvl** HS · **Time** 65–190 s · **Examples:** ∫ x³eˣ dx = eˣ(x³−3x²+6x−6).

### `ibp-cyclic`
- **Lvl** HS · **Time** 95–190 s · **Examples:** ∫ eˣ sin x dx = eˣ(sin x − cos x)/2.

### `reduction-formula`
- **Lvl** C · **Time** 2–6.5 min
- **Examples:** ∫₀¹ (ln x)ⁿ dx = (−1)ⁿ n!, so ∫₀¹ ln⁴x dx = 24.
- **Generate:** pose a year-sized n. The answer must then come from the recurrence pattern, not a computation.

### `self-referential`
- **Lvl** C · **Time** 95–250 s
- **Examples:** ∫ sin x/(sin x + cos x) dx = (x − ln|sin x + cos x|)/2. Use I + J = x and J − I = ln|sin x + cos x|.

### `product-rule-reverse`
- **Lvl** C (HS bee staple) · **Time** 40–190 s (instant if spotted)
- **Method:** ∫ eˣ(f + f′) = eˣ f. In general ∫ e^{g}(g′f + f′) = e^{g} f.
- **Examples:** ∫ eˣ(sin x + cos x) dx = eˣ sin x. ∫ eˣ(x+1)/(x+2)² dx = eˣ/(x+2). ∫ eˣ(1/x − 1/x²) dx = eˣ/x. ∫₀^φ e^{x−1/x}(x+1)² dx-style problems use g = x − 1/x.
- **Generate:** `C-differentiate-answer` with F = eˣ × (a simple rational, log or trig function). Combine F′ over a common denominator so the f + f′ split is hidden.

### `quotient-rule-reverse`
- **Lvl** C (HS bee staple) · **Time** 40–190 s
- **Examples:** ∫ (x cos x − sin x)/x² dx = sin x/x. ∫ (1 − ln x)/x² dx = ln x/x. ∫ (x ln x cos x − sin x)/(x ln²x) dx = sin x/ln x (MIT 2025 Q7, D7).

### `log-diff-reverse`
- **Lvl** C · **Time** 30–95 s
- **Examples:** ∫ x^x(1 + ln x) dx = x^x. The family d(f^g) = f^g(g′ ln f + g f′/f) also gives (cos x)^x(…) and (xe)^x.
- **Pitfalls:** f^g needs f > 0 on the domain.

### `cancelling-nonelementary`
- **Lvl** C/K · **Time** 95–250 s
- **Examples:** ∫ e^{x²}(2x²+1) dx = x e^{x²}. ∫ (1/ln x − 1/ln²x) dx = x/ln x.
- **Pitfalls:** perturbing a coefficient (2x²+2) silently makes the antiderivative non-elementary. Always generate by differentiation.

### `chain-recognition`
- **Lvl** C/K · **Time** 2–6.5 min
- **Examples:** ∫ e^{2x}(x² + x)/((xeˣ)⁴ + 1) dx = ½ arctan(x²e^{2x}) (MIT 2025 Q13).
- **Generate:** pick F ∈ {arctan, ln, arcsin, √} and an inner g whose derivative factors nicely (x eˣ, x ln x, x²+1/x). Present (F∘g)′ expanded.

---

## 1D. Symmetry and reflection

### `symmetry-odd-even`
- **Lvl** HS · **Time** 10–65 s
- **Examples:** ∫_{−1}^{1} (x³ cos x + x²) dx = 2/3.
- **Generate:** add odd garbage to an easy even integrand (x⁵cos x², ln((1+x)/(1−x)), sin³x/(1+x⁴)).
- **Pitfalls:** the garbage must be **integrable**. ∫_{−5}^{5} x⁵ sec x dx "= 0" (SMT 2025) is invalid because sec has poles at ±π/2 and ±3π/2. Odd terms with non-integrable singularities give only a principal value, so reject them.

### `king-property`
- **Lvl** HS/C · **Time** 65–190 s
- **Method:** ∫ₐᵇ f(x) dx = ∫ₐᵇ f(a+b−x) dx. Add the two forms.
- **Examples:** ∫₀^{π/2} sin x/(sin x + cos x) dx = π/4. ∫₀^{π/2} dx/(1+tan^{√2}x) = π/4 (Putnam 1980 A3). ∫₀¹ ln(1+x)/(1+x²) dx = (π/8) ln 2.
- **Generate:** any g with g(x) + g(a+b−x) = c integrates to c(b−a)/2. Use g = h(x)/(h(x)+h(a+b−x)) with an ugly h.
- **Pitfalls:** ∫₀^π dx/(tan x + 1) (FAMAT 2021) has a non-integrable pole at 3π/4. Scan for poles of the reflected integrand too.

### `x-f-sin-x`
- **Lvl** C · **Time** 95–190 s
- **Method:** ∫₀^π x f(sin x) dx = (π/2)∫₀^π f(sin x) dx.
- **Examples:** ∫₀^π x sin x/(1+cos²x) dx = π²/4.

### `exp-odd-symmetry`
- **Lvl** C (HS bee staple) · **Time** 65–125 s
- **Method:** ∫_{−a}^{a} f(x)/(1+b^{g(x)}) dx = ∫₀^a f(x) dx when f is even and g is odd.
- **Examples:** ∫_{−1}^{1} x²/(1+eˣ) dx = 1/3. ∫_{−π/2}^{π/2} cos x/(1+e^{sin³x}) dx = 1.

### `reciprocal-sub`
- **Lvl** C · **Time** 65–190 s
- **Examples:** ∫₀^∞ dx/((1+x²)(1+x⁷)) = π/4 (any exponent works). ∫₀^∞ ln x/(1+x²) dx = 0. ∫_{1/a}^{a} arctan x/x dx = (π/2) ln a.

### `periodicity`
- **Lvl** HS · **Time** 30–95 s
- **Examples:** ∫₀^{10π} |sin x| dx = 20. ∫₀^{2022} {x} dx = 1011.

### `geometric-area`
- **Lvl** HS · **Time** 20–65 s
- **Examples:** ∫₀¹ √(x(1−x)) dx = π/8 (MIT 2025 Q15).

### `inverse-function-integral`
- **Lvl** C · **Time** 2–4 min
- **Method:** ∫ₐᵇ f + ∫_{f(a)}^{f(b)} f⁻¹ = b f(b) − a f(a).
- **Examples:** for f(x) = x³+x, ∫₀² f⁻¹(y) dy = 5/4. ∫₁^e ln x dx + ∫₀¹ eˣ dx = e.
- **Generate:** present f⁻¹ implicitly ("the real root of y³+y = x") or as an infinite expression.

### `lambert-w`
- **Lvl** K · **Time** 2–4 min
- **Examples:** ∫₀^e W(x) dx = e − 1. ∫ W(x) dx = x(W − 1 + 1/W).

---

## 1E. Piecewise, discrete and non-smooth

### `abs-value-splitting`
- **Lvl** HS · **Time** 65–190 s · **Examples:** ∫_{−1}^{2} |x²−1| dx = 8/3.
- **Verify:** list the sign changes as `breakpoints`.

### `floor-ceiling`
- **Lvl** HS→K · **Time** 2–8.5 min
- **Examples:** ∫₀² ⌊x²⌋ dx = 5 − √2 − √3. ∫₀^∞ ⌊x⌋e^{−x} dx = 1/(e−1). ∫₁^∞ 2025^{−⌊x⌋} dx = 1/2024. MIT 2025 Finals P2 ∫₀^∞ dx/(√x + 1 + ⌊2√x⌋)² = 2π²/3 − 73/12 (kaizo anchor).
- **Generate:** `C-discrete-piecewise`. Encode a sum that telescopes or is geometric, and make sure it has a structural shortcut.
- **Verify:** finitely many jumps → `breakpoints`. Infinitely many → `expression` with an exact `Sum`.

### `fractional-part`
- **Lvl** C/K · **Time** 2–6.5 min
- **Examples:** ∫₀¹ {1/x} dx = 1 − γ. ∫₀¹ {1/x}² dx and ∫₁^∞ {x}/x² dx = 1 − γ are related forms.
- **Verify:** `expression` with Sum(log(1+1/n) − 1/(n+1), (n,1,oo)) = 1 − γ. Direct quad of floor(1/x) is off by about 1e−4.

### `min-max-piecewise`
- **Lvl** HS→K · **Time** 2–10.5 min
- **Examples:** ∫₀² max(x, x²) dx = 17/6. MIT 2025 Finals P4 (max/min of trig absolute values = π) is the kaizo anchor.
- **Verify:** `Max`/`Min` work in sympy. Add the crossover points as `breakpoints`.

### `binomial-floor`
- **Lvl** C/K · **Time** 2–6.5 min
- **Examples:** ∫₀^{10} φ^{⌊x⌋} dx = Σ_{k=0}^{9} φᵏ = φ^{11} − φ = 99 + 44√5 ≈ 197.387 (checked numerically while writing this skill; the research notes quote this MIT 2025 Finals P3 as "193", so recheck the original statement before citing it). ∫₀² C(x,3) dx = 0 (HS shock).
- **Generate:** Σ φᵏ via Lucas/Fibonacci numbers, hockey-stick identities for C(⌊x⌋, k).

---

## 1F. Parameters, series and limits

### `feynman`
- **Lvl** C/K · **Time** 4–8.5 min
- **Examples:** ∫₀¹ (x−1)/ln x dx = ln 2. ∫₀¹ (x³−1)/ln x dx = ln 4. In general ∫₀¹ (xᵃ−1)/ln x dx = ln(a+1). ∫_{−∞}^{∞} e^{−x²} cos 2x dx = √π/e. ∫₀^∞ ln(1+x²)/(1+x²) dx = π ln 2. ∫₀¹ arctan x/(x√(1−x²)) dx = (π/2) ln(1+√2). ∫₀^{π/2} ln(a² cos²x + b² sin²x) dx = π ln((a+b)/2).
- **HS:** only at the hardest tier, and only with an elementary alternative.

### `parameter-differentiation-of-known`
- **Lvl** C · **Time** 65–190 s · **Examples:** ∫₀^∞ x² e^{−x²} dx = √π/4.

### `laplace-transform`
- **Lvl** K · **Time** 4–8.5 min
- **Examples:** ∫₀^∞ e^{−x} sin x/x dx = π/4. ∫₀^∞ e^{−x}(cosh x − cos x)/x² dx = π/4 + ½ ln 2 (Kaizo III QF10).

### `fubini-swap`
- **Lvl** K · **Time** 4–8.5 min · The statement is one integral; the double integral is the solution's device. **Examples:** ∫₀^∞ (e^{−x²} − e^{−2x²})/x² dx = √π(√2 − 1).

### `frullani`
- **Lvl** C · **Time** 40–125 s
- **Method:** ∫₀^∞ (f(ax) − f(bx))/x dx = (f(0) − f(∞)) ln(b/a).
- **Examples:** ∫₀^∞ (e^{−x} − e^{−3x})/x dx = ln 3. ∫₀^∞ (arctan 2x − arctan x)/x dx = (π/2) ln 2.

### `dirichlet-integral`
- **Lvl** C · **Time** 30–190 s
- **Examples:** ∫₀^∞ sin x/x dx = π/2. ∫₀^∞ sin²x/x² dx = π/2. ∫₀^∞ sin³x/x dx = π/4.
- **Verify:** oscillatory tails defeat `mp.quad`. See the verification guide in `integral-construction`.

### `gaussian`
- **Lvl** C · **Time** 40–125 s · **Examples:** ∫_{−∞}^{∞} e^{−x²+2x} dx = e√π.

### `beta-gamma`
- **Lvl** C/K · **Time** 65–250 s
- **Examples:** ∫₀¹ x²(1−x)³ dx = 1/60. ∫₀^∞ x³e^{−x} dx = 6. ∫₀^∞ dx/(1+x⁴) = π/(2√2). ∫₀^{π/2} √(sin x cos x) dx = Γ(3/4)²/√π. ∫_{−∞}^{∞} sech¹⁰⁰x dx = B(50, ½) = 2¹⁰⁰/(50·C(100,50)). The Kaizo I key omitted the factor 50.
- **HS:** integer parameters only, e.g. C(22,2)·∫₀¹ x²(1−x)^{20} dx = 1/23.

### `series-expansion`
- **Lvl** C/K · **Time** 2–6.5 min
- **Examples:** ∫₀¹ ln(1−x)/x dx = −π²/6. ∫₀¹ ln(1+x)/x dx = π²/12. ∫₀¹ x^{−x} dx = Σ n^{−n} (no closed form, so don't use it). ∫₀¹ Σ_{k≥1}(−1)ᵏx^{2k} dx = π/4 − 1 (MIT 2025 Q20).

### `geometric-series-swap`
- **Lvl** C/K · **Time** 2–6.5 min
- **Examples:** ∫₀^∞ x/(eˣ−1) dx = π²/6. ∫₀¹ ln x/(1−x) dx = −π²/6. ∫₀¹ ln²x/(1−x) dx = 2ζ(3). ∫₀^∞ x/(eˣ+1) dx = π²/12.

### `limits-riemann-sum`
- **Lvl** HS/C · **Time** 65–190 s
- **Examples:** lim Σ_{k=1}^{n} 1/(n+k) = ln 2. lim (n!/nⁿ)^{1/n} = 1/e.
- **Verify:** `expression` with the integral it equals, or `manual`. sympy cannot take the limit of a symbolic sum reliably.

### `limit-of-integrals`
- **Lvl** C · **Time** 65–190 s
- **Examples:** lim n∫₀¹ x^{n−1}/(1+x) dx = 1/2. lim n∫₀^{π/4} tanⁿx dx = 1/2.

### `ftc-leibniz`
- **Lvl** HS/C · **Time** 40–125 s · **Examples:** ∫₀¹ (∫ₓ¹ e^{t²} dt) dx = (e−1)/2.

### `infinite-expression`
- **Lvl** HS/C · **Time** 65–190 s (high shock)
- **Examples:** √(x√(x√x⋯)) = x. ∫₀² √(x + √(x + ⋯)) dx = 19/6. √(x∛(x∜(x⋯))) = x^{e−2}, so ∫₀¹ of it is 1/(e−1).
- **Pitfalls:** convergence region (x^{x^{x…}} needs e^{−e} ≤ x ≤ e^{1/e}). State the convention at ambiguous points.

### `telescoping-product`
- **Lvl** K · **Time** 2–4 min
- **Examples:** ∏_{k≥1} cos(x/2ᵏ) = sin x/x, so ∫₀^∞ ∏cos(x/2ᵏ)·sin x/x dx = π/2.

### `functional-equation`
- **Lvl** C · **Time** 2–4 min
- **Examples:** f(x) + 2f(1/x) = x gives f(x) = (2/x − x)/3. Integrate that.

---

## 1G. Complex, special-function and kaizo

### `complex-exponential`
- **Lvl** C/K · **Time** 65–250 s
- **Examples:** ∫₀^{2π} e^{cos x} cos(sin x) dx = 2π. ∫₀^{2π} e^{cos x} cos(nx − sin x) dx = 2π/n!.

### `contour`
- **Lvl** K · **Time** 2–6.5 min
- **Examples:** ∫₀^∞ cos x/(1+x²) dx = π/(2e). ∫_{−∞}^{∞} dx/(1+x²)² = π/2.
- **Pitfalls:** branch cuts and arcs on which the integrand is unbounded (Kaizo I SF8). Never make contour the only route at live bees.

### `poisson-kernel`
- **Lvl** K · **Time** 65–190 s
- **Method:** ∫₀^π ln(1 − 2a cos x + a²) dx = 0 for |a| ≤ 1, and 2π ln|a| for |a| > 1.
- **Examples:** ∫₀^π ln(5/4 − cos x) dx = 0.

### `log-sine`
- **Lvl** C/K · **Time** 2–6.5 min
- **Examples:** ∫₀^{π/2} ln sin x dx = −(π/2) ln 2. ∫₀^π x ln sin x dx = −(π²/2) ln 2.

### `catalan`
- **Lvl** K (C at UK) · **Time** 2–4 min
- **Examples:** ∫₀¹ arctan x/x dx = G. ∫₀^{π/4} ln tan x dx = −G. ∫₀^∞ x/cosh x dx = 2G.

### `polylog`
- **Lvl** K · **Time** 4–10.5 min
- **Examples:** ∫₀¹ ln x ln(1−x) dx = 2 − π²/6 (HMMT 2008, HS ceiling). ∫₀¹ ln²(1+x)/x dx = ζ(3)/4 (D10).

### `glasser`
- **Lvl** K (C at UK) · **Time** 65–190 s
- **Examples:** ∫_{−∞}^{∞} e^{−(x−1/x)²} dx = √π. ∫_{−∞}^{∞} dx/(1+(x−1/x)²) = π.

### `hyperbolic-kernel`
- **Lvl** K · **Time** 2–6.5 min · **Examples:** ∫₀^∞ x/sinh x dx = π²/4.

### `ramanujan-mellin`
- **Lvl** K (rarely live) · **Time** 4–10.5 min
- **Examples:** reproduces ∫₀^∞ x^{s−1}/(1+x) dx = π/sin(πs).

### `special-function-answer`
- **Lvl** K only. The answer needs erf, Si, Li₂(x), Ei, W or elliptic K. Allowed only when the bee
  says so. Name the function in the statement or `meta.tags`, and prefer reworking the problem
  so the answer is elementary or a standard constant.

---

## 1H. Extensions (not in the research taxonomy)

### `notation-trap`
- **Lvl** HS/C · **Time** 10–40 s
- **Examples:** ∫₀¹ sin(x³) dn = sin(x³) (FAMAT 2023). ∫ 2x dX = 2xX (UK). ∫₀² e^{x²} dt = 2e^{x²}.
- **Use:** at most one per set, early rounds, `shock_factor` ≥ 4. Render the statement exactly; the trap is in the differential.

### `digit-expansion`
- **Lvl** K · **Time** 4–8.5 min
- **Method:** dₖ(x) = ⌊2ᵏx⌋ − 2⌊2^{k−1}x⌋ is the k-th binary digit. Digits are independent with mean ½ on [0, 1].
- **Examples:** ∫₀¹ Σ_{k≥1} dₖ(x)/3ᵏ dx = ½·Σ 3^{−k} = 1/4.

### `iterated-function`
- **Lvl** K · **Time** 4–8.5 min
- **Examples:** for f(x) = x/(1+x), fⁿ(x) = x/(1+nx), so ∫₀¹ f(f(f(x))) dx = 1/3 − (2/9) ln 2.

### `multiple-integral`
- **Label for real contest problems in `research/` only.** A generated statement is never a double,
  triple or multiple integral, nor an integral nested in another's integrand (house rules in
  `integral-construction`; `ibee.py verify` reports STATEMENT FAIL). To use the idea, print the
  single integral it reduces to, or a single integral whose solution introduces the second one
  (`fubini-swap`, `feynman`, `frullani`).
- **Examples (research):** ∫₀¹∫₀¹ max(x, y) dx dy = 2/3.
