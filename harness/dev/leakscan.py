"""Does anything not yet on origin/main contain a private problem statement? Run it before every push (the repo is public).

Run from the repo root:  .venv/bin/python harness/dev/leakscan.py
It prints LEAK and the id for each private statement found. A problem copied from a public paper can show up here harmlessly.
"""
import sys,re,subprocess,glob,yaml
norm=lambda s: re.sub(r"\\[,;! ]|\\left|\\right|[\s{}]","",s).replace("\\dfrac","\\frac")
diff="\n".join(l[1:] for l in subprocess.run(["git","log","-p","origin/main..HEAD"],capture_output=True,text=True).stdout.splitlines()+subprocess.run(["git","diff","HEAD"],capture_output=True,text=True).stdout.splitlines() if l.startswith("+"))
d=norm(diff); n=0
for f in glob.glob("problems/ib-*.yaml")+glob.glob("problems_archive/ib-*.yaml"):
    p=yaml.safe_load(open(f)); s=norm(str(p["statement"])); n+=1
    core=re.sub(r"^\\int(_\S+?\^\S+?)?","",s)
    if s in d or len(core)>14 and core in d: print("LEAK",p["id"])
print(n,"private statements checked")
