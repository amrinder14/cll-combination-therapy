# -*- coding: utf-8 -*-
"""The last case in which a lead could pay: slow release AND transcriptional
priming together.

A lead time pays only if priming is still deepening when the activator peaks.
Sweeping the cascade time constant alone does not produce that, because a slow
cascade fed by a drug that clears in under an hour gives priming that is both
slow and shallow. The combination that could produce it is a carrier that keeps
releasing for a day, feeding a cascade that keeps deepening the suppression.
This sweeps release half-life against interval, in transcriptional mode, and
over a range of cascade time constants.
"""
import os as _os
# Paths are relative to this analysis tree rather than to the machine the
# work was done on. _AROOT is the tree's root; _J joins a path beneath it.
_AROOT = _os.path.dirname(_os.path.abspath(__file__))
def _J(*p): return _os.path.join(_AROOT, *p)
import numpy as np, sys, json
from scipy.optimize import brentq
sys.path.insert(0, _AROOT)
from core3 import Drug, run

LN2 = np.log(2)
BASE = dict(B1_0=1.0, B2_0=2.0, S_0=1.8, hazard_K=0.05, hazard_n=2.0, S_amp=1.5)
flu0 = Drug("flu", dose=1.0, t_half=15.0, target="S", Emax=1.0, EC50=0.35, hill=1.5)
H = brentq(lambda h: run([flu0], hazard_max=h, **BASE)["killed"] - 0.25,
           1e-4, 5000.0, xtol=1e-6)
KW = dict(BASE); KW["hazard_max"] = H

TH = np.array([4.0, 9.0, 18.0, 36.0, 72.0])      # carrier release half-life
LG = np.arange(0.0, 48.01, 1.0)                  # administered lead
TAUS = [1.0, 4.0, 12.0]

print("Transcriptional priming, both agents encapsulated.")
print("%-7s %-9s %10s %11s %10s %9s"
      % ("tau(h)", "rel t(h)", "best lag", "kill@best", "kill@0", "gain"))
best_overall = (0.0, -1.0, None)
rows = []
for tau in TAUS:
    for th in TH:
        ks = []
        for L in LG:
            q = Drug("Q", dose=1.0, t_half=43/60, k_rel=LN2/th, target="B1",
                     Emax=0.90, EC50=0.30)
            f = Drug("F", dose=1.0, t_half=15.0, k_rel=LN2/th, lag=L, target="S",
                     Emax=1.0, EC50=0.35, hill=1.5)
            ks.append(run([q, f], prime_mode="txn", prime_tau=tau, **KW)["killed"])
        ks = np.array(ks); i = int(ks.argmax())
        rows.append(dict(tau=tau, th=float(th), lag=float(LG[i]),
                         best=float(ks[i]), at0=float(ks[0])))
        print("%-7.1f %-9.1f %10.1f %11.4f %10.4f %+9.4f"
              % (tau, th, LG[i], ks[i], ks[0], ks[i] - ks[0]))
        if LG[i] > best_overall[0]:
            best_overall = (LG[i], ks[i] - ks[0], (tau, th))

print()
print("largest lead anywhere in this sweep: %.1f h, worth %+.4f, at tau=%s rel=%s"
      % (best_overall[0], best_overall[1],
         best_overall[2][0] if best_overall[2] else "-",
         best_overall[2][1] if best_overall[2] else "-"))
json.dump(rows, open(_J("seq_surface.json"), "w"))
