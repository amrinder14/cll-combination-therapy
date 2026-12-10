# -*- coding: utf-8 -*-
"""The design surface, computed for one pair from each of the three class
pairings rather than for quercetin and fludarabine alone.

WHY. Section 9's schedule result is that encapsulated quercetin given ahead of
fludarabine beats simultaneous administration, and that there is an interior
optimum in release half-life and priming interval. Drawn for one pair, that is
a statement about quercetin and fludarabine. The model now spans nine agents in
three classes, and every valid pair spans two of them, so the question the
single surface cannot answer is whether the optimum belongs to this pair or to
the class pairing it represents. Pairs are therefore taken one from each
pairing and put on the same axes.

The interval is signed. Positive means the first-named agent leads, negative
that the second does, so the surface shows the preferred ORDER as well as the
preferred gap, and a pairing with no order preference shows as a ridge through
zero rather than as a peak on one side.
"""
import os as _os
# Paths are relative to this analysis tree rather than to the machine the
# work was done on. _AROOT is the tree's root; _J joins a path beneath it.
_AROOT = _os.path.dirname(_os.path.abspath(__file__))
def _J(*p): return _os.path.join(_AROOT, *p)
import json
import numpy as np
from scipy.optimize import brentq
import sys
sys.path.insert(0, _AROOT)
sys.path.insert(0, _J("allcombo"))
from core2 import Drug, run
from agents import AGENTS

LN2 = np.log(2)
BASE = dict(B1_0=1.0, B2_0=2.0, S_0=1.8, hazard_K=0.05, hazard_n=2.0, S_amp=1.5)
flu0 = Drug("flu", dose=1.0, t_half=15.0, target="S", Emax=1.0, EC50=0.35, hill=1.5)
H = brentq(lambda h: run([flu0], hazard_max=h, **BASE)["killed"] - 0.25, 1e-4, 5000.0,
           xtol=1e-6)
KW = dict(BASE); KW["hazard_max"] = H
print("calibrated hazard scale %.4f" % H)


def drug(name, th, lag):
    a = AGENTS[name]
    return Drug(name, dose=1.0, t_half=a["t_half"], k_rel=LN2 / th, lag=max(lag, 0.0),
                target=a["target"], Emax=a["Emax"], EC50=a["EC50"], hill=a["hill"])


PAIRS = [
 ("quercetin", "fludarabine", "P1 + A"),
 ("ibrutinib", "venetoclax",  "P1 + P2"),
 ("venetoclax", "bendamustine", "P2 + A"),
]
TH = np.linspace(2.0, 48.0, 24)
LG = np.linspace(-24.0, 24.0, 25)

out = {}
for a, b, cls in PAIRS:
    Z = np.zeros((len(LG), len(TH)))
    for i, L in enumerate(LG):
        for j, t in enumerate(TH):
            # positive L: a leads by L hours. negative: b leads by |L|.
            da = drug(a, t, 0.0 if L >= 0 else -L)
            db = drug(b, t, L if L >= 0 else 0.0)
            Z[i, j] = run([da, db], **KW)["killed"]
    k = np.unravel_index(Z.argmax(), Z.shape)
    zero = Z[np.argmin(np.abs(LG))]
    out["%s|%s" % (a, b)] = dict(cls=cls, th=TH.tolist(), lg=LG.tolist(),
                                 Z=Z.tolist(),
                                 best=dict(kill=float(Z.max()),
                                           t_half=float(TH[k[1]]),
                                           lag=float(LG[k[0]])),
                                 simultaneous=float(zero.max()))
    print("%-26s %-8s max %.4f at release t-half %4.1f h, interval %+5.1f h "
          "| best simultaneous %.4f  (gain %+.4f)"
          % ("%s + %s" % (a, b), cls, Z.max(), TH[k[1]], LG[k[0]],
             zero.max(), Z.max() - zero.max()))

json.dump(dict(pairs=out, hazard=H), open(_J("rsm_pairs.json"), "w"))
print("written rsm_pairs.json")
