"""Research and creativity: how a batch gets its ideas, before anything is written as a problem.

    atlas   what the known-problem bank overuses, and which combinations of mechanism and setting are rare
    ideate  sealed inventor sessions, each from its own random seed cards, hand in raw ideas; code checks every one at once
    judge   one sealed judge scores the anonymous survivors for originality, naturalness, surprise and fit
    write   each winner is written up in its own fresh session; code runs the machine checks and saves only what passes
    taste   the user's picks between public integrals, which show the judge what the user finds creative

`ibee next <batch>` names the step; ibee.py owns the batch and slots, this module owns problems/ideas/<batch>.yaml.
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import datetime as dt
import functools
import json
import math
import multiprocessing
import random
import re
import shutil
import statistics
import sys
import uuid
from collections import Counter
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ibee  # noqa: E402

SEEDS = ibee.ROOT / "harness" / "creativity" / "seeds.yaml"
IDEAS = ibee.PROBLEMS / "ideas"
TASTE = ibee.BANK / "taste.yaml"
IDEAS_PER_SESSION = 4
MAX_ROUNDS = 5            # idea rounds per batch before the user is asked
JUDGE_CHUNK = 40          # ideas one judge session compares
VERIFY_LIMIT = 60         # seconds for one answer check
MAX_REPAIRS = 2           # turns a writer gets to fix what the machine checks found
TASTE_EXAMPLES, TASTE_NEEDED = 5, 7
ROLES = ("inventor", "judge", "writer")
WEIGHTS = {"originality": 2, "aha": 1, "naturalness": 1, "fit": 1}

_S = lambda d="": {"type": "string", **({"description": d} if d else {})}  # noqa: E731
_IDEA = {
    "title": _S("a few plain words"),
    "from_seed": _S("one sentence: how the cards led to this"),
    "kind": {"type": "string", "enum": ["definite", "indefinite"]},
    "statement_latex": _S("the printed problem, LaTeX without $"),
    "integrand_sympy": _S("sympy syntax in x"), "lower_sympy": _S("empty if indefinite"), "upper_sympy": _S("empty if indefinite"),
    "answer_latex": _S(), "answer_sympy": _S("sympy syntax; for an indefinite integral, the antiderivative"),
    "domain_sympy": _S("indefinite only: an interval to sample, as 'a, b'"),
    "path": _S("the intended solution, one short line per step"),
    "mechanism": _S("primary technique id from skills/integral-techniques"),
    "setting": _S("what the integrand looks like, from the list in the packet"),
    "surprise": _S("the moment the solver will remember"),
    "nearest_known": _S("the closest known problem you found with ./lookup, and why this is not it"),
    "difficulty": {"type": "number"},
    "priced_steps": {"type": "array", "description": "the solver's whole route, priced with the step-cost table in skills/integral-timing: reading, finding the "
                     "idea, every written line, boxing the answer, one check", "items": {
                         "type": "object", "additionalProperties": False, "required": ["step", "sec"],
                         "properties": {"step": _S("a few words"), "sec": {"type": "integer"}}}},
    "est_time_sec": {"type": "integer", "description": "the sum of priced_steps"}}
IDEAS_SCHEMA = {"type": "object", "additionalProperties": False, "required": ["ideas"], "properties": {
    "ideas": {"type": "array", "items": {"type": "object", "additionalProperties": False, "properties": _IDEA,
                                          "required": list(_IDEA)}}}}
_FIVE = {"type": "integer", "enum": [1, 2, 3, 4, 5]}
_SCORE = {"n": {"type": "integer"}, **{k: _FIVE for k in WEIGHTS}, "nearest_known": _S(), "why": _S("one sentence")}
JUDGE_SCHEMA = {"type": "object", "additionalProperties": False, "required": ["scores"], "properties": {
    "scores": {"type": "array", "items": {"type": "object", "additionalProperties": False, "properties": _SCORE,
                                           "required": list(_SCORE)}}}}
TASTE_SCHEMA = {"type": "object", "additionalProperties": False, "required": ["picks"], "properties": {
    "picks": {"type": "array", "items": {"type": "object", "additionalProperties": False, "required": ["n", "pick", "why"],
                                          "properties": {"n": {"type": "integer"}, "pick": {"type": "string", "enum": ["A", "B"]},
                                                         "why": _S()}}}}}
_DRAFT = {
    "kind": {"type": "string", "enum": ["definite", "indefinite", "other"]},
    "statement": _S("LaTeX without $"), "answer": _S("LaTeX"), "solution": _S("LaTeX: Key idea, steps, answer line"),
    "verification_json": _S("the verification block as a JSON object (skills/integral-construction/references/verification.md)"),
    "difficulty": {"type": "number"}, "est_time_sec": {"type": "integer"}, "shock_factor": {"type": "integer"},
    "techniques": _S("comma-separated ids, primary first"), "answer_form": _S(),
    "inspiration": _S("the idea family, in a few words"), "changed": _S("what you changed in the idea and why, or empty")}
DRAFT_SCHEMA = {"type": "object", "additionalProperties": False, "properties": _DRAFT, "required": list(_DRAFT)}


# ---------------------------------------------------------------- the atlas
def atlas() -> dict:
    """How often each mechanism, setting and pair of them occurs in the papers of the bank; cached per bank version."""
    import bank
    version = ibee.bank_version()
    path = ibee.BANK / "index" / "atlas.json"
    try:
        a = json.loads(path.read_text())
        if a["bank"] == version:
            return a
    except (OSError, ValueError, KeyError):
        pass
    rows = [(e["mechanism"], e["setting"]) for e in bank.all_entries()
            if e.get("mechanism") and e.get("setting") and "/second" not in e["src"]]
    how, look, pairs = Counter(m for m, _ in rows), Counter(s for _, s in rows), Counter(rows)
    n = max(1, len(rows))
    gaps = []   # both halves are familiar, the combination is rare: open, but not outlandish
    for m, hm in how.items():
        for s, hs in look.items():
            expected = hm * hs / n
            if s != "other" and expected >= 3 and pairs[m, s] <= 0.25 * expected:
                gaps.append({"mechanism": m, "setting": s, "seen": pairs[m, s], "expected": round(expected, 1)})
    gaps.sort(key=lambda g: (g["seen"] - g["expected"], g["mechanism"], g["setting"]))
    a = {"bank": version, "problems": len(rows), "mechanisms": dict(how.most_common()), "settings": dict(look.most_common()),
         "overused": [{"mechanism": m, "setting": s, "seen": c} for (m, s), c in pairs.most_common(25)], "gaps": gaps[:80]}
    if version:
        path.write_text(json.dumps(a, indent=1))
    return a


def cmd_atlas(args) -> None:
    a = atlas()
    print(f"{a['problems']} labelled problems from papers in bank {a['bank']}")
    print("most common mechanisms: " + ", ".join(f"{m} {c}" for m, c in list(a["mechanisms"].items())[:15]))
    print("most common settings:   " + ", ".join(f"{m} {c}" for m, c in list(a["settings"].items())[:12]))
    print("overused pairs:")
    for o in a["overused"][:args.limit]:
        print(f"  {o['seen']:4}  {o['mechanism']} x {o['setting']}")
    print("rare pairs of two familiar halves (seen, expected from the halves alone):")
    for g in a["gaps"][:args.limit]:
        print(f"  {g['seen']:4} / {g['expected']:5}  {g['mechanism']} x {g['setting']}")


# ---------------------------------------------------------------- the ideas file
def ideas_path(name: str) -> Path:
    return IDEAS / f"{name}.yaml"


def load_ideas(name: str) -> dict:
    p = ideas_path(name)
    return (yaml.safe_load(p.read_text()) if p.exists() else None) or {"batch": name, "rounds": [], "drawn": {}, "ideas": []}


def save_ideas(d: dict) -> None:
    IDEAS.mkdir(parents=True, exist_ok=True)
    ibee.save(ideas_path(d["batch"]), d)


def with_status(d: dict, *names) -> list[dict]:
    return [i for i in d["ideas"] if i["status"] in names]


def floor_for(fmt: str | None) -> int:
    """The judge's originality score an idea needs to be written: the round's mean bar, rounded up."""
    bar = ibee.novelty_bar(fmt)
    return math.ceil(bar["mean"]) if bar else 1


def total(i: dict) -> int:
    return sum(w * i["scores"][k] for k, w in WEIGHTS.items())


def problem_of(i: dict) -> tuple[dict, bool]:
    """(the problem written from an idea, is it still in the database?)"""
    pid = i.get("problem")
    while pid and (ibee.ARCHIVE / f"{pid}.yaml").exists():
        p = ibee.load(ibee.ARCHIVE / f"{pid}.yaml")
        if not p.get("superseded_by"):
            return p, False
        pid = p["superseded_by"]
    if pid and (ibee.PROBLEMS / f"{pid}.yaml").exists():
        return ibee.load(ibee.PROBLEMS / f"{pid}.yaml"), True
    return {}, "problem" not in i


def pace(d: dict, rnd: int) -> float:
    """How many times longer than its inventors said the rater found the problems of one round of ideas (1 before it is known)."""
    ratios = [t / i["est_time_sec"] for i in d["ideas"] if i.get("round") == rnd and i.get("problem")
              and (t := (problem_of(i)[0].get("difficulty_review") or {}).get("est_time_sec"))]
    return statistics.median(ratios) if len(ratios) >= 4 else 1.0


def priced(i: dict) -> dict:
    """The idea with its time as the sum of its own priced steps: a total below its parts is a guess, not an estimate."""
    return {**i, "est_time_sec": max(i["est_time_sec"], sum(max(0, s["sec"]) for s in i.get("priced_steps") or []))}


def price_line(i: dict) -> list[str]:
    steps = i.get("priced_steps") or []
    return [f"{i['est_time_sec']} s: " + ", ".join(f"{s['step']} {s['sec']}" for s in steps)] if steps else []


def taken_ideas(d: dict) -> list[dict]:
    """The ideas whose problem still holds a slot."""
    return [i for i in with_status(d, "written") if problem_of(i)[1]]


def kind_room(spec: dict, used: list[dict]) -> dict[str, int]:
    """How many more definite and indefinite problems the batch takes, when the user asked for a mix ({} without one)."""
    if not (mix := spec.get("indefinite")):
        return {}
    have = Counter("indefinite" if i.get("kind") == "indefinite" else "definite" for i in used)
    return {"indefinite": max(0, mix[1] - have["indefinite"]), "definite": max(0, spec["count"] - mix[0] - have["definite"])}


def mix_lines(b: dict, d: dict) -> list[str]:
    """What the user's mix leaves for the open slots, for the inventors and the judge."""
    if not (room := kind_room(b["spec"], taken_ideas(d))):
        return []
    lo, hi = b["spec"]["indefinite"]
    need = [k for k, r in room.items() if r]
    return [f"Of the batch's {b['spec']['count']} problems, {lo} to {hi} are indefinite integrals and the rest definite. The open slots have room for "
            + " and ".join(f"{room[k]} more {k}" for k in need)
            + (f", so every idea must be {'an' if need[0] == 'indefinite' else 'a'} {need[0]} integral." if len(need) == 1 else ".")]


def pick(d: dict, spec: dict, n: int) -> list[dict]:
    """The best judged ideas, kept varied: an idea costs points for every one already chosen with the same mechanism or setting,
    and for a difficulty level that already has its share, so that a batch covers its whole difficulty range. An idea that is
    outside the range, too long at the pace the rater measured for its round, or of a kind (definite, indefinite) that already
    fills its part of the user's mix, is not taken."""
    lo, hi = (spec.get(k) or default for k, default in (("min_diff", 1), ("max_diff", 10)))
    cap = clock_cap({"spec": spec})
    paces = {k: pace(d, k) for k in {i.get("round") for i in d["ideas"]}}
    pool = [i for i in with_status(d, "judged") if i["scores"]["originality"] >= floor_for(spec.get("format"))
            and lo - 0.5 <= i["difficulty"] <= hi + 0.5 and i.get("est_time_sec", 0) * paces[i.get("round")] <= cap]
    taken = taken_ideas(d)
    top = max(math.ceil(lo), math.floor(reach(lo, hi, cap)))     # no level counts on problems that its clock rarely allows
    level = lambda i: min(max(math.floor(i["difficulty"] + 0.5), math.ceil(lo)), top)  # noqa: E731
    share = math.ceil((spec.get("count") or n) / (top - math.ceil(lo) + 1))
    out: list[dict] = []
    while pool and len(out) < n:
        used = [*taken, *out]
        cost = lambda i: (3 * sum(j["mechanism"] == i["mechanism"] for j in used) + sum(j["setting"] == i["setting"] for j in used)  # noqa: E731
                          + 2 * max(0, sum(level(j) == level(i) for j in used) - share + 1))
        best = max(pool, key=lambda i: (total(i) - cost(i), i["scores"]["originality"], i["id"]))
        pool.remove(best)
        if kind_room(spec, used).get(best.get("kind", "definite"), 1):
            out.append(best)
    return out


def next_step(b: dict, n: int) -> tuple[str, str]:
    """(phase, why) for a batch with n open slots: write what is chosen, else judge what is new, else invent more."""
    d = load_ideas(b["name"])
    if ready := pick(d, b["spec"], n):
        return "write", f"{len(ready)} chosen idea(s) for {n} open slot(s)"
    if new := with_status(d, "candidate"):
        return "judge", f"{len(new)} idea(s) passed the machine checks and wait for the judge"
    if len(d["rounds"]) < MAX_ROUNDS + (b.get("extra_idea_rounds") or 0):
        return "ideate", f"{n} open slot(s) and no idea left that is original enough"
    return "out-of-ideas", f"{len(d['rounds'])} rounds of ideas left {n} slot(s) open"


# ---------------------------------------------------------------- one sealed session
def brief(role: str) -> str:
    return (ibee.BRIEFS / "creative.md").read_text() + "\n" + (ibee.BRIEFS / f"{role}.md").read_text()


def sealed(role: str, name: str, turns, schema: dict, args) -> tuple[dict | None, dict]:
    """One sealed session. `turns` is a generator: it yields prompts, receives each checked output, and returns the result.
    Returns (result or None, record); the record says why there is no result."""
    sid = str(uuid.uuid4())
    text = brief(role)
    record = {"role": role, "session_id": sid, "date": dt.datetime.now().isoformat(timespec="seconds"),
              "model": ibee.REVIEW_MODEL, "cost_usd_estimate": 0.0, "searches": 0}
    box, logs, result = ibee.build_sandbox({}, sid), [], None
    try:
        prompt, resume = next(turns), False
        while True:
            ev = ibee.run_session(box, sid, prompt, schema, text, args.effort, resume, args.timeout_min, ibee.REVIEW_MODEL, search=True)
            logs.append(ev)
            voids, info = ibee.audit_events(ev, sid, ibee.REVIEW_MODEL)
            record["cost_usd_estimate"] = round(max(record["cost_usd_estimate"], info["cost_usd_estimate"] or 0), 4)
            record["searches"] = len(ibee.bank_searches([e for L in logs for e in L]))
            if voids:
                return None, {**record, "outcome": "void", "reasons": voids}
            out = next(e for e in reversed(ev) if e.get("type") == "result").get("structured_output")
            if errs := ibee._check_output(out, schema):
                return None, {**record, "outcome": "invalid", "reasons": errs}
            try:
                prompt, resume = turns.send(out), True
            except StopIteration as done:
                result = done.value
                return result, {**record, "outcome": "ok"}
    finally:
        shutil.rmtree(box, ignore_errors=True)
        if logs:
            ibee.REVIEW_LOGS.mkdir(parents=True, exist_ok=True)
            with open(ibee.REVIEW_LOGS / f"{name}-{role}-{sid}.jsonl", "w") as f:
                for phase, evs in enumerate(logs, 1):
                    f.write(json.dumps({"phase": phase}) + "\n")
                    f.writelines(json.dumps(e) + "\n" for e in evs)


def _worker(fn_name: str, job: dict, argd: dict):
    try:
        return globals()[fn_name](job, argparse.Namespace(**argd)), None
    except ibee.ReviewStop as e:
        return None, str(e)


def run_jobs(fn_name: str, jobs: list[dict], args, keep) -> None:
    """Run the jobs in up to args.jobs fresh sessions at once and hand each result to keep() as it arrives.
    On a usage limit, a CLI failure or an error in the harness nothing new starts, and what is finished is kept."""
    if not 1 <= args.jobs <= ibee.MAX_JOBS:
        sys.exit(f"--jobs must be 1-{ibee.MAX_JOBS}")
    lock, stopped, broken = ibee._acquire_lock(), None, None
    argd = {k: v for k, v in vars(args).items() if k != "fn"}
    try:
        with cf.ProcessPoolExecutor(min(args.jobs, len(jobs)), mp_context=multiprocessing.get_context("spawn")) as ex:
            futs = {ex.submit(_worker, fn_name, j, argd): j for j in jobs}
            for f in cf.as_completed(futs):
                if f.cancelled():
                    continue
                try:
                    result, why = f.result()
                except Exception as e:  # noqa: BLE001 - raised again below, once the other sessions have handed in their work
                    broken, why = broken or e, "error"
                if why is None:
                    keep(futs[f], result)
                    continue
                stopped = stopped or why
                for g in futs:
                    g.cancel()
    finally:
        lock.unlink(missing_ok=True)
        shutil.rmtree(ibee.sandbox_dir(), ignore_errors=True)
    if broken:
        raise broken
    if stopped:
        print(f"stopped: {stopped}. Finished work is saved; run the same command again later.", file=sys.stderr)
        sys.exit(2)


def open_batch(name: str, phase: str) -> tuple[dict, dict]:
    b = ibee.load_batch(name)
    plan = ibee.batch_plan(b)
    if plan["phase"] != phase:
        sys.exit(f"batch {name} is at the {plan['phase']} step, not {phase}; run `ibee next {name}`")
    return b, plan


@functools.lru_cache(1)
def timed_real_problems() -> list[tuple[float, float, str]]:
    """(rater's seconds, rater's D, statement) of the real integrals the sealed rater has timed. Never MIT 2026: held out."""
    import calib
    out, seen = [], {}
    for y in calib.TRAIN_YEARS:
        seen |= {p["id"]: p["statement"] for rnd in calib.ROUNDS for p in calib.round_problems(y, rnd)}
        for name in ("q", "qf"):
            paper = ibee.load(ibee.BANK / "read" / f"mit-{y}-{name}.yaml") if (ibee.BANK / "read" / f"mit-{y}-{name}.yaml").exists() else {}
            seen |= {p["id"]: p["statement"] for v in paper.values() if isinstance(v, list) for p in v if isinstance(p, dict) and "statement" in p}
    rated = {f.stem: f for folder in [*sorted(calib.RATINGS.glob("*")), calib.RATINGS.parent / "qualifier-check"] for f in folder.glob("mit-*.yaml")}
    for pid, f in sorted(rated.items()):
        if pid in seen:
            r = ibee.load(f)
            out.append((r["est_time_sec"], r["difficulty"], " ".join(seen[pid].split())))
    return sorted(out)


def reach(lo: float, hi: float, cap: float) -> float:
    """The hardest level, inside the asked range, at which a third of the real problems the rater timed fit the clock. A level with too
    few timed problems to tell is allowed."""
    if cap == math.inf:
        return hi
    level = hi
    while level > lo:
        near = [sec for sec, diff, _ in timed_real_problems() if abs(diff - level) <= 0.5]
        if len(near) < 6 or sum(sec <= cap for sec in near) * 3 >= len(near):
            return level
        level -= 0.5
    return lo


def rated_lines(d: dict, cap: float, lo: float = 0) -> list[str]:
    """What the rater measured on this batch so far, with its own priced routes: the inventors of a later round learn its clock and its
    difficulty scale from it. `lo` is the easiest level the batch takes."""
    rated = []
    for i in d["ideas"]:
        r = (problem_of(i)[0].get("difficulty_review") or {}) if i.get("problem") else {}
        if r.get("est_time_sec"):
            rated.append((r["est_time_sec"], i, " ".join(str(((r.get("runner") or {}).get("blind") or {}).get("route") or "").split())[:900],
                          r.get("difficulty") or 0))
    if not rated or cap == math.inf:
        return []
    rated.sort(key=lambda t: (t[0], t[1]["id"]))
    fits, over = [t for t in rated if t[0] <= cap], [t for t in rated if t[0] > cap]
    ratio = statistics.median(t / i["est_time_sec"] for t, i, *_ in rated)
    easy = sorted((t for t in rated if 0 < t[3] < lo), key=lambda t: (t[3], t[1]["id"]))
    shown = [*fits[-2:], *over[:2], *over[len(over) // 2:][:1]]
    shown += [t for t in easy[:1] if t not in shown]
    level = lambda x: f", D{x:g}" if x else ""  # noqa: E731
    return [f"The rater has timed {len(rated)} problems of this batch, and {len(fits)} fit its {cap:.0f} s. It needed {ratio:.1f} times what their inventors "
            "said." + (f" It found {len(easy)} of them easier than D{lo:g} on its scale: hide the idea better, do not add steps." if easy else "")
            + " Learn its clock and its scale from how it judged these (do not reuse the problems):",
            *[f"  {t:g} s{level(diff)}, its inventor said {i['est_time_sec']} s{level(i.get('difficulty'))}: {i['statement_latex']}"
              + (f"\n    {route}" if route else "") for t, i, route, diff in shown]]


def clock_lines(b: dict, cap: float) -> list[str]:
    """What the rater's clock calls short: real problems with its times, some that fit and some that do not."""
    lo, hi = b["spec"]["min_diff"], b["spec"]["max_diff"]
    near = [t for t in timed_real_problems() if lo - 1 <= t[1] <= hi + 1 and len(t[2]) < 200]
    spread = lambda L, n: L if len(L) <= n else [L[round(k * (len(L) - 1) / (n - 1))] for k in range(n)]  # noqa: E731
    fits, over = spread([t for t in near if t[0] <= cap], 8), spread([t for t in near if 1.2 * cap <= t[0] <= 3 * cap], 4)
    if not fits:
        return []
    show = lambda L: [f"  {sec:g} s, D{diff:g}: {st}" for sec, diff, st in L]  # noqa: E731
    return [f"Its clock is slower than you think: it counts finding the idea, every line by hand and a check, and inventors here have guessed "
            f"about half of its times. Judge yours against these real problems it has timed (for their length only, never as models). "
            f"Within {cap:.0f} s:", *show(fits), *(["Too long:", *show(over)] if over else [])]


def clock_cap(b: dict) -> float:
    """The longest time on the rater's own clock that still fits the batch's limit (no limit: infinite)."""
    lim = ibee._limit(b["spec"].get("time_limit_sec"))
    return (ibee.rater_raw_ceiling(lim) or lim) if lim else math.inf


def spec_lines(b: dict) -> list[str]:
    s = b["spec"]
    lim = ibee._limit(s.get("time_limit_sec"))
    cap = ibee.rater_raw_ceiling(lim) if lim else None
    out = [f"Audience {s['audience']}; style {s['flavor']}; round {s['format']}; difficulty {s['min_diff']:g} to {s['max_diff']:g} on the "
           "1-10 scale of skills/integral-difficulty."]
    if lim:
        out.append(f"Hard limit {lim:g} s per integral. A sealed rater times every problem, and one over {cap or lim:.0f} s on its clock is thrown "
                   f"away, so aim for at most {(cap or lim) * 0.8:.0f} s on that clock.")
        out += clock_lines(b, cap or lim)
    if s.get("min_shock"):
        out.append(f"Shock factor at least {s['min_shock']}.")
    if s.get("techniques"):
        out.append("Asked-for techniques: " + ", ".join(s["techniques"]) + ".")
    if s.get("notes"):
        out.append(f"Notes from the user: {s['notes']}")
    return out


# ---------------------------------------------------------------- ideate
def draw(d: dict, deck: str, cards: list[str], rng: random.Random) -> str:
    """A card this batch has not used; a deck that runs out is shuffled again."""
    used = d["drawn"].setdefault(deck, [])
    left = [c for c in cards if c not in used]
    if not left:
        used.clear()
        left = list(cards)
    card = rng.choice(left)
    used.append(card)
    return card


def deal(b: dict, d: dict, n: int) -> list[dict]:
    """One hand per inventor: four cards, a rare pair from the atlas, and a target difficulty spread over the batch's range."""
    decks, a = yaml.safe_load(SEEDS.read_text()), atlas()
    rnd = len(d["rounds"]) + 1
    rng = random.Random(f"{b['name']}:{rnd}")
    lo, hi = b["spec"]["min_diff"], b["spec"]["max_diff"]
    hi = reach(lo, hi, clock_cap(b))
    pairs = [f"{g['mechanism']} x {g['setting']}" for g in a["gaps"]] or ["any x any"]
    hands = []
    for k in range(n):
        hands.append({"n": k + 1, "round": rnd, **{deck.rstrip("s"): draw(d, deck, cards, rng) for deck, cards in decks.items()},
                      "gap": draw(d, "gaps", pairs, rng), "difficulty": round(lo + (hi - lo) * (k + 0.5) / n, 1)})
    return hands


def idea_packet(b: dict, hand: dict, d: dict) -> str:
    import bank
    a = atlas()
    lines = [f"Invent {IDEAS_PER_SESSION} integrals for a new batch. Nobody else has your cards.", "", *spec_lines(b), *rated_lines(d, clock_cap(b), b["spec"]["min_diff"]),
             *mix_lines(b, d),
             f"Aim for difficulty about {hand['difficulty']:g}; the ideas may differ by a point.", "", "Your cards:",
             f"  where it comes from: {hand['origin']}", f"  must be visible in the print: {hand['object']}",
             f"  constraint: {hand['constraint']}", f"  what the solver should feel: {hand['surprise']}",
             f"  rare combination in {a['problems']} real problems (mechanism x setting): {hand['gap']}", "",
             "Use the first card in every idea and the others where they help. Drop a card rather than force it.", "",
             "Overused in real papers, so avoid them unless something about yours is really new (mechanism x setting, times seen):",
             *[f"  {o['mechanism']} x {o['setting']}, {o['seen']}" for o in a["overused"][:18]], "",
             "Settings to choose from: " + ", ".join(bank.SETTINGS) + "."]
    if had := [i for i in d["ideas"] if i["status"] != "dropped"]:
        lines += ["", "Already invented for this batch, so go somewhere else:", *[f"  - {i['title']} ({i['mechanism']})" for i in had[-60:]]]
    lines += ["", f"Reply with exactly {IDEAS_PER_SESSION} ideas as JSON. Each must come from a different line of thought: four versions of "
              "one integral count as one idea."]
    return "\n".join(lines)


def as_problem(i: dict, b: dict) -> dict:
    """An idea dressed as a draft, so that the same machine checks run on it as on a finished problem."""
    v = {"method": "definite", "var": "x", "integrand": i["integrand_sympy"], "lower": i["lower_sympy"], "upper": i["upper_sympy"],
         "answer": i["answer_sympy"]}
    if i["kind"] == "indefinite":
        ends = [t.strip() for t in str(i.get("domain_sympy") or "").split(",") if t.strip()]
        v = {"method": "indefinite", "var": "x", "integrand": i["integrand_sympy"], "antiderivative": i["answer_sympy"],
             **({"domain": ends} if len(ends) == 2 else {})}
    return {"id": i["id"], "kind": i["kind"], "statement": i["statement_latex"], "answer": i["answer_latex"], "verification": v,
            "batch": b["name"], "meta": {"difficulty": i["difficulty"], "est_time_sec": i["est_time_sec"],
                                         "format": [b["spec"]["format"]], "audience": b["spec"]["audience"], "flavor": [b["spec"]["flavor"]]}}


def verify(p: dict, idea: bool = False) -> tuple[str, str]:
    """The answer check with a time cap: some integrands take mpmath hours. A raw idea may still have a general letter in it, so it
    gets the rough small cases first; a finished draft gets exactly the check that `ibee verify` runs."""
    try:
        with ibee._TimeLimit(VERIFY_LIMIT):
            return (small_cases(p) if idea else None) or ibee.verify_problem(p)
    except TimeoutError:
        return "error", "TimeoutError"


def undecided(msg: str) -> bool:
    """A check that could not finish, or that missed by under 1% because nobody has named the jumps and cusps yet, says nothing
    against an idea. The writer names them, and the finished problem has to pass at full precision."""
    if "TimeoutError" in msg or "ZeroDivisionError" in msg:
        return True
    m = re.search(r"quad=(\S+) answer=(\S+) err=", msg)
    try:
        quad, answer = (complex(z) for z in m.groups())
    except (AttributeError, ValueError):
        return False
    return abs(quad - answer) < 0.01 * abs(answer)


def small_cases(p: dict) -> tuple[str, str] | None:
    """An idea with a general n: a formula in n is checked at n = 2 and 5, a limit by whether small cases approach it.
    None if there is no such letter. This only weeds out wrong ideas: the writer still has to prove the finished problem."""
    import mpmath
    import sympy as sp
    v, keys = p["verification"], ("integrand", "lower", "upper", "answer", "antiderivative")
    sym, loc = ibee._locals("x")
    try:
        e = {k: sp.sympify(ibee._sym(v[k], loc)) for k in keys if v.get(k)}
        letters = set().union(*(x.free_symbols for x in e.values())) - {sym}
    except TimeoutError:
        raise
    except Exception:  # noqa: BLE001 - the ordinary check says what is wrong
        return None
    if len(letters) != 1:
        return ("unstable", f"{len(letters)} general letters: left to the writer") if letters else None
    n = letters.pop()
    if any(n in e[k].free_symbols for k in ("answer", "antiderivative") if k in e):
        for size in (2, 5):
            status, msg = ibee.verify_problem({**p, "verification": {**v, **{k: str(x.subs(n, size)) for k, x in e.items()}}})
            if status != "pass":
                return status, f"at {n} = {size}: {msg}"
        return "pass", f"checked at {n} = 2 and 5"
    if v["method"] != "definite" or not re.search(r"\\(?:to|rightarrow)\s*\+?\s*\\infty", p["statement"]):
        return "unstable", f"depends on {n}: left to the writer"
    try:
        want, off = mpmath.mpf(sp.N(e["answer"], 20)), []
        for size in (10, 80, 640):
            f = ibee.numeric(sym, e["integrand"].subs(n, size))
            a, b = (sp.lambdify((), e[k].subs(n, size), "mpmath")() for k in ("lower", "upper"))
            cuts = [a, b] if mpmath.isinf(a) or mpmath.isinf(b) else mpmath.linspace(a, b, 17)
            off.append(float(abs(mpmath.quad(f, cuts) - want) / (1 + abs(want))))
    except TimeoutError:
        raise
    except Exception as err:  # noqa: BLE001 - not a verdict on the idea
        return "unstable", f"small cases could not be computed ({type(err).__name__}): left to the writer"
    if any(abs(k) >= 50 for x in e.values() for k in x.atoms(sp.Integer)):
        return "unstable", f"{n} = 640 is not yet large next to the numbers printed: left to the writer"
    if off[2] > 0.02 and off[2] > 0.5 * off[0]:
        return "fail", f"{n} = 10, 80, 640 are off the stated limit by {', '.join(f'{x:.2g}' for x in off)}"
    return "pass", f"small cases approach the limit (off by {', '.join(f'{x:.2g}' for x in off)})"


def check_idea(i: dict, b: dict, others: list[dict]) -> tuple[list[str], dict]:
    """(why the idea is dropped, the novelty report). An answer that cannot be checked numerically yet is left to the writer."""
    import novelty
    p = as_problem(i, b)
    why = [f"not a single integral: {r}" for r in ibee.multiple_integral_reasons(p["statement"])]
    status, msg = verify(p, idea=True)
    if status in ("fail", "error") and not undecided(msg):
        why.append(f"answer check {status}: {msg[:200]}")
    _, loc = ibee._locals("x")
    est, reasons = novelty.elementary_check(p, lambda t: ibee._sym(t, loc))
    if est != "pass":
        why.append("answer not elementary: " + "; ".join(reasons)[:200])
    lim = ibee._limit(b["spec"].get("time_limit_sec"))
    if lim and i["est_time_sec"] > (cap := ibee.rater_raw_ceiling(lim) or lim):
        why.append(f"too long: {i['est_time_sec']} s, and the rater's clock allows {cap:.0f} s")
    report = {}
    if not why:     # the search is the slow part
        report = ibee.novelty_report(p, others)
        if report["status"] not in ibee.NOVELTY_OK:
            why.append(f"novelty {report['status']}: " + "; ".join(report.get("blocks") or report.get("reasons") or [])[:300])
    return why, report


def invent(job: dict, args) -> tuple[list | None, dict]:
    def turns():
        out = yield job["packet"]
        return out["ideas"]
    return sealed("inventor", job["batch"], turns(), IDEAS_SCHEMA, args)


def cmd_ideate(args) -> None:
    if args.sessions is not None and args.sessions < 1:
        sys.exit("--sessions needs at least 1")
    if args.more:
        b = ibee.load_batch(args.batch)
        b["extra_idea_rounds"] = (b.get("extra_idea_rounds") or 0) + 1
        ibee.save(ibee.batch_path(args.batch), b)
    b = ibee.load_batch(args.batch)
    if not ibee.open_slots(b) or next_step(b, ibee.open_slots(b))[0] != "ideate":
        open_batch(args.batch, "ideate")    # says which step is next
    if not ibee.bank_version():
        sys.exit("the known-problem bank is missing or unfinished, so ideas cannot be checked; run `ibee bank status`")
    d = load_ideas(args.batch)
    hands = deal(b, d, min(args.sessions or math.inf, ibee.open_slots(b)))
    jobs = [{"batch": b["name"], "hand": h, "packet": idea_packet(b, h, d)} for h in hands]
    rnd = {"round": len(d["rounds"]) + 1, "date": dt.date.today().isoformat(), "hands": hands, "sessions": []}
    d["rounds"].append(rnd)
    pool, tally = ibee.comparison_pool({}), Counter()

    def keep(job, got):
        ideas, record = got
        rnd["sessions"].append({**record, "hand": job["hand"]["n"]})
        for raw in (ideas or [])[:2 * IDEAS_PER_SESSION]:
            i = {"id": f"idea-{len(d['ideas']) + 1:03d}", "round": rnd["round"], "hand": job["hand"]["n"], **priced(raw)}
            why, report = check_idea(i, b, pool + [as_problem(j, b) for j in d["ideas"] if j["status"] != "dropped"])
            i |= {"status": "dropped" if why else "candidate", **({"dropped": why} if why else {}),
                  "lineup": [{k: h[k] for k in ("src", "title", "statement", "why") if k in h} for h in report.get("lineup", [])[:4]]}
            d["ideas"].append(i)
            tally["dropped" if why else "kept"] += 1
            print(f"{i['id']}: {'dropped: ' + '; '.join(why)[:160] if why else 'passed the machine checks'}", flush=True)
        if ideas is None:
            print(f"inventor {job['hand']['n']}: {record['outcome'].upper()}: {'; '.join(record['reasons'])[:200]}", file=sys.stderr)
        save_ideas(d)

    try:
        run_jobs("invent", jobs, args, keep)
    finally:
        if not rnd["sessions"]:   # nothing ran (usage limit at the start): the round does not count
            d = load_ideas(args.batch)
        cost = sum(s["cost_usd_estimate"] for s in rnd["sessions"])
        print(f"-- round {rnd['round']}: {tally['kept']} idea(s) passed the machine checks, {tally['dropped']} dropped "
              f"(about ${cost:.2f} at list price); next: `ibee next {args.batch}`")


def cmd_recheck(args) -> None:
    """Check every idea that has not been judged again, in order and by the same rules: for use after the engine or the bank changed."""
    b, d = ibee.load_batch(args.batch), load_ideas(args.batch)
    lock = ibee._acquire_lock()
    try:
        pool, before = ibee.comparison_pool({}), {i["id"]: i["status"] for i in d["ideas"]}
        for i in d["ideas"]:
            if i["status"] not in ("candidate", "dropped"):
                continue
            why, report = check_idea(i, b, pool + [as_problem(j, b) for j in d["ideas"] if j is not i and (
                j["status"] not in ("candidate", "dropped") or j["status"] == "candidate" and j["id"] < i["id"])])
            i.pop("dropped", None)
            i |= {"status": "dropped" if why else "candidate", **({"dropped": why} if why else {}),
                  "lineup": [{k: h[k] for k in ("src", "title", "statement", "why") if k in h} for h in report.get("lineup", [])[:4]]}
            if i["status"] != before[i["id"]]:
                print(f"{i['id']}: {before[i['id']]} -> {i['status']}" + (f": {'; '.join(why)[:160]}" if why else ""), flush=True)
        save_ideas(d)
    finally:
        lock.unlink(missing_ok=True)
    print(f"-- {len(with_status(d, 'candidate'))} idea(s) pass, {len(with_status(d, 'dropped'))} dropped; next: `ibee next {args.batch}`")


# ---------------------------------------------------------------- taste
def load_taste() -> dict | None:
    return yaml.safe_load(TASTE.read_text()) if TASTE.exists() else None


def taste_lines() -> list[str]:
    """The user's example picks, for the judge."""
    t = load_taste()
    shown = [p for p in (t or {}).get("pairs", [])[:TASTE_EXAMPLES] if p.get("pick") in ("A", "B")]
    likes = [f"  - {x}" for x in (t or {}).get("likes") or []]
    likes = ["", "What the person who runs these tests calls creative, in their own words:", *likes] if likes else []
    if not shown:
        return likes
    out = [*likes, "", "How the person who runs these tests judges creativity. For each pair of public integrals, the one they found more creative:"]
    for p in shown:
        out += [f"  more creative: {p[p['pick']]['statement']}", f"  less creative: {p['B' if p['pick'] == 'A' else 'A']['statement']}"
                + (f"\n  their reason: {p['why']}" if p.get("why") else "")]
    return out


def taste_problem() -> str | None:
    """Why the judge may not be used yet, or None."""
    t = load_taste()
    if not t or any(p.get("pick") not in ("A", "B", "same") for p in t["pairs"]):
        return "the user has not judged the taste pairs yet: `ibee taste make`, then ask the user and record with `ibee taste record`"
    if "agreed" not in t:
        return "the judge has not been compared with the user's picks yet: `ibee taste test`"
    if t["agreed"] < TASTE_NEEDED * t["tested"] / (len(t["pairs"]) - TASTE_EXAMPLES) and not t.get("accepted"):
        return (f"the judge agreed with the user on only {t['agreed']} of {t['tested']} pairs: show the user, and continue only if they "
                "accept it (`ibee taste accept`)")
    return None


def compare_pairs(job: dict, args) -> tuple[list | None, dict]:
    def turns():
        out = yield job["packet"]
        if sorted(p["n"] for p in out["picks"]) != list(range(1, job["n"] + 1)):
            out = yield f"Give exactly one pick for each of the {job['n']} pairs, by number."
        return out["picks"]
    return sealed("judge", "taste", turns(), TASTE_SCHEMA, args)


def cmd_taste(args) -> None:
    import bank
    t = load_taste()
    if args.action == "make":
        if t and any(p.get("pick") for p in t["pairs"]) and not args.again:
            sys.exit("the user already judged pairs; --again starts over")
        import dedupe
        rng, pool, seen = random.Random(args.seed), [], set()
        for e in bank.all_entries():
            st = e["statement"].strip()
            if e["tier"] in ("bee", "calibration") and 25 <= len(st) <= 110 and st.startswith("\\int") and "text" not in st \
                    and "/second" not in e["src"] and (key := dedupe.plain_text(st)) not in seen:
                seen.add(key)
                size = max((dedupe.size(dedupe.structures(q.f)[0]) for q in dedupe.read_integrals(st)), default=0)
                if size >= dedupe.BLOCK_SIZE:       # no one-line drills
                    pool.append((size, {"src": e["src"], "title": e.get("title") or e["src"], "statement": st, "answer": e.get("answer")}))
        rng.shuffle(pool)
        pairs, used = [], set()
        for k, (size, x) in enumerate(pool):        # both of a pair are about equally big, so size does not decide it
            mate = next((j for j in range(k + 1, len(pool)) if j not in used and abs(pool[j][0] - size) <= 1), None)
            if k in used or mate is None:
                continue
            used |= {k, mate}
            pairs.append({"A": x, "B": pool[mate][1], "pick": None})
            if len(pairs) == TASTE_EXAMPLES + 10:
                break
        TASTE.parent.mkdir(parents=True, exist_ok=True)
        ibee.save(TASTE, {"made": dt.date.today().isoformat(), "pairs": pairs, **({"likes": t["likes"]} if t and t.get("likes") else {})})
        for k, p in enumerate(pairs, 1):
            print(f"{k}. A: {p['A']['statement']}\n   B: {p['B']['statement']}")
        return
    if not t:
        sys.exit("no pairs yet: `ibee taste make`")
    if args.action == "record":
        picks = (args.picks or "").upper().replace(",", " ").split()
        picks = picks if len(picks) > 1 else list("".join(picks))
        if len(picks) != len(t["pairs"]) or set(picks) - {"A", "B", "S"}:
            sys.exit(f"--picks needs {len(t['pairs'])} letters: A, B, or S for no preference")
        for p, x in zip(t["pairs"], picks):
            p["pick"] = "same" if x == "S" else x
        for k in ("agreed", "tested", "accepted", "judge"):
            t.pop(k, None)
        ibee.save(TASTE, t)
        print("recorded; next: `ibee taste test`")
    elif args.action == "test":
        if "agreed" in t and not args.again:
            sys.exit(f"already tested: {t['agreed']} of {t['tested']} agreed. A second try would only be fishing for a better number; "
                     "--again is for a changed judge brief")
        rest = [p for p in t["pairs"][TASTE_EXAMPLES:] if p.get("pick") in ("A", "B")]
        packet = "\n".join([*taste_lines()[1:], "", f"Now {len(rest)} new pairs. For each, say which one that person would find more creative, going "
                            "by the examples and your brief.", *[f"  {k}. A: {p['A']['statement']}\n     B: {p['B']['statement']}"
                                                                  for k, p in enumerate(rest, 1)], "", "Reply with the JSON."])

        def keep(_, got):
            picks, record = got
            if picks is None:
                sys.exit(f"the judge session was {record['outcome']}: {'; '.join(record['reasons'])}")
            by = {p["n"]: p for p in picks}
            t.update(agreed=sum(by[k]["pick"] == p["pick"] for k, p in enumerate(rest, 1)), tested=len(rest),
                     judge=[{"pick": by[k]["pick"], "why": by[k]["why"]} for k in range(1, len(rest) + 1)])
            ibee.save(TASTE, t)
            print(f"the judge agreed with the user on {t['agreed']} of {t['tested']} pairs (needed: {TASTE_NEEDED} of 10)")
        run_jobs("compare_pairs", [{"n": len(rest), "packet": packet}], args, keep)
    elif args.action == "accept":
        t["accepted"] = dt.date.today().isoformat()
        ibee.save(TASTE, t)
        print("accepted: the judge is used although it often disagreed with the user")
    else:
        print(taste_problem() or f"ready: the judge agreed on {t['agreed']} of {t['tested']} pairs")


# ---------------------------------------------------------------- judge
def judge_packet(b: dict, ideas: list[dict]) -> str:
    lines = [f"Score these {len(ideas)} ideas for integrals. They come from different inventors, in random order.", "", *spec_lines(b),
             *mix_lines(b, load_ideas(b["name"])), *taste_lines()]
    for n, i in enumerate(ideas, 1):
        lines += ["", f"{n}. {i['statement_latex']}", f"   answer: {i['answer_latex']}", "   intended path:",
                  *[f"     {s}" for s in str(i["path"]).splitlines() if s.strip()][:10], *[f"   its inventor's price: {t}" for t in price_line(i)]]
        if i.get("lineup"):
            lines += ["   closest known problems the matching engine found:",
                      *[f"     - {h.get('title') or h['src']}: {h['statement'][:220]} ({h['why'][:110]})" for h in i["lineup"][:3]]]
    lines += ["", f"Give one score row for each of the {len(ideas)} ideas, by its number. Reply with the JSON."]
    return "\n".join(lines)


def judge(job: dict, args) -> tuple[list | None, dict]:
    def turns():
        want = list(range(1, job["n"] + 1))
        out = yield job["packet"]
        if sorted(s["n"] for s in out["scores"]) != want:
            out = yield f"Give exactly one row for each of the ideas 1 to {job['n']}."
        return out["scores"] if sorted(s["n"] for s in out["scores"]) == want else None
    return sealed("judge", job["batch"], turns(), JUDGE_SCHEMA, args)


def cmd_judge(args) -> None:
    b, _ = open_batch(args.batch, "judge")
    if why := taste_problem():
        sys.exit(why)
    d = load_ideas(args.batch)
    new = with_status(d, "candidate")
    random.Random(f"{b['name']}:{len(d['rounds'])}").shuffle(new)
    size = math.ceil(len(new) / math.ceil(len(new) / JUDGE_CHUNK))
    groups = [new[k:k + size] for k in range(0, len(new), size)]
    jobs = [{"batch": b["name"], "n": len(g), "ids": [i["id"] for i in g], "packet": judge_packet(b, g)} for g in groups]

    def keep(job, got):
        scores, record = got
        d.setdefault("judged", []).append({**record, "ideas": len(job["ids"])})
        by = {i["id"]: i for i in d["ideas"]}
        for s in scores or []:
            i = by[job["ids"][s["n"] - 1]]
            i.update(status="judged", scores={k: s[k] for k in WEIGHTS}, judge={"nearest_known": s["nearest_known"], "why": s["why"]})
        if not scores:
            print(f"judge: {record['outcome'].upper()}: {'; '.join(record.get('reasons') or ['not one row per idea'])}", file=sys.stderr)
        save_ideas(d)

    run_jobs("judge", jobs, args, keep)
    fmt = b["spec"].get("format")
    for i in sorted((i for g in groups for i in g if i["status"] == "judged"), key=total, reverse=True):
        s = i["scores"]
        print(f"{i['id']}: total {total(i):2}  originality {s['originality']}  aha {s['aha']}  natural {s['naturalness']}  fit {s['fit']}  "
              f"{i['mechanism']} x {i['setting']}" + ("" if s["originality"] >= floor_for(fmt) else f"  (below the {floor_for(fmt)} that {fmt} needs)"))
    print(f"-- next: `ibee next {args.batch}`")


# ---------------------------------------------------------------- write
def write_packet(b: dict, i: dict) -> str:
    return "\n".join([
        "Write this idea up as a finished problem.", "", *spec_lines(b), "", f"Statement: {i['statement_latex']}", f"Answer: {i['answer_latex']}",
        "Intended path:", *[f"  {s}" for s in str(i["path"]).splitlines() if s.strip()], f"What makes it memorable: {i['surprise']}",
        f"Its inventor's estimate: difficulty {i['difficulty']:g}, {i['est_time_sec']} s. Check both yourself.", *[f"How it was priced: {t}" for t in price_line(i)],
        f"What the judge said: {(i.get('judge') or {}).get('why', '')}", "",
        "Closest known problems so far:", *([f"  - {h.get('title') or h['src']}: {h['statement'][:300]}" for h in i.get("lineup") or []] or ["  (none)"]),
        "", "Reply with the JSON."])


def assemble(out: dict, b: dict, sid: str, i: dict) -> tuple[dict | None, list[str]]:
    try:
        v = json.loads(out["verification_json"])
        assert isinstance(v, dict)
    except (ValueError, AssertionError):
        return None, ["verification_json is not a JSON object"]
    ids = [t.strip().strip("`") for t in out["techniques"].split(",") if t.strip()]
    s = b["spec"]
    p = {"id": "ib-9999", "created": dt.date.today().isoformat(), "status": "draft", "kind": out["kind"], "statement": out["statement"].strip(),
         "answer": out["answer"].strip(), "solution": out["solution"].strip(), "verification": {**v, "status": "unverified"},
         "meta": {"audience": s["audience"], "difficulty": out["difficulty"], "est_time_sec": out["est_time_sec"], "techniques": ids,
                  "flavor": [s["flavor"]], "format": [s["format"]], "shock_factor": out["shock_factor"], "answer_form": out["answer_form"],
                  "tags": [], "inspiration": out["inspiration"]},
         "author": b["author"], "author_session": sid, "batch": b["name"], "idea": i["id"],
         "novelty_review": {}, "final_audit": {}, "feedback": []}
    import bank
    unknown = [t for t in ids if t not in bank.technique_ids()]
    return p, [f"unknown technique id {t}" for t in unknown] + ([] if ids else ["no technique ids"])


def check_draft(p: dict) -> list[str]:
    """Run everything `ibee verify` runs before a review, on a draft that is not saved yet."""
    status, msg = verify(p)
    if "TimeoutError" in msg:
        msg = f"the answer check did not finish in {VERIFY_LIMIT} s: give a form of the block that evaluates quickly"
    p["verification"].update(status=status, message=msg, checked=dt.date.today().isoformat())
    p["verification"]["input_hash"] = ibee.input_hash(p)
    ibee.run_checks(p)
    out = ibee.machine_reasons(p)
    if status == "manual":
        out.append("verification method manual: find a numeric, symbolic or family check")
    return out


def write_one(job: dict, args) -> tuple[dict | None, dict]:
    b, i = job["b"], job["idea"]
    trouble: list[str] = []

    def turns():
        out = yield write_packet(b, i)
        for left in range(MAX_REPAIRS, -1, -1):
            p, bad = assemble(out, b, "", i)
            bad = bad + (check_draft(p) if p else [])
            soft = ibee.solution_warnings(p) if p else []
            if not bad and (not soft or not left):
                return p
            trouble[:] = bad
            if not left or any("NOVELTY BLOCK" in r for r in bad):   # a known problem is not repaired, it is dropped
                return None
            out = yield "\n".join(["The machine checks found this:", *[f"  - {r}" for r in bad + soft], "",
                                   "Fix it at the root: re-derive, never bend an answer to a number. Reply with the whole JSON again."])
    p, record = sealed("writer", b["name"], turns(), DRAFT_SCHEMA, args)
    if p:
        p["author_session"] = record["session_id"]
        p["writer"] = {k: record[k] for k in ("session_id", "model", "cost_usd_estimate", "date")}
    elif record["outcome"] == "ok":
        record |= {"outcome": "failed", "reasons": trouble}
    return p, record


def cmd_write_run(args) -> None:
    b, _ = open_batch(args.batch, "write")
    if b["spec"].get("writer") != "sealed":
        sys.exit(f"batch {args.batch} is written by hand; see `ibee next {args.batch}`")
    d = load_ideas(args.batch)
    chosen = pick(d, b["spec"], ibee.open_slots(b))
    by = {i["id"]: i for i in d["ideas"]}
    done = Counter()

    def keep(job, got):
        p, record = got
        i = by[job["idea"]["id"]]
        i["written_by"] = record
        if p is None:
            tries = i["tries"] = i.get("tries", 0) + 1
            final = record["outcome"] == "failed" or tries >= 2     # a voided or garbled session gets one more try
            i["status"] = "failed" if final else "judged"
            done["failed" if final else "to retry"] += 1
            print(f"{i['id']}: {record['outcome']}: {'; '.join(record.get('reasons') or [])[:300]}", file=sys.stderr)
        else:
            pid = ibee.reserve(b["name"])
            p["id"] = pid
            p["verification"]["input_hash"] = ibee.input_hash(p)
            ibee.save(ibee.PROBLEMS / f"{pid}.yaml", p)
            i.update(status="written", problem=pid)
            done["written"] += 1
            print(f"{i['id']}: written as {pid} (about ${record['cost_usd_estimate']:.2f})", flush=True)
        save_ideas(d)

    run_jobs("write_one", [{"b": b, "idea": i} for i in chosen], args, keep)
    print("-- " + ", ".join(f"{n} {k}" for k, n in done.items()) + f"; next: `ibee next {args.batch}`")


def add_parsers(sub) -> None:
    s = sub.add_parser("atlas", help="what real papers overuse, and rare combinations")
    s.add_argument("--limit", type=int, default=15)
    s.set_defaults(fn=cmd_atlas)
    session = argparse.ArgumentParser(add_help=False)
    session.add_argument("--effort", default="high", choices=["low", "medium", "high", "xhigh", "max"])
    session.add_argument("--timeout-min", type=float, default=30)
    session.add_argument("--jobs", type=int, default=3)
    for name, fn, text in (("ideate", cmd_ideate, "sealed inventors hand in raw ideas"), ("judge", cmd_judge, "a sealed judge scores them"),
                           ("write-run", cmd_write_run, "each chosen idea is written in its own sealed session")):
        s = sub.add_parser(name, help=text, parents=[session])
        s.add_argument("--batch", required=True)
        if name == "ideate":
            s.add_argument("--more", action="store_true", help="one more round after the limit, when the user asks for it")
            s.add_argument("--sessions", type=int, metavar="N", help="a small round: this many inventors instead of one per open slot")
        s.set_defaults(fn=fn)
    s = sub.add_parser("recheck", help="check a batch's unjudged ideas again, after the engine or the bank changed")
    s.add_argument("--batch", required=True)
    s.set_defaults(fn=cmd_recheck)
    s = sub.add_parser("taste", help="the user's picks between public integrals", parents=[session])
    s.add_argument("action", choices=["make", "record", "test", "accept", "status"])
    s.add_argument("--picks", help="one letter per pair: A, B, or S for no preference")
    s.add_argument("--seed", type=int, default=1)
    s.add_argument("--again", action="store_true")
    s.set_defaults(fn=cmd_taste)
