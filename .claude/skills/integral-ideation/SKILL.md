---
name: integral-ideation
description: How to come up with original integration bee problems before writing them - where ideas come from, the moves that turn a structure into an integral, how to test whether an idea is new, and the clichés to avoid. Load when inventing, judging or improving ideas for integrals, or when a batch keeps failing on originality.
---

# Inventing integrals

**Framework: question creation** (a reference skill). Problems in a batch are invented by sealed sessions that `ibee ideate` starts; this page is what they read. It is also the page to improve when reviewers keep scoring problems at 2.

## Why most new integrals are old
Nearly all unoriginal problems are made the same way: take an integral you know, then hide it with a substitution, a new constant or a reflection. The result has the old solution, so it is the old problem. The matching engine is built to undo exactly these disguises, and a contestant undoes them too.

So never start from an integral. Start from something that is true for a reason, and let the integral be the question that the reason answers.

## Four ways in
1. **A quantity with two descriptions.** An area, time, probability or count that can be computed in two ways. Print the ugly way. The solution is to notice the other.
2. **A structure with a symmetry of its own.** Not x → a+b−x, which everyone tries. A map of order 3, an involution such as x → (1−x)/(1+x) that acts on only part of the integrand, a function paired with its inverse, a measure-preserving map.
3. **An exact derivative nobody would guess.** Differentiate something natural in its own world (a product of three different things, a ratio, a composition), then look at what is left after honest simplification. Keep it only if the pieces have separate lives, so that the solver has a reason to look for the whole.
4. **A function known only by a property.** An implicit equation, a differential equation, a functional equation, a recurrence, a digit rule. The integral uses the property and never needs a formula.

## Moves that make an idea your own
- **Cross two worlds.** Take the mechanism from one subject and the setting from another where it is rarely seen. `ibee atlas` lists pairs that are rare in real papers although both halves are common.
- **Break the standard route on purpose**, then check that the new route is still short.
- **Ask the inverse question.** Integrate the inverse function, the reciprocal, the conjugate, the complementary event.
- **Go one level up.** Replace a number by the quantity it stands for (a bound that solves an equation, an exponent that is a count).
- **Remove, do not add.** If a term can go and the idea survives, take it out. Clutter reads as disguise.
- **Move the difficulty from computing to seeing.** If the longest part of the solution is algebra, the idea is not finished.

## Is it new? Four questions
1. **The path test.** Write the solution as three or four verbs ("reflect, add, substitute, read off arctan"). If you can name a famous problem with the same verbs in the same order, it is that problem.
2. **The numbers test.** Change every constant. If nothing interesting is left, the constants were the idea.
3. **The first-step test.** Do the natural first step, then search for what you get. Known problems hide one step away.
4. **The stranger test.** Would someone who knows every famous integral have an advantage? If so, it is still too close to one.

## Clichés
These are fine as a step, never as the idea:
- King's property on `f(sin x)/(f(sin x) + f(cos x))`, or on `1/(1 + tan^n x)`, with any exponent.
- `1/(1 + e^x)` or `1/(1 + a^{odd})` times an even function on a symmetric interval.
- `ln(1 + tan x)` on [0, π/4], or `ln(1+x)/(1+x²)`, under any substitution.
- Dividing `x² ± 1` over a quartic by x² to use x ± 1/x.
- `e^x (f + f')`, and the quotient rule read backwards with one factor e^x.
- Frullani with a new pair of constants; `x^a − x^b` over `ln x`.
- Completing a square under one root, or a triangle substitution with new numbers.
- `x^x (1 + ln x)` and its relatives.
- A year in an exponent, when the year does nothing.
- A floor of a simple function summed as a geometric series.
- An odd function on a symmetric interval behind a scary formula.

## What scores 4 or 5
Reviewers compare the whole solution with the nearest known problems. A 4 needs a combination that forces a new route, not a new coat; a 5 needs a mechanism they have not met. What earned high scores tends to be short to print, impossible by the first method anyone tries, and explained in one sentence afterwards.

Difficulty is separate from originality. An easy qualifier problem can be new: a clean identity from geometry or counting, met for the first time, solved in forty seconds.
