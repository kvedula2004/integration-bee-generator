# Flavor `kaizo`: AoPS Integration Bee Kaizo / beyond MIT finals

Source: `research/aops-kaizo-and-community.md` (Kaizo I–III problem PDFs and keys, AoPS threads incl.
chronondecay's MIT 2025 setter commentary, MSE). Difficulties below are converted to the unified
scale (`integral-difficulty/references/anchors.md` conversion table).

## Audience and format
- Elite solvers (MIT finalists, olympiad/Putnam crowd) on AoPS College Math. `audience: open`.
- **Untimed PDF sets** mirroring MIT's structure: **Qualifying 20, Quarterfinals 15, Semifinals 15,
  Finals 15**. Solutions posted in-thread over weeks; answer key only (no worked solutions).
- "Kaizo" = deliberately brutal (from *Kaizo Mario*): Kaizo Qualifying ≈ MIT QF–SF; Kaizo QF/SF ≈ MIT
  finals to beyond; Kaizo Finals well beyond any live bee. Kaizo III was made harder because II was
  "solved a lot quicker than expected".

## Notation quirks
- Minimal-looking statements with deep answers: `\int_0^\infty\operatorname{Re}\Gamma(ix)\,dx`,
  `\int_0^{\pi/2}\ln^3(\sin x)\,dx`.
- Named special functions appear in integrands: Li₂, Si, Fresnel C/S (normalisation stated), Γ, W,
  Legendre χ₂; hyperbolic and inverse hyperbolic (arccoth, sech, csch); `\lim`, floors, products,
  iterated functions f(f(f(x)))⋯, year parameters (2025, 2^{2025}).
- Indefinite and definite mixed; limits and floors *of* integrals (`\lfloor 100\int\cdots\rfloor`).

## Answer forms and constants
- Simplest closed form; **named constants welcome**: ζ(3), G, γ, φ, W(·), central binomials, π³, π⁴,
  `\operatorname{sech}\frac{\pi}{2}`, `\pi\sin 1`, `e^{1+\pi/2}`. Li₂ etc. only when the statement names it.
- Prefer factored forms that show structure (`\frac{\pi}{4}(e^2-1)`, `3\ln\frac{32}{27}`).
- +C omitted; any valid antiderivative; list equivalent forms in the solution when branches differ.
- Big-parameter problems often have clean integers/rationals (troll-satisfying).
- `answer_form` typical: `zeta`, `catalan`, `euler-gamma`, `golden`, `hyperbolic`, `special-fn`, `pi-power`.
- **Project rule (overrides the above for generation):** generated Kaizo-style problems get their
  difficulty from stacked ideas, never from exotic constants — the answer must be **elementary**
  (π³/16, π⁴/90, π sin 1, e^{1+π/2}, φ-expressions, ln of algebraic numbers are all fine).

## Technique mix (IDs)
Anything goes, typically 2–3 stacked. Most frequent:
`complex-exponential` (Re e^{e^{ix}}, Fourier constant term), `frullani` (incl. shift-Frullani),
`glasser` / Cauchy–Schlömilch (complex parameters), `dirichlet-integral` and sinc products,
`laplace-transform`, `fubini-swap`, `beta-gamma` (derivatives → polygamma), `polylog`, `series-expansion`,
`geometric-series-swap`, `hyperbolic-kernel`, `contour` (as a shortcut, never the only rigorous
route), `poisson-kernel`, `catalan`, `inverse-function-integral`, `iterated-function`,
`telescoping-product`, `digit-expansion`, `limit-of-integrals`, `fractional-part`, `ramanujan-mellin`,
`special-function-answer`.
Early (qualifying) items still use one symmetry/pairing trick: `symmetry-odd-even`,
`exp-odd-symmetry`, `king-property`, `reciprocal-sub`.

## Difficulty (unified scale)
Qualifying 3–6, QF 6–8, SF 7–9, Finals 8–10. Live time often 4–6+ min or "—" (not live-feasible).
Rule: if brute force works in < 5 min, the problem belongs in an earlier round.

## Shock habits
Very high (4–5 typical): one-symbol integrands with exotic constants, "each piece is unsolvable but
the difference is clean", towers of year parameters that collapse, troll domain traps (∫₀^{2026} of a
divergent geometric series ⇒ ½ by convention — flag such conventions).

## Community norms (enforced in the threads — design for them)
- One key idea per step; fair disguise (the route must be discoverable from structure).
- **Rigor:** no divergent integrals, no illegitimate contour arcs, branch cuts handled, oscillatory
  boundary terms checked. "Citing Gradshteyn–Ryzhik is not a solution."
- Floor/sum problems need a structural shortcut (Lucas numbers, telescoping, digit independence),
  not term-by-term bashing.
- **Keys are fallible** — Kaizo I QF5 (∫sech¹⁰⁰ off by a factor 50) and Kaizo III F8 (sign flip)
  shipped wrong. Verify everything numerically to ≥ 15 digits.

## Do
- Start from a deep identity and add 1–2 disguising layers (substitution, year parameter, Re/Im wrapper).
- Strip coefficients: as simple and clean a statement as possible.
- Aim for a recognisable named-constant answer, or a clean integer from a wild integrand.
- Order rounds by number of stacked ideas: Qual 1 (visible) → QF 1 (hidden) → SF 2 → Finals 2–3 or
  one non-standard idea.
- Record equivalent answer forms and any convention (normalisations, branches) in the solution.

## Don't
- Don't use table-lookup-only results or CAS-only closed forms (Meijer G, hypergeometric).
- Don't rely on a divergent/ill-posed integral or a principal value unless the statement says so.
- Don't pad with tedium; difficulty must come from ideas.
- Don't label a problem `kaizo` if it is a live MIT-final-level item with one idea — use `[mit]`.

## Exemplars (real; for imitation, never copying)
| Source | Problem | Answer | D |
|---|---|---|---|
| Kaizo I Q6 | `\int_{-1}^{1}\frac{dx}{e^{\sqrt[3]{x}}-1}` | `-1` | 4 |
| Kaizo I Q20 | `\int_0^1\tan^{-1}(2^x-1)\,dx` | `\frac{\pi}{8}` | 5 |
| Kaizo I QF11 | `\int_{-\infty}^{\infty}\big(e^{-e^{-e^{e-x}}}-e^{-e^{-e^{-x}}}\big)dx` | `e-1` | 7 |
| Kaizo I QF15 | `\int_0^\pi e^{\cos(\cos x)\cosh(\sin x)}\cos[\sin(\cos x)\sinh(\sin x)]\,dx` | `\pi e` | 8 |
| Kaizo II SF12 | `\int_{-\infty}^{\infty}\big(e^{-e^{-2x}}-e^{-e^{-x}}\big)dx` | `\frac{\gamma}{2}` | 8 |
| Kaizo II F7 | `\int_0^\infty\tanh\frac1x\tanh\frac2x\tanh\frac3x\,dx` | `\ln\frac{27}{4}` | 8 |
| Kaizo I SF14 | `\int_0^{\pi/2}\ln^3(\sin x)\,dx` | `-\frac{\pi^3}{8}\ln2-\frac{\pi}{2}\ln^32-\frac{3\pi}{4}\zeta(3)` | 8 |
| Kaizo I F1 | `\int_{-\infty}^{\infty}\sinh(\operatorname{sech}x)\cos(\tanh x)\,dx` | `\pi\sin1` | 9 |
| Kaizo III F12 | `\int_0^{\pi/4}\coth^{-1}\big(1+\tan x\sqrt{\cos2x}\big)dx` | `G` | 9 |
| Kaizo III F8 | `\int_0^\infty\operatorname{Re}\Gamma(ix)\,dx` | `\frac{\pi}{e}-\frac{\pi}{2}` (key had the sign flipped) | 9 |
| Kaizo III F15 | `\int_0^\infty\sin\frac{4\pi}{x}\tan\frac{\pi}{\sqrt x}\tanh\frac{\pi}{\sqrt x}\,dx` | `\pi^3` | 10 |

## Recipes for an original Kaizo problem
1. **Complexified mean value (D8–9).** Take an entire function F and a point on the unit circle:
   Re F(e^{ix}) or F(cos x + i sin x) expanded into real parts (cosh/sinh/cos/sin compositions).
   Integrate over a full or half period so only the constant Fourier term survives (answer like πF(0)
   or π·Re F(…)). Disguise the arguments (tanh x + i sech x lies on the unit circle) and verify numerically.
2. **Shift/scaled Frullani on ℝ (D7–8).** Pick g with limits at ±∞ (a Gumbel CDF e^{−e^{−x}}, a
   nested exponential). Present g(x−a) − g(x) or g(2x) − g(x) with a = e, a year, or ln of something,
   so the answer is a·(g(−∞) − g(∞)) (never a γ-type constant). Hide the shift inside a tower.
3. **Stack a known evaluation under two disguises (D8–10).** Choose an elementary target constant
   (π³/16, π²/8, π⁴/90, π ln 2, (π/2) ln² 2 …) with a known kernel (arctan x/x, ln²x/(1−x), x/cosh x, e^{−x}ln x). Apply an inverse-hyperbolic
   rewrite or a substitution (x = tanh u, x = e^{−t}, x ↦ 1/x) and then wrap in a pairing or IBP so
   the solver needs 2–3 ideas. Run the shortcut audit; record the intended route and conventions.
