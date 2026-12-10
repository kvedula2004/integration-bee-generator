---
name: generate-integrals
description: Create new, original integration bee problems, put each one through two independent novelty reviews at creation, and save them to the private problem database with full metadata (difficulty, time, techniques, flavor, format, shock factor) and numeric verification. Use when the user asks to write, generate, brainstorm or add integrals / bee problems, e.g. "/generate-integrals 8 college mit live-final shock>=3". Not for assembling tests.
---

# Generate integration bee problems

**Framework: question creation.** This workflow ends when reviewed problems are in the database. It has no notion of a test: never take slots, selections or test quotas as input, and never invoke `build-bee-test`, the `test-builder` agent or `ibee.py render`. See `CLAUDE.md` → Two independent frameworks.

Goal: every saved problem is **novel**, prints a **single integral**, has an **elementary answer**, is correct (numerically verified), has passed two independent reviews, and is labeled consistently enough that the database can be queried like a catalog.

## Non-negotiable house rules
1. **Elementary answers only** — rationals, π, e, radicals, φ, exp/log/trig/inverse-trig/hyperbolic values.
   Never G, γ, ζ(3)/odd ζ, Γ(p/q), Li, erf, Si/Ci/Ei, W, elliptic, or unevaluated sums. This holds for
   every flavor (uk/kaizo included): hard problems get hard *routes*, not exotic constants.
2. **Novel problems only: no exact matches.** Never a problem from `research/`, the skill
   exemplars/anchors, any real contest or textbook, or the existing database, verbatim or with only a
   rename, rescale, reflection/inversion, or changed constant, year or bound. Similar ideas, shared
   tricks and simple one-idea problems are allowed. Reuse techniques, never integrands.
3. **Single-integral statements only.** Never print a double, triple or multiple integral (∬, ∭,
   ∫⋯∫, dx dy, dA, a region of the plane), an integral nested inside another's integrand, or an
   integrand defined through another integral. One integral under a lim, Σ or ⌊·⌋, separate integrals
   added or divided, and an integral as a bound are fine. Feynman, Frullani and Fubini swaps are fine
   as solution routes. Full rule: `integral-construction` → House rules.
4. A problem counts as done only when `ibee.py verify` reports NUMERIC PASS + STATEMENT PASS + ELEMENTARY PASS +
   NOVELTY PASS (or WARN with a justified `novelty_note`) + REVIEW PASS. REVIEW PASS requires
   `novelty_review` and `final_audit`, each with verdict `novel` and a `novelty_score`, from two
   different reviewers, neither the author. The harness enforces this: without both a problem cannot
   reach `verified` and `render` refuses it. Full detail: `integral-construction` → House rules.

## 0. Parse the request
Pin down (ask only if genuinely ambiguous; otherwise use these defaults). These are labels on each problem, not positions in a test.

| knob | default | values |
|---|---|---|
| count | 5 | |
| audience | college | high-school, college, open |
| flavor | college-generic | mit, uk, famat, hs-contest, college-generic, kaizo, classic |
| format | live-middle | written-qualifier, live-early, live-middle, live-final, tiebreaker, practice |
| difficulty | from format (see integral-difficulty) | 1–10 or a range |
| shock | any | 1–5, or a minimum |
| techniques | spread / unspecified | IDs from integral-techniques |

## 1. Load the knowledge skills
Read the SKILL.md of: `integral-techniques`, `integral-construction`, `integral-difficulty`, `integral-timing`, `integral-shock-factor`, `integral-flavors`, `integral-audience-format`. Open their `references/` only for the flavor/level you need. Also read `.claude/skills/integral-feedback/references/lessons.md`, because accumulated user preferences override defaults. If `research/` or skill exemplars changed since the last run, refresh the novelty corpus with `ibee.py corpus`.

## 2. Check the database first
```bash
.venv/bin/python harness/ibee.py stats
.venv/bin/python harness/ibee.py query --audience <a> --flavor <f> --min-diff <d-1> --max-diff <d+1>
```
Avoid exact matches of existing problems. Prefer techniques that are under-represented in `stats` unless the user asked for specific ones.

## 3. Draft
For each problem, follow integral-construction: pick the core idea and an **elementary** target answer first, then **invent** the integrand from scratch (don't recall a famous integral and perturb it). Write out a full solution yourself before saving: if you can't solve it cleanly within the target time, it is mis-rated. For a batch, vary techniques and answer forms (don't make five π/4 problems), and aim for a high `novelty_score`.

For large batches (≳15), you may split the writing across subagents by flavor/difficulty band, each given the same skill list and writing distinct id ranges; then review their output yourself.

## 4. Save
```bash
.venv/bin/python harness/ibee.py new      # prints next id + skeleton
```
Write `problems/<id>.yaml` (one file per problem; ids must be unique — run `new` again after each save). Fill every field; `status: draft`; set `author:` (e.g. `claude-gen-<batch>`); `meta.inspiration` names the technique/idea family (never a source problem).

## 5. Machine checks — mandatory
```bash
.venv/bin/python harness/ibee.py verify <ids...>
.venv/bin/python harness/ibee.py lint <ids...>
```
At this stage REVIEW fails and `status` stays `draft`. Everything else must pass before review.
- FAIL → the answer or the verification block is wrong. Re-derive; never "fix" by editing the answer to match quad without understanding why.
- ERROR → usually sympy syntax, a missing breakpoint, or a singular endpoint; fix the block.
- UNSTABLE → floating point cannot check this problem at its printed size (see `references/verification.md` in `integral-construction`). Rewrite the block as `symbolic` or `family`, with a general-n proof in `solution`. Never shrink the domain or simplify the integrand to get a pass.
- STATEMENT FAIL → the statement is a double/multiple or nested integral: redesign it as a single integral (the double integral may only appear in the solution).
- ELEMENTARY FAIL → the answer uses a forbidden constant/function: redesign (change coefficients/bounds/kernel) until it is elementary.
- NOVELTY BLOCK → read the match. If it is a real match, discard the integrand and design a new one.
- NOVELTY WARN → read each listed match; if it is not an exact match, add a one-line `novelty_note:` and re-run; otherwise redesign.
- `method: manual` only when numeric checking is impossible (say why in `verification.message`) — these stay `draft` until the user approves.

## 6. First independent review — mandatory
Spawn a fresh `novelty-reviewer` subagent for every new problem, with `block: novelty_review` and `reviewer_id: claude-novelty-reviewer-<batch>`. Send the problem ids only, with no mention of any test, selection or earlier verdict.

## 7. Second independent review — mandatory
Spawn another fresh `novelty-reviewer` subagent (a new agent, never the author or the step 6 reviewer) for every problem that passed step 6, with `block: final_audit` and `reviewer_id: claude-novelty-auditor-<batch>`. Reviewers disagree, so this is not a formality. It must not be told the first reviewer's result. The reviewers read problems through `ibee.py review-packet`, which hides other reviews, so they stay blind to each other.

## 8. Settle each problem
```bash
.venv/bin/python harness/ibee.py feedback <id> --status rejected --by <reviewer_id> --comment "<verdict and reason>"
.venv/bin/python harness/ibee.py archive
.venv/bin/python harness/ibee.py verify <ids...>     # survivors advance to verified
```
Reject and archive every `duplicate` or `flawed` problem, so the database holds only novel problems and the archive keeps the rest for the novelty check. Do not reject a problem for a low score: the score is recorded and stays with it. If a `duplicate` cites a source only from memory, or a `flawed` verdict means the reviewer could not confirm the answer, name it in your report, because those are judgments the user may want to overrule. A replacement is a new id, sent back through steps 4–7. Keep `--by` truthful: use `user` only for the user's own words.

## 9. Index and report
```bash
.venv/bin/python harness/ibee.py index
```
Report to the user a compact table: id, statement (LaTeX), difficulty, time, shock, novelty scores, techniques, verification status, but NOT answers/solutions unless asked (the user may want to try them). Say plainly which `verification` blocks do not evaluate the printed integrand (`family` and `expression` rewrites).

## Privacy
`problems/` and `tests_out/` are gitignored and must never be committed or pushed. Do not paste problems into external services, including web search during review.
