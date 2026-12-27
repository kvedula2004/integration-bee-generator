# Decisions

The rules the project follows, when they were set, and why. The owner of the project made each one. Claude may not relax any of them on its own.

| Date | Decision | Why |
|---|---|---|
| 2026-10-11 | Problems, tests and answers stay on the owner's computer, never on GitHub. | They may be used in real contests. |
| 2026-10-12 | Answers are elementary: no special functions or exotic constants, at any level. | Hard problems should have hard routes, not obscure answers. |
| 2026-10-12 | Two independent reviews before a problem counts as done. | One reviewer missed copies that another found. |
| 2026-11-01 | Creating problems and building tests are separate. Only the database connects them. | Reviews had been driven by the needs of one test, and other problems were left half-reviewed. |
| 2026-12-10 | A statement prints one integral. Double integrals are allowed only in solutions. | House style. |
| 2026-12-10 | Code decides the order of the steps and guards every gate. | A rule in a prompt can be skipped. |
| 2026-12-10 | Reviews come from sealed sessions on the Claude Code login. No API key. | Reviewers must not see the answer or each other's work, and there should be no second bill. |
| 2026-12-12 | Every batch gets an explicit spec. No defaults. | A guessed time limit produced problems that did not fit their round. |
| 2026-12-12 | Times are real seconds, adjusted to MIT solve rates. | Earlier estimates were too short. |
| 2026-12-12 | A label that is far from the rater's figure must be corrected or explained. | Nothing had checked the author's own labels. |
| 2026-12-12 | Solutions are written for a reader: the key idea, then numbered steps. | Earlier ones were too terse to follow. |
| 2026-12-13 | The rater's corrected time must fit the round's limit too. | Authors' estimates alone let long problems through. |
| 2026-12-22 | No known problem in any disguise: no copies, no new numbers, no substitutions. In finals, not even the same solution path. | A generated final contained a published problem word for word. This replaced a softer rule from 2026-10-30. |
| 2026-12-22 | Every problem is compared with a bank of published problems, and nobody can explain a match away. | The author of that problem had seen a warning and dismissed it. |
| 2026-12-22 | New problems are never sent to a search engine. | They would no longer be private. |
| 2026-12-22 | Problems start from an idea, chosen in a contest between sealed inventors, and are written in fresh sessions. | A session that has read many integrals repeats them. |
| 2026-12-22 | Minimum originality scores for each problem, batch and test ([the table](creating-problems.md#how-original-is-original-enough)). | An unenforced target was never met. |
| 2026-12-22 | The rating comes before the reviews. | A problem that is too long should not cost two reviews. |
| 2026-12-22 | A disguised known problem is hidden in every batch of three or more. | It shows whether the reviewers are paying attention. |
| 2026-12-23 | The bank uses published sources only. Papers on sites that do not allow automated downloads are left to a person. | Respect for the sites' rules. |
| 2026-12-23 | Both reviewers' scores must reach the minimum. Rounds between qualifier and final use the qualifier's bar. | One generous score should not carry a problem. |
| 2026-12-24 | The owner may waive the average originality for one named batch or test. The minimum for each problem stays. | A small set can miss an average although every problem is good. |
| 2026-12-24 | A problem set aside only for its length may be reused in a longer round. | It was sound, just too long. |
| 2026-12-24 | When a batch runs short: reuse, try once more, then ask ([details](creating-problems.md#when-a-batch-runs-short)). | It avoids both endless retries and needless interruptions. |
| 2026-12-24 | A written qualifier holds 1.25 to 1.7 times as much work as its time limit, by the rater's clock. | Two skills gave different figures. This one matches the ready-made test plans. |
| 2026-12-24 | In a live round the slides may show a shorter clock than the ceiling for a problem, if the owner chooses it. | In real early rounds a strong player finishes about half of the problems. |
| 2026-12-24 | A long run can pause before a usage window is full and go on after the reset. | Nothing is cut off midway, and the owner keeps some usage. |
| 2026-12-24 | A test compares the documentation with the code. | Pages had named commands and steps that no longer existed. |
| 2026-12-26 | In a bracket round, every match numbers its problems from 1. | Players and moderators think in matches, not in one long list. |
| 2026-12-27 | The owner decides for each test whether its backups are marked as used along with the main problems. | An event may show them all, or none. |

To change a decision, add a row and update the rule in [CLAUDE.md](../CLAUDE.md), the skill that explains it, and the code that enforces it.
