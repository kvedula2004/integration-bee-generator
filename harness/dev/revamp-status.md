# Originality revamp: where it stands

Paused 2026-12-22. Goal: a generated problem can never again be a copy of a real one, and problems become more original.
Seven parts: 1 bank, 2 matching engine, 3 reviews, 4 idea contest, 5 skills, hooks and docs, 6 wipe, 7 two new tests.

## Done
- **Bank** (branch `known-problem-bank`): 103 of 111 papers read, 2,205 integrals, plus NuminaMath, Math StackExchange, the
  calibration set and the notes. It lives in the private `bank/` folder, which git ignores.
- **Matching engine** (`harness/dedupe.py`, same branch): wired into `verify`, `check` and the reviewers' `./find`.
- **Reviews** (branch `sealed-rulings`, on top of the first): rating before reviews, a ruling on every close known problem,
  hidden decoys, novelty bars for problems, batches and tests, late rulings when the bank grows, one model per role.

## Not done
- **The searchable index is out of date.** The engine is at version 3 and the last full index was built by version 2, so on these
  branches `verify` answers NO-BANK until the build is finished.
- **The recall exam has not passed.** Last run on the full bank (engine 2): verbatim 98.9%, changed numbers 92.0%, rescaled and
  reflected 87.2%, substitutions 77.0%. Required: 100, 98, 98 and 95. Engine 3 did much better on official papers alone
  (`quick_exam.py 300 4`: most disguises 93-99%), but that leaves out crowding by forum copies.
- **False blocks** (different problems wrongly blocked) have not been measured.
- Real reviewer sessions have not run with the new briefs; the tests use a stand-in.
- `CLAUDE.md`, `README.md` and the skills still describe the old workflow (part 5). Parts 4 to 7 are not started. Nothing has been wiped.

## Next steps, in order
1. `ibee bank import mse-api` (continues where the daily quota stopped it), then `ibee bank build` (60,000 of 86,662 problems
   are already analyzed and saved, so it continues from there).
2. `ibee bank exam --n 300 --seed 11`. Do not lower a requirement: fix the engine, or ask the user.
3. Measure false blocks on distinct real problems, then tune `BLOCK_SIZE` if needed.
4. Run every test, then `harness/dev/leakscan.py`, then open the pull requests: `known-problem-bank` first, `sealed-rulings` second.
5. A person has to download 11 PDFs, because those sites do not allow automated access: `ibee bank fetch` prints links and places.
6. Part 4 onward.
