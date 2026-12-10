# -*- coding: utf-8 -*-
"""Does a lead time pay once priming is transcriptional rather than instant?

The model's zero optimal interval was obtained with priming represented as a
concentration-driven acceleration of MCL-1 turnover, which develops in under an
hour. The mechanism this project actually proposes is transcriptional and has a
build-up time. A lead can only pay while priming is still developing, so the
earlier result may be a property of the shortcut rather than of the drugs.

This sweeps the cascade time constant and reports, for each value, the
administered interval that maximises killed fraction. Both priming modes are
matched at steady state, so any difference is timing alone.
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
print("hazard scale %.4f (fludarabine monotherapy = 0.25, unaffected by priming mode)\n" % H)

LAG = np.arange(0.0, 48.01, 0.5)
TAUS = [0.0, 0.5, 1.0, 2.0, 4.0, 6.0, 8.0, 12.0, 18.0, 24.0]


def pair(route, lag, th=9.0):
    """Quercetin then fludarabine. `route` picks free drug or carrier."""
    if route == "free":
        q = Drug("Q", dose=1.0, t_half=43/60, target="B1", Emax=0.90, EC50=0.30)
        f = Drug("F", dose=1.0, t_half=15.0, lag=lag, target="S",
                 Emax=1.0, EC50=0.35, hill=1.5)
    else:
        q = Drug("Q", dose=1.0, t_half=43/60, k_rel=LN2/th, target="B1",
                 Emax=0.90, EC50=0.30)
        f = Drug("F", dose=1.0, t_half=15.0, k_rel=LN2/th, lag=lag, target="S",
                 Emax=1.0, EC50=0.35, hill=1.5)
    return [q, f]


def scan(route, mode, tau):
    ks = np.array([run(pair(route, L), prime_mode=mode, prime_tau=tau,
                       **KW)["killed"] for L in LAG])
    i = int(ks.argmax())
    return LAG[i], ks[i], ks[0]


out = {}
for route, label in (("free", "both free"), ("lnp", "both encapsulated, t½ 9 h")):
    print("=== %s ===" % label)
    print("%-10s %-10s %10s %11s %10s %9s"
          % ("priming", "tau (h)", "best lag", "kill@best", "kill@0", "gain"))
    L, k, k0 = scan(route, "deg", 0.0)
    print("%-10s %-10s %10.1f %11.4f %10.4f %+9.4f"
          % ("degrade", "n/a", L, k, k0, k - k0))
    rows = []
    for tau in TAUS:
        L, k, k0 = scan(route, "txn", tau)
        rows.append(dict(tau=tau, lag=float(L), best=float(k), at0=float(k0)))
        print("%-10s %-10.1f %10.1f %11.4f %10.4f %+9.4f"
              % ("transcribe", tau, L, k, k0, k - k0))
    out[route] = rows
    print()

json.dump(dict(hazard=H, routes=out), open(_J("seq_test.json"), "w"))
print("wrote seq_test.json")
