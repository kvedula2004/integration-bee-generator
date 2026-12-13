---
name: integral-timing
description: How to estimate meta.est_time_sec (solve time for a strong competitor of the target audience, live conditions), convert it to written-test conditions, check it against real round time limits (MIT, FAMAT, UK, college bees), and total a test's time budget. Load when setting est_time_sec, choosing which round a problem fits, or assembling/validating a test.
---

# Integral timing (meta.est_time_sec)

> **House rules (override anything below, including real-contest data):** generated problems must
> have **elementary answers** (no G, γ, ζ(3)/odd ζ, Γ(p/q), Li, erf, Si, W, elliptic — π², √π, φ are fine),
> must print a **single integral** (never a double, triple or multiple integral, or an integral nested
> inside another's integrand; Feynman, Frullani and Fubini swaps are fine as solution routes)
> and must be **novel** (not an **exact match** of a known contest/research/exemplar problem or database
> problem: verbatim, or with only a rename, rescale, reflection or changed constant/year/bound). Real-contest material here is for calibration only. Details and enforcement:
> `integral-construction` → House rules; `ibee.py verify` runs all three checks.

`est_time_sec` = seconds for a **strong competitor of the problem's `meta.audience`** to go from
first sight to a boxed correct answer, **under live conditions** (whiteboard, clock running,
no scratch-paper luxury, no CAS). "Strong" = would reach the final rounds of a typical bee for
that audience (top-16 MIT qualifier, top-10 FAMAT Mu, UK R3 team member).

These are **real seconds**, calibrated against MIT 2023–2025 live results: an integral whose est
equals the round limit is solved in time by about half of the top-16 qualifiers. The step costs and
anchors already include live friction (slips, re-checks, board writing); estimates made before the
calibration ran about 2.1× short. Details: "Calibration and recalibration" at the end.

Real limits and timed anchors: `references/anchors.md`.

## Time ≠ difficulty

Two independent axes; set them separately (difficulty: `integral-difficulty`).
- **Tedious but easy**: ∫₀¹ dx/(1+x³) is D3 but 4–6.5 min (partial fractions + arctan + logs).
  ∫ x³eˣ dx is D2 but 95–125 s of tabular writing.
- **Short but insightful**: ∫₀^{π/2} dx/(1+tan^{√2}x) is D4–5 but about 50 s once seen.
  Kaizo I QF11 (shift-Frullani, D7) is ~4 min, almost all of it the search for the idea.
- Time comes mostly from **mechanical burden + recognition search**, difficulty from **insight**.
  The search time is the overlap: a deeply hidden trick costs both.
- Construction lever: tedium raises time without raising difficulty. Use it sparingly; the
  community (AoPS, UK setters) regards pure grinding as a weak problem (`integral-construction`).

## Estimation procedure (steps × cost)

1. Write the intended solution as a list of steps (the fastest route a strong solver would take;
   if the shortcut audit found a faster route, time that one).
2. Price each step with the table below for a **strong college** solver (live costs, calibrated).
3. Add the fixed overheads (read + write answer + one sanity check).
4. Apply the audience factor, then round: nearest 5 s below 120 s, nearest 15 s above.
5. Cross-check against two anchors with similar structure in `references/anchors.md`.
6. Check it fits the intended round (see "Round fit"). If not, change the round or the problem.

| Step | Live cost (strong college solver) |
|---|---|
| Read & parse a short integrand | 5–10 s |
| Read & parse a long / nested / multi-line statement | 20–55 s |
| Recognize an obvious move (u-sub, odd function, identity) | 0–10 s |
| Recognize a named bee trick with visible cue (King, pairing, x ↦ 1/x) | 10–40 s |
| Find a disguised trick / choose among routes | 65–190 s |
| Search for a non-standard idea (finals, Kaizo) | 2–6.5 min |
| Simple substitution or table antiderivative | 10–30 s |
| One IBP | 30–65 s; tabular +10–20 s per row |
| Partial fractions | 30 s setup + ~30 s per term |
| Trig/Weierstrass substitution carried through | 95–190 s |
| Fixed-point / inverse-function setup | 40–85 s |
| Floor/piecewise: find breakpoints and sum | 40–125 s (+ sum recognition 30–95 s) |
| Series swap + identify the sum (ζ(2), ln 2, G) | 65–125 s |
| Feynman: set parameter, differentiate, integrate, fix constant | 125–250 s |
| Evaluate bounds and simplify (clean) | 10–30 s |
| Evaluate bounds with surds/logs/arctan to simplify | 40–95 s |
| Write & box answer (short / long antiderivative) | 10 s / 30–65 s |
| Sanity check (sign, factor 2, absolute value) | 10–30 s |

Audience factor (same problem, strong solver of that audience):
- `college`: ×1.0 (baseline).
- `high-school`: ×1.2 for routine steps, ×1.5 for anything beyond AP-BC (Γ, series swaps, Feynman).
- `open`: ×0.9 (olympiad/Putnam-level solvers, Kaizo participants).

Floor: nothing below 10 s (even a troll needs reading). A live problem must fit its round:
**est ≤ the round's limit L** (house rule, see "Round fit"; code enforces it). Anything above the
longest live limit you write for (300 s at MIT) is not a live problem: mark it
`format: [written-qualifier]` or `practice`, never `live-*`.

## Live vs written conditions

The stored value is live. Convert when assembling written tests:
- **Written, individual** (MIT qualifier, FAMAT qualifier): ≈ 0.85 × live for problems ≤ 190 s
  (no board writing, no audience pressure), ≈ 1.0 × live above 190 s (no instant feedback,
  more checking). Add 10% test-wide for reading, skipping and transcribing answers.
- **Written, team** (UK R1/R2): per-problem *team* wall-clock ≈ live time / 2 for easy items
  (parallel work), but the hard tail is long: UK R1 Q25–30 take one strong member 10.5–31.5 min.
- **Live cascade / buzzer** (Pitt 2 min → 1 min → 30 s, Lightning rounds 1 min): keep est ≤ the
  *shortest* window (at est = window, about half of strong players finish in it).
- **Multiple choice** (FAMAT/MAΘ topic tests): ≈ 0.8 × written, since elimination and
  plug-in checks often shortcut the integral.

## Real format budgets

| Format | Count / time | Avg per problem | Typical problem est (strong) |
|---|---|---|---|
| MIT qualifier (2014–) | 20 / 20 min (2010–13: 25 / 20) | 60 s | 20–190 s; cutoff ≈ 14/20 |
| FAMAT SD Bee qualifier | 20 / 30 min | 90 s | 20–250 s |
| UK Bee R1 | 30 / 2 h, teams of 3 | 4 min wall-clock | 20 s – 31.5 min individual |
| UK R2 relay / group | 20 / 45 min; 10 / 60 min | ~2.25 / 6 min team | 2–12.5 min |
| UF qualifier | 25–30 / 90 min | 3–3.6 min | 65 s – 10.5 min |
| UW prelim | 50 / 60 min | 72 s | 20 s – 8.5 min |
| UIUC / UConn / Oxford quals | 15 / 45; 8 / 20; 30-min test | 3 / 2.5 min | |
| SMT / BMT calculus (HS) | 10 / 50; 10 / 60 min | 5–6 min | mixed integrals + limits/series |
| FAMAT / MAΘ Mu tests (MC) | 30 / 60 min | 2 min | |

Live round limits:

| Live round | Limit per integral |
|---|---|
| FAMAT SD Bee elims / final | 90 s / 180 s |
| Pitt HS & college | 2 min → 1 min → 30 s cascade |
| Scranton college R1 / final | 2 min / 2.5 min |
| CMU-Q R1, R2 / SF / F | 2 / 3 / 4 min |
| UConn board rounds | 3–5 min by difficulty |
| UF bracket | 5 min max (progress called at 3) |
| Columbia duels; USC×UCLA | 2 min; < 1 min |
| MIT regular season / QF / SF / F (2024–) | 2 / 3 / 4 / 5 min (2022–23: 2 / 2 / 3 / 4); lightning 1 min |
| UK R3 tournament battles 1–2 / 3 / 4 | 2.5 / 3 / 4 min |

## Round fit (live)

Let L be the round limit. est is a strong player's median time, so est / L sets the share who
finish in time (MIT 2023–2025 fit; est = L means about half finish):

| est / L | 0.5 | 0.75 | 1 | 1.5 | 2 | 2.5 |
|---|---|---|---|---|---|---|
| Strong players who finish | ~90% | ~70% | ~50% | ~25% | ~10% | ~5% |

The shares away from est = L are rough: the spread of solve times behind them is uncertain.
What MIT's top-16 qualifiers actually solved in 2023–2025: regular season ≈ 50% of integrals,
quarterfinals ≈ 55%, semifinals ≈ 35%, finals ≈ 25%.

**House rule: every live problem has est ≤ L, in every round, finals included.** A batch's
`--time-limit` and a live test's `time_limit_sec` are checked against `est_time_sec` by code
(`verify`, `next`, `test-next`, `render`). Rounds differ by difficulty (insight, `integral-difficulty`),
not by running past the clock. Never lower an estimate to fit: make the problem shorter, or move it
to a round with a longer limit.

- Elimination / early rounds: est ≈ 0.5–1.0 L (MIT regular season sits near est ≈ L); ties go to speed.
- Middle rounds: est ≈ 0.6–1.0 L.
- Finals: est ≈ 0.7–1.0 L; make finals hard through the idea (D 7–9), not through length. For
  comparison only: real MIT 2023–2025 finals ran est ≈ 1.25–1.9 L (finalists each solved about 1 in
  4). This project does not copy that.
- Crowd-pleasers (high shock, `integral-shock-factor`) can be far under L; that is the point.
- Cascades/lightning: est ≤ the shortest window.

## Totalling a test's time budget

1. For each problem take est_time_sec; convert to the test's conditions (written factor above).
2. Sum → T_strong. Add 10% overhead for written tests.
3. Compare to limit L_test:
   - **Qualifier meant to cut to the top ~16** (MIT/FAMAT style): T_strong ≈ 2.1–2.7 × L_test,
     so strong solvers must skip/triage, and ≈ 70% solved separates qualifiers (MIT cutoff 14/20).
   - **Written test meant to be finished by the best** (school bee, practice): T_strong ≈ 1.5–1.9 × L.
   - **UK-style depth paper**: T_strong (one solver) ≈ 4–6.5 × L; the team splits work.
4. Check shape, not just total: easy items first by default (MIT's 2010–12 sheets were deliberately unordered), no more than
   ~20% of the budget in any single problem, and the last third holding ~40–50% of T_strong.
5. Live decks: check every problem against its round's L (Round fit) and keep 20–30% spares
   at each level for tiebreakers.
6. Snippet: `.venv/bin/python harness/ibee.py query --json ...` and sum `meta.est_time_sec`;
   filter by round with `--max-time`.

## Calibration and recalibration

Calibrated 2026-12 against MIT 2023–2025 live rounds: which of the top-16 qualifiers solved each
integral within its limit (`harness/calib.py`; the data is private). Solve times are never
announced, so the scale comes from a model: each qualifier's time to a correct answer is log-normal
around est, and a wrong answer counts as not finishing. On the research bank's timed anchors,
the pre-calibration estimates were 2.1× too short (80% interval 1.7–3.5×), the same in every
round, so every step cost, anchor and threshold here was multiplied by 2.1. MIT anchors with live
results show the model's estimate for that integral instead. Non-MIT numbers got the same factor;
that is an extrapolation from MIT's college field. `calib report` and `calib skilldata` re-check
the scale when new MIT results arrive.

`ibee feedback ID --time-sec N` records observed times. If observed medians for strong solvers
differ from est by > 40% on several problems of one technique, fix the step-cost table, not
just the individual problems. Observed times from weaker solvers are not comparable.
