---
name: generate-integrals
description: Generate new, original integration bee problems and save them to the private problem database with full metadata (difficulty, time, techniques, flavor, format, shock factor) and numeric verification. Use when the user asks to write, generate, brainstorm or add integrals / bee problems, e.g. "/generate-integrals 8 college mit live-final shock>=3".
---

# Generate integration bee problems

Goal: every saved problem is **novel**, has an **elementary answer**, is correct (numerically verified), and is labeled consistently enough that the database can be queried like a catalog.

## Non-negotiable house rules
1. **Elementary answers only** — rationals, π, e, radicals, φ, exp/log/trig/inverse-trig/hyperbolic values.
   Never G, γ, ζ(3)/odd ζ, Γ(p/q), Li, erf, Si/Ci/Ei, W, elliptic, or unevaluated sums. This holds for
   every flavor (uk/kaizo included): hard problems get hard *routes*, not exotic constants.
2. **Novel problems only** — never a problem from `research/`, the skill exemplars/anchors, any real
   contest or textbook chestnut, or the existing database, verbatim *or disguised* (rescaled, reflected,
   renamed, re-parametrized, constants/years changed). Reuse techniques, never integrands.
3. A problem counts as done only when `ibee.py verify` reports NUMERIC PASS + ELEMENTARY PASS +
   NOVELTY PASS (or WARN with a justified `novelty_note`) + REVIEW PASS. REVIEW PASS requires an
   `novelty_review` block with verdict `novel` written by an **independent reviewer** (a fresh subagent,
   never the author — `novelty_review.by` must differ from `author`). The harness enforces this:
   without it a problem cannot reach `verified` and `render` refuses it. Full detail: `integral-construction` → House rules.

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
Read the SKILL.md of: `integral-techniques`, `integral-construction`, `integral-difficulty`, `integral-timing`, `integral-shock-factor`, `integral-flavors`, `integral-audience-format`. Open their `references/` only for the flavor/level you need. Also read `.claude/skills/integral-feedback/references/lessons.md` — accumulated user preferences override defaults. If `research/` or skill exemplars changed since the last run, refresh the novelty corpus with `ibee.py corpus`.

## 2. Check the database first
```bash
.venv/bin/python harness/ibee.py stats
.venv/bin/python harness/ibee.py query --audience <a> --flavor <f> --min-diff <d-1> --max-diff <d+1>
```
Avoid near-duplicates of existing problems (same core trick + same disguise). Prefer techniques that are under-represented in `stats` unless the user asked for specific ones.

## 3. Draft
For each problem, follow integral-construction: pick the core idea and an **elementary** target answer first, then **invent** the integrand from scratch (don't recall a famous integral and perturb it). Write out a full solution yourself before saving — if you can't solve it cleanly within the target time, it is mis-rated. For a batch, vary techniques and answer forms (don't make five π/4 problems).

For large batches (≳15), you may split the work across subagents by flavor/difficulty band, each given the same skill list and writing distinct id ranges; then review their output yourself.

## 4. Save
```bash
.venv/bin/python harness/ibee.py new      # prints next id + skeleton
```
Write `problems/<id>.yaml` (one file per problem; ids must be unique — run `new` again after each save). Fill every field; `status: draft`; `meta.inspiration` names the technique/idea family (never a source problem). Never copy or disguise a known problem.

## 5. Verify — mandatory
```bash
.venv/bin/python harness/ibee.py verify <ids...>
.venv/bin/python harness/ibee.py lint <ids...>
```
- PASS → status auto-advances to `verified`.
- FAIL → the answer or the verification block is wrong. Re-derive; never "fix" by editing the answer to match quad without understanding why.
- ERROR → usually sympy syntax, a missing breakpoint, or a singular endpoint; fix the block.
- ELEMENTARY FAIL → the answer uses a forbidden constant/function: redesign (change coefficients/bounds/kernel) until it is elementary.
- NOVELTY BLOCK → it is a known or existing problem (possibly disguised): discard the integrand and design a new one. NOVELTY WARN → read each listed match; if genuinely different, add a one-line `novelty_note:` and re-run; otherwise redesign.
- `method: manual` only when numeric checking is impossible (say why in `verification.message`) — these stay `draft` until the user approves.

## 5b. Independent novelty review — mandatory
Set `author:` on every problem you write (e.g. `claude-gen-<batch>`). Then spawn a **fresh** reviewer
subagent (general-purpose; it must not be the author) with this brief: act as `claude-novelty-reviewer`;
read the House rules in `integral-construction`; for each new problem, search `research/` and all skill
files (grep key subexpressions in LaTeX and unicode forms), its own knowledge of real contests/textbooks
(MIT/UK/Putnam/HMMT/SMT/BMT/FAMAT/Kaizo, Nahin, MSE), the web if something looks familiar, and the
whole database, plus textbook/JEE/Doubtnut/MSE banks; judge whether the problem is novel or a disguised
variant (rescaled, reflected, inverted, renamed, constants/years changed, one-substitution away, same
integrand family with new numbers, or **same primary trick AND same answer value** as a known problem —
the user treats that as not novel; routine textbook drills count as derivative); write
`novelty_review: {by, verdict: novel|derivative|duplicate, closest_known, why_different}`; never edit
the problem itself; then run `ibee.py verify <ids>`. Mark every `derivative`/`duplicate` problem
`rejected` (`ibee.py feedback <id> --status rejected --comment ...`), run `ibee.py archive` so the
database only ever holds novel problems, and replace each with a newly designed one (new id) sent
through the same review.

## 5c. Second independent audit — mandatory
Reviewers disagree: a fresh second auditor rejected 7 of 20 problems a first reviewer had passed. After
5b, spawn ANOTHER fresh subagent (`claude-novelty-auditor-<batch>`, never the author or the 5b reviewer)
with the same brief, writing `final_audit: {by, verdict, closest_known, reason, searches}` and, on a
non-novel verdict, overwriting `novelty_review` with its verdict. The harness requires both reviews to say
`novel`. Reject + `ibee.py archive` anything that fails, then replace it.

## 6. Index and report
```bash
.venv/bin/python harness/ibee.py index
```
Report to the user a compact table: id, statement (LaTeX), difficulty, time, shock, techniques, verification status — but NOT answers/solutions unless asked (the user may want to try them). Offer to render a preview: `ibee.py render --ids ... --out preview`.

## Privacy
`problems/` and `tests_out/` are gitignored and must never be committed or pushed. Do not paste problems into external services.
