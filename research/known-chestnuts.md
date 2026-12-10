# Known chestnuts (novelty corpus supplement)

Famous textbook, JEE/Doubtnut, MSE/YouTube and contest "classics" that are NOT generated problems
and must never be reused (verbatim or disguised). This file exists so `ibee.py corpus` includes them in
`harness/known_corpus.json`. Entries marked † were found by the independent novelty reviewer to be
the true source of rejected problems. Add to this list whenever a review finds a new source.

## Algebraic / substitution drills
- † $\int \frac{x^2-1}{x^4+x^2+1}\,dx$ (u = x + 1/x)
- † $\int \frac{x^2-1}{x^4+1}\,dx$
- $\int \frac{x^2+1}{x^4+1}\,dx$
- $\int_0^\infty \frac{x^2+1}{x^4+1}\,dx$
- $\int \frac{dx}{x^4+1}$
- † $\int \frac{x^4+x^2+1}{x^2+x+1}\,dx$
- † $\int \frac{x^8+4}{x^4-2x^2+2}\,dx$
- $\int \frac{dx}{x(x^n+1)}$
- $\int \frac{dx}{\sqrt{x}+\sqrt[3]{x}}$
- $\int \sqrt{\tan x}\,dx$
- $\int \frac{dx}{1+\tan x}$
- $\int \frac{dx}{\sin x+\cos x}$
- $\int \frac{dx}{a+b\cos x}$
- $\int \sec^3 x\,dx$
- $\int \sqrt{1+\sin x}\,dx$
- $\int \frac{dx}{1+e^x}$
- $\int \frac{dx}{\sqrt{e^x-1}}$
- † $\int \frac{\sin 2x}{1+\cos^2 x}\,dx$
- † $\int \frac{\sin 2x}{\sqrt{1+\cos^2 x}}\,dx$
- $\int \frac{\sin 2x}{\sin^4 x+\cos^4 x}\,dx$
- $\int \frac{\sin x}{\sin x+\cos x}\,dx$
- † $\int \sin 2x\,\ln\cos x\,dx$
- $\int x^2 e^x\,dx$
- $\int e^x\sin x\,dx$
- $\int \ln x\,dx$
- $\int \arctan x\,dx$
- $\int x^x(1+\ln x)\,dx$

## Reverse product / quotient rule
- † $\int e^x\frac{1+x^2}{(1+x)^2}\,dx$
- † $\int e^x\left(\frac{1}{\sqrt{1+x^2}}+\frac{1-2x^2}{(1+x^2)^{5/2}}\right)dx$
- † $\int e^x\frac{x^3+x+1}{(1+x^2)^{3/2}}\,dx$
- $\int e^x\frac{x-1}{x^2}\,dx$
- $\int e^x(\tan x+\sec^2 x)\,dx$
- $\int e^x\frac{1+\sin x}{1+\cos x}\,dx$
- $\int \frac{x\cos x-\sin x}{x^2}\,dx$
- $\int \frac{\ln x-1}{\ln^2 x}\,dx$
- $\int \left(\ln\ln x+\frac{1}{\ln x}\right)dx$

## Symmetry / King
- † $\int_0^a \frac{x^s}{x^s+(a-x)^s}\,dx$
- $\int_0^{\pi/2}\frac{\sin^n x}{\sin^n x+\cos^n x}\,dx$
- $\int_0^{\pi/2}\frac{dx}{1+\tan^{\sqrt2}x}$
- † $\int_2^4 \frac{\sqrt{\ln(9-x)}}{\sqrt{\ln(9-x)}+\sqrt{\ln(x+3)}}\,dx$
- † $\int \frac{\ln x}{\ln(x-x^2)}\,dx$
- $\int_0^\pi \frac{x\sin x}{1+\cos^2 x}\,dx$
- $\int_0^{\pi/4}\ln(1+\tan x)\,dx$
- $\int_0^1\frac{\ln(1+x)}{1+x^2}\,dx$
- $\int_{-1}^{1}\frac{dx}{(1+e^x)(1+x^2)}$
- $\int_{-\pi}^{\pi}\frac{\cos^2 x}{1+a^x}\,dx$
- $\int_0^\infty\frac{dx}{(1+x^2)(1+x^a)}$
- $\int_0^{\pi/2}\ln\sin x\,dx$

## Floor / piecewise
- † $\int_0^1 \frac{dx}{\lfloor 1/x\rfloor}$
- $\int_0^1 \left\{\frac{1}{x}\right\}dx$
- † $\int_0^\infty \lfloor x\rfloor e^{-x}\,dx$
- $\int_0^2 \lfloor x^2\rfloor\,dx$
- $\int_0^\infty \frac{\lfloor x\rfloor}{e^x}\,dx$
- † $\int_0^\infty 2025^{-\lfloor x\rfloor}\,dx$
- $\int_1^\infty \frac{\{x\}}{x^2}\,dx$

## Parameters / series / special
- † $\int_0^\infty \frac{\ln(1+x^2)}{x^2(1+x^2)}\,dx$
- $\int_0^\infty \frac{\ln(1+x^2)}{1+x^2}\,dx$
- $\int_0^\infty \frac{\ln(1+a^2x^2)}{x^2}\,dx$
- $\int_0^1 \frac{x^a-1}{\ln x}\,dx$
- $\int_0^\infty \frac{e^{-ax}-e^{-bx}}{x}\,dx$
- $\int_0^\infty \frac{\arctan(ax)-\arctan(bx)}{x}\,dx$
- $\int_0^\infty \frac{\sin x}{x}\,dx$
- $\int_0^\infty \frac{\sin^2 x}{x^2}\,dx$
- † $\int_0^\infty \frac{\sin x}{x(1+\cos^2 x)}\,dx$
- $\int_0^\infty \frac{\sin x}{x(1+x^2)}\,dx$
- $\int_0^\infty \frac{x-\sin x}{x^3}\,dx$
- $\int_0^\infty e^{-x^2}\,dx$
- $\int_0^\infty \frac{x}{e^x-1}\,dx$
- $\int_0^\infty \frac{x^3}{e^x-1}\,dx$
- $\int_0^1 \frac{\ln x}{1-x}\,dx$
- $\int_0^{2\pi}\ln(5-4\cos x)\,dx$
- $\int_{-\infty}^{\infty}e^{-(x-1/x)^2}\,dx$

## Inverse functions / identities / trolls
- † $\int_0^2 2\cosh\left(\tfrac13\operatorname{arccosh}x\right)dx$
- $\int_0^1 \left(\sqrt[3]{1-x^7}-\sqrt[7]{1-x^3}\right)dx$
- $\int_0^{\pi/2}\left(\sin^2(\sin x)+\cos^2(\cos x)\right)dx$
- † $\int_0^{2024}\left(\sin^2 x+\cos^2 x\right)^{x^{2024}}dx$
- $\int \left(\cosh^2 x-\sinh^2 x\right)dx$

## Added after review round 2
- † $\int \frac{1+\ln x}{(1+x\ln x)^2}\,dx$
- † $\int \frac{x+1}{x(x+\ln x)^2}\,dx$
- † $\int \frac{(x+1)(x+\log x)^2}{x}\,dx$
- † $\int_1^{1+e} f^{-1}(x)\,dx$ with $f(x)=x+e^x$
- † $\int_{-1/2}^{1/2}\frac{dx}{(1+e^x)(1-x^2)}$
- † $\int_{1/e}^{e}\frac{\arctan x}{x}\,dx$
- † $\int_0^\infty \frac{\arctan x}{x^2+x+1}\,dx$
- $\int_0^\infty \frac{\sin x}{x}\cdot\frac{1}{1+\sin^2 x}\,dx$
- $\int_0^{\pi}\ln(5-4\cos x)\,dx$
- $\int_0^\infty \frac{1-\cos x}{x^2}\,dx$
- $\int_0^\infty \frac{\sin^3 x}{x}\,dx$
- $\int \left(\sin^2 x+\sin^2\left(x+\tfrac{\pi}{3}\right)+\sin^2\left(x-\tfrac{\pi}{3}\right)\right)dx$

## Added after review rounds of 2026-11-02 to 2026-11-06
- † $\int_0^1\int_0^1\int_0^1 \frac{dx\,dy\,dz}{(1+x^2+y^2+z^2)^2}$ (MSE; solid angle of a tesseract facet)
- † $\int \frac{dx}{\cos x\,(\sin x+\cos x)}$ (textbook/JEE drill; also set with the denominator multiplied out)
- † $\int_0^\infty e^{-\sqrt[n]{x}}\,dx$ (equals n!; CMM 2025 Qual #7 is the reflected n = 6 case)
- † $\int_0^\infty e^{-sx}\lvert\sin x\rvert\,dx$ (Laplace transform of the full-wave rectified sine)
- † $\int_0^\infty e^{-x}\lvert\sin x\rvert\,dx$ (the s = 1 case; a common MSE question)
- † $\int_0^{\pi/2}\frac{dx}{\left(\sqrt{\sin x}+\sqrt{\cos x}\right)^4}$ (MSE/JEE)
- † $\lim_{t\to0}\left(\int_0^1 \left(bx+a(1-x)\right)^t\,dx\right)^{1/t}$ for $0<a<b$ (Putnam-style limit)
- $\int \frac{x^2}{(x\sin x+\cos x)^2}\,dx$ (JEE/Doubtnut)
