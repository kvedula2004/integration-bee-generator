---
name: build-bee-test
description: Assemble an integration bee test or live-round set from problems already in the database, save it as problems/tests/<name>.yaml, and render it to a LaTeX/PDF with answers and solutions at the end. Use when the user asks for a qualifier, test, round, bracket set, mock bee, or a PDF of problems. Never creates or reviews problems.
---

# Build an integration bee test

**Framework: test generation.** This workflow only reads the database. It never writes, edits, reviews or re-scores a problem, and never invokes `generate-integrals`, `ibee.py review-run` or `ibee.py verify`/`check`. Treat each problem's status, metadata and stored `novelty_score` as settled. See `CLAUDE.md` → Two independent frameworks.

For a request to run in its own context, use the `test-builder` agent.

## How the workflow runs
Code owns the order of steps. Pick a test name (lowercase, hyphens), then loop: run `ibee test-next <name>`, do the one step it names, and run it again until it says `complete` or the step needs the user. `ibee X` is short for `.venv/bin/python harness/ibee.py X`. `test-next` only reads; it never changes a problem or a test.

The phases are: `spec` (write the test file), `select` (fix the problem list), `render`, `inspect` (check the PDF and report), and `complete`.

## spec
Decide (from the request; defaults from `integral-audience-format` and `integral-timing`, except the
time limit, which you ask the user for unless they stated it):
- **time limit per integral** (live rounds, required): the round's limit in seconds, stored as
  `time_limit_sec`. Every main and backup problem needs `est_time_sec` ≤ it, and so does the sealed
  rater's calibrated time; `test-next`, `test-stats` and `render` refuse anything over it. Select with `query --max-time <limit>`.
- **audience** and **flavor**
- **style**: `written` (numbered list), `live` (one integral per projected page) or `calibration` (a blind rating sheet)
- **format** (required): the round the test is for, e.g. `written-qualifier` or `live-final`. It decides the novelty bar.
- **size and time budget**, e.g. MIT-style qualifier 20 problems / 20 min; FAMAT qualifier 20 / 30 min; UK qualifier 30 / 2 h; live rounds: N integrals at a per-integral limit
- **difficulty curve**: written tests ramp easy→hard with a couple of hard ones scattered; live brackets escalate by round; keep 1–3 spares per live round for ties/disputes
- **technique coverage**: no technique as primary on more than ~20% of problems; mix answer forms; shock per the blueprint's quota (without a blueprint, at most 1–2 high-shock problems except in finals/showcase sets)
- **variety**: no two problems share both idea family and integrand family
- **novelty**: enforced by code from the test's `format`: `live-final` ≥ 3 each and a mean ≥ 3.5; other rounds ≥ 2 each, a mean ≥ 2.75 and at most a third at 2;
  `practice` none. The mean counts the main problems; every problem, spares included, needs the minimum. Only the user can waive the mean, for one named test:
  `mean_waiver: "user, <date>: <their decision>"` in the test file. Never add it without their word.

Then select:
```bash
.venv/bin/python harness/ibee.py query --audience college --flavor mit --min-diff 3 --max-diff 6 --max-time 300 --status verified --status approved --unused
```
Only `verified` and `approved` problems are eligible, and `query` shows each one's novelty score as `n1`–`n5`. Prefer `approved` > `verified`, and prefer higher scores when two problems fit a slot equally well. If the database cannot meet the novelty bar, report it and stop: `render` refuses the test. Check the total time against the blueprint's budget. Without a blueprint, a written qualifier holds about 1.25–1.7 × its allotted time, so that few contestants finish (the user's choice, 2026-12-24). Use the sealed rater's total from `test-stats`: the problems' own estimates run short.

If the database cannot fill the test, stop. Say how many slots are missing and what each needs (audience, flavor, format, difficulty, technique, and the time limit). Never relax the time limit to fill a slot. Creating problems is a separate request for the user to make. Do not pad with drafts or weaken the spec without saying so.

Save `problems/tests/<name>.yaml`:
```yaml
title: Spring Integration Bee — Qualifying Test
subtitle: 20 problems, 20 minutes
style: written            # written | live | calibration: what `render <name>` produces
format: written-qualifier # the round (required): decides how original the problems must be
time_limit_sec: 180       # per integral; required for live, optional for written; every problem's est_time_sec <= it
audience: college
flavor: mit
problems: [ib-0012, ib-0003, ...]   # in presentation order
spares: [ib-0040]                    # live rounds only: tiebreak/replacement (rendered as backup slides)
clock_sec: 120                       # live, optional: a shorter clock on the slides; time_limit_sec stays the ceiling. Only the user decides this
groups: 4                            # live, optional: equal groups of the main problems, each opened by a divider slide
matches: 4                           # live, optional, instead of groups: a bracket round; every match is numbered from Problem 1
notes: difficulty ramp 2→8; 2 shock problems (#9, #17)
```

## select
`test-next` lists every listed problem that is missing, listed twice or not ready, with the reason. Replace each one in the test file with a ready problem; never repair a problem here. Spares are checked too.

## render
Run `ibee test-stats <name>` and compare its figures with the budget, the novelty bar and any blueprint quotas. Then run `ibee render <name>`. Each style puts the answers and solutions at the end:
- `written` → the problems, then the key.
- `live` → a projector deck, one integral per page. The spares come after the main problems, behind a "Backup problems" divider, as Backup 1, 2, …, and are keyed in their own section.
- `calibration` → the problems, a blind rating sheet, then the key with labels. It also writes `tests_out/<name>/<name>-feedback.yaml` for the user to fill in.

Written and calibration renders leave the spares out. Options: `--no-solutions` (answers only), `--no-meta` (hide metadata in the key). Never pass `--force`.

Output goes to `tests_out/<name>/`, which is gitignored. A render records what it was built from, so `test-next` asks for a new render after any change to the test file or its problems.

## inspect
`render` reads LaTeX's log for formulas that run off the page and names their slide or key entry (`tests_out/<name>/<name>.layout.json`); `test-next` says which pages to view. View only those (`pdftoppm -r 60 -f N -l N -png`) and put each overflow in the report. Then report to the user:
- the path to the PDF;
- the problem list with difficulty, time, shock and novelty, without answers;
- any formula that runs off the page, by problem;
- the `test-stats` figures against the budget, the novelty bar and any blueprint quotas, with every shortfall stated plainly.

Then ask whether the test will actually be used. Only after the user confirms, run `ibee render <name> --mark-used`; it marks the main problems only. Ask about the backups in the same question, and add `--with-backups` if the user wants them marked too. A single backup that was shown is the user's to report as feedback; this workflow records nothing else on a problem. Marking used does not make the PDF stale.
