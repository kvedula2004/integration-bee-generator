#!/usr/bin/env python3
"""Difficulty calibration data from the recorded MIT Integration Bee live rounds (2023-2026).

Everything this module downloads or derives is private and lives in calibration/ (gitignored): the
official round PDFs, the results page, each video's captions and chapter list (never the video itself),
and the extracted data. Only code, fitted coefficients and skill text are ever committed.

What the recordings show (pilot, 2026-12-11): every integral runs its full time limit and is judged after
"time is up", so solve times are not observable. What is observable, reliably, is who solved each
integral within its limit. This pipeline extracts exactly that, and nothing about anyone else.

Steps (each one is resumable; `status` says what is next):
  fetch       official round PDFs, the results page, playlist listings, captions + chapters (no video)
  problems    transcribe each round PDF in a headless session; code checks every answer it can
  confirm     second, independent transcription of every integral the answer check could not confirm
  accept      record a person's reading of the PDF where the two transcriptions disagree
  link        a person confirms that a name heard in the captions is a player known under a full name
  correct     a person corrects one player's extracted result (spot-check findings); kept across re-extraction
  skilldata   the numbers the skill edits use: 2023-2025 with the dev integrals' results removed
  calibrate   fit the rater's time correction on the train split -> harness/calibration.json
  neutral     record that an edit to the rater's skills cannot change how it rates, so the fit still applies
  eval        the one-shot 2026 test of the final rubric and correction (rates the test split, then reports)
  outcomes    read each video's captions in a headless session: which problem, who played, who was right
  check       consistency gates over problems and outcomes (counts, bracket, rosters, limits)
  spotcheck   random integrals with timestamped links, for a person to confirm by listening
  report      fit the training years (2023-2025) and compare the rubric anchors with what happened
  splits      fixed dev (40) / train (80) sets from 2023-2025 and the 2026 test set, minus skill look-ups
  rate        sealed difficulty-rater sessions on a split, as `review-run` rates database problems
  bench       how one rubric version's ratings track the fitted solvability on dev or train
  purge       delete captions, chapter lists and the private name map (keeps PDFs and anonymous data)
  status      progress of every step

Headless sessions run like the sealed reviewers (`ibee review-run`): `claude -p` on the Claude Code login
(never an API key), restricted to a scratch directory, no session persistence, structured output only.
Player names are replaced by salted hashes before anything is written; the name map needed for the
spot-check is kept in calibration/names.yaml until `purge`.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import html
import json
import math
import os
import random
import re
import secrets
import shutil
import subprocess
import sys
import tempfile
import time
import uuid
from collections import Counter, defaultdict
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ibee  # noqa: E402  (shared verification, child environment and model)

ROOT = Path(__file__).resolve().parent.parent
CALIB = Path(os.environ.get("IBEE_CALIB", ROOT / "calibration"))
PDFS = CALIB / "pdfs"
MEDIA = CALIB / "media"
PROBS = CALIB / "problems"
OUTCOMES = CALIB / "outcomes"
NAMES = CALIB / "names.yaml"
SALT = CALIB / ".salt"
VIDEOS = CALIB / "videos.yaml"
SPOT = CALIB / "spotcheck.yaml"
CORRECTIONS = CALIB / "corrections.yaml"  # a person's corrections to extracted results (hashes only; kept at purge)
LINKS = CALIB / "links.yaml"  # {solver id: solver id}: one person heard under two names (hashes only; kept at purge)

YEARS = (2023, 2024, 2025, 2026)
ROUNDS = {"regular_season": "RS", "quarterfinal": "QF", "semifinal": "SF", "finals": "F"}
ROUND_TITLES = {"Regular Season": "regular_season", "Quarterfinals": "quarterfinal", "Semifinals": "semifinal",
                "Finals": "finals"}
PLAYLISTS = {2026: "PLL2kM_tcSHFpIyu21Nb_PNtvdVDKSeqtz", 2025: "PLL2kM_tcSHFoP0f9_vSBwp-Ahyx-8OUTz",
             2024: "PLL2kM_tcSHFoZLE5s5WNwYROcefFdexle", 2023: "PLL2kM_tcSHFryncBkm_hGdfCCXxBWOccx"}
SITE = "https://math.mit.edu/~yyao1"
# Seconds per integral, from the official format notes (research/mit-integration-bee.md): 2022-23 used
# 2/2/3/4 minutes, 2024 onward 2/3/4/5. Tiebreakers use their match's limit; lightning rounds are 1 minute.
LIMITS = {2023: {"RS": 120, "QF": 120, "SF": 180, "F": 240},
          2024: {"RS": 120, "QF": 180, "SF": 240, "F": 300}}
LIGHTNING_SEC = 60
ITEM_CODE = {"main": "P", "tiebreaker": "TB", "lightning": "L", "sample": "S"}
DEFAULT_EFFORT = "high"
SPOT_N = 15


class CalibStop(Exception):
    """Infrastructure failure (CLI missing, timeout, usage limit, wrong login): stop the run."""


class CalibInvalid(Exception):
    """A session ran but its output cannot be used (schema, tools, paths): retry or look."""


# ---------------------------------------------------------------- small helpers
def load(path: Path, default=None):
    return yaml.safe_load(path.read_text()) if path.exists() else default


def save(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(yaml.safe_dump(data, sort_keys=False, allow_unicode=True, width=120))
    os.replace(tmp, path)


def limit_for(year: int, rnd: str, item: str) -> int:
    if item == "lightning":
        return LIGHTNING_SEC
    return LIMITS[2023 if year <= 2023 else 2024][rnd]


def problem_id(year: int, rnd: str, match: int, item: str, number: int) -> str:
    where = f"{rnd}{match}" if match else rnd
    return f"mit-{year}-{where}-{ITEM_CODE[item]}{number}"


def _salt() -> str:
    if not SALT.exists():
        SALT.parent.mkdir(parents=True, exist_ok=True)
        SALT.write_text(secrets.token_hex(16))
    return SALT.read_text().strip()


def norm_name(name: str) -> str:
    return " ".join(re.sub(r"[^\w\s'-]", " ", str(name)).casefold().split())


def solver_id(name: str) -> str:
    """Salted hash of a player's name: the same person links across rounds and years, no name is stored."""
    return "s-" + hashlib.sha256(f"{_salt()}:{norm_name(name)}".encode()).hexdigest()[:8]


def remember_names(pairs: dict[str, str]) -> None:
    names = load(NAMES, {}) or {}
    names.update(pairs)
    save(NAMES, names)


def schema_errors(obj, schema: dict, path: str = "$") -> list[str]:
    """Validate structured output against the subset of JSON Schema these sessions use."""
    t = schema.get("type")
    kinds = {"object": dict, "array": list, "string": str, "boolean": bool, "integer": int, "number": (int, float)}
    if t and (not isinstance(obj, kinds[t]) or (t in ("integer", "number") and isinstance(obj, bool))):
        return [f"{path} is not {t}"]
    errs = []
    if "enum" in schema and obj not in schema["enum"]:
        errs.append(f"{path} = {obj!r} is not one of the allowed values")
    if t in ("integer", "number"):
        if "minimum" in schema and obj < schema["minimum"]:
            errs.append(f"{path} below {schema['minimum']}")
        if "maximum" in schema and obj > schema["maximum"]:
            errs.append(f"{path} above {schema['maximum']}")
    if t == "object":
        props = schema.get("properties", {})
        errs += [f"{path}.{k} missing" for k in schema.get("required", []) if k not in obj]
        if schema.get("additionalProperties") is False:
            errs += [f"{path}.{k} not allowed" for k in obj if k not in props]
        for k, sub in props.items():
            if k in obj:
                errs += schema_errors(obj[k], sub, f"{path}.{k}")
    if t == "array" and "items" in schema:
        for i, item in enumerate(obj):
            errs += schema_errors(item, schema["items"], f"{path}[{i}]")
    return errs


def headless(prompt: str, schema: dict, *, box: Path | None = None, tools: str = "", effort: str = DEFAULT_EFFORT,
             system: str = "", timeout_min: float = 30, model: str = "") -> tuple[dict, dict]:
    """One sealed `claude -p` session on the Claude Code login. Returns (structured output, run info)."""
    model = model or ibee.RATER_MODEL
    own_box = box is None
    box = Path(tempfile.mkdtemp(prefix="ibee-calib-")) if own_box else box
    sid = str(uuid.uuid4())
    allowed = [t for t in tools.split(",") if t]
    cmd = [os.environ.get("IBEE_CLAUDE", "claude"), "-p", "--model", model, "--effort", effort,
           "--restricted", "--safe-mode", "--strict-mcp-config", "--tools", tools,
           *(["--allowedTools", *allowed] if allowed else []),
           "--permission-mode", "dontAsk", "--no-session-persistence", "--output-format", "stream-json",
           "--verbose", "--json-schema", json.dumps(schema), "--session-id", sid,
           *(["--append-system-prompt", system] if system else [])]
    start = time.monotonic()
    try:
        r = subprocess.run(cmd, input=prompt, cwd=box, env=ibee._child_env(), capture_output=True, text=True,
                           timeout=timeout_min * 60)
    except FileNotFoundError:
        raise CalibStop("the `claude` CLI was not found on PATH")
    except subprocess.TimeoutExpired:
        raise CalibStop(f"the session took longer than {timeout_min} minutes")
    finally:
        if own_box:
            shutil.rmtree(box, ignore_errors=True)
    events = []
    for line in r.stdout.splitlines():
        try:
            events.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    result = next((e for e in reversed(events) if e.get("type") == "result"), None)
    if r.returncode != 0 or result is None or result.get("is_error"):
        why = (result or {}).get("result") or (r.stderr or "").strip()[-300:] or f"exit {r.returncode}"
        raise CalibStop(f"claude -p failed: {why}")
    init = next((e for e in events if e.get("type") == "system" and e.get("subtype") == "init"), {})
    if init.get("apiKeySource") not in ("none", None):
        raise CalibStop(f"the session authenticated with {init.get('apiKeySource')}, not the Claude Code login")
    problems = []
    if init.get("session_id") != sid:
        problems.append(f"session id {init.get('session_id')} is not the one code assigned")
    if init.get("model") != model:
        problems.append(f"model {init.get('model')} is not {model}")
    extra = set(init.get("tools") or []) - set(allowed) - {"StructuredOutput"}
    if extra:
        problems.append(f"tools beyond the allowed set: {sorted(extra)}")
    inside = box.resolve()
    for e in events:
        for c in ((e.get("message") or {}).get("content") or []) if e.get("type") == "assistant" else []:
            if c.get("type") != "tool_use" or c.get("name") == "StructuredOutput":
                continue
            if c.get("name") not in allowed:
                problems.append(f"used tool {c.get('name')}")
            path = str((c.get("input") or {}).get("file_path") or "")
            if path:
                # a relative path is relative to the session's directory, the box
                target = (Path(path) if Path(path).is_absolute() else box / path).resolve()
                if target != inside and inside not in target.parents:
                    problems.append(f"{c.get('name')} reached outside its directory: {path[:120]}")
    out = result.get("structured_output")
    if out is None:
        problems.append("no structured output")
    else:
        problems += schema_errors(out, schema)[:10]
    if problems:
        raise CalibInvalid("; ".join(problems))
    info = {"session_id": sid, "model": init.get("model"), "cli": init.get("claude_code_version"),
            "effort": effort, "turns": result.get("num_turns"), "cost_usd_estimate": result.get("total_cost_usd"),
            "duration_sec": round(time.monotonic() - start)}
    return out, info


def caption_lines(vid: str) -> list[tuple[float, str]]:
    """Caption cues as (seconds, text). Prefers the creator's track, then the auto-generated one."""
    d = MEDIA / vid
    f = next((d / n for n in ("captions.json3", "video.en-orig.json3", "video.en.json3") if (d / n).exists()), None)
    if f is None:
        return []
    out = []
    for e in json.loads(f.read_text()).get("events", []):
        if not e.get("segs"):
            continue
        text = " ".join("".join(s.get("utf8", "") for s in e["segs"]).split())
        if text:
            out.append((e.get("tStartMs", 0) / 1000, text))
    return out


def start_cues(lines: list[tuple[float, str]]) -> list[float]:
    """Times of each '3, 2, 1, integrate!' (one cue per integral played)."""
    cues = []
    for i, (t, text) in enumerate(lines):
        if re.search(r"\bintegrate\b", text, re.I):
            before = " ".join(x for _, x in lines[max(0, i - 3): i + 1]).lower()
            if re.search(r"\b(one|1)\b[\s,.!]*integrate", before) or re.search(r"\b(three|3)\b", before):
                if not cues or t - cues[-1] > 20:
                    cues.append(t)
    return cues


# ---------------------------------------------------------------- fetch
def _curl(url: str, dest: Path) -> bool:
    dest.parent.mkdir(parents=True, exist_ok=True)
    r = subprocess.run(["curl", "-sfL", "--max-time", "60", "-o", str(dest), url], capture_output=True)
    return r.returncode == 0 and dest.exists() and dest.stat().st_size > 0


def _ytdlp() -> list[str]:
    exe = Path(sys.executable).parent / "yt-dlp"
    if not exe.exists():
        sys.exit("yt-dlp is not installed: .venv/bin/pip install -r requirements-calib.txt")
    return [str(exe), "--quiet", "--no-progress", "--no-warnings", "--sleep-requests", "1"]


def cmd_fetch(args):
    for year in YEARS:
        for rnd in ROUNDS:
            dest = PDFS / f"{year}_{rnd}.pdf"
            if dest.exists() and not args.again:
                continue
            ok = _curl(f"{SITE}/pdf/{year}_{rnd}.pdf", dest)
            print(f"{dest.name}: {'ok' if ok else 'FAILED'}")
            time.sleep(2)
    for page in ("pastresults.html", "integrationbee.html"):
        if not (PDFS / page).exists() or args.again:
            print(f"{page}: {'ok' if _curl(f'{SITE}/{page}', PDFS / page) else 'FAILED'}")
            time.sleep(2)
    videos = load(VIDEOS, []) or []
    if not videos or args.again:
        videos = []
        for year, pl in PLAYLISTS.items():
            r = subprocess.run(_ytdlp() + ["--flat-playlist", "--print", "%(id)s|%(duration)s|%(title)s",
                                           f"https://www.youtube.com/playlist?list={pl}"], capture_output=True, text=True)
            for line in r.stdout.splitlines():
                vid, dur, title = line.split("|", 2)
                rnd = next((v for k, v in ROUND_TITLES.items() if title.rstrip().endswith(k)), None)
                if rnd and str(year) in title:
                    videos.append({"id": vid, "year": year, "round": rnd, "title": title.strip(),
                                   "duration_sec": int(float(dur)) if dur not in ("NA", "") else None})
            time.sleep(2)
        save(VIDEOS, videos)
    for v in videos:
        d = MEDIA / v["id"]
        if (d / "captions.json3").exists() and (d / "chapters.json").exists() and not args.again:
            continue
        d.mkdir(parents=True, exist_ok=True)
        subprocess.run(_ytdlp() + ["--skip-download", "--write-subs", "--write-auto-subs", "--sub-langs", "en,en-orig",
                                   "--sub-format", "json3", "--write-info-json", "-o", str(d / "video.%(ext)s"),
                                   f"https://www.youtube.com/watch?v={v['id']}"], capture_output=True, text=True)
        info = d / "video.info.json"
        if info.exists():
            meta = json.loads(info.read_text())
            (d / "chapters.json").write_text(json.dumps({"title": meta.get("title"), "duration": meta.get("duration"),
                                                         "chapters": meta.get("chapters") or []}, indent=1))
            info.unlink()
        # the original speech-recognition track has the finest cue timing; else whatever English track exists
        track = next((d / n for n in ("video.en-orig.json3", "video.en.json3") if (d / n).exists()), None)
        if track:
            shutil.copy(track, d / "captions.json3")
        for extra in d.glob("video.*"):
            extra.unlink()
        print(f"{v['id']} {v['title']}: captions {'ok' if track else 'MISSING'}")
        time.sleep(3)


# ---------------------------------------------------------------- problems (transcription)
TRANSCRIBE_SCHEMA = {
    "type": "object", "additionalProperties": False, "required": ["problems", "notes"],
    "properties": {
        "notes": {"type": "string"},
        "problems": {"type": "array", "items": {
            "type": "object", "additionalProperties": False,
            "required": ["match", "item", "number", "page", "printed_label", "statement_latex", "answer_latex", "kind",
                         "var", "integrand_sympy", "lower_sympy", "upper_sympy", "answer_sympy", "breakpoints_sympy",
                         "domain_sympy", "notes"],
            "properties": {
                "match": {"type": "integer", "minimum": 0, "maximum": 8},
                "item": {"type": "string", "enum": list(ITEM_CODE)},
                "number": {"type": "integer", "minimum": 1, "maximum": 40},
                "page": {"type": "integer", "minimum": 1},
                "printed_label": {"type": "string"},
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
                "notes": {"type": "string"}}}}}}

TRANSCRIBE_PROMPT = """You are transcribing one official round PDF of the MIT Integration Bee ({year}, {round_name}) for a
research dataset. The file is ./round.pdf ({pages} pages). Read all of it with the Read tool, at most 20 pages per
call (use the pages parameter). Each integral is on its own slide, usually followed by a slide with its answer.

Transcribe EVERY integral in the PDF, in order: main problems, tiebreakers, lightning-round integrals, and any
sample or practice integral (item "sample"). Do not solve anything and do not skip anything.

Fields for each integral:
- match: the match number printed on the slide ("Semifinal #2 Problem 1" gives 2, "Quarterfinal 3 ..." gives 3);
  0 when the round has no matches (regular season, finals).
- item: main | tiebreaker | lightning | sample.
- number: the printed number within its item (Problem 3 gives 3; Tiebreaker 2 gives 2; Lightning 4 gives 4).
- page: the PDF page of the problem slide.
- printed_label: the slide's title exactly as printed.
- statement_latex: the integral exactly as printed, in LaTeX, without the title.
- answer_latex: the official answer exactly as printed on the answer slide ("" if there is no answer slide).
- kind: definite (one plain definite integral that can be evaluated numerically), indefinite (find an
  antiderivative), or other (a limit, a floor or other function applied to an integral, several integrals,
  anything else).
- var: the integration variable.
- integrand_sympy, lower_sympy, upper_sympy: for definite and indefinite integrals, sympy syntax, with the integrand
  exactly as printed (do not simplify it). Bounds are "" for indefinite integrals. All three are "" for kind other.
  Use oo for infinity, pi, E or exp(...), log for the natural log, sqrt, floor, ceiling, Abs, asin, acos, atan, sinh,
  ... and ** for powers. A base-b log is log(t, b).
- answer_sympy: the official answer in sympy syntax ("" if it cannot be written that way). For an indefinite
  integral, an antiderivative without the constant.
- breakpoints_sympy: comma-separated interior points of the interval where the integrand jumps, has a kink or a
  singularity (floors, absolute values, poles); "" if none.
- domain_sympy: for an indefinite integral, "a,b": an interval where the integrand is real and smooth; else "".
- notes: anything uncertain (an illegible symbol, a missing answer slide, an erratum). If the official answer looks
  wrong, still transcribe it as printed and say so here.
"""


def _verification(p: dict) -> dict:
    var = p["var"].strip() or "x"
    if p["kind"] == "definite" and p["integrand_sympy"] and p["lower_sympy"] and p["upper_sympy"] and p["answer_sympy"]:
        v = {"method": "definite", "var": var, "integrand": p["integrand_sympy"], "lower": p["lower_sympy"],
             "upper": p["upper_sympy"], "answer": p["answer_sympy"]}
        bps = [b.strip() for b in p["breakpoints_sympy"].split(",") if b.strip()]
        if bps:
            v["breakpoints"] = bps
        return v
    if p["kind"] == "indefinite" and p["integrand_sympy"] and p["answer_sympy"]:
        v = {"method": "indefinite", "var": var, "integrand": p["integrand_sympy"], "antiderivative": p["answer_sympy"]}
        dom = finite_domain(p["domain_sympy"])
        if dom:
            v["domain"] = dom
        return v
    return {"method": "manual", "var": var}


def finite_domain(text: str) -> list[str] | None:
    """The derivative check samples inside its domain, so an infinite end would test nothing: replace it by a
    finite stretch next to the finite end ([1, oo) becomes [1.5, 3.5])."""
    import sympy as sp
    parts = [d.strip() for d in str(text).split(",") if d.strip()]
    if len(parts) != 2:
        return None
    try:
        lo, hi = (float(sp.N(ibee._sym(d, ibee._locals("x")[1]))) for d in parts)
    except Exception:  # noqa: BLE001 - an unreadable domain falls back to ibee's default
        return None
    if lo != lo or hi != hi or lo >= hi or (lo == float("-inf") and hi == float("inf")):
        return None
    if hi == float("inf"):
        return [str(lo + 0.5), str(lo + 2.5)]
    if lo == float("-inf"):
        return [str(hi - 2.5), str(hi - 0.5)]
    return [str(lo), str(hi)]


def check_answer(statement: str, v: dict, seconds: int = 120) -> tuple[str, str]:
    """ibee's own answer check, with a time limit. pass | fail | error | unstable | manual."""
    if v.get("method") == "manual":
        return "manual", "not a plain integral; the official answer is taken as printed"
    try:
        with ibee._TimeLimit(seconds):
            return ibee.verify_problem({"statement": statement, "verification": v})
    except TimeoutError:
        return "error", f"the check took longer than {seconds}s"


def cmd_problems(args):
    todo = [(y, r) for y in YEARS for r in ROUNDS if args.only in (None, f"{y}_{r}")]
    for year, rnd in todo:
        dest = PROBS / f"{year}_{rnd}.yaml"
        pdf = PDFS / f"{year}_{rnd}.pdf"
        if not pdf.exists():
            print(f"{pdf.name}: missing; run `calib fetch`", file=sys.stderr)
            continue
        if dest.exists() and not args.again:
            if args.recheck:
                _recheck(dest)
            continue
        pages = subprocess.run(["pdfinfo", str(pdf)], capture_output=True, text=True).stdout
        npages = int(re.search(r"Pages:\s+(\d+)", pages).group(1)) if "Pages:" in pages else 0
        box = Path(tempfile.mkdtemp(prefix="ibee-calib-pdf-"))
        try:
            shutil.copy(pdf, box / "round.pdf")
            prompt = TRANSCRIBE_PROMPT.format(year=year, round_name=rnd.replace("_", " "), pages=npages)
            out, info = headless(prompt, TRANSCRIBE_SCHEMA, box=box, tools="Read", effort=args.effort,
                                 timeout_min=args.timeout_min)
        except CalibInvalid as e:
            print(f"{year}_{rnd}: INVALID: {e}", file=sys.stderr)
            continue
        finally:
            shutil.rmtree(box, ignore_errors=True)
        code = ROUNDS[rnd]
        rows, seen = [], Counter()
        for p in out["problems"]:
            pid = problem_id(year, code, p["match"], p["item"], p["number"])
            seen[pid] += 1
            v = _verification(p)
            status, msg = check_answer(p["statement_latex"], v)
            rows.append({"id": pid, "year": year, "round": code, "match": p["match"], "item": p["item"],
                         "number": p["number"], "page": p["page"], "label": p["printed_label"],
                         "limit_sec": limit_for(year, code, p["item"]), "kind": p["kind"], "var": p["var"],
                         "statement": p["statement_latex"], "answer": p["answer_latex"], "verification": v,
                         "sympy": {"integrand": p["integrand_sympy"], "lower": p["lower_sympy"],
                                   "upper": p["upper_sympy"], "answer": p["answer_sympy"]},
                         "check": {"status": status, "message": msg[:300]}, "notes": p["notes"]})
        dupes = sorted(k for k, n in seen.items() if n > 1)
        save(dest, {"pdf": pdf.name, "pages": npages, "transcribed": dt.date.today().isoformat(), "runner": info,
                    "duplicate_ids": dupes, "notes": out["notes"], "problems": rows})
        tally = Counter(r["check"]["status"] for r in rows)
        print(f"{year}_{rnd}: {len(rows)} integrals; " + ", ".join(f"{n} {k}" for k, n in sorted(tally.items()))
              + (f"; DUPLICATE IDS {dupes}" if dupes else ""))


SECOND_NOTE = """
This is an independent second transcription used to cross-check a first one. Transcribe ONLY the integrals whose
problem slides are on these PDF pages: {pages} (their answers are on the slides that follow them). Read those pages
and their answer slides; skip everything else."""


def norm_latex(s: str) -> str:
    """LaTeX with presentation-only differences removed, for comparing two transcriptions of one slide."""
    s = str(s)
    s = re.sub(r"\\(left|right|bigl|bigr|Bigl|Bigr|big|Big|biggl|biggr|displaystyle|textstyle|limits|nolimits)"
               r"(?![A-Za-z])", "", s)
    s = re.sub(r"\\[,;:! ]|\\quad|\\qquad|~", "", s)
    s = re.sub(r"\\(?:mathrm|operatorname|text|rm)\s*\{\s*([A-Za-z]+)\s*\}",  # \mathrm{d} -> d, \operatorname{sech} -> \sech
               lambda m: "d" if m.group(1) == "d" else "\\" + m.group(1), s)
    s = re.sub(r"\\[dt]frac", r"\\frac", s)
    s = s.replace("\\ln", "\\log").replace("\\cdot", "").replace("\\times", "*")
    s = re.sub(r"\s+", "", s)
    for _ in range(3):
        s = re.sub(r"([_^])\{(\\?[A-Za-z0-9]+)\}", r"\1\2", s)  # ^{2} -> ^2, _{0} -> _0
    return s


def _latex_value(s: str):
    """A numeric value for a LaTeX answer, or None."""
    import sympy as sp
    from sympy.parsing.latex import parse_latex
    try:
        e = parse_latex(str(s).replace("\\log", "\\ln"))
        e = e.subs({sp.Symbol("pi"): sp.pi, sp.Symbol("e"): sp.E})
        if e.free_symbols:
            return None
        return complex(sp.N(e, 30))
    except Exception:  # noqa: BLE001 - unparseable LaTeX just has no numeric value
        return None


def _sympy_value(s: str, var: str = "x"):
    import sympy as sp
    try:
        e = ibee._sym(s, ibee._locals(var or "x")[1])
        return None if e.free_symbols else complex(sp.N(e, 30))
    except Exception:  # noqa: BLE001
        return None


def same_answer(first: dict, second: dict) -> bool:
    if norm_latex(first["answer"]) == norm_latex(second["answer_latex"]):
        return True
    a = [_latex_value(first["answer"]), _sympy_value((first.get("sympy") or {}).get("answer", ""), first.get("var"))]
    b = [_latex_value(second["answer_latex"]), _sympy_value(second["answer_sympy"], second["var"])]
    return any(x is not None and y is not None and abs(x - y) <= 1e-9 * max(1.0, abs(y)) for x in a for y in b)


def cmd_second_pass(args) -> None:
    """Independent second transcription of every integral the answer check could not confirm."""
    for year, rnd in [(y, r) for y in YEARS for r in ROUNDS if args.only in (None, f"{y}_{r}")]:
        dest = PROBS / f"{year}_{rnd}.yaml"
        data = load(dest)
        if not data:
            continue
        todo = [p for p in data["problems"] if p["check"]["status"] != "pass" and ("second" not in p or args.again)]
        if not todo:
            continue
        pages = ", ".join(str(p["page"]) for p in todo)
        box = Path(tempfile.mkdtemp(prefix="ibee-calib-pdf2-"))
        try:
            shutil.copy(PDFS / data["pdf"], box / "round.pdf")
            prompt = TRANSCRIBE_PROMPT.format(year=year, round_name=rnd.replace("_", " "), pages=data["pages"]) \
                + SECOND_NOTE.format(pages=pages)
            out, info = headless(prompt, TRANSCRIBE_SCHEMA, box=box, tools="Read", effort=args.effort,
                                 timeout_min=args.timeout_min)
        except CalibInvalid as e:
            print(f"{year}_{rnd}: second pass INVALID: {e}", file=sys.stderr)
            continue
        finally:
            shutil.rmtree(box, ignore_errors=True)
        again = {problem_id(year, ROUNDS[rnd], q["match"], q["item"], q["number"]): q for q in out["problems"]}
        agree = 0
        for p in todo:
            q = again.get(p["id"])
            if q is None:
                p["second"] = {"agree": False, "why": "the second transcription did not include it",
                               "session_id": info["session_id"]}
                continue
            st, an = norm_latex(p["statement"]) == norm_latex(q["statement_latex"]), same_answer(p, q)
            p["second"] = {"agree": st and an, "statement_match": st, "answer_match": an,
                           "session_id": info["session_id"],
                           **({} if st and an else {"statement": q["statement_latex"], "answer": q["answer_latex"]})}
            agree += st and an
        save(dest, data)
        print(f"{year}_{rnd}: second pass {agree}/{len(todo)} agree")


def cmd_accept(args) -> None:
    """Record a person's (or the main session's) reading of the PDF for a problem the two passes disagree on."""
    for y in YEARS:
        for r in ROUNDS:
            dest = PROBS / f"{y}_{r}.yaml"
            data = load(dest)
            hit = [p for p in (data or {}).get("problems", []) if p["id"] == args.id]
            if hit:
                p = hit[0]
                if args.statement:
                    p["statement"] = args.statement
                if args.answer:
                    p["answer"] = args.answer
                p["accepted"] = {"by": args.by, "date": dt.date.today().isoformat(), "note": args.note}
                save(dest, data)
                print(f"{args.id}: accepted ({args.note})")
                return
    sys.exit(f"{args.id}: not found")


def problem_usable(p: dict) -> bool:
    """Numerically verified, or two independent transcriptions agree, or a person read the PDF and accepted it."""
    return p["check"]["status"] == "pass" or (p.get("second") or {}).get("agree") is True or bool(p.get("accepted"))


def _recheck(dest: Path) -> None:
    data = load(dest)
    for r in data["problems"]:
        v = r["verification"]
        if v.get("method") == "indefinite" and "domain" in v:
            dom = finite_domain(",".join(map(str, v["domain"])))
            v.pop("domain")
            if dom:
                v["domain"] = dom
        r["check"] = dict(zip(("status", "message"), check_answer(r["statement"], v)))
        r["check"]["message"] = r["check"]["message"][:300]
    save(dest, data)
    print(f"{dest.stem}: rechecked " + ", ".join(f"{n} {k}" for k, n in
                                                Counter(r["check"]["status"] for r in data["problems"]).items()))


def round_problems(year: int, rnd: str) -> list[dict]:
    return (load(PROBS / f"{year}_{rnd}.yaml", {}) or {}).get("problems", [])


# ---------------------------------------------------------------- rosters
def rosters() -> dict[int, dict]:
    """Qualifiers and top four per year from the official results page (2026 is not posted yet)."""
    page = PDFS / "pastresults.html"
    if not page.exists():
        return {}
    text = re.sub(r"<script.*?</script>|<style.*?</style>", " ", page.read_text(errors="replace"), flags=re.S)
    lines = [ln.strip() for ln in html.unescape(re.sub(r"<[^>]+>", "\n", text)).splitlines() if ln.strip()]
    out, year, mode = {}, None, None
    for ln in lines:
        if m := re.fullmatch(r"(\d{4}) Results", ln):
            year, mode = int(m.group(1)), None
            out[year] = {"qualifiers": [], "top4": [], "champion": None}
        elif year is None:
            continue
        elif ln.startswith("The top four"):
            mode = "top4"
        elif re.fullmatch(rf"{year} Qualifiers", ln):
            mode = None
        elif ln.startswith("The following students qualified"):
            mode = "qualifiers"
        elif ln.startswith("From left to right"):
            mode = None
        elif mode == "top4" and len(out[year]["top4"]) < 4:
            champ = "(Grand Integrator)" in ln
            name = ln.replace("(Grand Integrator)", "").strip()
            out[year]["top4"].append(name)
            if champ:
                out[year]["champion"] = name
        elif mode == "qualifiers" and re.fullmatch(r"[^\d:()]{3,60}", ln):
            out[year]["qualifiers"].append(ln)
    return out


# ---------------------------------------------------------------- outcomes (captions)
OUTCOME_PROMPT = """You are extracting results from the caption transcript of one recorded MIT Integration Bee round,
for a research dataset of how often top players solve each integral within its time limit.

Video: {title} ({year}, {round_name}).
How the round works: {rules}
Every integral starts with "3, 2, 1, integrate!", runs its full time limit, and is judged after "time is up". Players
box or circle an answer; only correctness matters for this dataset (no solve times are needed).

Chapters (start second: title):
{chapters}

Integrals in this round's official PDF (id: printed label: statement => official answer):
{problems}

{roster}

The transcript is in ./transcript.txt, one caption cue per line as "[seconds] text". Captions are automatic and
garble names and math; use context (chapter titles, the host reading the answer, scores) to resolve them.
Code found these candidate start cues (seconds): {cues}

For EVERY integral actually played (each "3, 2, 1, integrate"), report:
- problem_id: the id from the list above ("unlisted" only if it is truly not in the list).
- chapter: the chapter it falls in. start_sec: the integrate cue. verdict_sec: when the result is announced.
- limit_sec: the time limit the host states or implies for it (0 if never stated).
- players: everyone at the boards for it, with board (regular season: 1-4 in the order the host calls them up,
  or as the host numbers them; playoff rounds: 0) and result: correct | incorrect | unknown.
  correct = the host says they are correct, gain points, or solved it. incorrect = wrong, lose points, "neither
  player", no answer. unknown = the transcript does not make it clear. Never guess.
- confidence: high | medium | low, and notes for anything ambiguous (who was on which board, a disputed answer, a
  replayed integral, an erratum).
Also report each playoff match (chapter, players, winner, final score as announced), and any heard name you could
not match to the roster.
"""

RULES = {
    "regular_season": "16 qualifiers; before each integral the host calls four players to boards 1-4. Results are "
                      "announced by board number (e.g. 'boards one and two gain two points' means boards 1 and 2 "
                      "solved it and boards 3 and 4 did not). Each player plays 5 of the 20 integrals.",
    "quarterfinal": "Eight players in four one-on-one matches. Results are announced by name ('Karthik is correct', "
                    "'both players are correct', 'neither player got it'). Tiebreak integrals may follow, including "
                    "sudden-death integrals with a bell and one-minute lightning integrals.",
    "semifinal": "Four players in two one-on-one matches. Results are announced by name. Tiebreak integrals may "
                 "follow (sudden death with a bell, lightning).",
    "finals": "The two finalists play five integrals; most correct wins. Results are announced by name. Tiebreak "
              "and lightning integrals may follow a tie.",
}


def outcome_schema(ids: list[str], names: list[str] | None) -> dict:
    name = {"type": "string", **({"enum": names + ["unknown"]} if names else {})}
    return {
        "type": "object", "additionalProperties": False,
        "required": ["integrals", "matches", "unmatched_names", "notes"],
        "properties": {
            "notes": {"type": "string"},
            "unmatched_names": {"type": "array", "items": {"type": "string"}},
            "matches": {"type": "array", "items": {
                "type": "object", "additionalProperties": False,
                "required": ["chapter", "players", "winner", "final_score"],
                "properties": {"chapter": {"type": "string"}, "players": {"type": "array", "items": name},
                               "winner": name, "final_score": {"type": "string"}}}},
            "integrals": {"type": "array", "items": {
                "type": "object", "additionalProperties": False,
                "required": ["problem_id", "chapter", "start_sec", "verdict_sec", "limit_sec", "players", "confidence",
                             "notes"],
                "properties": {
                    "problem_id": {"type": "string", "enum": ids + ["unlisted"]},
                    "chapter": {"type": "string"},
                    "start_sec": {"type": "number", "minimum": 0},
                    "verdict_sec": {"type": "number", "minimum": 0},
                    "limit_sec": {"type": "integer", "minimum": 0, "maximum": 600},
                    "confidence": {"type": "string", "enum": ["high", "medium", "low"]},
                    "notes": {"type": "string"},
                    "players": {"type": "array", "items": {
                        "type": "object", "additionalProperties": False, "required": ["name", "board", "result"],
                        "properties": {"name": name, "board": {"type": "integer", "minimum": 0, "maximum": 4},
                                       "result": {"type": "string",
                                                  "enum": ["correct", "incorrect", "unknown"]}}}}}}}}}


def _year_names(year: int) -> list[str] | None:
    """The roster to match names against: the official one, or (2026) the names the regular season produced."""
    official = rosters().get(year, {}).get("qualifiers")
    if official:
        return official
    rs = next((v for v in load(VIDEOS, []) or [] if v["year"] == year and v["round"] == "regular_season"), None)
    data = load(OUTCOMES / f"{rs['id']}.yaml") if rs else None
    if not data:
        return None
    names = load(NAMES, {}) or {}
    seen = {pl["solver"] for i in data["integrals"] for pl in i["players"]}
    return sorted(names[s] for s in seen if s in names) or None


def cmd_outcomes(args):
    videos = [v for v in load(VIDEOS, []) or [] if args.only in (None, v["id"], f"{v['year']}_{v['round']}")]
    # the regular season first: in a year without an official roster it supplies the names
    videos.sort(key=lambda v: (v["year"], list(ROUNDS).index(v["round"])))
    for v in videos:
        dest = OUTCOMES / f"{v['id']}.yaml"
        if dest.exists() and not args.again:
            continue
        lines = caption_lines(v["id"])
        chapters = json.loads((MEDIA / v["id"] / "chapters.json").read_text()).get("chapters", []) \
            if (MEDIA / v["id"] / "chapters.json").exists() else []
        probs = round_problems(v["year"], v["round"])
        if not lines or not probs:
            print(f"{v['id']}: {'no captions' if not lines else 'no transcribed problems'}; skipped", file=sys.stderr)
            continue
        names = _year_names(v["year"])
        if v["round"] != "regular_season" and not names:
            print(f"{v['id']}: no roster for {v['year']} yet; run the regular season first", file=sys.stderr)
            continue
        roster = ("Official roster for this year (use these spellings):\n" + "\n".join(f"- {n}" for n in names)) \
            if names else "No official roster is posted for this year: write each name as the host says it, spelled " \
                          "consistently, and use the same spelling for the same person throughout."
        prompt = OUTCOME_PROMPT.format(
            title=v["title"], year=v["year"], round_name=v["round"].replace("_", " "), rules=RULES[v["round"]],
            chapters="\n".join(f"{int(c['start_time'])}: {c['title']}" for c in chapters) or "(none)",
            problems="\n".join(f"{p['id']}: {p['label']}: {' '.join(p['statement'].split())} => "
                               f"{' '.join(str(p['answer']).split())}" for p in probs),
            roster=roster, cues=", ".join(f"{c:.0f}" for c in start_cues(lines)) or "(none found)")
        box = Path(tempfile.mkdtemp(prefix="ibee-calib-cap-"))
        try:
            (box / "transcript.txt").write_text("\n".join(f"[{t:.1f}] {x}" for t, x in lines) + "\n")
            out, info = headless(prompt, outcome_schema([p["id"] for p in probs], names), box=box, tools="Read",
                                 effort=args.effort, timeout_min=args.timeout_min)
        except CalibInvalid as e:
            print(f"{v['id']}: INVALID: {e}", file=sys.stderr)
            continue
        finally:
            shutil.rmtree(box, ignore_errors=True)
        pairs = {}

        def sid(name: str) -> str:
            if name == "unknown":
                return "unknown"
            s = solver_id(name)
            pairs[s] = name
            return s
        integrals = [{"problem": i["problem_id"], "chapter": i["chapter"], "start_sec": round(i["start_sec"], 1),
                      "verdict_sec": round(i["verdict_sec"], 1), "limit_stated_sec": i["limit_sec"],
                      "players": [{"solver": sid(p["name"]), "board": p["board"], "result": p["result"]}
                                  for p in i["players"]],
                      "confidence": i["confidence"], "notes": i["notes"]} for i in out["integrals"]]
        matches = [{"chapter": m["chapter"], "players": [sid(n) for n in m["players"]], "winner": sid(m["winner"]),
                    "final_score": m["final_score"]} for m in out["matches"]]
        for i in integrals:  # scrub only once every name in the video is known
            i["notes"] = _scrub(i["notes"], pairs)
        for m in matches:
            m["final_score"] = _scrub(m["final_score"], pairs)
        remember_names(pairs)
        save(dest, {"video": v["id"], "year": v["year"], "round": v["round"], "title": v["title"],
                    "extracted": dt.date.today().isoformat(), "runner": info, "start_cues": len(start_cues(lines)),
                    "integrals": integrals, "matches": matches, "unmatched_names": len(out["unmatched_names"]),
                    "notes": _scrub(out["notes"], pairs)})
        print(f"{v['id']} {v['title']}: {len(integrals)} integrals, {len(matches)} matches, "
              f"{len(out['unmatched_names'])} unmatched names")


# a caption spelling the extractor quotes ("captioned 'Yacob'") is a name even when it matches no player
QUOTED_NAME = re.compile(r"(['\"])[A-Z][a-z]+(?:[ -][A-Z][a-z]+){0,2}\1")


def _name_tokens(pairs: dict[str, str]) -> dict[str, str]:
    """{token: replacement} for every full name and name part (two letters or more; matched in any case), longest
    first. A part two players share becomes [name], so a note never points at the wrong id."""
    owners: dict[str, set] = {}
    for s, name in pairs.items():
        for part in {name, *re.split(r"[\s\-]+", name)}:
            if len(re.findall(r"[^\W\d_]", part)) >= 2:
                owners.setdefault(part.lower(), set()).add(s)
    return {t: (next(iter(ids)) if len(ids) == 1 else "[name]")
            for t, ids in sorted(owners.items(), key=lambda kv: -len(kv[0]))}


def _scrub(text: str, pairs: dict[str, str]) -> str:
    """Replace player names in free text with their ids, so notes carry no names."""
    for token, rep in _name_tokens(pairs).items():
        text = re.sub(rf"\b{re.escape(token)}\b", rep, text, flags=re.I)
    return QUOTED_NAME.sub(lambda m: f"{m.group(1)}[heard name]{m.group(1)}", text)


def _strip_free_text(o):
    """The extractor's own words (notes, final-score remarks) come from the captions and can hold any misspelling
    of a name, which no name list catches. At purge only the structure stays: notes empty, scores as digits."""
    if isinstance(o, dict):
        out = {}
        for k, v in o.items():
            if k == "notes" and isinstance(v, str):
                out[k] = ""
            elif k == "final_score" and isinstance(v, str):
                m = re.match(r"\s*(\d+)\s*-\s*(\d+)", v)
                out[k] = f"{m[1]}-{m[2]}" if m else ""
            else:
                out[k] = _strip_free_text(v)
        return out
    if isinstance(o, list):
        return [_strip_free_text(v) for v in o]
    return o


NAMED_FILES = lambda: [*sorted(OUTCOMES.glob("*.yaml")), SPOT, CORRECTIONS, LINKS, VIDEOS]  # data drawn from captions


def name_residue(pairs: dict[str, str]) -> list[str]:
    """Files under calibration/ that still contain a known name (raw text, every field)."""
    left = []
    for f in NAMED_FILES():
        if f.exists():
            text = f.read_text()
            hit = next((t for t in _name_tokens(pairs) if re.search(rf"\b{re.escape(t)}\b", text, flags=re.I)), None)
            if hit:
                left.append(f"{f.relative_to(CALIB)} ({len(hit)}-letter name)")
    return left


# ---------------------------------------------------------------- check
def links() -> dict[str, str]:
    return load(LINKS, {}) or {}


def cmd_link(args) -> None:
    """Record that a name heard in the captions (e.g. a first name in 2026, which has no official roster) is a
    player known under a full name, so their results share one ability across years. A person confirms it."""
    names = load(NAMES, {}) or {}
    a, b = solver_id(args.heard), solver_id(args.full)
    if a not in names:
        sys.exit(f"{args.heard!r} is not a name in the extracted outcomes")
    if a == b:
        sys.exit("the two names are the same after normalizing")
    years = {d["year"] for d in all_outcomes() for i in d["integrals"] for p in i["players"] if p["solver"] == a}
    both = {d["year"] for d in all_outcomes() for i in d["integrals"] for p in i["players"] if p["solver"] == b}
    if years & both:
        sys.exit(f"both names play in {sorted(years & both)}: they are two people")
    got = links()
    got[a] = b
    save(LINKS, got)
    remember_names({b: args.full})
    print(f"linked {args.heard!r} ({sorted(years)}) -> {args.full!r} ({sorted(both) or 'no other results'})")


def load_outcome(vid: str) -> dict | None:
    """A video's extracted outcomes with every recorded correction applied (corrections survive re-extraction)."""
    data = load(OUTCOMES / f"{vid}.yaml")
    if not data:
        return data
    for c in load(CORRECTIONS, []) or []:
        if c["video"] != vid:
            continue
        for i in data["integrals"]:
            if i["problem"] == c["problem"] and abs(i["start_sec"] - c["start_sec"]) < 5:
                for pl in i["players"]:
                    if pl["solver"] == c["solver"]:
                        pl["result"] = c["result"]
                        i["corrected"] = True
    return data


def all_outcomes() -> list[dict]:
    return [load_outcome(f.stem) for f in sorted(OUTCOMES.glob("*.yaml"))]


def cmd_correct(args) -> None:
    """Record a person's correction of one player's result on one integral (e.g. from the spot-check)."""
    data = load(OUTCOMES / f"{args.video}.yaml")
    if not data:
        sys.exit(f"no outcomes for video {args.video}")
    sid = solver_id(args.player)
    hits = [i for i in data["integrals"] if i["problem"] == args.problem
            and any(pl["solver"] == sid for pl in i["players"])]
    if len(hits) != 1:
        sys.exit(f"{args.player!r} played {args.problem} in {args.video} {len(hits)} times, not once")
    got = [c for c in load(CORRECTIONS, []) or []
           if not (c["video"] == args.video and c["problem"] == args.problem and c["solver"] == sid)]
    got.append({"video": args.video, "problem": args.problem, "start_sec": hits[0]["start_sec"], "solver": sid,
                "result": args.result, "by": args.by, "date": dt.date.today().isoformat(), "note": args.note})
    save(CORRECTIONS, got)
    print(f"{args.problem} ({args.video}): {args.player} -> {args.result}")


def excluded(i: dict, p: dict | None) -> str | None:
    """Why an extracted integral is left out of the fit, or None. One rule set for `check` and the fit."""
    if p is None:
        return "not in the round PDFs"
    if not problem_usable(p):
        return "statement or answer not confirmed"
    if i["confidence"] == "low":
        return f"low-confidence extraction ({i['notes'][:80]})"
    if i["limit_stated_sec"] and abs(i["limit_stated_sec"] - p["limit_sec"]) > 1:
        return f"stated limit {i['limit_stated_sec']}s vs rules {p['limit_sec']}s"
    if i["verdict_sec"] - i["start_sec"] < p["limit_sec"] - 10:
        # a bell or an early stop: the players who missed did not get the full limit
        return (f"verdict {i['verdict_sec'] - i['start_sec']:.0f}s after the start, before the {p['limit_sec']}s "
                f"limit (bell or early stop)")
    return None


def observations() -> list[dict]:
    """One row per (player, integral) result that the fit uses: correct or not within the integral's limit.

    Unannounced results and excluded integrals are dropped. A player the captions never name becomes a one-off
    solver (`anon-...`), so anonymous results still count without being pooled into one fake player."""
    probs = {p["id"]: p for y in YEARS for r in ROUNDS for p in round_problems(y, r)}
    same = links()
    rows = []
    for v in load(VIDEOS, []) or []:
        data = load_outcome(v["id"])
        for n, i in enumerate((data or {}).get("integrals", [])):
            p = probs.get(i["problem"])
            if excluded(i, p):
                continue
            for k, pl in enumerate(i["players"]):
                if pl["result"] not in ("correct", "incorrect"):
                    continue
                solver = same.get(pl["solver"], pl["solver"]) if pl["solver"] != "unknown" \
                    else f"anon-{v['id']}-{n}-{k}"
                rows.append({"problem": p["id"], "year": p["year"], "round": p["round"], "item": p["item"],
                             "limit_sec": p["limit_sec"], "solver": solver, "solved": pl["result"] == "correct",
                             "video": v["id"], "start_sec": i["start_sec"]})
    return rows


def check_report() -> tuple[list[str], list[str]]:
    """(failures, warnings). Failures block using the data; warnings are listed for a person to read."""
    fails, warns = [], []
    videos = load(VIDEOS, []) or []
    probs = {p["id"]: p for y in YEARS for r in ROUNDS for p in round_problems(y, r)}
    for y in YEARS:
        for r in ROUNDS:
            data = load(PROBS / f"{y}_{r}.yaml")
            if data is None:
                fails.append(f"{y}_{r}: not transcribed")
                continue
            if data.get("duplicate_ids"):
                fails.append(f"{y}_{r}: duplicate problem ids {data['duplicate_ids']}")
            for p in data["problems"]:
                if not problem_usable(p):
                    sec = p.get("second")
                    fails.append(f"{p['id']}: not confirmed (answer check {p['check']['status']}; second pass "
                                 f"{'not run' if sec is None else 'disagrees: ' + str(sec.get('why') or '')}"
                                 f"{'' if sec is None or sec.get('why') else ('statement ' if not sec.get('statement_match') else '') + ('answer' if not sec.get('answer_match') else '')})")
    by_year = defaultdict(dict)
    for v in videos:
        data = load_outcome(v["id"])
        if data is None:
            fails.append(f"{v['id']} ({v['title']}): outcomes not extracted")
            continue
        by_year[v["year"]][v["round"]] = data
        code = ROUNDS[v["round"]]
        played = Counter(i["problem"] for i in data["integrals"])
        if len(data["integrals"]) != data.get("start_cues"):
            warns.append(f"{v['title']}: {len(data['integrals'])} integrals vs {data.get('start_cues')} start cues")
        for pid, n in played.items():
            if pid == "unlisted":
                warns.append(f"{v['title']}: {n} unlisted integral(s); left out of the data")
            elif n > 1:
                warns.append(f"{v['title']}: {pid} played {n} times")
        for i in data["integrals"]:
            where = f"{v['title']} {i['problem']} @{i['start_sec']:.0f}s"
            res = [p["result"] for p in i["players"]]
            if "unknown" in res:
                warns.append(f"{where}: {res.count('unknown')} result(s) not announced; left out of the data")
            p = probs.get(i["problem"])
            why = excluded(i, p)
            if p and why:
                warns.append(f"{where}: {why}; left out of the fit")
            if code == "RS":
                boards = sorted(pl["board"] for pl in i["players"])
                if boards != [1, 2, 3, 4]:
                    fails.append(f"{where}: regular season boards {boards}, not 1-4")
            elif len(i["players"]) != 2:
                fails.append(f"{where}: {len(i['players'])} players in a one-on-one round")
        if code == "RS":
            mains = [i for i in data["integrals"] if probs.get(i["problem"], {}).get("item") == "main"]
            per = Counter(pl["solver"] for i in mains for pl in i["players"] if pl["solver"] != "unknown")
            if len(mains) != 20:
                fails.append(f"{v['title']}: {len(mains)} main integrals, not 20")
            unnamed = sum(pl["solver"] == "unknown" for i in mains for pl in i["players"])
            if not per:  # e.g. 2023: groups were shown on a slide and results called by board only
                warns.append(f"{v['title']}: the captions never name the players; its results count as anonymous")
            elif len(per) > 16 or set(per.values()) != {5} or unnamed != 5 * (16 - len(per)):
                fails.append(f"{v['title']}: {len(per)} named players with appearances "
                             f"{sorted(Counter(per.values()).items())} and {unnamed} unnamed slots (want 16 players x 5)")
            elif unnamed:
                warns.append(f"{v['title']}: {16 - len(per)} player(s) never named; their {unnamed} results count as "
                             f"anonymous")
        else:
            for m in data["matches"]:
                if m["winner"] not in m["players"]:
                    fails.append(f"{v['title']} {m['chapter']}: winner is not one of the players")
                # a match's integrals are the ones its two players played (finals and tiebreakers span chapters)
                ints = [i for i in data["integrals"] if {pl["solver"] for pl in i["players"]} == set(m["players"])]
                wins = Counter(pl["solver"] for i in ints for pl in i["players"] if pl["result"] == "correct")
                loser = next((s for s in m["players"] if s != m["winner"]), None)
                if loser and wins[loser] > wins[m["winner"]]:
                    warns.append(f"{v['title']} {m['chapter']}: the winner solved fewer integrals than the loser "
                                 f"({wins[m['winner']]} vs {wins[loser]}); check speed/bell tiebreaks")
    ros = rosters()
    for year, rounds in by_year.items():
        want = {"quarterfinal": 8, "semifinal": 4, "finals": 2}
        players = {r: {pl["solver"] for i in d["integrals"] for pl in i["players"]} - {"unknown"}
                   for r, d in rounds.items()}
        winners = {r: {m["winner"] for m in d["matches"]} for r, d in rounds.items()}
        for r, n in want.items():
            if r not in players:
                continue
            unnamed = any(pl["solver"] == "unknown" for i in rounds[r]["integrals"] for pl in i["players"])
            if len(players[r]) > n or (len(players[r]) < n and not unnamed):
                fails.append(f"{year} {r}: {len(players[r])} named players, want {n}")
            elif len(players[r]) < n:
                warns.append(f"{year} {r}: {len(players[r])} named players of {n}; the rest count as anonymous")
        for a, b in (("quarterfinal", "semifinal"), ("semifinal", "finals")):
            if a in winners and b in players and winners[a] != players[b]:
                fails.append(f"{year}: {a} winners are not the {b} players")
        if players.get("regular_season"):  # only when the regular season names its players
            anonymous = 16 - len(players["regular_season"])  # regular-season players the captions never name
            roster = {solver_id(n) for n in ros.get(year, {}).get("qualifiers") or []}
            for r in ("quarterfinal", "semifinal", "finals"):
                extra = players.get(r, set()) - players["regular_season"]
                if len(extra) > anonymous or (roster and not extra <= roster):
                    fails.append(f"{year} {r}: a player who did not play the regular season")
                elif extra:
                    warns.append(f"{year} {r}: {len(extra)} player(s) unnamed in the regular season; their "
                                 f"regular-season results stay anonymous")
        if ros.get(year, {}).get("top4") and "semifinal" in players:
            if {solver_id(n) for n in ros[year]["top4"]} != players["semifinal"]:
                fails.append(f"{year}: semifinal players differ from the official top four")
        champ = ros.get(year, {}).get("champion")
        if champ and "finals" in winners and winners["finals"] != {solver_id(champ)}:
            fails.append(f"{year}: finals winner is not the official Grand Integrator")
    return fails, warns


def cmd_check(_args):
    fails, warns = check_report()
    for w in warns:
        print(f"warn  {w}")
    for f in fails:
        print(f"FAIL  {f}")
    print(f"-- {len(fails)} failures, {len(warns)} warnings")
    if fails:
        sys.exit(1)


# ---------------------------------------------------------------- spot-check
def cmd_spotcheck(args):
    state = load(SPOT, {}) or {}
    if args.confirm or args.wrong:
        if not state.get("items"):
            sys.exit("no spot-check sample yet: run `calib spotcheck` first")
        for it in state["items"]:
            if args.confirm == ["all"] or it["key"] in (args.confirm or []):
                it["confirmed"] = True
            if it["key"] in (args.wrong or []):
                it["confirmed"] = False
        save(SPOT, state)
    elif not state.get("items") or args.again:
        probs = {p["id"]: p for y in YEARS for r in ROUNDS for p in round_problems(y, r)}
        pool = [(d, i) for d in all_outcomes() for i in d["integrals"]  # only integrals the fit uses
                if not excluded(i, probs.get(i["problem"]))]
        rng = random.Random(args.seed)
        by_round = defaultdict(list)
        for d, i in pool:
            by_round[d["round"]].append((d, i))
        picked = []
        while len(picked) < min(SPOT_N, len(pool)):
            for r in ROUNDS:
                rest = [x for x in by_round[r] if x not in picked]
                if rest and len(picked) < SPOT_N:
                    picked.append(rng.choice(rest))
        state = {"created": dt.date.today().isoformat(), "seed": args.seed, "items": [
            {"key": f"{d['video']}@{int(i['start_sec'])}", "video": d["video"], "problem": i["problem"],
             "start_sec": i["start_sec"], "verdict_sec": i["verdict_sec"],
             "players": [{"solver": p["solver"], "board": p["board"], "result": p["result"]} for p in i["players"]],
             "confirmed": None} for d, i in picked]}
        save(SPOT, state)
    names = load(NAMES, {}) or {}
    for it in state["items"]:
        mark = "fixed" if it["confirmed"] is False and _corrected(it) else \
            {True: "ok", False: "WRONG", None: "?"}[it["confirmed"]]
        who = ", ".join(f"{('board ' + str(p['board']) + ' ') if p['board'] else ''}{names.get(p['solver'], p['solver'])}"
                        f" {p['result']}" for p in it["players"])
        print(f"[{mark:5}] {it['key']}  {it['problem']}\n        start  https://youtu.be/{it['video']}?t="
              f"{max(0, int(it['start_sec']) - 5)}\n        result https://youtu.be/{it['video']}?t="
              f"{max(0, int(it['verdict_sec']) - 10)}\n        {who}")
    done = [it["confirmed"] for it in state["items"]]
    fixed = sum(1 for it in state["items"] if it["confirmed"] is False and _corrected(it))
    print(f"-- {done.count(True)} confirmed, {fixed} wrong and corrected, {done.count(False) - fixed} wrong, "
          f"{done.count(None)} unchecked of {len(done)}")


def _corrected(it: dict) -> bool:
    """A spot-check item found wrong whose integral now carries a recorded correction."""
    return any(c["video"] == it["video"] and c["problem"] == it["problem"]
               and abs(c["start_sec"] - it["start_sec"]) < 5 for c in load(CORRECTIONS, []) or [])


def spotcheck_passed() -> bool:
    items = (load(SPOT, {}) or {}).get("items") or []
    return bool(items) and all(it["confirmed"] is True or (it["confirmed"] is False and _corrected(it))
                               for it in items)


# ---------------------------------------------------------------- purge, status
def cmd_purge(args):
    if not spotcheck_passed() and not args.force:
        sys.exit("the spot-check has not passed: purging now would remove what it needs (use --force to purge anyway)")
    pairs = load(NAMES, {}) or {}
    for f in [*OUTCOMES.glob("*.yaml"), SPOT]:
        if f.exists():
            data = load(f)
            if _strip_free_text(data) != data:
                save(f, _strip_free_text(data))
    if CORRECTIONS.exists():  # a person's notes: scrub the names we know
        save(CORRECTIONS, [dict(c, note=_scrub(c.get("note", ""), pairs)) for c in load(CORRECTIONS, []) or []])
    left = name_residue(pairs)
    if left:
        sys.exit("names remain after scrubbing; nothing deleted:\n  " + "\n  ".join(left))
    shutil.rmtree(MEDIA, ignore_errors=True)
    NAMES.unlink(missing_ok=True)
    print("emptied the extractor's notes; removed captions, chapter lists and the name map; "
          "kept PDFs, problems and anonymous outcomes")


# ---------------------------------------------------------------- report (Part 2: what the data says)
ANCHOR_FILES = {
    "research": ROOT / "research" / "mit-integration-bee.md",
    "integral-difficulty": ROOT / ".claude" / "skills" / "integral-difficulty" / "references" / "anchors.md",
    "integral-timing": ROOT / ".claude" / "skills" / "integral-timing" / "references" / "anchors.md",
    "integral-shock-factor": ROOT / ".claude" / "skills" / "integral-shock-factor" / "references" / "anchors.md",
    "integral-flavors": ROOT / ".claude" / "skills" / "integral-flavors" / "references" / "mit.md",
}
LABEL = re.compile(r"(?<!\d)(20(?:2[3-6]))\s+(RS|QF|SF|Finals?|F)\s*(?:(\d+)\s*(?=P|-?TB))?\s*-?\s*(TB|P)?\s*(\d+)")
TRAIN_YEARS = (2023, 2024, 2025)  # 2026 is the held-out test: never fitted or shown before the one-shot eval
REPORT = CALIB / "report.md"


def label_id(text: str) -> str | None:
    """'2024 QF2P2' -> mit-2024-QF2-P2; '2025 Finals P2' / '2025 F2' -> mit-2025-F-P2; '2024 QF-TB2' -> TB."""
    m = LABEL.search(text)
    if not m:
        return None
    year, rnd, match, kind, num = m.groups()
    rnd = "F" if rnd.startswith("F") else rnd
    return f"mit-{year}-{rnd}{match or ''}-{kind or 'P'}{num}"


def _d_value(text: str) -> float | None:
    m = re.search(r"\bD(\d+)(?:\s*[–-]\s*(\d+))?\b", text.replace("*", ""))
    return None if not m else (float(m.group(1)) + float(m.group(2) or m.group(1))) / 2


def _t_value(text: str) -> float | None:
    m = re.search(r"(\d+(?:\.\d+)?)(?:\s*[–-]\s*(\d+(?:\.\d+)?))?\s*(s|min)\b", text.replace("*", ""))
    if not m:
        return None
    lo, hi = float(m.group(1)), float(m.group(2) or m.group(1))
    return math.sqrt(lo * hi) * (60 if m.group(3) == "min" else 1)


def anchors() -> list[dict]:
    """Every MIT live-round problem (2023-2026) that the research bank or a skill file rates with D or T."""
    out = []
    for source, path in ANCHOR_FILES.items():
        if not path.exists():
            continue
        for line in path.read_text().splitlines():
            if source == "research":  # | # | Year/Rd | Problem | Answer | Technique | D | T | Key idea | ✓ |
                cells = [c.strip() for c in line.split("|")]
                if len(cells) < 9 or not re.fullmatch(r"\d+", cells[1]) or not label_id(cells[2]):
                    continue
                pid, d, t = label_id(cells[2]), _d_value("D" + cells[6]), _t_value(cells[7])
                label = cells[2]
            elif source == "integral-flavors":  # | Source | Problem | Answer | D |
                cells = [c.strip() for c in line.split("|")]
                if len(cells) < 5 or not label_id(cells[1]):
                    continue
                pid, d, t, label = label_id(cells[1]), _d_value("D" + cells[-2]), None, cells[1]
            else:  # bullet: `integral` · MIT 2025 RS17 · `answer` · D6 · **120 s** · note
                parts = [p.strip() for p in line.split("·")]
                hit = next((p for p in parts[1:3] if re.search(r"\bMIT\b", p) and label_id(p)), None)
                if not hit:
                    continue
                pid, label = label_id(hit), hit
                d = next((_d_value(p) for p in parts if _d_value(p) is not None and re.match(r"\**D\d", p)), None)
                t = next((_t_value(p) for p in parts if re.fullmatch(r"\*\*[\d.–-]+\s*(s|min)\*\*(\s*\(.*\))?", p)),
                         None) if source == "integral-timing" else None
            if d is not None or t is not None:
                out.append({"source": source, "label": label, "id": pid, "D": d, "T": t})
    return out


def _fmt(sm: dict, pct: bool = False, digits: int = 2) -> str:
    f = (lambda v: f"{100 * v:.0f}%") if pct else (lambda v: f"{v:.{digits}f}")
    return f"{f(sm['median'])} [{f(sm['lo80'])}, {f(sm['hi80'])}]"


def build_report(draws: int | None = None) -> tuple[str, dict]:
    """Fit the training years and write what the data says about the rubric anchors. Returns (markdown, gate)."""
    import calib_fit as cf
    import numpy as np
    from scipy.special import ndtr

    kw = {"draws": draws} if draws else {}
    rows = [r for r in observations() if r["year"] in TRAIN_YEARS]
    if not rows:
        raise SystemExit("no training data: run the earlier steps first (`calib status`)")
    probs = {p["id"]: p for y in TRAIN_YEARS for r in ROUNDS for p in round_problems(y, r)}
    used = sorted({r["problem"] for r in rows})
    base = cf.fit(rows, **kw)
    L = []
    w = L.append
    named = {r["solver"] for r in rows if not r["solver"].startswith("anon-")}
    w(f"# MIT bee calibration report\n\nTraining years {TRAIN_YEARS[0]}–{TRAIN_YEARS[-1]} only; 2026 is held out "
      f"for the one-shot test and is neither fitted nor shown.\n")
    w(f"- Data: {len(rows)} results on {len(used)} integrals; {len(named)} named players, "
      f"{sum(r['solver'].startswith('anon-') for r in rows)} anonymous results.")
    w(f"- Model: probit IRT, P(solve) = Phi(theta_j + beta_i); spread of players' ability tau_b = "
      f"{_fmt(base['tau_b'])}, of integrals' solvability tau_u = {_fmt(base['tau_u'][0])} (probit units). "
      f"Max R-hat {max(base['rhat'].values()):.3f}.")
    w("- Intervals are 80% (posterior, or Jeffreys for raw rates). 'Field rate' = the chance a random top-16 "
      "qualifier solves it in time.\n")

    # 1. solve rates by round
    w("## 1. Solve rates by round\n\n| Round | " + " | ".join(str(y) for y in TRAIN_YEARS) + " | Pooled |")
    w("|---|" + "---|" * (len(TRAIN_YEARS) + 1))
    for code in ("RS", "QF", "SF", "F"):
        cells = []
        for y in list(TRAIN_YEARS) + [None]:
            sel = [r for r in rows if r["round"] == code and (y is None or r["year"] == y)]
            k, n = sum(r["solved"] for r in sel), len(sel)
            if n:
                lo, hi = cf.rate_interval(k, n)
                cells.append(f"{100 * k / n:.0f}% ({k}/{n}) [{100 * lo:.0f}, {100 * hi:.0f}]")
            else:
                cells.append("—")
        w(f"| {code} | " + " | ".join(cells) + " |")
    lim = Counter((r["round"], r["limit_sec"]) for r in rows)
    w("\nLimits in the data: " + ", ".join(f"{c} {l}s ×{n}" for (c, l), n in sorted(lim.items())) + "\n")

    # 2. anchors
    anc = [a for a in anchors() if int(a["id"].split("-")[1]) in TRAIN_YEARS]
    missing = sorted({a["id"] for a in anc if a["id"] not in base["problems"]})
    w("## 2. Rated anchors vs what happened\n")
    w("| Source | Label | D | T (s) | Limit | Solved | Field rate |\n|---|---|---|---|---|---|---|")
    for a in sorted(anc, key=lambda a: (a["id"], a["source"])):
        p = base["problems"].get(a["id"])
        if not p:
            continue
        lim_s = probs[a["id"]]["limit_sec"]
        d_ = "—" if a["D"] is None else f"{a['D']:g}"
        t_ = "—" if a["T"] is None else f"{a['T']:.0f}"
        w(f"| {a['source']} | {a['label']} | {d_} | {t_} | {lim_s} | {p['solved']}/{p['n']} | "
          f"{100 * p['p_field']:.0f}% |")
    if missing:
        w(f"\nNot in the fitted data (excluded or untranscribed): {', '.join(missing)}")

    # 3. difficulty
    gate = {"reasons": []}
    res = [a for a in anc if a["source"] == "research" and a["D"] is not None and a["id"] in base["problems"]]
    w("\n## 3. Difficulty (research bank D) vs solvability\n")
    if len(res) >= 8:
        th = [base["problems"][a["id"]]["median"] for a in res]
        rho = cf.spearman([a["D"] for a in res], th)
        gate["spearman_D_theta"] = rho
        w(f"Spearman(D, solvability) over {len(res)} anchors = {rho:.2f} (negative = harder problems are solved "
          f"less; -1 is perfect).\n")
        w("| D | Anchors | Results | Observed rate | Mean field rate |\n|---|---|---|---|---|")
        for dv in sorted({a["D"] for a in res}):
            ids = [a["id"] for a in res if a["D"] == dv]
            k = sum(base["problems"][i]["solved"] for i in ids)
            n = sum(base["problems"][i]["n"] for i in ids)
            w(f"| {dv:g} | {len(ids)} | {n} | {100 * k / n:.0f}% | "
              f"{100 * np.mean([base['problems'][i]['p_field'] for i in ids]):.0f}% |")
        if rho > -0.3:
            gate["reasons"].append(f"difficulty barely tracks solvability (Spearman {rho:.2f} > -0.30)")
    else:
        w(f"Only {len(res)} rated anchors: too few to compare.")

    # 4. times through the log-normal link
    tim = {a["id"]: a for a in anc if a["source"] == "research" and a["T"] is not None and a["id"] in probs
           and a["id"] in base["problems"]}
    w("\n## 4. Time estimates (research bank T) vs solve rates\n")
    w("Model: the average qualifier's solve time is log-normal with median T × bias and log-sd sigma, so "
      "theta_j = (log L − log T − log bias)/sigma + u_j. Fitted jointly with all results (abilities shared), "
      "with its own spread for the anchors. This is model-based: solve times are never observed, and a miss "
      "includes a wrong answer, so careless errors count as time here. Read 'real time' as 'time to a correct "
      "answer'.\n")
    if len(tim) >= 8:
        xs = {pid: math.log(probs[pid]["limit_sec"] / a["T"]) for pid, a in tim.items()}
        feats = {pid: ([1.0, xs[pid], 0.0] if pid in tim else [0.0, 0.0, 1.0]) for pid in used}
        groups = {pid: (1 if pid in tim else 0) for pid in used}
        lf = cf.fit(rows, feats, groups, **kw)
        tl = cf.time_link(lf, 0, 1, group=1)
        gate.update(bias=tl["bias_factor"], residual=tl["residual_factor"], sigma=tl["sigma"],
                    slope_positive=tl["slope_positive"])
        w(f"- Anchors: {len(tim)}; P(longer T means lower solve rate) = {100 * tl['slope_positive']:.0f}%.")
        w(f"- Bias factor (real median time ÷ T): {_fmt(tl['bias_factor'])}.")
        w(f"- sigma (log-sd of solve times across qualifiers): {_fmt(tl['sigma'])}.")
        w(f"- Residual factor (typical per-anchor error beyond noise): {_fmt(tl['residual_factor'])}.")
        w(f"- Max R-hat {max(lf['rhat'].values()):.3f}.\n")
        w("| Band | Anchors | Time factor (real ÷ T) | Against the overall bias |\n|---|---|---|---|")
        for band, codes in (("RS", ("RS",)), ("QF", ("QF",)), ("SF+F", ("SF", "F"))):
            mem = [pid for pid in tim if probs[pid]["round"] in codes]
            if len(mem) >= 3:
                bf, rel = cf.band_factor(lf, mem, xs)
                gate.setdefault("bands", {})[band] = bf
                w(f"| {band} | {len(mem)} | {_fmt(bf)} | {_fmt(rel)} |")
                excl = bf["lo80"] > 1 or bf["hi80"] < 1
                if len(mem) >= 5 and excl and (bf["median"] > 1.4 or bf["median"] < 1 / 1.4):
                    gate["reasons"].append(f"{band} anchors' times are off by {bf['median']:.2f}x (over 40%)")
        bias = tl["bias_factor"]
        if (bias["lo80"] > 1 or bias["hi80"] < 1) and (bias["median"] > 1.3 or bias["median"] < 1 / 1.3):
            gate["reasons"].append(f"anchor times are biased by {bias['median']:.2f}x overall (over 30%)")
        if tl["residual_factor"]["median"] > 1.3 and tl["residual_factor"]["lo80"] > 1.1:
            gate["reasons"].append(f"single anchors' times are typically off by "
                                   f"{tl['residual_factor']['median']:.2f}x beyond noise")
        if tl["slope_positive"] < 0.9:
            gate["reasons"].append("the anchors' times do not reliably predict which problems get solved")
    else:
        w(f"Only {len(tim)} timed anchors: too few to fit.")

    gate["recalibrate"] = bool(gate["reasons"])
    w("\n## 5. Benefit gate\n")
    w("Recalibrate the skills: **" + ("yes" if gate["recalibrate"] else "no") + "**.")
    for r in gate["reasons"]:
        w(f"- {r}")
    if not gate["reasons"]:
        w("- No systematic bias beyond noise: ship the rater and its correction only.")
    w("\nGate rules (noise-aware form of the plan's): overall time bias beyond 1.3x with its 80% interval "
      "excluding 1; typical per-anchor error beyond noise over 1.3x (lower bound over 1.1x); a round band "
      "(at least 5 anchors) off by over 1.4x with its interval excluding 1; times not predicting solves "
      "(P < 90%); or Spearman(D, solvability) above -0.3.")
    return "\n".join(L) + "\n", gate


def cmd_report(args) -> None:
    fails = check_report()[0]
    if fails:
        sys.exit(f"`calib check` has {len(fails)} failure(s): fix those first")
    if not spotcheck_passed():
        print("note: the spot-check has not passed yet, so this report is provisional\n", file=sys.stderr)
    text, gate = build_report(args.draws)
    REPORT.write_text(text)
    print(text)
    print(f"(saved to {REPORT.relative_to(ROOT)})")


# ---------------------------------------------------------------- rater benchmark (Part 3)
SPLITS = CALIB / "splits.yaml"
RATINGS = CALIB / "ratings"        # ratings/<rubric hash>/<problem id>.yaml: one folder per rubric version
RATER_LOGS = CALIB / "rater-logs"  # each benchmark session's event stream
DEV_N, TRAIN_N = 40, 80


def _skill_statements() -> list[dict]:
    """Every integral quoted in the rater's skill files, parsed and fingerprinted like the novelty corpus.
    Cached per rubric version (the analysis runs sympy in child processes)."""
    import novelty
    cache = CALIB / f"skill-statements-{ibee.rater_sandbox_hash()}.json"
    if cache.exists():
        return json.loads(cache.read_text())
    entries, seen = [], set()
    for sk in ibee.RATER_SKILLS:
        for path in sorted((ROOT / ".claude" / "skills" / sk).rglob("*.md")):
            if path.name == ibee.NOT_FOR_RATER:
                continue
            for lineno, line in enumerate(path.read_text().splitlines(), 1):
                for stmt in novelty.extract_statements(line):
                    norm = novelty.normalize(stmt)
                    if len(norm) >= 8 and norm not in seen:
                        seen.add(norm)
                        entries.append({"src": f"{path.relative_to(ROOT)}:{lineno}", "raw": stmt, "norm": norm})
    for e, extra in zip(entries, novelty._analyze_all([e["raw"] for e in entries])):
        e.update(extra)
    for old in CALIB.glob("skill-statements-*.json"):
        old.unlink()
    CALIB.mkdir(parents=True, exist_ok=True)
    cache.write_text(json.dumps(entries))
    return entries


def skill_leaks() -> dict[str, str]:
    """{problem id: why} for calibration integrals the rater could look up in its sandbox's skill files: named
    by MIT label, or quoted (the novelty check's block rule: text similarity >= 0.92, or the same integrand up
    to scale on the same bounds). Such integrals are kept out of the benchmark."""
    import difflib
    import novelty
    hits = {}
    for sk in ibee.RATER_SKILLS:
        for f in sorted((ROOT / ".claude" / "skills" / sk).rglob("*.md")):
            if f.name == ibee.NOT_FOR_RATER:
                continue
            for line in f.read_text().splitlines():
                if re.search(r"\bMIT\b", line):
                    for m in LABEL.finditer(line):
                        hits.setdefault(label_id(m.group(0)), f"{f.relative_to(ROOT)} names it")
    quoted = _skill_statements()
    for y in YEARS:
        for r in ROUNDS:
            for p in round_problems(y, r):
                if p["id"] in hits:
                    continue
                x, loc = ibee._locals((p.get("verification") or {}).get("var", "x"))
                try:
                    norm, bkey, fp, _ = novelty.problem_signature(p, lambda t: ibee._sym(t, loc), x)
                except Exception:  # noqa: BLE001 - an unparseable block still gets the text comparison
                    norm, bkey, fp = novelty.normalize(str(p["statement"])), None, None
                huge = novelty._has_huge_power(str(p["statement"]))
                for e in quoted:
                    text = difflib.SequenceMatcher(None, norm, e["norm"]).ratio() >= novelty.BLOCK_TEXT
                    shape = (fp and e.get("fp") and e.get("bounds") == bkey and not huge
                             and not novelty._has_huge_power(e["raw"])
                             and (novelty._proportional(fp["vals"], e["fp"]["vals"])
                                  or (fp.get("refl") and novelty._proportional(fp["refl"], e["fp"]["vals"]))))
                    if text or shape:
                        hits[p["id"]] = f"{e['src']} quotes it"
                        break
    return hits


def cmd_splits(args) -> None:
    if SPLITS.exists() and not args.again:
        sp = load(SPLITS)
        print(f"splits from {sp['created']}: dev {len(sp['dev'])}, train {len(sp['train'])}, test {len(sp['test'])}; "
              f"{len(sp['excluded_in_skills'])} kept out because a skill names or quotes them (`--again` redraws)")
        return
    fitted = sorted({r["problem"] for r in observations()})
    leaks = skill_leaks()
    pool = [pid for pid in fitted if int(pid.split("-")[1]) in TRAIN_YEARS and pid not in leaks]
    rng = random.Random(args.seed)
    by_round = defaultdict(list)
    for pid in pool:
        by_round[pid.split("-")[2].rstrip("0123456789")].append(pid)
    dev = []
    for code in sorted(by_round):  # round-stratified: each round gets its share of the dev set
        rng.shuffle(by_round[code])
        dev += by_round[code][:round(DEV_N * len(by_round[code]) / len(pool))]
    rest = [pid for pid in pool if pid not in dev]
    rng.shuffle(rest)
    sp = {"created": dt.date.today().isoformat(), "seed": args.seed, "dev": sorted(dev),
          "train": sorted(rest[:TRAIN_N]), "test": [pid for pid in fitted if pid.startswith("mit-2026-")],
          "excluded_in_skills": {pid: why for pid, why in sorted(leaks.items()) if pid in fitted}}
    save(SPLITS, sp)
    print(f"dev {len(sp['dev'])}, train {len(sp['train'])} (of {len(pool)} usable 2023-2025 integrals), test "
          f"{len(sp['test'])} (2026); {len(sp['excluded_in_skills'])} kept out because a skill names or quotes them")
    leaked_test = [pid for pid in sp["test"] if pid in leaks]
    if leaked_test:
        print(f"note: {len(leaked_test)} test integral(s) appear in the rater's skills ({', '.join(leaked_test)}); "
              "`calib eval` refuses to run until they are removed from the skills")


def rating_input(p: dict) -> dict:
    """What the rater may see of a calibration problem: the same fields a database problem gives it."""
    return {"kind": p["kind"], "statement": p["statement"], "answer": p["answer"],
            "verification": p["verification"], "meta": {"audience": "college"}}


def cmd_rate(args) -> None:
    if args.split == "test":
        sys.exit("the test split is rated once, by `calib eval`, after the skills and the correction are final")
    rate_split(args.split, again=args.again, limit=args.limit, effort=args.effort, timeout_min=args.timeout_min)


def rate_split(split: str, again: bool = False, limit: int | None = None, effort: str = DEFAULT_EFFORT,
               timeout_min: float = 30) -> None:
    """Rate one split under the current rubric, one sealed session per integral (resumable: rated ones are skipped)."""
    sp = load(SPLITS)
    if not sp:
        sys.exit("no splits yet: run `calib splits`")
    probs = {p["id"]: p for y in YEARS for r in ROUNDS for p in round_problems(y, r)}
    leaks = skill_leaks()
    tag = ibee.rater_sandbox_hash()
    dest = RATINGS / tag
    ids = sp[split]
    skipped = [pid for pid in ids if pid in leaks]
    todo = [pid for pid in ids if pid not in leaks and (again or not (dest / f"{pid}.yaml").exists())]
    if limit:
        todo = todo[:limit]
    if skipped:
        print(f"skipping {len(skipped)} the rater's skills now name or quote: {', '.join(skipped)}")
    print(f"rubric {tag}: rating {len(todo)} of {len(ids)} {split} integrals")
    lock = ibee._acquire_lock()
    outcomes = Counter()
    try:
        for pid in todo:
            res = ibee.run_rating(rating_input(probs[pid]), effort, timeout_min, RATER_LOGS, pid)
            outcomes[res["outcome"]] += 1
            if res["outcome"] != "written":
                print(f"{pid}: {res['outcome'].upper()}: {'; '.join(res['reasons'])}", file=sys.stderr)
                continue
            r = res["record"]
            save(dest / f"{pid}.yaml", {"problem": pid, "split": split, "rubric_hash": tag, **r})
            print(f"{pid}: D{r['difficulty']:g}, {r['est_time_sec']}s; blind answer {r['runner']['blind']['agreement']}"
                  + (f"; recognized: {r['recognized_source'][:60]}" if r["recognized_source"] else ""))
    except ibee.ReviewStop as e:
        print(f"stopped: {e}. Finished ratings are kept; run the same command again later.", file=sys.stderr)
        sys.exit(2)
    finally:
        lock.unlink(missing_ok=True)
    print(f"-- rated: " + (", ".join(f"{n} {k}" for k, n in outcomes.items()) or "nothing to do"))


def load_ratings(tag: str) -> dict[str, dict]:
    return {f.stem: load(f) for f in sorted((RATINGS / tag).glob("mit-*.yaml"))}


def bench_report(split: str, tag: str, draws: int | None = None) -> str:
    """How a rubric version's ratings track the fitted solvability on one split (2023-2025 fit)."""
    import calib_fit as cf
    if split == "test":
        sys.exit("the test split is evaluated once, by `calib eval` (Part 4)")
    sp = load(SPLITS)
    ratings = load_ratings(tag)
    ids = [pid for pid in sp[split] if pid in ratings]
    if len(ids) < 8:
        sys.exit(f"only {len(ids)} {split} integrals are rated under rubric {tag}: rate more first (`calib rate`)")
    kw = {"draws": draws} if draws else {}
    rows = [r for r in observations() if r["year"] in TRAIN_YEARS]
    probs = {p["id"]: p for y in TRAIN_YEARS for r in ROUNDS for p in round_problems(y, r)}
    base = cf.fit(rows, **kw)
    th = [base["problems"][pid]["median"] for pid in ids]
    xs = {pid: math.log(probs[pid]["limit_sec"] / ratings[pid]["est_time_sec"]) for pid in ids}
    agree = Counter(ratings[pid]["runner"]["blind"]["agreement"] for pid in ids)
    recog = [pid for pid in ids if ratings[pid].get("recognized_source")]
    L = [f"# Rater benchmark: {split} split, rubric {tag}\n",
         f"- Rated: {len(ids)} of {len(sp[split])}; blind answer " + ", ".join(f"{n} {k}" for k, n in agree.items())
         + f"; recognized the source: {len(recog)}.",
         f"- Spearman(log(limit / rater time), solvability) = {cf.spearman([xs[p] for p in ids], th):.2f} "
         "(positive is good: more slack, more solves).",
         f"- Spearman(rater D, solvability) = {cf.spearman([ratings[p]['difficulty'] for p in ids], th):.2f} "
         "(negative is good)."]
    lf, g = _link_fit(rows, {pid: [1.0, xs[pid]] for pid in ids}, draws)
    tl = cf.time_link(lf, 0, 1, group=g)
    L += [f"- Time link on the rater's times: P(slope > 0) {100 * tl['slope_positive']:.0f}%; bias factor (real "
          f"median ÷ rater) {_fmt(tl['bias_factor'])}; sigma {_fmt(tl['sigma'])}; residual factor "
          f"{_fmt(tl['residual_factor'])}. Max R-hat {max(lf['rhat'].values()):.3f}."]
    if len(recog) >= 5 and len(ids) - len(recog) >= 5:
        for name, grp in (("recognized", recog), ("not recognized", [p for p in ids if p not in recog])):
            L.append(f"- {name}: Spearman(D, solvability) {cf.spearman([ratings[p]['difficulty'] for p in grp], [base['problems'][p]['median'] for p in grp]):.2f} over {len(grp)}")
    return "\n".join(L) + "\n"


def cmd_bench(args) -> None:
    tag = args.tag or ibee.rater_sandbox_hash()
    text = bench_report(args.split, tag, args.draws)
    out = CALIB / f"bench-{args.split}-{tag}.md"
    out.write_text(text)
    print(text + f"(saved to {out.relative_to(ROOT)})")


# ---------------------------------------------------------------- the rater's time correction and the one-shot test
EVAL = CALIB / "eval.yaml"  # the one-shot test: when it started and finished, under which rubric
CALIBRATE_MIN = 40  # rated train integrals the correction needs


def _link_fit(rows: list[dict], vec: dict[str, list[float]], draws: int | None,
              offsets: dict[str, float] | None = None) -> tuple[dict, int]:
    """Fit with time features `vec` (and fixed `offsets`) on the integrals that have them; any other integral in
    `rows` gets its own intercept and its own tau_u group. Returns the fit and the group index of the integrals
    with features."""
    import calib_fit as cf
    used = sorted({r["problem"] for r in rows})
    kw = {"draws": draws} if draws else {}
    kw["offsets"] = offsets
    if all(p in vec for p in used):  # e.g. 2026, where every integral is in the test split
        return cf.fit(rows, {p: vec[p] for p in used}, None, **kw), 0
    k = len(next(iter(vec.values())))
    feats = {p: (list(vec[p]) + [0.0]) if p in vec else [0.0] * k + [1.0] for p in used}
    return cf.fit(rows, feats, {p: int(p in vec) for p in used}, **kw), 1


def _rated(split: str, tag: str, rows: list[dict]) -> tuple[list[str], dict]:
    """Integrals of a split rated under `tag` that have results in `rows`, and the ratings."""
    ratings = load_ratings(tag)
    have = {r["problem"] for r in rows}
    return [pid for pid in (load(SPLITS) or {}).get(split, []) if pid in ratings and pid in have], ratings


def calibrate_fit(tag: str, draws: int | None = None) -> tuple[dict, str]:
    """Fit log t_j = alpha + beta log T_rater + noise on the train split through the solve-rate link
    theta_j = (log L_j - log t_j) / sigma + u_j, with sigma fixed from the research-bank anchors (`anchor_link`):
    log L enters as the offset log(L_j) / sigma and features [1, log T_rater] give (-alpha/sigma, -beta/sigma).
    A free log L coefficient is not identified, because MIT gives harder integrals longer limits. Abilities come
    from every 2023-2025 result outside dev. The fit is repeated at the ends of sigma's 80% interval."""
    import calib_fit as cf
    rows = skill_rows()
    ids, ratings = _rated("train", tag, rows)
    if len(ids) < CALIBRATE_MIN:
        sys.exit(f"only {len(ids)} train integrals are rated under rubric {tag}: `calib rate --split train` first")
    probs = {p["id"]: p for y in TRAIN_YEARS for r in ROUNDS for p in round_problems(y, r)}
    _, tl, tim, _ = anchor_link(rows, draws)

    def at(sigma: float) -> tuple[dict, dict]:
        lf, g = _link_fit(rows, {pid: [1.0, math.log(ratings[pid]["est_time_sec"])] for pid in ids}, draws,
                          offsets={pid: math.log(probs[pid]["limit_sec"]) / sigma for pid in ids})
        return lf, cf.correction(lf, sigma, group=g)

    sig = tl["sigma"]
    lf, k = at(sig["median"])
    q = lambda name: [k[name]["lo80"], k[name]["median"], k[name]["hi80"]]
    cal = {"alpha": k["alpha"]["median"], "beta": k["beta"]["median"], "sigma": sig["median"],
           "tau_u": k["tau_u"]["median"], "tau_b": k["tau_b"]["median"],
           "rater_error_factor": k["error_factor"]["median"],
           "intervals_80": {**{n: q(n) for n in ("alpha", "beta", "error_factor")},
                            "sigma": [sig["lo80"], sig["median"], sig["hi80"]]},
           "p_beta_positive": k["beta_positive"], "max_rhat": float(max(lf["rhat"].values())),
           "n_integrals": len(ids), "n_results": len(rows), "n_sigma_anchors": len(tim), "rubric": tag,
           "fitted": dt.date.today().isoformat(),
           "data": "MIT 2023-2025 train split, sigma from the research-bank anchors (dev results never used); "
                   "`calib calibrate`"}
    corr = lambda raw, c=cal: math.exp(c["alpha"]) * raw ** c["beta"]
    ex = (30, 60, 120, 240, 480)
    L = [f"# Rater time correction (rubric {tag})\n",
         f"- Fit on {len(ids)} rated train integrals ({len(rows)} results with dev removed); sigma fixed at "
         f"{_fmt(sig)} from {len(tim)} research-bank anchors. Max R-hat {cal['max_rhat']:.3f}.",
         f"- Calibrated time = exp(alpha) · T_rater^beta: alpha {_fmt_q(cal['intervals_80']['alpha'])}, "
         f"beta {_fmt_q(cal['intervals_80']['beta'])}; P(beta > 0) {100 * k['beta_positive']:.0f}% "
         "(beta 1: the rater's times are right up to a factor; beta 0: they say nothing about real time).",
         f"- The rater's typical per-integral error after correction: "
         f"{_fmt_q(cal['intervals_80']['error_factor'])}x. A metadata time disagrees with a rating when it falls "
         f"outside the rater's 80% band: beyond {cal['rater_error_factor'] ** ibee.RATING_BAND_Z:.2f}x either way.",
         "- Examples: " + ", ".join(f"{t} s → {corr(t):.0f} s" for t in ex) + "."]
    for name in ("lo80", "hi80"):  # sensitivity to sigma
        _, ks = at(sig[name])
        c2 = {"alpha": ks["alpha"]["median"], "beta": ks["beta"]["median"]}
        L.append(f"- With sigma at its {name[:2]} end ({sig[name]:.2f}): alpha {c2['alpha']:.2f}, beta "
                 f"{c2['beta']:.2f}, error factor {ks['error_factor']['median']:.2f}x; "
                 + ", ".join(f"{t} s → {corr(t, c2):.0f} s" for t in ex) + ".")
    dm = d_map(tag)
    if dm:
        cal["d_map"] = dm
        L.append(f"- Difficulty: research-bank D ≈ {dm['a']:.2f} + {dm['b']:.2f} · rater D over {dm['n']} rated "
                 f"2023–2025 integrals the bank rates (residual sd {dm['residual_sd']:.2f}); a metadata D "
                 f"disagrees when it is {ibee.RATING_D_OFF} or more from the corrected D.")
    else:
        L.append("- Difficulty: fewer than 8 rated 2023–2025 integrals with a research-bank D (or no spread in the "
                 "rater's D), so the rater's D is compared raw.")
    drows = [r for r in observations() if r["year"] in TRAIN_YEARS]
    dev, _ = _rated("dev", tag, drows)
    if len(dev) >= 8:  # out of sample for the correction: dev ratings with the correction applied
        dfit, g = _link_fit(drows, {pid: [1.0] for pid in dev}, draws,
                            offsets={pid: math.log(probs[pid]["limit_sec"] / corr(ratings[pid]["est_time_sec"]))
                                     / cal["sigma"] for pid in dev})
        dk = cf.fixed_link(dfit, cal["sigma"], group=g)
        L.append(f"- Dev check ({len(dev)} integrals, corrected times, same sigma): real ÷ corrected "
                 f"{_fmt(dk['bias_factor'])} (1 = unbiased); typical per-integral error "
                 f"{_fmt(dk['error_factor'])}x.")
    return cal, "\n".join(L) + "\n"


def d_map(tag: str) -> dict | None:
    """Least-squares map from the rater's D onto the research bank's D, over 2023-2025 integrals rated under `tag`
    that the bank rates (never 2026). The rater runs low at the top of the scale; this puts its D on the scale the
    rubric's anchors use. None with fewer than 8 pairs."""
    import numpy as np
    bank = {}
    for a in anchors():
        if a["source"] == "research" and a["D"] is not None:
            bank.setdefault(a["id"], a["D"])
    ratings = load_ratings(tag)
    pairs = [(ratings[p]["difficulty"], bank[p]) for p in sorted(ratings)
             if p in bank and int(p.split("-")[1]) in TRAIN_YEARS]
    if len(pairs) < 8:
        return None
    x, y = np.array(pairs, float).T
    if np.ptp(x) == 0:  # no spread in the rater's D: a line through it means nothing
        return None
    b, a = np.polyfit(x, y, 1)
    res = y - (a + b * x)
    return {"a": float(a), "b": float(b), "residual_sd": float(res.std(ddof=2)), "n": len(pairs),
            "data": "research-bank D vs rater D, MIT 2023-2025 integrals rated under the same rubric"}


def _rel(path: Path) -> str:
    return str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path)


def _fmt_q(q: list[float]) -> str:
    return f"{q[1]:.2f} [{q[0]:.2f}, {q[2]:.2f}]"


def cmd_calibrate(args) -> None:
    tag = ibee.rater_sandbox_hash()
    cal, text = calibrate_fit(tag, args.draws)
    if not args.dry_run:
        ibee.CALIBRATION_FILE.write_text(json.dumps(cal, indent=2) + "\n")
    (CALIB / f"calibrate-{tag}.md").write_text(text)
    print(text + ("(dry run: calibration.json not written)" if args.dry_run
                  else f"(wrote {_rel(ibee.CALIBRATION_FILE)})"))


def cmd_neutral(args) -> None:
    """Record the current rater rubric as covered by the existing fit, without refitting. Only for an edit that
    cannot change how the rater rates (e.g. round-fit guidance it never applies); the reason is kept."""
    if not ibee.CALIBRATION_FILE.exists():
        sys.exit("no correction yet: `calib calibrate` first")
    if not args.reason.strip():
        sys.exit("--reason: say why the edit cannot change the rater's ratings")
    cal = json.loads(ibee.CALIBRATION_FILE.read_text())
    tag = ibee.rater_sandbox_hash()
    if tag in ibee.rubrics_covered():
        sys.exit(f"rubric {tag} is already covered by {_rel(ibee.CALIBRATION_FILE)}")
    cal.setdefault("rubric_equivalent", []).append(
        {"rubric": tag, "fitted_under": cal.get("rubric"), "date": dt.date.today().isoformat(),
         "reason": args.reason.strip()})
    ibee.CALIBRATION_FILE.write_text(json.dumps(cal, indent=2) + "\n")
    print(f"recorded rubric {tag} as rating-neutral for the fit made under {cal.get('rubric')}")


def eval_report(tag: str, cal: dict, draws: int | None = None) -> str:
    """The one-shot 2026 test of the final rubric and correction (2026 fitted here for the first time)."""
    import calib_fit as cf
    import numpy as np
    from scipy.special import ndtr
    rows = [r for r in observations() if r["year"] == 2026]
    ids, ratings = _rated("test", tag, rows)
    probs = {p["id"]: p for r in ROUNDS for p in round_problems(2026, r)}
    kw = {"draws": draws} if draws else {}
    base = cf.fit(rows, **kw)
    corr = lambda raw: math.exp(cal["alpha"]) * raw ** cal["beta"]
    tcal = {pid: corr(ratings[pid]["est_time_sec"]) for pid in ids}
    xs = {pid: math.log(probs[pid]["limit_sec"] / tcal[pid]) for pid in ids}
    th = [base["problems"][pid]["median"] for pid in ids]
    agree = Counter(ratings[pid]["runner"]["blind"]["agreement"] for pid in ids)
    recog = [pid for pid in ids if ratings[pid].get("recognized_source")]
    L = [f"# One-shot test: MIT 2026, rubric {tag}\n",
         f"- {len(ids)} rated integrals, {sum(r['problem'] in tcal for r in rows)} results; blind answer "
         + ", ".join(f"{n} {k}" for k, n in agree.items()) + f"; recognized the source: {len(recog)}.",
         f"- Correction from the train split: alpha {cal['alpha']:.2f}, beta {cal['beta']:.2f} "
         f"(fitted {cal['fitted']}).",
         f"- Spearman(log(limit / calibrated time), solvability) = {cf.spearman([xs[p] for p in ids], th):.2f} "
         "(positive is good).",
         f"- Spearman(rater D, solvability) = {cf.spearman([ratings[p]['difficulty'] for p in ids], th):.2f} "
         "(negative is good)."]
    lf, g = _link_fit(rows, {pid: [1.0] for pid in ids}, draws, offsets={pid: xs[pid] / cal["sigma"] for pid in ids})
    tl = cf.fixed_link(lf, cal["sigma"], group=g)
    L.append(f"- Calibrated times on 2026 (sigma {cal['sigma']:.2f} from the train fit): real median ÷ calibrated "
             f"{_fmt(tl['bias_factor'])} (1 = unbiased); the rater's typical per-integral error "
             f"{_fmt(tl['error_factor'])}x (train fit: {cal['rater_error_factor']:.2f}x). Max R-hat "
             f"{max(lf['rhat'].values()):.3f}.")
    # prediction from the train fit alone: P(a random qualifier solves) for every 2026 result
    scale = math.sqrt(1 + cal["tau_u"] ** 2 + cal["tau_b"] ** 2)
    res = [r for r in rows if r["problem"] in tcal]
    p = np.array([float(ndtr(xs[r["problem"]] / cal["sigma"] / scale)) for r in res])
    y = np.array([float(r["solved"]) for r in res])
    train = [r for r in observations() if r["year"] in TRAIN_YEARS]
    rate = {c: sum(r["solved"] for r in train if r["round"] == c) / max(1, sum(r["round"] == c for r in train))
            for c in ("RS", "QF", "SF", "F")}
    b0 = np.array([rate[r["round"]] for r in res])
    brier, brier0 = float(np.mean((p - y) ** 2)), float(np.mean((b0 - y) ** 2))
    L.append(f"- Predicting each 2026 result from the train fit: Brier {brier:.3f} vs {brier0:.3f} for the "
             f"round's 2023–2025 solve rate alone (lower is better).")
    L.append("\n| Predicted chance | Results | Predicted | Observed |\n|---|---|---|---|")
    for lo, hi in ((0, 1 / 3), (1 / 3, 2 / 3), (2 / 3, 1.01)):
        m = (p >= lo) & (p < hi)
        if m.any():
            L.append(f"| {100 * lo:.0f}–{min(100, 100 * hi):.0f}% | {int(m.sum())} | {100 * p[m].mean():.0f}% | "
                     f"{100 * y[m].mean():.0f}% |")
    rng = np.random.default_rng(2026)  # 80% predictive interval for each integral's solve count
    inside = 0
    for pid in ids:
        n = sum(r["problem"] == pid for r in rows)
        sims = []
        for _ in range(2000):
            th_ = xs[pid] / cal["sigma"] + rng.normal(0, cal["tau_u"])
            sims.append(int((rng.random(n) < ndtr(th_ + rng.normal(0, cal["tau_b"], n))).sum()))
        lo_, hi_ = np.quantile(sims, [0.1, 0.9])
        k = sum(r["solved"] for r in rows if r["problem"] == pid)
        inside += lo_ <= k <= hi_
    L.append(f"\n- 80% predictive intervals for each integral's solve count cover {inside}/{len(ids)} "
             f"({100 * inside / len(ids):.0f}%; with 2–4 players the intervals are wide).")
    if recog:
        rest = [pid for pid in ids if pid not in recog]
        L.append(f"- Recognized the source on {len(recog)}: " + ", ".join(recog) + ".")
        for name, grp in (("recognized", recog), ("not recognized", rest)):
            if len(grp) >= 5:
                L.append(f"  - {name}: Spearman(time, solvability) "
                         f"{cf.spearman([xs[p] for p in grp], [base['problems'][p]['median'] for p in grp]):.2f} "
                         f"over {len(grp)}")
    return "\n".join(L) + "\n"


def cmd_eval(args) -> None:
    """Rate the 2026 test split once with the final rubric and correction, then report (resumable if stopped)."""
    tag = ibee.rater_sandbox_hash()
    if not ibee.CALIBRATION_FILE.exists():
        sys.exit("no correction yet: `calib calibrate` on the train split first")
    cal = json.loads(ibee.CALIBRATION_FILE.read_text())
    if cal.get("rubric") != tag:
        sys.exit(f"calibration.json was fitted under rubric {cal.get('rubric')}, but the skills are now {tag}: "
                 "rate the train split and `calib calibrate` again first")
    sp = load(SPLITS)
    leaks = sorted(set(skill_leaks()) & set(sp["test"]))
    if leaks:
        sys.exit(f"the rater's skills still name or quote test integrals: {', '.join(leaks)}")
    state = load(EVAL, {}) or {}
    if state.get("finished") and not args.again:
        sys.exit(f"the one-shot eval already ran ({state['finished']}, rubric {state['rubric']}); results: "
                 f"{state.get('report')}. `--again` runs it again and the record says so.")
    if state.get("started") and not state.get("finished") and state.get("rubric") != tag and not args.again:
        sys.exit(f"the eval started under rubric {state['rubric']} and the skills changed since; finish it under "
                 "that rubric, or `--again`")
    if not state.get("started") or state.get("finished") or args.again:
        state = {"started": dt.datetime.now().isoformat(timespec="seconds"), "rubric": tag,
                 "runs": int(state.get("runs", 0)) + 1, "history": state.get("history", []) + (
                     [{k: state[k] for k in ("started", "finished", "rubric") if k in state}] if state else [])}
        save(EVAL, state)
    rate_split("test", effort=args.effort, timeout_min=args.timeout_min)
    missing = [pid for pid in sp["test"] if not (RATINGS / tag / f"{pid}.yaml").exists()]
    if missing:
        sys.exit(f"{len(missing)} test integrals are not rated yet: run `calib eval` again to finish")
    text = eval_report(tag, cal, args.draws)
    out = CALIB / f"eval-{tag}.md"
    out.write_text(text)
    state.update(finished=dt.datetime.now().isoformat(timespec="seconds"), report=_rel(out))
    save(EVAL, state)
    print(text + f"(saved to {_rel(out)}; run {state['runs']} of the one-shot eval)")


# ---------------------------------------------------------------- numbers for the skills (Part 4)
SKILLDATA = CALIB / "skilldata.md"
ROUND_FIT_RATIOS = (0.5, 0.75, 1.0, 1.5, 2.0, 2.5, 3.0)


def skill_rows() -> list[dict]:
    """Results the skill edits may use: 2023-2025 only, and none from a dev integral."""
    dev = set((load(SPLITS) or {}).get("dev") or [])
    return [r for r in observations() if r["year"] in TRAIN_YEARS and r["problem"] not in dev]


def anchor_link(rows: list[dict], draws: int | None = None) -> tuple[dict, dict, dict, dict]:
    """The time link on the research bank's timed anchors among `rows` (features [1, log(L/T)]): the fit, its
    time_link summary (bias, sigma, residual), the anchors and their log(L/T). The anchors' T are careful human
    estimates, so this fit pins down sigma, the spread of one qualifier's time around an integral's median."""
    import calib_fit as cf
    have = {r["problem"] for r in rows}
    probs = {p["id"]: p for y in TRAIN_YEARS for r in ROUNDS for p in round_problems(y, r)}
    anc = {}
    for a in anchors():
        if a["source"] == "research" and a["id"] in have:
            anc.setdefault(a["id"], a)
    tim = {pid: a for pid, a in anc.items() if a["T"] is not None}
    if len(tim) < 8:
        sys.exit(f"only {len(tim)} timed anchors outside the dev split: too few to fit the time link")
    xs = {pid: math.log(probs[pid]["limit_sec"] / a["T"]) for pid, a in tim.items()}
    lf, g = _link_fit(rows, {pid: [1.0, xs[pid]] for pid in tim}, draws)
    return lf, cf.time_link(lf, 0, 1, group=g), tim, xs


def skill_data(draws: int | None = None) -> tuple[str, dict]:
    """The numbers the skill edits use: 2023-2025 with every dev integral's results removed (2026 never loaded),
    so the dev benchmark stays a fair check of the edited skills. Returns (markdown, numbers)."""
    import calib_fit as cf
    from scipy.special import ndtr

    sp = load(SPLITS)
    if not sp:
        sys.exit("run `calib splits` first")
    dev = set(sp["dev"])
    kw = {"draws": draws} if draws else {}
    rows = skill_rows()
    probs = {p["id"]: p for y in TRAIN_YEARS for r in ROUNDS for p in round_problems(y, r)}
    used = sorted({r["problem"] for r in rows})
    base = cf.fit(rows, **kw)
    out, L = {"dev_removed": len(dev)}, []
    w = L.append
    w(f"# Numbers for the skill edits\n\n2023–2025 results with the {len(dev)} dev integrals removed: "
      f"{len(rows)} results on {len(used)} integrals. 2026 is not loaded.\n")

    w("## Solve rates by round (pooled)\n\n| Round | Rate | Field rate (median integral) |\n|---|---|---|")
    for code in ("RS", "QF", "SF", "F"):
        sel = [r for r in rows if r["round"] == code]
        k, n = sum(r["solved"] for r in sel), len(sel)
        fr = sorted(base["problems"][pid]["p_field"] for pid in {r["problem"] for r in sel})
        lo, hi = cf.rate_interval(k, n)
        out.setdefault("rounds", {})[code] = {"k": k, "n": n, "field_median": fr[len(fr) // 2]}
        w(f"| {code} | {100 * k / n:.0f}% ({k}/{n}) [{100 * lo:.0f}, {100 * hi:.0f}] | {100 * fr[len(fr) // 2]:.0f}% |")

    anc = {}
    for a in anchors():
        if a["source"] == "research" and a["id"] in base["problems"]:
            anc.setdefault(a["id"], a)
    lf, tl, tim, xs = anchor_link(rows, draws)
    w(f"\n## Time link (research-bank T, {len(tim)} anchors)\n")
    out.update(bias=tl["bias_factor"], sigma=tl["sigma"], residual=tl["residual_factor"],
               slope_positive=tl["slope_positive"], n_time=len(tim))
    w(f"- P(longer T means lower solve rate) = {100 * tl['slope_positive']:.0f}%.")
    w(f"- Bias factor (real median time to a correct answer ÷ T): {_fmt(tl['bias_factor'])}.")
    w(f"- sigma (log-sd of one qualifier's time across qualifiers): {_fmt(tl['sigma'])}.")
    w(f"- Residual factor (typical per-anchor error beyond noise): {_fmt(tl['residual_factor'])}.")
    w(f"- Max R-hat {max(lf['rhat'].values()):.3f}.\n")
    w("| Band | Anchors | Time factor (real ÷ T) |\n|---|---|---|")
    for band, codes in (("RS", ("RS",)), ("QF", ("QF",)), ("SF+F", ("SF", "F"))):
        mem = [pid for pid in tim if probs[pid]["round"] in codes]
        if len(mem) >= 3:
            bf, _ = cf.band_factor(lf, mem, xs)
            out.setdefault("bands", {})[band] = bf
            w(f"| {band} | {len(mem)} | {_fmt(bf)} |")
    sig = tl["sigma"]["median"]
    w("\nIf est is the real median time for an average top-16 qualifier, the chance they finish in L is "
      f"Phi(ln(L/est)/sigma) with sigma = {sig:.2f}:\n\n| est / L | " +
      " | ".join(f"{r:g}" for r in ROUND_FIT_RATIOS) + " |\n|---|" + "---|" * len(ROUND_FIT_RATIOS))
    pr = {r: float(ndtr(math.log(1 / r) / sig)) for r in ROUND_FIT_RATIOS}
    out["p_by_ratio"] = pr
    w("| P(finish) | " + " | ".join(f"{100 * p:.0f}%" for p in pr.values()) + " |")

    w(f"\n## Difficulty (research-bank D) vs solve rate\n")
    dd = {pid: a for pid, a in anc.items() if a["D"] is not None}
    if len(dd) >= 5:
        rho = cf.spearman([dd[p]["D"] for p in dd], [base["problems"][p]["median"] for p in dd])
        out["spearman_D"] = rho
        w(f"Spearman(D, solvability) over {len(dd)} anchors = {rho:.2f}.\n")
    w("| D | Anchors | Results | Observed rate | Mean field rate |\n|---|---|---|---|---|")
    for d in sorted({a["D"] for a in dd.values()}):
        ids = [p for p in dd if dd[p]["D"] == d]
        k = sum(base["problems"][p]["solved"] for p in ids)
        n = sum(base["problems"][p]["n"] for p in ids)
        fr = sum(base["problems"][p]["p_field"] for p in ids) / len(ids)
        out.setdefault("by_D", {})[d] = {"anchors": len(ids), "k": k, "n": n, "field": fr}
        w(f"| {d:g} | {len(ids)} | {n} | {100 * k / n:.0f}% | {100 * fr:.0f}% |")

    vis = [pid for pid in sp.get("excluded_in_skills", []) if int(pid.split("-")[1]) in TRAIN_YEARS
           and pid in base["problems"]]
    w("\n## Integrals the skills already name (2023–2025; outside every split)\n\n"
      "Implied time = the average qualifier's median time to a correct answer, from the time-link fit (only for "
      "integrals with a research-bank T, which the link needs).\n\n"
      "| Integral | Limit | Solved | Field rate | Research T | Implied time |\n|---|---|---|---|---|---|")
    for pid in sorted(vis):
        q = dict(base["problems"][pid])
        if pid in tim:
            q["implied_time"] = cf.implied_time(lf, pid, probs[pid]["limit_sec"])
        out.setdefault("visible", {})[pid] = q
        it = q.get("implied_time")
        t_cell = f"{it['median']:.0f} s [{it['lo80']:.0f}, {it['hi80']:.0f}]" if it else "—"
        T_cell = f"{tim[pid]['T']:g} s" if pid in tim else "—"
        w(f"| {pid} | {probs[pid]['limit_sec']} s | {q['solved']}/{q['n']} | {100 * q['p_field']:.0f}% | "
          f"{T_cell} | {t_cell} |")
    return "\n".join(L) + "\n", out


def cmd_skilldata(args) -> None:
    if check_report()[0] or not spotcheck_passed():
        sys.exit("`calib check` must pass and the spot-check must be done first")
    text, _ = skill_data(args.draws)
    SKILLDATA.write_text(text)
    print(text)
    print(f"(saved to {SKILLDATA.relative_to(ROOT)})")


def cmd_status(_args):
    videos = load(VIDEOS, []) or []
    pdfs = sum((PDFS / f"{y}_{r}.pdf").exists() for y in YEARS for r in ROUNDS)
    caps = sum((MEDIA / v["id"] / "captions.json3").exists() for v in videos)
    probs = [p for y in YEARS for r in ROUNDS for p in round_problems(y, r)]
    outs = all_outcomes()
    purged = bool(videos) and len(outs) == len(videos) and spotcheck_passed() and not NAMES.exists()
    print(f"fetch      {pdfs}/16 PDFs, {len(videos)} videos, "
          + ("captions purged after the spot-check" if purged and not caps else f"{caps} with captions"))
    print(f"problems   {sum((PROBS / f'{y}_{r}.yaml').exists() for y in YEARS for r in ROUNDS)}/16 rounds, "
          f"{len(probs)} integrals; checks " + ", ".join(f"{n} {k}" for k, n in
                                                       sorted(Counter(p['check']['status'] for p in probs).items()))
          + f"; usable {sum(problem_usable(p) for p in probs)}/{len(probs)}")
    print(f"outcomes   {len(outs)}/{len(videos)} videos, {sum(len(d['integrals']) for d in outs)} integrals played")
    items = (load(SPOT, {}) or {}).get("items") or []
    confirmed = sum(1 for it in items if it["confirmed"] is True)
    print(f"spotcheck  {'passed' if spotcheck_passed() else f'{confirmed}/{len(items)} confirmed'}")
    fails = check_report()[0] if outs else []
    if outs:
        rows = observations()
        print(f"data       {len(rows)} results, {len({r['problem'] for r in rows})} integrals, "
              f"{len({r['solver'] for r in rows if not r['solver'].startswith('anon-')})} named solvers "
              f"({len(links())} linked across years); check: {len(fails)} failures")
    if pdfs < 16 or not videos or (caps < len(videos) and not purged):
        nxt = "calib fetch"
    elif len(probs) == 0 or any(not (PROBS / f"{y}_{r}.yaml").exists() for y in YEARS for r in ROUNDS):
        nxt = "calib problems"
    elif any(not problem_usable(p) and "second" not in p for p in probs):
        nxt = "calib confirm"
    elif any(not problem_usable(p) for p in probs):
        nxt = "read the PDF for each problem `calib check` lists, then `calib accept`"
    elif len(outs) < len(videos):
        nxt = "calib outcomes"
    elif fails:
        nxt = "fix what `calib check` lists"
    elif not spotcheck_passed():
        nxt = "a person listens to `calib spotcheck` (then --confirm / --wrong)"
    elif MEDIA.exists() or NAMES.exists():
        nxt = "calib purge"
    else:
        nxt = "done: the data is ready for the fit (`calib report`)"
    print(f"next       {nxt}")


def main(argv=None):
    ap = argparse.ArgumentParser(prog="calib", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("fetch")
    s.add_argument("--again", action="store_true")
    s.set_defaults(fn=cmd_fetch)
    for name, fn in (("problems", cmd_problems), ("outcomes", cmd_outcomes)):
        s = sub.add_parser(name)
        s.add_argument("--only", help="one round (2025_finals) or one video id")
        s.add_argument("--again", action="store_true", help="redo even if already extracted")
        s.add_argument("--effort", default=DEFAULT_EFFORT, choices=["low", "medium", "high", "xhigh", "max"])
        s.add_argument("--timeout-min", type=float, default=30)
        if name == "problems":
            s.add_argument("--recheck", action="store_true", help="rerun the answer checks only")
        s.set_defaults(fn=fn)
    s = sub.add_parser("confirm")
    s.add_argument("--only", help="one round, e.g. 2025_finals")
    s.add_argument("--again", action="store_true")
    s.add_argument("--effort", default=DEFAULT_EFFORT, choices=["low", "medium", "high", "xhigh", "max"])
    s.add_argument("--timeout-min", type=float, default=30)
    s.set_defaults(fn=cmd_second_pass)
    s = sub.add_parser("accept")
    s.add_argument("id")
    s.add_argument("--by", required=True, help="who read the PDF (user, or claude-main)")
    s.add_argument("--note", required=True)
    s.add_argument("--statement", help="corrected LaTeX statement, if the first transcription was wrong")
    s.add_argument("--answer", help="corrected LaTeX answer, if the first transcription was wrong")
    s.set_defaults(fn=cmd_accept)
    s = sub.add_parser("correct")
    s.add_argument("video")
    s.add_argument("problem")
    s.add_argument("--player", required=True, help="the player's name as the outcomes have it")
    s.add_argument("--result", required=True, choices=["correct", "incorrect"])
    s.add_argument("--by", required=True)
    s.add_argument("--note", required=True)
    s.set_defaults(fn=cmd_correct)
    s = sub.add_parser("link")
    s.add_argument("heard", help="the name as the outcomes have it, e.g. a first name")
    s.add_argument("full", help="the player's full name as an earlier year's roster has it")
    s.set_defaults(fn=cmd_link)
    s = sub.add_parser("check")
    s.set_defaults(fn=cmd_check)
    s = sub.add_parser("splits")
    s.add_argument("--seed", type=int, default=2026)
    s.add_argument("--again", action="store_true", help="redraw (only before any rating depends on them)")
    s.set_defaults(fn=cmd_splits)
    s = sub.add_parser("rate")
    s.add_argument("--split", required=True, choices=["dev", "train", "test"])
    s.add_argument("--limit", type=int, help="rate at most this many (usage budget)")
    s.add_argument("--again", action="store_true", help="re-rate integrals already rated under this rubric")
    s.add_argument("--effort", default=DEFAULT_EFFORT, choices=["low", "medium", "high", "xhigh", "max"])
    s.add_argument("--timeout-min", type=float, default=30)
    s.set_defaults(fn=cmd_rate)
    s = sub.add_parser("calibrate")
    s.add_argument("--draws", type=int)
    s.add_argument("--dry-run", action="store_true", help="print the fit without writing harness/calibration.json")
    s.set_defaults(fn=cmd_calibrate)
    s = sub.add_parser("neutral")
    s.add_argument("--reason", required=True)
    s.set_defaults(fn=cmd_neutral)
    s = sub.add_parser("eval")
    s.add_argument("--again", action="store_true", help="run the one-shot test again (recorded)")
    s.add_argument("--draws", type=int)
    s.add_argument("--effort", default=DEFAULT_EFFORT, choices=["low", "medium", "high", "xhigh", "max"])
    s.add_argument("--timeout-min", type=float, default=30)
    s.set_defaults(fn=cmd_eval)
    s = sub.add_parser("bench")
    s.add_argument("--split", default="dev", choices=["dev", "train"])
    s.add_argument("--tag", help="rubric hash (default: the current skills and brief)")
    s.add_argument("--draws", type=int)
    s.set_defaults(fn=cmd_bench)
    s = sub.add_parser("report")
    s.add_argument("--draws", type=int, help="posterior draws per chain (default 3000)")
    s.set_defaults(fn=cmd_report)
    s = sub.add_parser("skilldata")
    s.add_argument("--draws", type=int, help="posterior draws per chain (default 3000)")
    s.set_defaults(fn=cmd_skilldata)
    s = sub.add_parser("spotcheck")
    s.add_argument("--again", action="store_true", help="draw a new sample")
    s.add_argument("--seed", type=int, default=2026)
    s.add_argument("--confirm", nargs="+", help="keys the person confirmed, or 'all'")
    s.add_argument("--wrong", nargs="+", help="keys the person found wrong")
    s.set_defaults(fn=cmd_spotcheck)
    s = sub.add_parser("purge")
    s.add_argument("--force", action="store_true")
    s.set_defaults(fn=cmd_purge)
    s = sub.add_parser("status")
    s.set_defaults(fn=cmd_status)
    args = ap.parse_args(argv)
    try:
        args.fn(args)
    except CalibStop as e:
        print(f"stopped: {e}. Finished steps keep their output; run the same command again later.", file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
