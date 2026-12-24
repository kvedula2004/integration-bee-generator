# Feedback

What people say about a problem is saved with the problem and changes how the next ones are made. `ibee X` stands for `.venv/bin/python harness/ibee.py X`.

## One problem

Tell Claude in your own words: "ib-0012 was too easy", "ugly answer", "love this one". Claude runs the `integral-feedback` skill and saves a rating, the difficulty and time you saw, and your words.

By hand:

```bash
ibee feedback ib-0012 --rating 4 --difficulty 5 --time-sec 150 --comment "nice idea, long finish" --by user
```

`--rating` is overall quality from 1 to 5. Every option may be left out.

## A whole test

1. Set `style: calibration` in the test file and run `ibee render <name>`.
2. Let people solve it. Fill in `tests_out/<name>/<name>-feedback.yaml`.
3. Run `ibee feedback-import <name>`.

## What happens next

`ibee next --feedback` lists what is still open. Each item disappears once it is done.

| Item | Meaning |
|---|---|
| `[import]` | a filled-in rating sheet has not been imported |
| `[archive]` | a rejected problem is still in the database |
| `[revise]` | a statement or answer changed after its reviews, so it needs a new id and new reviews (`ibee supersede <id>`) |
| `[recalibrate]` | what people saw differs from the label by 2 in difficulty, 1 in shock or half the time |
| `[calibrate]` | 25 new entries since the last look at the whole picture |

- **You like it:** the problem becomes `approved`, and tests prefer it.
- **You reject it:** it moves to `problems_archive/`. New problems are still compared with it, so the idea does not come back.
- **What people saw outranks the rater.** The label changes, and a note says why.

A pattern across several problems becomes a lesson in [`lessons.md`](../.claude/skills/integral-feedback/references/lessons.md). That file is public, so it never quotes a problem.

Feedback never changes a saved test. If you reject one of its problems, [build the test again](building-tests.md).
