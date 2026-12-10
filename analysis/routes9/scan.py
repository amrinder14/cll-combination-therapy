"""Nine-cell route cross product: quercetin route x fludarabine route,
each of {free infusion, untargeted LNP, ROR1-targeted LNP}.

Targeting enters the two-buffer model in two places, and only these two:
  1. delivered intracellular exposure, as a dose multiplier r over the
     untargeted particle (receptor-mediated uptake vs passive accumulation);
  2. ROR1 blockade by the anti-ROR1 antibody on the particle surface, which
     withdraws Wnt5a-ROR1 support of MCL-1. This is a B1-lowering term that
     outlives the payload, and it is applied ONCE however many of the two
     particles are targeted, because receptor occupancy saturates.
r is swept rather than fixed: the direction is established (Mani 2015,
Leukemia, Fig 4d, targeted vs non-targeting ILP in primary CLL, P<0.01) but
the magnitude is not available as a number, so a single value would be invented.
"""
import os as _os
# Paths are relative to this analysis tree rather than to the machine the
# work was done on. _AROOT is the tree's root; _J joins a path beneath it.
_AROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
def _J(*p): return _os.path.join(_AROOT, *p)
import sys, numpy as np
sys.path.insert(0, _AROOT)
from scipy.optimize import brentq
from core2 import Drug, run
LN2 = np.log(2)

BASE = dict(B1_0=1.0, B2_0=2.0, S_0=1.8, hazard_K=0.05, hazard_n=2.0, S_amp=1.5)
flu0 = Drug("flu", dose=1.0, t_half=15.0, target="S", Emax=1.0, EC50=0.35, hill=1.5)
H = brentq(lambda h: run([flu0], hazard_max=h, **BASE)["killed"] - 0.25, 1e-4, 5000.0, xtol=1e-6)
KW = dict(BASE); KW["hazard_max"] = H; KW["npts"] = 1201

TH_REL = 9.0     # LNP release half-life, h
ESC    = 0.8     # extra onset lag, untargeted particle, passive endosomal escape
AB_TH  = 72.0    # anti-ROR1 persistence on the cell, h
AB_E   = 0.35    # ROR1-blockade contribution to MCL-1 loss

QK = dict(target="B1", Emax=0.90, EC50=0.30)
XK = dict(target="S",  Emax=1.00, EC50=0.35, hill=1.5)

def particle(name, route, r, L, kin, t_half):
    if route == "free":
        return Drug(name, dose=1.0, t_half=t_half, lag=L, **kin)
    g   = 1.0 if route == "un" else r
    lag = L + (ESC if route == "un" else 0.0)
    return Drug(name, dose=g, t_half=t_half, k_rel=LN2 / TH_REL, lag=lag, **kin)

def arm(qr, xr, L, r, blockade):
    ds = [particle("Q", qr, r, 0.0, QK, 43 / 60),
          particle("X", xr, r, L,   XK, 15.0)]
    if blockade:
        tg = [t for t, rt in ((0.0, qr), (L, xr)) if rt == "tg"]
        if tg:
            ds.append(Drug("ab", dose=1.0, t_half=AB_TH, lag=min(tg),
                           target="B1", Emax=AB_E, EC50=0.30))
    return run(ds, **KW)["killed"]

ROUTES = ("free", "un", "tg")
NAME   = {"free": "free infusion", "un": "untargeted LNP", "tg": "targeted LNP"}
lags   = np.arange(0, 24.1, 1.0)

def table(r, blockade):
    out = {}
    for qr in ROUTES:
        for xr in ROUTES:
            k = np.array([arm(qr, xr, L, r, blockade) for L in lags])
            out[(qr, xr)] = (float(k.max()), float(lags[int(k.argmax())]))
    return out

if __name__ == "__main__":
    # verification: with no targeting advantage and no escape lag, the
    # untargeted cell must reproduce routes.py's LNP/LNP result exactly
    ESC_SAVE = ESC
    globals()["ESC"] = 0.0
    chk = max(arm("un", "un", L, 1.0, False) for L in np.arange(0, 24.5, 0.5))
    globals()["ESC"] = ESC_SAVE
    print("check  LNP/LNP with r=1, no escape lag, no blockade: %.3f" % chk)
    print("       (routes.py reference for LNP primer + LNP executioner)\n")

    for blockade in (False, True):
        tag = "delivery + ROR1 blockade" if blockade else "delivery advantage only"
        print("=" * 78)
        print("%s   (r = targeted/untargeted delivered exposure)" % tag)
        print("=" * 78)
        rs = [1.0, 2.0, 3.0, 4.0, 6.0]
        tabs = {r: table(r, blockade) for r in rs}
        print("  %-16s %-16s %s" % ("quercetin", "fludarabine",
              "  ".join("r=%g" % r for r in rs)))
        for qr in ROUTES:
            for xr in ROUTES:
                row = "  %-16s %-16s " % (NAME[qr], NAME[xr])
                row += "  ".join("%5.3f" % tabs[r][(qr, xr)][0] for r in rs)
                print(row)
        print("\n  best priming interval, h")
        for qr in ROUTES:
            for xr in ROUTES:
                row = "  %-16s %-16s " % (NAME[qr], NAME[xr])
                row += "  ".join("%5.1f" % tabs[r][(qr, xr)][1] for r in rs)
                print(row)
        print()
        np.save(_J("routes9/tab_%s.npy") % ("blk" if blockade else "del"),
                np.array([[tabs[r][(qr, xr)][0] for r in rs]
                          for qr in ROUTES for xr in ROUTES]))
