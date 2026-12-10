"""Second hypothesis. The primer owns ONE of two buffers; the executioner's
target has no ceiling. Quercetin can at most drive MCL-1 to syn1/(k1*3.97) =
B1_0/3.97, and BCL-2/BCL-XL (B2_0 = 2.0) is untouched, so the primer's leverage
is bounded by the share of total buffer it controls. If that is the reason,
shrinking B2_0 should transfer the value of targeting from the executioner to
the primer."""
import os as _os
# Paths are relative to this analysis tree rather than to the machine the
# work was done on. _AROOT is the tree's root; _J joins a path beneath it.
_AROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
def _J(*p): return _os.path.join(_AROOT, *p)
import sys, numpy as np
sys.path.insert(0,_AROOT)
from scipy.optimize import brentq
from core2 import Drug, run
import scan
LN2=np.log(2)
lags=np.arange(0,24.1,1.0)

print("  r = 4, delivery advantage only, no ROR1 blockade")
print("  MCL-1 share of total buffer = B1_0 / (B1_0 + B2_0)")
print("  %-7s %-7s %-9s %-16s %-16s" % ("B2_0","share","free/free","target Q only","target FP only"))
for b2 in (4.0, 2.0, 1.0, 0.5, 0.2):
    # recalibrate hazard_max so single-agent fludarabine still kills 25%
    base = dict(B1_0=1.0, B2_0=b2, S_0=1.8, hazard_K=0.05, hazard_n=2.0, S_amp=1.5)
    f0 = Drug("flu",dose=1.0,t_half=15.0,target="S",Emax=1.0,EC50=0.35,hill=1.5)
    try:
        H = brentq(lambda h: run([f0],hazard_max=h,**base)["killed"]-0.25,1e-6,5e4,xtol=1e-6)
    except ValueError:
        print("  %-7.1f  recalibration failed" % b2); continue
    scan.KW = dict(base); scan.KW["hazard_max"]=H; scan.KW["npts"]=1201
    best = lambda qr,xr: max(scan.arm(qr,xr,L,4.0,False) for L in lags)
    b, gq, gx = best("free","free"), best("tg","free"), best("free","tg")
    print("  %-7.1f %-7.2f %-9.3f %-16s %-16s" % (b2, 1.0/(1.0+b2), b,
        "%.3f (%+.3f)"%(gq,gq-b), "%.3f (%+.3f)"%(gx,gx-b)))
