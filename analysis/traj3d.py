"""Data for the 3D state-space figure: free activator over (MCL-1, total activator),
with B2 fixed at the 2.000 it holds throughout, so the surface is exact."""
import os as _os
# Paths are relative to this analysis tree rather than to the machine the
# work was done on. _AROOT is the tree's root; _J joins a path beneath it.
_AROOT = _os.path.dirname(_os.path.abspath(__file__))
def _J(*p): return _os.path.join(_AROOT, *p)
import numpy as np, json
from scipy.optimize import brentq
from core2 import Drug, run, free_activator
LN2 = np.log(2)
BASE = dict(B1_0=1.0, B2_0=2.0, S_0=1.8, hazard_K=0.05, hazard_n=2.0, S_amp=1.5)
flu0 = Drug("flu", dose=1.0, t_half=15.0, target="S", Emax=1.0, EC50=0.35, hill=1.5)
H = brentq(lambda h: run([flu0], hazard_max=h, **BASE)["killed"] - 0.25, 1e-4, 5000.0, xtol=1e-6)
KW = dict(BASE); KW["hazard_max"] = H
KD, B2 = 0.002, 2.0

def Q(th=None):
    kw = dict(dose=1.0, t_half=43/60, lag=0, target="B1", Emax=0.90, EC50=0.30)
    return Drug("Q", **kw) if th is None else Drug("Q", k_rel=LN2/th, **kw)
F = Drug("X", dose=1.0, t_half=15.0, lag=0, target="S", Emax=1.0, EC50=0.35, hill=1.5)

# domain restricted to the region the trajectories actually visit, so the
# surface is not dominated by a corner nothing reaches
b1 = np.linspace(0.42, 1.12, 110)
sv = np.linspace(1.75, 3.50, 110)
Z = np.array([[free_activator(s, a, B2, KD, KD) for a in b1] for s in sv])

arms = {}
for key, ds in (("flu", [F]), ("free", [Q(), F]), ("lnp", [Q(9.0), F])):
    o = run(ds, **KW)
    t, B1t, St = o["t"], o["B1"], o["S"]
    sf = np.array([free_activator(S_, a, B2, KD, KD) for a, S_ in zip(B1t, St)])
    m = t <= 60
    arms[key] = dict(t=t[m].tolist(), B1=B1t[m].tolist(), S=St[m].tolist(),
                     sf=sf[m].tolist(), killed=float(o["killed"]),
                     minB1=float(B1t.min()), tmin=float(t[int(np.argmin(B1t))]))
json.dump(dict(b1=b1.tolist(), s=sv.tolist(), Z=Z.tolist(), arms=arms, B2=B2),
          open(_J("traj3d.json"), "w"))
for k, v in arms.items():
    print("%-6s killed %.3f  min MCL-1 %.3f at %.2f h  peak free activator %.3f"
          % (k, v["killed"], v["minB1"], v["tmin"], max(v["sf"])))
print("surface range %.4f to %.4f" % (Z.min(), Z.max()))
