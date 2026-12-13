# Timing anchors

Times are for a strong solver of the stated audience, live conditions, in **real seconds**
(calibrated on MIT 2023–2025 live results; `SKILL.md` → "Calibration and recalibration"). They are
the research notes' estimates (`research/*.md`, adjusted to this skill's definition) × 2.1, except
MIT live anchors with results, which show the model's estimate for that integral. D = unified
difficulty (`integral-difficulty`). Format: **statement** · source · answer · D · **est** · why it
takes that long.

## Worked steps × cost examples

**A. `\int_0^1 \frac{dx}{1+x^3}`** (standard; answer `\tfrac{\ln 2}{3}+\tfrac{\pi}{3\sqrt3}`, D3, college)
read 10 + recognize PF 10 + factor & setup 30 + 2 terms × 30 + log term 20 + complete square/arctan 65
+ bounds with surds 85 + write 20 + check 20 ≈ 320 s → **est 315 s**. Tedious, not hard.

**B. `\int_0^{\pi/2}\frac{dx}{1+\tan^{\sqrt2}x}`** (Putnam 1980 A3; `\tfrac{\pi}{4}`, D4, college)
read 10 + recognize King 20 + pair 10 + write 10 ≈ 50 s → **est 50 s**. Insight-only.

**C. `\int e^x\frac{x+1}{(x+2)^2}\,dx`** (classic; `\frac{e^x}{x+2}`, D5, college)
read 10 + suspect eˣ(f+f′) 30 + guess f = 1/(x+2) and differentiate 40 + write 10 ≈ 90 s → **est 90 s**.
(HS audience × 1.2 → 110 s.)

**D. `\int_0^{3/2}\sqrt{1+x\sqrt{1+x\sqrt{1+\cdots}}}\,dx`** (SMT Bee 2025 #10; `\tfrac32+\ln2`, D6, high-school)
read 20 + fixed point y² = 1 + xy 40 + inverse-function setup x = y − 1/y 65 + ∫ y dx by parts / y-limits 85
+ simplify 40 + write 20 ≈ 270 s × 1.2 (HS) ≈ 325 s → **est 330 s** (research notes: 2.5 min, before calibration). Over the FAMAT final's 180 s limit, so not a FAMAT live problem under the house rule (est ≤ L): written or practice.

**E. `\int_0^1\frac{x(x-1)}{(x+1)\ln x}\,dx`** (UK 2025 R1 #26; `\ln\frac4\pi`, D8, open)
parameter choice 125 + differentiate 30 + integrate x^a(x−1)/(x+1) as a series 190 + re-integrate in a 125
+ Wallis product recognition 125 + constant 40 ≈ 635 s live; research notes give 8 min for a written team member (before calibration).
→ **est 630 s**: at the live ceiling (fewer than ~10% would finish even a 5-minute final); natural home is a written depth paper.

## Short (≤ 65 s)

- `\int_0^{2\pi}\sin x\cos x\tan x\cot x\sec x\csc x\,dx` · MIT 2025 Q6 · `2\pi` · D4 · **10–20 s** · see the product is 1.
- `\int_0^1 2023x^{118}\,dx` · FAMAT 2023 Finals #1 · `17` · D1 · **20 s** · one division.
- `\int\frac{(x-1)^{\log(x+1)}}{(x+1)^{\log(x-1)}}\,dx` · MIT 2024 Q2 · `x` · D2 · **30 s** · a^{log b} = b^{log a}.
- `\int_0^1\sqrt{x^2+x+\sqrt{x^2+x+\cdots}}\,dx` · MIT 2026 Q12 · `\tfrac32` · D2 · **40 s** · fixed point gives y = x + 1.
- `\int_0^{\pi/2}\frac{\sin^3x}{\sin^3x+\cos^3x}\,dx` · FAMAT 2022 Finals · `\tfrac{\pi}{4}` · D4 · **40 s** · King chestnut.
- `\int x\sqrt{x\sqrt{x\cdots}}\,dx` · UF 2024 #8 · `\tfrac{x^3}{3}` · D2 · **40 s** · the radical is x.

## Medium (65–190 s): MIT-qualifier pace, FAMAT elimination pace

- `\int_0^{2\pi}\lfloor 2023\sin x\rfloor\,dx` · MIT 2023 Q8 · `-\pi` · D3 · **65 s** · ⌊y⌋ + ⌊−y⌋ = −1 a.e.
- `\int\sec^4x\,dx` · SMT Qual 2025 #2 · `\tan x+\tfrac13\tan^3x` · D2 · **40–65 s** · one identity, short writing.
- `\int_{-1}^{1}\frac{1+\cos x}{1+3^x}\,dx` · SMT 2023 Calc #6 · `1+\sin1` · D4 · **95 s** (HS) · pairing + one antiderivative.
- `\int_0^{\pi/2}\frac{dx}{2+\cos x}` · FAMAT 2023 Finals #9 · `\tfrac{\pi}{3\sqrt3}` · D4 · **125 s** (HS) · Weierstrass carried through.
- `\int_0^{\pi/2}\cos^2\big(\tfrac\pi2\cos^2(\tfrac\pi2\cos^2x)\big)dx` · MIT 2026 Q20 · `\tfrac{\pi}{4}` · D5 · **125 s** · nested King: search, not computation.
- `\int x^3e^x\,dx` · standard · `e^x(x^3-3x^2+6x-6)` · D2 · **95–125 s** · tabular writing dominates.
- `\int_0^\infty\frac{\arctan(2022x)-\arctan x}{x}\,dx` · UF 2022 #25 · `\tfrac{\pi}{2}\ln2022` · D5 · **125–190 s** · recognize Frullani, quote formula.

## Long (190 s – 6.5 min): live only where the round's limit is at least est (house rule est ≤ L), else written

- `\int_0^\pi\frac{x\sin x}{1+\sin x}\,dx` · FAMAT 2022 / CMU-Q 2024 F1 · `\tfrac{\pi^2}{2}-\pi` · D5 · **250 s** (HS) · King + conjugate + bounds.
- `\int_0^{7/2}\sqrt{x+\frac1{\sqrt{x+\frac1{\sqrt{x+\cdots}}}}}\,dx` · MIT 2025 RS17 · `\tfrac{14}{3}+\ln2` · D6 · **230 s** · fixed point + inverse function. Live: 1 of 4 qualifiers solved it in 120 s; the model's median is 230 s (80%: 155–390 s), so at 1.9 L it is a hard RS closer.
- `\int_0^\infty\frac{\lfloor x\rfloor}{1+\lfloor x\rfloor^2+\lfloor x\rfloor^4}\,dx` · UK 2024/25 R3 B1F1 #1 · `\tfrac12` · D4 · **250 s** · Sophie Germain factor + telescope.
- `\int_0^{2\pi}\frac{dx}{(1+2^{\sin x})(1+2^{\cos x})}` · UK R3 B1F2 #3 · `\tfrac{\pi}{2}` · D5 · **315 s** · two reflections in sequence.
- `\int_0^\infty\frac{\lfloor x\rfloor}{(x+1)^3}\,dx` · SMT Qual 2025 #16 · `\tfrac{\pi^2}{12}-\tfrac12` · D6 · **250 s** (HS) · floor → telescoping → ζ(2).

## Very long (6.5–10.5 min): written or practice only (over every live limit here)

- `\int\sqrt{\tan x}\,dx` · UW 2004 Prelim #16 · long arctan/log form · D6 · **510 s** · moderate insight, huge writing load; better as written.
- `\int_0^1\ln x\,\ln(1-x)\,dx` · HMMT 2008 Calc #10 · `2-\tfrac{\pi^2}{6}` · D8 · **510 s** · series + term integration + sum.
- `\int_0^\infty\frac{dx}{(x+1+\lfloor2\sqrt x\rfloor)^2}` · MIT 2025 Final P2 · `\tfrac{2\pi^2}{3}-\tfrac{73}{12}` · D9 · **540 s** · skip map + series + bookkeeping. Live: 1 of 2 finalists solved it in 300 s; the model's median is 540 s (80%: 325–870 s), 1.8 L; MIT accepts some finals going unsolved.

## Beyond live (> 10.5 min)

- `\int_0^1\frac{(\tan^{-1}x)^2}{x}\,dx` · UK 2021 R1 #36 · `\tfrac{\pi G}{2}-\tfrac78\zeta(3)` · D9 · **~25 min** written · log-sine/Catalan machinery.
- `\int_0^{\pi/2}\arccos\frac{\cos x}{1+2\cos x}\,dx` · UF 2023 #27 · `\tfrac{5\pi^2}{24}` · D10 · **10.5+ min** · Coxeter.
- Kaizo finals generally: untimed sets; treat est ≥ 750 s and format `practice`.

## Time-vs-difficulty contrast pairs

| Pair | D | est | Lesson |
|---|---|---|---|
| ∫₀^{π/2} 1/(1+tan^{√2}x) vs ∫₀¹ 1/(1+x³) | 4 vs 3 | 50 s vs 315 s | insight ≠ time |
| Kaizo I QF11 shift-Frullani vs ∫ √tan x | 7 vs 6 | 250 s vs 510 s | rare idea is quick once found |
| MIT 2025 Q6 (six trig fns) vs ∫ x³eˣ | 4 vs 2 | 20 s vs 105 s | recognition problems are fast |
