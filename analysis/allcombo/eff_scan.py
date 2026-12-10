"""Efficacy and pinning only, nine agents. No toxicity coupling: the BTK vectors
are not yet built, and a partial vector would bias the dose-limiting system."""
import os as _os
# Paths are relative to this analysis tree rather than to the machine the
# work was done on. _AROOT is the tree's root; _J joins a path beneath it.
_AROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
def _J(*p): return _os.path.join(_AROOT, *p)
import sys, itertools, numpy as np
sys.path.insert(0,_AROOT); sys.path.insert(0,_J("allcombo"))
from scipy.optimize import brentq
from core2 import Drug, run
from agents import AGENTS, CLASS_NAME, UNTOUCHED
LN2=np.log(2)
BASE=dict(B1_0=1.0,B2_0=2.0,S_0=1.8,hazard_K=0.05,hazard_n=2.0,S_amp=1.5)
_f=Drug("f",dose=1.0,t_half=15.0,target="S",Emax=1.0,EC50=0.35,hill=1.5)
H=brentq(lambda h: run([_f],hazard_max=h,**BASE)["killed"]-0.25,1e-4,5000.0,xtol=1e-6)
KW=dict(BASE); KW["hazard_max"]=H; KW["npts"]=1001

def mk(n,dose,lag=0.0):
    a=AGENTS[n]; kw=dict(dose=dose,t_half=a["t_half"],lag=lag,target=a["target"],
        Emax=a["Emax"],EC50=a["EC50"],hill=a["hill"])
    if a.get("k_rel_t_half"): kw["k_rel"]=LN2/a["k_rel_t_half"]
    return Drug(a["short"],**kw)
mono=lambda n,d: run([mk(n,d)],**KW)["killed"]

print("%-16s %-16s %8s %8s %8s"%("agent","action","target_kill","ceiling","achieved"))
DOSE={}
for n in AGENTS:
    c=mono(n,400.0); tk=AGENTS[n].get("target_kill",0.25)
    ok = c>=tk
    DOSE[n]=brentq(lambda d: mono(n,d)-tk,1e-4,400.0,xtol=1e-7) if ok else 1.0
    print("%-16s %-16s %8.3f %8.3f %8.3f %s"%(n,CLASS_NAME[AGENTS[n]["cls"]],tk,c,
          mono(n,DOSE[n]), "" if ok else "<-- CEILING BELOW TARGET"))

lags=np.arange(0,24.1,1.0)
def evaluate(group):
    best=None
    for order in itertools.permutations(group):
        for lag in lags:
            ds=[mk(order[0],DOSE[order[0]],0.0)]+[mk(order[i],DOSE[order[i]],lag) for i in range(1,len(order))]
            k=run(ds,**KW)["killed"]
            if best is None or k>best[0]: best=(k,order,lag)
    sim=run([mk(n,DOSE[n],0.0) for n in group],**KW)["killed"]
    return best,sim

names=list(AGENTS)
pairs=[(a,b) for a,b in itertools.combinations(names,2)
       if AGENTS[a]["target"]!=AGENTS[b]["target"]]
rows=[]
for a,b in pairs:
    (k,order,lag),sim=evaluate((a,b))
    bliss=MONOa=mono(a,DOSE[a]); MONOb=mono(b,DOSE[b])
    bl=MONOa+MONOb-MONOa*MONOb
    cls={AGENTS[a]["cls"],AGENTS[b]["cls"]}
    pinned=len(cls)==2
    rows.append(dict(a=a,b=b,k=k,bl=bl,exc=k-bl,seq=k-sim,order=order,lag=lag,pin=pinned))
rows.sort(key=lambda r:-r["k"])
print("\n%-34s %7s %7s %8s %8s  %-26s %s"%("pair","killed","Bliss","excess","seq gain","best order","lag/h"))
for r in rows:
    print("%-34s %7.4f %7.4f %+8.4f %+8.4f  %-26s %4.0f"%(
        r["a"]+" + "+r["b"], r["k"], r["bl"], r["exc"], r["seq"],
        " -> ".join(AGENTS[x]["short"] for x in r["order"]), r["lag"]))
print("\nall %d pairs span exactly two pools and therefore pin: %s"%(len(rows),all(r["pin"] for r in rows)))
