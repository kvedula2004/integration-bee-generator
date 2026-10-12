# Integration Bee Generator

Claude Code harness for generating, collating, verifying, rendering and getting feedback on integration bee problems.

## Layout
- `harness/ibee.py` — CLI over the problem database (`new`, `verify`, `lint`, `query`, `index`, `stats`, `feedback`, `render`). Run with `.venv/bin/python harness/ibee.py ...` (setup: `python3 -m venv .venv && .venv/bin/pip install -r requirements.txt`).
- `harness/templates/` — LaTeX templates (`written.tex` numbered test, `live.tex` projector deck). Answers + solutions always render at the end of the document.
- `problems/` — **private** database: `ib-NNNN.yaml` per problem, `tests/<name>.yaml` per assembled test, generated `INDEX.md`/`index.json`.
- `tests_out/` — **private** rendered `.tex`/`.pdf`.
- `research/` — source research on real bees (MIT, UK, high school, US college, AoPS Kaizo, technique taxonomy).
- `.claude/skills/` — knowledge skills (`integral-techniques`, `integral-construction`, `integral-difficulty`, `integral-timing`, `integral-shock-factor`, `integral-flavors`, `integral-audience-format`) and workflow skills (`generate-integrals`, `build-bee-test`, `integral-feedback`).

## Rules
- NEVER commit or push anything under `problems/` or `tests_out/` (gitignored; never `git add -f`). Check `git status` before committing.
- Every generated problem must be numerically verified with `ibee.py verify` before it is called done; never adjust an answer to match quadrature without re-deriving it.
- Generated problems must be original; record any known integral a problem is modeled on in `meta.inspiration`.
- Use technique IDs from `integral-techniques` (controlled vocabulary) and the rubrics in `integral-difficulty` / `integral-timing` / `integral-shock-factor` for metadata.
- When showing generated problems to the user, hide answers/solutions unless asked.
- Commit and push skill/harness/research changes regularly.
