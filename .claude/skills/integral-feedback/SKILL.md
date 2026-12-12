---
name: integral-feedback
description: Record and act on feedback about integration bee problems — ratings, perceived difficulty/time/shock, "too easy", "ugly answer", "love this" — storing it on the problem in the database, recalibrating metadata, revising or rejecting problems, and distilling durable generation lessons. Use whenever the user reacts to or reviews generated problems or reports how a test went.
---

# Feedback loop

Part of the **question-creation framework**. Feedback changes problems and how they are written. It never edits a saved test: if a test's problem is rejected, rebuilding that test is a separate `build-bee-test` run.

## 0. Ask the harness what is pending
```bash
.venv/bin/python harness/ibee.py next --feedback
```
It lists, in order, every open item, and the item disappears once the work is recorded:
- `[import]`: filled rating sheets not yet imported.
- `[archive]`: rejected problems still in the database.
- `[revise]`: problems whose statement or answer changed after review.
- `[recalibrate]`: problems whose latest feedback differs from `meta` by the thresholds in step 2.
- `[calibrate]`: a calibration review is due (step 4).

Run it at the start and again after each step, until it says `nothing to do`. New feedback from the user always starts at step 1.

## 1. Record every piece of feedback on the problem
```bash
.venv/bin/python harness/ibee.py feedback ib-0007 --rating 2 --difficulty 7 --time-sec 240 \
    --comment "algebra slog, not insightful" [--shock 1] [--status rejected|approved] [--by <who>]
```
`rating` = overall quality 1–5. `difficulty`/`shock`/`time-sec` = perceived/observed values (from the user or from a real contest run). Record even casual reactions ("nice", "too easy") — map them to fields as best you can and keep the user's words in `--comment`.

**Bulk (calibration tests):** the user fills in `tests_out/<test>/<test>-feedback.yaml` (written by
`render --style calibration`) and you run:
```bash
.venv/bin/python harness/ibee.py feedback-import <test>     # test name, file name, or path
```
It prints label→observed deltas per problem; then do steps 2–4 for the whole set.

## 2. Act on it
- **Approve**: user likes it → `--status approved`. Only a verified problem can be approved (a problem whose answer is checked manually needs `--by user`). `feedback` never sets `verified` or `used`: those come only from `verify` and `render --mark-used`.
- **Recalibrate**: if perceived difficulty/time/shock differs from `meta` by ≥ 2 (difficulty), ≥ 50% (time) or ≥ 1 (shock), update `meta` in the YAML and record `feedback <id> --by claude --comment "recalibrated: X -> Y"`. If the difference is noise (e.g. one outlier rating), keep `meta` and record `--comment "kept: <why>"`. Either entry closes the `[recalibrate]` item. If the new metadata now disagrees with the sealed rater's `difficulty_review` (time outside the rater's 80% band, or D 2 or more from its corrected D), add `meta.calibration_note` citing the feedback: what people observed outranks the rater's estimate.
- **Revise**: metadata-only fixes stay on the problem, with a feedback entry `--by claude --comment "revised: ..."`. A change to the statement or answer voids both reviews, because each review stores a content hash. After editing, run `ibee.py supersede <id>`. It moves the edited problem to a new id with no reviews and archives the old id as superseded, so history stays honest and the novelty check does not match the new id against its own old version. Then drive the new id through `ibee.py next <batch>` (the batch `supersede` names, following `generate-integrals`) until it is verified again.
- **Reject**: `--status rejected` with the reason, then `ibee.py archive` to move rejected problems out of the database into `problems_archive/` (gitignored). Never delete problem files: the archive keeps history and the novelty check compares new problems against it so rejected ideas are not regenerated.

## 3. Distill lessons
When feedback reveals a *pattern* (not a one-off), add a bullet to `references/lessons.md` — e.g. "User finds pure partial-fraction slogs boring; cap at difficulty 3 and only in written qualifiers." Lessons must be generic (no problem statements or answers — that file is committed to git, the problems are private). `generate-integrals` reads this file before drafting.

## 4. Calibration review (on request, or when `next --feedback` lists `[calibrate]`, every 25 new feedback entries)
```bash
.venv/bin/python harness/ibee.py query --json > /tmp/q.json   # or read problems/index.json
```
Compare `meta.difficulty` vs feedback `difficulty`, and `est_time_sec` vs `time_sec`, grouped by technique and flavor. Report systematic bias (e.g. "Feynman problems rated 1.5 too easy on average") and update the relevant rubric skill (`integral-difficulty`, `integral-timing`, `integral-shock-factor`) or lessons.md accordingly. Then record that the review ran: `ibee.py next --feedback --calibrated`.
