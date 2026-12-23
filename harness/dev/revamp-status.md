# Originality revamp: where it stands

Updated 2026-12-23. Goal: a generated problem can never again be a copy of a real one, and problems become more original.

| Part | Branch | State |
|---|---|---|
| 1 Known-problem bank, 2 matching engine | `known-problem-bank`, engine changes also on `sealed-rulings` | built; the exam's result is in the pull request |
| 3 Reviews: rate first, rulings, decoys, bars | `sealed-rulings` | done |
| 4 Seeds, idea contest, judge, sealed writers, taste | `idea-contest` | code and tests done; the judge waits for the user's 15 taste picks (`ibee taste`) |
| 5 Skills, hooks, docs | `originality-skills` | done |
| 6 Check the old problems, then wipe them | | after the merges |
| 7 A qualifier and a final | | after the wipe; needs the taste picks |

A person can still add papers from sites that forbid automated access: `harness/dev/hand_downloads.py` makes a page of links.
Then `ibee bank fetch`, `bank read`, `bank build`.
