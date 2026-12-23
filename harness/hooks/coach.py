"""SessionStart and PostToolUse hook: put the right facts in front of Claude at the moment they help.

  session start          the bank's state and the open batches
  a creation skill loads a fresh hand of idea cards and what real papers overuse
  a problem file saved   its closest known problems

It only adds context, and stays silent when anything goes wrong.
"""
from __future__ import annotations

import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "harness"))
IDEA_SKILLS = ("generate-integrals", "integral-ideation", "integral-construction")


def session() -> str:
    import bank
    import ibee
    version = ibee.bank_version()
    out = ["Integration bee harness:"]
    if version:
        n = json.loads((ibee.BANK / "index" / "manifest.json").read_text()).get("entries") if (ibee.BANK / "index" / "manifest.json").exists() else None
        out.append(f"- known-problem bank {version}" + (f", {n} problems" if n else "") + "; `ibee bank find '<latex>'` searches it.")
    else:
        out.append("- the known-problem bank has no usable index, so `verify` fails every problem: run `ibee bank build`.")
    for b in ibee.all_batches():
        if not b.get("finished"):
            out.append(f"- open batch {b['name']}: next step {ibee.batch_plan(b)['phase']} (`ibee next {b['name']}`)")
    return "\n".join(out)


def cards() -> str:
    import yaml
    import creativity
    decks = yaml.safe_load(creativity.SEEDS.read_text())
    a = creativity.atlas()
    out = ["A hand of idea cards, for thinking away from known integrals (a batch deals its own to each inventor):"]
    out += [f"- {deck.rstrip('s')}: {random.choice(c)}" for deck, c in decks.items()]
    if a["gaps"]:
        g = random.choice(a["gaps"])
        out.append(f"- rare pair in real papers: {g['mechanism']} x {g['setting']}")
    if a["overused"]:
        out.append("Overused in real papers: " + "; ".join(f"{o['mechanism']} x {o['setting']} ({o['seen']})" for o in a["overused"][:8]) + ".")
    return "\n".join(out)


def closest(path: str) -> str:
    import bank
    import dedupe
    import yaml
    p = yaml.safe_load(Path(path).read_text())
    if not str(p.get("statement") or "").strip():
        return ""
    hits = dedupe.lineup(dedupe.check_problem(p, bank.load_index()).hits, 5)
    if not hits:
        return f"{Path(path).stem}: nothing in the known-problem bank comes close."
    out = [f"{Path(path).stem}: closest known problems (a `block` means it is one of them, so redesign it):"]
    return "\n".join(out + [f"- [{h.level}] {h.src}: {' '.join(h.statement.split())[:200]} ({h.why})" for h in hits])


def main() -> None:
    event = json.load(sys.stdin)
    name, data = event.get("hook_event_name"), event.get("tool_input") or {}
    text = ""
    if name == "SessionStart":
        text = session()
    elif event.get("tool_name") == "Skill" and str(data.get("skill") or "").split(":")[-1] in IDEA_SKILLS:
        text = cards()
    elif event.get("tool_name") in ("Write", "Edit"):
        path = Path(str(data.get("file_path") or ""))
        if path.parent.name == "problems" and path.name.startswith("ib-") and path.suffix == ".yaml":
            text = closest(str(path))
    if text:
        print(json.dumps({"hookSpecificOutput": {"hookEventName": name, "additionalContext": text}}))


if __name__ == "__main__":
    try:
        main()
    except Exception as e:          # a coach that fails must never get in the way
        if "--debug" in sys.argv:
            raise
        sys.exit(0)
