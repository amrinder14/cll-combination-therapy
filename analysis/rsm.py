"""Response surfaces for Paper 2. Same model, same calibration as routes.py."""
import os as _os
# Paths are relative to this analysis tree rather than to the machine the
# work was done on. _AROOT is the tree's root; _J joins a path beneath it.
_AROOT = _os.path.dirname(_os.path.abspath(__file__))
def _J(*p): return _os.path.join(_AROOT, *p)
import numpy as np, json
from scipy.optimize import brentq
from core2 import Drug, run
LN2 = np.log(2)
BASE = dict(B1_0=1.0, B2_0=2.0, S_0=1.8, hazard_K=0.05, hazard_n=2.0, S_amp=1.5)
flu0 = Drug("flu", dose=1.0, t_half=15.0, target="S", Emax=1.0, EC50=0.35, hill=1.5)
H = brentq(lambda h: run([flu0], hazard_max=h, **BASE)["killed"] - 0.25, 1e-4, 5000.0, xtol=1e-6)
KW = dict(BASE); KW["hazard_max"] = H
print("calibrated hazard scale %.4f" % H)

def Q(dose, th=None, lag=0.0):
    kw = dict(dose=dose, t_half=43/60, lag=lag, target="B1", Emax=0.90, EC50=0.30)
    return Drug("Q", **kw) if th is None else Drug("Q", k_rel=LN2/th, **kw)
def F(dose, th=None, lag=0.0):
    kw = dict(dose=dose, t_half=15.0, lag=lag, target="S", Emax=1.0, EC50=0.35, hill=1.5)
    return Drug("X", **kw) if th is None else Drug("X", k_rel=LN2/th, **kw)

# ---- surface 1: dose-dose, both free drug, simultaneous
qd = np.linspace(0.0, 3.0, 25)
fd = np.linspace(0.0, 1.6, 25)
Z1 = np.zeros((len(fd), len(qd)))
for i, f in enumerate(fd):
    for j, q in enumerate(qd):
        ds = [d for d in (Q(q) if q > 0 else None, F(f) if f > 0 else None) if d]
        Z1[i, j] = run(ds, **KW)["killed"] if ds else 0.0
print("dose-dose surface done, max %.3f" % Z1.max())

# ---- surface 2: design surface, release half-life against priming interval
th = np.linspace(2.0, 48.0, 22)
lg = np.linspace(0.0, 24.0, 22)
Z2 = np.zeros((len(lg), len(th)))
for i, L in enumerate(lg):
    for j, t in enumerate(th):
        Z2[i, j] = run([Q(1.0, th=t), F(1.0, th=t, lag=L)], **KW)["killed"]
k = np.unravel_index(Z2.argmax(), Z2.shape)
print("design surface done, max %.3f at release t-half %.1f h, interval %.1f h"
      % (Z2.max(), th[k[1]], lg[k[0]]))

json.dump(dict(qd=qd.tolist(), fd=fd.tolist(), Z1=Z1.tolist(),
               th=th.tolist(), lg=lg.tolist(), Z2=Z2.tolist(),
               hazard=H), open(_J("rsm.json"), "w"))
print("written")
