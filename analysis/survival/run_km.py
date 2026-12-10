# -*- coding: utf-8 -*-
"""Recover every calibration trial's survival curves and refuse the ones that
do not pass. An arm is written only if `kmlib.audit` returns no failures, so a
fragment can no longer reach the paper by looking finished in a cache file."""
import os as _os
# Paths are relative to this analysis tree rather than to the machine the
# work was done on. _AROOT is the tree's root; _J joins a path beneath it.
_AROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
def _J(*p): return _os.path.join(_AROOT, *p)
import sys; sys.path.insert(0, _J("survival"))
import json, kmlib, trials

res, bad = {}, []
for name, sp in trials.SPECS.items():
    print("=" * 78); print(name)
    try:
        s, rep = kmlib.panel_any(sp["pdf"], sp["page"], sp["arms"],
                                 sp["data"], sp["calib"],
                                 xband=sp.get("xband", 26.0),
                                 yband=sp.get("yband", 34.0))
    except Exception as e:
        print("  EXTRACTION FAILED: %s: %s" % (type(e).__name__, e))
        bad.append((name, "*", str(e))); continue
    print("  calibration  x: n=%-3d resid=%.4f span=%s | y: n=%-3d resid=%.4f span=%s"
          % (rep["x"]["n"], rep["x"]["residual"], rep["x"]["span"],
             rep["y"]["n"], rep["y"]["residual"], rep["y"]["span"]))
    res[name] = dict(horizon=sp["horizon"], arms={})
    for arm in sp["arms"]:
        seq = s.get(arm, [])
        d = rep["arms"].get(arm, {})
        f = kmlib.audit(seq, sp["horizon"], sp["expect"][arm], d)
        m = kmlib.median(seq)
        head = ("  %-27s lines %-4d curves %-4d chain %-4d median %-12s"
                % (arm, d.get("lines", 0), d.get("curves", 0), d.get("chain", 0),
                   "not reached" if m is None else "%.1f mo" % m))
        if f:
            print(head + " REJECTED")
            for x in f:
                print("%31s- %s" % ("", x))
            bad.append((name, arm, "; ".join(f)))
            continue
        r = kmlib.rmst(seq, sp["horizon"])
        print(head + " RMST %.3f mo  OK" % r)
        exp = sp["expect"][arm]
        if exp["median"] is not None:
            print("%31spublished median %.1f mo (delta %+.2f)"
                  % ("", exp["median"], m - exp["median"]))
        if exp["at"]:
            T, v = exp["at"]
            print("%31sS(%d mo) %.2f%% against %.1f%% published (delta %+.2f)"
                  % ("", T, kmlib.at(seq, T), v, kmlib.at(seq, T) - v))
        res[name]["arms"][arm] = dict(seq=seq, median=m, rmst=r,
                                      horizon=sp["horizon"])
    if not res[name]["arms"]:
        del res[name]

json.dump(res, open(_J("survival/km_trials.json"), "w"))
print("\n" + "=" * 78)
print("wrote km_trials.json: %d trials, %d arms"
      % (len(res), sum(len(t["arms"]) for t in res.values())))
if bad:
    print("refused %d arm(s):" % len(bad))
    for n, a, why in bad:
        print("   %-12s %-27s %s" % (n, a, why[:90]))
