# integration-bee-generator

A Claude Code harness for generating, collating, verifying and rendering integration bee problems (high school through MIT-finals/"kaizo" level).

There are two independent frameworks, linked only by the problem database:

- **Question creation**: `/generate-integrals 10 college mit live-middle` writes original problems with difficulty, time, techniques, flavor, format and shock-factor metadata. Answers are checked numerically with mpmath, or symbolically when an integral is too unstable to evaluate at its printed size. Two independent reviews (a first reviewer and an adversarial auditor) run as each batch is created, each in its own sealed headless Claude Code session that solves the problem blind before it sees the answer; code audits the session and writes the review. `/integral-feedback` stores ratings and observed difficulty/time on each problem and feeds them back into generation.
- **Test generation**: `/build-bee-test` assembles written qualifiers or live-round projector decks from reviewed problems and renders LaTeX/PDF, answers and solutions at the end. It never creates or reviews problems.

Each workflow is a loop on a step machine in code: `ibee.py next <batch>`, `next --feedback` and `test-next <test>` derive state from the database and name the one next step, so the order of steps, retries and the review gates do not depend on a prompt being followed. `.venv/bin/python -m unittest discover -s harness/tests` runs the gate and workflow tests against a throwaway database.

The problem database (`problems/`), rejected problems (`problems_archive/`), rendered tests (`tests_out/`) and calibration data (`calibration/`) are kept local and private (gitignored).

**Difficulty calibration** (`harness/calib.py`, optional): builds a private dataset of how often MIT Integration Bee players (2023–2026) solved each live integral within its time limit, from the official round PDFs and the recordings' captions (never the video). The recordings show who solved each integral, not when: every integral runs its full limit and is judged afterwards. `calib report` fits a Bayesian probit model to those results (`harness/calib_fit.py`) and checks the skills' difficulty and time anchors against them; 2026 is held out as a one-time test. The timing skills are in real seconds, rescaled to those solve rates. A third sealed session, the difficulty rater (`ibee.py review-run --block difficulty_review`), rates difficulty and time from the statement and the rubric skills alone. Every problem needs its rating to be verified, and a rating that disputes the metadata sends the problem back to its author. `calib rate`/`bench` measure the rater on the MIT integrals, `calib calibrate` fits the correction for its times (`harness/calibration.json`), and `calib eval` runs the one-shot 2026 test.

Setup:
```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt   # plus a TeX distribution with latexmk
.venv/bin/python harness/ibee.py --help
.venv/bin/pip install -r requirements-calib.txt                      # only for harness/calib.py
```
See `CLAUDE.md` for layout and `research/` for the source research behind the skills.
