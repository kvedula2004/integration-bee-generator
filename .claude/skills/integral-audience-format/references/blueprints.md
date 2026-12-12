# Test blueprints

Slot tables for composing tests with `build-bee-test`. D = unified difficulty
(`integral-difficulty`), T = `est_time_sec` for a strong entrant, S = shock (`integral-shock-factor`).
Ranges are targets; ±1 on a few slots is fine. Each blueprint ends with the metadata it implies:
every problem placed in it must carry those values (add the format to `meta.format` if it fits).

Universal checks: no technique primary on > 20% of items; varied answer forms; numeric verification
of everything; live rounds have spares; written tests list conventions in the header/subtitle.

---

## 1. MIT-style qualifier — 20 integrals / 20 minutes, individual

Header: "Indefinite integrals in terms of x; no +C, no absolute values in logs. log = ln. Definite
integrals as simplified closed forms." Order roughly easy→hard, but scatter 2 harder items (e.g. #9,
#13) so it is not a pure ramp (MIT 2010–12 even said "not arranged in order of difficulty").

| Slots | D | T | Content |
|---|---|---|---|
| 1 | 1–2 | ≤ 30 s | trivial collapse / cancel (S 3–4) |
| 2–4 | 2–3 | 30–55 s | one u-sub, log identity, odd function, nested-radical fixed point |
| 5–8 | 3 | 40–85 s | spot-the-derivative, trig collapse, floor counting, Gamma moment |
| 9–13 | 4 | 65–125 s | King with year exponent, x ↦ 1/x, product-to-sum, chain recognition (visible) |
| 14–17 | 4–5 | 95–160 s | disguised reverse product/quotient, floor soup, nested King |
| 18–19 | 5–6 | 125–190 s | chain recognition (deep), partial fractions with a twist |
| 20 | 5–6 | 125 s | gimmick closer (S 4–5) |

- Totals: Σ T ≈ 29–32 min (1.5–1.6× the 20 min). Expected mean ≈ 11/20; cutoff for top 16 ≈ 14/20.
- Mix: ~9 indefinite / 11 definite. Families (approx. counts): spot-the-derivative 5, standard
  machinery 5, identity collapse 3, symmetry 3, piecewise 2, infinite expression 1, series/Γ 1.
- Year number in ≥ 5 items; S ≥ 4 on 2–4 items.
- **Implies:** `audience: college`, `flavor: [mit]`, `format: [written-qualifier]`, D 1–6, T ≤ 190.

## 2. FAMAT-style qualifier — 20 integrals / 30 minutes, individual, no calculators

Header: "Exact answers. Indefinite integrals must include +C." Strictly easy→hard.

| Slots | D | T | Content |
|---|---|---|---|
| 1–5 | 1–2 | 20–65 s | power rule with year arithmetic, {x} periodicity, odd symmetry, one gotcha (`notation-trap`) |
| 6–10 | 2–3 | 65–95 s | u-sub, trig power, IBP, partial fractions |
| 11–15 | 3–4 | 95–160 s | textbook King (π/4), Weierstrass with nice limits, cyclic IBP, x ↦ 1/x |
| 16–18 | 4–5 | 125–250 s | reverse product/quotient rule, floor → telescoping, x f(sin x) |
| 19–20 | 5–6 | 190–315 s | (xᵃ−1)/ln x, ln(a + b cos x), or a hinted ζ/Γ fact |

- Totals: Σ T ≈ 38–42 min (1.3–1.4× the 30 min). ~6 indefinite (+C). ≤ 1 bee trick per problem.
- Families: u-sub/algebra 7, trig 3, symmetry 3, IBP 2, reverse rules 1–2, floor 1, Weierstrass/PF 2.
- **Implies:** `audience: high-school`, `flavor: [famat]`, `format: [written-qualifier]`, D 1–6.

### 2b. FAMAT/MAΘ topic test (multiple choice) — 30 questions / 60 minutes
FAMAT standards quota: 10 Easy (D1–3), 5 Moderate-Easy (D3–4), 5 Moderate (D4–5), 5 Moderate-Hard
(D5–6), 5 Hard (D6–7, hints allowed). Choices A–D + E "None of These Answers"; E correct on ~6–8
items. Tie-break: sudden death from Q1. Problems carry `choices:` and `tags: [mc]`.
**Implies:** `high-school`, `[famat]`, `[written-qualifier]` (or `practice`), D 1–7.

## 3. UK-style qualifier (Round 1) — 30 problems / 2 hours, teams of ≤ 3

Header: "Closed forms only; infinite sums/products not accepted. +C optional. Formula sheet provided
(ζ(2), G series, Wallis, Weierstrass, King's rule, DUTIS, π/e/γ)." Strictly easy→hard.

| Slots | D | T (one solver) | Content |
|---|---|---|---|
| 1–3 | 1–2 | 20–125 s | troll/trap openers (wrong differential, bound not 1, pun answer) |
| 4–10 | 2–4 | 1–4 min | A-level: t-sub, King on meme bounds, x ↦ −x pairing, Γ(3/2)-type, one "teaching" DUTIS |
| 11–20 | 4–6 | 4–10.5 min | floor → telescoping, Frullani/Glasser, border flip, Beta, nested radical/abs limits, E[max] |
| 21–25 | 6–7 | 8.5–17 min | DUTIS families, series → ζ/G, ln Γ (Raabe), inverse-function pairs |
| 26–30 | 7–9 | 12.5–31.5 min | multi-stage series/special-constant evaluations (πG/2 − 7ζ(3)/8 type) |

- Totals: ≈ 4 h of single-solver work → a strong team of 3 nearly finishes. ~3–5 indefinite.
- Quotas: King 4–5, floor/frac 4–5, series → constant 4–5, DUTIS 3, Γ/B 3, reverse rules 2–3,
  A-level 6–8. ≥ 5 named-constant answers (G, γ, ζ(3), Γ) in slots 18–30. Trolls 2–3; year number
  in ≥ 6 items. Key notes half-mark near misses.
- **Implies:** `audience: college`, `flavor: [uk]`, `format: [written-qualifier]`, D 1–9.

## 4. Live bracket — MIT model, 16 players

Projector slides, chalkboards. Each round escalates; spares cover ties, disputes and typos.

| Round | Structure | Integrals | Limit | D | S | Spares |
|---|---|---|---|---|---|---|
| Regular Season | 4 groups × 5, zero-sum points; top 8 advance | 20 | 2 min | 4–7 (each group gets a matched ramp) | 2–5 | 3 |
| Quarterfinal | 4 matches, best of 3 | 12 | 3 min | 6–7 | 3–5 | 4 |
| Semifinal | 2 matches, best of 4 | 8 | 4 min | 7–8 | 3–5 | 3 |
| Final | 1 match, 5 integrals, most correct | 5 | 5 min | 7–9 (one D6 callback) | 4–5 | 3 |
| Lightning tiebreak | sudden death | 5 | 1 min | 3–5 | any | — |

- Total ≈ 45 + 13 spares + 5 lightning. Older/simpler variant: four rounds first to 2/2/3/3 at
  1/2/3/4 min.
- RS: ~30% indefinite, mostly D4–6, 1–2 D7 closers. Finals: ~20% indefinite; ≥ 3 different technique
  families among the 5; at least one high-shock collapse; calibrate so 2–3 of 5 wins.
- **Implies:** `audience: college`, `flavor: [mit]`; formats RS → `live-early`, QF/SF → `live-middle`,
  F → `live-final`, lightning/extra → `tiebreaker`.

### 4b. UK R3 tournament variant (teams, individuals at the board)
4 battles × 3 fights × 3 problems = 36, plus 3–4 tiebreakers. Limits 2.5 / 2.5 / 3 / 4 min.
D: B1–B2 3–6, B3 5–7, B4 6–8. **Implies:** `college`, `[uk]`, B1–B2 `live-early`, B3 `live-middle`,
B4 `live-final`.

### 4c. School bracket variant (UF / CMU-Q style)
8–16 players, best of 2–3 per match, 2–5 min (UF: 5-min cap with calls at 3 and 5). D: early 2–4,
semis 4–5, final 5–7. **Implies:** `college`, `[college-generic]`, `live-*`.

## 5. HS bee — FAMAT Student Delegates model (SMT variant noted)

| Stage | Structure | Integrals | Limit | D | Notes |
|---|---|---|---|---|---|
| Qualifier | written, top 16 advance | 20 | 30 min total | 1–6 | blueprint 2 |
| Round of 16 | best of 3 | 24 (8 matches × 3) | 90 s (45 s, 15 s warnings) | alternate 1–3 / 4–5 | ~50% ≤ D3 |
| Quarterfinal | best of 3 | 12 | 90 s | 2–5 | |
| Semifinal | best of 3 | 6 | 90 s | 3–5 | |
| Final | best of 5 | 5 | 180 s | 3–6 | showcase, still elementary at heart |
| Sudden death | first correct | 3–5 | 90 s | round level | |

- Deck ≈ 47 + spares ≈ 50 (matches FAMAT's 45–50). If matches run in parallel on the same slide,
  each round needs only its best-of count + spares.
- Every indefinite answer shows +C; answers short enough for a yes/no check; ≤ 1 bee trick per item.
- SMT variant: qualification set of 27 (D1–7), live set of 20 (mostly D3–6).
- **Implies:** `audience: high-school`, `flavor: [famat]` (or `[hs-contest]` for SMT),
  formats `written-qualifier`, `live-early` (R16, QF), `live-middle` (SF), `live-final`, `tiebreaker`.

## 6. School bee (typical Calc II) — Scranton/UW model

| Stage | Structure | Integrals | Limit | D |
|---|---|---|---|---|
| Qualifier | written (UW: 50 / 60 min; UConn: 8 / 20 min) or Round One (15 definite, one at a time) | 15–50 | 1–2 min each | 1–3 |
| Final | indefinite, one contestant at a time, out on a miss | 10–15 + 5 spares | 2.5 min | 3–5 |

Half u-sub/algebra; clean elementary answers; one joke at most. **Implies:** `college`,
`[college-generic]`, `written-qualifier` / `live-early` / `live-final`.

## 7. Mock Kaizo — AoPS Integration Bee Kaizo model (untimed)

| Round | Integrals | D | Ideas per problem | Notes |
|---|---|---|---|---|
| Qualifying | 20 | 3–6 | 1, visible (symmetry, pairing, traps) | ≈ MIT QF–SF |
| Quarterfinals | 15 | 6–8 | 1, hidden | Frullani, Beta, limits, complex mean value |
| Semifinals | 15 | 7–9 | 2 | Glasser/Cauchy–Schlömilch, polylog, Laplace swaps |
| Finals | 15 | 8–10 | 2–3, or one non-standard | named constants; not live-feasible |

- Answer key only (solutions stored per problem as always). Any brute-forceable (< 10.5 min) problem
  moves to an earlier round. Rigor audit: convergence, branch cuts, boundary terms. Year motif optional.
- Shock 4–5 dominant; answer forms spread across ζ(3), G, γ, φ, π-powers, clean integers.
- Tag the round in `meta.tags` (`kaizo-round:Q|QF|SF|F`); order the test's `problems` list by round
  and note round boundaries in `notes`.
- **Implies:** `audience: open`, `flavor: [kaizo]`, `format: [practice]`, D 3–10.

## 8. Standalone tiebreaker packet

5–8 items for any event: 3–5 sudden-death integrals at the final's D and limit, 2–3 lightning items
(D3–5, ≤ 1 min), 1 estimation item (`answer_form: numeric`, answer to ≥ 10 digits; scored by
closeness, e.g. e^{−|A−I|}). **Implies:** `format: [tiebreaker]`, audience/flavor of the parent event.
