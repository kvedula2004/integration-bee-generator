# Troubleshooting

Start with the step machine. It reads the current state and says what to do:

```bash
ibee next                 # open batches
ibee next <batch>         # the next step of one batch
ibee test-next <test>     # the next step of one test
ibee next --feedback      # open feedback
ibee bank status          # the state of the bank
```

`ibee X` stands for `.venv/bin/python harness/ibee.py X`.

## A run stopped

| What you see | What to do |
|---|---|
| `stopped: claude -p failed`, often a usage limit | Wait for the limit to reset, then run the same command again. Finished work is kept. |
| `stopped: paused at 90% of the five-hour usage window` | You asked for this with `IBEE_PAUSE_AT`. Run the same command again after the time it names. |
| The Claude Code session was closed | Open a new one and say "continue the batch `<name>`". |
| `the claude CLI was not found on PATH` | Install Claude Code and sign in. |
| `the session authenticated with ..., not the Claude Code login` | Sign in to Claude Code with your account. The harness refuses API keys. |
| `the review session took longer than ... minutes` | Run it again. If it repeats, raise `--timeout-min`. |
| `another review-run is active` | One run at a time. Wait for the other to finish; a lock left by a crash clears itself. |

## A problem failed a check

Claude handles these during a batch. The meaning:

| Message | Meaning | Remedy |
|---|---|---|
| answer check `FAIL` | the stored answer and the computed value differ | derive the answer again; never copy the computed value |
| answer check `UNSTABLE` | the numbers are too large or too small to compute reliably | check it with `method: symbolic` or `family`, plus a general proof |
| `STATEMENT FAIL` | the statement has a double, nested or indirectly defined integral | redesign it as one integral |
| `ELEMENTARY FAIL` | the answer uses a forbidden constant or function | change the problem until the answer is elementary |
| `TIME FAIL` | too long for the round | a shorter version is a new problem; reject this one. Never lower the estimate |
| `SPEC FAIL` | audience, style, round, difficulty or shock is outside the batch's spec | correct the label if it was a slip, otherwise redesign |
| `NOVELTY BLOCK` | it is a known problem | reject it. New numbers do not help |
| `NOVELTY UNCHECKABLE` | the formula could not be read | write it in plain LaTeX |
| `NO-BANK` | the bank is missing, incomplete or from an older engine | `ibee bank status`, then `ibee bank build` |
| rating gate | the rater disagrees with the label | correct the label, or explain it in `meta.calibration_note` |

A rejected problem is archived with the reason, and its slot reopens.

## A review went wrong

| Message | Meaning | What to do |
|---|---|---|
| `VOID` | the session tried to look at the private database | nothing; it runs again in a new session |
| `review-stuck` | two sessions in a row were unusable | read `problems/review-logs/`, then repeat the command with `--retry` |
| `stopped` after two missed decoys | the reviewers overlooked two planted copies, so their other reviews cannot be trusted | your decision: continue with `--retry`, or end the batch |
| "cites a source from memory" | the source is not in the bank, so code cannot confirm it | you may overrule the rejection |

## A batch does not fill

| Message | What to do |
|---|---|
| a slot is *exhausted* | follow [When a batch runs short](creating-problems.md#when-a-batch-runs-short) before finishing the batch |
| `out-of-ideas` | choose: another round of ideas, or fewer problems |
| the judge refuses to start | set up or repeat the taste pairs; `ibee taste status` says what is missing |
| many ideas dropped for the same reason | read `problems/ideas/<batch>.yaml`. If the engine is wrong, fix it, add a test and run `ibee recheck --batch <batch>` |

## A test does not build

| Message | What to do |
|---|---|
| `the test needs format` | add the round to the test file, for example `format: live-final` |
| `a live test needs time_limit_sec` | add the limit per integral, in seconds |
| `clock_sec ... must be a number of seconds up to time_limit_sec` | the clock on the slides cannot be longer than the ceiling for a problem |
| `groups must be a whole number from 2 up`, or the same for `matches` | choose a number that divides the main problems evenly |
| `set groups or matches, not both` | keep `matches` for a bracket round, `groups` otherwise |
| a problem is not ready | replace it in the test file |
| `last compared with an older known-problem bank` | run `ibee check --all` |
| the set is not original enough | swap in problems with higher scores, or [waive the average](creating-problems.md#how-original-is-original-enough) for this test |
| no PDF | check that `latexmk` works; the error names the first LaTeX problem |
| `test-next` asks for a render again | the test file or one of its problems changed since the last PDF |

## A hook refused something

| Refusal | Reason |
|---|---|
| adding or committing a private folder | the repository is public |
| editing a review or a rating | only sealed sessions write them. Clearing the block to `{}` makes the review run again |
| setting a status by hand | `verify`, `feedback` and `render --mark-used` set it |
| `render --force` | it would skip the checks |

The hooks are a second layer. With hooks switched off, the harness still enforces the checks on problems and tests, and `.gitignore` still leaves the private folders out.

## Setup

| Problem | What to do |
|---|---|
| `No module named pyarrow` during `bank import` | `.venv/bin/pip install -r requirements-bank.txt` |
| `test_calib_fit` fails, or `calib` cannot start | `.venv/bin/pip install -r requirements-calib.txt` |
| papers marked "by hand" in `bank status` | optional; see [Add papers](known-problem-bank.md#add-papers) |
