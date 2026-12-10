"""The fallback dose for an agent whose ceiling is below its target kill is a
CONVENTION, not a measurement. final.py uses 1.0 (nominal unit dose). eff_scan.py
was written with 400.0 (saturating). Every pure-B1 agent hits this branch, so the
choice moves every quercetin and every BTK number in the paper. Compare them."""
import os as _os
# Paths are relative to this analysis tree rather than to the machine the
# work was done on. _AROOT is the tree's root; _J joins a path beneath it.
_AROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
def _J(*p): return _os.path.join(_AROOT, *p)
import sys, itertools, numpy as np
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

def doses(fallback):
    D={}
    for n in AGENTS:
        c=mono(n,400.0); tk=AGENTS[n].get("target_kill",0.25)
        D[n]=brentq(lambda d: mono(n,d)-tk,1e-4,400.0,xtol=1e-7) if c>=tk else fallback
    return D
def best(group,D):
    b=None
    for order in itertools.permutations(group):
        for lag in np.arange(0,24.1,1.0):
            ds=[mk(order[0],D[order[0]],0.0)]+[mk(order[i],D[order[i]],lag) for i in range(1,len(order))]
            k=run(ds,**KW)["killed"]
            if b is None or k>b[0]: b=(k,order,lag)
    return b
probe=[("quercetin","fludarabine"),("quercetin","venetoclax"),("venetoclax","fludarabine"),
       ("venetoclax","ibrutinib"),("fludarabine","ibrutinib"),("venetoclax","quercetin-LNP")]
D1,D4=doses(1.0),doses(400.0)
print("%-32s %18s %18s"%("pair","fallback dose 1.0","fallback dose 400"))
for p in probe:
    k1,o1,l1=best(p,D1); k4,o4,l4=best(p,D4)
    print("%-32s  %7.4f %s%2.0fh   %7.4f %s%2.0fh"%(" + ".join(p),
        k1," -> ".join(AGENTS[x]["short"] for x in o1),l1,
        k4," -> ".join(AGENTS[x]["short"] for x in o4),l4))
print("\nPaper 2 reports quercetin+fludarabine = 0.272 and venetoclax+fludarabine = 0.522")
