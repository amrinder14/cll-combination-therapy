"""Generate the app's MSPEC from the Python model, so app and papers cannot drift.

Previously modelspec.json was maintained by hand, which is how the app came to be
three agents and one accounting convention behind the paper. This derives every
field from the same objects final.py uses.
"""
import os as _os
# Paths are relative to this analysis tree rather than to the machine the
# work was done on. _AROOT is the tree's root; _J joins a path beneath it.
_AROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
def _J(*p): return _os.path.join(_AROOT, *p)
import sys, json
sys.path.insert(0,_AROOT); sys.path.insert(0,_J("safety"))
sys.path.insert(0,_J("allcombo"))
import organ
from agents import AGENTS

F = json.load(open(_J("allcombo/final.json")))
OLD = json.load(open(_os.path.join(_AROOT, _os.pardir, "js", "modelspec.json")))
TOX = lambda n: "quercetin" if n == "quercetin-LNP" else n

spec = {}
spec["hazardMax"] = OLD["hazardMax"]          # calibration is unchanged
spec["base"]      = OLD["base"]
spec["route"]     = OLD["route"]

# agents: everything except the encapsulated form, which the app models as a route
spec["agents"] = {}
for n, a in AGENTS.items():
    if n == "quercetin-LNP": continue
    spec["agents"][n] = dict(label=a["label"], short=a["short"], target=a["target"],
                             t_half=a["t_half"], Emax=a["Emax"], EC50=a["EC50"],
                             hill=a["hill"], dose=F["dose"][n], mono=F["mono"][n])

# organ: BOTH conventions, plus the exposure each per-month vector is divided by,
# so the app can state the basis rather than leaving it implicit
def nz(v): return {s: round(x, 4) for s, x in v.items() if x > 0}
spec["organ"] = dict(
    systems=organ.SYSTEMS, lam=1.0,
    vec   ={n: nz(organ.REAL_AGENTS[n])    for n in organ.EXPOSURE},
    vecPM ={n: nz(organ.REAL_AGENTS_PM[n]) for n in organ.EXPOSURE},
    exposure={n: organ.EXPOSURE[n]["months"] for n in organ.EXPOSURE},
    exposureSrc={n: organ.EXPOSURE[n]["src"] for n in organ.EXPOSURE})

# reference: every combination the paper tabulates, both burdens, unambiguous shorts
SHORT = {n: AGENTS[n]["short"] for n in AGENTS}
ref = []
for r in F["rows"]:
    ref.append(dict(lab=" + ".join(SHORT[n] for n in r["agents"]),
                    agents=r["agents"], k=round(r["killed"], 4), n=r["n"],
                    b=round(r["burden"], 1), bpm=round(r["burden_pm"], 2),
                    share=round(r["share"], 4), sharePM=round(r["share_pm"], 4),
                    dls=r["dls"], dlsPM=r["dls_pm"],
                    seq=round(r["seq_benefit"], 4), excess=round(r["excess"], 4),
                    order=[SHORT[n] for n in r["order"]],
                    offsets=[round(o, 1) for o in r["offsets"]],
                    pinned=r["pinned"]))
# singles, which final.py does not emit as rows
for n in spec["agents"]:
    v = organ.REAL_AGENTS[n]; vm = organ.REAL_AGENTS_PM[n]
    d  = max(organ.SYSTEMS, key=lambda s: v[s]); dm = max(organ.SYSTEMS, key=lambda s: vm[s])
    ref.append(dict(lab=SHORT[n], agents=[n], k=round(F["mono"][n], 4), n=1,
                    b=round(v[d], 1), bpm=round(vm[dm], 2), share=0.0, sharePM=0.0,
                    dls=d, dlsPM=dm, seq=0.0, excess=0.0,
                    order=[SHORT[n]], offsets=[0.0], pinned=[]))
ref.sort(key=lambda r: (r["n"], -r["k"]))
spec["reference"] = ref

out = json.dumps(spec, separators=(",", ":"))
open(_os.path.join(_AROOT, _os.pardir, "js", "modelspec.json"), "w").write(out)
print("agents      %d  (%s)" % (len(spec["agents"]), ", ".join(spec["agents"])))
print("reference   %d entries: %d singles, %d pairs, %d triples"
      % (len(ref), sum(1 for r in ref if r["n"] == 1),
         sum(1 for r in ref if r["n"] == 2), sum(1 for r in ref if r["n"] == 3)))
print("conventions crude + per-month, exposures %.2f to %.1f months"
      % (min(spec["organ"]["exposure"].values()), max(spec["organ"]["exposure"].values())))
print("spec size   %.1f kB" % (len(out)/1024))
