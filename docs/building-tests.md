# Building tests

A test is a list of problems that are already in the database. Building one never creates, edits or re-scores a problem. `ibee X` stands for `.venv/bin/python harness/ibee.py X`.

## Start

In Claude Code:

```
/build-bee-test spring-final: live, 5 problems and 5 backups, 5 minutes each
```

Claude picks the problems, writes the test file, renders the PDF, looks at it and reports, without answers. `ibee test-next <name>` names the next step, so a test can also be continued later.

If the database cannot fill the test, Claude says which slots are missing and stops. Making more problems is a separate request; see [Creating problems](creating-problems.md).

## The test file

`problems/tests/<name>.yaml`:

```yaml
title: Spring Integration Bee, Final
subtitle: 5 problems, 5 minutes each
style: live               # written | live | calibration
format: live-final        # the round: decides how original the problems must be
time_limit_sec: 300       # seconds per integral; required for a live test
audience: college
flavor: mit
problems: [ib-0101, ib-0102, ib-0103, ib-0104, ib-0105]   # in the order shown
spares: [ib-0106, ib-0107]                                # backups for a live round
notes: easiest first
```

Three more lines are optional, for a live test:

| Line | What it does |
|---|---|
| `clock_sec: 120` | the clock on the slides, when it is shorter than `time_limit_sec` |
| `groups: 4` | splits the main problems into equal groups, each opened by a divider slide; problems are numbered straight through |
| `matches: 4` | the same for a bracket round, but every match starts again at Problem 1, on the slides and in the key |

`time_limit_sec` is always the ceiling that every problem is checked against. With `clock_sec`, the slides show a shorter time. Real early rounds work that way: a typical strong player finishes only about half of the problems.

`title`, `style`, `format` and `problems` are always required. `ibee query` finds candidates:

```bash
ibee query --audience college --flavor mit --min-diff 5 --max-diff 7 --max-time 300 --unused
```

`ibee test-stats <name>` then shows the total time, the originality average and how the techniques are spread.

**How long should a written test be?** For a qualifier, let the rater's total time be 1.25 to 1.7 times the time you give. Few people finish, and the top separates. For a test that strong competitors should finish, aim for about 1 times. `test-stats` prints the rater's total.

## The three kinds of PDF

| `style` | What you get |
|---|---|
| `written` | a numbered list of problems, then the answer key |
| `live` | a projector deck with one integral per page, split into groups or matches if you ask for them, then the backups behind a divider, then the key |
| `calibration` | the problems, a blind rating sheet, then the key, plus a feedback file to fill in ([Feedback](feedback.md)) |

Backups appear only in a live deck.

```bash
ibee render <name>                  # problems, answers and full solutions
ibee render <name> --no-solutions   # answers only
ibee render <name> --no-meta        # no difficulty or time in the key
```

Everything is saved in `tests_out/<name>/`. **The key is in the same PDF as the problems, at the end.** Print or project only the pages before it.

In a live deck, a long problem puts its condition ("where ...") on a line of its own, so that it stays large on the slide. If a formula is still too wide for its page, `ibee test-next` says where. After any change to the test file or its problems, it asks for a new render.

## What a test refuses

- a problem that is not finished: missing a check, the rating or a review
- a problem over the round's time limit
- a problem below the round's originality bar, or a set below its average

`ibee render --force` exists, but Claude never uses it, and a hook blocks it.

## When the test is really used

Tell Claude. It then runs `ibee render <name> --mark-used`, which marks the main problems as used so that `ibee query --unused` leaves them out next time. Backups stay available unless you say that they should be marked too (`--with-backups`). If you showed only some of them, tell Claude which as [feedback](feedback.md), for example "backup 2 was shown".

Afterwards, tell Claude how it went. See [Feedback](feedback.md).
