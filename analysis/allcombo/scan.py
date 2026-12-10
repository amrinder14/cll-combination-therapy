import os as _os
# Paths are relative to this analysis tree rather than to the machine the
# work was done on. _AROOT is the tree's root; _J joins a path beneath it.
_AROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
def _J(*p): return _os.path.join(_AROOT, *p)
import sys, json, itertools, numpy as np
sys.path.insert(0, _AROOT); sys.path.insert(0, _J("safety"))
sys.path.insert(0, _J("allcombo"))
from scipy.optimize import brentq
from core2 import Drug, run
from agents import AGENTS, CLASS_NAME, UNTOUCHED
import organ
LN2 = np.log(2)
# Encapsulation has no measured toxicity vector of its own, so it inherits free
# quercetin's. That is the conservative choice: it gives the LNP no safety credit
# for the sparing it is designed to achieve, so any advantage it shows is real.
TOX_KEY = {n: ("quercetin" if n == "quercetin-LNP" else n) for n in AGENTS}

BASE = dict(B1_0=1.0, B2_0=2.0, S_0=1.8, hazard_K=0.05, hazard_n=2.0, S_amp=1.5)
_f = Drug("f", dose=1.0, t_half=15.0, target="S", Emax=1.0, EC50=0.35, hill=1.5)
H = brentq(lambda h: run([_f], hazard_max=h, **BASE)["killed"] - 0.25, 1e-4, 5000.0, xtol=1e-6)
KW = dict(BASE); KW["hazard_max"] = H; KW["npts"] = 1001

def mk(name, dose, lag=0.0, tag=None):
    a = AGENTS[name]
    kw = dict(dose=dose, t_half=a["t_half"], lag=lag, target=a["target"],
              Emax=a["Emax"], EC50=a["EC50"], hill=a["hill"])
    if a.get("k_rel_t_half"): kw["k_rel"] = LN2 / a["k_rel_t_half"]
    return Drug(tag or a["short"], **kw)

def mono(name, dose): return run([mk(name, dose)], **KW)["killed"]

# ---- dose convention -------------------------------------------------------
# Every agent that CAN reach 25% kill alone is dosed to exactly that, so the
# comparison is about timing and mechanism rather than potency. Agents that
# cannot reach it alone are reported at unit dose and flagged.
DOSE, CEIL = {}, {}
for n in AGENTS:
    hi = mono(n, 400.0)
    CEIL[n] = hi
    tk = AGENTS[n].get("target_kill", 0.25)
    if hi >= tk:
        DOSE[n] = brentq(lambda d: mono(n, d) - tk, 1e-4, 400.0, xtol=1e-7)
    else:
        DOSE[n] = 1.0

print("AGENT INVENTORY")
print("  %-13s %-17s %6s %9s %9s %9s" % ("agent","action","t1/2 h","dose","mono kill","ceiling"))
for n, a in AGENTS.items():
    print("  %-13s %-17s %6.2f %9.3f %9.3f %9.3f%s"
          % (n, CLASS_NAME[a["cls"]], a["t_half"], DOSE[n], mono(n, DOSE[n]), CEIL[n],
             "" if CEIL[n] >= 0.25 else "   <- cannot reach 25% alone"))

# ---- pairs, both orders ----------------------------------------------------
lags = np.arange(0, 72.1, 1.0)
def pair_best(x, y):
    """returns best kill, the order that achieved it, the interval, and kill at zero gap"""
    best = (-1, None, None)
    for first, second in ((x, y), (y, x)):
        for L in lags:
            k = run([mk(first, DOSE[first], 0.0, "A"),
                     mk(second, DOSE[second], L, "B")], **KW)["killed"]
            if k > best[0]: best = (k, (first, second), float(L))
    sim = run([mk(x, DOSE[x], 0.0, "A"), mk(y, DOSE[y], 0.0, "B")], **KW)["killed"]
    return best[0], best[1], best[2], sim

names = list(AGENTS)
rows = []
for x, y in itertools.combinations(names, 2):
    k, order, L, sim = pair_best(x, y)
    fx, fy = mono(x, DOSE[x]), mono(y, DOSE[y])
    bliss = fx + fy - fx*fy
    B, tot, dls, O = organ.combine([organ.REAL_AGENTS[TOX_KEY[x]], organ.REAL_AGENTS[TOX_KEY[y]]])
    rows.append(dict(agents=[x, y], classes=[AGENTS[x]["cls"], AGENTS[y]["cls"]],
                     killed=k, order=list(order), interval=L, simultaneous=sim,
                     bliss=bliss, excess=k - bliss,
                     burden_dls=B[dls], dls=dls, burden_total=tot,
                     pinned=sorted(UNTOUCHED[AGENTS[x]["cls"]] & UNTOUCHED[AGENTS[y]["cls"]])))

print("\nALL TEN PAIRS, best over order and interval 0-72 h")
print("  %-28s %7s %7s %8s %6s %8s %-9s %s"
      % ("combination","killed","Bliss","excess","int h","burden","pinned","order"))
for r in sorted(rows, key=lambda r: -r["killed"]):
    print("  %-28s %7.3f %7.3f %+8.3f %6.1f %8.0f %-9s %s"
          % (" + ".join(r["agents"]), r["killed"], r["bliss"], r["excess"],
             r["interval"], r["burden_dls"], ",".join(r["pinned"]) or "none",
             " then ".join(r["order"])))

json.dump(dict(dose=DOSE, ceiling=CEIL, pairs=rows,
               mono={n: mono(n, DOSE[n]) for n in names}),
          open(_J("allcombo/pairs.json"), "w"), indent=1)
print("\nwritten: pairs.json")
