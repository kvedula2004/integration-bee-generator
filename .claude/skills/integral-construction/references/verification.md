# Filling the `verification:` block

How `harness/ibee.py verify` (`verify_problem`) actually works, and which recipe to use for each
problem shape. Every claim here was tested against the harness.

## Choosing a method

Floating-point checks are only for integrals that floating point can represent. `definite` and
`indefinite` return `UNSTABLE`, which is not a pass, when any of these holds:

| Condition | Limit | Why it matters |
|---|---|---|
| Literal exponent on a non-constant base, in the statement or the integrand | ≥ 100 | Values overflow or collapse to 0 and 1 |
| Constant rate inside a trig or exponential function (`tan(2026*x)`) | ≥ 100 | Sampling and quadrature cannot resolve it |
| Integrand magnitude | > 1e300 | Overflow |
| Largest |integrand| sampled | < 1e-8 | Any answer would pass |
| Largest / smallest |integrand| on a finite interval | > 1e30 | Spikes and walls hide between sample points |
| Sign changes in 64 samples, with fewer breakpoints than changes | > 40 | Oscillation is undersampled |
| A second `quad` at double precision with a different panel layout disagrees | 1e-12 | The value is not converged |

Integration limits such as `\int_0^{2026}` and signs such as `(-1)^{2026}` are not exponents, and
ordinary problems with them stay numeric.

When a problem is unstable, do not shrink the domain, simplify the integrand or lower the exponent
to get a pass. Use `symbolic` if sympy can differentiate the printed answer, otherwise `family`.

## Parser rules (all sympy fields)

- Strings are parsed by `sympy.parse_expr` with `implicit_multiplication_application` and
  `convert_xor`. So `2x` → `2*x`, and `x^2` → `x**2`. **Still write explicit `*` and `**`.**
  Implicit multiplication splits unknown multi-letter names (`xe` → `x*e`), which silently
  changes the expression.
- The variable (`var`, default `x`) is a **real** Symbol. Don't name it `e`, `E`, `G`, `pi` or `phi`.
- Names in scope:

  | Write | Means |
  |---|---|
  | `pi`, `E` or `e`, `oo` or `inf` | π, e, ∞ |
  | `G`, `Catalan` | Catalan's constant |
  | `EulerGamma` | γ = 0.5772… (**`gamma` is the Γ function**, not Euler's constant) |
  | `zeta(3)` | ζ(3); `zeta(s)` in general |
  | `phi`, `GoldenRatio` | φ |
  | `floor`, `ceiling`, `Abs`/`abs` | ⌊⌋, ⌈⌉, \|\| |
  | `log`, `ln` | natural log |
  | all sympy functions | `sqrt`, `exp`, `sin`…`sec`/`csc`/`cot`, `atan`/`asin`/`acot`, `sinh`/`sech`/`asinh`, `Max`, `Min`, `sign`, `binomial`, `factorial`, `beta`, `polylog`, `LambertW`, `real_root`, `Rational`, `Sum`, `Product`, `Integral` |

- Cube roots of negative numbers: `x**(1/3)` is complex for x < 0. Use `real_root(x, 3)` or
  `cbrt` only on x ≥ 0.
- Quote every sympy string in double quotes. YAML misreads values that start with `*`, `[`, `{`
  or `!`, or that contain `: `. sympy strings never need backslashes, so double quotes are safe.
- `verification.answer` is sympy and the top-level `answer` is LaTeX. They must say the same
  thing. The harness checks only the sympy one, so re-read both by eye.

## method: definite

```yaml
verification:
  method: definite
  var: x
  integrand: "..."
  lower: "0"            # sympy; "-oo"/"oo" allowed
  upper: "pi/2"
  breakpoints: ["1", "sqrt(2)"]   # optional; ascending, strictly inside (lower, upper)
  answer: "..."
  status: unverified
```

- Computes `mp.quad(f, [lower, *breakpoints, upper], maxdegree=10)` at 30 digits. It passes
  when the relative error is ≤ 1e−9.
- **Integrable endpoint singularities are fine** (tanh-sinh handles ln x, x^{−1/2} at 0).
- **Interior kinks, jumps or integrable singularities → `breakpoints`.** Typical cases are sign
  changes of |f|, jumps of ⌊g(x)⌋, crossovers of max/min, and points like x = 1 in
  ln|1−x|. Measured effect: ⌊x²⌋ on [0, 2] is off by 7e−4 without breakpoints and exact with
  them.
- Breakpoints must be **ascending**, because quad integrates successive segments in the order
  given.
- **Non-integrable interior poles are a broken problem, not a verification problem.** Breakpoints
  will not save ∫₀^π dx/(tan x + 1) (quad returns −1.12). Fix the problem instead.
- **Divergence shows up as nonsense**, not as an error: ∫₀¹ dx/x gave 79.0, and
  ∫₀^∞ x eˣ sin x dx gave 1.7e+8650480285314919453773186123099380. A huge or unstable quad value
  means the integral diverges or there is a typo.
- **Complex values** (e.g. √(x−2) on [0, 1]) give a complex quad value and fail. The integrand
  must be real on the whole interval.
- **Oscillatory infinite tails fail quad:** sin x/x on (0, ∞) gave 2.57 and sin²x/x² gave an
  error of 6e−5. `expression` with `Integral(...)` (no `.doit()`) also failed (−4.0). Fix: add
  `oscillatory: {omega: <tail frequency>}` (or `{period: ...}`) to a `definite` block; the verifier
  then integrates the tail with `mpmath.quadosc` (sin x/x → π/2 passes).

## method: indefinite

```yaml
verification:
  method: indefinite
  var: x
  integrand: "..."
  antiderivative: "..."     # sympy F(x), no +C. If omitted, `answer` is used instead
  domain: ["a", "b"]        # ALWAYS set; default [0.1, 0.9] is rarely right
  status: unverified
```

- Samples 8 points in the middle 90% of `domain`. It checks that |F′(t) − f(t)|, relative to f itself,
  is below 1e−10, using numeric differentiation of F.
- Choose `domain` as an interval of length ≥ 1 where f is real and continuous, F is smooth (no
  branch jump, no `Abs` kink, no `floor`), and you stay clear of poles. Examples: x > 0 for ln x
  or x^x; (0, π/2) for tan and sec; (−2, ∞) for 1/(x+2).
- You may drop absolute values in logs when the domain makes the argument positive (MIT
  convention).
- Antiderivatives that differ by a constant both pass. The check compares derivatives only.
- No top-level `verification.answer` is needed for indefinite problems.

## method: symbolic

```yaml
verification:
  method: symbolic
  var: x
  integrand: "cos(x)**2024/sin(x)**2026"
  antiderivative: "-cot(x)**2025/2025"
  status: unverified
```

- Indefinite only. It differentiates F exactly and passes only if F′ − f reduces to 0, with no
  floating point, so it checks the printed size directly.
- Anything else, including a 60-second timeout, is `ERROR`. Fall back to `family`.

## method: family

For a statement that is one member of a general-n family, and a solution that proves the general case.

```yaml
verification:
  method: family
  var: x
  param: n
  target: 2026                # the printed value; must appear in the statement
  instances: [2, 4, 6, 8]
  integrand: "x**n/(1+x**n+(1-x)**n)/(x**2-x+1)"
  lower: "-oo"                # definite: lower, upper, answer (breakpoints optional)
  upper: "oo"
  answer: "2*pi/(3*sqrt(3))"
  note: "why the general proof applies at the target"
  status: unverified
```

- Indefinite shape: give `antiderivative` and `domain` in place of `lower`, `upper` and `answer`.
- Every field may use the parameter. `Sum(...)` and `Product(...)` are expanded at each instance, so
  write the **printed** integrand rather than a simplified form.
- It runs the ordinary numeric check at each instance. Each instance must itself be stable.
- At least 3 instances must share the target's parity, and all must be ≤ 30. Harness limits stop there:
  also choose instances that share any other property the proof uses (residues, primality).
- **The printed size is never evaluated.** The result rests on the proof in `solution`, which must
  cover general n. The harness cannot read a proof, so both reviewers check it. Do not use `family`
  when the answer is not given by one formula in n.

## method: expression

```yaml
verification:
  method: expression
  expr: "Sum(log(1 + 1/n) - 1/(n + 1), (n, 1, oo))"
  answer: "1 - EulerGamma"
  status: unverified
```

- Evaluates `sp.N(expr)` and compares it with `answer` (relative tolerance 1e−10). Use this for
  limits, sums and integral-adjacent problems, and for definite integrals quad can't handle.
- Tested and working:
  - `Sum(1/k**2, (k, 1, oo))` (Euler–Maclaurin acceleration).
  - `Sum(log(1+1/n) - 1/(n+1), (n,1,oo))`. This is ∫₀¹{1/x}dx = 1 − γ, rewritten as the exact
    sum over [1/(n+1), 1/n].
  - `Sum(k*(exp(-k) - exp(-k-1)), (k,0,oo))`. This is ∫₀^∞ ⌊x⌋e^{−x}dx = 1/(e−1).
  - `Integral(sin(x)/x, (x, 0, oo)).doit()`, which gives π/2 symbolically.
- Tested and **not** working:
  - `Limit(n*Integral(...), n, oo)` errors with "Cannot convert expression to float", even with
    `.doit()`.
  - Unevaluated `Integral` over an oscillatory infinite range gives a wrong number.
- When you rewrite an integral as a Sum, derive the sum exactly and record the derivation in
  `solution`. The check is then only as good as that rewrite: it tests your formula, not the printed
  integrand, so say so in `verification.note`.
- An expression containing `Integral` is evaluated twice, and returns `UNSTABLE` if the runs disagree.

## method: manual

```yaml
verification:
  method: manual
  note: "why automatic checking is impossible + what ad-hoc check was run"
  status: unverified
```

Last resort. `verify` reports `MANUAL` and never promotes the problem to `verified`. Before
marking manual, run an ad-hoc mpmath check (e.g. `mp.quadosc`, a limit at n = 10⁴ and 10⁵, a
second quadrature with a different panel layout). Paste the command and its output into `note`.

## Recipes by problem shape

| Shape | Recipe |
|---|---|
| Ordinary definite, smooth | `definite` |
| abs / floor / ceil / max / min with finitely many pieces | `definite` + every interior kink/jump in `breakpoints` |
| Infinitely many jumps (⌊1/x⌋, ⌊x⌋ on [0, ∞)) | `expression` with the exact `Sum` over pieces |
| Oscillatory on (0, ∞) (sin x/x, Frullani with cos) | `definite` with `oscillatory: {omega: ω}` (quadosc on the tail); for mixed frequencies use the lowest common period via `{period: ...}` |
| Limit of integrals / Riemann sum | `expression` with the integral or constant the limit equals (derive it), or `manual` with numeric evidence at large n |
| Infinite nested expression | `definite` on the closed form of the fixed point; state the convention in `statement`/`solution` |
| Indefinite | `indefinite` with explicit `domain` |
| Indefinite with a huge exponent or rate | `symbolic`, else `family` |
| Definite with a huge exponent or rate | `family` |
| Printed sum or product of a few terms, or an infinite one with fast terms | `definite`, with the `Sum`/`Product` as printed (an end such as `floor(x)` or `oo` is fine) |
| Printed sum or product of many terms | `family`, with the `Sum`/`Product` as printed |
| Multiple or nested integral | Never a statement (house rule 3 in `integral-construction`; `verify` reports STATEMENT FAIL). Print the single integral it reduces to and verify that |

The `verify` command overwrites `status`, `message` and `checked`, so leave
`status: unverified` when you write the file. Extra keys such as `note` are preserved.

## Independent sanity checks (do these too; `verify` doesn't)

```python
import mpmath as mp; mp.mp.dps = 30
# pole/domain scan: integrand must be finite and real across the interval
bad = [t for t in mp.linspace(a, b, 400)[1:-1] if not mp.isfinite(f(t)) or abs(mp.im(f(t))) > 0]
# convergence: tail and endpoint behaviour should stabilise
mp.quad(f, [a, b]) vs mp.quad(f, [a, b], maxdegree=12)
# answer-form audit: is there a shorter closed form?
mp.identify(val, ['pi', 'log(2)', 'sqrt(2)', 'sqrt(3)', 'catalan', 'zeta(3)', 'euler'])
```
