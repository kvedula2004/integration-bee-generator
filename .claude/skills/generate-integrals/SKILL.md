---
name: generate-integrals
description: Create new, original integration bee problems, put each one through two independent novelty reviews at creation, and save them to the private problem database with full metadata (difficulty, time, techniques, flavor, format, shock factor) and numeric verification. Use when the user asks to write, generate, brainstorm or add integrals / bee problems, e.g. "/generate-integrals 8 college mit live-final 300s D7-9". Not for assembling tests.
---

# Generate integration bee problems

**Framework: question creation.** This workflow ends when reviewed problems are in the database. It has no notion of a test: never take slots, selections or test quotas as input, and never invoke `build-bee-test`, the `test-builder` agent or `ibee.py render`. See `CLAUDE.md` → Two independent frameworks.

Goal: every saved problem is **novel**, prints a **single integral**, has an **elementary answer**, is correct (numerically verified), has passed two independent reviews and a sealed difficulty rating, and is labeled consistently enough that the database can be queried like a catalog.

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
   different reviewers, neither the author. It also needs RATING PASS: a `difficulty_review` from the
   sealed difficulty rater, a fourth session. The harness enforces this: without all three a problem
   cannot reach `verified` and `render` refuses it. Full detail: `integral-construction` → House rules.
5. **The metadata agrees with the rater, or says why not.** When `meta.est_time_sec` falls outside
   the rater's 80% band around its calibrated time (about ×/÷ 2.8: the rater's times are typically
   off by about 2.3×), or `meta.difficulty` is 2 or more from the rater's corrected D, `next` sends
   the problem to `fix`, and tests cannot use it until the metadata changes or
   `meta.calibration_note` explains why it stands. Both corrections live in
   `harness/calibration.json`.
6. **Every problem fits the batch spec, above all its time limit.** `meta.est_time_sec` must be at
   most the batch's `--time-limit` (the round's limit per integral, e.g. 300 s for a 5-minute
   final), and audience, flavor, format and difficulty must match the spec. Code checks this at
   `verify` and `next` (TIME FAIL, SPEC FAIL). Make a too-long problem shorter; never lower its
   estimate to pass. Once rated, the sealed rater's **calibrated** time must fit the limit too: model
   time estimates (yours and the rater's) run short of real solve times, so `next` prints the largest
   raw rater time that still fits (about 145 s for a 300 s limit). Design for problems a strong solver
   finishes in about 2 minutes once the idea is found; for a finals batch the difficulty must come from
   how hidden the idea is, not from steps.

## How the workflow runs
Code owns the order of steps. You start a batch, then loop: run `ibee next <batch>`, do exactly the one step it names, and run it again. Never skip ahead, reorder steps or do two phases at once; `next` derives each problem's state from the database, so it always knows what is left. If a session ends mid-batch, `ibee next` with no argument lists the open batches, and the loop resumes where it stopped.

`ibee X` is short for `.venv/bin/python harness/ibee.py X`. `next` prints full commands.
```bash
ibee batch-start <name> --count N --audience <a> --flavor <f> --format <fmt> --time-limit <sec> \
    --min-diff d --max-diff d [--min-shock s] [--technique id ...] [--notes "..."]
ibee next <name>            # add --json for a machine-readable plan
```

## 0. Agree the spec with the user, then start the batch
The spec is the user's decision, not yours: **there are no defaults.** These are labels and limits on
each problem, not positions in a test.

| field | values | example |
|---|---|---|
| count | 1–50 | 10 |
| audience | high-school, college, open | college |
| style (flavor) | mit, uk, famat, hs-contest, college-generic, kaizo, classic | mit |
| round (format) | written-qualifier, live-early, live-middle, live-final, tiebreaker, practice | live-final |
| time limit per integral | seconds; every problem's `est_time_sec` must be ≤ it | 300 (MIT final: 5 min) |
| difficulty range | 1–10 (`integral-difficulty`) | 7–9 |
| shock, techniques, notes | optional; say "any" if the user has no preference | |

1. Fill in only what the user stated explicitly. A round name alone does not set the time limit
   (MIT finals are 5 min, but other bees differ), so ask for it unless the user gave it.
2. Ask for every missing required field in **one** `AskUserQuestion` call (up to 4 questions; a
   second call if more are missing), offering the usual values from `integral-audience-format` and
   `integral-timing` as options. Never guess a field because it seems obvious.
3. Show the user the complete spec in one line and start the batch only after they confirm or have
   answered every question.

Name the batch with lowercase letters, digits and hyphens (e.g. `mit-final-1210`). Each slot gets up to 3 attempts (`--max-attempts`): a rejected problem reopens its slot for a replacement, and a slot that runs out is reported as exhausted rather than retried forever.

## Phase guides
`next` prints the phase, the ids it covers, the exact action and the commands. The guide for each phase:

### write
Cost matters here: on 2026-12-12 a 10-problem batch spent about 70% of its tokens in this phase, because
it ran inside a long conversation (every call re-read 100–365k tokens) and designed all 10 problems in
one reasoning pass that hit the output cap. So:

1. **Start each batch in a fresh session.** If this conversation already holds other work, tell the
   user to run `/clear` and start the batch again there; the batch file keeps the spec, and `ibee next`
   resumes.
2. **Read only what writing needs**, once per batch:
   - `integral-construction` SKILL.md: house rules, the quality bar, the solution format and the
     `verification:` quick reference. Open `references/verification.md` only for a block shape you
     have not written before.
   - The flavor's file `integral-flavors/references/<flavor>.md`.
   - `.claude/skills/integral-feedback/references/lessons.md`: accumulated user preferences override defaults.
   - For the labels: the scales in `integral-difficulty`, `integral-timing` (step costs, round fit),
     `integral-shock-factor` and the IDs in `integral-techniques`.

   Skip `integral-audience-format` and `integral-flavors/SKILL.md` (the spec already fixed audience,
   round and style) and every other `references/` file unless a specific question comes up.
   If `research/` or skill exemplars changed since the last run, refresh the corpus with `ibee corpus`.
3. **Check the database.** Run `ibee stats` and `ibee query --audience <a> --flavor <f> --min-diff <d-1> --max-diff <d+1>`. Avoid exact matches of existing problems. Prefer techniques that `stats` shows are under-represented unless the user asked for specific ones.
4. **Write one problem at a time**, finishing each before starting the next:
   1. Reserve one id: `ibee new --batch <name>` (it prints a skeleton with `author` and `batch`
      filled in; never pick an id yourself).
   2. **Draft** it, following integral-construction (above all "What makes a good bee problem"):
      pick the key idea and an **elementary** answer, then write the most natural integral that
      carries them; **invent** it rather than perturbing a famous one. Decide quickly: one idea, one
      integrand, one solution. Don't explore many alternatives in your head.
   3. Write the full solution in the readable format (integral-construction → Writing the solution).
      If you can't solve it cleanly within the batch's time limit, it is mis-rated or too long.
   4. **Save** `problems/<id>.yaml`. Fill every field, keep `status: draft`, keep the `author` and
      `batch` lines, and make `meta.inspiration` name the idea family, never a source problem.
   5. Run `ibee verify <id>` and `ibee lint <id>`, and fix any machine failure (answer check,
      TIME, SPEC, NOVELTY, STATEMENT, ELEMENTARY) now, before the next problem.

   Across the batch, vary techniques and answer forms (don't make five π/4 problems).
5. **Let `verify` check the numbers.** Use a scratch script only to build an integrand or find a
   closed form, or to support a `symbolic`/`family`/`expression` block that `verify` cannot evaluate
   directly.

### verify
Run the commands `next` prints (`verify` and `lint`). Review fails at this stage and `status` stays `draft`; that is expected. A `SOLUTION WARN` never blocks, but fix it now: the solution text is not part of the review hash, so rewriting it later is allowed but costs another pass.

### fix
`next` lists each failure. Fix the problem, then run `next` again (it will ask for `verify`):
- answer check FAIL → the answer or the verification block is wrong. Re-derive; never "fix" by editing the answer to match quad without understanding why.
- ERROR → usually sympy syntax, a missing breakpoint, or a singular endpoint; fix the block.
- UNSTABLE → floating point cannot check this problem at its printed size (see `references/verification.md` in `integral-construction`). Rewrite the block as `symbolic` or `family`, with a general-n proof in `solution`. Never shrink the domain or simplify the integrand to get a pass.
- TIME FAIL → `meta.est_time_sec` is over the batch's time limit. Re-time your own solution honestly
  (`integral-timing`). If it really takes that long, make the problem shorter (fewer steps, cleaner
  bounds, one idea instead of two) or reject it and write a new one. Never cut the estimate to pass.
- TIME FAIL from the sealed rater's calibrated time → the problem is too long by the best measure we
  have. A shorter version changes the statement, so it needs a new id (reject this one with the command
  `next` prints, then write the replacement). Never re-run the rating to get a shorter time.
- SPEC FAIL → audience, flavor, format or difficulty is outside the batch spec. Fix the label if it
  was a slip; if the honest label does not fit, redesign the problem.
- STATEMENT FAIL → the statement is a double/multiple or nested integral: redesign it as a single integral (the double integral may only appear in the solution).
- ELEMENTARY FAIL → the answer uses a forbidden constant or function: redesign (change coefficients, bounds or kernel) until it is elementary.
- NOVELTY BLOCK → read the match. If it is a real match, discard the integrand and design a new one.
- NOVELTY WARN → read each listed match; if none is an exact match, add a one-line `novelty_note:`; otherwise redesign.
- review gate → a review block is invalid (usually hand-edited, or not written by `review-run`). Clear the block (`{}`) and let `next` run the sealed review again.
- rating gate with an invalid `difficulty_review` (hand-edited, not from `review-run`, or from a session that also wrote or reviewed the problem) → clear the block (`{}`) and let `next` rate it again.
- rating gate with a disagreement → the sealed rater disputes your metadata; `next` shows both numbers. Read the rater's reasoning in `difficulty_review` (`techniques`, `revision_reason`, and the blind `route` under `runner.blind`) and re-time your own solution with `integral-timing`:
  - If the rater is right (it found a shorter route, or priced steps you skipped), update `meta.est_time_sec` / `meta.difficulty` toward it. For time, use the calibrated figure `next` prints, not the raw `est_time_sec` stored in the block. If the honest time is then over the batch's limit, the problem does not fit the batch: reject it.
  - If your numbers stand (it missed the trick, misread the statement, or failed the blind solve), keep them and write `meta.calibration_note:` with one line saying why.
  - Metadata is not part of the content hash, so neither edit voids a review or the rating. Never edit the `difficulty_review` block itself.
- review-stuck → see review-1, review-2 and rate below.
- `method: manual` only when numeric checking is impossible (say why in `verification.message`). These problems end the batch as `awaiting user`, because only the user can approve them.

If a problem cannot be fixed, reject it with the command `next` prints; `settle` then reopens its slot. Fix statements and answers only before review (metadata fixes are fine at any point). Editing a statement or answer after a review voids that review. `settle` then moves the problem to a new id with no reviews, which costs the slot an attempt.

### review-1, review-2
Run the command `next` prints (`ibee review-run --batch <name> --block novelty_review`, then `--block final_audit` in the next phase). Run it in the background and wait for the completion notice without polling: each session takes about a minute, and up to 3 run at once (`--jobs`). You never review a problem, and you never spawn a reviewer. Code does the rest:
- It starts one fresh headless Claude Code session per problem, sealed in its own scratch directory that holds no answers, reviews or logs. Up to 3 sessions run at once; each still sees only its own problem.
- The session solves the problem blind, and code records that answer.
- Code resumes the same session with the stored answer and solution, and the session gives its verdict.
- Code audits every tool call and writes the review block.

The second review uses an adversarial auditor brief and never sees the first.

Outcomes:
- **VOID**: a tool call reached for the database. The review is not written; `next` asks for it again.
- **Stuck**: after two voided or invalid runs, the problem goes to `fix` so a person can read `problems/review-logs/` before `--retry`.
- **Stopped (exit 2)**: the CLI failed, a session timed out, or the usage limit was hit. Reviews already written stay. Run the same command again later.
- **Not on the login**: if a session authenticated with anything but the Claude Code login, the run refuses to continue.

### rate
Run the command `next` prints (`ibee review-run --batch <name> --block difficulty_review`), in the background, and wait for it. You never rate a problem, and you never spawn a rater. Code starts one fresh sealed session per problem that sees only the statement and audience (never your metadata or solution), solves and rates it blind from the rubric skills, then sees the answer and gives final ratings. It records D, `est_time_sec`, shock, techniques, its route and whether it recognized the source. `next` then either asks for `verify` or, on a disagreement, sends the problem to `fix` (rating gate). VOID, stuck and stopped runs work as in review-1/review-2.

### settle
Run `ibee settle <name>`. Code does the rest:
- It rejects and archives every `duplicate` or `flawed` problem, records the reviewer's reason in the batch file, and reopens the slot.
- It moves a problem that changed after review to a new id.

Do not reject a problem for a low score: the score is recorded and stays with it. Keep `--by` truthful in any `feedback` you write: use `user` only for the user's own words.

### finish
Run `ibee batch-finish <name>`. It indexes the database and prints the report table. The table shows id, statement, difficulty, time, shock, both novelty scores, techniques and answer-check method; it gives no answers or solutions. Relay it to the user, and make sure the report says:
- which slots are exhausted or `awaiting user`;
- which problems were rejected and why;
- any rejection flagged `[cites a source from memory]` or a `flawed` verdict where the reviewer could not confirm the answer, because the user may want to overrule those;
- which answer checks do not evaluate the printed integrand (`family` and `expression` rewrites).

Show answers only if asked.

## Privacy
`problems/` and `tests_out/` are gitignored and must never be committed or pushed. Do not paste problems into external services, including web search during review.
