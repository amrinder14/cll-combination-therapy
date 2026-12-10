"""Is the venetoclax/BTK sequence optimum real, or is the surface flat?
The model picks venetoclax first. The clinic gives a BTK lead-in, and Deng et al.
found BTK PRE-treatment enhances venetoclax killing. Before calling that a
discrepancy, measure the depth of the optimum."""
import os as _os
# Paths are relative to this analysis tree rather than to the machine the
# work was done on. _AROOT is the tree's root; _J joins a path beneath it.
_AROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
def _J(*p): return _os.path.join(_AROOT, *p)
import sys, numpy as np
sys.path.insert(0,_AROOT); sys.path.insert(0,_J("allcombo"))
from scipy.optimize import brentq
from core2 import Drug, run
from agents import AGENTS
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
D={}
for n in AGENTS:
    c=mono(n,400.0); tk=AGENTS[n].get("target_kill",0.25)
    D[n]=brentq(lambda d: mono(n,d)-tk,1e-4,400.0,xtol=1e-7) if c>=tk else 1.0

for pair in [("venetoclax","ibrutinib"),("venetoclax","quercetin"),("venetoclax","fludarabine")]:
    A,B=pair
    print("\n=== %s / %s ==="%(A,B))
    print("%5s %12s %12s"%("lag/h","A first","B first"))
    best=(-1,); vals=[]
    for lag in np.arange(0,24.1,3.0):
        kA=run([mk(A,D[A],0.0),mk(B,D[B],lag)],**KW)["killed"]
        kB=run([mk(B,D[B],0.0),mk(A,D[A],lag)],**KW)["killed"]
        vals += [kA,kB]
        print("%5.0f %12.4f %12.4f"%(lag,kA,kB))
        for k,lab in ((kA,"%s->%s"%(A,B)),(kB,"%s->%s"%(B,A))):
            if k>best[0]: best=(k,lab,lag)
    lo,hi=min(vals),max(vals)
    print("best %.4f at %s lag %.0f h | range over whole grid %.4f to %.4f, spread %.4f (%.1f%% of best)"
          %(best[0],best[1],best[2],lo,hi,hi-lo,100*(hi-lo)/hi))
