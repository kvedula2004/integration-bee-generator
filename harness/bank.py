#!/usr/bin/env python3
"""The known-problem bank: every reachable integration bee paper, plus open problem collections.

A new problem is compared with this bank (harness/dedupe.py), so the bank decides what "already exists" means. It is
private: papers and the problems read out of them live in bank/, which git ignores. The list of sources, checksums and
counts are committed (bank_sources.yaml, bank_lock.yaml), so anyone can rebuild it.

  fetch     download the papers named in bank_sources.yaml, at each site's own pace, and check them against the lock
  read      sealed sessions transcribe each paper; the official answer checks the transcription, and whatever it cannot
            confirm is read a second time by an independent session
  accept    record a person's reading of one problem the two readings disagree on
  import    extract integrals by code alone from NuminaMath, Math StackExchange, calibration/ and the research notes
  status    what has been fetched, read and left unresolved, and what is still missing

Every step can stop at any point and be run again: finished papers are kept. Reading sessions use the Claude Code
login only (never an API key), and see one paper in an empty directory.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import concurrent.futures.process
import datetime as dt
import fcntl
import fnmatch
import hashlib
import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import zipfile
from collections import Counter
from pathlib import Path
from urllib.parse import urlencode, urlparse

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import calib  # noqa: E402  (sealed headless sessions, answer check, transcription comparison)
import texmath  # noqa: E402
from texmath import integrals_in  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
BANK = Path(os.environ.get("IBEE_BANK", ROOT / "bank"))
SOURCES = Path(os.environ.get("IBEE_BANK_SOURCES", ROOT / "harness" / "bank_sources.yaml"))
LOCK = Path(os.environ.get("IBEE_BANK_LOCK", ROOT / "harness" / "bank_lock.yaml"))
PAPERS = BANK / "papers"
READ = BANK / "read"          # one file per paper: the transcribed problems
IMPORTS = BANK / "imports"    # one .jsonl per open collection
# The first reader is the cheaper model: on two papers (50 problems) it read exactly what Opus read. The second reading
# is a different model on purpose, so the two do not share the same misreadings.
READER_MODEL = "claude-sonnet-5-5"
SECOND_MODEL = "claude-opus-5-6"
READER_EFFORT = "medium"
AGENT = "integral-bank/1.0"   # a plain client name: no personal details go to any site
TECHNIQUES = ROOT / ".claude" / "skills" / "integral-techniques" / "SKILL.md"

# What the integrand looks like, as opposed to how it is solved (the technique id). `ibee atlas` counts the pairs.
SETTINGS = ("rational", "radical", "trigonometric", "inverse-trigonometric", "exponential", "logarithmic", "hyperbolic",
            "mixed-transcendental", "floor-or-fractional-part", "absolute-value-or-min-max", "infinite-nesting",
            "series-or-product", "general-n", "piecewise-or-digits", "limit-or-sum-of-integrals",
            "implicit-or-inverse-function", "power-tower", "other")


def technique_ids() -> list[str]:
    ids = re.findall(r"^\|\s*`([a-z0-9][a-z0-9-]+)`\s*\|", TECHNIQUES.read_text(), re.M)
    if len(ids) < 50:
        raise SystemExit(f"{TECHNIQUES}: expected the technique table, found {len(ids)} ids")
    return list(dict.fromkeys(ids))


def sources() -> dict:
    return yaml.safe_load(SOURCES.read_text())


def papers(only: str | None = None, tier: str | None = None) -> list[dict]:
    return [p for p in sources()["papers"]
            if (not only or any(fnmatch.fnmatch(p["id"], g) for g in only.split(","))) and (not tier or p["tier"] == tier)]


def lock() -> dict:
    return (yaml.safe_load(LOCK.read_text()) if LOCK.exists() else None) or {"files": {}, "problems": {}}


def record(section: str, key: str, value: dict) -> None:
    """Set one entry of the lock file. A download and a reading run may both be writing, so re-read it under a lock."""
    head = ("# Written by harness/bank.py: checksums and page counts of the papers, and how many problems each one holds.\n")
    BANK.mkdir(parents=True, exist_ok=True)
    with open(BANK / ".lock", "w") as guard:
        fcntl.flock(guard, fcntl.LOCK_EX)
        data = lock()
        data[section][key] = value
        tmp = LOCK.with_suffix(".tmp")
        tmp.write_text(head + yaml.safe_dump({k: dict(sorted(v.items())) for k, v in data.items()}, sort_keys=False, width=140))
        os.replace(tmp, LOCK)


# ---------------------------------------------------------------- fetch
_last_request: dict[str, float] = {}


def _get(url: str, dest: Path, delays: dict) -> str:
    """Download one file at the host's pace. Returns "" on success, else what went wrong."""
    host = urlparse(url).netloc
    wait = delays.get(host, delays.get("default", 2)) - (time.monotonic() - _last_request.get(host, -1e9))
    if wait > 0:
        time.sleep(wait)
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_name(dest.name + ".part")
    r = subprocess.run(["curl", "-sSfL", "-A", AGENT, "--retry", "2", "--retry-delay", "10", "--max-time", "600",
                        "-o", str(tmp), url], capture_output=True, text=True)
    _last_request[host] = time.monotonic()
    if r.returncode != 0 or not tmp.exists() or not tmp.stat().st_size:
        tmp.unlink(missing_ok=True)
        return (r.stderr.strip().splitlines() or [f"curl exit {r.returncode}"])[-1]
    os.replace(tmp, dest)
    return ""


def pages(pdf: Path) -> int:
    out = subprocess.run(["pdfinfo", str(pdf)], capture_output=True, text=True).stdout
    m = re.search(r"Pages:\s+(\d+)", out)
    return int(m.group(1)) if m else 0


def paper_files(p: dict) -> list[tuple[dict, Path]]:
    return [(f, PAPERS / p["id"] / f["as"]) for f in p["files"]]


def fetch_file(p: dict, f: dict, dest: Path, delays: dict) -> str:
    if "member" not in f:
        return _get(f["url"], dest, delays)
    archive = PAPERS / "_archives" / (hashlib.sha256(f["url"].encode()).hexdigest()[:12] + ".zip")
    if not archive.exists():
        err = _get(f["url"], archive, delays)
        if err:
            return err
    dest.parent.mkdir(parents=True, exist_ok=True)
    try:
        with zipfile.ZipFile(archive) as z:
            dest.write_bytes(z.read(f["member"]))
    except (KeyError, zipfile.BadZipFile) as e:
        return f"{archive.name}: {e}"
    return ""


def cmd_fetch(args) -> None:
    delays, known, bad, manual = sources().get("delays") or {}, lock(), [], []
    for p in papers(args.only):
        for f, dest in paper_files(p):
            key = f"{p['id']}/{f['as']}"
            if not dest.exists():
                if p.get("manual"):
                    manual.append((key, f["url"], dest))
                    continue
                err = fetch_file(p, f, dest, delays)
                if err:
                    bad.append(f"{key}: {err}")
                    print(f"{key}: FAILED: {err}", flush=True)
                    continue
            n, digest = pages(dest), hashlib.sha256(dest.read_bytes()).hexdigest()
            if not n:
                bad.append(f"{key}: not a readable PDF")
                dest.rename(dest.with_name(dest.name + ".bad"))
                print(f"{key}: FAILED: not a readable PDF", flush=True)
                continue
            was = known["files"].get(key)
            if was and was["sha256"] != digest:
                bad.append(f"{key}: the file changed since it was recorded")
                print(f"{key}: CHANGED since it was recorded (sha256 {digest[:12]}, was {was['sha256'][:12]}); "
                      f"look at it, then delete its line from {LOCK.name} to accept it", flush=True)
                continue
            if not was:
                known["files"][key] = {"sha256": digest, "pages": n}
                record("files", key, known["files"][key])
                print(f"{key}: {n} pages", flush=True)
    for key, url, dest in manual:
        print(f"{key}: BY HAND: open {url} in a browser and save it as {dest}")
    print(f"{len(known['files'])} files recorded; {len(bad)} failed; {len(manual)} to download by hand")
    if bad:
        raise SystemExit(1)


# ---------------------------------------------------------------- read
READ_SCHEMA = {
    "type": "object", "additionalProperties": False, "required": ["problems", "skipped", "notes"],
    "properties": {
        "notes": {"type": "string"},
        "skipped": {"type": "array", "items": {
            "type": "object", "additionalProperties": False, "required": ["label", "why"],
            "properties": {"label": {"type": "string"}, "why": {"type": "string"}}}},
        "problems": {"type": "array", "items": {
            "type": "object", "additionalProperties": False,
            "required": ["file", "page", "label", "statement_latex", "answer_latex", "kind", "var", "integrand_sympy",
                         "lower_sympy", "upper_sympy", "answer_sympy", "breakpoints_sympy", "domain_sympy",
                         "mechanism", "setting", "notes"],
            "properties": {
                "file": {"type": "string"},
                "page": {"type": "integer", "minimum": 1},
                "label": {"type": "string"},
                "statement_latex": {"type": "string"},
                "answer_latex": {"type": "string"},
                "kind": {"type": "string", "enum": ["definite", "indefinite", "other"]},
                "var": {"type": "string"},
                "integrand_sympy": {"type": "string"},
                "lower_sympy": {"type": "string"},
                "upper_sympy": {"type": "string"},
                "answer_sympy": {"type": "string"},
                "breakpoints_sympy": {"type": "string"},
                "domain_sympy": {"type": "string"},
                "mechanism": {"type": "string"},
                "setting": {"type": "string", "enum": list(SETTINGS)},
                "notes": {"type": "string"}}}}}}

READ_PROMPT = """You are transcribing a paper for a private index of known integration problems: {title}.
The files are in the current directory: {files}. Read all of every file with the Read tool (at most 20 pages per call,
using the pages parameter).
{note}
Transcribe EVERY integral the paper poses, in order, across all files. Do not solve anything. Do not skip a problem
because it is easy, repeated or hard to read: transcribe it and say so in notes. If a problem has several parts that are
separate integrals, give each part its own entry. Problems and answers may be in different files: match them by number.

Fields for each problem:
- file, page: the file name and PDF page where the problem is printed.
- label: the problem's number or title exactly as printed ("7", "Semifinal #2 Problem 1", "Across 4", "3(b)").
- statement_latex: the integral exactly as printed, in LaTeX, without the label. Keep any words the problem needs.
- answer_latex: the official answer as printed ("" if none is given). For multiple choice, the value of the correct option.
- kind: definite (one plain definite integral with numeric bounds), indefinite (find an antiderivative), or other
  (a limit, a sum or a floor around an integral, several integrals, a free parameter, anything else).
- var: the integration variable.
- integrand_sympy, lower_sympy, upper_sympy: for definite and indefinite integrals, sympy syntax, with the integrand
  exactly as printed (do not simplify). Bounds are "" for indefinite. All three are "" for kind other. Use oo for
  infinity, pi, E or exp(...), log for the natural log, sqrt, floor, ceiling, Abs, asin, acos, atan, sinh, ... and **
  for powers. A base-b log is log(t, b).
- answer_sympy: the official answer in sympy syntax ("" if it cannot be written that way). For an indefinite integral,
  an antiderivative without the constant.
- breakpoints_sympy: comma-separated interior points where the integrand jumps, has a kink or a singularity; "" if none.
- domain_sympy: for an indefinite integral, "a,b": an interval where the integrand is real and smooth; else "".
- mechanism: the one technique that cracks it, from this list: {techniques}. A quick judgment from its form and answer
  is enough; do not work the problem out.
- setting: what the integrand is made of, from the allowed values.
- notes: anything uncertain (an illegible symbol, a missing or doubtful answer). Transcribe as printed even if it looks wrong.

In `skipped`, list the label of every numbered question you left out because it contains no integral, with the reason.
"""

SECOND_READ = """
This is an independent second reading that cross-checks a first one. Transcribe ONLY these problems: {labels}. Skip
everything else, and leave `skipped` empty."""

ID_LINE = re.compile(r"^\s*(?:problem|question|q|int)?\s*\(?(\d{1,2})\s*(?:[.):]|\s)", re.I)


def printed_count(p: dict) -> int:
    """How many problems the paper numbers 1, 2, 3, ..., counted from its text layer without a model (0 if unclear).

    An independent check on the reader: a transcription with fewer problems than this has skipped something.
    """
    best = 0
    for _, path in paper_files(p):
        text = subprocess.run(["pdftotext", "-layout", str(path), "-"], capture_output=True, text=True).stdout
        want = 1
        for line in text.splitlines():
            m = ID_LINE.match(line)
            if m and int(m.group(1)) == want:
                want += 1
        best = max(best, want - 1)
    return best


def tile(src: Path, dest: Path) -> None:
    """Put a long slide deck six slides to a page, so a session reads a sixth of the pages (needs pdflatex)."""
    work = Path(tempfile.mkdtemp(prefix="ibee-tile-"))
    try:
        shutil.copy(src, work / "in.pdf")
        (work / "t.tex").write_text("\\documentclass[letterpaper]{article}\\usepackage{pdfpages}\\begin{document}"
                                    "\\includepdf[pages=-,nup=2x3,frame=true]{in.pdf}\\end{document}")
        r = subprocess.run(["pdflatex", "-interaction=nonstopmode", "t.tex"], cwd=work, capture_output=True, text=True)
        if r.returncode != 0 or pages(work / "t.pdf") != -(-pages(src) // 6):
            raise SystemExit(f"{src}: could not tile the slides: {r.stdout[-300:]}")
        shutil.copy(work / "t.pdf", dest)
    finally:
        shutil.rmtree(work, ignore_errors=True)


def read_paper(p: dict, effort: str, model: str, timeout_min: float, labels: list[str] | None = None) -> tuple[dict, dict]:
    """One sealed transcription session over a copy of the paper."""
    box = Path(tempfile.mkdtemp(prefix="ibee-bank-"))
    try:
        names = []
        for f, path in paper_files(p):
            if p.get("tile"):
                tile(path, box / f["as"])
            else:
                shutil.copy(path, box / f["as"])
            names.append(f"{f['as']} ({pages(box / f['as'])} pages)")
        prompt = READ_PROMPT.format(title=p["title"], files=", ".join(names), techniques=", ".join(technique_ids()),
                                    note=f"\nAbout this paper: {p['note']}\n" if p.get("note") else "")
        if labels:
            prompt += SECOND_READ.format(labels="; ".join(labels))
        return calib.headless(prompt, READ_SCHEMA, box=box, tools="Read", effort=effort, timeout_min=timeout_min,
                              model=model)
    finally:
        shutil.rmtree(box, ignore_errors=True)


def to_entry(pid: str, i: int, q: dict) -> dict:
    v = calib._verification({k: q[k] for k in ("kind", "var", "integrand_sympy", "lower_sympy", "upper_sympy",
                                               "answer_sympy", "breakpoints_sympy", "domain_sympy")})
    status, msg = calib.check_answer(q["statement_latex"], v)
    ids = technique_ids()
    return {"id": f"{pid}-{i:02d}", "label": q["label"], "file": q["file"], "page": q["page"], "kind": q["kind"],
            "var": q["var"], "statement": q["statement_latex"], "answer": q["answer_latex"], "verification": v,
            "sympy": {"integrand": q["integrand_sympy"], "lower": q["lower_sympy"], "upper": q["upper_sympy"],
                      "answer": q["answer_sympy"]},
            "mechanism": q["mechanism"] if q["mechanism"] in ids else "", "setting": q["setting"],
            "check": {"status": status, "message": msg[:300]}, "notes": q["notes"]}


def to_entries(pid: str, problems: list[dict]) -> list[dict]:
    return [to_entry(pid, i, q) for i, q in enumerate(problems, 1)]


def label_key(label: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", str(label).lower())


def cross_checked(rows: list[dict], second: list[dict], session: str) -> list[dict]:
    cross_check(rows, second, session)
    return rows


def squash(latex: str) -> str:
    """LaTeX with everything two typists may write differently removed: spacing, braces, fonts, commas, dots."""
    s = str(latex).replace("⨍", "\\fint ").replace("\\dfrac", "\\frac").replace("\\cdots", "\\dots").replace("\\ldots", "\\dots")
    s = calib.norm_latex(s)
    s = re.sub(r"\\(?:mathrm|operatorname\*?|mathbf|mathit|text|textrm|textbf|displaystyle|cdot)(?![A-Za-z])", "", s)
    s = re.sub(r"\\(ge|le|ne)q(?![A-Za-z])", r"\\\1", s)
    s = re.sub(r"\\frac\s*([0-9a-zA-Z])", r"\\frac{\1}", s)
    s = re.sub(r"(\\frac\s*\{[^{}]*\})\s*([0-9a-zA-Z])", r"\1{\2}", s)
    for _ in range(3):
        s = re.sub(r"\\frac\s*\{([^{}]*)\}\s*\{([^{}]*)\}", r"\1/\2", s)
    s = re.sub(r"\.\.\.+", r"\\dots", s)
    return re.sub(r"\\(cos|sin|tan|sec|log)(?![a-z])", r"\1", re.sub(r"[{}\s$,;]|\\ ", "", s)).rstrip(".")


def cross_check(rows: list[dict], second: list[dict], session: str) -> list[dict]:
    """Mark each unconfirmed problem with what the second reading says about it. Returns the rows it settled.

    When the two differ and only the second reproduces the official answer, the second is right: code takes it over.
    """
    settled, pool = [], list(second)
    for r in (r for r in rows if r["check"]["status"] != "pass"):
        same_label = [q for q in pool if label_key(q["label"]) == label_key(r["label"])]
        q = next((q for q in same_label if q["file"] == r["file"] and q["page"] == r["page"]), None) \
            or next((q for q in same_label if q["file"] == r["file"]), None) or (same_label[0] if same_label else None)
        if q is None:
            r["second"] = {"agree": False, "why": "the second reading did not include it", "session_id": session}
            continue
        pool.remove(q)
        st, an = readings_agree(r, q["statement_latex"], q["answer_latex"], q)
        if not (st and an):
            redo = to_entry("x", 0, q)
            if redo["check"]["status"] == "pass":
                first = {"statement": r["statement"], "answer": r["answer"]}
                r.update({k: redo[k] for k in redo if k not in ("id", "label", "file", "page")})
                r["second"] = {"agree": False, "adopted": True, "first": first, "session_id": session}
                settled.append(r)
                continue
        r["second"] = {"agree": st and an, "statement_match": st, "answer_match": an, "session_id": session,
                       **({} if st and an else {"statement": q["statement_latex"], "answer": q["answer_latex"]})}
        if st and an:
            settled.append(r)
    return settled


def same_formulas(a: str, b: str) -> bool:
    """Both texts hold the same integrals in the same order, by meaning: ∫_0^{π/2} is ∫_0^{\\frac{\\pi}{2}}, and words
    around the formula ("Evaluate", "pass on your answer") do not matter."""
    A, B = (texmath.integrals_in(t) or texmath.pieces(t) for t in (a, b))
    if not A or len(A) != len(B):
        return False
    for s, t in zip(A, B):
        try:
            if texmath.parse_integral(s) != texmath.parse_integral(t):
                return False
        except (texmath.TexError, ValueError, TypeError, AttributeError, RecursionError, ZeroDivisionError):
            if squash(s) != squash(t):
                return False
    return True


def readings_agree(r: dict, statement: str, answer: str, q: dict | None = None) -> tuple[bool, bool]:
    """(same problem, same answer) for a stored problem and a second reading of it."""
    st = squash(r["statement"]) == squash(statement) or same_formulas(r["statement"], statement) \
        or bool(q and same_integrand(r, q))
    an = squash(r["answer"]) == squash(answer) or bool(q and calib.same_answer(r, q))
    return st, an


def same_integrand(r: dict, q: dict) -> bool:
    """Two readings that typeset an integral differently but give sympy the same integrand and bounds."""
    import sympy as sp
    import ibee
    a = [r["sympy"][k] for k in ("integrand", "lower", "upper")]
    b = [q[f"{k}_sympy"] for k in ("integrand", "lower", "upper")]
    if not a[0] or not b[0]:
        return False
    try:
        loc = ibee._locals(r["var"].strip() or "x")[1]
        with ibee._TimeLimit(20):
            return all((not s and not t) or sp.simplify(ibee._sym(s, loc) - ibee._sym(t, loc)) == 0 or
                       ibee._sym(s, loc) == ibee._sym(t, loc) for s, t in zip(a, b))
    except Exception:  # noqa: BLE001 - unreadable syntax or a timeout is simply not a confirmation
        return False


def usable(r: dict) -> bool:
    """The official answer confirms it, two independent readings agree on it, or a person checked it."""
    return r["check"]["status"] == "pass" or (r.get("second") or {}).get("agree") is True or bool(r.get("accepted"))


def read_result(p: dict) -> dict | None:
    f = READ / f"{p['id']}.yaml"
    return yaml.safe_load(f.read_text()) if f.exists() else None


def stale(p: dict, data: dict, known: dict) -> bool:
    return any(data["files"].get(f["as"]) != (known["files"].get(f"{p['id']}/{f['as']}") or {}).get("sha256")
               for f in p["files"])


def finish_paper(p: dict, rows: list[dict], first: dict, out: dict, second: dict | None, known: dict) -> dict:
    data = {"paper": p["id"], "title": p["title"], "tier": p["tier"], "read": dt.date.today().isoformat(),
            "files": {f["as"]: known["files"][f"{p['id']}/{f['as']}"]["sha256"] for f in p["files"]},
            "runner": first, "second_runner": second, "printed_count": printed_count(p),
            "skipped": out["skipped"], "notes": out["notes"], "problems": rows}
    calib.save(READ / f"{p['id']}.yaml", data)
    record("problems", p["id"], {"problems": len(rows), "skipped": len(out["skipped"])})
    return data


def describe(data: dict) -> str:
    rows = data["problems"]
    tally = Counter("confirmed" if r["check"]["status"] == "pass" else "read twice" if usable(r) else "UNRESOLVED" for r in rows)
    short = data["printed_count"] - len(rows) - len(data["skipped"])
    return (f"{len(rows)} integrals ({', '.join(f'{n} {k}' for k, n in sorted(tally.items())) or 'none'})"
            + (f", {len(data['skipped'])} other questions" if data["skipped"] else "")
            + (f"; COUNT: the paper numbers {data['printed_count']} problems, {short} not accounted for" if short > 0 else ""))


def isolated(fn, *args):
    """Run an answer check in a process of its own: a formula that crashes sympy costs one retry, not the whole run."""
    for last in (False, True):
        with concurrent.futures.ProcessPoolExecutor(1) as one:
            try:
                return one.submit(fn, *args).result()
            except concurrent.futures.process.BrokenProcessPool:
                if last:
                    raise calib.CalibInvalid(f"the answer check {fn.__name__} crashed twice")


def entries_of(pid: str, problems: list[dict]) -> list[dict]:
    """`to_entries`, one problem at a time if the paper crashes; a problem that crashes alone goes unchecked."""
    try:
        return isolated(to_entries, pid, problems)
    except calib.CalibInvalid:
        rows = []
        for i, q in enumerate(problems, 1):
            try:
                rows.append(isolated(to_entry, pid, i, q))
            except calib.CalibInvalid:
                blank = {k: "" for k in q if k.endswith("_sympy")}
                row = isolated(to_entry, pid, i, {**q, **blank})
                row["check"] = {"status": "error", "message": "checking the answer crashed sympy"}
                rows.append(row)
        return rows


def cmd_read(args) -> None:
    known, todo, resume = lock(), [], {}
    order = {"bee": 0, "guide": 1, "contest": 2}
    for p in sorted(papers(args.only, args.tier), key=lambda p: order[p["tier"]]):
        if any(not path.exists() or f"{p['id']}/{f['as']}" not in known["files"] for f, path in paper_files(p)):
            print(f"{p['id']}: not fetched yet, skipped")
            continue
        done = read_result(p)
        if done and not args.again and not stale(p, done, known):
            if not done.get("second_runner") and any(not usable(r) for r in done["problems"]):
                resume[p["id"]] = (done["problems"], done["runner"], done)   # stopped before its second reading
            else:
                continue
        todo.append(p)
    if args.limit:
        todo = todo[:args.limit]
    print(f"{len(todo)} papers to read with {args.model}, unconfirmed problems again with {args.second_model}, "
          f"{args.jobs} at once", flush=True)
    cost, stopped, failed = 0.0, "", []

    def session(p, first=None):
        """One reading plus its answer checks. The checks use an alarm clock, so each runs in a worker process."""
        labels = [f"{r['label']} ({r['file']} page {r['page']})" for r in first[0] if r["check"]["status"] != "pass"] \
            if first else None
        out, info = read_paper(p, args.effort, args.second_model if first else args.model, args.timeout_min, labels)
        if first:
            return out, info, isolated(cross_checked, first[0], out["problems"], info["session_id"])
        return out, info, entries_of(p["id"], out["problems"])

    with concurrent.futures.ThreadPoolExecutor(args.jobs) as pool:
        waiting, running = list(todo), {}
        while waiting or running:
            while waiting and len(running) < args.jobs and not stopped:
                p = waiting.pop(0)
                first = resume.get(p["id"])
                running[pool.submit(session, p, first)] = (p, first)
            if not running:
                break
            for fut in concurrent.futures.wait(running, return_when=concurrent.futures.FIRST_COMPLETED).done:
                p, first = running.pop(fut)
                try:
                    out, info, rows = fut.result()
                except calib.CalibInvalid as e:
                    failed.append(p["id"])
                    print(f"{p['id']}: INVALID: {e}", flush=True)
                    if first:  # keep a good first reading even when the second session was unusable
                        print(f"{p['id']}: {describe(finish_paper(p, *first, None, known))}", flush=True)
                    continue
                except calib.CalibStop as e:
                    stopped = str(e)
                    failed.append(p["id"])
                    continue
                cost += info.get("cost_usd_estimate") or 0
                if first is None and any(r["check"]["status"] != "pass" for r in rows) and not stopped:
                    running[pool.submit(session, p, (rows, info, out))] = (p, (rows, info, out))
                    continue
                data = finish_paper(p, rows, info, out, None, known) if first is None else \
                    finish_paper(p, rows, first[1], first[2], info, known)
                print(f"{p['id']}: {describe(data)}", flush=True)
    print(f"list-price usage this run: ${cost:.2f}")
    if stopped:
        print(f"STOPPED: {stopped}\nFinished papers are saved; run the same command again to continue.", file=sys.stderr)
        raise SystemExit(2)
    if failed:
        raise SystemExit(f"unusable sessions, run again: {', '.join(failed)}")


def cmd_recheck(args) -> None:
    """Run the answer check and the comparison of the two readings again (after a change to either), without any session."""
    for p in papers(args.only):
        data = read_result(p)
        for r in (data or {}).get("problems", []):
            if r["check"]["status"] != "pass":
                status, msg = calib.check_answer(r["statement"], r["verification"])
                r["check"] = {"status": status, "message": msg[:300]}
                two = r.get("second") or {}
                if status != "pass" and two.get("statement") and not two.get("agree"):
                    st, an = readings_agree(r, two["statement"], two["answer"])
                    an = an or two.get("answer_match", False)
                    two.update(agree=st and an, statement_match=st, answer_match=an)
        if data:
            calib.save(READ / f"{p['id']}.yaml", data)
            print(f"{p['id']}: {describe(data)}")


def cmd_accept(args) -> None:
    f = READ / f"{args.id.rsplit('-', 1)[0]}.yaml"
    data = yaml.safe_load(f.read_text()) if f.exists() else {"problems": []}
    hit = next((r for r in data["problems"] if r["id"] == args.id), None)
    if hit is None:
        raise SystemExit(f"{args.id}: not in the bank")
    for key in ("statement", "answer"):
        if getattr(args, key):
            hit[key] = getattr(args, key)
    for key in ("integrand", "lower", "upper"):
        if getattr(args, key):
            hit["sympy"][key] = getattr(args, key)
            hit["verification"][key] = getattr(args, key)
    if args.integrand or args.lower or args.upper:
        status, msg = calib.check_answer(hit["statement"], hit["verification"])
        hit["check"] = {"status": status, "message": msg[:300]}
    hit["accepted"] = {"by": args.by, "date": dt.date.today().isoformat(), "note": args.note}
    calib.save(f, data)
    print(f"{args.id}: accepted ({args.note})")


# ---------------------------------------------------------------- import (code only, no model)
def write_import(name: str, rows) -> int:
    """Write {src, statement, ...} rows, one per distinct integral. Atomic, so a stopped import leaves the old file."""
    import novelty
    IMPORTS.mkdir(parents=True, exist_ok=True)
    seen, tmp = set(), IMPORTS / f".{name}.tmp"
    with tmp.open("w") as f:
        for r in rows:
            key = novelty.normalize(r["statement"])
            if key not in seen:
                seen.add(key)
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
    os.replace(tmp, IMPORTS / f"{name}.jsonl")
    return len(seen)


def parquet_files(name: str, cfg: dict) -> list[Path]:
    """Download a dataset's files once and return their paths."""
    out = []
    for i in range(cfg["files"]):
        rel = cfg["pattern"].format(i=i)
        dest = BANK / "datasets" / name / Path(rel).name
        if not dest.exists():
            err = _get(f"https://huggingface.co/datasets/{cfg['repo']}/resolve/main/{rel}", dest, {"default": 1})
            if err:
                raise SystemExit(f"{name}: {rel}: {err}")
            print(f"{name}: downloaded {dest.name}", flush=True)
        out.append(dest)
    return out


def _parquet(path: Path, cols: list[str]):
    try:
        import pyarrow.parquet as pq
    except ImportError:
        raise SystemExit("pyarrow is not installed: .venv/bin/pip install -r requirements-bank.txt")
    for batch in pq.ParquetFile(path).iter_batches(columns=cols, batch_size=5000):
        yield from batch.to_pylist()


def numina_rows(name: str, cfg: dict):
    skip = set(cfg.get("skip_sources") or [])
    for path in parquet_files(name, cfg):
        for n, r in enumerate(_parquet(path, ["source", "problem"])):
            if r["source"] not in skip and "\\int" in (r["problem"] or ""):
                for s in integrals_in(r["problem"]):
                    yield {"src": f"{name}:{r['source']}:{path.stem}#{n}", "statement": s}


def mse_rows(name: str, cfg: dict):
    for path in parquet_files(name, cfg):
        for r in _parquet(path, ["question", "metadata"]):
            if "\\int" in r["question"]:
                for s in integrals_in(html.unescape(r["question"])):
                    yield {"src": r["metadata"][0], "statement": s}


def mse_api_pages(cfg: dict) -> list[Path]:
    """Page through every question carrying one of the tags, newest first, within the anonymous daily quota.

    Each request asks for the 100 questions created up to the oldest one seen, so a stopped run continues where it was.
    """
    folder = BANK / "datasets" / "mse-api"
    folder.mkdir(parents=True, exist_ok=True)
    state_file = folder / "state.json"
    state = json.loads(state_file.read_text()) if state_file.exists() else {"until": None, "done": False}
    while not state["done"]:
        q = {"site": cfg["site"], "tagged": ";".join(cfg["tags"]), "pagesize": 100, "order": "desc", "sort": "creation",
             "filter": "withbody", **({"todate": state["until"]} if state["until"] else {})}
        r = subprocess.run(["curl", "-sS", "--compressed", "-A", AGENT, "--max-time", "60",
                            "https://api.stackexchange.com/2.3/search?" + urlencode(q)], capture_output=True, text=True)
        try:
            d = json.loads(r.stdout)
        except json.JSONDecodeError:
            print(f"mse-api: unreadable reply ({(r.stderr or r.stdout)[:120]}); run the import again later")
            break
        if "error_id" in d:
            print(f"mse-api: {d.get('error_message')}; run the import again later")
            break
        items = d.get("items") or []
        keep = [{"id": i["question_id"], "link": i["link"], "title": i["title"], "body": i["body"], "score": i["score"],
                 "created": i["creation_date"], "licence": i.get("content_license")} for i in items]
        oldest = min((i["created"] for i in keep), default=0)
        # todate is inclusive: ask again from the oldest second, unless a page brought nothing older. The API's
        # has_more is false on full pages of a multi-tag search, so only a short page means the end.
        state = {"until": oldest if oldest != state["until"] else oldest - 1, "done": len(items) < q["pagesize"]}
        if keep:
            (folder / f"{oldest}-{keep[0]['id']}.json").write_text(json.dumps(keep, ensure_ascii=False))
        state_file.write_text(json.dumps(state))
        if d.get("quota_remaining", 1) <= 5:
            print("mse-api: today's anonymous quota is used up; run the import again tomorrow")
            break
        time.sleep(max(d.get("backoff", 0), 1))
    print(f"mse-api: {'complete' if state['done'] else 'continues from ' + str(state['until'])}")
    return sorted(p for p in folder.glob("*.json") if p.name != "state.json")


def mse_api_rows(name: str, cfg: dict):
    for path in mse_api_pages(cfg):
        for q in json.loads(path.read_text()):
            for s in integrals_in(html.unescape(q["title"]) + "\n" + html.unescape(q["body"])):
                yield {"src": q["link"], "statement": s}


def calibration_rows():
    """The MIT 2023-2026 live rounds, already transcribed and checked for the difficulty calibration."""
    for path in sorted(calib.PROBS.glob("*.yaml")):
        for p in yaml.safe_load(path.read_text())["problems"]:
            yield {"src": p["id"], "statement": p["statement"], "answer": p["answer"], "label": p["label"], "kind": p["kind"],
                   "var": p["verification"].get("var", "x"), "sympy": p.get("sympy"), "verification": p["verification"],
                   "check": p["check"]["status"]}


def notes_rows():
    """Integrals quoted in the research notes and in the skills' examples."""
    import novelty
    for pattern in novelty.SOURCES:
        for path in sorted(ROOT.glob(pattern)):
            for n, line in enumerate(path.read_text().splitlines(), 1):
                for s in novelty.extract_statements(line):
                    if len(novelty.normalize(s)) >= 8:
                        yield {"src": f"{path.relative_to(ROOT)}:{n}", "statement": s}


def cmd_import(args) -> None:
    sets = sources().get("datasets") or {}
    jobs = {"calibration": lambda: calibration_rows(), "notes": lambda: notes_rows()}
    for name, cfg in sets.items():
        kind = numina_rows if name.startswith("numina") else mse_api_rows if name == "mse-api" else mse_rows
        jobs[name] = lambda name=name, cfg=cfg, kind=kind: kind(name, cfg)
    for name in args.names or list(jobs):
        if name not in jobs:
            raise SystemExit(f"unknown source {name}; choose from {', '.join(jobs)}")
        print(f"{name}: {write_import(name, jobs[name]())} distinct integrals", flush=True)


# ---------------------------------------------------------------- build: one searchable index
INDEX = BANK / "index"
TIERS = ("bee", "guide", "contest", "calibration", "notes", "numina", "mse")   # which copy of a repeated problem is kept


def missing_parts() -> list[str]:
    """What the bank still lacks: papers that can be fetched by code but were not read, and imports never run."""
    known, out = lock(), []
    for p in papers():
        if not p.get("manual") or all(path.exists() for _, path in paper_files(p)):
            data = read_result(p)
            if not data or stale(p, data, known):
                out.append(p["id"])
    return out + [n for n in ["calibration", "notes", *(sources().get("datasets") or {})] if not (IMPORTS / f"{n}.jsonl").exists()]


def all_entries() -> list[dict]:
    """Every known problem, best source first. An unresolved paper problem contributes both of its readings."""
    out = []
    for p in papers():
        for r in (read_result(p) or {}).get("problems", []):
            e = {"src": r["id"], "tier": p["tier"], "title": f"{p['title']}, {r['label']}", "statement": r["statement"],
                 "answer": r["answer"], "var": r["var"], "sympy": r["sympy"], "mechanism": r["mechanism"], "setting": r["setting"]}
            out.append(e)
            other = (r.get("second") or {}).get("statement")
            if other and not usable(r):
                out.append({**e, "src": r["id"] + "/second", "statement": other, "sympy": None})
    for f in sorted(IMPORTS.glob("*.jsonl")) if IMPORTS.exists() else []:
        tier = next((t for t in TIERS if f.stem.startswith(t)), "mse")
        for line in f.open():
            out.append({"tier": tier, **json.loads(line)})
    return sorted(out, key=lambda e: TIERS.index(e["tier"]))


CHUNK = 10_000


def cmd_build(args) -> None:
    """Analyze every known problem once and write the searchable index. Unchanged problems come from a cache."""
    import pickle
    import dedupe
    INDEX.mkdir(parents=True, exist_ok=True)
    cache_file = INDEX / f"cache-{dedupe.ENGINE}.pkl"
    cache = pickle.loads(cache_file.read_bytes()) if cache_file.exists() else {}
    entries, seen = [], {}
    for e in all_entries():
        e["text"] = dedupe.plain_text(e["statement"])
        if len(e["text"]) < 6:
            continue
        if e["text"] in seen:
            seen[e["text"]].setdefault("also", []).append(e["src"])
            continue
        seen[e["text"]] = e
        entries.append(e)
    key = lambda e: hashlib.sha256(json.dumps([e["statement"], e.get("sympy"), e.get("var"), e["tier"] in dedupe.OFFICIAL]).encode()).hexdigest()[:24]  # noqa: E731
    keys = [key(e) for e in entries]
    todo = [k for k, name in enumerate(keys) if name not in cache]
    print(f"{len(entries)} distinct known problems, {len(todo)} new to analyze", flush=True)
    def put(path: Path, data: bytes) -> None:
        tmp = path.with_name(path.name + ".tmp")
        tmp.write_bytes(data)
        os.replace(tmp, path)

    for at in range(0, len(todo), CHUNK):   # saved as it goes: an interrupted build continues where it stopped
        part = todo[at:at + CHUNK]
        found = dedupe.analyze_many([(entries[k]["statement"], entries[k].get("sympy"), entries[k].get("var") or "x",
                                       entries[k]["tier"] in dedupe.OFFICIAL) for k in part])
        cache |= {keys[k]: a for k, a in zip(part, found)}
        put(cache_file, pickle.dumps(cache, 5))
        print(f"  {at + len(part)}/{len(todo)} analyzed", flush=True)
    for e in entries:
        if e.get("answer"):
            z = calib._sympy_value((e.get("sympy") or {}).get("answer", ""), e.get("var"))
            if z is not None and abs(z.imag) < 1e-15:
                e["value"] = z.real
    index = dedupe.Index(entries, [cache[k] for k in keys])
    version = hashlib.sha256("\n".join([str(dedupe.ENGINE), *sorted(e["src"] + e["text"] for e in entries)]).encode()).hexdigest()[:12]
    missing = missing_parts()
    manifest = {"version": version, "engine": dedupe.ENGINE, "built": dt.datetime.now().isoformat(timespec="seconds"),
                "entries": len(entries), "parsed": index.parsed, "fingerprinted": len(set(index.owner.tolist())),
                "tiers": dict(Counter(e["tier"] for e in entries)), "missing": missing}
    for name, data in (("index.pkl", pickle.dumps(index, 5)), (cache_file.name, pickle.dumps({k: cache[k] for k in keys}, 5)),
                       ("manifest.json", json.dumps(manifest, indent=1).encode())):
        put(INDEX / name, data)
    print(f"bank {version}: {len(entries)} known problems, {index.parsed} read as formulas, {manifest['fingerprinted']} fingerprinted; "
          f"{', '.join(f'{n} {t}' for t, n in manifest['tiers'].items())}")
    if missing:
        print(f"INCOMPLETE: {len(missing)} parts missing: {', '.join(missing[:12])}{' ...' if len(missing) > 12 else ''}")


# ---------------------------------------------------------------- the recall exam
REQUIRED = {"verbatim": 1.0, "numbers": 0.98, "simple": 0.98, "substitution": 0.95}   # share of disguised copies caught
MAX_FALSE_BLOCK = 0.10   # share of real, distinct problems that may be blocked although neither wording nor formula agrees
_exam_index = None       # shared with the forked workers of the exam


def _exam_one(args):
    import dedupe
    e, seed = args
    return dedupe.exam_items(e, seed)


def _exam_compare(args) -> list:
    import dedupe
    statement, found, values = args
    return dedupe.compare(_exam_index, statement, found, values)


def false_blocks(index, n: int, rng, pool) -> tuple[int, list[dict]]:
    """Real problems that would be blocked by a different real problem although neither wording nor formula agrees.
    Some of these are true disguises, so the share is an upper bound; the list is for a person to look at."""
    import dedupe
    known = [i for i, e in enumerate(index.entries) if e["tier"] in ("bee", "calibration") and index.size[i]]
    chosen = rng.sample(known, min(n, len(known)))
    found = dedupe.analyze_many([(index.entries[i]["statement"], None, "x", True) for i in chosen])
    jobs = [(index.entries[i]["statement"], a, [v for v in (index.value[i], *(b["value"] for b in a)) if v and v == v])
            for i, a in zip(chosen, found)]
    out = []
    for i, hits in zip(chosen, pool.map(_exam_compare, jobs, chunksize=8)):
        e = index.entries[i]
        blocks = [h for h in hits if h.level == "block" and h.src not in (e["src"], *e.get("also", []))]
        if blocks and all(h.signal in ("fingerprint", "integrand") and h.group != index.group[i]
                          and "the same formula" not in h.why and "statement" not in h.why for h in blocks):
            out.append({"src": e["src"], "statement": e["statement"], "blocked_by": blocks[0].src,
                        "known": blocks[0].statement, "why": blocks[0].why})
    return len(chosen), out


def cmd_exam(args) -> None:
    """Disguise known problems by code and count how many the engine still recognizes. Nothing here uses a model."""
    import multiprocessing
    import random
    import dedupe
    global _exam_index
    index = _exam_index = load_index(partial=args.partial)
    rng = random.Random(args.seed)
    pool = [e for e in index.entries if e["tier"] in ("bee", "calibration", "contest")]
    chosen = rng.sample(pool, min(args.n, len(pool)))
    with concurrent.futures.ProcessPoolExecutor(6) as ex:
        items = [(e, *it) for e, its in zip(chosen, ex.map(_exam_one, [(e, args.seed) for e in chosen], chunksize=4)) for it in its]
    print(f"{len(chosen)} known problems, {len(items)} disguised copies", flush=True)
    tally, blocked, elsewhere, missed, unread = Counter(), Counter(), Counter(), [], Counter()
    analyses = dedupe.analyze_many([(st, None, "x", True) for _, _, _, st in items])
    same: dict[str, set] = {}   # a known problem often sits in the bank several times: finding any copy counts
    number = {e["src"]: i for i, e in enumerate(index.entries)}
    # a real problem always comes with its exact answer, and no substitution changes that
    jobs = [(st, found, [v for v in (index.value[number[e["src"]]] if kind != "numbers" else float("nan"),
                                     *(a["value"] for a in found)) if v and v == v])
            for (e, kind, _, st), found in zip(items, analyses)]
    with concurrent.futures.ProcessPoolExecutor(6, multiprocessing.get_context("fork")) as ex:
        compared = list(ex.map(_exam_compare, jobs, chunksize=16))
        distinct, wrong = false_blocks(index, args.others, rng, ex)
    for (e, kind, name, st), found, hits in zip(items, analyses, compared):
        if e["src"] not in same:
            same[e["src"]] = {index.group[number[e["src"]]]} | {h.group for h in hits if h.level == "block"}
        shown = [h for h in hits if h.level == "block"] + [h for h in dedupe.lineup(hits) if h.level == "adjudicate"]
        # a line-up shows three of a family that all equal this problem: a reviewer who sees those has seen the original
        family = {h.family for h in hits if h.group in same[e["src"]] and h.family is not None}
        hit = next((h for h in shown if h.group in same[e["src"]] or h.family in family), None)
        elsewhere[kind, name] += not hit and any(h.level == "block" for h in hits)
        tally[kind, name, bool(hit)] += 1
        blocked[kind, name] += bool(hit) and hit.level == "block"
        unread[kind, name] += not found and name != "same text"
        if not hit:
            missed.append({"src": e["src"], "disguise": name, "known": e["statement"], "disguised": st, "read": bool(found)})
    kinds = {}
    for kind, name in dict.fromkeys((k, n) for k, n, _ in tally):
        ok, no = tally[kind, name, True], tally[kind, name, False]
        k = kinds.setdefault(kind, [0, 0])
        k[0] += ok
        k[1] += ok + no
        print(f"  {name:32} {ok:4}/{ok + no:<4} {ok / (ok + no):6.1%}  blocked outright {blocked[kind, name] / (ok + no):6.1%}"
              + (f"  (+{elsewhere[kind, name]} blocked as another known problem)" if elsewhere[kind, name] else "")
              + (f"  ({unread[kind, name]} not readable)" if unread[kind, name] else ""))
    good = True
    for kind, (ok, n) in kinds.items():
        fine = ok / n >= REQUIRED[kind]
        good &= fine
        print(f"{kind:14} {ok / n:6.1%} caught (required {REQUIRED[kind]:.0%}) {'ok' if fine else 'BELOW THE REQUIREMENT'}")
    fine = len(wrong) <= MAX_FALSE_BLOCK * distinct
    good &= fine
    print(f"{'false blocks':14} at most {len(wrong)} of {distinct} real problems ({len(wrong) / max(1, distinct):.1%}) blocked although "
          f"neither wording nor formula agrees (allowed {MAX_FALSE_BLOCK:.0%}) {'ok' if fine else 'ABOVE THE LIMIT'}")
    INDEX.mkdir(parents=True, exist_ok=True)
    (INDEX / "exam-false-blocks.json").write_text(json.dumps(wrong, indent=1, ensure_ascii=False))
    (INDEX / "exam-missed.json").write_text(json.dumps(missed, indent=1, ensure_ascii=False))
    print(f"misses listed in {INDEX / 'exam-missed.json'}")
    if not good:
        raise SystemExit(1)


class BankMissing(Exception):
    """No usable bank: nothing can be called novel."""


def manifest(partial: bool = False) -> dict:
    import dedupe
    f = INDEX / "manifest.json"
    if not f.exists():
        raise BankMissing("the known-problem bank is not built: run `ibee bank fetch`, `read`, `import` and `build`")
    m = json.loads(f.read_text())
    if m["engine"] != dedupe.ENGINE:
        raise BankMissing("the bank was built by another version of the matching engine: run `ibee bank build`")
    if m["missing"] and not partial:
        raise BankMissing(f"the bank is incomplete ({', '.join(m['missing'][:5])}): finish it, then run `ibee bank build`")
    return m


_loaded: dict = {}


def load_index(partial: bool = False):
    """The index, once per process. `partial` accepts an unfinished bank (for looking around, never for a gate)."""
    import pickle
    m = manifest(partial)
    if _loaded.get("version") != m["version"]:
        _loaded.update(version=m["version"], index=pickle.loads((INDEX / "index.pkl").read_bytes()))
    return _loaded["index"]


def cmd_find(args) -> None:
    """Search the bank by formula, words or value."""
    import dedupe
    index = load_index(partial=True)
    found = dedupe.analyze_many([(args.latex, None, "x", True)], workers=1)[0] if args.latex else []
    if args.latex and not found:
        print("the formula could not be read, so only its wording was compared")
    values = [a["value"] for a in found if a["value"]]
    if args.value:
        z = calib._sympy_value(args.value)
        if z is None:
            raise SystemExit(f"cannot read the value {args.value!r}")
        values.append(z.real)
    if args.words:
        want = [dedupe.plain_text(w) for w in args.words]
        hits = [dedupe.Hit("near", "text", e["src"], e["statement"], "contains the words", 1) for e in index.entries
                if all(w in e["text"] for w in want)]
    else:
        hits = dedupe.lineup(dedupe.compare(index, args.latex or "", found, values), 10 ** 6)
    by_src = {e["src"]: e for e in index.entries}
    print(f"{len(hits)} known problems match" + (f"; the closest {args.limit}:" if len(hits) > args.limit else ":"))
    for h in hits[:args.limit]:
        e = by_src[h.src]
        print(f"[{h.level}] {e.get('title') or h.src}: {' '.join(h.statement.split())[:260]}\n      {h.why}" + (f" (+{h.more} more like it)" if h.more else ""))


# ---------------------------------------------------------------- status
def cmd_status(args) -> None:
    known, rows, problems, unresolved = lock(), Counter(), Counter(), []
    missing, unread, short = [], [], []
    for p in papers():
        rows[p["tier"]] += 1
        if any(not path.exists() for _, path in paper_files(p)):
            missing.append(p["id"] + (" (by hand)" if p.get("manual") else ""))
            continue
        data = read_result(p)
        if not data or stale(p, data, known):
            unread.append(p["id"])
            continue
        problems[p["tier"]] += len(data["problems"])
        unresolved += [r["id"] for r in data["problems"] if not usable(r)]
        if data["printed_count"] > len(data["problems"]) + len(data["skipped"]):
            short.append(f"{p['id']} ({len(data['problems']) + len(data['skipped'])} of {data['printed_count']})")
    for tier, n in rows.items():
        print(f"{tier}: {n} papers, {problems[tier]} integrals read")
    for name, L in (("not downloaded", missing), ("not read", unread), ("count does not add up", short),
                    ("unresolved problems", unresolved)):
        if L:
            print(f"{name}: {len(L)}: {', '.join(L[:40])}{' ...' if len(L) > 40 else ''}")
    for f in sorted(IMPORTS.glob("*.jsonl")) if IMPORTS.exists() else []:
        print(f"import {f.stem}: {sum(1 for _ in f.open())} integrals")


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(prog="ibee bank", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("fetch")
    p.add_argument("--only", help="paper ids, comma-separated, * allowed")
    p = sub.add_parser("read")
    p.add_argument("--only")
    p.add_argument("--tier", choices=["bee", "guide", "contest"])
    p.add_argument("--again", action="store_true")
    p.add_argument("--limit", type=int, default=0)
    p.add_argument("--jobs", type=int, default=3, choices=range(1, 5))
    p.add_argument("--model", default=READER_MODEL)
    p.add_argument("--second-model", default=SECOND_MODEL)
    p.add_argument("--effort", default=READER_EFFORT)
    p.add_argument("--timeout-min", type=float, default=30)
    p = sub.add_parser("recheck")
    p.add_argument("--only")
    p = sub.add_parser("accept")
    p.add_argument("id")
    for k in ("--statement", "--answer", "--integrand", "--lower", "--upper"):
        p.add_argument(k)
    p.add_argument("--by", required=True)
    p.add_argument("--note", required=True)
    p = sub.add_parser("import")
    p.add_argument("names", nargs="*", help="which collections (default: all)")
    sub.add_parser("build")
    p = sub.add_parser("exam")
    p.add_argument("--n", type=int, default=250, help="how many known problems to disguise")
    p.add_argument("--others", type=int, default=200, help="how many distinct real problems to test for false blocks")
    p.add_argument("--seed", type=int, default=1)
    p.add_argument("--partial", action="store_true", help="allow an unfinished bank")
    p = sub.add_parser("find", help="search the bank")
    p.add_argument("latex", nargs="?", help=r"a formula, e.g. '\int_0^1 \frac{\ln x}{1+x}\,dx'")
    p.add_argument("--value", help="an exact value in sympy syntax, e.g. 'pi**2/12'")
    p.add_argument("--words", nargs="+", help="LaTeX fragments that must all appear")
    p.add_argument("--limit", type=int, default=12)
    sub.add_parser("status")
    args = ap.parse_args(argv)
    {"fetch": cmd_fetch, "read": cmd_read, "recheck": cmd_recheck, "accept": cmd_accept, "import": cmd_import,
     "build": cmd_build, "exam": cmd_exam, "find": cmd_find, "status": cmd_status}[args.cmd](args)


if __name__ == "__main__":
    main()
