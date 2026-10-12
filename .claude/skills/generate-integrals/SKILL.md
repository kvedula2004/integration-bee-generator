---
name: generate-integrals
description: Generate new, original integration bee problems and save them to the private problem database with full metadata (difficulty, time, techniques, flavor, format, shock factor) and numeric verification. Use when the user asks to write, generate, brainstorm or add integrals / bee problems, e.g. "/generate-integrals 8 college mit live-final shock>=3".
---

# Generate integration bee problems

Goal: every saved problem is original, correct (numerically verified), and labeled consistently enough that the database can be queried like a catalog.

## 0. Parse the request
Pin down (ask only if genuinely ambiguous; otherwise use these defaults):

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
Read the SKILL.md of: `integral-techniques`, `integral-construction`, `integral-difficulty`, `integral-timing`, `integral-shock-factor`, `integral-flavors`, `integral-audience-format`. Open their `references/` only for the flavor/level you need. Also read `.claude/skills/integral-feedback/references/lessons.md` — accumulated user preferences override defaults.

## 2. Check the database first
```bash
.venv/bin/python harness/ibee.py stats
.venv/bin/python harness/ibee.py query --audience <a> --flavor <f> --min-diff <d-1> --max-diff <d+1>
```
Avoid near-duplicates of existing problems (same core trick + same disguise). Prefer techniques that are under-represented in `stats` unless the user asked for specific ones.

## 3. Draft
For each problem, follow integral-construction: pick the core idea and target answer first, then build/disguise. Write out a full solution yourself before saving — if you can't solve it cleanly within the target time, it is mis-rated. For a batch, vary techniques and answer forms (don't make five π/4 problems).

For large batches (≳15), you may split the work across subagents by flavor/difficulty band, each given the same skill list and writing distinct id ranges; then review their output yourself.

## 4. Save
```bash
.venv/bin/python harness/ibee.py new      # prints next id + skeleton
```
Write `problems/<id>.yaml` (one file per problem; ids must be unique — run `new` again after each save). Fill every field; `status: draft`; `meta.inspiration` names any known integral it is modeled on. Never copy a contest problem verbatim.

## 5. Verify — mandatory
```bash
.venv/bin/python harness/ibee.py verify <ids...>
.venv/bin/python harness/ibee.py lint <ids...>
```
- PASS → status auto-advances to `verified`.
- FAIL → the answer or the verification block is wrong. Re-derive; never "fix" by editing the answer to match quad without understanding why.
- ERROR → usually sympy syntax, a missing breakpoint, or a singular endpoint; fix the block.
- `method: manual` only when numeric checking is impossible (say why in `verification.message`) — these stay `draft` until the user approves.

## 6. Index and report
```bash
.venv/bin/python harness/ibee.py index
```
Report to the user a compact table: id, statement (LaTeX), difficulty, time, shock, techniques, verification status — but NOT answers/solutions unless asked (the user may want to try them). Offer to render a preview: `ibee.py render --ids ... --out preview`.

## Privacy
`problems/` and `tests_out/` are gitignored and must never be committed or pushed. Do not paste problems into external services.
