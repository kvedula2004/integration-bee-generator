# Difficulty anchors (unified 1–10 scale)

Real problems from `research/`, re-rated on the unified scale in `../SKILL.md`. Answers were
numerically verified in the research notes unless marked *(key)*. Format:
**statement** · source · answer · **D** · justification.

When rating, find one anchor just below and one just above your problem.

## Converting ratings found in the research notes

The research files each used their own 1–10 scale. Do not copy their numbers directly.

| File | Their scale | Convert to unified |
|---|---|---|
| `techniques-and-construction.md` §3 | this scale (native) | as is; note its D5 King anchor is a chestnut → 4 here |
| `high-school-bees.md` §6 | HS-relative (10 = hardest HS final) | D1–3: +0 to +2 for symmetry tricks (HS "D2 King" → 4); D4–8: about +0 |
| `us-college-bees.md` §5 | MIT final = 9–10, tricks at 7–8 | mostly ±1; tricks they put at 3 (King) → 4–5 |
| `uk-and-international-bees.md` §6 | own tiers mapped to 1–10 | about +0; UK times are long because R1 is written and team-based |
| `mit-integration-bee.md` §7 | slightly compressed (King chestnut = 2, finals 6–8) | D1–2: +0 to +2 for symmetry tricks; D3–8: +1 |
| `aops-kaizo-and-community.md` §5 | compressed (MIT qual 2–3, MIT final 6–7) | 2→3–4, 4→5–6, 5→6–7, 6→7–8, 7→8, 8→9, 9–10→10 |

## D1: warm-up / trap opener

- `\int_0^1 2023x^{118}\,dx` · FAMAT SD Bee Finals 2023 #1 · `17` · **D1** · power rule; the only "work" is 2023/119.
- `\int \frac{x+\sqrt x}{1+\sqrt x}\,dx` · MIT 2025 qualifier Q1 · `\tfrac23 x^{3/2}` · **D1** · integrand cancels to √x.
- `\int_0^{2022}\{x\}\,dx` · FAMAT SD Bee Finals 2022 · `1011` · **D1** · periodicity, 2022 × ½.
- `\int_0^{\pi/4}\frac{dx}{x^2+1}` · UK Bee 2025 R1 #1 · `\tan^{-1}(\pi/4)` · **D1** · direct; the only danger is "simplifying" to π/4.

## D2: easy
- `\int_0^1\sqrt{x^2+x+\sqrt{x^2+x+\sqrt{\cdots}}}\,dx` · MIT 2026 qualifier Q12 · `\tfrac32` · **D2** · fixed point y² − y = x² + x gives y = x + 1 at once.

- `\int \sec^4 x\,dx` · SMT Bee Qual 2025 #2 · `\tan x+\tfrac13\tan^3x` · **D2** · one identity + u = tan x.
- `\int_0^{\ln\sqrt3}\frac{e^x}{e^{2x}+1}\,dx` · Scranton 2017 College R1 #4 · `\tfrac{\pi}{12}` · **D2** · u = eˣ → arctan, cue visible.
- `\int (1+2024x^{2024})e^{x^{2024}}\,dx` · UK Bee 2024 R1 #2 · `x e^{x^{2024}}` · **D2** · product-rule reverse with the derivative shown almost verbatim.
- `\int_0^1 e^{x+e^x+e^{e^x}}\,dx` · BMT 2022 Calc #3 · `e^{e^e}-e^e` · **D2** · chain-rule tower; split the exponent and it is d/dx of e^{e^{eˣ}}.

## D3: routine

- `\int_0^1 \frac{dx}{1+x^3}` · standard (techniques notes rubric) · `\tfrac{\ln2}{3}+\tfrac{\pi}{3\sqrt3}` · **D3** · partial fractions + complete the square; no insight, long (high time).
- `\int_0^1\sin(\sqrt[3]{x})\,dx` · FAMAT SD Bee Finals 2022 · `6\sin1+3\cos1-6` · **D3** · x = u³ then tabular IBP; two textbook steps.
- `\int \ln\sqrt{x^2+1}\,dx` · Scranton 2014 College Final #15 · `\tfrac x2\ln(x^2+1)-x+\arctan x` · **D3** · log rule + IBP; a typical school-bee final.
- `\int_0^2\lfloor x^2\rfloor\,dx` · standard (techniques notes) · `5-\sqrt2-\sqrt3` · **D3** · split at √1, √2, √3; arithmetic only.

## D4: recognition (one visible trick)

- `\int_0^{\pi/2}\frac{\sin x}{\sin x+\cos x}\,dx` · classic; FAMAT 2022 uses sin³/(sin³+cos³) · `\tfrac{\pi}{4}` · **D4** · textbook King on the announcing interval (chestnut).
- `\int_{-3}^{3}\frac{x^4}{1+e^{-x}}\,dx` · Caltech Math Meet 2025 Qual #3 · `\tfrac{243}{5}` · **D4** · f(x)+f(−x) = x⁴; standard pairing cue.
- `\int_0^{2\pi}\sin x\cos x\tan x\cot x\sec x\csc x\,dx` · MIT 2025 qualifier Q6 · `2\pi` · **D4** · integrand ≡ 1 where defined; recognition only.
- `\int_0^{\pi/2}\frac{dx}{2+\cos x}` · FAMAT SD Bee Finals 2023 #9 · `\tfrac{\pi}{3\sqrt3}` · **D4** · Weierstrass with nice limits; one standard tool, short finish.
- `\int_0^\infty\frac{dx}{(1+x^2)(1+x^e)}` · FAMAT SD Bee Finals 2023 #15 · `\tfrac{\pi}{4}` · **D4** · x ↦ 1/x chestnut; exponent irrelevant.

## D5: competition-standard

- `\int e^x\frac{x+1}{(x+2)^2}\,dx` · classic (techniques notes) · `\frac{e^x}{x+2}` · **D5** · product-rule reverse in disguise; must guess the F.
- `\int_0^\pi\frac{x\sin x}{1+\sin x}\,dx` · FAMAT 2022 / CMU-Q 2024 Final #1 · `\tfrac{\pi^2}{2}-\pi` · **D5** · x f(sin x) King + conjugate; trick plus a real computation.
- `\int_{-1}^{1}\frac{x^{2022}}{1+3^{\tan^{2023}x}}\,dx` · UF 2023 #19 · `\tfrac{1}{2023}` · **D5** · exp-odd pairing hidden behind a tan power.
- `\int (\cos x)^x\big(x\ln\cos x-x^2\tan x+1\big)\,dx` · SMT Bee Qual 2025 #20 · `x(\cos x)^x` · **D5** · reverse product rule with a log-derivative factor.
- `\int_0^{2\pi}\frac{dx}{(1+2^{\sin x})(1+2^{\cos x})}` · UK Bee 2024/25 R3 B1F2 #3 · `\tfrac{\pi}{2}` · **D5** · King applied twice.
- `\int_0^\infty\frac{\arctan(2022x)-\arctan x}{x}\,dx` · UF 2022 #25 · `\tfrac{\pi}{2}\ln 2022` · **D5** · visible Frullani form.

## D6: solid college
- `\int_0^{7/2}\sqrt{x+\frac{1}{\sqrt{x+\frac{1}{\sqrt{x+\cdots}}}}}\,dx` · MIT 2025 Regular Season 17 · `\tfrac{14}{3}+\ln2` · **D6** · fixed point + inverse-function integration (MIT notes: D5, 2 min).

- `\int_0^1\frac{\sqrt x-\sqrt[4]x}{\ln x}\,dx` · UF 2025 #14 · `\ln\tfrac65` · **D6** · famous Feynman family (xᵃ−xᵇ)/ln x; must know or derive.
- `\int_0^{3/2}\sqrt{1+x\sqrt{1+x\sqrt{1+\cdots}}}\,dx` · SMT Bee 2025 #10 · `\tfrac32+\ln2` · **D6** · fixed point y² = 1 + xy, then integrate via x(y).
- `\int\frac{x^2+1}{x^4+1}\,dx` · standard (techniques notes) · `\tfrac{1}{\sqrt2}\arctan\frac{x^2-1}{\sqrt2\,x}` · **D6** · reciprocal-pair trick; less common, easy to fumble.
- `\int_0^{\pi/2}\frac{x}{\tan x}\,dx` · BMT 2020 #10 = UK 2025 R1 #18 · `\tfrac{\pi}{2}\ln 2` · **D6** · IBP into the known log-sine integral.
- `\int_0^{\pi/2}\frac{\tan^{-1}(b\sin x)}{\sin x}\,dx` · UK Bee 2022 R1 #9 = 2025 R1 #10 · `\tfrac{\pi}{2}\sinh^{-1}b` · **D6** · the "teaching DUTIS" problem: obvious parameter, routine derivative integral.

## D7: hard college (two ideas, or one deep disguise)

- `\int\frac{e^{2x}(x^2+x)}{(xe^x)^4+1}\,dx` · MIT 2025 qualifier Q13 · `\tfrac12\arctan(x^2e^{2x})` · **D7** · chain recognition: see (xeˣ)′ and the square inside the quartic.
- `\int_0^\infty\frac{e^{-x}\sin x}{x}\,dx` · HMMT Feb 2007 Calc #10 · `\tfrac{\pi}{4}` · **D7** · fresh Feynman / Laplace swap; HS ceiling.
- `\int_0^1\arctan(x^2-x+1)\,dx` · Caltech Math Meet 2025 Final (Hard) #6 · `\ln 2` · **D7** · arctan complement + arctan addition + symmetry: three linked moves.
- `\int_1^2\frac{\tan^{-1}(1+x)}{x}\,dx` · UK Bee 2025 R1 #30 · `\tfrac{3\pi\ln2}{8}` · **D7** · non-obvious self-map x ↦ 2/x with an arctan identity.
- `\int_0^\infty\big(e^{-e^{-e^{e-x}}}-e^{-e^{-e^{-x}}}\big)dx` · Kaizo I QF11 · `e-1` · **D7** · shift-Frullani; one rare idea, instant once seen.

## D8: elite (named constants, specialized machinery)
- `\int_0^1\frac{\ln(1+x^2+x^3+x^4+x^5+x^6+x^7+x^9)}{x}\,dx` · MIT 2024 QF2P2 · `\tfrac{13\pi^2}{144}` · **D8** · cyclotomic factoring into ∏(1−xᵃ)^{±1}, then ∫ln(1−xᵏ)/x = −π²/(6k).

- `\int_0^1\{1/x\}\,dx` · standard (techniques notes) · `1-\gamma` · **D8** · floor split → harmonic-type sum → γ.
- `\int_0^1\ln x\,\ln(1-x)\,dx` · HMMT Feb 2008 Calc #10 · `2-\tfrac{\pi^2}{6}` · **D8** · series expansion + term integration + telescoping into ζ(2).
- `\int_0^{\pi/2}\ln(\sin^4x+\cos^4x)\,dx` · BMT 2025 Calc #10 · `\tfrac{\pi}{2}\ln\frac{3+2\sqrt2}{8}` · **D8** · identity + the ∫ln(a + b cos θ) formula.
- `\int_0^1\frac{x(x-1)}{(x+1)\ln x}\,dx` · UK Bee 2025 R1 #26 · `\ln\tfrac{4}{\pi}` · **D8** · DUTIS leading to a Wallis-product log.
- `\int_0^\pi e^{\cos(\cos x)\cosh(\sin x)}\cos[\sin(\cos x)\sinh(\sin x)]\,dx` · Kaizo I QF15 · `\pi e` · **D8** · recognize Re e^{cos(e^{ix})}, then mean-value/Fourier constant term.

## D9: Kaizo (MIT-final top, barely live)
- `\int_{-\infty}^{\infty}\Big(\big(\tfrac{1}{x-2}+\tfrac{3}{x-4}+\tfrac{5}{x-6}\big)^{-2}+1\Big)^{-1}dx` · MIT 2026 Final P5 · `9\pi` · **D9** · Boole's level-set theorem, then a standard rational integral.

- `\int_0^\infty\frac{dx}{(x+1+\lfloor2\sqrt x\rfloor)^2}` · MIT 2025 Finals P2 · `\tfrac{2\pi^2}{3}-\tfrac{73}{12}` · **D9** · non-square skip map + series to ζ(2) + bookkeeping. (techniques notes misprint the integrand as √x+1+…; this form was re-verified.)
- `\int_0^1\frac{(\tan^{-1}x)^2}{x}\,dx` · UK Bee 2021 R1 #36 · `\tfrac{\pi G}{2}-\tfrac78\zeta(3)` · **D9** · IBP + log-sine/Catalan machinery; ~12 min written.
- `\int_0^\infty e^{-x}\sin x\ln x\,dx` · Caltech Math Meet 2025 Final (Hard) #10 · `\tfrac{\pi}{8}-\tfrac{\ln2}{4}-\tfrac{\gamma}{2}` · **D9** · complex exponential + Γ′ at a complex argument.
- `\int_{-\infty}^{\infty}\sinh(\operatorname{sech}x)\cos(\tanh x)\,dx` · Kaizo I F1 · `\pi\sin1` · **D9** · tanh + i sech on the unit circle, then complexify and contour/Glasser.

## D10: beyond live

- `\int_0^1\frac{\ln^2(1+x)}{x}\,dx` · standard (techniques notes) · `\tfrac{\zeta(3)}{4}` · **D10** · needs Li₃(½) and Landen-type identities.
- `\int_0^{\pi/2}\arccos\frac{\cos x}{1+2\cos x}\,dx` · UF 2023 #27 (Coxeter) · `\tfrac{5\pi^2}{24}` · **D10** · double-integral/symmetry argument; 5+ min even knowing the route.
- `\int_0^\infty\sin\big(\tfrac{4\pi}{x}\big)\tan\big(\tfrac{\pi}{\sqrt x}\big)\tanh\big(\tfrac{\pi}{\sqrt x}\big)\,dx` · Kaizo III F15 · `\pi^3` · **D10** · Gaussian-sum kernel via residues/Fresnel; research-flavoured.

## Common misratings seen in the sources

- King's rule rated D2–3 because the setter's audience knew it: that is a chestnut adjustment, keep ≥ 4.
- Long partial fractions rated D5+: it is D3 with a long time.
- Troll openers (wrong differential, `dX`) rated high because few solved them live: they are D1 with high shock.
