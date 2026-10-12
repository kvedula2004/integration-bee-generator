# Integration Bee Generator

Claude Code harness for generating, collating, verifying, rendering and getting feedback on integration bee problems.

## Layout
- `harness/ibee.py` — CLI over the problem database (`new`, `verify`, `lint`, `query`, `index`, `stats`, `feedback`, `render`). Run with `.venv/bin/python harness/ibee.py ...` (setup: `python3 -m venv .venv && .venv/bin/pip install -r requirements.txt`).
- `harness/templates/` — LaTeX templates (`written.tex` numbered test, `live.tex` projector deck). Answers + solutions always render at the end of the document.
- `problems/` — **private** database: `ib-NNNN.yaml` per problem, `tests/<name>.yaml` per assembled test, generated `INDEX.md`/`index.json`.
- `problems_archive/` — **private** rejected (non-novel / flawed) problems moved out of the database by `ibee.py archive`; still used by the novelty check.
- `tests_out/<test>/` — **private** rendered output, one folder per test (`<test>.pdf`, `.tex`, `<test>-feedback.yaml`). PDFs are built in a scratch dir, validated, then swapped in atomically.
- `research/` — source research on real bees (MIT, UK, high school, US college, AoPS Kaizo, technique taxonomy).
- `.claude/skills/` — knowledge skills (`integral-techniques`, `integral-construction`, `integral-difficulty`, `integral-timing`, `integral-shock-factor`, `integral-flavors`, `integral-audience-format`) and workflow skills (`generate-integrals`, `build-bee-test`, `integral-feedback`).

## Rules
- NEVER commit or push anything under `problems/`, `problems_archive/` or `tests_out/` (gitignored; never `git add -f`). Check `git status` before committing.
- Every generated problem must pass `ibee.py verify` (numeric + elementary + novelty) before it is called done; never adjust an answer to match quadrature without re-deriving it.
- **Elementary answers only**: no G, γ, ζ(3)/odd ζ, Γ(p/q), Li, erf, Si, W, elliptic or unevaluated sums in any answer/antiderivative, for every audience and flavor (π², √π, φ are fine).
- **Novel problems only**: never a problem from `research/`, skill exemplars/anchors, real contests/textbooks, or the existing database — verbatim or disguised. Reuse techniques, not integrands. `meta.inspiration` names the idea family, not a source problem.
- Both rules are enforced by `ibee.py verify`/`check`: elementary check, machine novelty check against `harness/known_corpus.json` and the database, and two mandatory independent reviews — `novelty_review` and `final_audit`, by two different fresh reviewer subagents (neither the author), both with verdict `novel`. Refresh the corpus with `ibee.py corpus` after editing research/skills.
- Use technique IDs from `integral-techniques` (controlled vocabulary) and the rubrics in `integral-difficulty` / `integral-timing` / `integral-shock-factor` for metadata.
- When showing generated problems to the user, hide answers/solutions unless asked.
- Commit and push skill/harness/research changes regularly.
