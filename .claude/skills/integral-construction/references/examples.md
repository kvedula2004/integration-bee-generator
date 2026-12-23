# Worked examples: complete problem YAML

These three files pass the answer, statement and elementary checks of `ibee.py verify`, and
`ibee.py lint` with no warnings, and they render in all three templates. They were tested by
writing them to a scratch DB and running
`IBEE_DB=<dir> IBEE_OUT=<dir>/out .venv/bin/python harness/ibee.py verify --all`.
Copy the structure, not the problems. Each one shows a different verification shape, and each
solution uses the readable format (`SKILL.md` → Writing the solution).

---

## 1. High-school indefinite (reverse product rule)

Built by `C-differentiate-answer`. Pick F = eˣ(x+1)/(x+2) and differentiate:
F′ = eˣ[(x+1)/(x+2) + 1/(x+2)²] = eˣ(x²+3x+3)/(x+2)². The common denominator hides the f + f′ split.
The domain [0, 3] avoids the pole at x = −2.

```yaml
id: ib-0001
created: 2026-10-11
status: draft
kind: indefinite
statement: |-
  \int \frac{e^{x}\left(x^{2}+3x+3\right)}{(x+2)^{2}}\,dx
answer: |-
  \frac{(x+1)e^{x}}{x+2}
solution: |-
  \textbf{Key idea.} The integrand is $e^x$ times a function plus its own derivative, and
  $\frac{d}{dx}\big(e^x f(x)\big)=e^x\big(f(x)+f'(x)\big)$.
  \begin{steps}
  \item Split the rational part by writing the numerator as $(x+1)(x+2)+1$:
  \[ \frac{x^2+3x+3}{(x+2)^2}=\frac{x+1}{x+2}+\frac{1}{(x+2)^2}. \]
  \item Let $f(x)=\frac{x+1}{x+2}=1-\frac{1}{x+2}$. Then
  \[ f'(x)=\frac{1}{(x+2)^2}, \]
  which is exactly the second piece, so the integrand is $e^x\big(f(x)+f'(x)\big)$.
  \item By the product rule, $e^x\big(f+f'\big)$ is the derivative of $e^x f$, so
  \[ \int e^x\big(f(x)+f'(x)\big)\,dx=e^x f(x)+C. \]
  \end{steps}
  So the integral is $\dfrac{(x+1)e^x}{x+2}+C$.
verification:
  method: indefinite
  var: x
  integrand: "exp(x)*(x**2 + 3*x + 3)/(x + 2)**2"
  antiderivative: "exp(x)*(x + 1)/(x + 2)"
  domain: ["0", "3"]
  status: unverified
meta:
  audience: high-school
  difficulty: 4
  est_time_sec: 125
  techniques: [product-rule-reverse, add-subtract-split]
  flavor: [hs-contest, famat]
  format: [live-middle, written-qualifier]
  shock_factor: 3
  answer_form: elementary-fn
  tags: [construction:C-differentiate-answer]
  inspiration: "e^x(f+f') family; F = e^x (x+1)/(x+2) chosen fresh"
feedback: []
```

---

## 2. College definite (x·f(sin x) reflection, disguised denominator)

Built by `C-symmetry-injection` on top of the classic x sin x/(1+cos²x). The constant changed
from 1 to 3, and 3 + cos²x is rewritten as 4 − sin²x, so the "function of sin x" structure is
visible but the u = cos x finish is not. Shortcut audit: there is no elementary antiderivative
because of the x factor, so the reflection is required.

```yaml
id: ib-0002
created: 2026-10-11
status: draft
kind: definite
statement: |-
  \int_{0}^{\pi} \frac{x\sin x}{4-\sin^{2}x}\,dx
answer: |-
  \frac{\pi^{2}}{6\sqrt{3}}
solution: |-
  \textbf{Key idea.} Everything except the factor $x$ depends only on $\sin x$, which is unchanged
  by $x\mapsto\pi-x$; so $x$ can be replaced by its average value $\pi/2$.
  \begin{steps}
  \item Call the integral $I$. Substituting $x\mapsto\pi-x$ gives
  \[ I=\int_0^{\pi}\frac{(\pi-x)\sin x}{4-\sin^2x}\,dx. \]
  \item Add this to the original; the $x$ terms cancel:
  \[ 2I=\pi\int_0^{\pi}\frac{\sin x}{4-\sin^2x}\,dx. \]
  Since $4-\sin^2x=3+\cos^2x$, this says
  \[ I=\frac{\pi}{2}\int_0^{\pi}\frac{\sin x}{3+\cos^2x}\,dx. \]
  \item Put $u=\cos x$, so $du=-\sin x\,dx$, and the bounds $0,\pi$ become $1,-1$:
  \[ \int_0^{\pi}\frac{\sin x}{3+\cos^2x}\,dx=\int_{-1}^{1}\frac{du}{3+u^2}=\frac{2}{\sqrt3}\arctan\frac{1}{\sqrt3}=\frac{\pi}{3\sqrt3}. \]
  \item Multiply by $\frac{\pi}{2}$.
  \end{steps}
  So $I=\dfrac{\pi^2}{6\sqrt3}$.
verification:
  method: definite
  var: x
  integrand: "x*sin(x)/(4 - sin(x)**2)"
  lower: "0"
  upper: "pi"
  answer: "pi**2/(6*sqrt(3))"
  status: unverified
meta:
  audience: college
  difficulty: 6
  est_time_sec: 250
  techniques: [x-f-sin-x, u-sub]
  flavor: [mit, college-generic]
  format: [live-middle]
  shock_factor: 2
  answer_form: pi-sqrt
  tags: [construction:C-symmetry-injection]
  inspiration: "public classic, kept here only to show the file format; as a new problem it would be blocked"
feedback: []
```

---

## 3. Floor with breakpoints

Built by `C-discrete-piecewise`. The factor x is exactly the derivative needed for u = x², so the
floor sum is 0+1+2+3. List the jumps of ⌊x²⌋ inside (0, 2) as `breakpoints`, in ascending order.
Without them, quad on ⌊x²⌋ is off by about 7e−4 and the check fails.

```yaml
id: ib-0003
created: 2026-10-11
status: draft
kind: definite
statement: |-
  \int_{0}^{2} x\left\lfloor x^{2}\right\rfloor\,dx
answer: |-
  3
solution: |-
  \textbf{Key idea.} The factor $x$ is half the derivative of $x^2$, so $u=x^2$ turns the floor of
  a square into a plain floor, which is constant on each unit interval.
  \begin{steps}
  \item Put $u=x^2$, so $du=2x\,dx$; the bounds $0,2$ become $0,4$:
  \[ I=\frac12\int_0^4\lfloor u\rfloor\,du. \]
  \item On $[k,k+1)$ the floor equals $k$, so each unit interval contributes $k$:
  \[ \int_0^4\lfloor u\rfloor\,du=0+1+2+3=6. \]
  \end{steps}
  So $I=3$.
verification:
  method: definite
  var: x
  integrand: "x*floor(x**2)"
  lower: "0"
  upper: "2"
  breakpoints: ["1", "sqrt(2)", "sqrt(3)"]
  answer: "3"
  status: unverified
meta:
  audience: open
  difficulty: 3
  est_time_sec: 65
  techniques: [floor-ceiling, u-sub]
  flavor: [hs-contest, college-generic]
  format: [live-early, written-qualifier]
  shock_factor: 3
  answer_form: rational
  tags: [construction:C-discrete-piecewise]
  inspiration: ""
feedback: []
```

After `verify`, each file gains `verification.status: pass`, a `message` (e.g.
`quad=3.0 answer=3.0 err=0.0`) and `checked: <date>`. `status` stays `draft` until both sealed
reviews and the difficulty rating are in; then `verify` moves it to `verified`.
