---
name: integral-shock-factor
description: The 1–5 shock scale for integration bee problems (gap between how an integral looks and how it resolves), a taxonomy of shock types, when shock suits a round, how to manufacture it deliberately, and how to avoid cheap or unfair shock. Load when setting meta.shock_factor, designing crowd-pleasers or troll openers, or reviewing a problem whose appeal depends on surprise.
---

# Integral shock factor (meta.shock_factor, integer 1–5)

> **House rules (override anything below, including real-contest data):** generated problems must
> have **elementary answers** (no G, γ, ζ(3)/odd ζ, Γ(p/q), Li, erf, Si, W, elliptic — π², √π, φ are fine),
> must print a **single integral** (never a double, triple or multiple integral, or an integral nested
> inside another's integrand; Feynman, Frullani and Fubini swaps are fine as solution routes)
> and must be **novel** (not an **exact match** of a known contest/research/exemplar problem or database
> problem: verbatim, or with only a rename, rescale, reflection or changed constant/year/bound). Real-contest material here is for calibration only. Details and enforcement:
> `integral-construction` → House rules; `ibee.py verify` runs all three checks.

Shock = the **gap between how the problem looks and how it resolves**: a monstrous integrand that
collapses, an innocent one with a deep answer, a constant nobody expected, a joke. It drives
audience delight and is **independent** of difficulty (`integral-difficulty`) and time
(`integral-timing`). A D1 troll can be S5; a D9 polylog grind can be S1.

Anchors with real problems: `references/anchors.md`.

## The scale

| S | Meaning | Audience reaction | Example |
|---|---|---|---|
| 1 | Looks as hard as it is; resolves as expected | none | ∫ x³eˣ dx; ∫₀¹ dx/(1+x³) |
| 2 | Mild surprise: tidy answer from a messy setup, or a familiar trick | nod | ∫(sec⁴x − tan⁴x) dx = 2 tan x − x |
| 3 | Clear "aha": one observation collapses visible complexity | "oh, nice" | ∫₀^{π/2} sin x/(sin x+cos x) = π/4; ∫ eˣ(x+1)/(x+2)² = eˣ/(x+2) |
| 4 | Looks impossible / non-elementary but resolves cleanly, or exotic-but-clean answer | murmurs | ∫₀^{π/2} 1/(1+tan^{√2}x) = π/4; ∫ x^{1/ln x} dx = ex |
| 5 | Absurd-looking with answer 0, 1, 2π, a year, a tiny rational; or a striking constant from an innocent integrand; or a joke that lands | laughter / gasps | MIT 2025 Q6 (six trig fns → 2π); ∫_ℝ(e^{−e^{−2x}} − e^{−e^{−x}}) dx = γ/2; ∫ 100$ d$ = 50$² + ¢ |

Rate the **first impression of a strong competitor of the audience**, not of a novice: a HS crowd
is shocked by King's rule, an MIT final crowd is not. Chestnuts lose 1 (∫ 1/(1+tan^{√2}x) is S4 for
HS/early college, S3 for open/Kaizo).

## Taxonomy of shock types (tag with `tags: [shock-<type>]`)

1. **collapse** — looks terrifying, collapses: identity collapse (six trig functions = 1), odd/King
   garbage terms, max·min = product (MIT 2025 F4), nested abs = 2026x, 9-factor ∏cos with sign counting.
2. **deep** — looks trivial, is deep: ∫₀^π arctan(1+cos x) = π·arccot√φ; ∫₀^{π/2} ln³ sin x; ∫₀^∞ Re Γ(ix).
3. **constant** — surprising answer constant: γ from a Gumbel Frullani, φ, πe, e − 1 from a shift,
   G from arccoth, π from a floor/sum.
4. **troll** — joke or read-carefully: wrong differential (∫ sin(x³) dn, ∫ 2x dX), ∫ sin²+cos² ds,
   ∫₀^a e^{iπ/2} dz = ai ("AI"), ∫₀¹ UMS dx, ∫ 100$ d$.
5. **misdirection** — the obvious route or answer is wrong, or a feature is a decoy: bound π/4 not 1,
   √(1−sin²x) = |cos x|, irrelevant exponent (tan^{√2}, x^e, x^{2017}), Weierstrass jump over [0, 5π/2],
   extra floor/ceil that breaks a telescope (MIT 2025 QF2P3).
6. **year** — year-number constructions: 2023x^{118} → 17; bounds 420..1672 → 626; x^{2024}; 2026 copies.
   Works best when the year *determines* the answer (parity, mod 3, factorization), not just decorates.
7. **infinite** — self-similar/infinite constructs: nested radicals, power towers, continued fractions,
   Viète/telescoping products, iterated functions (f_∞ = sgn), Ramanujan's radical = x + 1.
8. **callback** — reuses an earlier problem or meme with a twist (MIT 2025 F2 called back to RS Q1).

## When shock is appropriate

- **Live finals and showcase rounds**: aim for 1–2 S4–5 problems per 5-problem final; place them early
  so the joke lands before fatigue (setter practice at MIT 2025). They should still be solvable at D.
- **Live early/middle rounds**: S3–4 recognition problems are ideal (fast, decisive, fun to watch).
- **Written qualifiers**: S4–5 low-D items make great fast fillers and the UK-style trap opener (Q1–5).
  Keep trolls to ≤ 2 per 20–30 problems; a qualifier full of gotchas tests reading, not integration.
- **Tiebreakers and high-stakes deciders**: avoid trolls and convention-dependent tricks; use S1–3.
- **HS audiences**: shock via symmetry/collapse/infinite constructs; never via obscure constants.
- Target distribution for a full bee: roughly S1–2 40%, S3 30%, S4 20%, S5 10%.

## Manufacturing shock deliberately

Pick the type first, then construct (`integral-construction` has the mechanics):
- **Answer first**: decide the punchline (0, 1, π, the year, γ) and build backwards.
- **Garbage injection**: add odd terms or a King-invariant wrapper f(x)/(f(x)+f(a+b−x)) with an
  absurd f; the uglier f, the higher S, at zero cost to D.
- **Identity collapse**: write 1, x, √x or 4 sin³x in an elaborate exact form (C-identity-collapse).
- **Irrelevant parameter**: an exponent (√2, e, 2025) that provably doesn't matter.
- **Wrapper decoys**: max/min, |·|, floor of something always in [0,1), nested sums that telescope.
- **Hidden inverse pair / implicit curve** (MIT 2025 F5): two radicals that are inverses → area swap.
- **Shift-Frullani** on a tower of exponentials: monstrous look, answer = shift × (g(−∞) − g(∞)).
- **Innocent integrand, deep answer**: choose a famous evaluation (Cleo-type, ln³ sin) and present
  it with no decoration — the plainness is the shock.
- **Year that matters**: make the answer depend on the year's arithmetic (2023 ≡ 1 mod 3, 2026 = 2·1013).

## Avoiding cheap or unfair shock

Reject or rework if any of these hold:
- **Divergent / principal-value "cancellation"**: ∫₋₅⁵ x⁵ sec x "= 0" (SMT 2025; sec has poles),
  ∫₀^π dx/(tan x+1) (FAMAT 2021). Odd-symmetry kills require absolute integrability.
- **Convention-dependent punchlines**: divergent series treated as 0 (Kaizo III Q2), open problems
  in the limits (1_ℚ(e+π), UK 2023), formal manipulations ignoring domain (UK 2023 (ln ln x)^{…}).
  Allowed only in clearly-labelled joke slots, never when a result decides advancement.
- **Notation ambiguity** the grader can't adjudicate live (ln²x, sin⁻¹, ⌊x⌋/2 vs C(⌊x⌋,2)).
  Misdirection must come from mathematics, not unclear typesetting.
- **Ungradeable joke answers**: if a live host can't say yes/no in 3 s, it's not a live troll.
- **Shock by obscurity**: answer "shocking" only because it needs a fact the audience can't know.
  That is difficulty, not shock.
- **Brute-force spoils it**: if the collapse is equally fast by grinding, there is no gap; rate S ≤ 2.
- **Overuse**: three year-number gimmicks in a row stop being funny; vary types across a set.
- Always verify numerically (`ibee verify`): many published shock problems had wrong keys.

## Rating procedure

1. Look at the statement cold. Write the "expected" answer/effort a strong solver would guess.
2. Solve it. Measure the gap between guess and reality (length of expression → length of answer,
   apparent machinery → actual machinery, expected constant → actual constant).
3. Assign S from the scale; pick the type tag(s).
4. Adjust: −1 for a chestnut for this audience; −1 if brute force is as fast; +1 if the answer is a
   joke that also checks cleanly (year, "AI", 0 from a wall of symbols). Clamp to 1–5, integer.
5. Compare to two anchors in `references/anchors.md`.
6. If `ibee feedback` shows perceived shock off by ≥ 2, re-rate and note why.
