# Creating problems

You start a batch, and code leads it through the same steps every time. `ibee X` stands for `.venv/bin/python harness/ibee.py X`.

## Start a batch

In Claude Code:

```
/generate-integrals 10 college mit live-final 300s D5-7
```

Claude asks for every required value you left out and shows you the whole spec before it starts. There are no defaults, because the time limit and the round decide what counts as a good problem.

The same thing by hand:

```bash
ibee batch-start spring-final --count 10 --audience college --flavor mit --format live-final \
    --time-limit 300 --min-diff 5 --max-diff 7
ibee next spring-final
```

Three limits are optional: `--min-shock 3`, `--indefinite 2 4` (from 2 to 4 of the problems are indefinite integrals) and `--technique <id>`. Code holds the batch to the first two; techniques are only a request to the inventors.

`ibee next <batch>` names the one next step. Do it, then run `ibee next` again. The answer comes from the files in the database, so you can stop at any point and continue in another session. `ibee next` without a name lists the open batches.

## The steps

| Step | What happens |
|---|---|
| `ideate` | Sealed inventors each draw cards (a starting point, an object, a constraint, a surprise) and hand in raw ideas. Each inventor prices every step of the solution, with the same table the rater uses. Code checks every idea at once and drops wrong, too long or known ones, with the reason. |
| `judge` | One sealed judge scores the anonymous ideas. Code picks the winners and keeps them varied. |
| `write` | Each winner is written up in its own fresh session. The writer gets two turns to repair what the checks find. |
| `verify` | Code checks the answer, the rules, the time, the spec and the match with known problems. |
| `fix` | Something failed. The message says what; see [Troubleshooting](troubleshooting.md). |
| `rate` | A sealed rater solves the problem from the statement alone, and gives a difficulty and a time. This comes before the reviews, so a problem that is too long never costs two reviews. |
| `review-1` | A sealed reviewer solves it blind, searches the bank, then sees the answer. They rule on every close known problem and score originality from 1 to 5. |
| `review-2` | A second sealed reviewer does the same, with orders to break the problem. |
| `late-ruling` | The bank grew after the reviews. A short session rules on the new matches only. |
| `settle` | Code archives rejected problems with the reason and reopens their slots. |
| `raise` | Every problem is sound, but the average originality is too low. The weakest slots reopen. |
| `finish` | Code prints the report, without answers. |

Two more names mean "wait for the user": `out-of-ideas` (five rounds of ideas were not enough) and `stopped` (the reviewers missed two planted copies).

Claude never invents, writes, rates or reviews a problem in the session you talk to. That session has read too many integrals and would repeat them.

## How original is original enough

Both reviewers score each problem from 1 (close to a known problem) to 5 (a new mechanism).

| Round | Each score | Average | Also |
|---|---|---|---|
| `live-final` | at least 3 | at least 3.5 | no known problem with the same whole solution path |
| `practice` | no minimum | no minimum | |
| all others | at least 2 | at least 2.75 | at most a third of the problems at 2 |

- A known problem is rejected in every round, whatever its scores.
- A review is never repeated to get a better score.
- A disguised known problem is hidden among the reviews of every batch of three or more. If the reviewers miss it, that round of reviews is thrown away.

You can waive the average for one named batch or test. Claude then records your words as `mean_waiver` in its file. The minimum for each problem cannot be waived.

## Time

A problem must fit its round's limit twice: by its own estimate (`meta.est_time_sec`), and by the rater's time after the correction described in [Calibration](calibration.md). For a 300-second limit, the rater's uncorrected time may be at most about 144 seconds; for 180 seconds, about 102.

Aim for ideas that are hard to see and quick to finish.

## When a batch runs short

Each slot gets three attempts. A slot that uses them all is *exhausted*, and `ibee next` goes on to `finish` without it. **Do this before `ibee batch-finish`**, because a finished batch takes no more problems:

1. **Reuse.** Bring back problems that were set aside only because they were too long for another round: `ibee adopt <id> --batch <name>`. The command refuses any that do not qualify. The problem gets a new id, keeps its rating and still needs both reviews.
2. **Try once more.** Give each empty slot one new attempt, and run `ibee next`.
3. **Ask.** If slots are still empty, Claude stops and you choose: fewer problems, more attempts, or a waiver of the average.

An exhausted slot reopens when you raise `max_attempts` in `problems/batches/<name>.yaml`. Raise it by one for step 1 and by one more for step 2. An adopted problem uses an attempt like any other.

At `out-of-ideas`, step 1 still applies. Then choose between another round (`ibee ideate --batch <name> --more`) and fewer problems (`ibee batch-finish <name>`).

## After the batch

The report lists every problem with its difficulty, time, shock and both originality scores, and everything that was rejected and why. Two things need your eye:

- **"cites a source from memory":** a reviewer rejected the problem because of a source that is not in the bank. You may overrule it.
- **"does not evaluate the printed integrand":** the answer was checked through a rewritten form or smaller cases, because the printed integral cannot be evaluated directly.

The problems are now `verified`, and [a test can use them](building-tests.md).

## Writing a problem yourself

Ask Claude to write a problem with you. It starts the batch with `--writer hand`, which skips the idea contest: `ibee new --batch <name>` reserves an id and prints a template. The checks, the rating and both reviews stay the same.

[`integral-construction`](../.claude/skills/integral-construction/SKILL.md) explains the file and how to check an answer.
