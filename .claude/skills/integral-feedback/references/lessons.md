# Generation lessons from user feedback

Durable, generic preferences distilled from feedback. Read before generating. No problem statements or answers here (this file is committed; problems are private).

## Originality (user, 2026-12-22)
- **A generated final contained a real contest problem word for word.** Its author had seen the warning and explained it away. The user asked that this never happen again.
- **What counts as the same problem:** a copy, changed numbers, or any substitution, reflection, inversion or integration by parts, in every round. In finals, also the same whole solution path. In other rounds a familiar trick in a new integrand is fine.
- **Bars per problem and per batch** are enforced by code (`integral-construction` → Novelty rule).
- **What the user calls creative:** it looks impossible and one line kills it; an unexpected connection to geometry, probability, number theory or physics; a short and natural print; a rare combination of tricks.

## Disguises (reviews, Oct to Dec 2026)
- **Disguises that count as the same problem.** Reviewers rejected one of each: a textbook drill with its denominator multiplied out, a transform-table entry evaluated at one parameter value, a Beta-function classic with its root and power changed, a parametric limit with its constants fixed, and a known qualifier with its domain reflected and its exponent changed. A solver who knows the original uses the same steps, so each is only a changed constant or a rewrite.
- **Easy problems still need a bar they can meet.** An early rule also rejected any shared trick with the same answer. It turned away 32 of 38 candidates and nearly all easy problems. MIT-style qualifiers need one-idea, 60-second problems, so outside finals a familiar trick in a new integrand is allowed.

## Time (Dec 2026)
- **Inventors and writers guess about half of the time that the sealed rater measures.** Aim for a solution that takes half of the round's limit by your own clock. The idea should be hard to see and quick to finish.
- **A problem that is only too long for its round is not wasted.** It is set aside, and a batch with a longer limit can adopt it.

## Single-integral statements (user, 2026-12-10)
- **Double integrals are banned in statements**, for every audience and flavor: no ∬/∭/∫⋯∫, no dx dy or dA, no integral nested inside another's integrand, and no integrand defined through another integral. Feynman, Frullani, Fubini swaps and a Riemann sum read as a double integral stay allowed, because they live in the solution. Full rule: `integral-construction` → House rules; `ibee.py verify` reports STATEMENT FAIL.

## Getting higher novelty scores
- **The scale:** 1 is close to a known problem, 5 is a new mechanism. The bar decides what is allowed; the score records how fresh it is.
- **Novelty comes from an unusual mechanism** or a combination that forces real work, not from fresh constants on a familiar mechanism. Mechanisms that scored well: a famous series appearing as level-set measures, a 3-fold rotational symmetry hidden in a cosh, a Feynman parameter chosen so a complex square root is perfect, a new arctan identity paired by King, and resumming a series *under* the integral.
- **Short problems (2026-10-30):** a geometric reading of the integrand (polar area of a polygon), a hidden bijection or sign pattern on digits, and three-way symmetry scored highest. Identity-collapse openers scored 2 to 3.
- **Easy problems (D1–3) are the hardest to score well.** A small fact met for the first time, or a mechanism that makes the solver restructure the integral (CRT pairing residues of two coprime sawtooths, an arccos read as an inscribed angle), scores higher than a drill. Drills are allowed but score about 2.
- **Low-scoring patterns:** one-step drills dressed up, a chestnut wrapped in a symmetry that merely halves it, and two chestnuts glued by partial fractions.

## Review and verification
- **First-pass generators default to chestnuts.** Never trust the author's own novelty judgment. Reviewers find textbook, JEE and contest matches that the bank does not contain.
- **One reviewer is not enough.** Reviewers disagree: a fresh auditor once rejected 7 of 20 problems earlier reviewers had accepted. The harness requires two independent reviews.
- **Huge exponents defeat floating point.** A 2026th power once overflowed to infinity and matched unrelated problems, and a tiny integrand let a wrong antiderivative pass. The harness now returns UNSTABLE instead of a pass, so these problems use `symbolic` or `family`, with the proof doing the work.
- **`expression` blocks can miss the printed integrand.** A rewrite or smaller instance checks the formula, not the statement. Say so in `verification.note`, so reviewers can check the printed problem another way.
- **Reviewers' memory finds what the bank lacks.** In the rounds of Nov 2–6, before the bank held real papers, reviewers found 5 of the 6 duplicates by recalling the source. Add every source a review finds to `research/known-chestnuts.md`, then run `ibee bank import notes` and `ibee bank build`, so that the next round catches it.
- **Search for combined disguises.** Reflecting the domain and also changing an exponent alters both the bounds and the text, and an earlier version of the check missed exactly that. The matching engine now looks for each change, but two at once are harder: search the bank (`ibee bank find`) for the reflected or substituted form too.
- **Check the sign of every log argument.** An indefinite answer of the form ln(A/B) was rejected as flawed because A/B changes sign on the domain, so it needed ln|A/B|. The numeric check cannot catch this, because ln and ln|·| have the same derivative. Sample each log argument across the domain before writing the answer.
