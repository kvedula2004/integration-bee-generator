---
name: integral-feedback
description: Record and act on feedback about integration bee problems — ratings, perceived difficulty/time/shock, "too easy", "ugly answer", "love this" — storing it on the problem in the database, recalibrating metadata, revising or rejecting problems, and distilling durable generation lessons. Use whenever the user reacts to or reviews generated problems or reports how a test went.
---

# Feedback loop

Part of the **question-creation framework**. Feedback changes problems and how they are written. It never edits a saved test: if a test's problem is rejected, rebuilding that test is a separate `build-bee-test` run.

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
- **Recalibrate**: if perceived difficulty/time/shock differs from `meta` by ≥ 2 (difficulty), ≥ 50% (time) or ≥ 1 (shock), update `meta` in the YAML and note `recalibrated from X` in the feedback comment.
- **Revise**: metadata-only fixes stay on the problem, with a feedback entry `--by claude --comment "revised: ..."`. A change to the statement or answer voids both reviews (each review stores a content hash, so `verify` demotes the problem), so create a new id, send it through `generate-integrals` from step 4, and reject the old one so history stays honest.
- **Reject**: `--status rejected` with the reason, then `ibee.py archive` to move rejected problems out of the database into `problems_archive/` (gitignored). Never delete problem files: the archive keeps history and the novelty check compares new problems against it so rejected ideas are not regenerated.

## 3. Distill lessons
When feedback reveals a *pattern* (not a one-off), add a bullet to `references/lessons.md` — e.g. "User finds pure partial-fraction slogs boring; cap at difficulty 3 and only in written qualifiers." Lessons must be generic (no problem statements or answers — that file is committed to git, the problems are private). `generate-integrals` reads this file before drafting.

## 4. Calibration review (on request, or every ~25 new feedback entries)
```bash
.venv/bin/python harness/ibee.py query --json > /tmp/q.json   # or read problems/index.json
```
Compare `meta.difficulty` vs feedback `difficulty`, and `est_time_sec` vs `time_sec`, grouped by technique and flavor. Report systematic bias (e.g. "Feynman problems rated 1.5 too easy on average") and update the relevant rubric skill (`integral-difficulty`, `integral-timing`, `integral-shock-factor`) or lessons.md accordingly.
