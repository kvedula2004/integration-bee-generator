---
name: integral-flavors
description: Competition "flavor" styles for integration bee problems (mit, uk, famat, hs-contest, college-generic, kaizo, classic). Load whenever you write a problem in a particular competition's style, imitate a bee ("MIT-style", "like the UK bee", "FAMAT-ish"), or fill/review meta.flavor in problems/<id>.yaml.
---

# Integral flavors (meta.flavor)

> **House rules (override anything below, including real-contest data):** generated problems must
> have **elementary answers** (no G, γ, ζ(3)/odd ζ, Γ(p/q), Li, erf, Si, W, elliptic — π², √π, φ are fine),
> must print a **single integral** (never a double, triple or multiple integral, or an integral nested
> inside another's integrand; Feynman, Frullani and Fubini swaps are fine as solution routes)
> and must be **novel** (not an **exact match** of a known contest/research/exemplar problem or database
> problem: verbatim, or with only a rename, rescale, reflection or changed constant/year/bound). Real-contest material here is for calibration only. Details and enforcement:
> `integral-construction` → House rules; `ibee.py verify` runs all three checks.

`meta.flavor` is a **list** from this controlled vocabulary. Spell IDs exactly; don't invent new ones
without adding a reference file here.

`mit` · `uk` · `famat` · `hs-contest` · `college-generic` · `kaizo` · `classic`

A flavor is a *style*: notation, answer shape, technique mix, humour and pacing. It is not the
difficulty (`integral-difficulty`), the audience or the round (`integral-audience-format`), or the
surprise (`integral-shock-factor`). Each flavor's reference file gives its conventions, technique
mix with IDs from `integral-techniques`, unified difficulty range, do/don't lists, real exemplars
and recipes. **Read the file for the flavor you are writing before you draft.**

## Summary

| ID | Real-world model | Audience | Signature (one line) | Typical D | File |
|---|---|---|---|---|---|
| `mit` | MIT Integration Bee (qualifier 20/20 min; live RS→QF→SF→F) | college | Speed tricks; year numbers; floor/abs/nested "piecewise worlds"; integrands that collapse; olympiad-flavoured finals; `log` = ln | qual 2–6, live 4–9 | [mit.md](references/mit.md) |
| `uk` | UK University Integration Bee (R1 30/2 h teams; R2 relay; R3 tournament) | college | Depth: graded paper from troll openers to series/special-constant evaluations (G, γ, ζ, Γ); King everywhere; floor→series; DUTIS; `tan⁻¹` notation | 1–9 | [uk.md](references/uk.md) |
| `famat` | FAMAT Student Delegates Bee (+ MAΘ Mu Integration tests) | high-school | AP-BC + one bee trick; year gimmicks; π/4 King problems; +C required; MC with "None of These" on topic tests | 1–6 (7 hinted) | [famat.md](references/famat.md) |
| `hs-contest` | SMT/BMT calculus + SMT bee, old HMMT calc, CMIMC/CMM | high-school | Short-answer written items with exact "nice" answers; nested radicals, reverse product rule, floor→ζ(2); a hard #10 with a quotable fact | 2–8 | [hs-contest.md](references/hs-contest.md) |
| `college-generic` | Typical non-MIT school bee (Scranton, UW, CMU-Q, UConn, Texas A&M, UF easy half) | college | Calc II drill, clean elementary antiderivatives, half u-sub; a few jokes; tricks only in finals | 1–5 (UF-strong to 7) | [college-generic.md](references/college-generic.md) |
| `kaizo` | AoPS "Integration Bee Kaizo" (Calcul8er), beyond-MIT-finals | open | Deliberately past live feasibility: 2–3 stacked ideas, named constants, complex/Frullani/Glasser/polylog, minimal-looking statements | 4–10 (finals 8–10) | [kaizo.md](references/kaizo.md) |
| `classic` | Textbook/community chestnuts (Putnam 1980 A3, Serret, ∫ln sin, Dirichlet, √tan x, Coxeter) | any | Famous integrals a prepared solver may already know; teaching value; often modelled-on rather than new | 3–10 (−1 for chestnut) | [classic.md](references/classic.md) |

## Labeling rules

1. **Label by style, not by source.** An original problem written to read like an MIT RS item is
   `[mit]`, even though it never appeared at MIT.
2. **Primary flavor first; at most 2.** Add a second only when the problem genuinely fits both
   (e.g. `[uk, kaizo]` for a UK R1 #30 type evaluation, `[famat, hs-contest]` for a plain HS
   King problem).
3. **`classic`** means the core idea *is* a well-known chestnut (recognisable to a prepared solver).
   Pair it with the venue flavor it is written for (`[mit, classic]`) and record the idea family in
   `meta.inspiration`. A `classic` problem in the DB must still pass house rule 2: new numbers
   alone are an exact match, so the solution steps must change too. Apply the −1 chestnut adjustment from
   `integral-difficulty` only when the variant is still recognisable.
4. **Flavor must agree with audience** (see `integral-audience-format`): `famat`/`hs-contest` →
   `high-school`; `mit`/`uk`/`college-generic` → `college`; `kaizo` → `open`; `classic` → any.
   If a famat-styled problem needs a college-only technique, it is not famat; re-style or relabel.
5. If no flavor fits, use `college-generic` (college) or `hs-contest` (high school). Don't leave it empty.

## MIT vs UK: the distinction that matters most

They are the two flagship college styles and the easiest to blur. Write to one or the other.

| | `mit` | `uk` |
|---|---|---|
| Philosophy | **Speed**: spot it in 20 s or burn 2 min | **Depth**: "techniques can be a lot deeper" (founder) |
| Qualifier | 20 in 20 min, individual, unordered-feeling; ~45% indefinite | 30 in 2 h, **teams of 3**, strictly ordered easy→hard; ~80–90% definite |
| Hard end | Live finals: structure recognition (floor/level sets, fixed points, Laplace/Dirac limits, Glasser/Boole) in 4–5 min | R1 #25–30: series swaps to **G, γ, ζ(3), Γ/B, ln Γ**, DUTIS; 5–15 min each |
| Constants in answers | Mostly elementary: π, log 2, √3, e, big exact integers; ζ(2)-type late | Named constants are normal: G/n, 1−γ, πG/2 − 7ζ(3)/8, ln(13824π)−7, π coth π, csch |
| Signature devices | Floor/ceil/frac soup (~22% of live), nested abs/radicals/towers, deceptive bulk that cancels, limits and floors *of* integrals | King's rule (~15–25%), floor→telescoping/ζ (~15%), series→ζ/G (~15%), Γ/B (~10%), troll openers |
| Notation | `log`, `arctan`, `\{x\}` frac (or a set!) | `ln`, `tan⁻¹`, `sinh⁻¹`, `cosec`, invented operators with definitions (⨍, ∏ₓ) |
| Humour | Year numbers, absurd-looking collapses | Year numbers + explicit trolls (`dX`, letters in `sin²+cos² ds`, answer "AI") |
| Answers | No +C, no |·| in logs | +C optional; half marks for near misses; no infinite sums |

Rule of thumb: if the problem rewards a 5-minute series/parameter manipulation with deep
technique, it is UK (in this project the UK-style answer must still be elementary — e.g. π²/12,
ln 2 combinations, π/√3 — never G or γ). If the problem rewards one structural observation under time pressure and
the answer is π, an integer or a year-number expression, it is MIT.

## Workflow when writing in a flavor

1. Read the flavor file (conventions, do/don't, recipes) and the target round's row in
   `integral-audience-format`.
2. Pick technique IDs from the flavor's technique mix, weighted by its stated shares, then construct
   using `integral-construction`.
3. Run the flavor's **don't** list as a checklist before saving (e.g. no G in famat, no +C missing in
   famat live, no infinite-sum answer in uk).
4. Set `meta.flavor`, `meta.inspiration` (real problem it echoes), and `meta.answer_form`
   (vocabulary in `integral-audience-format`).
