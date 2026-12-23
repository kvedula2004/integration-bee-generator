"""Shared test support: run the real ibee CLI against a throwaway database.

IBEE_DB, IBEE_ARCHIVE and IBEE_OUT point at a temporary directory for every test, so the private
database (problems/) is never touched.
"""
from __future__ import annotations

import atexit
import copy
import json
import os
import pickle
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
IBEE = ROOT / "harness" / "ibee.py"
FAKE_CLAUDE = Path(__file__).resolve().parent / "fake_claude.py"

FIXTURE = {
    "id": "ib-0001",
    "created": "2026-12-11",
    "status": "draft",
    "kind": "definite",
    "statement": r"\int_1^2\frac{x^3+5x}{7}\,dx",
    "answer": r"\frac{45}{28}",
    "solution": r"Integrate term by term: $\frac17\big(\frac{15}{4}+\frac{15}{2}\big)=\frac{45}{28}$.",
    "verification": {"method": "definite", "var": "x", "integrand": "(x**3 + 5*x)/7",
                     "lower": "1", "upper": "2", "answer": "45/28", "status": "unverified"},
    "meta": {"audience": "college", "difficulty": 1, "est_time_sec": 20, "techniques": ["power-rule"],
             "flavor": ["college-generic"], "format": ["practice"], "shock_factor": 1,
             "answer_form": "rational", "tags": [], "inspiration": "test fixture"},
    "author": "test-author",
    "novelty_review": {}, "final_audit": {}, "feedback": [],
}

# Distinct plain integrals (statement, integrand, lower, upper, answer LaTeX, answer sympy), so fixtures
# never block each other in the novelty check.
VARIANTS = [
    (r"\int_1^2\frac{x^3+5x}{7}\,dx", "(x**3 + 5*x)/7", "1", "2", r"\frac{45}{28}", "45/28"),
    (r"\int_0^1\frac{6x^5+2x}{3}\,dx", "(6*x**5 + 2*x)/3", "0", "1", r"\frac23", "2/3"),
    (r"\int_0^2\frac{x^2+3}{5}\,dx", "(x**2 + 3)/5", "0", "2", r"\frac{26}{15}", "26/15"),
]


# A tiny complete known-problem bank (public problems), so tests never read the private one.
BANK_ENTRIES = [
    {"src": "mit-2023-sf2-3", "tier": "bee", "title": "MIT 2023 Semifinal 2 #3",
     "statement": r"\int_0^\infty \frac{\tanh x}{x\cosh 2x}\,dx", "answer": r"\ln 2"},
    {"src": "sine-power", "tier": "contest", "title": "a made-up contest",
     "statement": r"\int_0^{\pi/2} \frac{\sin^{2018} x}{\sin^{2018}x+\cos^{2018}x}\,dx"},
    {"src": "uk-x", "tier": "bee", "statement": r"\int_0^1 \frac{\ln(1+x)}{1+x^2}\,dx"},
]
_bank = None


def tiny_bank() -> Path:
    """Built once per test run and shared: tests only read it (make your own copy to change it)."""
    global _bank
    if _bank is None:
        sys.path.insert(0, str(ROOT / "harness"))
        import dedupe
        _bank = Path(tempfile.mkdtemp(prefix="ibee-test-bank-"))
        atexit.register(shutil.rmtree, _bank, ignore_errors=True)
        write_bank(_bank, "bank-one", dedupe.Index([dict(e) for e in BANK_ENTRIES],
                                                   [dedupe.analyze(e["statement"]) for e in BANK_ENTRIES]))
    return _bank


def make_bank(root: Path, version: str, *extra: dict) -> None:
    """The tiny bank plus some more known problems, at `root`."""
    tiny_bank()
    import dedupe
    entries = [dict(e) for e in (*BANK_ENTRIES, *extra)]
    write_bank(root, version, dedupe.Index(entries, [dedupe.analyze(e["statement"]) for e in entries]))


def write_bank(root: Path, version: str, index=None, missing=()) -> None:
    import dedupe
    (root / "index").mkdir(parents=True, exist_ok=True)
    if index is not None:
        (root / "index" / "index.pkl").write_bytes(pickle.dumps(index, 5))
    (root / "index" / "manifest.json").write_text(json.dumps(
        {"version": version, "engine": dedupe.ENGINE, "missing": list(missing), "entries": len(BANK_ENTRIES)}))


# Every batch-start needs an explicit spec; this one fits the fixture's metadata (college, college-generic,
# practice, D1, 20 s) with room for the rater tests' metadata edits (up to D4 and 110 s).
SPEC = ("--audience", "college", "--flavor", "college-generic", "--format", "practice", "--time-limit", "300",
        "--min-diff", "1", "--max-diff", "5", "--writer", "hand")


def fixture(pid: str, variant: int = 0, **over) -> dict:
    stmt, f, lo, hi, ans_tex, ans = VARIANTS[variant]
    p = copy.deepcopy(FIXTURE)
    p.update(id=pid, statement=stmt, answer=ans_tex)
    p["verification"].update(integrand=f, lower=lo, upper=hi, answer=ans)
    p.update(over)
    return p


class CliCase(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="ibee-test-"))
        self.db = self.tmp / "db"
        (self.db / "tests").mkdir(parents=True)
        (self.tmp / "archive").mkdir()
        (self.tmp / "out").mkdir()
        claude = self.tmp / "claude"  # the sealed runner calls this instead of the real CLI
        claude.write_text(f'#!/bin/sh\nexec "{sys.executable}" "{FAKE_CLAUDE}" "$@"\n')
        claude.chmod(0o755)
        self.fake = self.tmp / "fake"
        self.env = {**os.environ, "IBEE_DB": str(self.db), "IBEE_ARCHIVE": str(self.tmp / "archive"),
                    "IBEE_OUT": str(self.tmp / "out"), "IBEE_BANK": str(tiny_bank()), "IBEE_CLAUDE": str(claude),
                    "IBEE_SANDBOX": str(self.tmp / "sandbox"), "FAKE_STATE": str(self.fake),
                    "IBEE_CALIBRATION": str(self.tmp / "calibration.json")}  # absent unless a test writes one

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def ibee(self, *args, ok=True, env=None):
        r = subprocess.run([sys.executable, str(IBEE), *args], env={**self.env, **(env or {})}, cwd=ROOT,
                           capture_output=True, text=True, timeout=300)
        if ok is not None:
            self.assertEqual(r.returncode == 0, ok, f"ibee {' '.join(args)}\n{r.stdout}\n{r.stderr}")
        return r

    def write(self, p: dict, pid: str | None = None):
        (self.db / f"{pid or p['id']}.yaml").write_text(yaml.safe_dump(p, sort_keys=False, allow_unicode=True))

    def read(self, pid="ib-0001") -> dict:
        return yaml.safe_load((self.db / f"{pid}.yaml").read_text())

    def review(self, block, verdict="novel", ok=True, pid="ib-0001", **fake):
        """A sealed review through `review-run` and the fake CLI; verify and rate first, as the workflow does."""
        self.ibee("verify", pid, ok=None)
        if not self.read(pid).get("difficulty_review"):
            self.rate(pid, ok=None)
        env = {"FAKE_VERDICT": verdict, **{f"FAKE_{k.upper()}": str(w) for k, w in fake.items()}}
        return self.ibee("review-run", pid, "--block", block, ok=ok, env=env)

    def rate(self, pid="ib-0001", ok=True, t=20, d=1, **fake):
        """A sealed difficulty rating through the fake CLI. The defaults agree with the fixture's metadata
        (20 s, D1), so the rating gate passes; pass t/d to make the rater disagree."""
        if not fake and (t, d) == (20, 1) and ok and (self.read(pid).get("difficulty_review") or {}):
            return None  # `review` already had it rated
        env = {"FAKE_RATE_T": str(t), "FAKE_RATE_D": str(d), **{f"FAKE_{k.upper()}": str(w) for k, w in fake.items()}}
        return self.ibee("review-run", pid, "--block", "difficulty_review", ok=ok, env=env)

    def forget_calls(self):
        (self.fake / "calls.jsonl").unlink(missing_ok=True)

    def calls(self) -> list[dict]:
        path = self.fake / "calls.jsonl"
        return [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []
