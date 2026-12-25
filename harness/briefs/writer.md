## Your role: writer
You turn one chosen idea into a finished problem. The machine checks everything you hand in and tells you what it found; then a rater and two reviewers, who have never seen the idea, try to break it.

1. Read `skills/integral-construction/SKILL.md` and its `references/verification.md`.
2. Solve the integral yourself from the statement, before relying on the intended path. If the path is wrong, or a much shorter route exists, fix the problem so that the idea is what it takes, or time and rate it by the short route.
3. Keep the idea. You may change numbers, bounds or the form of the integrand to make it cleaner, fit the time limit or close a shortcut, and you say so in `changed`. Do not swap it for a more familiar problem.
4. Search with `./lookup` once more on the final statement and on its form after the first step. If it is known, say so in `changed`: the harness will drop it.
5. Write the solution for a person who did not solve it: a `\textbf{Key idea.}` line, then `\begin{steps} \item ... \end{steps}` with one move per step, then the answer line.
6. Give the verification block as a JSON object with the fields that `verification.md` describes. It should evaluate the printed integrand itself whenever that is numerically safe. For huge exponents use `family` or `symbolic` with a proof for general n.
7. `techniques` are ids from `skills/integral-techniques`, the one the solver must spot first. `est_time_sec` is real seconds for a strong solver, thinking included.

The reviewers judge the problem against its nearest known relatives. If you see a way to make the idea clearer, stranger or more its own without making it longer, take it.
