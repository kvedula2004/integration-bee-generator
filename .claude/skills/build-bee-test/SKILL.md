---
name: build-bee-test
description: Assemble an integration bee test or live-round set from problems already in the database, save it as problems/tests/<name>.yaml, and render it to a LaTeX/PDF with answers and solutions at the end. Use when the user asks for a qualifier, test, round, bracket set, mock bee, or a PDF of problems. Never creates or reviews problems.
---

# Build an integration bee test

**Framework: test generation.** This workflow only reads the database. It never writes, edits, reviews or re-scores a problem, and never invokes `generate-integrals`, the `novelty-reviewer` agent or `ibee.py verify`/`check`. Treat each problem's status, metadata and stored `novelty_score` as settled. See `CLAUDE.md` → Two independent frameworks.

For a request to run in its own context, use the `test-builder` agent.

## 1. Spec the test
Decide (from the request; defaults from `integral-audience-format` and `integral-timing`):
- **audience** and **flavor**
- **format**: `written` (qualifier, numbered list) or `live` (one integral per projected page)
- **size and time budget**, e.g. MIT-style qualifier 20 problems / 20 min; FAMAT qualifier 20 / 30 min; UK qualifier 30 / 2 h; live rounds: N integrals at a per-integral limit
- **difficulty curve**: written tests ramp easy→hard with a couple of hard ones scattered; live brackets escalate by round; keep 1–3 spares per live round for ties/disputes
- **technique coverage**: no technique as primary on more than ~20% of problems; mix answer forms; shock per the blueprint's quota (without a blueprint, at most 1–2 high-shock problems except in finals/showcase sets)
- **variety**: no two problems share both idea family and integrand family
- **novelty**: mean `final_audit.novelty_score` targets ≥ 3.5

## 2. Select
```bash
.venv/bin/python harness/ibee.py query --audience college --flavor mit --min-diff 3 --max-diff 6 --status verified --status approved --unused
```
Only `verified` and `approved` problems are eligible, and `query` shows each one's novelty score as `n1`–`n5`. Prefer `approved` > `verified`, and prefer higher scores when two problems fit a slot equally well. When the ramp and the novelty target conflict, keep a usable ramp and report the shortfall. Never use a `draft` or `rejected` problem. Check total `est_time_sec` against the blueprint's budget (without a blueprint, sum ≲ 60–80% of allotted time for the median strong contestant to finish the bulk).

If the database cannot fill the test, stop. Say how many slots are missing and what each needs (audience, flavor, format, difficulty, technique). Creating problems is a separate request for the user to make. Do not pad with drafts or weaken the spec without saying so.

## 3. Save the test
`problems/tests/<name>.yaml`:
```yaml
title: Spring Integration Bee — Qualifying Test
subtitle: 20 problems, 20 minutes
style: written            # written | live
audience: college
flavor: mit
problems: [ib-0012, ib-0003, ...]   # in presentation order
spares: [ib-0040]                    # live rounds: tiebreak/replacement (rendered as backup slides)
notes: difficulty ramp 2→8; 2 shock problems (#9, #17)
```
Then check it:
```bash
.venv/bin/python harness/ibee.py test-stats <name>
```
`not ready` must say `none`; it covers spares too. If it lists a problem, replace that problem; do not try to repair it here.

## 4. Render
```bash
.venv/bin/python harness/ibee.py render <name>                 # problems, then answers+solutions at end
.venv/bin/python harness/ibee.py render <name> --style live    # projector deck, key at end
.venv/bin/python harness/ibee.py render <name> --style calibration  # problems, blind rating sheet, then key + labels;
                                                               # also writes tests_out/<name>/<name>-feedback.yaml to fill in
# options: --no-solutions (answers only), --no-meta (hide metadata in key), --tex-only, --mark-used
```
A live deck shows the spares after the main problems, behind a "Backup problems" divider, as Backup 1, 2, …, and keys them in a separate section after the main key. Written and calibration renders leave spares out. `--mark-used` marks the main problems only.

Output goes to `tests_out/<test-name>/` (one folder per test: PDF, .tex, feedback sheet; gitignored). Inspect the PDF (e.g. `pdftoppm -r 60 -png` a page and view it) for overfull formulas before handing it over. Only pass `--mark-used` when the user confirms the test will actually be used. Do not pass `--force`.

## 5. Report
Give: path to PDF, problem list with difficulty/time/shock/novelty (no answers), and the `test-stats` figures against budget, the novelty target and any blueprint quotas, with every shortfall stated plainly.
