---
name: integral-audience-format
description: Audience (high-school / college / open) and format (written-qualifier, live-early, live-middle, live-final, tiebreaker, practice) rules for integration bee problems, plus answer-format conventions and test blueprints. Load when deciding a problem's audience or format, setting meta.audience / meta.format / meta.answer_form, choosing answer conventions (+C, |·| in logs, multiple choice with "None of These"), or composing a qualifier, live bracket, HS bee or mock Kaizo.
---

# Audience and format

> **House rules (override anything below, including real-contest data):** generated problems must
> have **elementary answers** (no G, γ, ζ(3)/odd ζ, Γ(p/q), Li, erf, Si, W, elliptic — π², √π, φ are fine),
> must print a **single integral** (never a double, triple or multiple integral, or an integral nested
> inside another's integrand; Feynman, Frullani and Fubini swaps are fine as solution routes)
> and must be **novel** (not an **exact match** of a known contest/research/exemplar problem or database
> problem: verbatim, or with only a rename, rescale, reflection or changed constant/year/bound). Real-contest material here is for calibration only. Details and enforcement:
> `integral-construction` → House rules; `ibee.py verify` runs all three checks.

Audience decides **what may be used**. Format decides **what shape the problem must have** (length,
answer, time, ordering). Flavor (`integral-flavors`) decides the style. Difficulty numbers keep their
meaning across all of them (`integral-difficulty`). Detailed test blueprints are in
[references/blueprints.md](references/blueprints.md).

## 1. Audience (`meta.audience`)

| Value | Who | Ceiling | Flavors |
|---|---|---|---|
| `high-school` | AP Calc BC / A-level students at FAMAT, SMT, BMT, CMM, Pitt/Scranton HS | D7 (D8 with a hint) | `famat`, `hs-contest` (+`classic`) |
| `college` | Undergrads at MIT, UK bee, school bees | D9 live; D10 only in written/UK R1 tail | `mit`, `uk`, `college-generic` (+`classic`) |
| `open` | No syllabus limit (Kaizo, "for fun") | D10 | `kaizo` |

`ibee.py query --audience X` also returns `open` problems, so tag `open` only when a problem really
needs no syllabus limit. Never tag `open` to make something show up everywhere.

### HS syllabus boundary (the rule: AP-BC + at most **one** bee-culture trick)
- **Always assumed:** u-sub incl. spot-the-derivative, IBP (tabular, cyclic), partial fractions, trig
  powers/identities, trig sub, improper integrals, FTC/Leibniz, Riemann sums, basic series.
- **Expected at HS bees (beyond AP, culturally standard):** King's rule (incl. double King), odd/even,
  periodicity, f(x)+f(−x) pairing, x ↦ 1/x, reverse product/quotient rule, Weierstrass (+ the
  ∫₀^{2π} dx/(a+b cos x) formula), floor/frac → telescoping/ζ(2)/π/4, nested radicals/continued
  fractions/towers with inverse-function area, limits of integrals, integer-parameter Beta, Wallis.
- **Only quoted or hinted:** Gaussian √π, Dirichlet π/2, ∫ln sin, ζ(2) (ζ(3), Γ reflection, β(3) only
  as a printed hint). Feynman only at the hardest tier and only when an elementary route also exists.
- **Never:** contour/residues, polylogs beyond ζ(2), Catalan G or γ as an answer, Glasser,
  non-integer Γ (unhinted), Li₂/erf/Si/W/elliptic answers, multivariable derivations.
- **Answers:** elementary and "nice": integers, rationals, π, ln, √, e, φ, π²/6.

### College boundary
Everything above plus `euler-sub`, `reciprocal-pair`, `hyperbolic`, `dirichlet-kernel`, `feynman`,
`frullani`, `beta-gamma` (non-integer), `series-expansion`, `log-sine`, `complex-exponential`,
`glasser` (UK style), limits of integrals. Real MIT/UK bees sometimes use G, γ, ζ(3), Γ values —
**this project does not**: every generated answer is elementary for every audience (house rules).
Full technique lists: `integral-techniques` → "Syllabus by audience".

## 2. Format (`meta.format`, a list)

Tag every format the problem genuinely fits (e.g. `[written-qualifier, live-early]`). Difficulty
ranges are on the unified scale, per audience.

| Format | Role | HS D | College D (MIT / UK / generic) | Live time / pace |
|---|---|---|---|---|
| `written-qualifier` | Screening test, many items | 1–6 | 2–6 / 1–9 / 1–4 | 1 min (MIT), 90 s (FAMAT), 4 min (UK, team) |
| `live-early` | First live rounds (MIT RS, FAMAT elims, UK B1–B2) | 1–4 | 4–6 / 3–6 / 1–3 | 90 s–2.5 min |
| `live-middle` | QF/SF, UK B3 | 3–5 | 6–8 / 5–7 / 2–4 | 2–4 min |
| `live-final` | Finals / showcase | 3–6 | 7–9 / 6–8 / 4–6 | 3–5 min |
| `tiebreaker` | Sudden death / closest-wins | any (round level) | any | 1–2 min, or estimation |
| `practice` | Drills, teaching, mock sets | anything | anything | untimed |

### written-qualifier requirements
- **Many short problems**; each answer checkable by a grader in seconds against a key.
- **No ambiguity:** one reading of the statement; integrand real and integrable on the whole interval
  (run the pole/sign scan); natural domain obvious for indefinite ones; state conventions in the header.
- Unique closed-form answer (record accepted equivalents in the solution: "Accepted: …").
- **Ordering / ramp:** easy→hard (UK, FAMAT, HS tests strictly; MIT roughly, with 2–3 hard items
  scattered). Q1 is a trivial or trap opener.
- Budget: Σ `est_time_sec` ≈ 1.25–1.7 × the allotted time for the median strong entrant (real seconds, `integral-timing`).
- Mix: ~45% indefinite (MIT) / 10–20% (UK) / ~30% (HS); no technique primary on > 20% of items;
  ≤ 2–4 high-shock gimmicks.

### Live-round requirements (all `live-*`)
- **Readable from a projector:** the statement fits on one display line at large size (≈ ≤ 60 LaTeX
  tokens; at most one short defining line, e.g. "f(x)=…" or "2026 x's"). No fine print, no
  multi-part questions.
- **Single clean answer** a host can check in ~10 s (short closed form; indefinite ≤ 3 terms).
- **Time-limit fit:** `est_time_sec` ≤ ~1.5 × the round limit for the intended solver (about a quarter or more
  finish in time; `integral-timing` → Round fit); nothing that needs 2 pages.
- **Crowd appeal:** visible "aha", year numbers, collapses; shock 3–5 welcome from QF on.
- **Escalation by round:** early → middle → final rises by ~1–2 D per stage; keep 1–3 spares per round.
- `live-final` = showcase: the hardest, most striking problems; 1 callback/chestnut variant is fine;
  calibrate so the winner solves 2–3 of 5 (MIT) — at least one problem may go unsolved.

### tiebreaker requirements
Three kinds — tag with `meta.tags: [tb-sudden-death | tb-lightning | tb-estimate]`:
- **Sudden death:** an extra integral at the round's D and limit; first correct wins. Short and unambiguous.
- **Lightning:** ≤ 1 min each (MIT lightning round); D one lower than the round, `est_time_sec ≤ 85`.
- **Estimate / closest-wins:** a definite integral with no nice closed form (or a decimal requested),
  e.g. UF's last item scored e^{−|A−I|}, SMT 2025 ∫_π^{2025π} sin²x/ln x to 4 decimals. Store the
  value to ≥ 10 digits as `answer` (decimal) and in `verification.answer`; `answer_form: numeric`.

### practice
Anything: classics, long grinds, special-function answers, teaching ladders. Still verified; still original.

## 3. Answer-format rules per competition

| Style | Indefinite | Logs | Accepted forms / constants | Other |
|---|---|---|---|---|
| MIT | **no +C** | **no |·| needed** | simplified closed form; `log` = ln; arcsinh etc. OK | qualifier: no partial credit |
| UK | +C optional | either | closed form; G, γ, ζ, Γ OK; **infinite sums/products rejected** | half marks for near misses |
| FAMAT SD Bee | **+C mandatory** (live) | as natural | exact closed form | yes/no host check |
| FAMAT / MAΘ topic tests | n/a (MC) | — | **A–D + E "None of These Answers"**; MAΘ adds DNE/Divergent | free-response: rationalised, simplest radical form |
| SMT / BMT | +C | as natural | exact; BMT: lowest terms, square factors out of radicals, **no Σ/Π**; π, e, ln 2 OK | some years: integer encodings (m+n) |
| UF | +C optional | natural domain | closed form only, no infinite series | last item decimal tiebreaker |
| Scranton | — | logs needn't combine | strict: no negative exponents (e^{−1} wrong), trig evaluated | |
| UConn | no +C | — | any answer valid on some open interval | |
| Kaizo | no +C | sometimes kept | any valid form; special functions if named; list equivalents | |

**Database convention (always):** store `answer` without +C and without unnecessary |·| (as in the
SKELETON); put accepted equivalents and any domain/branch note on the last line of `solution`
("Accepted: …"). Rendering adds +C per test policy.

**Multiple choice (FAMAT/MAΘ style, on request):** add a top-level `choices:` list of LaTeX math strings
(A–D + `\text{None of these}`), `correct_choice: C` (letter), and `meta.tags: [mc]`. The written
renderer prints the choices under the integral and the key shows the correct letter. Distractors are near misses (factor 2, sign, π/4 vs π/8, dropped |·|, wrong branch). Make
E correct on ~20–25% of items, including when the integral diverges.

### `meta.answer_form` vocabulary
`integer`, `rational`, `pi`, `pi-power` (π², π²/6, 7π⁴/120), `log`, `log-pi`, `sqrt`, `e`,
`hyperbolic`, `golden`, `inverse-trig` (arctan/arcsin values), `elementary-fn` (indefinite).
Pick the dominant non-trivial constant. (`zeta`, `catalan`, `euler-gamma`, `gamma-fn`, `special-fn`
describe real contest answers in the research only — generated problems never use them.)

## 4. Composing a test
1. Pick a blueprint from `references/blueprints.md` (or adapt the nearest one); copy its slot table.
2. Fill slots by querying the DB (`build-bee-test`), respecting per-slot D, time, technique and shock.
3. Check: difficulty ramp/escalation, time budget, technique spread (≤ 20% per primary), answer-form
   mix (no five π/4s), ≤ the blueprint's shock quota, spares present for live rounds.
4. Metadata the blueprint implies (audience, flavor, format, D range) must match every chosen problem;
   if slots cannot be filled, report the gap and stop (`build-bee-test` never creates problems).

| Blueprint | audience | flavor | format | D range |
|---|---|---|---|---|
| MIT-style qualifier | college | mit | written-qualifier | 1–6 |
| FAMAT-style qualifier | high-school | famat | written-qualifier | 1–6 |
| UK-style qualifier | college | uk | written-qualifier | 1–9 |
| Live bracket (MIT model) | college | mit | live-early / live-middle / live-final / tiebreaker | 4–9 |
| HS bee (FAMAT/SMT live) | high-school | famat, hs-contest | written-qualifier, live-early, live-final, tiebreaker | 1–6 |
| School bee (generic) | college | college-generic | written-qualifier, live-early, live-final | 1–5 |
| Mock Kaizo | open | kaizo | practice (rounds via tags) | 3–10 |
