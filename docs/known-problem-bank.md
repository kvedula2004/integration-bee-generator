# The known-problem bank

The bank is the harness's memory of integrals that already exist. Every new problem is compared with it, and nothing is accepted without it. `ibee X` stands for `.venv/bin/python harness/ibee.py X`.

## What is in it

90,551 different problems, as of December 2026:

| Source | Problems |
|---|---|
| Integration bee papers: MIT, UK, Florida, Scranton, SwinBee and others | 2,688 |
| Contest calculus rounds: HMMT, SMT, Mu Alpha Theta | 176 |
| Published guides and handouts | 296 |
| MIT live rounds, from the [calibration](calibration.md) data | 194 |
| Integrals quoted in `research/` and in the skills | 849 |
| NuminaMath | 2,889 |
| Math StackExchange | 83,459 |

The papers belong to their authors, so `bank/` stays on your computer. Git holds the list of sources ([`bank_sources.yaml`](../harness/bank_sources.yaml)), their checksums and the code that rebuilds the bank.

## Build or update it

```bash
ibee bank fetch     # download papers, slowly, and check them against the recorded checksums
ibee bank read      # sealed sessions transcribe them; the official answers check the transcription
ibee bank import    # scan NuminaMath, Math StackExchange, calibration/ and the notes
ibee bank build     # analyze everything and write the search index
ibee bank status    # what is there, what is missing, what could not be read
```

- Finished work is kept, so every step can be stopped and repeated.
- `import` needs `requirements-bank.txt`.
- `status` lists *unresolved* problems, which two readings transcribed differently. Both versions stay in the bank. A person can settle one: `ibee bank accept <id> --by <name> --note "<what the paper says>"`.

**A new version of the bank reopens old problems.** After a build that changes the bank, no test accepts them until `ibee check --all` has compared them again. If that finds a new possible match, a short sealed session must rule on it (`late-ruling`). So do not rebuild shortly before a test.

## Add papers

33 of the 165 listed papers are on sites that do not allow automated downloads. A person can add them:

1. Run `.venv/bin/python harness/dev/hand_downloads.py`. It writes `bank/hand-downloads.html`.
2. Open that page, follow the links and save each file under the path shown.
3. Run `ibee bank fetch`, `ibee bank read` and `ibee bank build`.

The bank counts as complete without them.

To add another source, copy an entry in `harness/bank_sources.yaml` and run the same three commands. To add a single known integral, put it in [`research/known-chestnuts.md`](../research/known-chestnuts.md), then run `ibee bank import notes` and `ibee bank build`.

## Search it

```bash
ibee bank find '\int_0^1 \frac{\ln(1+x)}{1+x^2}\,dx'    # a formula, also behind a disguise
ibee bank find --value 'pi*log(2)/8'                   # an exact value
ibee bank find --words 'floor' 'sin'                   # pieces of LaTeX
```

The search runs on your computer, so an unpublished problem goes nowhere.

## How a match is found

| Signal | What it compares | What it catches |
|---|---|---|
| Wording | the statement as text | copies, renamed variables |
| Structure | the formula with every number hidden | other coefficients, exponents, years or bounds |
| Shape | how the area under the graph is spread, in a form no substitution changes | substitutions, shifts, reflections, inversions |
| Value | the exact answer, if it is an uncommon one | what the other three miss |

| Result | Meaning |
|---|---|
| `PASS` | nothing close |
| `ADJUDICATE` | a possible match. Both reviewers must rule on it: same, disguised, same path or different |
| `BLOCK` | a known problem. The problem is dropped; nobody can argue it back in |
| `UNCHECKABLE` | the formula could not be read. This counts as a failure |

## Test it

`ibee bank exam` takes real problems from bee and contest papers, disguises them by code and counts how many are still recognized. No model is involved. *Recognized* means blocked, or shown to the reviewers for a ruling.

December 2026, engine 7, 300 problems for each seed:

| | Seed 101 | Seed 102 | Seed 103 | Required |
|---|---|---|---|---|
| Copy | 100% | 100% | 100% | 100% |
| Other numbers | 99.6% | 99.6% | 98.1% | 98% |
| Simple change | 99.6% | 98.7% | 98.9% | 98% |
| Substitution | 98.1% | 96.8% | 97.1% | 95% |
| Different problems blocked by mistake | 5.5% | 6.5% | 6.5% | at most 10% |

No check can prove that an integral was never published anywhere: the guarantee covers the bank.

Run the exam after every change to the engine: `ibee bank exam --n 300 --seed 101`, and again with other seeds. Only the owner of the project may lower a requirement. `harness/dev/quick_exam.py` is a faster version for work in progress.
