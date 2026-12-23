"""PreToolUse hook: refuse the few actions that could leak private problems or slip past a gate.

A second layer only. The harness refuses the same things on its own, so a hook that is switched off loses nothing.
Reads the event on stdin; prints a deny decision, or nothing to let the call go through its normal checks.
"""
from __future__ import annotations

import json
import re
import shlex
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PRIVATE = ("problems", "problems_archive", "tests_out", "calibration", "bank", "submission")
REVIEWS = ("novelty_review", "final_audit", "difficulty_review")
PROBLEM = re.compile(r"(?:^|/)problems/ib-\d+\.yaml$")


def deny(why: str) -> None:
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": why}}))
    sys.exit(0)


def is_private(path: str) -> bool:
    p = Path(path)
    if p.is_absolute():
        try:
            p = p.resolve().relative_to(ROOT)
        except ValueError:
            return False
    parts = [x for x in p.parts if x != "."]
    return bool(parts) and parts[0] in PRIVATE


def commands(line: str) -> list[list[str]]:
    """The simple commands of a shell line, as words. Heredoc bodies are text, not commands."""
    line = re.sub(r"<<-?\s*(['\"]?)(\w+)\1(.*?)\n.*?\n\s*\2(?=\n|$)", r" \3", line, flags=re.S)
    out = []
    for part in line.replace("\\\n", " ").split("\n"):
        try:
            lex = shlex.shlex(part, posix=True, punctuation_chars=";&|()<>")
            lex.whitespace_split = True
            words = list(lex)
        except ValueError:                      # an open quote: the string goes on in the next line
            words = part.split()
        cur: list[str] = []
        for w in words:
            if w and set(w) <= set(";&|()"):
                out.append(cur)
                cur = []
            else:
                cur.append(w)
        out.append(cur)
    return [c for c in out if c]


def git_args(words: list[str]) -> list[str] | None:
    if "git" not in words[:4]:
        return None
    rest = words[words.index("git") + 1:]
    while rest and rest[0].startswith("-"):
        rest = rest[2:] if rest[0] in ("-C", "-c") else rest[1:]
    return rest


def staged() -> list[str]:
    r = subprocess.run(["git", "diff", "--cached", "--name-only", "-z"], cwd=ROOT, capture_output=True, text=True, timeout=10)
    return [f for f in r.stdout.split("\0") if f and is_private(f)]


def check_bash(line: str) -> None:
    for words in commands(line):
        git = git_args(words)
        if git and git[0] in ("add", "stage"):
            flags = [w for w in git[1:] if w.startswith("-")]
            forced = any(w == "--force" or re.fullmatch(r"-[a-zA-Z]*f[a-zA-Z]*", w) for w in flags)
            named = [w for w in git[1:] if not w.startswith("-")]
            if hit := [w for w in named if is_private(w)]:
                deny(f"{hit[0]} is private and must never enter git (CLAUDE.md, Rules). The repository is public.")
            if forced and (not named or any(w in (".", "*", ":/") for w in named) or "-A" in flags or "--all" in flags):
                deny("a forced `git add` over the whole tree would add the private folders. Name the files instead.")
        if git and git[0] in ("commit", "push") and (hit := staged()):
            deny(f"private files are staged ({', '.join(hit[:3])}). Unstage them first: git restore --staged <file>.")
        ibee = next((k for k, w in enumerate(words) if w == "ibee" or w.endswith("ibee.py")), None)
        if ibee is not None and "render" in words[ibee + 1:ibee + 3] and "--force" in words:
            deny("`render --force` puts problems on a test that did not pass their gates. Replace those problems instead.")
        for k, w in enumerate(words):
            if set(w) <= set("<>") and ">" in w and k + 1 < len(words) and PROBLEM.search(words[k + 1]):
                deny("write a problem file with Write or Edit, so that its review blocks stay protected.")


def blocks(text: str) -> dict:
    import yaml
    d = yaml.safe_load(text)
    if not isinstance(d, dict):
        raise ValueError("not a mapping")
    return d


def check_file(tool: str, data: dict) -> None:
    path = str(data.get("file_path") or "")
    if not PROBLEM.search(path):
        return
    file = Path(path)
    if not file.exists():
        deny("problem ids are reserved by code, never picked: `ibee write-run --batch <name>`, or `ibee new` in a batch written by hand.")
    old_text = file.read_text()
    if tool == "Write":
        new_text = str(data.get("content") or "")
    else:
        a, b = str(data.get("old_string") or ""), str(data.get("new_string") or "")
        new_text = old_text.replace(a, b) if data.get("replace_all") else old_text.replace(a, b, 1)
    try:
        old = blocks(old_text)
    except Exception:
        return                                  # already broken: let it be repaired; `verify` still judges the result
    try:
        new = blocks(new_text)
    except Exception as e:
        deny(f"the file would no longer be valid YAML: {str(e).splitlines()[0]}")
    for name in REVIEWS:
        if new.get(name) and new.get(name) != old.get(name):
            deny(f"{name} is written only by `ibee review-run`. You may clear it to {{}} so that the review runs again, never edit it.")
    if new.get("status") != old.get("status") and new.get("status") in ("verified", "approved", "used"):
        deny("a status is earned: `ibee verify` sets verified, `ibee feedback` approved, `ibee render --mark-used` used.")
    for name in ("author_session", "idea", "batch"):
        if new.get(name) != old.get(name):
            deny(f"{name} records where the problem came from. Code writes it, and it never changes.")


def main() -> None:
    event = json.load(sys.stdin)
    data = event.get("tool_input") or {}
    if event.get("tool_name") == "Bash":
        check_bash(str(data.get("command") or ""))
    elif event.get("tool_name") in ("Write", "Edit"):
        check_file(event["tool_name"], data)


if __name__ == "__main__":
    main()
