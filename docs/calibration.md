# Calibration

Difficulty and time are easy to guess wrong. This page explains where the project's scales come from and how to refit them. **You do not need any of this to make problems or tests**: the fitted result is in the repository ([`harness/calibration.json`](../harness/calibration.json)).

## The two scales

- **Difficulty** runs from 1 to 10 and measures how hard the idea is to find ([`integral-difficulty`](../.claude/skills/integral-difficulty/SKILL.md)).
- **Time** is real seconds for a strong competitor of the audience in a live round ([`integral-timing`](../.claude/skills/integral-timing/SKILL.md)).

Both were adjusted to what happened at MIT: which players solved each live integral within its limit, 2023 to 2025.

## The rater

Every new problem is rated once by a sealed session that sees only the statement and the audience. Its raw numbers are then corrected:

- time: 0.19 × (raw seconds)^1.48. A raw 102 seconds becomes 180, and a raw 144 becomes 300.
- difficulty: 0.69 + 1.06 × raw difficulty.

The corrected time must fit the round's limit. If the corrected numbers are far from the author's (time by a factor of about 2.8, or difficulty by 2 or more), the problem goes back to `fix`. Then either the label changes, or a `meta.calibration_note` says why it stands.

A problem is never rated twice to get a better number.

## Where the data comes from

`harness/calib.py` builds a private dataset from the official MIT round papers and the captions of the recordings. It never downloads video. The recordings show who solved an integral, not when, so the fit uses solve rates.

The 2026 rounds were kept aside for one final test. They are never used to fit anything, shown in a skill, or used to choose an edit.

Player names are replaced by scrambled codes. `purge` deletes the captions and the list that could translate them back.

## Refit it

Install the extra packages first: `.venv/bin/pip install -r requirements-calib.txt`. Then follow `.venv/bin/python harness/calib.py status`, which names the next step. `calib X` below stands for `.venv/bin/python harness/calib.py X`.

| Stage | Commands |
|---|---|
| Collect | `calib fetch`, `calib problems`, `calib outcomes` |
| Check by hand | `calib confirm`, `calib accept`, `calib link`, `calib correct`, `calib check`, `calib spotcheck` |
| Fit the scales | `calib report`, `calib skilldata` |
| Measure the rater | `calib splits`, `calib rate`, `calib bench` |
| Fit the correction | `calib calibrate`, then `calib eval` once |
| Clean up | `calib purge` |

`calib eval` refuses a second run unless you pass `--again`, because a test that is repeated until it passes proves nothing.

## When you edit a rubric skill

The correction belongs to the exact text the rater reads: `integral-difficulty`, `integral-timing`, `integral-techniques`, `integral-shock-factor` and `integral-audience-format`. After an edit to any of them:

- If it cannot change a rating (wording, a link), record that: `calib neutral --reason "<why>"`.
- If it can, rate the training problems again and run `calib calibrate`.

Files named `originality.md` are kept from the rater, so you can edit them freely.
