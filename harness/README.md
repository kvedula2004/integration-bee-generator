# Harness

The code behind the workflows. To make problems or tests, start with the [main README](../README.md); this page is for looking up a command or changing the code.

`ibee X` stands for `.venv/bin/python harness/ibee.py X`, run from the project folder. `ibee X --help` lists every option.

## Files

| File | Job |
|---|---|
| `ibee.py` | the main program: database, checks, reviews, step machines, PDFs |
| `creativity.py`, `creativity/seeds.yaml` | ideas, judge, writers, taste, and the cards inventors draw |
| `bank.py`, `bank_sources.yaml`, `bank_lock.yaml` | the [known-problem bank](../docs/known-problem-bank.md), its sources and checksums |
| `dedupe.py`, `texmath.py` | the matching engine, and the LaTeX reader it uses |
| `novelty.py` | the elementary-answer check, and finding integrals in notes |
| `calib.py`, `calib_fit.py`, `calibration.json` | [calibration](../docs/calibration.md): data, statistics, and the fitted result |
| `briefs/` | instructions for the sealed sessions. `common.md` goes to the reviewers with `reviewer.md`, `auditor.md` or `late.md`; `creative.md` goes with `inventor.md`, `judge.md` or `writer.md`; `rater.md` stands alone |
| `templates/` | LaTeX for the three kinds of PDF |
| `hooks/guard.py` | refuses private files in git, edited reviews and forced renders |
| `hooks/coach.py` | shows Claude the bank's state, idea cards and the closest known problems |
| `dev/` | `leakscan.py` looks for private problems and ideas in unpushed work, `quick_exam.py` is a fast version of the bank exam, `hand_downloads.py` lists the papers a person must download |
| `tests/` | the test suite |

## Commands

### Creating problems

| Command | Job |
|---|---|
| `ibee batch-start <name>` | start a batch with its spec |
| `ibee next` | list open batches; with a batch name, print its next step; with `--feedback`, print open feedback |
| `ibee ideate --batch <name>` | sealed inventors hand in ideas, one inventor per open slot; `--sessions N` runs a small round |
| `ibee recheck --batch <name>` | check all unjudged ideas again, after a fix to the engine |
| `ibee judge --batch <name>` | the sealed judge scores the ideas |
| `ibee write-run --batch <name>` | sealed writers finish the chosen ideas |
| `ibee verify <id>` | run every check on a problem; it becomes `verified` once the rating and reviews are in |
| `ibee check <id>` | the same without computing the answer again |
| `ibee review-run --batch <name> --block <block>` | sealed rating or review. The blocks are `difficulty_review`, `novelty_review`, `final_audit` and `late_ruling` |
| `ibee settle <name>` | archive rejected problems and reopen their slots |
| `ibee adopt <id> --batch <name>` | bring back a problem that was only too long for its round |
| `ibee supersede <id>` | give a problem that changed after its reviews a new id |
| `ibee batch-finish <name>` | print the report and close the batch |
| `ibee new` | the next free id and a template; with `--batch`, reserve it (batches written by hand) |
| `ibee atlas` | what real papers overuse, and rare combinations |
| `ibee taste <action>` | the owner's picks that the judge is tested against: `make`, `record`, `test`, `accept`, `status` |
| `ibee feedback <id>` | save a reaction or a result |
| `ibee feedback-import <test>` | save a filled-in rating sheet |
| `ibee archive` | move rejected problems out of the database |
| `ibee index` | rebuild the overview files in `problems/` |
| `ibee lint` | check the format of problem files |
| `ibee review-packet <id>` | print exactly what a reviewer is sent |
| `ibee review-stats` | how the reviews went: agreement, voided runs, scores |
| `ibee stamp-legacy` | used once, for reviews from before 2026-12-10 |

### Building tests

| Command | Job |
|---|---|
| `ibee query` | find problems by difficulty, style, technique, time and status |
| `ibee stats` | what the database holds |
| `ibee test-next <test>` | the next step of a test |
| `ibee test-stats <test>` | time, originality and techniques of a test |
| `ibee render <test>` | build the PDF; with `--mark-used`, also mark the main problems as used, and with `--with-backups` the backups too |

### Known-problem bank

| Command | Job |
|---|---|
| `ibee bank fetch` | download the papers |
| `ibee bank read` | sealed sessions transcribe them |
| `ibee bank recheck` | check the saved transcriptions again, without a new session |
| `ibee bank accept <id>` | settle a problem that two readings transcribed differently |
| `ibee bank import` | scan the open collections and the notes |
| `ibee bank build` | write the search index |
| `ibee bank exam` | measure how many disguised copies are recognized |
| `ibee bank find` | search by formula, value or words |
| `ibee bank status` | what is there and what is missing |

The commands of `calib.py` are in [Calibration](../docs/calibration.md#refit-it).

## Files in the database

| File | Contents |
|---|---|
| `problems/ib-0001.yaml` | one problem: statement, answer, solution, `verification` (how to check the answer), `meta` (labels), the rating, both reviews and all feedback |
| `problems/batches/<name>.yaml` | a batch: its spec, which ids filled each slot, rejections and their reasons |
| `problems/ideas/<batch>.yaml` | every idea, kept or dropped, with the reason |
| `problems/tests/<name>.yaml` | a [test](../docs/building-tests.md#the-test-file) |
| `problems/review-logs/` | what each sealed session did |
| `problems_archive/` | rejected and replaced problems; new ones are still compared with them |

A problem's `status` is one of:

| Status | Meaning | Set by |
|---|---|---|
| `draft` | not finished | the writer |
| `verified` | passed everything | `ibee verify` |
| `approved` | verified, and the owner likes it | `ibee feedback --status approved` |
| `used` | shown in a real test | `ibee render --mark-used` |
| `rejected` | not to be used | `ibee settle` or `ibee feedback --status rejected` |

Ratings and reviews carry a fingerprint of the statement and answer. Changing either one cancels them, and the problem needs a new id.

## Settings

Environment variables move the private folders, replace a program or pause long runs. The tests use them to stay away from the real database.

| Variable | Default |
|---|---|
| `IBEE_DB`, `IBEE_ARCHIVE`, `IBEE_OUT` | `problems/`, `problems_archive/`, `tests_out/` |
| `IBEE_BANK`, `IBEE_BANK_SOURCES`, `IBEE_BANK_LOCK` | `bank/`, `harness/bank_sources.yaml`, `harness/bank_lock.yaml` |
| `IBEE_CALIB`, `IBEE_CALIBRATION` | `calibration/`, `harness/calibration.json` |
| `IBEE_SANDBOX` | a folder for sealed sessions in the system's temporary directory |
| `IBEE_CLAUDE` | `claude` |
| `IBEE_PAUSE_AT` | not set. A percentage, such as `90`: no new sealed session starts once a usage window is that full; the message names the reset time |

## Run the tests

The files are independent, so run them side by side. This takes about 100 seconds on 8 cores, or 5 minutes one after another:

```bash
.venv/bin/pip install -r requirements-calib.txt      # once; test_calib_fit needs it
for f in harness/tests/test_*.py; do
  .venv/bin/python -m unittest discover -s harness/tests -p "$(basename "$f")" >/dev/null 2>&1 \
    && echo "ok      $f" || echo "FAILED  $f" &
done; wait
```

They use temporary folders and a stand-in for Claude, so they cost nothing and never touch your problems.

## Change the code

1. Work on a branch and open a pull request.
2. Add a test for every fault you fix.
3. Update the page that describes what you changed. `test_docs.py` fails when a page names a command, option or file that does not exist, or when a command is missing from this page.
4. After a change to the matching engine, run `ibee bank exam` with several seeds. If an analysis now stores something else, raise `ENGINE` in `dedupe.py` and run `ibee bank build`.
5. After an edit to a skill the rater reads, see [Calibration](../docs/calibration.md#when-you-edit-a-rubric-skill).
6. Commit, then run `.venv/bin/python harness/dev/leakscan.py` in the folder that holds `problems/`. It compares everything not yet on GitHub with your private problems and ideas; add the branch name when the work is in another worktree.
