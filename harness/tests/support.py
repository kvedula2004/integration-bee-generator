"""Shared test support: run the real ibee CLI against a throwaway database.

IBEE_DB, IBEE_ARCHIVE and IBEE_OUT point at a temporary directory for every test, so the private
database (problems/) is never touched.
"""
from __future__ import annotations

import copy
import json
import os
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
    "novelty_note": "test fixture: a deliberately plain integral; any WARN is a shared value, not a match",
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


# Every batch-start needs an explicit spec; this one fits the fixture's metadata (college, college-generic,
# practice, D1, 20 s) with room for the rater tests' metadata edits (up to D4 and 110 s).
SPEC = ("--audience", "college", "--flavor", "college-generic", "--format", "practice", "--time-limit", "300",
        "--min-diff", "1", "--max-diff", "5")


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
                    "IBEE_OUT": str(self.tmp / "out"), "IBEE_CLAUDE": str(claude),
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
        """A sealed review through `review-run` and the fake CLI; verify first, as the workflow does."""
        self.ibee("verify", pid, ok=None)
        env = {"FAKE_VERDICT": verdict, **{f"FAKE_{k.upper()}": str(w) for k, w in fake.items()}}
        return self.ibee("review-run", pid, "--block", block, ok=ok, env=env)

    def rate(self, pid="ib-0001", ok=True, t=20, d=1, **fake):
        """A sealed difficulty rating through the fake CLI. The defaults agree with the fixture's metadata
        (20 s, D1), so the rating gate passes; pass t/d to make the rater disagree."""
        env = {"FAKE_RATE_T": str(t), "FAKE_RATE_D": str(d), **{f"FAKE_{k.upper()}": str(w) for k, w in fake.items()}}
        return self.ibee("review-run", pid, "--block", "difficulty_review", ok=ok, env=env)

    def calls(self) -> list[dict]:
        path = self.fake / "calls.jsonl"
        return [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []
