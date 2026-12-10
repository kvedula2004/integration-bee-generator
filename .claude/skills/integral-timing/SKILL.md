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

Real limits and timed anchors: `references/anchors.md`.

## Time ≠ difficulty

Two independent axes; set them separately (difficulty: `integral-difficulty`).
- **Tedious but easy**: ∫₀¹ dx/(1+x³) is D3 but 2–3 min (partial fractions + arctan + logs).
  ∫ x³eˣ dx is D2 but 45–60 s of tabular writing.
- **Short but insightful**: ∫₀^{π/2} dx/(1+tan^{√2}x) is D4–5 but 15–20 s once seen.
  Kaizo I QF11 (shift-Frullani, D7) is ~2 min, almost all of it the search for the idea.
- Time comes mostly from **mechanical burden + recognition search**, difficulty from **insight**.
  The search time is the overlap: a deeply hidden trick costs both.
- Construction lever: tedium raises time without raising difficulty. Use it sparingly; the
  community (AoPS, UK setters) regards pure grinding as a weak problem (`integral-construction`).

## Estimation procedure (steps × cost)

1. Write the intended solution as a list of steps (the fastest route a strong solver would take;
   if the shortcut audit found a faster route, time that one).
2. Price each step with the table below for a **strong college** solver.
3. Add the fixed overheads (read + write answer + one sanity check).
4. Apply the audience factor, then round: nearest 5 s below 60 s, nearest 15 s above.
5. Cross-check against two anchors with similar structure in `references/anchors.md`.
6. Check it fits the intended round (see "Round fit"). If not, change the round or the problem.

| Step | Cost (strong college solver) |
|---|---|
| Read & parse a short integrand | 3–5 s |
| Read & parse a long / nested / multi-line statement | 10–25 s |
| Recognize an obvious move (u-sub, odd function, identity) | 0–5 s |
| Recognize a named bee trick with visible cue (King, pairing, x ↦ 1/x) | 5–20 s |
| Find a disguised trick / choose among routes | 30–90 s |
| Search for a non-standard idea (finals, Kaizo) | 1–3 min |
| Simple substitution or table antiderivative | 5–15 s |
| One IBP | 15–30 s; tabular +5–10 s per row |
| Partial fractions | 15 s setup + ~15 s per term |
| Trig/Weierstrass substitution carried through | 45–90 s |
| Fixed-point / inverse-function setup | 20–40 s |
| Floor/piecewise: find breakpoints and sum | 20–60 s (+ sum recognition 15–45 s) |
| Series swap + identify the sum (ζ(2), ln 2, G) | 30–60 s |
| Feynman: set parameter, differentiate, integrate, fix constant | 60–120 s |
| Evaluate bounds and simplify (clean) | 5–15 s |
| Evaluate bounds with surds/logs/arctan to simplify | 20–45 s |
| Write & box answer (short / long antiderivative) | 5 s / 15–30 s |
| Sanity check (sign, factor 2, absolute value) | 5–15 s |

Audience factor (same problem, strong solver of that audience):
- `college`: ×1.0 (baseline).
- `high-school`: ×1.2 for routine steps, ×1.5 for anything beyond AP-BC (Γ, series swaps, Feynman).
- `open`: ×0.9 (olympiad/Putnam-level solvers, Kaizo participants).

Floor: nothing below 5 s (even a troll needs reading). Anything > 300 s is not a live problem;
mark `format: [written-qualifier]` or `practice`, never `live-*`.

## Live vs written conditions

The stored value is live. Convert when assembling written tests:
- **Written, individual** (MIT qualifier, FAMAT qualifier): ≈ 0.85 × live for problems ≤ 90 s
  (no board writing, no audience pressure), ≈ 1.0 × live above 90 s (no instant feedback,
  more checking). Add 10% test-wide for reading, skipping and transcribing answers.
- **Written, team** (UK R1/R2): per-problem *team* wall-clock ≈ live time / 2 for easy items
  (parallel work), but the hard tail is long: UK R1 Q25–30 take one strong member 5–15 min.
- **Live cascade / buzzer** (Pitt 2 min → 1 min → 30 s, Lightning rounds 1 min): only problems
  with est ≤ 50% of the *shortest* window are safe.
- **Multiple choice** (FAMAT/MAΘ topic tests): ≈ 0.8 × written, since elimination and
  plug-in checks often shortcut the integral.

## Real format budgets

| Format | Count / time | Avg per problem | Typical problem est (strong) |
|---|---|---|---|
| MIT qualifier (2014–) | 20 / 20 min (2010–13: 25 / 20) | 60 s | 10–90 s; cutoff ≈ 14/20 |
| FAMAT SD Bee qualifier | 20 / 30 min | 90 s | 10–120 s |
| UK Bee R1 | 30 / 2 h, teams of 3 | 4 min wall-clock | 10 s – 15 min individual |
| UK R2 relay / group | 20 / 45 min; 10 / 60 min | ~2.25 / 6 min team | 1–6 min |
| UF qualifier | 25–30 / 90 min | 3–3.6 min | 30 s – 5 min |
| UW prelim | 50 / 60 min | 72 s | 10 s – 4 min |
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

Let L be the round limit.
- Elimination / early rounds: est ≤ 0.5 L. Strong players should usually finish; ties go to speed.
- Middle rounds: est 0.4–0.7 L.
- Finals: est 0.6–0.9 L allowed; MIT calibrates finals so 2–3 of 5 get solved, so one problem
  near L is fine. Never est > L: a problem nobody can finish is dead air.
- Crowd-pleasers (high shock, `integral-shock-factor`) can be far under L; that is the point.
- Cascades/lightning: est ≤ 0.5 × shortest window.

## Totalling a test's time budget

1. For each problem take est_time_sec; convert to the test's conditions (written factor above).
2. Sum → T_strong. Add 10% overhead for written tests.
3. Compare to limit L_test:
   - **Qualifier meant to cut to the top ~16** (MIT/FAMAT style): T_strong ≈ 1.0–1.3 × L_test,
     so strong solvers must skip/triage, and ≈ 70% solved separates qualifiers (MIT cutoff 14/20).
   - **Written test meant to be finished by the best** (school bee, practice): T_strong ≈ 0.7–0.9 × L.
   - **UK-style depth paper**: T_strong (one solver) ≈ 2–3 × L; the team splits work.
4. Check shape, not just total: easy items first by default (MIT's 2010–12 sheets were deliberately unordered), no more than
   ~20% of the budget in any single problem, and the last third holding ~40–50% of T_strong.
5. Live decks: check every problem against its round's L (Round fit) and keep 20–30% spares
   at each level for tiebreakers.
6. Snippet: `.venv/bin/python harness/ibee.py query --json ...` and sum `meta.est_time_sec`;
   filter by round with `--max-time`.

## Recalibration

`ibee feedback ID --time-sec N` records observed times. If observed medians for strong solvers
differ from est by > 40% on several problems of one technique, fix the step-cost table, not
just the individual problems. Observed times from weaker solvers are not comparable.
