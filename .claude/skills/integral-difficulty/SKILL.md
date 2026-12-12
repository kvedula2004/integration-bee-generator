---
name: integral-difficulty
description: Unified 1–10 difficulty scale for integration bee problems (high-school bees → college bees → MIT finals → Kaizo). Load whenever you set or review meta.difficulty, place a problem in a round, compare problems from different competitions, or need to make a problem harder/easier to hit a target difficulty.
---

# Integral difficulty (meta.difficulty, 1–10)

> **House rules (override anything below, including real-contest data):** generated problems must
> have **elementary answers** (no G, γ, ζ(3)/odd ζ, Γ(p/q), Li, erf, Si, W, elliptic — π², √π, φ are fine),
> must print a **single integral** (never a double, triple or multiple integral, or an integral nested
> inside another's integrand; Feynman, Frullani and Fubini swaps are fine as solution routes)
> and must be **novel** (not an **exact match** of a known contest/research/exemplar problem or database
> problem: verbatim, or with only a rename, rescale, reflection or changed constant/year/bound). Real-contest material here is for calibration only. Details and enforcement:
> `integral-construction` → House rules; `ibee.py verify` runs all three checks.

One scale for every audience. A 5 is a 5 whether it appears at FAMAT or MIT. Audience changes
*which* difficulties are appropriate (see `integral-audience-format`), never the meaning of a number.

Difficulty = how hard it is for a strong competitor to **find and execute a correct route**.
It is NOT time (see `integral-timing`) and NOT surprise (see `integral-shock-factor`).
A one-glance King's-rule problem can be D5 / 40 s; a partial-fraction slog can be D3 / 6.5 min.

Anchors with real problems for every level: `references/anchors.md`. Read it before rating
anything near a level boundary.

## The scale

| D | Label | What the solver must do | Typical techniques (IDs from `integral-techniques`) |
|---|---|---|---|
| 1 | Warm-up / trap opener | Read carefully; direct antiderivative; one obvious move | `basic-antiderivative`, `symmetry-odd-even` (blatant), troll openers |
| 2 | Easy | One standard Calc I/II technique, cue fully visible | `u-sub`, `ibp`, `log-derivative`, `trig-powers`, `periodicity` |
| 3 | Routine | Standard technique + algebra, or a 2-step textbook chain | `partial-fractions`, `trig-sub`, `ibp-cyclic`, `wallis`, easy floor sums |
| 4 | Recognition | One bee trick with a visible cue, short finish | `king-property` (textbook form), `exp-odd-symmetry`, `reciprocal-sub`, `product-rule-reverse` (visible), `dirichlet-kernel` |
| 5 | Competition-standard | Named trick in disguise, or a trick plus a real computation | disguised King/pairing, `quotient-rule-reverse`, `weierstrass`, `frullani`, `infinite-expression`, `beta-gamma` (integer) |
| 6 | Solid college | Less-common trick, or trick + moderate computation; known template with a parameter | `feynman` on a famous family, `inverse-function-integral`, `reciprocal-pair`, `x-f-sin-x`, `log-sine` (direct), Gaussian/Fresnel transforms |
| 7 | Hard college | Two stacked ideas, or one heavily disguised idea | `chain-recognition` (deep), `feynman` (fresh), floor→series→ζ(2), double King, `glasser` with disguise |
| 8 | Elite | Specialized knowledge or a named-constant target reached via series/parameters | `series-expansion`→ζ/G/γ, `fractional-part`→γ, `poisson-kernel`, `catalan`, `hyperbolic-kernel` |
| 9 | Kaizo | 3+ stacked steps or obscure theorem, barely feasible in 5 min live | `contour`, `polylog`, complex Cauchy–Schlömilch, hard floor/skip-map sums |
| 10 | Beyond live | est_time_sec above 630 s for a strong solver who knows the route (`integral-timing`), or needs Li₃/Euler-sum/Mellin-level identities | `polylog` (Li₃), `ramanujan-mellin`, Coxeter-type, research-flavoured |

## Where each competition sits

Ranges are where *most* problems of that round fall. Edges exist; outliers should be rare and deliberate.

| Competition / round | Format | Typical D | Notes |
|---|---|---|---|
| FAMAT SD Bee qualifier | written, 20 / 30 min | 1–5 (median 3) | last 2–3 problems may reach 6 |
| FAMAT SD Bee live (elims) | 90 s / problem | 1–5 | decks alternate easy/hard; ~50% ≤ 3 |
| FAMAT SD Bee final | 180 s, best of 5 | 3–6 | |
| SMT Bee qualification / live | written 27 / live 20 | 1–7 | live set mostly 3–6 |
| HS calculus tests, hardest items (BMT/SMT #10, MAΘ, old HMMT) | written | 6–8 | hints often supplied for ζ, Γ |
| HS absolute ceiling | — | 7 (8 with hint) | never needs contour, Li₂(x), G, elliptic |
| Typical US college bee (Scranton, UNT, Texas A&M, UConn) | qual / middle / final | 1–3 / 2–4 / 3–5 | "school final ≈ MIT qualifier middle" |
| Strong college bee (UF qualifier, CMU-Q finals, CMM Hard) | written + bracket | 2–8 (final 5–7) | UF hard third ≈ MIT qualifier hard |
| MIT qualifier | written, 20 / 20 min (cutoff ≈ 14/20) | 1–6 (median 4) | "spot it in 20 s or burn 2 min"; 2–4 gimmicks/year at 4–5 |
| MIT regular season | live, 2 min, groups of 4 | 3–7 (median 5) | fixed points, floor counting, reverse product rule; each qualifier solves ≈ 50% in time (2023–25) |
| MIT quarterfinal / semifinal | live, 3 / 4 min (2024+; 2 / 3 before) | 5–8 / 6–8 | QF: one named fact or two chained ideas; solved ≈ 55% / 35% of the time (2023–25) |
| MIT final | live, 5 min (4 before 2024) | 7–9 | each finalist solved ≈ 1 in 4 (2023–25); ≥1 often unsolved |
| UK Bee R1 | written, 30 / 2 h, teams | Q1–10: 1–4; Q10–20: 4–6; Q20–30: 6–9 | longest problems take 10.5–31.5 min (`integral-timing` scale) |
| UK Bee R2 group / relay | team, ~3–6 min / problem | 3–9 | relay 18–20 near the top |
| UK Bee R3 tournament | live 2.5 / 2.5 / 3 / 4 min | B1–B2: 3–6; B3–B4: 5–8 | |
| Kaizo (AoPS) qualifier / QF / SF / final | untimed sets | 3–6 / 6–8 / 7–9 / 8–10 | deliberately past live feasibility |

MIT rows follow `research/mit-integration-bee.md` (570 problems, 2010–2026); its own D column runs about 1 lower than this scale (add +1 for D ≥ 3).

## D and live solve rates (MIT 2023–2025)

On 15 rated MIT live integrals, D tracked how often top-16 qualifiers solved an integral within
its limit, but only loosely (Spearman −0.42):

| D | Integrals | Field rate (a random top-16 qualifier solves it in time) |
|---|---|---|
| 2–3 | 3 | ≈ 60% |
| 4–6 | 6 | ≈ 30% |
| 7–8 | 6 | ≈ 25% |

That is too few integrals to move any level, so the scale is unchanged. D measures insight; whether
a problem gets solved in a round depends as much on est_time_sec against the limit
(`integral-timing` → Round fit). Do not read D as a solve-rate forecast.

## Factors that move difficulty

Raise difficulty:
- **Steps**: each additional non-trivial idea (+1, max +2). Mechanical sub-steps of one technique don't count.
- **Recognition depth**: how far the cue is hidden. Visible cue → disguised cue is about +1–2.
- **Algebra load**: many-term partial fractions, surds, nested radicals to simplify (+1 when heavy).
  Mostly raises *time*; raise D only if it creates real failure risk.
- **Error-proneness**: absolute values (√(1−sin²x) = |cos x|), branch jumps, sign traps, factor-of-2 traps (+1).
- **Obscurity relative to the audience**: Γ/ζ for HS, Glasser/Poisson kernel/Li₂ for college (+1, +2 if unhinted and essential).

Lower difficulty:
- Famous chestnut the audience has surely seen (∫₀^{π/2} 1/(1+tan^{√2}x), (xᵃ−1)/ln x): −1.
- Hint supplied (Γ reflection, ζ(3) value, "use x ↦ 1/x"): −1 to −2.
- Natural limits that announce the trick (0..π/2 with sin/cos swap, −a..a with odd junk).
- Answer guessable from structure (symmetric pairing obviously gives half the interval).

## Rating procedure (do this for every problem)

1. **Solve it yourself first** along the intended route; then run the shortcut audit from
   `integral-construction` (odd/even, King, u-sub, guess-and-differentiate, CAS). **Rate the
   easiest valid route**, not the intended one.
2. **Base from the key insight**:
   - direct / read-carefully → 1
   - standard Calc II with visible cue → 2–3
   - named bee trick, visible cue → 4 (chestnut) or 5
   - less-common trick, or bee trick in disguise → 6
   - specialized constant/series machinery → 7–8
3. **Add modifiers**: +1 per extra stacked idea (max +2); +1 heavy algebra or error-prone; +1 obscurity for the audience.
   Subtract for chestnuts/hints. Clamp to 1–10; reserve 10 for "beyond live".
4. **Compare to two anchors** in `references/anchors.md`, one just below and one just above. If the
   problem is clearly harder than the upper anchor or easier than the lower one, move it.
5. **Sanity-check with the round table**: would this sit naturally in the round you intend?
   If a 5-minute brute-force route exists, cap at the level where brute force belongs (Kaizo norm).
6. Integers only are conventional; use .5 only when torn after step 4 (the schema allows floats).
7. Record the reasoning in one clause in the solution or `tags` when the rating is non-obvious.

Checklist before saving:
- [ ] rated the cheapest route, not the elegant one
- [ ] at most +2 from stacking
- [ ] compared to ≥ 2 anchors
- [ ] consistent with audience ceiling (HS ≤ 7, or 8 with hint)
- [ ] difficulty and est_time_sec set independently
- [ ] if `ibee feedback` shows perceived difficulty off by ≥ 2 across several solvers, re-rate

## Adjusting a problem to hit a target

Change one lever at a time and re-rate after each change; re-verify numerically (`ibee verify`)
after *every* edit. Construction moves live in `integral-construction`.

To raise by ~1:
- Hide the cue: apply a reverse substitution (x = tan θ, e^{−t}, 1/x) so the familiar form is not visible.
- Replace a textbook coefficient by a parameter or year number that forces the general-n pattern.
- Move limits off the "announcing" interval (e.g. King on [0,1] after x = tan θ instead of [0, π/2]).
- Scramble a constructed derivative further (common denominator, partial re-expansion).

To raise by ~2: stack a second technique whose output feeds the first (sub → King → known integral;
floor → series → ζ(2); IBP → Frullani). More than 3 stacked ideas leaves the live range.

To lower:
- Expose the cue (write the integrand already factored / with the derivative grouped).
- Use canonical limits; remove one disguise layer; give a hint for a special value.
- Split off the hard part into a known value the audience is allowed to quote.

Keep the answer clean while adjusting (`integral-construction`: choosing nice answers).
Do not raise difficulty with pure tedium; that raises time, which belongs in `integral-timing`.

## Pitfalls

- Source ratings in `research/` use different scales; convert with the table in
  `references/anchors.md` before reusing a number.
- HS bee "D2" for King's rule (FAMAT) is HS-relative; on this scale it is 4.
- Don't rate on looks. Scary-looking problems are often low D with high shock.
