"""Fast version of `ibee bank exam` for work on the matching engine: official papers only, no saved index needed.

Run from the repo root:  .venv/bin/python harness/dev/quick_exam.py <problems> <seed>
It prints the catch rate per disguise and every miss. Crowding by forum copies is not measured here; `bank exam` does that.
"""
import sys,random,time,warnings; sys.path.insert(0,"harness"); warnings.simplefilter("ignore")
import bank,dedupe as D
from collections import defaultdict,Counter
def main():
    n,seed=int(sys.argv[1]),int(sys.argv[2])
    E=[e for e in bank.all_entries() if e["tier"] in("bee","calibration","contest")]
    for e in E: e["text"]=D.plain_text(e["statement"])
    t=time.time(); A=D.analyze_many([(e["statement"],e.get("sympy"),e.get("var") or "x",True) for e in E]); print(len(E),"official,",round(time.time()-t),"s",sum(map(bool,A)),"read")
    for e in E:
        if e.get("answer"):
            z=bank.calib._sympy_value((e.get("sympy") or {}).get("answer",""),e.get("var"))
            if z is not None and abs(z.imag)<1e-15: e["value"]=z.real
    ix=D.Index(E,A); num={e["src"]:i for i,e in enumerate(E)}
    ch=random.Random(seed).sample(E,min(n,len(E)))
    import concurrent.futures as cf
    with cf.ProcessPoolExecutor(6) as ex: items=[(e,*it) for e,its in zip(ch,ex.map(bank._exam_one,[(e,seed) for e in ch],chunksize=4)) for it in its]
    an=D.analyze_many([(x[3],None,'x',True) for x in items]); T=Counter(); miss=defaultdict(list)
    for (e,kind,name,st),f in zip(items,an):
        i=num[e["src"]]; kv=ix.value[i] if kind!="numbers" else None
        H=D.compare(ix,st,f,[v for v in(kv,*(a["value"] for a in f)) if v and v==v])
        h=next((h for h in H if (h.src==e["src"] or h.group==ix.group[i]) and h.level!="near"),None)
        T[kind,name,bool(h)]+=1
        if not h: miss[e["src"]].append((name,st,bool(f)))
    for k,nm in dict.fromkeys((k,x) for k,x,_ in T): print(f"{nm:32}{T[k,nm,True]}/{T[k,nm,True]+T[k,nm,False]}")
    print("total missed",sum(map(len,miss.values())),"on",len(miss))
    for s,L in sorted(miss.items(),key=lambda kv:-len(kv[1])):
        i=num[s]; print(len(L),s,"size",ix.size[i],dict(Counter(ix.tag[k][0] for k in (ix.owner==i).nonzero()[0])),"val",ix.value[i],"\n   K:",E[i]["statement"].replace("\n"," ")[:150],"\n  ",[x[0] for x in L][:9],"\n   D:",L[0][1][:200],L[0][2])

if __name__=='__main__': main()
