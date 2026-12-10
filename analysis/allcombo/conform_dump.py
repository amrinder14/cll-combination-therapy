"""Dump the Python model's answers over a dense grid so the browser port can be
checked against them. Not just the reported points: every valid combination at
every interval on a coarse grid, so the whole surface is compared."""
import os as _os
# Paths are relative to this analysis tree rather than to the machine the
# work was done on. _AROOT is the tree's root; _J joins a path beneath it.
_AROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
def _J(*p): return _os.path.join(_AROOT, *p)
import sys, json, itertools
sys.path.insert(0,_AROOT); sys.path.insert(0,_J("allcombo"))
import numpy as np
from scipy.optimize import brentq
from core2 import Drug, run
from agents import AGENTS
LN2=np.log(2)
BASE=dict(B1_0=1.0,B2_0=2.0,S_0=1.8,hazard_K=0.05,hazard_n=2.0,S_amp=1.5)
_f=Drug("f",dose=1.0,t_half=15.0,target="S",Emax=1.0,EC50=0.35,hill=1.5)
H=brentq(lambda h: run([_f],hazard_max=h,**BASE)["killed"]-0.25,1e-4,5000.0,xtol=1e-6)
KW=dict(BASE); KW["hazard_max"]=H; KW["npts"]=1001

def mk(n,dose,lag=0.0,tag=None):
    a=AGENTS[n]; kw=dict(dose=dose,t_half=a["t_half"],lag=lag,target=a["target"],
        Emax=a["Emax"],EC50=a["EC50"],hill=a["hill"])
    if a.get("k_rel_t_half"): kw["k_rel"]=LN2/a["k_rel_t_half"]
    return Drug(tag or a["short"],**kw)
mono=lambda n,d: run([mk(n,d)],**KW)["killed"]
DOSE={}
for n in AGENTS:
    tk=AGENTS[n].get("target_kill",0.25); hi=mono(n,400.0)
    DOSE[n]=brentq(lambda d: mono(n,d)-tk,1e-4,400.0,xtol=1e-7) if hi>=tk else 1.0

cases=[]
names=list(AGENTS)
for n in names:                                   # monotherapy
    cases.append(dict(agents=[n],lags=[0.0],killed=mono(n,DOSE[n])))
for size in (2,3):
    for grp in itertools.combinations(names,size):
        if len({AGENTS[n]["target"] for n in grp})<size: continue
        grid=[0.0,4.0,12.0,24.0] if size==2 else [0.0,8.0]
        for offs in itertools.product(*[grid]*(size-1)):
            lags=[0.0]+list(np.cumsum(offs))
            ds=[mk(n,DOSE[n],float(L),"d%d"%i) for i,(n,L) in enumerate(zip(grp,lags))]
            cases.append(dict(agents=list(grp),lags=[float(x) for x in lags],
                              killed=float(run(ds,**KW)["killed"])))
spec=dict(hazard_max=float(H), dose=DOSE, base=BASE,
          agents={n:{k:v for k,v in a.items() if k in
                     ("t_half","k_rel_t_half","target","Emax","EC50","hill","short")}
                  for n,a in AGENTS.items()},
          cases=cases)
json.dump(spec, open(_J("allcombo/conform.json"),"w"))
print("dumped %d cases; hazard_max=%.6f" % (len(cases), H))
print("doses:", {k:round(v,4) for k,v in DOSE.items()})
