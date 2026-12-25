---
name: integral-construction
description: How to build new, original integration bee problems and save them so `ibee.py verify` passes. Load before writing any problems/<id>.yaml. Covers turning an original idea into a clean printed integral, construction methods, nice target constants, controlling difficulty and time, auditing for unintended shortcuts and ugly or CAS-only answers, divergence/pole/branch pitfalls, answer-format conventions, the originality and single-integral-statement rules, exact syntax for the `verification:` block (definite/indefinite/expression/manual, breakpoints, domain, constants), and a pre-save checklist.
---

# Integral construction

> **HOUSE RULES — these override everything else in this skill and in the research notes.**
> 1. **Elementary answers only.** The final answer (definite value or antiderivative) must be built
>    from integers/rationals, π, e and algebraic numbers (√·, φ) using + − × ÷, powers/roots, exp, log,
>    trig, inverse trig, hyperbolic and inverse hyperbolic functions. **Forbidden in answers:** Catalan's
>    G, Euler–Mascheroni γ, ζ(3) and odd zeta values, Γ/B at non-trivial arguments (Γ(¼), …), Li₂/Li₃,
>    Clausen, erf, Si/Ci/Ei, Lambert W, elliptic integrals, unevaluated sums/products/integrals.
>    (π², π⁴ etc. are fine — ζ(2) = π²/6 is elementary *as a value*; write it as π²/6.) Special
>    functions may appear in an *intermediate step* only if they cancel or evaluate to an elementary value.
> 2. **Every problem is novel: no exact matches.** An exact match is a known problem (anything in
>    `research/`, any skill exemplar/anchor, any real contest or textbook) or a database problem
>    reproduced verbatim, or with only a variable rename, a rescale, a reflection or inversion, or a
>    changed constant, year or bound, or after a substitution or integration by parts, so that a
>    solver who knows the original solves it with the same steps. In a final (`live-final`), sharing the whole solution path with a
>    known problem is enough. Elsewhere a familiar trick in a new integrand is allowed.
> 3. **Single-integral statements only.** The printed statement contains exactly one integral to
>    evaluate. **Banned in statements:** double, triple and multiple integrals in any notation (∬, ∭,
>    ∫⋯∫, ∫∫ … dx dy, an integral over a region such as [0,1]² or a disc, area/volume elements dA, dV),
>    an integral nested inside another integral's integrand (∫₀¹(∫₀ˣ f(t) dt) dx, or an inner integral
>    in a denominator), and an integrand defined through another integral (f(x) = ∫₀ˣ …, then ∫ f).
>    **Still allowed:** one integral under a lim, Σ, ⌊·⌋ or log; separate single integrals added,
>    subtracted or divided (∫f + ∫f⁻¹, a ratio of two integrals); an integral used as a bound; and
>    every technique that introduces a second integral *in the solution*: `feynman`, `frullani`,
>    `fubini-swap`, `laplace-transform`, a Riemann sum read as a double integral, swapping a sum and
>    an integral.
> 4. All three are enforced by `ibee.py verify`/`check`: the single-integral statement check
>    (STATEMENT; `lint` flags it too), the elementary-answer check, the matching engine, which
>    compares the problem and its disguises with a private bank of about 90,000 known integrals and
>    with the database, a `difficulty_review` from the sealed difficulty rater, **and** two
>    independent reviews at creation, `novelty_review` and `final_audit`, each with verdict `novel`,
>    a ruling on every close known problem and a `novelty_score` that meets the round's bar, by two
>    different reviewers, neither the `author`. A problem that fails any of them cannot reach `verified` and `render` refuses it. A test
>    also refuses a problem whose metadata the rater disputes (time outside the rater's 80% band,
>    or D 2 or more from its corrected D) until the metadata is fixed or `meta.calibration_note`
>    says why it stands. The briefs are
>    in `harness/briefs/`.

You start from an **idea**, never from an integral. An idea is something that is true for a reason
(`integral-ideation`); the integral is the question which that reason answers. In a batch, the idea
arrives already chosen by the judge. Write the most natural integral that carries it. Use technique IDs from the `integral-techniques`
skill. Detail lives in:
- [references/verification.md](references/verification.md): exact verifier behavior and recipes per problem shape (read before writing any `verification:` block)
- [references/originality.md](references/originality.md): how to keep an idea original while writing it up
- [references/recipes.md](references/recipes.md): the finishing toolbox: known evaluations and constants for checking and cleaning up
- [references/examples.md](references/examples.md): 3 complete YAML files that pass verify

## What makes a good bee problem (read this first)

The user's verdict (2026-12-12): problems written plainly in a chat were better than the harness's,
on all four counts below. Contrived disguise, heavy machinery and long chains were the cause. Aim for:

1. **A natural integrand.** It looks like something a person would write on a board: short,
   readable in a few seconds, few constants, often symmetric. One layer of disguise at most, and the
   cue to the idea stays visible to a strong solver. Avoid stitched-together pieces that exist only
   to cancel, towers of nested functions, and huge parameters or iterate counts unless the general-n
   idea *is* the problem.
2. **Real bee style** (`integral-flavors`; for MIT read `references/mit.md`). One clean trick a
   strong undergraduate can find under the clock, landing on an answer that clicks: π/4, ln 2, a
   year, a small rational. A live problem must be solvable with undergraduate tools: if the honest
   justification needs measure theory, probability limit theorems or uniform integrability, it is
   not a live bee problem.
3. **A difficulty that fits the round.** Hard through the idea, not through length or machinery,
   and always within the round's time limit (`integral-timing`, est ≤ L). Finals mean a hidden or
   unusual idea, not three stacked ideas.
4. **A real aha.** One moment where the integral collapses, then at most two or three routine steps.
   If you cannot state the key idea in one plain sentence (the solution's Key idea line), the
   problem is not ready.

Original does not mean exotic. Get originality from where the idea comes from, never from piling on
disguise: the matching engine undoes disguises, and so do contestants. Before saving, ask yourself: would this go on a real MIT slide?

## Workflow

1. **Spec.** Fix the audience (high-school/college/open), target difficulty (1–10), est. time,
   shock (1–5), format, and 1–2 technique IDs. Check that the techniques are in-syllabus for the
   audience (`integral-techniques` → Syllabus).
2. **State the idea** in one sentence, and the answer it leads to.
3. **Build** the integrand with a method below. Use sympy for any nontrivial algebra (differentiating
   a chosen answer, collecting terms) rather than doing it by hand. Search the result with
   `ibee bank find '<latex>'` (`./lookup` in a sealed session), also after its natural first step.
4. **Audit:** shortcuts, answer form, interval/domain (sections below).
5. **Write** it. A sealed writer hands the fields to the harness, which saves the file. In a batch
   written by hand, reserve the id with `.venv/bin/python harness/ibee.py new --batch <batch>` and
   save to `problems/<id>.yaml`.
6. **Verify + lint:** `.venv/bin/python harness/ibee.py verify <id>` and `... lint <id>`. Iterate
   until both are clean. Never hand-edit `verification.status` to `pass`.
7. Run the pre-save checklist at the bottom.

## Construction methods (record as `meta.tags: [construction:C-…]`)

| ID | Move | Best for |
|---|---|---|
| `C-differentiate-answer` | Pick a nice F, differentiate, recombine over a common denominator so the structure hides | indefinite; reverse product/quotient/chain, cancelling-nonelementary, log-diff |
| `C-natural-coordinates` | The idea has its own variable (an angle, a time, a ratio). Print the integral in the variable a stranger would use. **Never** apply this to a known integral: that is a disguise, and it is rejected | geometry, physics, probability |
| `C-symmetry-injection` | Find a map that suits *your* integrand: an involution of one factor, a map of order 3, a function and its inverse. The bare King, odd-garbage and 1+c^{odd} templates are worn out | "looks impossible, one line" (shock 4–5) |
| `C-parameter-insertion` | A parameter that means something in the idea; differentiate or integrate in it. The parameter integral stays in the solution: print one integral. Fixing the parameter of a famous family is a copy | Feynman, Frullani |
| `C-series-to-constant` | The idea is a sum with a meaning (a count, a probability) and an elementary value; find the integral that computes it term by term. **Never** ζ(3), G, γ targets | college/kaizo definite |
| `C-discrete-piecewise` | Encode a telescoping/geometric/Lucas sum as ∫ of a step function | floor, frac, max/min |
| `C-identity-collapse` | Write 1, x, √x, 4sin³x in an elaborate exact form (trig walls, nested radicals, towers, a³+b³+c³−3abc) | quick qualifier problems, shock 4–5 |
| `C-combine-tricks` | Chain 2 methods where the first output feeds the second; keep each link natural and the total within est ≤ L | SF/finals (D7–9) |

Known evaluations that help with checking are in `references/recipes.md`. Year numbers (2026, 2027) are welcome as
large parameters: they force a general-n insight. They also mean the printed problem cannot be
checked numerically, so write a general-n solution and use `method: symbolic` or `family`.

## Nice target answers

- **Definite:** small integers and rationals, π/4, π/2, π²/4, π²/6, π²/12, ln 2, ln 3,
  (π/8) ln 2, π/(2√2), π/√3, e − 1, 1/(e−1), π²/8, π⁴/90, ln φ, π/(3√3), arctan-of-rational values.
  At most **one or two** "constants of nature" per answer. (√π from the Gaussian is elementary as a
  number and allowed.)
- **Indefinite:** one compact expression, ≤ 2 terms, surprising relative to the integrand.
- **Accepted constants (all audiences):** π, e, logs, radicals, φ, values of trig/inverse-trig/
  hyperbolic functions at algebraic arguments. Harder audiences get harder *routes*, not exotic
  constants: even `uk`/`kaizo` flavored problems must land on an elementary answer (house rule 1).
- If the natural answer is ugly, **change the coefficients or bounds**. Don't accept it.

## Controlling difficulty and time

Difficulty and time are separate axes (`integral-difficulty` skill for the rubric):
- **Difficulty** rises with the number of trick steps, the obscurity of the key insight, and whether a special-constant identity is needed.
- **Time** rises with mechanical burden: partial-fraction size, surds, number of floor pieces. A
  one-insight problem can be D7/T1.
- Ladders: qualifier = 1 idea, visible. QF = 1 idea, hidden. SF = 1 hidden idea or 2 short ones.
  Final = one non-standard or well-hidden idea, or 2 short ideas; never a long chain.
- Round limits: MIT qualifier ≈ 60 s per problem, live RS 2 min, QF 3 min, SF 4 min, final 5 min;
  HS live 90 s (finals 180 s). `est_time_sec` (real seconds, `integral-timing`) must be at most the
  batch's limit; a problem over every live limit is `format: [written-qualifier]` or `[practice]`.
- HS: AP-BC plus at most **one** bee-culture trick, with an elementary answer. Never contour,
  polylog, Catalan, or non-integer Γ.

## Audits (do all of them, every problem)

**Shortcut audit.** Try the cheap routes on your own problem: odd/even, King, x→1/x, u-sub, an
obvious F′, `sympy.integrate`. If a ≤ 10 s route exists, re-rate the problem down or rework it. If
brute force finishes under the time budget, the problem belongs earlier in the ladder. Make sure
the intended route is **discoverable** from the statement's structure.

**Answer-form audit.** Get the exact value with sympy (or by hand), then run
`mp.identify(val, ['pi','log(2)','sqrt(2)','sqrt(3)','catalan','zeta(3)','euler'])`. Use the
shortest equivalent form. If identify finds catalan/zeta(3)/euler, the problem violates house rule 1:
change it until the answer is elementary. Reject RootSum, atan2, I·log and nested surds.

**Human-route audit.** Write the intended solution in `solution`, in the readable format below
("Writing the solution"). If the only route is a CAS, a G&R table lookup, or a hypergeometric
identity, reject the problem.

**Statement-shape audit (house rule 3).** Count the integral signs in the statement. More than one
is fine only when the integrals are separate (added, subtracted or divided) or one is a bound of
another. A double or multiple integral, an integral inside another's integrand, or a function
defined by an integral and then integrated is banned. To use a double-integral idea (E[max],
polar area, ∫∫ symmetry, a Riemann double sum), print the single integral it reduces to, or
print a single integral whose *solution* introduces the second integral (Feynman, Frullani,
Fubini swap). `verify` reports STATEMENT FAIL on a banned statement.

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
- `statement` is LaTeX math without `$`, ending with `\,dx`. `solution` is LaTeX text in the
  format of the next section.

## Writing the solution

The solution is for a person: a moderator reading the key after the round, or a contestant who
did not solve it. They should be able to follow it at the board, without paper, on a first read.
Write it for them, not as a proof sketch for a referee. There is no length cap: a clear solution
of 8 short steps beats a dense one of 3 lines.

**Format** (the renderer and `lint` expect this shape):
1. `\textbf{Key idea.}` One sentence in plain words naming the trick and why it applies, e.g.
   "Replace $x$ by $\pi-x$: the integrand keeps its shape, so the $x$ in front can be traded for
   $\pi/2$." A reader who stops here should know how to start.
2. `\begin{steps} \item … \end{steps}`: the route, **one move per step**, usually 3–8 steps. Each
   step opens with a short sentence saying what you do and why ("Put $u=\cos x$, so
   $du=-\sin x\,dx$."), then shows the result as a displayed equation `\[ … \]`. Show the new
   integral after every substitution, including its new bounds.
3. The answer as the last line, e.g. `So $I=\dfrac{\pi^2}{4}$.`
4. Optional `\textit{Why it's legal.}` One to three plain sentences for convergence, swapping a sum
   and an integral, a principal value, or a measure-zero set. Keep that rigor here, out of the
   main route.

**Style:**
- Short sentences. Define every symbol before using it ($I$, $u$, $F(a)$).
- Display any formula with a fraction, integral or sum; keep inline math to short expressions.
  Never chain more than two equalities inline.
- Say tricks in plain words first, then name them: "the substitution $x\mapsto 1/x$ sends the
  integral to itself", not just "by symmetry". Avoid jargon the audience may not know (e.g.
  "Rademacher functions", "uniform integrability") in the main steps: describe the idea, and put
  the technical name or the justification in *Why it's legal*.
- Give the accepted alternative form of the answer, if any, after the answer line.

**Example** (a public classic, so this exact integral is never a new problem):

```yaml
solution: |-
  \textbf{Key idea.} Replace $x$ by $\pi-x$: the integrand keeps its shape, so the factor $x$ can be
  traded for its average value $\pi/2$.
  \begin{steps}
  \item Call the integral $I$. Since $\sin(\pi-x)=\sin x$ and $\cos^2(\pi-x)=\cos^2 x$, the
  substitution $x\mapsto\pi-x$ gives
  \[ I=\int_0^\pi\frac{(\pi-x)\sin x}{1+\cos^2x}\,dx. \]
  \item Add this to the original integral. The $x$ terms cancel:
  \[ 2I=\pi\int_0^\pi\frac{\sin x}{1+\cos^2x}\,dx. \]
  \item Put $u=\cos x$, so $du=-\sin x\,dx$; the bounds $0,\pi$ become $1,-1$:
  \[ \int_0^\pi\frac{\sin x}{1+\cos^2x}\,dx=\int_{-1}^{1}\frac{du}{1+u^2}=\arctan 1-\arctan(-1)=\frac{\pi}{2}. \]
  \item So $2I=\pi\cdot\frac{\pi}{2}$.
  \end{steps}
  So $I=\dfrac{\pi^2}{4}$.
```

The same solution written the old way, which is what to avoid: "Sub $x\to\pi-x$, add:
$2I=\pi\int_0^\pi\sin x/(1+\cos^2x)=\pi[-\arctan\cos x]_0^\pi=\pi^2/2$." Correct, but the reader has
to reconstruct every step.

## Novelty rule (house rule 2)

- **Never a known problem, in any disguise** (definition in house rule 2). That covers every bee, contest and
  textbook, JEE and Doubtnut banks, MSE favorites, everything in `research/` and every example or anchor in the skills.
  Those exist **for calibration only**. An earlier batch contained a real contest problem word for word; its author had seen the
  warning and explained it away. Since then nobody can clear a match: a proven one is blocked, and the sealed reviewers rule on the rest.
- **Start from the idea, not from a famous integral.** `integral-ideation` says how, and lists the clichés.
- **Meet the bar.** Reviewers score every problem from 1 to 5 (scale in `harness/briefs/common.md`), and code enforces the round's
  minimum: both scores at least 3 in finals with a batch mean of at least 3.5; elsewhere at least 2, a mean of at least 2.75, and at
  most a third of the batch at 2. A review is never repeated to get a better score.
- **Familiar templates.** These are allowed unless one is an exact match of a specific known problem,
  but generators reach for them by reflex and they score 1 or 2. Prefer something else:
  - eˣ(f + f′) with an f that already appears in JEE/Doubtnut banks (e.g. x/√(1+x²))
  - a⁴ + a² + 1 = (a² + a + 1)(a² − a + 1) factor-cancel rationals
  - u = x ± 1/x on (x² ∓ 1)/(x⁴ + cx² + 1) — any member of that family
  - ∫₀¹ g(⌊1/x⌋, ⌈1/x⌉) level-set sums that reweight Σ 1/(n(n+1)) (incl. alternating signs)
  - ∫₀^∞ ⌊x⌋ c^{−x}-type floors and their images under x = bᵘ
  - King's rule as 1/(1 + r(x)^{s(x)}) on [0, a], or as ln x / ln(x(a − x)) — the giveaway templates
  - ln(1 + a²x²)/(x²(1 + x²)) and similar Feynman chestnuts with a parameter changed
  - inverse functions of Cardano/triple-angle cubics (cosh/sinh(⅓ arc…))
  - (sin² + cos²)^{monster}, cosh² − sinh² = 1 "base is 1" trolls
  - u = a + cos²x under sin 2x; pure power-rule or trig-sub drills
  - e^{g}(g′f + f′) in any form (written-out derivative of e^{g}·f) — not just eˣ(f + f′)
  - "spot the inner function" drills: g′/g, g′/(1 + g²) with g = x + ln x, ln x + arctan x, …
  - inverse-function area ∫ f⁻¹ for f = polynomial + exponential on [f(0), f(1)]
  - change-of-base / telescoping-log collapses (log_{xᵏ} x^{k+1}, log_{√x} xˣ) — AIME-style
  - shifted power sums sinⁿx + sinⁿ(x ± π/3) and other one-identity-then-trivial trig sums
  - an even weight over 1 + e^{odd} (any disguise of the odd exponent, e.g. ((1+x)/(1−x))^{x²})
  - Glasser maps fed a Gaussian (answer √π) — the extra poles are cosmetic
  - wrappers that merely halve/double a chestnut (1/(1 + a^{sin x}) around ln(5 − 4cos x))
  - partial fractions that split into two listed chestnuts ((x − sin x)/x³ + sin x/(x(1 + x²)))
  - Lobachevsky with 1/(1 + sin²x) or 1/(1 + cos²x)-type weights
  - x → 1/x arctan pairing against a symmetric quadratic weight x² + ax + 1
- **Machine check:** `ibee.py verify`/`check` compares wording, structure with the numbers masked, value, and the integrand's shape
  after any substitution, with the private bank and the database. `BLOCK` ⇒ the problem is known: drop the idea. `ADJUDICATE` ⇒ it is
  close to a known one, and the reviewers will rule on it; read the match now, and drop the idea if you would rule "same".
  `NO-BANK` ⇒ the bank or its index is missing (`ibee bank build`). The machine is a floor: you must also judge what it cannot see.
- `meta.inspiration` names the *technique/idea family* (e.g. `"King's property with an
  original rational weight"`), never "variant of <contest problem>".
- After editing `research/` or skill exemplars, run `ibee bank import notes` and `ibee bank build`, so that the bank knows them.

## The `verification:` block (quick reference; details in references/verification.md)

All values are **double-quoted sympy strings**. Use explicit `*` and `**`, `log` for ln, `E` for e.
Constants: `pi`, `E`, `oo`, `phi`, `floor`, `ceiling`, `Abs`, `Max`, `Min`, `sqrt`, `atan`,
`asinh`, `sech`, `Sum`, `Integral` (Sum/Integral only inside `expr`, never in `answer`). `G`,
`EulerGamma`, `zeta(3)`, `polylog`, `LambertW` still parse but the elementary check rejects them in
`answer`/`antiderivative`. Leave `status: unverified`; `verify` fills in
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
# symbolic — exact F' = f, no floating point; use for huge exponents when sympy can do it
verification: {method: symbolic, var: x, integrand: "...", antiderivative: "...", status: unverified}
# family — small instances of a general-n statement; the printed size is never evaluated
verification: {method: family, var: x, param: n, target: 2026, instances: [2, 4, 6, 8], integrand: "...",
               lower: "0", upper: "1", answer: "...", status: unverified}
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
- **UNSTABLE** means floating point cannot be trusted here (huge exponent or rate, overflow, a
  vanishing or spiking integrand, unconverged quadrature). It is not a pass. Never shrink the domain
  or simplify the integrand to escape it: see references/verification.md → Choosing a method.
- `verification.answer` (sympy) and `answer` (LaTeX) must agree. Re-read both.

## Pre-save checklist

- [ ] The idea fits in one plain sentence, and the answer is nice (≤ 2 constants, or a compact antiderivative); `mp.identify` finds nothing shorter
- [ ] The intended human solution is written in `solution` in the readable format (Key idea, numbered steps with displayed equations, answer; see "Writing the solution"). No CAS/table-only route
- [ ] Shortcut audit done. Difficulty, time and shock match the real fastest route
- [ ] `meta.est_time_sec` is at most the batch's time limit, and audience, flavor, format, difficulty and shock fit its spec (TIME FAIL / SPEC FAIL otherwise)
- [ ] Techniques use canonical IDs, primary first, in-syllabus for `meta.audience`
- [ ] No pole, divergence, complex value or principal-value-only cancellation on the interval; hidden |·| checked
- [ ] No branch jump is used in the solution's evaluation; floor/abs pieces are all listed as `breakpoints`
- [ ] The indefinite `domain` is set and valid; +C is omitted; log bars are dropped only where safe
- [ ] Answer is elementary (house rule 1) — no G, γ, ζ(odd), Γ(p/q), Li, erf, W, …
- [ ] The statement is a single integral (house rule 3) — no ∬/∭/∫⋯∫, dx dy, dA, nested inner integral or integral-defined integrand
- [ ] Novel (house rule 2): started from an idea, not from a known integral; searched as printed and after its first step; no close match you would call the same
- [ ] The notation is unambiguous ((ln x)², arcsin, parenthesized towers)
- [ ] `ibee.py verify <id>` → NUMERIC PASS, STATEMENT PASS, ELEMENTARY PASS, NOVELTY PASS or ADJUDICATE, TIME PASS, SPEC PASS, and `ibee.py lint <id>` → 0 issues. REVIEW and RATING stay failing, and status stays `draft`, until both reviews and the rating are in
- [ ] `verification.answer` matches the LaTeX `answer`
- [ ] A huge exponent or parameter uses `symbolic` or `family`, and `solution` proves the general case
