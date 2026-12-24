"""Does anything not yet on origin/main contain a private problem or idea? Run it before every push (the repo is public).

Run from the folder that holds problems/:  .venv/bin/python harness/dev/leakscan.py [branch]
Without a branch it checks this folder's commits and uncommitted changes; name the branch when the work is in another worktree.
It prints LEAK, the id and the field for each private statement or integrand found, and then exits with 1.
A problem copied from a public paper can show up here harmlessly.
"""
import glob
import re
import subprocess
import sys

import yaml

LOADER = getattr(yaml, "CSafeLoader", yaml.SafeLoader)
norm = lambda s: re.sub(r"\\[,;! ]|\\left|\\right|[\s{}]", "", s).replace("\\dfrac", "\\frac")  # noqa: E731
git = lambda *a: subprocess.run(["git", *a], capture_output=True, text=True, check=True).stdout  # noqa: E731


def private():
    """(id, field, text) of every problem and idea in the private folders."""
    for f in glob.glob("problems/ib-*.yaml") + glob.glob("problems_archive/ib-*.yaml"):
        p = yaml.load(open(f), Loader=LOADER)
        yield p["id"], "statement", p["statement"]
        yield p["id"], "integrand", (p.get("verification") or {}).get("integrand")
    for f in glob.glob("problems/ideas/*.yaml"):
        for i in yaml.load(open(f), Loader=LOADER).get("ideas") or []:
            yield f"{f}:{i['id']}", "statement", i.get("statement_latex")
            yield f"{f}:{i['id']}", "integrand", i.get("integrand_sympy")


branch = sys.argv[1] if len(sys.argv) > 1 else None
diff = git("log", "-p", f"origin/main..{branch or 'HEAD'}") + ("" if branch else git("diff", "HEAD"))
new = norm("\n".join(line[1:] for line in diff.splitlines() if line.startswith("+")))
seen, leaks = 0, []
for pid, field, text in private():
    core = re.sub(r"^\\int(_\S+?\^\S+?)?", "", norm(str(text or "")))
    seen += 1
    if len(core) > 14 and core in new:
        leaks.append(f"LEAK {pid} ({field})")
print("\n".join([*leaks, f"{seen} private statements and integrands checked against {len(new)} new characters"]))
sys.exit(1 if leaks else 0)
