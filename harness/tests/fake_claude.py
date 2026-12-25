#!/usr/bin/env python3
"""Stand-in for `claude -p` in tests. It refuses a call without the sealing flags, requires phase 2 to
resume the session phase 1 created, records what each call saw, and prints stream-json events.

Controlled by environment variables: FAKE_STATE (directory for sessions and calls.jsonl), FAKE_BLIND
(blind answer), FAKE_VERDICT, FAKE_SCORE, FAKE_RATE_T / FAKE_RATE_D / FAKE_RECOGNIZED
(the difficulty rater's time, D and recognized source), FAKE_TOOL_1 / FAKE_TOOL_2 (a Bash command to report in that
phase; {saved} and {sid} expand to the announced saved-output path and the session id), FAKE_PERSIST_1 /
FAKE_PERSIST_2 (a file name: announce an oversized tool output saved under the session's own folder), FAKE_API_KEY_SOURCE, FAKE_FAIL (phase number that errors),
FAKE_USAGE (share of the 5-hour window used, reported with a reset an hour from now, or FAKE_RESET seconds from now) and FAKE_SECRET (a string that must
not appear anywhere in the sandbox).
"""
import json
import os
import re
import sys
import time
from pathlib import Path

args = sys.argv[1:]
state = Path(os.environ["FAKE_STATE"])
state.mkdir(parents=True, exist_ok=True)


def flag(name):
    return args[args.index(name) + 1] if name in args else None


def die(msg):
    print(msg, file=sys.stderr)
    sys.exit(3)


for f in ("-p", "--restricted", "--safe-mode", "--strict-mcp-config", "--verbose"):
    if f not in args:
        die(f"fake claude: missing {f}")
if flag("--model") not in ("claude-opus-5-5", "claude-opus-5-6"):
    die(f"fake claude: unexpected model {flag('--model')!r}")
for name, want in (("--output-format", "stream-json"),
                   ("--permission-mode", "dontAsk"), ("--tools", "Read,Grep,Glob,Bash")):
    if flag(name) != want:
        die(f"fake claude: {name} is {flag(name)!r}, expected {want!r}")
if not flag("--append-system-prompt") or not flag("--json-schema"):
    die("fake claude: no brief or schema")

resume = "--resume" in args
sid = flag("--resume") if resume else flag("--session-id")
sess = state / f"{sid}.session"
if resume and not sess.exists():
    die(f"fake claude: no session {sid} to resume")
if not resume and sess.exists():
    die(f"fake claude: session {sid} already exists")
sess.write_text("x")
phase = 2 if resume else 1

prompt = sys.stdin.read()
secret = os.environ.get("FAKE_SECRET")
leaked = []
if secret:
    for path in Path(".").rglob("*"):
        if path.is_file() and secret in path.read_text(errors="ignore"):
            leaked.append(str(path))
with open(state / "calls.jsonl", "a") as f:
    f.write(json.dumps({"phase": phase, "sid": sid, "cwd": os.getcwd(), "env": sorted(os.environ),
                        "prompt": prompt, "model": flag("--model"), "allowed": args[args.index("--allowedTools") + 1:args.index("--permission-mode")],
                        "brief": flag("--append-system-prompt"),
                        "files": sorted(os.listdir(".")), "leaked": leaked}) + "\n")

events = [{"type": "system", "subtype": "init", "session_id": sid, "model": flag("--model"),
           "tools": ["Bash", "Glob", "Grep", "Read", "StructuredOutput"],
           "apiKeySource": os.environ.get("FAKE_API_KEY_SOURCE", "none"), "claude_code_version": "fake"}]
saved = f"/Users/x/.claude/projects/-private-tmp-ibee-review-sandbox/{sid}/tool-results/{os.environ.get('FAKE_PERSIST_' + str(phase), '')}"
if os.environ.get(f"FAKE_PERSIST_{phase}"):  # Claude Code saved an oversized tool output in the session's own folder
    events.append({"type": "user", "message": {"role": "user", "content": [
        {"type": "tool_result", "tool_use_id": "t0", "content":
            f"<persisted-output>\nOutput too large (29.7KB). Full output saved to: {saved}\n\nPreview (first 2KB):\n..."}]}})
if tool := os.environ.get(f"FAKE_TOOL_{phase}"):
    events.append({"type": "assistant", "message": {"content": [
        {"type": "tool_use", "name": "Bash", "input": {"command": tool.replace("{saved}", saved).replace("{sid}", sid)}}]}})
schema = json.loads(flag("--json-schema"))["properties"]
listed = re.findall(r"^  (\d+)\. ", prompt, flags=re.M)
if "Bash(./lookup *)" in args and phase == 1:   # a reviewer: two searches of the bank unless the test wants fewer
    for k in range(int(os.environ.get("FAKE_SEARCHES", "2"))):
        events.append({"type": "assistant", "message": {"content": [
            {"type": "tool_use", "id": f"s{k}", "name": "Bash", "input": {"command": f"./lookup '\\int x^{k}\\,dx' --limit 5"}}]}})
        events.append({"type": "user", "message": {"role": "user", "content": [
            {"type": "tool_result", "tool_use_id": f"s{k}", "is_error": k < int(os.environ.get("FAKE_REFUSED", "0")), "content": "..."}]}})
ruling = os.environ.get("FAKE_RULING", "different")
rulings = [{"n": int(n), "ruling": ruling if i == 0 else "different", "why": "fake ruling"} for i, n in enumerate(listed)]
if "FAKE_SKIP_RULING" in os.environ:
    rulings = rulings[1:]
rating = "est_time_sec" in schema and "verification_json" not in schema  # the difficulty rater's schema
rate = {"est_time_sec": int(os.environ.get("FAKE_RATE_T", "60")), "difficulty": float(os.environ.get("FAKE_RATE_D", "3")),
        "shock_factor": 2, "techniques": "power-rule, linearity", "recognized_source": os.environ.get("FAKE_RECOGNIZED", ""),
        "confidence": "medium"}
if rating and phase == 1:
    out = {"solved": True, "answer_latex": "blind", "answer_sympy": os.environ.get("FAKE_BLIND", "45/28"),
           "route": "1. expand (10 s) 2. integrate (20 s)", **rate, "anchors_compared": "fake anchors"}
elif "ideas" in schema:      # an inventor: FAKE_IDEAS is a JSON file with one list of ideas per session, used in turn
    lists = json.loads(Path(os.environ["FAKE_IDEAS"]).read_text())
    k = int(re.search(r"idea set (\d+)", prompt).group(1)) if "idea set" in prompt else sum(1 for _ in state.glob("*.inventor"))
    (state / f"{sid}.inventor").write_text("x")
    out = {"ideas": lists[k % len(lists)]}
elif "scores" in schema:
    marks = json.loads(os.environ.get("FAKE_JUDGE", "{}"))      # {text in the statement: originality}
    rows = re.findall(r"^(\d+)\. (.*)$", prompt, flags=re.M)
    out = {"scores": [{"n": int(n), "originality": next((v for t, v in marks.items() if t in line), 4), "naturalness": 3, "aha": 3, "fit": 3,
                       "nearest_known": "fake", "why": "fake judgement"} for n, line in rows]}
elif "picks" in schema:
    out = {"picks": [{"n": k, "pick": os.environ.get("FAKE_PICK", "A"), "why": "fake"} for k in range(1, len(re.findall(r"^  \d+\. A:", prompt, flags=re.M)) + 1)]}
elif "verification_json" in schema:      # a writer: FAKE_DRAFTS lists the replies of its first turn, second turn, ...
    turns = json.loads(Path(os.environ["FAKE_DRAFTS"]).read_text())
    k = sum(1 for line in (state / "calls.jsonl").open() if json.loads(line)["sid"] == sid) - 1
    out = turns[min(k, len(turns) - 1)]
    if "{" not in str(out.get("statement")) or out.get("statement") == "IDEA":
        st, ans = re.search(r"^Statement: (.*)$", prompt, flags=re.M), re.search(r"^Answer: (.*)$", prompt, flags=re.M)
        memo = state / f"{sid}.idea"
        if st:
            memo.write_text(json.dumps([st[1], ans[1]]))
        out["statement"], out["answer"] = json.loads(memo.read_text())
elif rating:
    out = {**rate, "revision_reason": os.environ.get("FAKE_REVISION", "")}
elif "rulings" in schema and "verdict" not in schema:   # a late ruling
    out = {"rulings": rulings}
elif phase == 1:
    known = os.environ.get("FAKE_KNOWN") == "1" or "a similar problem" in prompt and os.environ.get("FAKE_DECOY", "caught") == "caught"
    out = {"already_known": known, "known_problem": "fake known" if known else "", "solved": True, "answer_latex": "blind", "answer_sympy": os.environ.get("FAKE_BLIND", "45/28"),
           "method": "fake", "exact_match_search": "fake search", "notation_issues": ""}
else:
    verdict = os.environ.get("FAKE_VERDICT", "novel")
    out = {"rulings": rulings, "closest_ruling": os.environ.get("FAKE_CLOSEST", "same" if verdict == "duplicate" else "different"),
           "verdict": verdict, "novelty_score": int(os.environ.get("FAKE_SCORE", "3")),
           "closest_known": "none found", "closest_from_memory": False, "reason": "fake reason",
           "math_check": "fake check", "blind_vs_stored": "fake"}
if os.environ.get("FAKE_USAGE"):
    events.append({"type": "rate_limit_event", "rate_limit_info": {"status": "allowed", "unifiedWindows": {"five_hour": {
        "utilization": float(os.environ["FAKE_USAGE"]), "resetsAt": int(time.time()) + int(os.environ.get("FAKE_RESET", "3600"))}}}})
failed = os.environ.get("FAKE_FAIL") == str(phase)
events.append({"type": "result", "subtype": "error" if failed else "success", "is_error": failed,
               "result": "usage limit reached" if failed else "", "session_id": sid,
               "structured_output": None if failed else out, "num_turns": 2,
               "total_cost_usd": 0.01 * phase,  # like the real CLI: cumulative over a resumed session
               "permission_denials": []})
for e in events:
    print(json.dumps(e))
sys.exit(1 if failed else 0)
