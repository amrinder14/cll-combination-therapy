"""Null controls for the venetoclax-first result.

CONTROL 1 (split dose). If staggering a SINGLE agent against itself produces the
same shaped gain, the "sequence benefit" is a coverage effect of spreading dose
across the integration window, not a priming effect. This is the control that
exposed the 34 h optima as a dose-pulse artifact.

CONTROL 2 (window length). The window is 96 h and the two agents have 24 and 26 h
driver half-lives. If the optimal lag tracks the window rather than the kinetics,
the optimum is an artifact of where integration stops."""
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
import inspect, core2
LN2=np.log(2)
BASE=dict(B1_0=1.0,B2_0=2.0,S_0=1.8,hazard_K=0.05,hazard_n=2.0,S_amp=1.5)
_f=Drug("f",dose=1.0,t_half=15.0,target="S",Emax=1.0,EC50=0.35,hill=1.5)
H=brentq(lambda h: run([_f],hazard_max=h,**BASE)["killed"]-0.25,1e-4,5000.0,xtol=1e-6)
sig=inspect.signature(core2.run).parameters
print("run() window parameter(s):", [k for k in sig if "t" in k.lower() or "end" in k.lower() or "npts" in k])
KW=dict(BASE); KW["hazard_max"]=H; KW["npts"]=1001
def mk(n,dose,lag=0.0,tag=None):
    a=AGENTS[n]; kw=dict(dose=dose,t_half=a["t_half"],lag=lag,target=a["target"],
        Emax=a["Emax"],EC50=a["EC50"],hill=a["hill"])
    if a.get("k_rel_t_half"): kw["k_rel"]=LN2/a["k_rel_t_half"]
    return Drug(tag or a["short"],**kw)
mono=lambda n,d: run([mk(n,d)],**KW)["killed"]
D={}
for n in AGENTS:
    c=mono(n,400.0); tk=AGENTS[n].get("target_kill",0.25)
    D[n]=brentq(lambda d: mono(n,d)-tk,1e-4,400.0,xtol=1e-7) if c>=tk else 1.0

print("\nCONTROL 1: split a single agent into two half-doses separated by `lag`.")
print("%5s %12s %12s %12s"%("lag/h","venetoclax","fludarabine","ibrutinib"))
for lag in [0,6,12,18,21,24]:
    row=[]
    for n in ["venetoclax","fludarabine","ibrutinib"]:
        k=run([mk(n,D[n]/2,0.0,tag="a"),mk(n,D[n]/2,lag,tag="b")],**KW)["killed"]
        row.append(k)
    print("%5d %12.4f %12.4f %12.4f"%(lag,*row))

print("\nCONTROL 2: optimal lag for venetoclax -> ibrutinib as the window changes.")
for T in [48,72,96,144,192,288]:
    kw=dict(KW); kw["T"]=T
    try:
        best=max(((run([mk("venetoclax",D["venetoclax"],0.0),mk("ibrutinib",D["ibrutinib"],l)],**kw)["killed"],l)
                  for l in np.arange(0,min(T,72.1),3.0)))
        k0=run([mk("venetoclax",D["venetoclax"],0.0),mk("ibrutinib",D["ibrutinib"],0.0)],**kw)["killed"]
        print("  window %3d h -> best lag %4.0f h, killed %.4f (simultaneous %.4f, gain %+.4f)"
              %(T,best[1],best[0],k0,best[0]-k0))
    except TypeError as e:
        print("  run() has no T parameter:", e); break
