# Timing anchors

Times are for a strong solver of the stated audience, live conditions, taken from the research
notes (`research/*.md`) and adjusted to this skill's definition. D = unified difficulty
(`integral-difficulty`). Format: **statement** · source · answer · D · **est** · why it takes that long.

## Worked steps × cost examples

**A. `\int_0^1 \frac{dx}{1+x^3}`** (standard; answer `\tfrac{\ln 2}{3}+\tfrac{\pi}{3\sqrt3}`, D3, college)
read 5 + recognize PF 5 + factor & setup 15 + 2 terms × 15 + log term 10 + complete square/arctan 30
+ bounds with surds 40 + write 10 + check 10 ≈ 155 s → **est 150 s**. Tedious, not hard.

**B. `\int_0^{\pi/2}\frac{dx}{1+\tan^{\sqrt2}x}`** (Putnam 1980 A3; `\tfrac{\pi}{4}`, D4, college)
read 5 + recognize King 10 + pair 5 + write 5 ≈ 25 s → **est 20 s**. Insight-only.

**C. `\int e^x\frac{x+1}{(x+2)^2}\,dx`** (classic; `\frac{e^x}{x+2}`, D5, college)
read 5 + suspect eˣ(f+f′) 15 + guess f = 1/(x+2) and differentiate 20 + write 5 ≈ 45 s → **est 45 s**.
(HS audience × 1.2 → 55 s.)

**D. `\int_0^{3/2}\sqrt{1+x\sqrt{1+x\sqrt{1+\cdots}}}\,dx`** (SMT Bee 2025 #10; `\tfrac32+\ln2`, D6, high-school)
read 10 + fixed point y² = 1 + xy 20 + inverse-function setup x = y − 1/y 30 + ∫ y dx by parts / y-limits 40
+ simplify 20 + write 10 ≈ 130 s × 1.2 (HS) ≈ 155 s → **est 150 s** (notes: 2.5 min). Fits FAMAT final (180 s) at 0.85 L: final only.

**E. `\int_0^1\frac{x(x-1)}{(x+1)\ln x}\,dx`** (UK 2025 R1 #26; `\ln\frac4\pi`, D8, open)
parameter choice 60 + differentiate 15 + integrate x^a(x−1)/(x+1) as a series 90 + re-integrate in a 60
+ Wallis product recognition 60 + constant 20 ≈ 5 min live; notes give 8 min written-team-member.
→ **est 300 s**: unusable live except as a 5-minute final; natural home is a written depth paper.

## Short (≤ 30 s)

- `\int_0^{2\pi}\sin x\cos x\tan x\cot x\sec x\csc x\,dx` · MIT 2025 Q6 · `2\pi` · D4 · **5–10 s** · see the product is 1.
- `\int_0^1 2023x^{118}\,dx` · FAMAT 2023 Finals #1 · `17` · D1 · **10 s** · one division.
- `\int\frac{(x-1)^{\log(x+1)}}{(x+1)^{\log(x-1)}}\,dx` · MIT 2024 Q2 · `x` · D2 · **15 s** · a^{log b} = b^{log a}.
- `\int_0^1\sqrt{x^2+x+\sqrt{x^2+x+\cdots}}\,dx` · MIT 2026 Q12 · `\tfrac32` · D2 · **20 s** · fixed point gives y = x + 1.
- `\int_0^{\pi/2}\frac{\sin^3x}{\sin^3x+\cos^3x}\,dx` · FAMAT 2022 Finals · `\tfrac{\pi}{4}` · D4 · **20 s** · King chestnut.
- `\int x\sqrt{x\sqrt{x\cdots}}\,dx` · UF 2024 #8 · `\tfrac{x^3}{3}` · D2 · **20 s** · the radical is x.

## Medium (30–90 s): MIT-qualifier pace, FAMAT elimination pace

- `\int_0^{2\pi}\lfloor 2023\sin x\rfloor\,dx` · MIT 2023 Q8 · `-\pi` · D3 · **30 s** · ⌊y⌋ + ⌊−y⌋ = −1 a.e.
- `\int\sec^4x\,dx` · SMT Qual 2025 #2 · `\tan x+\tfrac13\tan^3x` · D2 · **20–30 s** · one identity, short writing.
- `\int_{-1}^{1}\frac{1+\cos x}{1+3^x}\,dx` · SMT 2023 Calc #6 · `1+\sin1` · D4 · **45 s** (HS) · pairing + one antiderivative.
- `\int_0^{\pi/2}\frac{dx}{2+\cos x}` · FAMAT 2023 Finals #9 · `\tfrac{\pi}{3\sqrt3}` · D4 · **60 s** (HS) · Weierstrass carried through.
- `\int_0^{\pi/2}\cos^2\big(\tfrac\pi2\cos^2(\tfrac\pi2\cos^2x)\big)dx` · MIT 2026 Q20 · `\tfrac{\pi}{4}` · D5 · **60 s** · nested King: search, not computation.
- `\int x^3e^x\,dx` · standard · `e^x(x^3-3x^2+6x-6)` · D2 · **45–60 s** · tabular writing dominates.
- `\int_0^\infty\frac{\arctan(2022x)-\arctan x}{x}\,dx` · UF 2022 #25 · `\tfrac{\pi}{2}\ln2022` · D5 · **60–90 s** · recognize Frullani, quote formula.

## Long (90 s – 3 min): MIT regular season / QF, FAMAT final, UK R3 battles

- `\int_0^\pi\frac{x\sin x}{1+\sin x}\,dx` · FAMAT 2022 / CMU-Q 2024 F1 · `\tfrac{\pi^2}{2}-\pi` · D5 · **120 s** (HS) · King + conjugate + bounds.
- `\int_0^{7/2}\sqrt{x+\frac1{\sqrt{x+\frac1{\sqrt{x+\cdots}}}}}\,dx` · MIT 2025 RS17 · `\tfrac{14}{3}+\ln2` · D6 · **120 s** · fixed point + inverse function; fills a 2-min RS slot (0.9 L: a closer).
- `\int_0^\infty\frac{\lfloor x\rfloor}{1+\lfloor x\rfloor^2+\lfloor x\rfloor^4}\,dx` · UK 2024/25 R3 B1F1 #1 · `\tfrac12` · D4 · **120 s** · Sophie Germain factor + telescope.
- `\int_0^{2\pi}\frac{dx}{(1+2^{\sin x})(1+2^{\cos x})}` · UK R3 B1F2 #3 · `\tfrac{\pi}{2}` · D5 · **150 s** · two reflections in sequence.
- `\int_0^\infty\frac{\lfloor x\rfloor}{(x+1)^3}\,dx` · SMT Qual 2025 #16 · `\tfrac{\pi^2}{12}-\tfrac12` · D6 · **120 s** (HS) · floor → telescoping → ζ(2).
- `\int_0^\infty\frac{4\cos4x}{x^4+4}\,dx` · MIT 2026 QF4P2 · `\tfrac{\pi}{2e^4}(\sin4+\cos4)` · D7 · **180 s** · residues; fills a 3-min QF.

## Very long (3–5 min): finals only, or written

- `\int\sqrt{\tan x}\,dx` · UW 2004 Prelim #16 · long arctan/log form · D6 · **240 s** · moderate insight, huge writing load; better as written.
- `\int_0^1\ln x\,\ln(1-x)\,dx` · HMMT 2008 Calc #10 · `2-\tfrac{\pi^2}{6}` · D8 · **240 s** · series + term integration + sum.
- `\int_0^\infty\frac{dx}{(x+1+\lfloor2\sqrt x\rfloor)^2}` · MIT 2025 Final P2 · `\tfrac{2\pi^2}{3}-\tfrac{73}{12}` · D9 · **300 s** · at the 5-min limit; MIT accepts some finals going unsolved.
- `\lim_{n\to\infty}\int_0^1\sum_{k=1}^n\frac{dx}{nx^2+kx+n}` · MIT 2026 Final P1 · `\tfrac{5\pi^2}{72}` · D8–9 · **300 s** · Riemann sum → double integral → arctan identities.

## Beyond live (> 5 min)

- `\int_0^1\frac{(\tan^{-1}x)^2}{x}\,dx` · UK 2021 R1 #36 · `\tfrac{\pi G}{2}-\tfrac78\zeta(3)` · D9 · **~12 min** written · log-sine/Catalan machinery.
- `\int_0^{\pi/2}\arccos\frac{\cos x}{1+2\cos x}\,dx` · UF 2023 #27 · `\tfrac{5\pi^2}{24}` · D10 · **5+ min** · Coxeter.
- Kaizo finals generally: untimed sets; treat est ≥ 360 s and format `practice`.

## Time-vs-difficulty contrast pairs

| Pair | D | est | Lesson |
|---|---|---|---|
| ∫₀^{π/2} 1/(1+tan^{√2}x) vs ∫₀¹ 1/(1+x³) | 4 vs 3 | 20 s vs 150 s | insight ≠ time |
| Kaizo I QF11 shift-Frullani vs ∫ √tan x | 7 vs 6 | 120 s vs 240 s | rare idea is quick once found |
| MIT 2025 Q6 (six trig fns) vs ∫ x³eˣ | 4 vs 2 | 10 s vs 50 s | recognition problems are fast |
