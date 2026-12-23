# Originality by technique

For inventors, judges and writers. The difficulty rater never sees this file. Counts are from 3,417 labelled problems in the
bank of real papers (December 2026); `ibee atlas` gives today's.

## Used up
| Technique | Seen | What everybody has already done | Where there is room |
|---|---|---|---|
| `u-sub` | 600 | an inner function with its derivative beside it | a substitution suggested by geometry or by a differential equation, not by a visible derivative |
| `ibp` | 227 | polynomial times ln, exp or arctan | parts chosen so that the boundary term is the whole answer; parts against a floor or a sign pattern |
| `algebraic-simplification` | 157 | factor and cancel, conjugates, logs that undo powers | an identity from another field: a determinant, a resultant, a trigonometric form of a polygon |
| `trig-identities` | 121 | double angle, sum to product, sin⁶ + cos⁶ | sums over the vertices of a polygon, identities with a period other than π/2 |
| `partial-fractions` | 116 | small distinct linear factors | a decomposition read off from interpolation or probability |
| `king-property` | 113 | h(x)/(h(x)+h(a+b−x)), x f(sin x), ln(1+tan x) | reflections of only one factor, or two reflections that generate a larger group |
| `rationalizing-sub` | 104 | one root of a linear function | a root that is one side of a right triangle that also appears elsewhere in the integrand |
| `symmetry-odd-even` | 82 | odd garbage added to an even core | a function that is odd about a hidden centre, or odd after a nonlinear change of variable |
| `floor-ceiling` | 76 | ⌊x²⌋, ⌊1/x⌋, c^(−⌊x⌋) | floors that count something: lattice points, digits, records, crossings |
| `feynman` | 69 | (xᵃ−1)/ln x, ln(1+a cos x), arctan(ax)/x | a parameter with a meaning (an angle, a speed) that the solver has to notice |

## Rare in real papers, and still elementary
`iterated-function`, `digit-expansion`, `dirichlet-kernel`, `poisson-kernel`, `orthogonality`, `min-max-piecewise`,
`functional-equation`, `telescoping-product`, `periodicity`, `cancelling-nonelementary`. Each occurs in under 15 of the 3,417.
Rare does not mean new: search first, since the few examples are famous.

## Rare pairs
Both halves are common, and the pair almost never occurs: integration by parts with radicals; partial fractions in a trigonometric
setting without tan(x/2); floors of trigonometric functions; King's property on a rational integrand; trigonometric identities
hidden in a rational function. A rare pair is a place to look, not an idea.

## Test
Say which technique the solver must spot first, and what in the printed integral makes a strong solver think of it. If the answer is
"it is the standard thing to try", the problem scores 2.
