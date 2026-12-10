# -*- coding: utf-8 -*-
"""The weight calibration run twice over: once on the efficacy measures the
trials themselves report, and once on restricted mean survival time recovered
from their published curves.

WHY. Six of the seven constraints are decided by a single number read off one
time point: a landmark progression-free rate at 24 or 36 months, a
complete-response rate, or in MURANO's case a minimal-residual-disease rate at
nine months. A landmark discards the shape of the curve on either side of it,
and two arms can cross a landmark in the same place while differing everywhere
else. Restricted mean survival time uses the whole curve out to a fixed
horizon, and it is defined whether or not a median is reached, which is the
property that let it be applied to CLL10 in the first place.

The earlier version of this argument applied the substitution to CLL10 alone,
on the ground that CLL10 is the only binding constraint. That is true under the
adopted weight vector, but which constraint binds is itself a function of the
weights, so testing one constraint cannot settle the question for the set. This
runs the substitution on all seven.
"""
import os as _os
# Paths are relative to this analysis tree rather than to the machine the
# work was done on. _AROOT is the tree's root; _J joins a path beneath it.
_AROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
def _J(*p): return _os.path.join(_AROOT, *p)
import itertools, json, sys
sys.path.insert(0, _J("safety"))
from calib_weights import TRIALS, simple_burden, GRID, NGRID
from cll10 import burden as cll10_burden, CR as CLL10_CR

KM = json.load(open(_J("survival/km_trials.json")))

# the arm of each constraint, as named in the recovered curves
RMST_ARMS = {
 "ELEVATE-RR": ("ELEVATE-RR", "acalabrutinib", "ibrutinib"),
 "ALPINE":     ("ALPINE", "zanubrutinib", "ibrutinib"),
 "CLL8":       ("CLL8", "FCR", "FC"),
 "CLL14":      ("CLL14", "venetoclax-obinutuzumab", "chlorambucil-obinutuzumab"),
 "MURANO":     ("MURANO", "venetoclax-rituximab", "bendamustine-rituximab"),
}
CLL10_ARMS = {"le65": ("FCR <=65", "BR <=65"), "gt65": ("FCR >65", "BR >65")}


def rmst_pair(trial, a, b):
    t = KM[trial]["arms"]
    return t[a]["rmst"], t[b]["rmst"], KM[trial]["horizon"]


def efficacy(name, measure):
    """(effA, effB) for a two-arm constraint under the chosen measure."""
    if measure == "reported":
        return TRIALS[name]["effA"], TRIALS[name]["effB"]
    tr, a, b = RMST_ARMS[name]
    ra, rb, _ = rmst_pair(tr, a, b)
    return ra, rb


def check(w, adjust, measure):
    ok, detail = True, []
    for name, t in TRIALS.items():
        bA = simple_burden(t["A"], w, adjust)
        bB = simple_burden(t["B"], w, adjust)
        eA, eB = efficacy(name, measure)
        iA, iB = eA / bA, eB / bB
        win = t["armA"] if iA > iB else t["armB"]
        good = (win == t["choice"]); ok &= good
        detail.append((name, win, good, max(iA, iB) / min(iA, iB)))
    for st, lab, expect in (("le65", "CLL10 <=65", "FCR"),
                            ("gt65", "CLL10 >65", "BR")):
        bF, _ = cll10_burden("FCR", st, w)
        bB2, _ = cll10_burden("BR", st, w)
        if measure == "reported":
            eF, eB2 = CLL10_CR[st]["FCR"], CLL10_CR[st]["BR"]
        else:
            a, b = CLL10_ARMS[st]
            eF, eB2, _ = rmst_pair("CLL10", a, b)
        iF, iB2 = eF / bF, eB2 / bB2
        win = "FCR" if iF > iB2 else "BR"
        good = (win == expect); ok &= good
        detail.append((lab, win, good, max(iF, iB2) / min(iF, iB2)))
    return ok, detail


NCON = len(TRIALS) + 2
print("Recovered restricted mean survival time, per arm, over each trial's horizon")
for tr in ("CLL10", "CLL8", "CLL14", "ELEVATE-RR", "ALPINE", "GLOW", "MURANO"):
    if tr not in KM:
        print("   %-12s not recovered" % tr); continue
    H = KM[tr]["horizon"]
    arms = KM[tr]["arms"]
    print("   %-12s horizon %4.0f mo : %s" % (tr, H, "   ".join(
        "%s %.2f" % (a, d["rmst"]) for a, d in arms.items())))
print()

for measure in ("reported", "rmst"):
    for adjust in (False, True):
        sols = []
        for g3, g4, g5 in GRID:
            w = {"G12": 1.0, "G3": float(g3), "G4": float(g4), "G5": float(g5)}
            ok, _ = check(w, adjust, measure)
            if ok:
                sols.append((g3, g4, g5))
        basis = "per treatment-month" if adjust else "crude incidence"
        meas = "reported efficacy" if measure == "reported" else "RMST efficacy"
        print("%-18s %-20s : %3d of %d vectors satisfy all %d constraints"
              % (meas, basis, len(sols), NGRID, NCON))
        # which constraints are responsible for the exclusions
        fails = {}
        for g3, g4, g5 in GRID:
            w = {"G12": 1.0, "G3": float(g3), "G4": float(g4), "G5": float(g5)}
            _, det = check(w, adjust, measure)
            for n, _, good, _ in det:
                if not good:
                    fails[n] = fails.get(n, 0) + 1
        if fails:
            print("     vectors each constraint rejects: %s" % ", ".join(
                "%s %d" % (k, v) for k, v in sorted(fails.items(),
                                                    key=lambda kv: -kv[1])))
        if sols:
            rep = (5, 20, 100)
            w = {"G12": 1.0, "G3": 5.0, "G4": 20.0, "G5": 100.0}
            if rep in sols:
                _, det = check(w, adjust, measure)
                tight = sorted(det, key=lambda r: r[3])[:3]
                print("     at G3=5 G4=20 G5=100 the tightest margins are: %s" %
                      ", ".join("%s %.3f" % (n, r) for n, _, _, r in tight))
            else:
                print("     the adopted vector G3=5 G4=20 G5=100 is NOT admissible here")
        print()


# ------------------------------------------------------------------ #
# the analytic reason, and a machine-readable summary for the figures
# ------------------------------------------------------------------ #
import json as _json


def _rm(pts, tau):
    pts = [(max(t, 0.0), s) for t, s in pts if t <= tau]
    if pts[0][0] > 0:
        pts = [(0.0, 100.0)] + pts
    a = 0.0
    for i in range(len(pts) - 1):
        a += pts[i][1] / 100.0 * (pts[i + 1][0] - pts[i][0])
    return a + pts[-1][1] / 100.0 * (tau - pts[-1][0])


A = KM["CLL10"]["arms"]
TAUS = (36.0, 48.0, 57.0, 60.0)
edge = {st: {tau: _rm(A[a]["seq"], tau) / _rm(A[b]["seq"], tau) for tau in TAUS}
        for st, (a, b) in CLL10_ARMS.items()}
ratio = {}
for st in CLL10_ARMS:
    rs = []
    for g3, g4, g5 in GRID:
        w = {"G12": 1.0, "G3": float(g3), "G4": float(g4), "G5": float(g5)}
        bF, _ = cll10_burden("FCR", st, w)
        bB, _ = cll10_burden("BR", st, w)
        rs.append(bF / bB)
    ratio[st] = (min(rs), max(rs))

print("Why the <=65 stratum cannot be satisfied on survival time, at any weighting")
for st, lab in (("le65", "<=65"), ("gt65", ">65")):
    print("   CLL10 %-5s  burden ratio FCR/BR over the grid: %.4f to %.4f"
          % (lab, ratio[st][0], ratio[st][1]))
    print("   %11s RMST edge FCR/BR: %s"
          % ("", "  ".join("tau=%.0f %.4f" % (t, edge[st][t]) for t in TAUS)))
    print("   %11s reported edge (complete response): %.4f"
          % ("", CLL10_CR[st]["FCR"] / CLL10_CR[st]["BR"]))

summary = dict(
    rmst={tr: dict(horizon=KM[tr]["horizon"],
                   arms={a: d["rmst"] for a, d in KM[tr]["arms"].items()})
          for tr in KM},
    admissible={}, rejects={}, cll10_edge=edge, cll10_burden_ratio=ratio,
    cll10_reported_edge={st: CLL10_CR[st]["FCR"] / CLL10_CR[st]["BR"]
                         for st in CLL10_ARMS},
    ngrid=NGRID, ncon=NCON)
for measure in ("reported", "rmst"):
    for adjust in (False, True):
        key = "%s/%s" % (measure, "per_month" if adjust else "crude")
        sols, fails = [], {}
        for g3, g4, g5 in GRID:
            w = {"G12": 1.0, "G3": float(g3), "G4": float(g4), "G5": float(g5)}
            ok, det = check(w, adjust, measure)
            if ok:
                sols.append([g3, g4, g5])
            for n, _, good, _ in det:
                if not good:
                    fails[n] = fails.get(n, 0) + 1
        summary["admissible"][key] = sols
        summary["rejects"][key] = fails
_json.dump(summary, open(_J("safety/rmst_calib.json"), "w"), indent=1)
print("\nwrote rmst_calib.json")
