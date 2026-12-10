"""Null control. If splitting ONE agent into two half-doses separated in time
also produces a large gain and a positive Bliss excess, then the 'synergy' in the
pair table is a property of the hazard function, not of any drug interaction.

The hazard is a saturating Hill function of free activator, and killed fraction is
1 - exp(-integral of hazard). Concentrating exposure wastes hazard on the saturated
part of the curve; spreading it does not. A split dose should therefore 'synergise
with itself'."""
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
def mk(n,dose,lag=0.0,tag=None):
    a=AGENTS[n]; kw=dict(dose=dose,t_half=a["t_half"],lag=lag,target=a["target"],
        Emax=a["Emax"],EC50=a["EC50"],hill=a["hill"])
    if a.get("k_rel_t_half"): kw["k_rel"]=LN2/a["k_rel_t_half"]
    return Drug(tag or a["short"],**kw)

lags=np.arange(0,72.1,1.0)
print("SPLIT-DOSE NULL CONTROL: one agent, full dose, given as two halves L hours apart")
print("  %-14s %8s %9s %9s %7s %9s" % ("agent","whole","split@0","best split","at L h","excess"))
for n,d in (("fludarabine",1.0),("bendamustine",5.581),("venetoclax",1.444),("chlorambucil",1.365),("ibrutinib",1.0),("acalabrutinib",1.0)):
    whole=run([mk(n,d)],**KW)["killed"]
    ks=np.array([run([mk(n,d/2,0.0,"A"),mk(n,d/2,L,"B")],**KW)["killed"] for L in lags])
    half=run([mk(n,d/2)],**KW)["killed"]
    bliss=2*half-half*half
    print("  %-14s %8.3f %9.3f %9.3f %7.1f %+9.3f"
          % (n,whole,ks[0],ks.max(),lags[ks.argmax()],ks.max()-bliss))

print("\nIDENTICAL-MECHANISM CONTROL: bendamustine + chlorambucil differ only in dose")
print("  (same target, same driver half-life, same Emax/EC50/hill: any 'synergy' is artifact)")
b,c=5.581,1.365
ks=np.array([run([mk("bendamustine",b,0.0,"A"),mk("chlorambucil",c,L,"B")],**KW)["killed"] for L in lags])
fb=run([mk("bendamustine",b)],**KW)["killed"]; fc=run([mk("chlorambucil",c)],**KW)["killed"]
print("  simultaneous %.3f   best %.3f at %.0f h   Bliss %.3f   excess %+.3f"
      % (ks[0],ks.max(),lags[ks.argmax()],fb+fc-fb*fc,ks.max()-(fb+fc-fb*fc)))

print("\nIs it saturation? kill vs hazard_K (higher K = less saturated at a given activator)")
for K in (0.02,0.05,0.15,0.40):
    kw=dict(BASE); kw["hazard_K"]=K; kw["npts"]=1001
    hh=brentq(lambda h: run([Drug("f",dose=1.0,t_half=15.0,target="S",Emax=1.0,EC50=0.35,hill=1.5)],
                            hazard_max=h,**kw)["killed"]-0.25,1e-4,5e5,xtol=1e-6)
    kw["hazard_max"]=hh
    ks=np.array([run([mk("fludarabine",0.5,0.0,"A"),mk("fludarabine",0.5,L,"B")],**kw)["killed"] for L in lags])
    print("  hazard_K %.2f : split gain over simultaneous = %+.3f (best at %.0f h)"
          % (K, ks.max()-ks[0], lags[ks.argmax()]))
