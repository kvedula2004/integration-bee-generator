# integration-bee-generator

A Claude Code harness for generating, collating, verifying and rendering integration bee problems (high school through MIT-finals/"kaizo" level).

There are two independent frameworks, linked only by the problem database:

- **Question creation**: `/generate-integrals 10 college mit live-middle` writes original problems with difficulty, time, techniques, flavor, format and shock-factor metadata. Answers are checked numerically with mpmath, or symbolically when an integral is too unstable to evaluate at its printed size. Two independent novelty reviews run as each batch is created. `/integral-feedback` stores ratings and observed difficulty/time on each problem and feeds them back into generation.
- **Test generation**: `/build-bee-test` assembles written qualifiers or live-round projector decks from reviewed problems and renders LaTeX/PDF, answers and solutions at the end. It never creates or reviews problems.

The problem database (`problems/`), rejected problems (`problems_archive/`) and rendered tests (`tests_out/`) are kept local and private (gitignored).

Setup:
```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt   # plus a TeX distribution with latexmk
.venv/bin/python harness/ibee.py --help
```
See `CLAUDE.md` for layout and `research/` for the source research behind the skills.
