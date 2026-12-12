# Integration Bee Generator

Claude Code harness for generating, collating, verifying, rendering and getting feedback on integration bee problems.

## Layout
- `harness/ibee.py` — CLI over the problem database; each command belongs to one framework (table below). Run with `.venv/bin/python harness/ibee.py ...` (setup: `python3 -m venv .venv && .venv/bin/pip install -r requirements.txt`).
- `harness/tests/` — gate tests that run the CLI against a throwaway database: `.venv/bin/python -m unittest discover -s harness/tests`. Run them after any harness change.
- `harness/novelty.py` — elementary-answer and machine novelty checks; `harness/known_corpus.json` is the corpus of known integrals that `ibee.py corpus` builds from `research/` and the skills.
- `harness/briefs/` — the sealed reviewers' briefs (`common.md` plus `reviewer.md` or `auditor.md`), sent by `ibee.py review-run`.
- `harness/templates/` — LaTeX templates (`written.tex` numbered test, `live.tex` projector deck, `calibration.tex` blind rating sheet). Answers + solutions always render at the end of the document.
- `problems/` — **private** database: `ib-NNNN.yaml` per problem, `tests/<name>.yaml` per assembled test, `batches/<name>.yaml` per question-creation batch (spec + which ids fill which slot), `review-logs/` (each sealed review's event stream), generated `INDEX.md`/`index.json`.
- `problems_archive/` — **private** rejected (exact-match / flawed) problems moved out of the database by `ibee.py archive`; still used by the novelty check.
- `tests_out/<test>/` — **private** rendered output, one folder per test (`<test>.pdf`, `.tex`, `<test>-feedback.yaml`). PDFs are built in a scratch dir, validated, then swapped in atomically.
- `harness/calib.py` — difficulty calibration data: which MIT Integration Bee players (2023–2026) solved each live integral within its limit, from the official round PDFs and the recordings' captions (`calib status` names the next step). Optional deps: `requirements-calib.txt`.
- `harness/briefs/rater.md` — the sealed difficulty rater's brief (`review-run --block difficulty_review`): a third session that sees only the statement and audience, then the answer, and rates D, time, shock and techniques from the rubric skills alone. Optional until calibration Part 4 turns it into a gate; `calib rate`/`bench` run the same code on the MIT benchmark.
- `harness/calib_fit.py` — Bayesian probit item-response fit (Gibbs sampler) behind `calib report`, which compares the rubric anchors' D and T with observed solve rates on 2023–2025 only. 2026 is the held-out test: never fit, shown or used for skill edits before the one-shot eval.
- `calibration/` — **private** calibration data (PDFs, captions until `calib purge`, transcribed problems, anonymous outcomes). Player names are salted hashes; the name map lives in `calibration/names.yaml` only until `purge`, which also empties the extractor's free-text notes (they can hold misspelled names) and refuses while any known name remains. `calib correct` records a person's fix to one result; corrections are applied on every load.
- `research/` — source research on real bees (MIT, UK, high school, US college, AoPS Kaizo, technique taxonomy).
- `.claude/skills/` and `.claude/agents/` — split into the two frameworks below.

## Two independent frameworks
Every skill and agent belongs to exactly one. Neither invokes the other, and each runs without knowing the other exists. The database is their only link: question creation writes reviewed problems into it, and test generation reads them.

| | Question creation | Test generation |
|---|---|---|
| Job | Write problems and review their novelty as they are created | Assemble and render tests from the database |
| Workflow | `generate-integrals`, `integral-feedback` | `build-bee-test` |
| Agents / sessions | sealed review sessions started by `review-run` (no subagent) | `test-builder` |
| Reference skills | `integral-construction`, `integral-techniques`, `integral-difficulty`, `integral-shock-factor`, `integral-flavors` | `integral-audience-format`, `integral-timing` |
| Step machine | `batch-start`, `next <batch>`, `next --feedback` | `test-next` |
| Harness | `new`, `verify`, `check`, `settle`, `supersede`, `batch-finish`, `review-run`, `review-packet`, `review-stats`, `corpus`, `archive`, `lint`, `stamp-legacy`, `index`, `feedback`, `feedback-import` | `query`, `stats`, `test-stats`, `render` |
| Writes | `problems/ib-*.yaml`, `problems/batches/`, `problems_archive/`, lessons | `problems/tests/`, `tests_out/` |

- Reference skills are read-only rubrics, so either framework may read them for labels and scales. Using a rubric is not a dependency; invoking the other framework's workflow or agent is.
- Both novelty reviews happen once, when a problem is created, on every problem, and never because of a test. A problem without both stays `draft` and cannot be used.
- Test generation never writes, edits, reviews or re-scores a problem. If the database cannot fill a test, it reports the gap and stops. The only change it makes to a problem is `render --mark-used`, after the user confirms the test will run.
- Question creation has no notion of a test: no slots, selections or test-level quotas.

## Rules
- NEVER commit or push anything under `problems/`, `problems_archive/`, `tests_out/` or `calibration/` (gitignored; never `git add -f`). Check `git status` before committing.
- Every generated problem must pass `ibee.py verify` (answer check + single-integral statement + elementary + novelty + both reviews) before it is called done; never adjust an answer to match quadrature without re-deriving it.
- **Unstable integrals are never checked numerically at their printed size**: huge exponents or rates, overflow, vanishing or spiking integrands, unconverged quadrature. `verify` returns UNSTABLE for these. Use `method: symbolic` or `family` with a general-n proof, and never shrink a domain or simplify an integrand to get a pass.
- **Elementary answers only**: no G, γ, ζ(3)/odd ζ, Γ(p/q), Li, erf, Si, W, elliptic or unevaluated sums in any answer/antiderivative, for every audience and flavor (π², √π, φ are fine).
- **Single-integral statements only**: no double, triple or multiple integrals (∬, ∭, ∫⋯∫, dx dy, dA, a region of the plane), no integral nested inside another integral's integrand, and no integrand defined through another integral, for every audience and flavor. Allowed: one integral under a lim, Σ or ⌊·⌋; separate single integrals added, subtracted or divided; an integral used as a bound. Feynman, Frullani, Fubini swaps and Riemann sums read as double integrals are fine in solutions.
- **Novel problems only, meaning no exact matches**: never a problem from `research/`, skill exemplars/anchors, real contests/textbooks, or the database, verbatim or with only a rename, rescale, reflection/inversion, or changed constant, year or bound. Similar ideas, shared tricks and simple one-idea problems are allowed. Reuse techniques, not integrands. `meta.inspiration` names the idea family, not a source problem.
- **Average novelty stays high**: reviewers give every problem a `novelty_score` from 1 to 5 at creation, and a test's mean `final_audit` score targets ≥ 3.5. Selecting for that is test generation's job.
- These rules are enforced by `ibee.py verify`/`check` (and `lint` for the statement shape): single-integral statement check, elementary check, machine novelty check against `harness/known_corpus.json` and the database, and two mandatory independent reviews — `novelty_review` (first reviewer) and `final_audit` (adversarial auditor), both with verdict `novel` and a `novelty_score`. Code writes each review from its own sealed headless session (`ibee.py review-run`: `claude -p` on the user's Claude Code login, never an API key), one problem at a time. The session works in a scratch directory holding only public reference material, other problems' statements and a sympy wrapper, with no web tools, because problems are private and are never sent to external services. It solves the problem blind, code records that answer before the reveal, and code voids the review if any tool call reaches for the database. Never review a problem yourself or by a subagent. Refresh the corpus with `ibee.py corpus` after editing research/skills.
- **Code owns the step order.** Each workflow skill is a loop: ask the step machine (`ibee.py next <batch>`, `next --feedback`, `test-next <test>`) for the one next step, do it, ask again. The machine derives state from the database, so a session can stop and resume anywhere; never skip, reorder or merge steps. `settle` rejects and archives non-novel problems and reopens their slots (at most 3 attempts per slot); a problem whose statement or answer changed after review moves to a new id through `supersede`.
- **Gates live in code, not prompts.** Only `review-run` writes reviews: `verify` accepts a review only with its runner record (clean audit, blind answer, its own session id; the author and both reviewers are three different sessions), except reviews marked `legacy: true`. Each review stores a content hash of the statement and answer, so editing either voids both reviews (a changed problem gets a new id). `final_audit` can only follow a current `novel` `novelty_review`. `verified` is set only by `verify` and `used` only by `render --mark-used`; `feedback` can approve only a verified problem. `render` and `test-stats` accept only problems that pass `ready_reasons`. Reviews written on or before 2026-12-10 carry `legacy: true` (stamped once by `stamp-legacy`).
- Use technique IDs from `integral-techniques` (controlled vocabulary) and the rubrics in `integral-difficulty` / `integral-timing` / `integral-shock-factor` for metadata.
- When showing generated problems to the user, hide answers/solutions unless asked.
- Commit and push skill/harness/research changes regularly.
