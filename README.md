# Integration Bee Generator

Create original integration bee problems, check them, and turn them into printed tests or projector decks. It covers high-school bees up to MIT finals.

It runs inside [Claude Code](https://claude.com/claude-code). You say what you want; code decides the order of the steps, runs the checks and saves the results in a private database on your computer.

```
/generate-integrals 8 college mit live-middle 180s D4-6
/build-bee-test 5 problems and 3 backups from that batch, live, 3 minutes each
```

The first line fills the database with new problems. The second builds a PDF from it, with the answer key at the end.

## How it works

```mermaid
flowchart LR
  subgraph create [Create problems]
    ideas[Inventors<br/>hand in ideas] --> judge[Judge<br/>picks the best] --> write[Writers<br/>finish them] --> check[Code checks answer,<br/>rules and originality] --> rate[Rater solves it<br/>and times it] --> review[Two reviewers<br/>solve it blind]
  end
  review --> db[(Private<br/>database)]
  subgraph test [Build a test]
    select[Select] --> render[PDF or deck,<br/>key at the end]
  end
  db --> select
  bank[(Bank of about 90,000<br/>known integrals)] -.-> check
  bank -.-> review
```

The inventors, judge, writers, rater and reviewers are separate Claude sessions. Each one is sealed: it works in its own temporary folder and cannot see answers, ratings or reviews in your database.

A problem is accepted only if all of this holds:

- It prints one integral and has an elementary answer.
- Code has checked the answer. Both reviewers, who work on the problem before they see the answer, confirm it.
- It is not a known problem, a known problem with new numbers, or a known problem behind a substitution.
- It fits the time limit of its round, by its author's estimate and by the rater's.

## Set it up

You need:

- macOS with Python 3 (developed on 3.13). Linux should work but has not been tried.
- Claude Code, signed in with your Claude account. An API key is never used.
- a TeX distribution with `latexmk`, for the PDFs
- `curl`, and `pdftotext` and `pdftoppm` from Poppler
- about 4 GB of disk space for the bank

**1. Install the code.**

```bash
git clone https://github.com/kvedula2004/integration-bee-generator.git
cd integration-bee-generator
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt -r requirements-bank.txt
alias ibee='.venv/bin/python harness/ibee.py'    # the docs write `ibee` for this
```

**2. Build the bank of known problems.** Nothing can be accepted without it. Every step can be stopped and run again.

```bash
ibee bank fetch      # download the published papers
ibee bank read       # sealed sessions transcribe them (uses your Claude plan)
ibee bank import     # download and scan the open problem collections (2.4 GB)
ibee bank build      # make it searchable
ibee bank status     # what is still missing
```

**3. Teach the judge your taste.** Open Claude Code in the project folder and ask it to set up the taste pairs. You choose the more creative of two published integrals, 15 times. Five of your picks become examples for the judge; it must agree with at least 7 of the other 10.

## Make problems

In Claude Code, run `/generate-integrals` with what you want. Claude asks for anything you leave out:

| | Choices |
|---|---|
| How many | 1 to 50 |
| Audience | high-school, college, open |
| Style | mit, uk, famat, hs-contest, college-generic, kaizo, classic |
| Round | written-qualifier, live-early, live-middle, live-final, tiebreaker, practice |
| Time limit per integral | in seconds |
| Difficulty | a range on a scale of 1 to 10 |

Then let it run. If it stops, because you closed the session or reached a usage limit, say "continue": the database knows which step is next. When it finishes you get a table of the new problems without answers.

More: [Creating problems](docs/creating-problems.md)

## Build a test

Run `/build-bee-test` and describe the test. It uses only accepted problems, never writes new ones, and tells you if the database cannot fill the test.

- **Written test:** a numbered problem list.
- **Live round:** a projector deck, one integral per page, with backups after the main problems.
- **Calibration sheet:** problems with a blind rating form, to try them on people.

The PDF is saved in `tests_out/<name>/`. Claude asks whether the test will really be used before it marks the problems as used.

More: [Building tests](docs/building-tests.md)

## Give feedback

Tell Claude what you think ("problem 3 was too easy", "I love number 7") or how a test went. The `integral-feedback` skill saves it with the problem, corrects the difficulty and time, and keeps general lessons for the next batch.

More: [Feedback](docs/feedback.md)

## Cost and running time

All sessions run on your Claude plan and count toward its usage limits. There is no separate bill. At list prices, these jobs would have cost:

| Job | Sealed sessions | List price |
|---|---|---|
| Reading 132 papers into the bank, once | 251 | about $41 |
| A 20-problem qualifier and a 10-problem final together, with every retry | 245 | about $141 |

The session you talk to is not included. A job of this size can reach a usage limit and pause until it resets. Nothing finished is lost.

## How well copies are caught

`ibee bank exam` disguises real competition problems by code and counts how many the matching engine still recognizes. *Recognized* means blocked outright, or put in front of both reviewers, who must rule on it. Results on three samples of 300 problems (December 2026):

| Disguise | Recognized | Required |
|---|---|---|
| Copy | 100% | 100% |
| Other numbers | 98.1–99.6% | 98% |
| Simple change, such as a rescale or reflection | 98.7–99.6% | 98% |
| Substitution | 96.8–98.1% | 95% |

No check can prove that an integral was never published anywhere: the guarantee covers the bank.

More: [The known-problem bank](docs/known-problem-bank.md)

## What stays private

The repository is public, but these folders are not in it. Git ignores them, and a hook refuses to add them.

| Folder | Contents |
|---|---|
| `problems/`, `problems_archive/` | your problems, with answers and reviews |
| `tests_out/` | the PDFs |
| `bank/` | published papers and the known problems read from them |
| `calibration/` | the data behind the difficulty scale |

They exist only on your computer, so back them up yourself. New problems are never sent to a search engine.

## All documentation

| Page | For |
|---|---|
| [Creating problems](docs/creating-problems.md) | every step of a batch, and what to do when it runs short |
| [Building tests](docs/building-tests.md) | the test file, the three kinds of PDF, marking a test as used |
| [Feedback](docs/feedback.md) | recording reactions and results |
| [The known-problem bank](docs/known-problem-bank.md) | sources, matching, adding papers |
| [Calibration](docs/calibration.md) | where the difficulty and time scales come from |
| [Troubleshooting](docs/troubleshooting.md) | what each message means and what to do |
| [Decisions](docs/decisions.md) | the rules, when they were made, and why |
| [harness/README.md](harness/README.md) | every command, the file formats, tests, changing the code |
| [research/README.md](research/README.md) | notes on real bees |
| [CLAUDE.md](CLAUDE.md) | the rules Claude follows in this project |
