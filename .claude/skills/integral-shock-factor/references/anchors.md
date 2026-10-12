# Shock-factor anchors

Real problems from `research/*.md`. Format: **statement** · source · answer · **S** (type) · D · why.
S is for a strong solver of that bee's audience. D is unified (`integral-difficulty`).

## S1: no gap

- `\int x^3e^x\,dx` · standard · `e^x(x^3-3x^2+6x-6)` · **S1** · D2 · looks like tabular IBP, is tabular IBP.
- `\int_0^1\frac{dx}{1+x^3}` · standard · `\tfrac{\ln2}{3}+\tfrac{\pi}{3\sqrt3}` · **S1** · D3 · partial fractions all the way.
- `\int\ln\sqrt{x^2+1}\,dx` · Scranton 2014 Final #15 · `\tfrac x2\ln(x^2+1)-x+\arctan x` · **S1** · D3 · textbook.
- `\int_0^1\frac{\ln^3x\,\ln^2(1-x)}{x}\,dx` · Kaizo III SF10 · `6\zeta(3)^2-\tfrac{\pi^6}{105}` · **S1–2** · D8 · hard, but polylog-looking integrands are expected to give ζ values.

## S2: mild surprise / familiar trick

- `\int(\sec^4x-\tan^4x)\,dx` · techniques notes · `2\tan x-x` · **S2** (collapse) · D2 · difference of squares tidies it.
- `\int_{-\infty}^{\infty}\operatorname{sech}^{100}x\,dx` · Kaizo I QF5 · `\tfrac{2^{100}}{50\binom{100}{50}}` (key was wrong by ×50) · **S2** · D5 · big exponent, standard Beta.
- `\int_0^1\frac{x^7-1}{\ln x}\,dx` · MSE classic · `\ln 8` · **S2** · D5 · Feynman chestnut.
- `\int_{-\infty}^{\infty}\left\lfloor\frac{3}{x^2+1}\right\rfloor dx` · Kaizo I Q4 · `3\sqrt2` · **S2** · D3 · floor of a bump: level sets.

## S3: clear "aha"

- `\int_0^{\pi/2}\frac{\sin x}{\sin x+\cos x}\,dx` · classic · `\tfrac{\pi}{4}` · **S3** (collapse) · D4 · King.
- `\int e^x\frac{x+1}{(x+2)^2}\,dx` · classic · `\frac{e^x}{x+2}` · **S3** · D5 · hidden eˣ(f + f′).
- `\int_0^{2025\pi}\sin^{-1}(\sin x)\,dx` · Kaizo II Q3 · `\tfrac{\pi^2}{4}` · **S3** (year) · D2 · triangle wave; full periods cancel.
- `\int_0^{2\pi}\frac{dx}{1+\sqrt{1-\sin^2x}}` · UK 2024 R1 #9 · `4` · **S3** (misdirection) · D4 · √(1−sin²) = |cos|, not cos.
- `\int_0^{2\pi}|\sin x+\tfrac12|\,dx` · MIT 2025 RS8 · `2\sqrt3+\tfrac{\pi}{3}` · **S3** (misdirection) · D3 · "obviously π" is wrong.

## S4: looks impossible, resolves cleanly

- `\int_0^{\pi/2}\frac{dx}{1+\tan^{\sqrt2}x}` · Putnam 1980 A3 · `\tfrac{\pi}{4}` · **S4** (misdirection) · D4 · exponent irrelevant (S3 for open audiences who know it).
- `\int x^{1/\ln x}\,dx` · techniques notes · `ex` · **S4** (collapse) · D2 · the integrand is the constant e.
- `\int_0^2\sqrt{x+\sqrt{x+\cdots}}\,dx` · techniques notes · `\tfrac{19}{6}` · **S4** (infinite) · D4 · fixed point.
- `\int_{420}^{1672}\frac{\sqrt{\ln(2023-x)}}{\sqrt{\ln(2023-x)}+\sqrt{\ln(x-69)}}\,dx` · UK 2023 R1 #12 · `626` · **S4** (year + collapse) · D4 · King; 420 + 1672 = 2023 + 69, meme numbers.
- `\int_{-1}^{1}\frac{dx}{e^{\sqrt[3]{x}}-1}` · Kaizo I Q6 · `-1` · **S4** (collapse) · D4 · f(x) + f(−x) = −1.
- `\int_0^\infty\frac{dx}{(1+x^2)(1+x^e)}` · FAMAT 2023 Finals #15 · `\tfrac{\pi}{4}` · **S4** (misdirection) · D4 · x ↦ 1/x; exponent irrelevant.
- `\int_0^{\pi/2}\big(e^{-x^2/\pi}+e^{-\frac{\pi}{4}\sec^2x}\big)dx` · Kaizo II SF15 · `\tfrac{\pi}{2}` · **S4–5** (constant) · D7 · two "unsolvable" halves of the polar Gaussian proof.

## S5: absurd look, punchline answer / joke that lands

- `\int_0^{2\pi}\sin x\cos x\tan x\cot x\sec x\csc x\,dx` · MIT 2025 Q6 · `2\pi` · **S5** (collapse) · D4 · wall of trig = 1.
- `\int_0^\pi\max(|2\sin x|,|2\cos2x-1|)^2\min(|\sin2x|,|\cos3x|)^2\,dx` · MIT 2025 F4 · `\pi` · **S5** (collapse) · D6 · max·min = product; designed "one step less obvious".
- `\int_0^1\frac{1+((2026+2x-x^2)^2-2)(2026+4x-4x^2)^2}{(2025+2x-x^2)(2027+2x-x^2)(2025+4x-4x^2)(2027+4x-4x^2)}\,dx` · MIT 2026 RS19 · `1` · **S5** (collapse + year) · D6 · integrand = 1 + two cancelling corrections.
- `\int_{-1}^{1}|x+|x+\cdots+|x+|x||\cdots||\,dx` (2026 x's) · MIT 2026 Q4 · `1013` · **S5** (year + infinite) · D3 · equals 2026x on [0,1], 0 on [−1,0].
- `\int_{-\infty}^{\infty}\big(e^{-e^{-2x}}-e^{-e^{-x}}\big)dx` · Kaizo II SF12 · `\tfrac{\gamma}{2}` · **S5** (constant) · D7 · Gumbel CDF Frullani produces γ.
- `\int_0^\pi\tan^{-1}(1+\cos x)\,dx` · Cambridge bee (via MSE) · `\pi\cot^{-1}\sqrt\varphi` · **S5** (deep) · D8 · golden ratio from a one-line integrand.
- `\int_0^1(\ln\ln x)^{\frac{\ln\ln x}{\ln\ln\ln x}}\,dx` · UK 2023 R1 #14 · `-1` · **S5** (collapse, formal) · D3 · base^exponent = ln x; domain-sloppy by design (joke slot only).
- `\int 100\$\,d\$` · UW 2004 Prelim #45 · `50\$^2+¢` · **S5** (troll) · D1 · "+C" as ¢.
- `\int_0^a e^{i\pi/2}\,dz` · UK 2025 R1 #4 · `ai` · **S5** (troll) · D1 · "an answer that was AI".

## Cautionary anchors (cheap or unfair shock: do not imitate)

- `\int_{-5}^{5}x^5\sec x\,dx` "= 0" · SMT Qual 2025 #3 · divergent: sec has poles in [−5, 5].
- `\int_0^{2026}\frac{dx}{1+x+x^2+\cdots}` "= ½" · Kaizo III Q2 · depends on treating a divergent series as 0.
- `\int_{\mathbf 1_{\mathbb Q}(e+\pi)}^{\mathbf 1_{\mathbb Q}(e\pi)}\cos(\pi x)\,dx` "= 0" · UK 2023 R1 #5 · rests on open problems.
- `\int_0^\pi\frac{dx}{\tan x+1}` · FAMAT 2021 Qual #16 · non-integrable singularity at 3π/4.
- `\int_0^{\pi/4}\frac{\tan^2x}{1+x^2}\,dx` "= 1/3" · MIT 2015 · no closed form; a typo turned into a "deep" problem.
