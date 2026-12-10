"""Why is targeting the executioner worth ~20x targeting the primer?
Hypothesis: quercetin at dose 1.0 already sits near its Emax on the B1 arm,
whose effect is additionally capped at 0.99 inside the turnover term, while
fludarabine's effect compounds through S into a Hill-2 hazard. If that is the
reason, raising quercetin's EC50 (moving it off saturation) should restore a
gain from targeting the primer."""
import os as _os
# Paths are relative to this analysis tree rather than to the machine the
# work was done on. _AROOT is the tree's root; _J joins a path beneath it.
_AROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
def _J(*p): return _os.path.join(_AROOT, *p)
import sys, numpy as np
sys.path.insert(0,_AROOT)
import scan
from core2 import Drug, run

def gain(which, ec50_q, r=4.0, blockade=False):
    scan.QK["EC50"] = ec50_q
    lags = np.arange(0,24.1,1.0)
    def best(qr,xr): return max(scan.arm(qr,xr,L,r,blockade) for L in lags)
    base = best("free","free")
    if which=="Q": return base, best("tg","free")
    else:          return base, best("free","tg")

print("  r = 4, delivery advantage only, no ROR1 blockade")
print("  %-10s %-8s %-18s %-18s" % ("Q EC50","free/free","target Q only","target FP only"))
for ec in (0.30, 0.60, 1.00, 1.60, 2.40):
    b, gq = gain("Q", ec)
    _, gx = gain("FP", ec)
    print("  %-10.2f %-8.3f %-18s %-18s" % (
        ec, b, "%.3f  (%+.3f)" % (gq, gq-b), "%.3f  (%+.3f)" % (gx, gx-b)))
scan.QK["EC50"] = 0.30
