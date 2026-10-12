# Integration Bee Techniques and Problem Construction

Research notes for building Claude Code skills that **generate** new integration bee problems.
Scope: high school (HS) through college bees (MIT, UK University, state schools) up to "kaizo"
(MIT-finals-and-beyond, deliberately brutal) level.

Conventions in this document:

- Each technique has a **stable kebab-case ID**. Generator skills should tag every problem with
  one or more IDs (a primary technique plus any secondary ones).
- **Level**: `HS` (AP Calc BC / A-level Further Maths), `college` (Calc II plus competition
  tricks, i.e. MIT regular season), `kaizo` (MIT finals or harder: special constants, multi-trick
  chains, contour or polylog work).
- **Time** is the typical live-bee solve time for a strong competitor who spots the trick. Most
  bees allow 2–5 minutes per integral in head-to-head play, and MIT finals allow 5. MIT
  qualifiers give 20 integrals in 20 minutes, so about 1 minute each.
- **[verified]** means the example's answer was checked numerically (mpmath, 30 digits) or by
  symbolic differentiation (sympy) while writing this document. The scripts are summarized in
  section 6.
- `ln` means the natural log. The constants are G = Catalan's constant (0.9159…), γ =
  Euler–Mascheroni (0.5772…) and ζ(3) = Apéry's constant (1.2020…).

---

## 1. Technique taxonomy

### 1A. Foundations (substitution and algebra)

#### `basic-antiderivative`: direct table lookup / linearity
- **What:** Split the integrand into standard forms: power, exponential, sin/cos, sec², 1/(1+x²), 1/√(1−x²).
- **Cues:** A sum of familiar terms, often hidden behind algebra that needs expanding first.
- **Level:** HS. **Time:** 5–20 s.
- **Example:** ∫ (x+√x)/(1+√x) dx = (2/3)x^{3/2}, since the integrand is √x(√x+1)/(1+√x) = √x (MIT 2025 qualifier Q1).

#### `algebraic-simplification`: simplify before integrating
- **What:** Cancel, factor, rationalize, or collapse products of trig functions before doing anything else. Includes "the integrand is secretly a constant or a polynomial."
- **Cues:** Long or ugly integrands with many reciprocal functions, or a numerator that factors through the denominator.
- **Level:** HS. **Time:** 10–40 s.
- **Example:** ∫₀^{2π} sin x cos x tan x cot x sec x csc x dx = 2π (MIT 2025 qualifier Q6). The integrand is identically 1 wherever it is defined. ∫ (sec⁴x − tan⁴x) dx = ∫ (sec²x + tan²x) dx = 2 tan x − x [verified].

#### `exp-log-simplification`: collapse e^{ln}, a^{log_b}, x^{1/ln x}
- **What:** Rewrite powers with log exponents.
- **Cues:** Exponents that contain logs, or bases raised to log-of-something.
- **Level:** HS. **Time:** 10–30 s.
- **Example:** ∫ x^{1/ln x} dx = e·x, because x^{1/ln x} = e [verified]. Also ∫ e^{2 ln x} dx = x³/3.

#### `u-sub`: substitution (chain-rule reversal)
- **What:** Set u = g(x) when g′(x) appears as a factor.
- **Cues:** A function together with its derivative (up to a constant), or a composite f(g(x)) · g′(x).
- **Level:** HS. **Time:** 10–40 s.
- **Example:** ∫ x e^{x²} dx = e^{x²}/2 [verified]. ∫ cos x · e^{sin x} dx = e^{sin x} [verified].

#### `log-derivative`: ∫ f′/f = ln|f|
- **What:** A special case of u-sub, worth its own ID because it is so common.
- **Cues:** The numerator is (a multiple of) the derivative of the denominator, possibly after adding or subtracting terms.
- **Level:** HS. **Time:** 5–20 s.
- **Example:** ∫ (2x+1)/(x²+x+1) dx = ln(x²+x+1) [verified]. ∫ e^{x+1}/(e^x+1) dx = e·ln(e^x+1) (MIT 2025 Q2).

#### `complete-the-square`
- **What:** Reduce a quadratic to (x+a)² ± b² and then use arctan, artanh, arcsin or arsinh forms.
- **Cues:** An irreducible quadratic in the denominator or under a root.
- **Level:** HS. **Time:** 20–45 s.
- **Example:** ∫ dx/(x²+2x+5) = ½ arctan((x+1)/2) [verified].

#### `add-subtract-split`: add zero / multiply by one
- **What:** Add and subtract a term so the integrand splits into pieces you can integrate. Includes long division of improper rational functions.
- **Cues:** A numerator almost equal to the denominator or to its derivative.
- **Level:** HS. **Time:** 15–60 s.
- **Example:** ∫ x²/(1+x²) dx = x − arctan x.

#### `conjugate-multiply`
- **What:** Multiply by the conjugate, e.g. (1−sin x)/(1−sin x), or (√a−√b)/(√a−√b).
- **Cues:** 1 ± sin x or 1 ± cos x in a denominator, or a difference of square roots.
- **Level:** HS. **Time:** 20–45 s.
- **Example:** ∫ dx/(1+sin x) = tan x − sec x [verified].

#### `rationalizing-sub`
- **What:** Use x = t^k with k = lcm of the root indices, or t = √(ax+b), or t = ((ax+b)/(cx+d))^{1/n}.
- **Cues:** Mixed radicals such as √x and ∛x, or radicals of linear expressions.
- **Level:** HS/college. **Time:** 45–120 s.
- **Example:** ∫ dx/(√x + ∛x) = 2√x − 3x^{1/3} + 6x^{1/6} − 6 ln(1+x^{1/6}) [verified by sympy].

#### `trig-sub`: trigonometric substitution
- **What:** Use x = a sin θ for √(a²−x²), x = a tan θ for √(a²+x²), and x = a sec θ for √(x²−a²).
- **Cues:** Square roots of quadratics, or (a²+x²)^{n/2} in a denominator.
- **Level:** HS. **Time:** 30–90 s.
- **Example:** ∫₀¹ √(1−x²) dx = π/4 [verified]. It also falls under `geometric-area`.

#### `hyperbolic-sub`
- **What:** Use x = a sinh t, a cosh t or a tanh t, which avoids the secant cubes that trig substitution produces.
- **Cues:** √(x²+a²) or √(x²−a²).
- **Level:** college. **Time:** 30–90 s.
- **Example:** ∫ dx/√(x²+1) = arsinh x = ln(x+√(x²+1)) [verified].

#### `euler-sub`: Euler substitutions
- **What:** For R(x, √(ax²+bx+c)), set √(ax²+bx+c) = t ± √a·x, or = √c ± xt, or = (x−r)t. Each choice rationalizes the integrand.
- **Cues:** A root of a general quadratic that trig substitution would make messy, especially combined with 1/x.
- **Level:** college. **Time:** 2–4 min.
- **Example:** ∫ dx/(x√(x²+x+1)) = −ln((2 + x + 2√(x²+x+1))/x) for x > 0 [verified]. **sympy 1.14 fails to integrate this**, which makes it a useful test case for verification pipelines.

#### `reciprocal-pair` (x ± 1/x trick)
- **What:** Divide the numerator and denominator by x² to reveal d(x ∓ 1/x).
- **Cues:** Palindromic or "symmetric" polynomials, x⁴+1, x⁴+x²+1, (x²±1) over a quartic.
- **Level:** college. **Time:** 1–2 min.
- **Example:** ∫ (x²+1)/(x⁴+1) dx = (1/√2) arctan((x²−1)/(√2 x)) [verified]. ∫₀¹ of the same integrand is π/(2√2) [verified]. This leads into ∫ √(tan x) dx (set u = √(tan x), then apply the pair trick), which is a classic college/kaizo indefinite integral [verified].

#### `partial-fractions`
- **What:** Decompose a rational function. Heaviside cover-up handles linear factors quickly.
- **Cues:** A rational function with a factorable denominator, including x³±1 and x⁴−1.
- **Level:** HS. **Time:** 45 s – 3 min.
- **Example:** ∫₀¹ dx/(1+x³) = ln2/3 + π/(3√3) [verified].

#### `hermite-ostrogradsky`
- **What:** Split off the rational part of ∫P/Q without full partial fractions when Q has repeated factors. Also covers guessing the answer as (rational function) + simple integral.
- **Cues:** High powers of the same factor in the denominator.
- **Level:** kaizo. **Time:** 2–5 min.
- **Example:** ∫ dx/(x²+1)² = x/(2(x²+1)) + ½ arctan x.

#### `sophie-germain-factor` (factoring quartics)
- **What:** Factor quartics: x⁴+4 = (x²+2x+2)(x²−2x+2), and x⁴+1 = (x²+√2x+1)(x²−√2x+1).
- **Cues:** x⁴ + (a power of 4) in a denominator.
- **Level:** college. **Time:** 1–3 min.
- **Example:** ∫₀^∞ dx/(1+x⁴) = π/(2√2) [verified]. This one is also reachable via `beta-gamma`.

#### `chebyshev-binomial`: ∫ x^m (a+bx^n)^p
- **What:** By Chebyshev's theorem, the antiderivative is elementary iff p, (m+1)/n, or (m+1)/n + p is an integer. The theorem also tells you which substitution to use.
- **Cues:** A monomial times a power of a binomial.
- **Level:** college/kaizo. **Time:** 1–3 min.
- **Example:** ∫₀¹ x^{2024}(1−x^{2025})^{2025} dx = 1/(2025·2026) (MIT 2025 Q9). This is a plain u-sub once spotted.

---

### 1B. Trigonometric and hyperbolic

#### `trig-identities`: power reduction, product-to-sum, angle addition
- **What:** Rewrite with sin² = (1−cos2x)/2, sin A cos B = ½[…], triple-angle formulas, and the like.
- **Cues:** Products of trig functions with different frequencies, powers, or sin 3x next to sin x.
- **Level:** HS. **Time:** 20–90 s.
- **Example:** ∫ ∛(3 sin x − sin 3x) dx = −∛4 cos x, since 3 sin x − sin 3x = 4 sin³x (MIT 2025 Q3). ∫ sin 4x cos x/(cos 2x sin x) dx = 2x + sin 2x (MIT 2025 Q16).

#### `trig-powers`: ∫ sin^m cos^n
- **What:** For an odd power, peel off one factor and substitute. For all-even powers, use power reduction or Wallis.
- **Cues:** Monomials in sin and cos.
- **Level:** HS. **Time:** 30–90 s.
- **Example:** ∫ sin³x dx = −cos x + cos³x/3.

#### `wallis`: Wallis formula
- **What:** ∫₀^{π/2} sinⁿx dx = ((n−1)!!/n!!)·(π/2 if n is even, 1 if n is odd).
- **Cues:** A definite power of sin or cos over [0, π/2], or over [0, π] / [0, 2π] by symmetry.
- **Level:** HS/college. **Time:** 15–40 s.
- **Example:** ∫₀^{π/2} sin⁶x dx = 5π/32 [verified].

#### `sec-tan-identities`: ∫ sec, ∫ sec³, sec²−tan²=1
- **What:** Standard sec/tan antiderivatives, plus recognizing that d tan = sec² and d sec = sec·tan.
- **Cues:** Odd powers of sec, or mixed sec/tan powers.
- **Level:** HS/college. **Time:** 20–90 s.
- **Example:** ∫ sec³x dx = ½(sec x tan x + ln|sec x + tan x|) [verified].

#### `weierstrass`: tangent half-angle t = tan(x/2)
- **What:** sin x = 2t/(1+t²), cos x = (1−t²)/(1+t²), dx = 2dt/(1+t²). This turns any rational function of sin and cos into a rational function of t.
- **Cues:** a + b cos x + c sin x in a denominator.
- **Level:** college. **Time:** 1–3 min.
- **Example:** ∫₀^{2π} dx/(2+cos x) = 2π/√3 [verified]. ∫₀^{π/2} dx/(1+sin x+cos x) = ln 2 [verified]. **Pitfall:** over [0, 2π] the antiderivative jumps at x = π. sympy returns a floor() correction term, so treat it as a branch-check case.

#### `hidden-perfect-square`
- **What:** Recognize √(1 ± sin 2x) = |sin x ± cos x|, √(1+cos x) = √2|cos(x/2)|, and √(x + 2√(x−1)) = √(x−1) + 1.
- **Cues:** A square root of 1 ± (a trig function) or of a nested radical.
- **Level:** HS/college. **Time:** 20–60 s.
- **Example:** ∫₀^{π/2} √(1+sin 2x) dx = 2 [verified]. Watch the absolute value: over [0, π] the answer is 2√2, not 0.

#### `orthogonality`: Fourier orthogonality
- **What:** ∫ sin(mx)sin(nx) and similar products over a full period vanish unless m = n.
- **Cues:** Products of trig functions with integer frequencies over a symmetric or full-period interval.
- **Level:** HS/college. **Time:** 5–30 s.
- **Example:** ∫_{−π/2}^{π/2} cos 20x sin 25x dx = 0 [verified]. It is also odd (MIT 2025 Q5).

#### `dirichlet-kernel`
- **What:** sin((2k+1)x)/sin x = 1 + 2Σ_{j=1}^{k} cos(2jx).
- **Cues:** sin(nx)/sin x over [0, π] or [0, π/2].
- **Level:** college. **Time:** 30–90 s.
- **Example:** ∫₀^π sin 5x/sin x dx = π [verified].

#### `trig-sum-identities` (roots of unity / equally spaced angles)
- **What:** Σ cos(x + 2πk/n) = 0, and cos²x + cos²(x+2π/3) + cos²(x−2π/3) = 3/2.
- **Cues:** Arguments shifted by 2π/3, 2π/n, and so on.
- **Level:** college. **Time:** 20–60 s.
- **Example:** ∫ (cos x + cos(x+2π/3) + cos(x−2π/3))² dx = 0 (MIT 2025 Q19).

#### `inverse-trig-identities`
- **What:** arctan a + arctan b = arctan((a+b)/(1−ab)), arctan x + arctan(1/x) = π/2 for x > 0, and arcsin + arccos = π/2.
- **Cues:** arctan of a rational function, especially one shaped like 1/(1 − x(1−x)).
- **Level:** college. **Time:** 1–2 min.
- **Example:** ∫₀¹ arctan(1/(x²−x+1)) dx = π/2 − ln 2 [verified]. This is JEE Main 2016, and it appears in the UK Bee techniques guide.

#### `hyperbolic`: hyperbolic identities and antiderivatives
- **What:** cosh² − sinh² = 1, ∫ sech x = 2 arctan(tanh(x/2)) = gd(x), and expanding sinh and cosh into exponentials.
- **Cues:** sinh, cosh or sech in the integrand, or exponentials that combine into them.
- **Level:** college. **Time:** 30–120 s.
- **Example:** ∫_{−∞}^{∞} sech x dx = π [verified]. ∫ sin x sinh x dx = ½(sin x cosh x − cos x sinh x) (MIT 2025 Q17).

---

### 1C. Integration by parts family

#### `ibp`: integration by parts
- **What:** ∫u dv = uv − ∫v du, choosing u by LIATE.
- **Cues:** A product of an algebraic factor with an exp, trig or log factor.
- **Level:** HS. **Time:** 30–60 s.
- **Example:** ∫ x eˣ dx = (x−1)eˣ [verified].

#### `ibp-times-one`: IBP with dv = dx
- **What:** Integrate ln, arctan, arcsin and similar functions by treating them as 1 · f(x).
- **Cues:** A single inverse function or log on its own.
- **Level:** HS. **Time:** 20–45 s.
- **Example:** ∫₀¹ arctan x dx = π/4 − ½ ln 2 [verified]. ∫ arcsin x dx = x arcsin x + √(1−x²) [verified].

#### `ibp-tabular`: tabular (DI) method
- **What:** Repeated IBP with polynomial × (exp or trig).
- **Cues:** xⁿ times eˣ, sin x or cos x with n ≥ 2.
- **Level:** HS. **Time:** 30–90 s.
- **Example:** ∫ x³eˣ dx = eˣ(x³−3x²+6x−6) [verified].

#### `ibp-cyclic`: solve for I
- **What:** IBP twice returns the original integral, so solve the resulting linear equation for I.
- **Cues:** eᵃˣ sin bx, eᵃˣ cos bx, sec³x.
- **Level:** HS. **Time:** 45–90 s.
- **Example:** ∫ eˣ sin x dx = eˣ(sin x − cos x)/2 [verified].

#### `reduction-formula` / recurrence
- **What:** Derive Iₙ in terms of Iₙ₋₁ or Iₙ₋₂, then telescope or evaluate.
- **Cues:** A large integer parameter n, or a request for a general Iₙ.
- **Level:** college. **Time:** 1–3 min.
- **Example:** Iₙ = ∫₀¹ (ln x)ⁿ dx = (−1)ⁿ n!, so ∫₀¹ ln⁴x dx = 24 [verified].

#### `self-referential`: solve-for-I and pairing I with J
- **What:** Introduce a companion integral J with I + J and I − J both easy. King's property is a special case of this.
- **Cues:** sin/(sin+cos), eˣ/(eˣ+e⁻ˣ), and similar ratios.
- **Level:** college. **Time:** 45–120 s.
- **Example:** With I = ∫ sin x/(sin x + cos x) dx and J = ∫ cos x/(sin x + cos x) dx, we get I + J = x and J − I = ln|sin x + cos x|, so I = (x − ln|sin x + cos x|)/2.

#### `product-rule-reverse`: ∫ eˣ(f + f′) = eˣ f
- **What:** Recognize the integrand as the derivative of a product. The general form is ∫ e^{g}(g′f + f′) = e^{g} f.
- **Cues:** eˣ times a sum whose terms are a function and its derivative, often in disguise as eˣ(x+1)/(x+2)².
- **Level:** college. **Time:** 20–90 s (instant if spotted).
- **Example:** ∫ eˣ(sin x + cos x) dx = eˣ sin x. ∫ eˣ(x+1)/(x+2)² dx = eˣ/(x+2). ∫ eˣ(1/x − 1/x²) dx = eˣ/x [all verified].

#### `quotient-rule-reverse`: ∫ (f′g − fg′)/g² = f/g
- **What:** Recognize a quotient-rule derivative.
- **Cues:** A squared denominator, and a numerator that looks like a "difference of cross terms."
- **Level:** college. **Time:** 20–90 s.
- **Example:** ∫ (x cos x − sin x)/x² dx = sin x/x [verified]. ∫ (1 − ln x)/x² dx = ln x/x [verified]. The harder MIT 2025 Q7 is ∫ (x ln x cos x − sin x)/(x ln²x) dx = sin x/ln x [verified].

#### `log-diff-reverse`: derivative of f^g
- **What:** d/dx x^x = x^x(1 + ln x), and more generally d(f^g) = f^g(g′ ln f + g f′/f).
- **Cues:** x^x or f(x)^{g(x)} multiplied by (1 + ln x)-type factors.
- **Level:** college. **Time:** 15–45 s.
- **Example:** ∫ x^x(1 + ln x) dx = x^x [verified].

#### `cancelling-nonelementary`
- **What:** Two non-elementary pieces combine into the derivative of something elementary. IBP on one piece cancels the other.
- **Cues:** e^{x²}, sin x/x, or 1/ln x appearing with an extra polynomial or log factor.
- **Level:** college/kaizo. **Time:** 45–120 s.
- **Example:** ∫ e^{x²}(2x² + 1) dx = x e^{x²} [verified]. ∫ (1/ln x − 1/ln²x) dx = x/ln x.

#### `chain-recognition` (generalized u-sub on composite derivatives)
- **What:** The integrand is exactly d/dx F(g(x)) for a nontrivial F, often arctan or ln of a product.
- **Cues:** A derivative like (xeˣ)′ = eˣ(x+1) hiding in the numerator, with a power of (xeˣ) in the denominator.
- **Level:** college/kaizo. **Time:** 1–3 min.
- **Example:** ∫ e^{2x}(x² + x)/((xeˣ)⁴ + 1) dx = ½ arctan(x²e^{2x}) [verified] (MIT 2025 Q13).

---

### 1D. Symmetry and reflection

#### `symmetry-odd-even`
- **What:** On [−a, a], odd parts vanish and even parts double.
- **Cues:** A symmetric interval, plus odd factors such as x³, sin x, tan x, or ln((1+x)/(1−x)).
- **Level:** HS. **Time:** 5–30 s.
- **Example:** ∫_{−1}^{1} (x³ cos x + x²) dx = 2/3 [verified].

#### `king-property`: ∫ₐᵇ f(x) dx = ∫ₐᵇ f(a+b−x) dx
- **What:** Reflect the interval, add the integral to itself, and simplify.
- **Cues:** [0, π/2] with a sin↔cos swap, [0, 1] with x ↔ 1−x, ln(1+tan x) on [0, π/4], or a symmetric denominator f(x) + f(a+b−x).
- **Level:** HS/college. **Time:** 30–90 s.
- **Example:** ∫₀^{π/2} sin x/(sin x + cos x) dx = π/4 [verified]. ∫₀^{π/2} dx/(1 + tan^{√2}x) = π/4 [verified] (Putnam 1980 A3). ∫₀¹ ln(1+x)/(1+x²) dx = π ln2/8 [verified], via x = tan θ followed by King.

#### `x-f-sin-x`: ∫₀^π x f(sin x) dx = (π/2)∫₀^π f(sin x) dx
- **What:** A King corollary that removes the x factor.
- **Cues:** x times a function of sin x (or of cos² x) over [0, π].
- **Level:** college. **Time:** 45–90 s.
- **Example:** ∫₀^π x sin x/(1+cos²x) dx = π²/4 [verified].

#### `exp-odd-symmetry`: ∫₋ₐᵃ f(x)/(1+e^{g(x)}) dx = ∫₀ᵃ f(x) dx (f even, g odd)
- **What:** Adding the x → −x reflection collapses the 1/(1+e^{g}) factor. Base exponents other than e work too.
- **Cues:** 1/(1+eˣ), 1/(1+2^{sin x}) or 1/(1+e^{x³}) with an even numerator on a symmetric interval.
- **Level:** college. **Time:** 30–60 s.
- **Example:** ∫_{−1}^{1} x²/(1+eˣ) dx = 1/3 [verified]. ∫_{−π/2}^{π/2} cos x/(1+e^{sin³x}) dx = 1 [verified].

#### `reciprocal-sub`: x → 1/x on (0, ∞) or [1/a, a]
- **What:** Map (0, 1) onto (1, ∞) and add the two halves.
- **Cues:** (0, ∞) with ln x, 1/(1+x²) or 1/(1+xⁿ). Also intervals like [1/2, 2].
- **Level:** college. **Time:** 30–90 s.
- **Example:** ∫₀^∞ dx/((1+x²)(1+x⁷)) = π/4 for any exponent [verified]. ∫₀^∞ ln x/(1+x²) dx = 0 [verified].

#### `periodicity`
- **What:** ∫₀^{nT} f = n∫₀^T f. A shift by one period leaves the integral unchanged.
- **Cues:** Long intervals like [0, 100π], and |sin|, {x}, or ⌊x⌋-periodic integrands.
- **Level:** HS. **Time:** 15–45 s.
- **Example:** ∫₀^{10π} |sin x| dx = 20 [verified].

#### `geometric-area`
- **What:** Read the integral as the area of a circle segment, triangle or similar shape.
- **Cues:** √(r² − (x−a)²), √(2x − x²), or piecewise-linear integrands.
- **Level:** HS. **Time:** 10–30 s.
- **Example:** ∫₀¹ √(x(1−x)) dx = π/8, the area of a semicircle of radius 1/2 (MIT 2025 Q15).

#### `inverse-function-integral`: ∫ f⁻¹ via the rectangle identity
- **What:** ∫ₐᵇ f(x) dx + ∫_{f(a)}^{f(b)} f⁻¹(y) dy = b f(b) − a f(a).
- **Cues:** An inverse with no closed form (inverse of x³+x, x+eˣ, x eˣ), or a sum of a function's integral and its inverse's integral.
- **Level:** college. **Time:** 1–2 min.
- **Example:** For f(x) = x³ + x, ∫₀² f⁻¹(y) dy = 2·1 − ∫₀¹ (x³+x) dx = 5/4 [verified]. ∫₁^e ln x dx + ∫₀¹ eˣ dx = e.

#### `lambert-w`
- **What:** Use the substitution x = w eʷ, so dx = (1+w)eʷ dw. This is a special case of the inverse-function technique.
- **Cues:** W(x) appearing explicitly, or an inverse of x eˣ.
- **Level:** kaizo. **Time:** 1–2 min.
- **Example:** ∫₀^e W(x) dx = e − 1 [verified]. Indefinite: ∫ W(x) dx = x(W − 1 + 1/W) [verified].

---

### 1E. Piecewise, discrete and non-smooth

#### `abs-value-splitting`
- **What:** Split the interval at the sign changes.
- **Cues:** |polynomial|, |sin x|, |ln x|.
- **Level:** HS. **Time:** 30–90 s.
- **Example:** ∫_{−1}^{2} |x²−1| dx = 8/3 [verified].

#### `floor-ceiling`
- **What:** Split at the jump points, which turns the integral into a finite or infinite sum. Summation by parts or telescoping often finishes it.
- **Cues:** ⌊x⌋, ⌈x⌉, ⌊x²⌋, ⌊1/x⌋, ⌊log₂x⌋, or ⌊√x⌋ in a denominator.
- **Level:** HS → kaizo, depending on the inner function. **Time:** 1–4 min.
- **Example:** ∫₀² ⌊x²⌋ dx = 5 − √2 − √3 [verified]. ∫₀^∞ ⌊x⌋e^{−x} dx = 1/(e−1) [verified]. The kaizo anchor is MIT 2025 Finals P2, ∫₀^∞ dx/(x + 1 + ⌊2√x⌋)² = 2π²/3 − 73/12 [corrected integrand; numerically verified].

#### `fractional-part`
- **What:** Write {x} = x − ⌊x⌋, then split and sum. Sums over 1/n often produce γ or ζ values.
- **Cues:** {1/x}, {x}², or {nx}.
- **Level:** college/kaizo. **Time:** 1–3 min.
- **Example:** ∫₀¹ {1/x} dx = 1 − γ [verified].

#### `min-max-piecewise`
- **What:** Locate the crossover points of max(f, g) or min(f, g) and split there.
- **Cues:** max or min in the integrand, sgn, or a piecewise definition.
- **Level:** HS → kaizo. **Time:** 1–5 min.
- **Example:** ∫₀² max(x, x²) dx = 1/2 + 7/3 = 17/6. The kaizo anchor is MIT 2025 Finals P4, whose max/min of trig absolute values integrates to π.

#### `binomial-floor` / discrete-sum integrand
- **What:** The integrand is constant on unit intervals, so the integral is a sum. Use hockey-stick or Faulhaber-type identities.
- **Cues:** C(⌊x⌋, k) or φ^{⌊x⌋}.
- **Level:** college/kaizo. **Time:** 1–3 min.
- **Example:** ∫₀^{10} ((1+√5)/2)^{⌊x⌋} dx = Σ_{k=0}^{9} φᵏ = φ¹¹ − φ = 99 + 44√5 ≈ 197.39 [corrected: the 193 quoted earlier is wrong for this integrand; the original MIT 2025 Finals P3 statement may differ, so re-check the source]. The route is Σφᵏ = (φ¹⁰ − 1)/(φ − 1) together with Lucas numbers.

---

### 1F. Parameters, series and limits

#### `feynman`: differentiation under the integral sign
- **What:** Introduce a parameter I(a), differentiate in a, integrate the simpler result, and fix the constant with a boundary value.
- **Cues:** (xᵃ − 1)/ln x, ln(1 + a x²), e^{−x²}cos(bx), or sin x/x. Also any integrand where a parameter would kill a log or a 1/x.
- **Level:** college/kaizo. **Time:** 2–4 min.
- **Example:** ∫₀¹ (x−1)/ln x dx = ln 2 and ∫₀¹ (x³−1)/ln x dx = ln 4 [verified]. ∫_{−∞}^{∞} e^{−x²}cos 2x dx = √π/e [verified]. ∫₀^∞ ln(1+x²)/(1+x²) dx = π ln 2 [verified]. ∫₀¹ arctan x/(x√(1−x²)) dx = (π/2) ln(1+√2) [verified].

#### `parameter-differentiation-of-known` (differentiate a known closed form)
- **What:** Start from ∫₀^∞ e^{−ax²} = ½√(π/a) or ∫₀^∞ e^{−ax} = 1/a and differentiate in a to get moments.
- **Cues:** xⁿ times a standard kernel.
- **Level:** college. **Time:** 30–90 s.
- **Example:** ∫₀^∞ x²e^{−x²} dx = √π/4 [verified].

#### `laplace-transform` trick
- **What:** Write 1/x = ∫₀^∞ e^{−xt} dt, swap the order of integration, and integrate in x first.
- **Cues:** sin x/x or (1−cos x)/x² combined with e^{−x}.
- **Level:** kaizo. **Time:** 2–4 min.
- **Example:** ∫₀^∞ e^{−x} sin x/x dx = π/4 [verified].

#### `fubini-swap` (double-integral representation)
- **What:** Write part of the integrand as an integral, e.g. (e^{−ax²} − e^{−bx²})/x² = ∫ₐᵇ e^{−tx²} dt, then swap the order.
- **Cues:** A difference of similar functions divided by a power of x.
- **Level:** kaizo. **Time:** 2–4 min.
- **Example:** ∫₀^∞ (e^{−x²} − e^{−2x²})/x² dx = √π(√2 − 1) [verified].

#### `frullani`: ∫₀^∞ (f(ax) − f(bx))/x dx = (f(0) − f(∞)) ln(b/a)
- **Cues:** A difference of the same function at two scalings, divided by x.
- **Level:** college. **Time:** 20–60 s.
- **Example:** ∫₀^∞ (e^{−x} − e^{−3x})/x dx = ln 3 [verified]. ∫₀^∞ (arctan 2x − arctan x)/x dx = (π/2) ln 2 [verified].

#### `dirichlet-integral`
- **What:** ∫₀^∞ sin x/x dx = π/2 and its relatives.
- **Cues:** sin(ax)/x, sin²x/x², or sin³x/x.
- **Level:** college. **Time:** 15–90 s.
- **Example:** ∫₀^∞ sin²x/x² dx = π/2 [verified].

#### `gaussian`
- **What:** ∫_{−∞}^{∞} e^{−x²} dx = √π. Complete the square in the exponent and use moments.
- **Cues:** e^{−ax² + bx}.
- **Level:** college. **Time:** 20–60 s.
- **Example:** ∫_{−∞}^{∞} e^{−x² + 2x} dx = e√π.

#### `beta-gamma`
- **What:** Γ(s) = ∫₀^∞ x^{s−1}e^{−x} dx and B(a,b) = ∫₀¹ x^{a−1}(1−x)^{b−1} dx = 2∫₀^{π/2} sin^{2a−1} cos^{2b−1}. Also ∫₀^∞ x^{s−1}/(1+x) dx = π/sin(πs) (reflection formula).
- **Cues:** xᵃ(1−x)ᵇ, (ln(1/x))ˢ, xⁿe^{−x}, 1/(1+xⁿ) on (0, ∞), or fractional powers of sin and cos.
- **Level:** college/kaizo. **Time:** 30–120 s.
- **Example:** ∫₀¹ x²(1−x)³ dx = 1/60. ∫₀^∞ x³e^{−x} dx = 6. ∫₀^∞ dx/(1+x⁴) = π/(2√2). ∫₀^{π/2} √(sin x cos x) dx = Γ(3/4)²/√π [all verified].

#### `series-expansion`
- **What:** Expand the integrand as a power or Taylor series, integrate term by term, and recognize the resulting sum.
- **Cues:** ln(1±x)/x, arctan x/x, x^{−x}, or an integrand written as Σ.
- **Level:** college/kaizo. **Time:** 1–3 min.
- **Example:** ∫₀¹ ln(1−x)/x dx = −π²/6 [verified]. ∫₀¹ ln(1+x)/x dx = π²/12 [verified]. ∫₀¹ x^{−x} dx = Σ n^{−n} (Sophomore's dream) [verified]. ∫₀¹ Σ_{k≥1} (−1)ᵏx^{2k} dx = π/4 − 1 (MIT 2025 Q20).

#### `geometric-series-swap`
- **What:** Expand 1/(1−x), 1/(eˣ−1) or 1/(1+x²) as a geometric series and swap sum and integral. This produces ζ and η values.
- **Cues:** Bose–Einstein or Fermi–Dirac kernels (1/(eˣ ∓ 1)), or ln x over (1−x).
- **Level:** college/kaizo. **Time:** 1–3 min.
- **Example:** ∫₀^∞ x/(eˣ−1) dx = π²/6. ∫₀¹ ln x/(1−x) dx = −π²/6. ∫₀¹ ln²x/(1−x) dx = 2ζ(3) [all verified].

#### `limits-riemann-sum`
- **What:** lim (1/n)Σ f(k/n) = ∫₀¹ f. Bees sometimes pose a limit of sums or products, and taking logs converts a product into a sum.
- **Cues:** Σ_{k=1}^{n} with k/n inside, or (n!/nⁿ)^{1/n}.
- **Level:** HS/college. **Time:** 30–90 s.
- **Example:** lim_{n→∞} Σ_{k=1}^{n} 1/(n+k) = ∫₀¹ dx/(1+x) = ln 2 [verified]. lim (n!/nⁿ)^{1/n} = 1/e.

#### `limit-of-integrals` (concentration / dominated convergence)
- **What:** n xⁿ⁻¹ concentrates mass near x = 1, so lim n∫₀¹ x^{n−1} f(x) dx = f(1).
- **Cues:** lim_{n→∞} of an integral containing xⁿ or n·(…).
- **Level:** college. **Time:** 30–90 s.
- **Example:** lim_{n→∞} n∫₀¹ x^{n−1}/(1+x) dx = 1/2 [verified].

#### `ftc-leibniz`: FTC / Leibniz rule
- **What:** d/dx ∫_{a(x)}^{b(x)} f(t) dt = f(b)b′ − f(a)a′. Also covers integrals of functions that are themselves defined as integrals, handled by IBP.
- **Cues:** A derivative of an integral, or a nested integral sign.
- **Level:** HS/college. **Time:** 20–60 s.
- **Example:** ∫₀¹ (∫ₓ¹ e^{t²} dt) dx = ∫₀¹ t e^{t²} dt = (e−1)/2.

#### `infinite-expression`: power tower / nested radical / continued fraction
- **What:** Solve the self-similar fixed-point equation y = F(x, y) first, then integrate y.
- **Cues:** "…" inside the integrand, as in √(x√(x√(x…))), √(x + √(x + …)), x^{x^{x…}}, or continued fractions.
- **Level:** HS/college (the trick is fast, the shock is high). **Time:** 30–90 s.
- **Example:** √(x√(x√x…)) = x, so ∫ of it is x²/2. ∫₀² √(x + √(x + ⋯)) dx = ∫₀² (1+√(1+4x))/2 dx = 19/6 [verified]. At x = 0 the expression is ambiguous (0 or 1), but only on a measure-zero set. MIT 2025 Q12 has an infinite product of radicals with varying exponents that collapses to a power of x.

#### `telescoping-product` (cos x/2 · cos x/4 ⋯)
- **What:** ∏_{k≥1} cos(x/2ᵏ) = sin x/x. Telescoping sums of functions work the same way.
- **Cues:** An infinite product of cosines with halving arguments.
- **Level:** kaizo (combined with sin x/x results). **Time:** 1–2 min.
- **Example:** ∫₀^∞ ∏_{k≥1} cos(x/2ᵏ) · (sin x/x) dx = ∫₀^∞ sin²x/x² dx = π/2.

#### `functional-equation`
- **What:** The integrand f is defined implicitly by a relation such as f(x) + f(1−x) = g or f(x) + 2f(1/x) = x. Solve for f, or integrate the relation directly.
- **Cues:** The problem states a relation instead of a formula.
- **Level:** college. **Time:** 1–2 min.
- **Example:** If f(x) + 2f(1/x) = x on [1, 2] ∪ [1/2, 1], solving gives f(x) = (2/x − x)/3. Integrate that.

---

### 1G. Complex, special-function and kaizo methods

#### `complex-exponential`
- **What:** Write cos = Re e^{ix} and integrate the exponential. Also covers generating functions like e^{cos x}cos(sin x) = Re e^{e^{ix}}.
- **Cues:** eᵃˣ cos bx, or composite trig inside an exponential over [0, 2π].
- **Level:** college/kaizo. **Time:** 30–120 s.
- **Example:** ∫₀^{2π} e^{cos x}cos(sin x) dx = 2π [verified]. ∫ eˣ cos x dx = Re ∫ e^{(1+i)x} dx = eˣ(sin x + cos x)/2.

#### `contour`: residues
- **What:** Close a contour in the upper half plane, or use a keyhole or a rectangle.
- **Cues:** Rational functions on ℝ, cos(ax)/(polynomial), or xˢ⁻¹/(1+x).
- **Level:** kaizo. Most bees avoid requiring it, but a contour solution is usually the fastest route. **Time:** 1–3 min.
- **Example:** ∫₀^∞ cos x/(1+x²) dx = π/(2e) [verified]. ∫_{−∞}^{∞} dx/(1+x²)² = π/2 [verified].

#### `poisson-kernel` / log of a quadratic in cos
- **What:** ∫₀^π ln(1 − 2a cos x + a²) dx = 0 for |a| ≤ 1, and 2π ln|a| for |a| > 1.
- **Cues:** ln(a² − 2a cos x + 1), or 1/(1 − 2a cos x + a²).
- **Level:** kaizo. **Time:** 30–90 s if known.
- **Example:** ∫₀^π ln(5/4 − cos x) dx = 0 [verified].

#### `log-sine`
- **What:** ∫₀^{π/2} ln sin x dx = −(π/2) ln 2, derived with King plus a doubling argument.
- **Cues:** ln sin, ln cos or ln tan on [0, π/2] or [0, π], or x ln sin x.
- **Level:** college/kaizo. **Time:** 1–3 min.
- **Example:** ∫₀^{π/2} ln sin x dx = −(π/2) ln 2 [verified]. ∫₀^π x ln sin x dx = −(π²/2) ln 2 [verified].

#### `catalan`: integrals evaluating to G
- **What:** G = Σ(−1)ⁿ/(2n+1)² = ∫₀¹ arctan x/x dx = −∫₀^{π/4} ln tan x dx.
- **Cues:** arctan x/x, ln tan, x/cosh x, or K(k) integrals.
- **Level:** kaizo. **Time:** 1–2 min.
- **Example:** ∫₀¹ arctan x/x dx = G. ∫₀^{π/4} ln tan x dx = −G. ∫₀^∞ x/cosh x dx = 2G [all verified].

#### `polylog`: dilogarithm / ζ values
- **What:** Use Li₂ and Li₃ identities (Euler reflection, Landen), Euler sums, and ζ(2), ζ(3).
- **Cues:** Products of logs: ln x ln(1−x), ln²x/(1−x), ln(1−x)/x.
- **Level:** kaizo. **Time:** 2–5 min.
- **Example:** ∫₀¹ ln x ln(1−x) dx = 2 − π²/6 [verified]. ∫₀¹ ln²x/(1−x) dx = 2ζ(3) [verified].

#### `glasser`: Glasser's master theorem / Cauchy–Schlömilch
- **What:** ∫_{−∞}^{∞} F(x − 1/x) dx = ∫_{−∞}^{∞} F(x) dx. More generally, x − Σ aₖ/(x − bₖ) with aₖ > 0 preserves the integral.
- **Cues:** (x − 1/x)² or (x − a/x) inside an even kernel on ℝ or (0, ∞).
- **Level:** kaizo. **Time:** 30–90 s if known.
- **Example:** ∫_{−∞}^{∞} e^{−(x−1/x)²} dx = √π. ∫_{−∞}^{∞} dx/(1 + (x−1/x)²) = π [both verified].

#### `hyperbolic-kernel` (x/sinh x, x/cosh x, and similar)
- **What:** Expand the kernel as a geometric series in e^{−x}, which gives η or β (Dirichlet beta) values.
- **Cues:** xⁿ/sinh x or xⁿ/cosh x on (0, ∞).
- **Level:** kaizo. **Time:** 1–3 min.
- **Example:** ∫₀^∞ x/sinh x dx = π²/4 [verified].

#### `ramanujan-mellin` (Ramanujan master theorem, Mellin transforms)
- **What:** Read moments off a power series: ∫₀^∞ x^{s−1}Σ φ(k)(−x)ᵏ/k! dx = Γ(s)φ(−s).
- **Level:** kaizo, rarely live. **Time:** 2–5 min.
- **Example:** It reproduces ∫₀^∞ x^{s−1}/(1+x) dx = π/sin(πs).

#### `special-function-answer` (erf, Si, Li₂, Ei, elliptic)
- **What:** Some bees accept answers in terms of named special functions. Most HS and college bees do not, so the generator should avoid these unless it targets kaizo explicitly.
- **Level:** kaizo.

---

## 2. Problem-construction methods (how setters reverse-engineer problems)

Organizers rarely publish their process. The MIT problems are written by math graduate students,
and the UK bee by a small rotating student team. Inspecting their problem sets alongside the
technique guides shows a consistent set of moves. Each method below has an ID that generator
skills can cite.

### `C-differentiate-answer`: start from F and differentiate
1. Pick a "nice" F(x) built from 2–3 elementary pieces, e.g. sin x/ln x, eˣ/(x+2), arctan(x²e^{2x}), or x^x.
2. Compute F′ and simplify it until the derivative structure is **not obvious**. Use a common denominator, expand, then partially re-factor.
3. Check that the integrand looks natural, i.e. no telltale leftover pieces.
- Works for: `quotient-rule-reverse`, `product-rule-reverse`, `chain-recognition`, `cancelling-nonelementary`, `log-diff-reverse`. MIT 2025 Q7 and Q13 are clear examples.
- Control: difficulty grows with the number of composed layers in F and with how far the simplification scrambles F′.

### `C-disguise-substitution`: apply a substitution in reverse
- Start from a known integral ∫ g(u) du, choose u = φ(x), and present ∫ g(φ(x))φ′(x) dx with simplification applied.
- For definite integrals, transform the limits. Choose φ so that the new limits are "natural" (0, 1, π/2, ∞, e).
- Layering two substitutions, e.g. x = tan θ followed by θ ↦ π/4 − θ, makes the trick harder to see.

### `C-symmetry-injection`: King, odd/even or reciprocal symmetry
- **King:** Choose any g with g(x) + g(a+b−x) = constant (sin/(sin+cos), 1/(1+tanᵏ), f(x)/(f(x)+f(a+b−x))). The integral then equals (constant)·(b−a)/2 no matter how ugly f is. This is the main source of "looks impossible, answer is π/4" problems.
- **Odd/even:** Add an odd "garbage" term to an easy even integrand, e.g. x⁵ cos(x²) + ln((1+x)/(1−x)) + an even polynomial.
- **exp-odd:** Wrap an easy even f as f(x)/(1 + a^{odd(x)}).
- **Reciprocal:** On (0, ∞), use 1/((1+x²)(1+x^{anything})) or ln x · (an even function of ln x).
- **Pitfall:** confirm that the "garbage" part is integrable. Odd terms with non-integrable singularities only give a principal value, so reject them.

### `C-parameter-insertion`: Feynman in reverse
- Take a family I(a) with a known closed form, e.g. ∫₀¹ (xᵃ − 1)/ln x dx = ln(a+1), ∫₀^∞ e^{−ax²}cos bx dx, or ∫₀^{π/2} ln(a² cos² + b² sin²) dx = π ln((a+b)/2). Then:
  - set a to a specific value, giving the "impossible-looking" problem, or
  - differentiate in a to manufacture moment problems.

### `C-series-to-constant`: target a constant via series
- Choose the target first (π²/6, π²/12, ζ(3), G, ln 2, 1 − γ) and pick the matching kernel:
  - π²/6 or π²/12: ln(1∓x)/x on [0, 1], x/(eˣ ∓ 1), or ln x/(1 ∓ x).
  - ζ(3): ½∫₀¹ ln²x/(1−x) dx, ½∫₀^∞ x²/(eˣ−1) dx, 4∫₀¹ ln²(1+x)/x dx [all verified].
  - G: arctan x/x, ln tan, or x/cosh x.
  - γ: ∫₀¹ {1/x} dx = 1 − γ, or ∫₀^∞ e^{−x} ln x dx = −γ [verified].
- Then disguise the kernel with `C-disguise-substitution`, e.g. x = e^{−t} or x = tan θ.

### `C-discrete-piecewise`: floor / fractional / max-min
- Pick a known finite sum (telescoping, geometric, hockey-stick, Fibonacci or Lucas) and encode it as ∫ of a step function. Choose the bounds so the sum terminates cleanly.
- Use ⌊x²⌋ or ⌊√x⌋ to produce surds, and ⌊1/x⌋ to produce ζ or γ.

### `C-identity-collapse`: integrands that collapse to something trivial
- Write a trivial integrand (1, x, √x, 4 sin³x) in an elaborate but correct form: a product of reciprocal trig functions, 3 sin x − sin 3x, nested radicals, power towers, or infinite sums with a closed form. These are quick, high-shock qualifier problems.

### `C-combine-tricks`: stacking for higher difficulty
- Chain 2–3 techniques where each step's output is the next step's input: substitution → King → known integral, or IBP → Frullani, or floor → series → ζ. MIT finals problems typically stack 2–3 non-trivial steps under a 5-minute limit.

### Choosing "nice" answers
- **Preferred definite answers:** small rationals, π/4, π/2, π²/4, π²/12, π²/6, ln 2, ln 3, (π/8) ln 2, π/(2√2), π/√3, √π, e − 1, 1/(e−1), 2ζ(3), G, 1 − γ.
- **Indefinite:** the antiderivative should be a single compact expression with at most two terms, and it should look surprising relative to the integrand.
- Avoid answers that need the solver to simplify nested radicals or obscure log identities unless that is the point. If the natural form of an answer is ugly, change the bounds or coefficients rather than accept it.

### Controlling difficulty and time
- **Levers that increase difficulty:** the number of trick steps, the obscurity of the key insight, how much disguise sits on top, arithmetic burden (partial fractions with many terms, surds), and whether the solver needs a special-constant identity.
- **Levers that decrease difficulty:** standard limits, an integrand that visibly contains its own derivative structure, "textbook" coefficients.
- **Time** is driven mostly by mechanical burden, not by insight. A one-insight problem with a 10-second finish has low time and can still be hard.

### Avoiding unintended shortcuts and ugly answers
- **Shortcut audit:** before accepting a "hard" problem, try the cheap techniques: odd/even, King, u-sub, the derivative of an obvious candidate, and plain CAS integration. If a 10-second route exists, either reclassify the problem as easy or rework it.
- **Answer-form audit:** compute the answer in exact form with sympy (or by hand), then try `nsimplify`/`identify` on the numeric value against a basis such as [π, ln2, √2, √3, G, ζ(3), γ, e]. If PSLQ finds a shorter equivalent form, use that one.
- **Interval audit:** check for singularities and sign changes inside the interval (abs, sqrt or log domains), and for branch jumps in arctan or Weierstrass-type antiderivatives.

---

## 3. Difficulty calibration rubric (1–10) and time rubric

The scale is shared across levels, so an HS-hard problem is about a 5. "HS bee" refers to typical
high-school or community-college bees; "college bee" refers to MIT- or UK-style bees.

| D | Label | Description | Typical techniques | Anchor example | Used in |
|---|---|---|---|---|---|
| 1 | Warm-up | Direct antiderivative or one obvious u-sub | `basic-antiderivative`, `u-sub` | ∫ x e^{x²} dx = e^{x²}/2 | HS qualifier |
| 2 | Easy | One standard technique with no disguise | `ibp`, `trig-powers`, `log-derivative` | ∫ x eˣ dx = (x−1)eˣ | HS qualifier |
| 3 | Routine | Standard technique plus some algebra, or a 2-step chain | `partial-fractions`, `trig-sub`, `ibp-cyclic`, `wallis` | ∫ eˣ sin x dx; ∫₀^{π/2} sin⁶x dx = 5π/32 | HS rounds / MIT qualifier |
| 4 | Recognition | One trick that must be spotted, quick afterward | `symmetry-odd-even`, `algebraic-simplification`, `geometric-area`, `periodicity` | ∫₋₁¹ (x³cos x + x²) dx = 2/3; MIT 2025 Q6 = 2π | MIT qualifier |
| 5 | Competition-standard | A named trick, or a well-disguised standard method | `king-property`, `product-rule-reverse`, `exp-odd-symmetry`, `conjugate-multiply`, `floor-ceiling` (easy) | ∫₀^{π/2} sin x/(sin x+cos x) dx = π/4; ∫ eˣ(x+1)/(x+2)² dx | HS finals / MIT regular season |
| 6 | Solid college | A trick plus moderate computation, or a less common trick | `weierstrass`, `reciprocal-pair`, `inverse-function-integral`, `frullani`, `beta-gamma` | ∫₀^{2π} dx/(2+cos x) = 2π/√3; ∫ (x²+1)/(x⁴+1) dx | MIT regular season |
| 7 | Hard college | Two stacked tricks, or a heavily disguised derivative | `feynman`, `quotient-rule-reverse` (disguised), `chain-recognition`, `x-f-sin-x`, `euler-sub` | ∫₀¹ (x−1)/ln x dx = ln 2; MIT 2025 Q13 | MIT quarter/semifinals |
| 8 | Elite | Specialized knowledge or a constant target | `series-expansion` to ζ, `log-sine`, `geometric-series-swap`, `fractional-part`, `dirichlet-integral` | ∫₀¹ {1/x} dx = 1 − γ; ∫₀^π x ln sin x dx | MIT semis/finals |
| 9 | Kaizo | 3+ stacked steps or obscure theorems, with a tight time limit | `glasser`, `catalan`, `polylog`, `contour`, `poisson-kernel`, difficult floor sums | MIT 2025 Finals P2 (= 2π²/3 − 73/12) | MIT finals |
| 10 | Kaizo-max | Beyond live-bee feasibility. A strong solver needs more than 5 min, and the problem may need a special-function identity | `polylog` (Li₃), `ramanujan-mellin`, elliptic integrals | ∫₀¹ ln²(1+x)/x dx = ζ(3)/4 [verified] (needs Li₃ at 1/2 and Landen-type identities) | Tiebreakers, "for fun" sets |

**HS vs. college:**
- An HS bee tops out around D6. HS problems never require Γ/B, polylogs, contour integration or Feynman. Weierstrass, King and floor problems are the HS "hard" tier.
- A college bee qualifier sits at D2–D5, the regular season at D4–D7, and the finals at D7–D9.

### Time-to-solve rubric (single strong solver, live bee)

| T | Range | Meaning |
|---|---|---|
| T1 | ≤ 20 s | Recognize and write |
| T2 | 20–60 s | One short computation (MIT qualifier pace: 1 min/problem) |
| T3 | 1–2 min | A couple of lines of work |
| T4 | 2–3 min | A full page or a delicate computation (typical regular-season limit of 3–4 min) |
| T5 | 3–5 min | Near the MIT finals limit (5 min) |
| T6 | > 5 min | Unsuitable for live play; use in written or team rounds (UK Bee Round 1: 30 problems in 2 h) |

Difficulty and time are **separate axes**. ∫₀^{π/2} 1/(1+tan^{√2}x) dx is D5/T1, while
∫₀¹ dx/(1+x³) is D3/T4. Generators should target both.

---

## 4. Shock-factor rubric (1–5)

"Shock" is the gap between how the problem *looks* and how it *resolves*: an apparently impossible
integrand with a trivial or beautiful answer, or the reverse. It drives audience enjoyment and is
independent of difficulty.

| S | Definition | Anchor example |
|---|---|---|
| 1 | Looks as hard as it is. Nothing surprising. | ∫ x³eˣ dx; ∫₀¹ dx/(1+x³) |
| 2 | Mild surprise: a clean answer from a messy-looking setup, or a well-known trick | ∫ sec⁴x − tan⁴x dx = 2 tan x − x |
| 3 | Clear "aha": the key observation collapses a lot of complexity | ∫₀^{π/2} sin x/(sin x+cos x) dx = π/4; ∫ eˣ(x+1)/(x+2)² dx = eˣ/(x+2) |
| 4 | Looks impossible or non-elementary but resolves cleanly, or has an exotic but very clean answer | ∫₀^{π/2} dx/(1+tan^{√2}x) = π/4; ∫₀^∞ dx/((1+x²)(1+x⁷)) = π/4; ∫ x^{1/ln x} dx = ex; ∫₀² √(x+√(x+⋯)) dx = 19/6 |
| 5 | Absurd-looking (infinite towers, a wall of trig, max/min of absolute values, floor of surds) with an answer like 0, 1, 2π or a tiny rational, or a striking constant from an innocent integrand | MIT 2025 Q6 (six trig functions → 2π); MIT 2025 Finals P4 (max/min of trig absolute values → π); ∫_{−∞}^{∞} e^{−(x−1/x)²} dx = √π; ∫₀¹ {1/x} dx = 1 − γ |

Construction heuristics for shock: King or odd/even with heavy garbage terms (S4–5),
`C-identity-collapse` (S4–5), Glasser (S4), and integer or π answers from transcendental
integrands (S3–5).

---

## 5. Answer-format conventions

From published bee rules (MIT, UF UMS, the UK Bee) and common practice:

- **Constant of integration:** MIT qualifiers state explicitly that you do not need +C, and do
  not need absolute value bars inside logarithms. Many local bees require +C on indefinite
  integrals. Recommendation: store the canonical answer **without** +C, and make the policy
  configurable when rendering.
- **Log absolute values:** follow MIT practice. Write ln(x²+1) without bars because the argument
  is positive, and allow ln x where the domain is implicit.
- **Closed form:** answers must be exact closed forms. UF's 2025 written exam explicitly bans
  infinite series. Numeric decimals are not accepted.
- **Simplest form:** combine logs where natural (ln 4 vs 2 ln 2 are both fine). Rationalize only
  when clearly simpler. Any algebraically equivalent form is accepted, and moderators check
  equivalence. For a generator, store one canonical form plus 1–3 accepted alternatives, e.g.
  π/(2√2) vs π√2/4, or −ln|cos x| vs ln|sec x|.
- **Accepted constants:** π, e, ln of integers, square roots or other radicals, and (in college
  bees) γ, G, ζ(3), Γ values such as Γ(1/4) or Γ(3/4), and φ. Special functions such as erf, Si,
  Li₂, W and elliptic K are accepted only if the bee says so. Use them as answers only in kaizo
  sets, and flag them.
- **Indefinite vs definite:** a definite answer must be a number. An indefinite answer is a
  function, valid on a stated or obvious domain. Antiderivatives that differ by a constant
  (e.g. −cos²x/2 vs sin²x/2) are equivalent, so a generator's checker must compare **derivatives**
  or differences up to a constant, never raw strings.
- **Domain conventions:** for indefinite problems with √ or ln, assume the natural domain where
  the integrand is real, typically x > 0.

---

## 6. Common pitfalls when generating problems, and how to verify

### Pitfalls

| Pitfall | Example / symptom | Mitigation |
|---|---|---|
| Accidentally non-elementary antiderivative | Perturbing ∫ e^{x²}(2x²+1) to ∫ e^{x²}(2x²+2) breaks the cancellation | Generate by differentiation (`C-differentiate-answer`). Verify d/dx(answer) − integrand ≡ 0 |
| Divergent integral | ∫₀¹ dx/x hidden inside King or odd/even garbage; ∫₀^∞ sin x/x² | Check endpoint and interior singularities (sympy `singularities`, series at endpoints). Use mpmath `quad` with error estimates and check convergence with tighter tolerances |
| Principal-value-only "odd cancellation" | ∫_{−1}^{1} dx/x "= 0" | Reject: every term must be absolutely integrable |
| Branch / discontinuous antiderivative | Weierstrass on [0, 2π]; arctan((x²−1)/(√2x)) jumps at x = 0; sympy adds `floor` corrections | Evaluate definite answers numerically, never by plugging in an antiderivative blindly. Check antiderivative continuity on the interval |
| Hidden absolute value | √(1+sin 2x) = \|sin x+cos x\|; √(x²) = \|x\| | Numerically compare the integrand to the "simplified" form at random points across the whole interval |
| CAS-only answer | The answer only simplifies with hypergeometric or Meijer-G identities | Require a human-solvable path. Store the intended solution sketch and reject when none exists |
| Ugly / non-canonical answer | sympy returns RootSum, `atan2`, nested surds, or I·log forms | Use `nsimplify` or mpmath `identify`/`pslq` against a constant basis. Tweak parameters until the answer is clean |
| Ambiguous notation | ln²x (ln(x)² vs ln ln x); sin⁻¹; x^{x^x} associativity; ⌊x⌋/2 vs C(⌊x⌋, 2) | Fix a rendering convention (prefer (ln x)², arcsin, explicit parentheses) |
| Unintended shortcut | A "Feynman" problem that is really a u-sub | Run the cheap-technique checklist in section 2. Have a solver agent attempt the problem blind and time-box it |
| Complex values / domain | √(x−2) on [0, 1]; ln of negative values; x^x for x < 0 | Check the integrand is real and finite at about 200 sample points |
| Infinite-expression convergence | √(x+√(x+…)) at x = 0; x^{x^{x…}} converges only for e^{−e} ≤ x ≤ e^{1/e} | Restrict the interval to the convergence region, and state the convention |

### Verification recipe (used for this document)

```python
import mpmath as mp; mp.mp.dps = 30
# definite: numeric vs. claimed (split at kinks/jumps; use quadosc for oscillatory tails)
v = mp.quad(f, [a, kink1, kink2, b]); assert abs(v - claimed) < 1e-12
# identify a constant
mp.identify(v, ['pi', 'log(2)', 'catalan', 'zeta(3)', 'euler', 'sqrt(2)', 'sqrt(3)'])

from sympy import symbols, diff, N, Rational
x = symbols('x', positive=True)
# indefinite: differentiate the claimed answer, compare at random rational points
d = diff(F, x) - f; assert all(abs(N(d.subs(x, p), 30)) < 1e-20 for p in points)
```

Notes from verifying this document:

- **Floor and abs integrands:** give mpmath the breakpoints explicitly. Without them, ∫₀^∞ ⌊x⌋e^{−x} dx came out about 1e−4 off. For ⌊1/x⌋ and {1/x}, sum over the intervals [1/(n+1), 1/n].
- **sympy 1.14 failures:** it failed on ∫ dx/(x√(x²+x+1)), which is elementary via Euler substitution. It returned a floor-corrected antiderivative for ∫ dx/(2+cos x). sympy failure is therefore not proof of non-elementarity, and a sympy success can hide branch terms. Always verify numerically.
- **Wrong formula caught:** for ∫₀^{π/2} √(sin x cos x) dx, a hand formula was wrong, and the numeric check caught it. The correct value is Γ(3/4)²/√π.
- **Ambiguous rendering:** a scraped MIT problem (2025 Q11) was garbled by PDF extraction. ⌊x⌋/2 and C(⌊x⌋, 2) both disagreed with the published answer, so scraped problems need re-verification before use.

---

## 7. Sources

- MIT Integration Bee home page with archives (2010–2026 qualifiers, regular season, quarter/semi/finals, answers): https://math.mit.edu/~yyao1/integrationbee.html
  - The 2025 qualifier answers and 2025 finals PDFs were used as anchors: https://math.mit.edu/~yyao1/pdf/qualifying_round_2025_answers.pdf, https://math.mit.edu/~yyao1/pdf/2025_finals.pdf
  - The 2011 qualifier rules say +C and abs bars in logs are not required: https://math.mit.edu/~yyao1/pdf/qualifying_round_2011_test.pdf
- V. Gupta & A. Jones, *UK University Integration Bee Basic Techniques Guide*. It covers odd/even, reflection, recurrences, Wallis, the inverse integral, the T-substitution, floor integrals, trig identities and introducing constants: https://integration.soc.srcf.net/UK_University_Integration_Bee_Techniques_Guide.pdf
- UK University Integration Bee past competitions page (format, difficulty ordering, setter team): https://integration.soc.srcf.net/pastcomp.html
- Heidelberg Integration Bee integration guide (King's rule, Weierstrass, Feynman, reduction formulas, power series, floor): https://www.dpg-physik.de/vereinigungen/fachuebergreifend/ak/akjdpg/regional/rg-heidelberg/heidelberg-integration-bee/integration-guide.pdf
- UF UMS 2024 Integration Bee Rules (5-minute limit, difficulty tiers, Calc II scope): https://ums.math.ufl.edu/wp-content/uploads/sites/135/2024/03/2024_Integration_Bee_Rules.docx_2.pdf
- UF 2025 qualifying exam ("closed form, no infinite series"): https://ums.math.ufl.edu/wp-content/uploads/sites/135/2026/02/IntegrationBee2025QualifyingExam.pdf
- *The Tech*, "MIT Integration Bee Hosts 44th Annual Competition" (2025): https://thetech.com/2025/02/06/44th-integration-bee
- Wikipedia, "Integration Bee": https://en.wikipedia.org/wiki/Integration_Bee
- M. L. Glasser & M. Milgram, "Master Theorems for a Family of Integrals": https://arxiv.org/pdf/1403.2281, and an extension of Glasser's master theorem: https://arxiv.org/pdf/2402.17586
- P. J. Nahin, *Inside Interesting Integrals* (Springer, 2nd ed. 2020): Feynman's trick, Frullani, Dirichlet, log-sine, contour, ζ(3) integrals. From background knowledge, not fetched.
- G. Boros & V. Moll, *Irresistible Integrals* (Cambridge, 2004): rational and log integrals, Wallis, Frullani, the Ramanujan master theorem. From background knowledge.
- Gradshteyn & Ryzhik, *Table of Integrals, Series, and Products*: the canonical lookup for verifying closed forms. From background knowledge.
- Putnam 1980 A3 (∫₀^{π/2} dx/(1+tan^{√2}x) = π/4) and JEE Main 2016 (the arctan identity problem, via the UK guide).
- Note on the term "kaizo": no published bee uses it as an official tier. It is this project's label for MIT-finals-and-beyond difficulty.
