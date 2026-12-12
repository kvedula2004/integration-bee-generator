# Worked examples: complete problem YAML

These three files pass `ibee.py verify` and `ibee.py lint`. They were tested by writing them to a
scratch DB and running
`IBEE_DB=<dir> IBEE_OUT=<dir>/out .venv/bin/python harness/ibee.py verify --all`.
Copy the structure, not the problems. Each one shows a different verification shape.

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
  Write $\frac{x^2+3x+3}{(x+2)^2} = \frac{x+1}{x+2} + \frac{1}{(x+2)^2}$ and note that
  $\frac{d}{dx}\frac{x+1}{x+2} = \frac{1}{(x+2)^2}$. So the integrand is $e^x\,(f+f')$ with
  $f(x)=\frac{x+1}{x+2}$, and $\int e^x(f+f')\,dx = e^x f$.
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
  Since $4-\sin^2x$ depends only on $\sin x$, the substitution $x\mapsto\pi-x$ gives
  $I=\frac{\pi}{2}\int_0^{\pi}\frac{\sin x}{3+\cos^2x}\,dx$. With $u=\cos x$ this becomes
  $\frac{\pi}{2}\int_{-1}^{1}\frac{du}{3+u^2}=\frac{\pi}{2}\cdot\frac{2}{\sqrt3}\arctan\frac{1}{\sqrt3}
  =\frac{\pi}{\sqrt3}\cdot\frac{\pi}{6}=\frac{\pi^2}{6\sqrt3}$.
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
  inspiration: "classic x sin x/(1+cos^2 x); constant changed and denominator disguised"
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
  Put $u=x^2$, $du=2x\,dx$: $I=\frac12\int_0^4\lfloor u\rfloor\,du=\frac12(0+1+2+3)=3$.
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
`quad=3.0 answer=3.0 err=0.0`) and `checked: <date>`, and `status` moves from `draft` to
`verified`.
