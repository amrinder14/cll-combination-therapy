# -*- coding: utf-8 -*-
"""Does a fast-onset executing agent need an administered lead, as Section 9
predicts, or is the zero optimal interval a property of the model?

Section 9 explains the zero optimum for quercetin and fludarabine by noting
that fludarabine supplies its own activation delay of about twelve hours, and
then predicts that "an executing agent with fast onset would require an
administered lag". No agent in the set is fast enough to test that, so the
prediction stands untested in the paper. Here the executing agent's half-life
is swept below anything in the set, down to half an hour, and the optimal
interval is read off for each value. A prediction that cannot be made to come
true by any onset is a different thing from one the agent set cannot reach.
"""
import os as _os
# Paths are relative to this analysis tree rather than to the machine the
# work was done on. _AROOT is the tree's root; _J joins a path beneath it.
_AROOT = _os.path.dirname(_os.path.abspath(__file__))
def _J(*p): return _os.path.join(_AROOT, *p)
import numpy as np, sys
from scipy.optimize import brentq
sys.path.insert(0, _AROOT)
from core2 import Drug, run

LN2 = np.log(2)
BASE = dict(B1_0=1.0, B2_0=2.0, S_0=1.8, hazard_K=0.05, hazard_n=2.0, S_amp=1.5)
flu0 = Drug("flu", dose=1.0, t_half=15.0, target="S", Emax=1.0, EC50=0.35, hill=1.5)
H = brentq(lambda h: run([flu0], hazard_max=h, **BASE)["killed"] - 0.25, 1e-4, 5000.0,
           xtol=1e-6)
KW = dict(BASE); KW["hazard_max"] = H

LG = np.linspace(0.0, 36.0, 73)
print("primer: quercetin, free.  executor: activator-raising, free, half-life swept.")
print("%8s  %9s  %9s  %9s  %s" % ("exec t1/2", "best lag", "kill@best",
                                  "kill@0", "gain"))
for th in (0.25, 0.5, 1.0, 2.0, 3.0, 6.0, 9.0, 12.0, 15.0, 24.0):
    ks = []
    for L in LG:
        q = Drug("Q", dose=1.0, t_half=43/60, target="B1", Emax=0.90, EC50=0.30)
        x = Drug("X", dose=1.0, t_half=th, lag=L, target="S", Emax=1.0,
                 EC50=0.35, hill=1.5)
        ks.append(run([q, x], **KW)["killed"])
    ks = np.array(ks); i = int(ks.argmax())
    print("%8.2f  %9.1f  %9.4f  %9.4f  %+.4f"
          % (th, LG[i], ks[i], ks[0], ks[i] - ks[0]))


# --------------------------------------------------------------------------- #
# What would make an administered lead pay
# --------------------------------------------------------------------------- #
print()
print("Optimal interval against the two pool turnover times, executor fixed at 15 h.")
print("A lead can only pay if the primed pool is still falling when the activator")
print("pool peaks, so the comparison that matters is between the pools, not the drugs.")
print("%10s %10s %10s %10s %9s" % ("B1 t1/2", "S t1/2", "best lag", "kill@best",
                                   "kill@0"))
for tb1 in (2.0, 6.0, 12.0, 24.0, 48.0):
    for tS in (2.0, 6.0, 24.0):
        kw = dict(KW); kw["t_half_B1"] = tb1; kw["t_half_S"] = tS
        h = brentq(lambda hh: run([Drug("flu", dose=1.0, t_half=15.0, target="S",
                                        Emax=1.0, EC50=0.35, hill=1.5)],
                                  **dict(kw, hazard_max=hh))["killed"] - 0.25,
                   1e-4, 5e5, xtol=1e-6)
        kw["hazard_max"] = h
        ks = []
        for L in LG:
            q = Drug("Q", dose=1.0, t_half=43/60, target="B1", Emax=0.90, EC50=0.30)
            x = Drug("X", dose=1.0, t_half=15.0, lag=L, target="S", Emax=1.0,
                     EC50=0.35, hill=1.5)
            ks.append(run([q, x], **kw)["killed"])
        ks = np.array(ks); i = int(ks.argmax())
        print("%10.1f %10.1f %10.1f %10.4f %9.4f"
              % (tb1, tS, LG[i], ks[i], ks[0]))
