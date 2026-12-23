# Finishing toolbox

Known evaluations and shapes, checked numerically in `research/techniques-and-construction.md`. **None of them is an idea, and none is a
starting point.** Every line below is a known problem, and so is any substitution, reflection or change of constants of it. Use them for
three things only: to evaluate a piece that your own idea leads to, to check a value, and to recognize that you have landed on
something known.

## Parametric families I(a)

| Family | Closed form |
|---|---|
| ∫₀¹ (xᵃ − 1)/ln x dx | ln(a+1) |
| ∫₀¹ (xᵃ − xᵇ)/ln x dx | ln((a+1)/(b+1)) |
| ∫₀^∞ (e^{−ax} − e^{−bx})/x dx | ln(b/a) (Frullani) |
| ∫₀^∞ e^{−ax²} dx | ½√(π/a) |
| ∫_{−∞}^{∞} e^{−x²} cos(bx) dx | √π e^{−b²/4} |
| ∫₀^∞ e^{−ax} sin x/x dx | arctan(1/a) |
| ∫₀^{π/2} ln(a² cos²x + b² sin²x) dx | π ln((a+b)/2) |
| ∫₀^π ln(1 − 2a cos x + a²) dx | 0 if \|a\| ≤ 1, 2π ln\|a\| if \|a\| > 1 |
| ∫₀^{2π} dx/(a + b cos x) | 2π/√(a² − b²), a > \|b\| |
| ∫₀^∞ x^{s−1}/(1+x) dx | π/sin(πs), 0 < s < 1 |
| ∫₀^∞ dx/(1+xⁿ) | (π/n)/sin(π/n) |
| ∫₀¹ x^{a−1}(1−x)^{b−1} dx | Γ(a)Γ(b)/Γ(a+b) |
| ∫₀^∞ x^{s−1}e^{−x} dx | Γ(s) |
| ∫₀^{π/2} arctan(b sin x)/sin x dx | (π/2) arsinh b |
| ∫₀^∞ dx/((1+x²)(1+xᵃ)) | π/4, for every a |
| ∫₀^{2π} e^{cos x} cos(nx − sin x) dx | 2π/n! |

Differentiating in a gives moments, e.g. ∫₀^∞ x² e^{−x²} = √π/4. A member of a family with its parameter fixed is a known problem.

## Which constant points to which known kernel
If your answer is one of these, search for the kernel's disguises before going on.

| Target | Kernels |
|---|---|
| π²/6 | −∫₀¹ ln(1−x)/x, ∫₀^∞ x/(eˣ−1), −∫₀¹ ln x/(1−x) |
| π²/12 | ∫₀¹ ln(1+x)/x, ∫₀^∞ x/(eˣ+1) |
| π⁴/90, π⁴/15 | ∫₀^∞ x³/(eˣ−1) = π⁴/15 (sum to ζ(4)) |
| π³/32, π³/16 | ∫₀^∞ x²/cosh x = π³/8; odd-β kernels (β(3) = π³/32) |
| ~~ζ(3), G, γ~~ | **Forbidden targets (house rule 1).** Avoid these kernels unless paired so the non-elementary parts cancel: ln²x/(1−x), arctan x/x on [0,1], ln tan on [0,π/4], x/cosh x, e^{−x} ln x, {1/x}. |
| ln 2 | ∫₀¹ (x−1)/ln x, lim Σ 1/(n+k), ∫₀^{π/2} dx/(1+sin x+cos x) |
| π/4 | King on [0, π/2] with sin/(sin+cos) or 1/(1+tanᵏ); ∫₀^∞ dx/((1+x²)(1+xᵃ)) |
| √π | Gaussian; Glasser ∫ e^{−(x−1/x)²} |
| π²/4 | ∫₀^π x sin x/(1+cos²x), ∫₀^∞ x/sinh x |
| −(π/2) ln 2 | ∫₀^{π/2} ln sin x |

## Answer F for `C-differentiate-answer`

Worn-out F: eˣ·r(x); ln x/x^k; x^x; arctan(g) and ln(g) for g ∈ {x eˣ, x ln x, x + 1/x, sin x + cos x}. Take F from the idea
instead: the quantity that is conserved, the distance, the ratio that stays bounded. Then:
1. Differentiate with sympy, `sp.together`, `sp.expand` the numerator, and partially refactor.
2. Check the result reads like a natural integrand, with no leftover tell such as a lone
   `(x+2)**(-2)` term.
3. Domain: pick where F is real and smooth, and record it in `verification.domain`.

## Symmetry templates (recognize them; do not reuse them bare)

- King: g(x) = h(x)/(h(x) + h(a+b−x)) integrates to (b−a)/2 for any positive h. Ugly h is fine.
- Odd/even: easy even core + odd garbage. The garbage must be integrable everywhere on [−a, a].
- exp-odd: f_even(x)/(1 + c^{g_odd(x)}) on [−a, a] gives ∫₀^a f_even.
- Reciprocal: on (0, ∞), f(x) + f(1/x)/x² structure; ln x × (a function of ln x that is odd).
- x·f(sin x) on [0, π] gives (π/2)∫ f(sin x).

## Discrete shapes (for `C-discrete-piecewise`)

- ⌊x²⌋, ⌊√x⌋ → surds. ⌊1/x⌋ → ζ/γ (only use when the combination is elementary, e.g. ζ(2)/ζ(4)-type sums). c^{−⌊x⌋} → geometric series. φ^{⌊x⌋} → Lucas numbers.
- Multiply by the derivative of the inside (x⌊x²⌋, ⌊ln x⌋/x) to give a substitution shortcut.
- Every floor problem needs a structural shortcut (telescoping, geometric, substitution), not a
  bash over many pieces.
