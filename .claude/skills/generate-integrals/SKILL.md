---
name: generate-integrals
description: Create new, original integration bee problems. Sealed sessions invent ideas from seed cards, a judge picks, writers finish them, and each problem is compared with a private bank of about 90,000 known integrals, rated, and reviewed twice. Results are saved to the private problem database with full metadata (difficulty, time, techniques, flavor, format, shock factor) and numeric verification. Use when the user asks to write, generate, brainstorm or add integrals / bee problems, e.g. "/generate-integrals 8 college mit live-final 300s D7-9". Not for assembling tests.
---

# Generate integration bee problems

**Framework: question creation.** This workflow ends when reviewed problems are in the database. It has no notion of a test: never take slots, selections or test quotas as input, and never invoke `build-bee-test`, the `test-builder` agent or `ibee.py render`. See `CLAUDE.md` → Two independent frameworks.

Goal: every saved problem is **novel**, prints a **single integral**, has an **elementary answer**, is correct (numerically verified), has passed two independent reviews and a sealed difficulty rating, and is labeled consistently enough that the database can be queried like a catalog.

## Non-negotiable house rules
1. **Elementary answers only** — rationals, π, e, radicals, φ, exp/log/trig/inverse-trig/hyperbolic values.
   Never G, γ, ζ(3)/odd ζ, Γ(p/q), Li, erf, Si/Ci/Ei, W, elliptic, or unevaluated sums. This holds for
   every flavor (uk/kaizo included): hard problems get hard *routes*, not exotic constants.
2. **Never a known problem, in any disguise.** Not a copy, not other numbers, not a substitution, reflection, inversion or
   integration by parts of a problem in the bank, `research/`, the skills or the database. In finals, sharing the whole solution
   path with a known problem is also enough to reject. In other rounds, a familiar trick in a new integrand is allowed.
3. **Single-integral statements only.** Never print a double, triple or multiple integral (∬, ∭,
   ∫⋯∫, dx dy, dA, a region of the plane), an integral nested inside another's integrand, or an
   integrand defined through another integral. One integral under a lim, Σ or ⌊·⌋, separate integrals
   added or divided, and an integral as a bound are fine. Feynman, Frullani and Fubini swaps are fine
   as solution routes. Full rule: `integral-construction` → House rules.
4. A problem counts as done only when `ibee.py verify` reports NUMERIC PASS + STATEMENT PASS + ELEMENTARY PASS +
   NOVELTY PASS (or ADJUDICATE, which the reviewers settle) + RATING PASS + REVIEW PASS. Nobody can explain a match away. REVIEW PASS requires
   `novelty_review` and `final_audit`, each with verdict `novel` and a `novelty_score` that meets the round's bar, from two
   different reviewers, neither the author. It also needs RATING PASS: a `difficulty_review` from the
   sealed difficulty rater, another session. The harness enforces this: without all three a problem
   cannot reach `verified` and `render` refuses it. Full detail: `integral-construction` → House rules.
5. **The metadata agrees with the rater, or says why not.** When `meta.est_time_sec` falls outside
   the rater's 80% band around its calibrated time (about ×/÷ 2.8: the rater's times are typically
   off by about 2.3×), or `meta.difficulty` is 2 or more from the rater's corrected D, `next` sends
   the problem to `fix`, and tests cannot use it until the metadata changes or
   `meta.calibration_note` explains why it stands. Both corrections live in
   `harness/calibration.json`.
6. **Every problem fits the batch spec, above all its time limit.** `meta.est_time_sec` must be at
   most the batch's `--time-limit` (the round's limit per integral, e.g. 300 s for a 5-minute
   final), and audience, flavor, format, difficulty and shock must match the spec. Code checks this at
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
    --min-diff d --max-diff d [--min-shock s] [--indefinite min max] [--technique id ...] [--notes "..."]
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
| mix | optional: how many are indefinite integrals, as a least and a most (`--indefinite`); code tells the inventors and holds the picker to it | 2 4 |

1. Fill in only what the user stated explicitly. A round name alone does not set the time limit
   (MIT finals are 5 min, but other bees differ), so ask for it unless the user gave it.
2. Ask for every missing required field in **one** `AskUserQuestion` call (up to 4 questions; a
   second call if more are missing), offering the usual values from `integral-audience-format` and
   `integral-timing` as options. Never guess a field because it seems obvious.
3. Show the user the complete spec in one line and start the batch only after they confirm or have
   answered every question.

Name the batch with lowercase letters, digits and hyphens (e.g. `mit-final-1210`). Each slot gets up to 3 attempts (`--max-attempts`): a rejected problem reopens its slot for a replacement, and a slot that runs out is exhausted (see When a batch runs short).

## Phase guides
`next` prints the phase, the ids it covers, the exact action and the commands. The guide for each phase:

The first three phases are the research and creativity division. You run them; you never do their work. You do not suggest ideas,
pick winners, write a problem or edit one that a sealed writer wrote so that it becomes a different problem. The reason: a session
that has read thousands of integrals in this conversation invents the same ones again.

### ideate
Run `ibee ideate --batch <name>` in the background. Each sealed inventor gets its own hand of cards from
`harness/creativity/seeds.yaml` (where the idea comes from, an object, a constraint, a surprise), a rare mechanism-setting pair from
`ibee atlas`, and the list of what real papers overuse. No card repeats within a batch. Code checks every idea at once: the answer, the house
rules, the time, and the matching engine. Dropped ideas are kept in `problems/ideas/<name>.yaml` with the reason.
Inventors, judge and writers see real MIT problems with the sealed rater's times, because its clock runs about twice as slow as an inventor's
guess. So inventors do not guess: they price every step with the rater's own table, and code takes the sum. From the second round on they also
see how the rater timed and graded this batch's problems. Code aims the inventors at the difficulties where at least a third of the real problems fit the
clock; harder ideas are still accepted. If a round's ratings come back too long, the picker passes over that round's other long ideas.
When the limit is short for the difficulty, start with a small round (`--sessions 6`), and write and rate it before you spend a full one. A small
round counts as one of the five.
Look at the reasons after the first round. If the engine itself is at fault, fix it with a test, then run `ibee recheck --batch <name>`,
which checks every unjudged idea again by the same rules. Never bring back a single idea by hand.

### judge
Run `ibee judge --batch <name>`. One sealed judge scores the anonymous ideas on originality, naturalness, aha and fit. It is shown what the
user finds creative, so it refuses to run until the user has judged the taste pairs (`ibee taste make`, ask the user, `ibee taste record`,
`ibee taste test`). Never fill in the user's picks. Code picks the winners and keeps their mechanisms and settings varied.

### write
Run `ibee write-run --batch <name>`. Each winner is written up in its own fresh sealed session. Code runs the machine checks and gives the
writer up to two repair turns; what still fails is dropped, and the next idea takes its place.

A batch started with `--writer hand` (only when the user asks to write a problem with you) skips these three phases: reserve an id with
`ibee new --batch <name>`, read `integral-construction` and `integral-feedback/references/lessons.md`, and save the file yourself.

### out-of-ideas
Five rounds of ideas did not give enough original problems. Tell the user how many slots are open and why ideas were dropped, and let them
choose: another round (`ibee ideate --batch <name> --more`) or fewer problems (`ibee batch-finish <name>`). Never lower the bar.
First reuse set-aside problems (When a batch runs short, step 1).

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
- SPEC FAIL → audience, flavor, format, difficulty or shock is outside the batch spec. Fix the label if it
  was a slip; if the honest label does not fit, redesign the problem.
- STATEMENT FAIL → the statement is a double/multiple or nested integral: redesign it as a single integral (the double integral may only appear in the solution).
- ELEMENTARY FAIL → the answer uses a forbidden constant or function: redesign (change coefficients, bounds or kernel) until it is elementary.
- NOVELTY BLOCK → it is a known problem. Reject it (the command is in the plan) and let the slot reopen. Do not change numbers to get past it.
- NO-BANK → the known-problem bank is missing or not indexed: `ibee bank status`, then `ibee bank build`.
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
- **Paused (exit 2)**: with `IBEE_PAUSE_AT=90` set, no new session starts once a usage window is 90% full. The message names the reset time.
- **Not on the login**: if a session authenticated with anything but the Claude Code login, the run refuses to continue.

### rate
Rating comes before the reviews, so that a problem too long for its round never costs two reviews.

Run the command `next` prints (`ibee review-run --batch <name> --block difficulty_review`), in the background, and wait for it. You never rate a problem, and you never spawn a rater. Code starts one fresh sealed session per problem that sees only the statement and audience (never your metadata or solution), solves and rates it blind from the rubric skills, then sees the answer and gives final ratings. It records D, `est_time_sec`, shock, techniques, its route and whether it recognized the source. `next` then either asks for `verify` or, on a disagreement, sends the problem to `fix` (rating gate). VOID, stuck and stopped runs work as in review-1/review-2.

### Rulings, decoys and bars
- **Rulings:** each reviewer gets the closest known problems and must rule on every one: same, disguised, same path or different. Code rejects a
  review that skips one or that never searched. `late-ruling` asks for the same on matches that a grown bank found later.
- **Decoys:** a known problem in disguise is hidden among the reviews of a batch of three or more. A miss throws that round of reviews away. A second miss
  stops the batch (`stopped`): tell the user, and wait.
- **Bars:** finals need both scores ≥ 3 for each problem and a mean ≥ 3.5. Other rounds need ≥ 2, a mean ≥ 2.75 and at most a third at 2. `practice` has no bar.
  A review is never run again to get a better score.
- **Waiver:** only the user can drop the mean, for one named batch: `mean_waiver: "user, <date>: <their decision>"` under `spec` in the batch file.
  Never add it without their word. The bar on each problem has no waiver.

### settle, raise
Run `ibee settle <name>`. Code does the rest:
- It archives every problem that is a known one, flawed or below the bar, records the reviewer's reason, and reopens the slot.
- It moves a problem that changed after review to a new id.
- In `raise`, every problem is sound but the batch as a whole is not original enough. The least original ones stay in the database, and
  their slots reopen for better ideas.

A problem set aside only because the rater found it too long for this round is not lost: `ibee adopt <id> --batch <other>` brings it into a
batch whose limit it fits, under a new id. It keeps its rating and still needs both reviews. Reviewed problems cannot come back.

Keep `--by` truthful in any `feedback` you write: use `user` only for the user's own words.

### When a batch runs short
`next` goes on to `finish` even when slots are exhausted, and a finished batch takes no more problems. So if any slot is exhausted, do this first
(the user's procedure, 2026-12-24):
1. **Reuse.** Look in `problems_archive/` for problems set aside only because the rater found them too long for another round, and bring back those
   that fit: `ibee adopt <id> --batch <name>`. Code refuses the others.
2. **Try once more.** Give each slot that is still empty one new attempt through `ibee next`.
3. **Ask.** If slots are still empty, stop and let the user choose: fewer problems, more attempts, or a waiver of the mean.

To reopen exhausted slots, raise `max_attempts` in `problems/batches/<name>.yaml`: by one for step 1, by one more for step 2, and never further without
the user. An adopted problem uses an attempt like any other. Say in the report which attempts you added.

### finish
If a slot is exhausted, follow When a batch runs short first. Then run `ibee batch-finish <name>`. It indexes the database and prints the report table. The table shows id, statement, difficulty, time, shock, both novelty scores, techniques and answer-check method; it gives no answers or solutions. Relay it to the user, and make sure the report says:
- which slots are exhausted or `awaiting user`;
- which problems were rejected and why;
- any rejection flagged `[cites a source from memory]` or a `flawed` verdict where the reviewer could not confirm the answer, because the user may want to overrule those;
- which answer checks do not evaluate the printed integrand (`family` and `expression` rewrites).

Show answers only if asked.

## Privacy
`problems/` and `tests_out/` are gitignored and must never be committed or pushed. Do not paste problems into external services, including web search during review.
