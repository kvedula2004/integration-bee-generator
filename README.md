# integration-bee-generator

A Claude Code harness for generating, collating, verifying and rendering integration bee problems (high school through MIT-finals/"kaizo" level).

- **Generate**: `/generate-integrals 10 college mit live-middle` — original problems with difficulty, time, techniques, flavor, format and shock-factor metadata, numerically verified with mpmath.
- **Assemble & render**: `/build-bee-test` — written qualifiers or live-round projector decks in LaTeX/PDF, answers and solutions at the end.
- **Feedback**: `/integral-feedback` — ratings and observed difficulty/time are stored on each problem and feed back into generation.

The problem database (`problems/`) and rendered tests (`tests_out/`) are kept local and private (gitignored).

Setup:
```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt   # plus a TeX distribution with latexmk
.venv/bin/python harness/ibee.py --help
```
See `CLAUDE.md` for layout and `research/` for the source research behind the skills.
