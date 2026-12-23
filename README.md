# integration-bee-generator

A Claude Code harness for generating, collating, verifying and rendering integration bee problems (high school through MIT-finals/"kaizo" level).

There are two independent frameworks, linked only by the problem database:

- **Question creation**: `/generate-integrals 10 college mit live-middle` creates original problems. Sealed sessions invent ideas from cards that have nothing to do with known integrals, code checks each idea, a judge tuned to the user's taste picks the best, and each winner is written in its own fresh session. Every problem is then compared with a private bank of about 90,000 known integrals (integration bee papers from around the world, NuminaMath, Math StackExchange), rated for difficulty, and reviewed twice by sealed sessions that solve it blind and must rule on every close known problem. `/integral-feedback` stores ratings and observed difficulty/time and feeds them back.
- **Test generation**: `/build-bee-test` assembles written qualifiers or live-round projector decks from reviewed problems and renders LaTeX/PDF, answers and solutions at the end. It never creates or reviews problems.

Each workflow is a loop on a step machine in code: `ibee.py next <batch>`, `next --feedback` and `test-next <test>` derive state from the database and name the one next step, so the order of steps, retries and the review gates do not depend on a prompt being followed. `.venv/bin/python -m unittest discover -s harness/tests` runs the gate and workflow tests against a throwaway database.

The problem database (`problems/`), rejected problems (`problems_archive/`), rendered tests (`tests_out/`), the known-problem bank (`bank/`) and calibration data (`calibration/`) are kept local and private (gitignored).

**Difficulty calibration** (`harness/calib.py`, optional): builds a private dataset of how often MIT Integration Bee players (2023–2026) solved each live integral within its time limit, from the official round PDFs and the recordings' captions (never the video). The recordings show who solved each integral, not when: every integral runs its full limit and is judged afterwards. `calib report` fits a Bayesian probit model to those results (`harness/calib_fit.py`) and checks the skills' difficulty and time anchors against them; 2026 is held out as a one-time test. The timing skills are in real seconds, rescaled to those solve rates. A third sealed session, the difficulty rater (`ibee.py review-run --block difficulty_review`), rates difficulty and time from the statement and the rubric skills alone. Every problem needs its rating to be verified, and a rating that disputes the metadata sends the problem back to its author. `calib rate`/`bench` measure the rater on the MIT integrals, `calib calibrate` fits the correction for its times (`harness/calibration.json`), and `calib eval` runs the one-shot 2026 test.

**Originality** (`harness/bank.py`, `harness/dedupe.py`): the matching engine recognizes a known problem after renaming, new numbers, new bounds, reflections and substitutions, by comparing the wording, the structure, the value and a fingerprint of the area under the graph that no substitution changes. `ibee.py bank exam` disguises hundreds of real problems and counts how many it catches. The bank itself stays private, because the papers belong to their authors; the source list, checksums and code to rebuild it are here. No check can prove that an integral was never published anywhere: the guarantee covers the bank.

Setup:
```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt   # plus a TeX distribution with latexmk
.venv/bin/python harness/ibee.py --help
.venv/bin/python harness/ibee.py bank fetch && .venv/bin/python harness/ibee.py bank read && .venv/bin/python harness/ibee.py bank import && .venv/bin/python harness/ibee.py bank build
.venv/bin/pip install -r requirements-calib.txt                      # only for harness/calib.py
```
See `CLAUDE.md` for layout and `research/` for the source research behind the skills.
