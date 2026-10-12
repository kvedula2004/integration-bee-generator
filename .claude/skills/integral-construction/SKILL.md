---
name: integral-construction
description: How to build new, original integration bee problems and save them so `ibee.py verify` passes. Load before writing any problems/<id>.yaml. Covers reverse-engineering from a chosen answer, disguise, symmetry injection, Feynman/parameter insertion, nice target constants, controlling difficulty and time, auditing for unintended shortcuts and ugly or CAS-only answers, divergence/pole/branch pitfalls, answer-format conventions, the originality rule, exact syntax for the `verification:` block (definite/indefinite/expression/manual, breakpoints, domain, constants), and a pre-save checklist.
---

# Integral construction

You **build** problems backwards. Choose the answer and the key idea first, then disguise them.
Never search for an integral and hope it is nice. Use technique IDs from the `integral-techniques`
skill. Detail lives in:
- [references/verification.md](references/verification.md): exact verifier behavior and recipes per problem shape (read before writing any `verification:` block)
- [references/recipes.md](references/recipes.md): parametric families, constant→kernel table, templates
- [references/examples.md](references/examples.md): 3 complete YAML files that pass verify

## Workflow

1. **Spec.** Fix the audience (high-school/college/open), target difficulty (1–10), est. time,
   shock (1–5), format, and 1–2 technique IDs. Check that the techniques are in-syllabus for the
   audience (`integral-techniques` → Syllabus).
2. **Pick the answer + idea.** Choose a nice answer (below) and a construction method (below).
3. **Build** the integrand with sympy in a scratch script, not by hand.
4. **Audit:** shortcuts, answer form, interval/domain (sections below).
5. **Write** the YAML. Get the next id and skeleton from `.venv/bin/python harness/ibee.py new`
   and save to `problems/<id>.yaml`.
6. **Verify + lint:** `.venv/bin/python harness/ibee.py verify <id>` and `... lint <id>`. Iterate
   until both are clean. Never hand-edit `verification.status` to `pass`.
7. Run the pre-save checklist at the bottom.

## Construction methods (record as `meta.tags: [construction:C-…]`)

| ID | Move | Best for |
|---|---|---|
| `C-differentiate-answer` | Pick a nice F, differentiate, recombine over a common denominator so the structure hides | indefinite; reverse product/quotient/chain, cancelling-nonelementary, log-diff |
| `C-disguise-substitution` | Take a known ∫g(u)du, set u = φ(x), present ∫g(φ)φ′. Pick φ so the limits stay natural. Two layers = harder | any |
| `C-symmetry-injection` | King: g(x)+g(a+b−x)=c gives c(b−a)/2 for any ugly g. Odd garbage on [−a,a]. f/(1+c^{odd}). x→1/x on (0,∞) | "looks impossible, answer π/4" (shock 4–5) |
| `C-parameter-insertion` | Take I(a) with a known closed form; fix a, or differentiate in a | Feynman, Frullani, Gaussian, Beta |
| `C-series-to-constant` | Choose target (π²/6, ζ(3), G, 1−γ), pick its kernel, then disguise | college/kaizo definite |
| `C-discrete-piecewise` | Encode a telescoping/geometric/Lucas sum as ∫ of a step function | floor, frac, max/min |
| `C-identity-collapse` | Write 1, x, √x, 4sin³x in an elaborate exact form (trig walls, nested radicals, towers, a³+b³+c³−3abc) | quick qualifier problems, shock 4–5 |
| `C-combine-tricks` | Chain 2–3 methods where each output feeds the next | QF/SF/finals (D7–9) |

Seed tables for each are in `references/recipes.md`. Year numbers (2026, 2027) are welcome as
large parameters: they force a general-n insight.

## Nice target answers

- **Definite:** small integers and rationals, π/4, π/2, π²/4, π²/6, π²/12, ln 2, ln 3,
  (π/8) ln 2, π/(2√2), π/√3, √π, e − 1, 1/(e−1). College adds 2ζ(3), G, 1 − γ and Γ(¼)-type
  values. At most **one or two** "constants of nature" per answer.
- **Indefinite:** one compact expression, ≤ 2 terms, surprising relative to the integrand.
- **Accepted constants by audience.** HS: π, e, ln of rationals, radicals, φ. College: adds γ, G,
  ζ(3), Γ(p/q), arsinh/artanh, sech/csch. UK-style answers freely use G, γ, ζ values.
  Kaizo: adds W, Li₂ and similar, but only if the problem says so (tag it `special-function-answer`).
- If the natural answer is ugly, **change the coefficients or bounds**. Don't accept it.

## Controlling difficulty and time

Difficulty and time are separate axes (`integral-difficulty` skill for the rubric):
- **Difficulty** rises with the number of trick steps, the obscurity of the key insight, the
  layers of disguise, and whether a special-constant identity is needed.
- **Time** rises with mechanical burden: partial-fraction size, surds, number of floor pieces. A
  one-insight problem can be D7/T1.
- Ladders: qualifier = 1 idea, visible. QF = 1 idea, hidden. SF = 2 ideas. Final = 2–3 ideas,
  or one non-standard idea.
- Budgets: MIT qualifier ≈ 60 s, live RS 2 min, QF 2–3 min, finals 4–5 min, HS live 90 s
  (finals 180 s). If a strong solver needs > 5 min, use `format: [written-qualifier]` or
  `[practice]` only.
- HS: AP-BC plus at most **one** bee-culture trick, with an elementary answer. Never contour,
  polylog, Catalan, or non-integer Γ.

## Audits (do all of them, every problem)

**Shortcut audit.** Try the cheap routes on your own problem: odd/even, King, x→1/x, u-sub, an
obvious F′, `sympy.integrate`. If a ≤ 10 s route exists, re-rate the problem down or rework it. If
brute force finishes under the time budget, the problem belongs earlier in the ladder. Make sure
the intended route is **discoverable** from the statement's structure.

**Answer-form audit.** Get the exact value with sympy (or by hand), then run
`mp.identify(val, ['pi','log(2)','sqrt(2)','sqrt(3)','catalan','zeta(3)','euler'])`. Use the
shortest equivalent form. Reject RootSum, atan2, I·log and nested surds.

**Human-route audit.** Write the intended solution in `solution` (2–6 lines). If the only route
is a CAS, a G&R table lookup, or a hypergeometric identity, reject the problem.

**Interval/domain audit.** These are real failures from published contest keys:
- **Poles inside the interval.** ∫_{−5}^{5} x⁵ sec x "= 0 by symmetry" (SMT 2025): sec has
  poles in the interval. ∫₀^π dx/(tan x+1) (FAMAT 2021): non-integrable at 3π/4. Odd-function
  "cancellation" of non-integrable terms is only a principal value, so **reject**.
- **Divergent typos.** ∫₀^∞ x eˣ sin x (SMT 2025, meant e^{−x}). MIT 2015 key "1/3" for a value
  ≈ 0.1565 with no closed form. A sign error (FAMAT 2023 #38). A missing factor of 50 (Kaizo I
  QF5) and a flipped sign (Kaizo III F8).
- **Hidden absolute values.** √(1+sin 2x) = |sin x+cos x|. √(cot²x) = |cot x| (the MIT 2026 Q16
  key ignored it). Compare the "simplified" integrand to the original at points across the whole
  interval.
- **Branch jumps.** Weierstrass over [0, 2π] or [0, 5π/2], and arctan((x²−1)/(√2x)) at 0. Never
  evaluate a definite answer by plugging bounds into an antiderivative without checking it is
  continuous on the interval.
- **Domain.** The integrand must be real and finite on the interval (√(x−2) on [0,1] fails;
  f^g needs f > 0; x^{x^{x…}} converges only on [e^{−e}, e^{1/e}]).
- **Perturbation breaks elementarity.** Changing a coefficient in ∫e^{x²}(2x²+1) makes it
  non-elementary. Re-derive after every tweak.
- **Ambiguous notation.** Write (ln x)², not ln²x, if ln ln is plausible. Write arcsin, not
  sin⁻¹. Parenthesize towers and floor fractions.

## Answer-format conventions

- `answer` is LaTeX, in the simplest exact form. **Omit +C** for indefinite problems (the
  renderer adds it). No decimals and no infinite series.
- Logs: natural log. Drop absolute values when the argument is positive on the natural domain,
  as at MIT. Keep them only where the sign genuinely varies and it matters.
- Rationalize only when that is clearly simpler (π/(2√2) and π√2/4 are both fine). Prefer
  factored forms that show structure, e.g. 3 ln(32/27).
- If a second accepted form is natural, list it in `meta.tags` as `alt:<plain text>` or mention it
  in `solution`.
- `statement` is LaTeX math without `$`, ending with `\,dx`. `solution` is text with inline `$…$`.

## Originality rule

- **Never copy a known contest problem verbatim**, or with only cosmetic changes (renamed
  variable, a constant changed by 1). That covers MIT, UK, FAMAT, SMT, Kaizo, Putnam, and anything
  in `research/`. Examples in the research and catalog are for calibration only.
- Modeling on a known problem is fine when the result is a materially different integral (new
  answer, a different disguise or interval). Record the source in `meta.inspiration`, e.g.
  `"modeled on MIT 2025 Q13 (chain-recognition with xe^x); different F and answer"`.
- Before saving, grep the database (`ibee.py query --technique <id>`, or grep `problems/` for the
  key subexpression) so you don't duplicate your own past problems.

## The `verification:` block (quick reference; details in references/verification.md)

All values are **double-quoted sympy strings**. Use explicit `*` and `**`, `log` for ln, `E` for e.
Constants: `pi`, `E`, `oo`, `G`/`Catalan`, `EulerGamma` (γ; note **`gamma` is Γ(·)**),
`zeta(3)`, `phi`, `floor`, `ceiling`, `Abs`, `Max`, `Min`, `sqrt`, `atan`, `asinh`, `sech`,
`polylog`, `LambertW`, `Sum`, `Integral`. Leave `status: unverified`; `verify` fills in
`status`/`message`/`checked`.

```yaml
# definite — quad on [lower, *breakpoints, upper]; pass if rel err ≤ 1e-9
verification: {method: definite, var: x, integrand: "...", lower: "0", upper: "oo",
               breakpoints: ["1", "sqrt(2)"], answer: "pi/4", status: unverified}
# indefinite — checks F' = f at 8 points in domain; antiderivative has no +C
verification: {method: indefinite, var: x, integrand: "...", antiderivative: "...",
               domain: ["1", "3"], status: unverified}
# expression — N(expr) vs answer; for sums, limits rewritten exactly, oscillatory integrals
verification: {method: expression, expr: "Integral(sin(x)/x, (x, 0, oo)).doit()",
               answer: "pi/2", status: unverified}
# manual — last resort; put the ad-hoc mpmath check and its output in note
verification: {method: manual, note: "...", status: unverified}
```

(Block style as in `references/examples.md` is preferred in files; flow style here is for brevity.)

- **breakpoints:** every interior jump, kink or crossover (floor/ceil steps, |·| sign changes,
  max/min crossovers, integrable interior singularities). Ascending, strictly inside the
  interval. Without them floor integrals fail (measured error 7e−4).
- **domain** (indefinite): always set it. Use an interval of length ≥ 1 where f is real and
  continuous and F is smooth (no Abs kink, no branch jump, no pole). The default [0.1, 0.9] is
  rarely right.
- **Oscillatory infinite integrals** (sin x/x): plain `definite` fails (quad gave 2.57 for π/2).
  Add `oscillatory: {omega: 1}` (angular frequency of the tail; or `{period: "2*pi"}`) to the
  `definite` block — the verifier then uses `mpmath.quadosc` on the tail. Tested: sin x/x → π/2 PASS.
- **Infinitely many floor pieces** (⌊1/x⌋, ⌊x⌋ on [0, ∞)): `expression` with the exact `Sum`.
- **Limits:** `Limit(...Integral...)` errors. Verify the equivalent closed-form integral instead,
  or use `manual`.
- A FAIL with a huge or erratic quad value means **divergence or a pole**. Fix the problem, not
  the verifier input.
- `verification.answer` (sympy) and `answer` (LaTeX) must agree. Re-read both.

## Pre-save checklist

- [ ] The answer was chosen first, and it is nice (≤ 2 constants, or a compact antiderivative); `mp.identify` finds nothing shorter
- [ ] The intended human solution is written in `solution`. No CAS/table-only route
- [ ] Shortcut audit done. Difficulty, time and shock match the real fastest route
- [ ] Techniques use canonical IDs, primary first, in-syllabus for `meta.audience`
- [ ] No pole, divergence, complex value or principal-value-only cancellation on the interval; hidden |·| checked
- [ ] No branch jump is used in the solution's evaluation; floor/abs pieces are all listed as `breakpoints`
- [ ] The indefinite `domain` is set and valid; +C is omitted; log bars are dropped only where safe
- [ ] Original: not a verbatim or cosmetic copy; sources go in `meta.inspiration`; no duplicate in `problems/`
- [ ] The notation is unambiguous ((ln x)², arcsin, parenthesized towers)
- [ ] `ibee.py verify <id>` → PASS (or MANUAL with a justified `note`), and `ibee.py lint <id>` → 0 issues
- [ ] `verification.answer` matches the LaTeX `answer`
