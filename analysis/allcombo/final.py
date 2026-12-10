"""Every combination the two-buffer model can VALIDLY evaluate.

Two exclusions, both forced by the model rather than chosen:

1. Same-target pairs are excluded. core2 adds EFFECTS on a shared target, and
   e(C) is concave, so e(d/2)+e(d/2) != e(d): writing one agent as two objects
   changes the answer (0.2500 vs 0.2759 at matched total dose). Two agents on one
   target therefore collect a spurious bonus, and the model cannot tell them from
   one agent at a higher dose. This rules out fludarabine+bendamustine,
   fludarabine+chlorambucil, bendamustine+chlorambucil and free+encapsulated
   quercetin. It does NOT affect different-target pairs, where independent effects
   are exactly what the model intends, so Paper 2's quercetin-fludarabine result
   stands untouched.

2. The interval is scanned over 0-24 h. Scanning to 72 h put almost every optimum
   at 33-37 h, which is roughly a third of the 96 h integration window: two dose
   pulses being spaced to fit, not a sequence effect. The split-dose control
   reproduces it with a single agent.
"""
import os as _os
# Paths are relative to this analysis tree rather than to the machine the
# work was done on. _AROOT is the tree's root; _J joins a path beneath it.
_AROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
def _J(*p): return _os.path.join(_AROOT, *p)
import sys, json, itertools, numpy as np
sys.path.insert(0,_AROOT); sys.path.insert(0,_J("safety"))
sys.path.insert(0,_J("allcombo"))
from scipy.optimize import brentq
from core2 import Drug, run
from agents import AGENTS, CLASS_NAME, UNTOUCHED
import organ
LN2=np.log(2)
TOX={n:("quercetin" if n=="quercetin-LNP" else n) for n in AGENTS}
BASE=dict(B1_0=1.0,B2_0=2.0,S_0=1.8,hazard_K=0.05,hazard_n=2.0,S_amp=1.5)
_f=Drug("f",dose=1.0,t_half=15.0,target="S",Emax=1.0,EC50=0.35,hill=1.5)
H=brentq(lambda h: run([_f],hazard_max=h,**BASE)["killed"]-0.25,1e-4,5000.0,xtol=1e-6)
KW=dict(BASE); KW["hazard_max"]=H; KW["npts"]=1001

def mk(n,dose,lag=0.0,tag=None):
    a=AGENTS[n]; kw=dict(dose=dose,t_half=a["t_half"],lag=lag,target=a["target"],
        Emax=a["Emax"],EC50=a["EC50"],hill=a["hill"])
    if a.get("k_rel_t_half"): kw["k_rel"]=LN2/a["k_rel_t_half"]
    return Drug(tag or a["short"],**kw)
mono=lambda n,d: run([mk(n,d)],**KW)["killed"]

DOSE,CEIL={},{}
for n in AGENTS:
    CEIL[n]=mono(n,400.0); tk=AGENTS[n].get("target_kill",0.25)
    DOSE[n]=brentq(lambda d: mono(n,d)-tk,1e-4,400.0,xtol=1e-7) if CEIL[n]>=tk else 1.0
MONO={n:mono(n,DOSE[n]) for n in AGENTS}
lags=np.arange(0,24.1,1.0)          # pairs: 1 h resolution
lags3=np.arange(0,24.1,4.0)         # triples: 4 h, else the grid is 22,500 solves

def evaluate(group):
    """best kill over every ordering and every interval assignment in 0-24 h"""
    best=(-1,None,None)
    for perm in itertools.permutations(group):
        grids=[(lags if len(perm)==2 else lags3)]*(len(perm)-1)
        for combo in itertools.product(*grids):
            offs=(0.0,)+tuple(np.cumsum(combo))
            if offs[-1]>24.0: continue
            ds=[mk(n,DOSE[n],o,"d%d"%i) for i,(n,o) in enumerate(zip(perm,offs))]
            k=run(ds,**KW)["killed"]
            if k>best[0]: best=(k,perm,offs)
    sim=run([mk(n,DOSE[n],0.0,"d%d"%i) for i,n in enumerate(group)],**KW)["killed"]
    return best[0],best[1],best[2],sim

def bliss(group):
    p=1.0
    for n in group: p*=(1.0-MONO[n])
    return 1.0-p

rows=[]
for size in (2,3):
    for group in itertools.combinations(AGENTS,size):
        tgts=[AGENTS[n]["target"] for n in group]
        if len(set(tgts))<len(tgts): continue          # same-target: not separable
        k,order,offs,sim=evaluate(group)
        vs =[organ.REAL_AGENTS   [TOX[n]] for n in group]
        vpm=[organ.REAL_AGENTS_PM[TOX[n]] for n in group]
        B,tot,dls,O=organ.combine(vs)
        # the same quantities per treatment-month. The weights in organ.W were
        # calibrated on this basis; the vectors above are crude incidence. Both
        # are carried so the paper can state which conclusions need neither.
        Bm,totm,dlsm,Om=organ.combine(vpm)
        Tc =sum(v[dls ] for v in vs ); Tm=sum(v[dlsm] for v in vpm)
        pin=set.intersection(*[UNTOUCHED[AGENTS[n]["cls"]] for n in group])
        bl=bliss(group)
        rows.append(dict(agents=list(group),n=size,killed=k,order=list(order),
            offsets=[float(o) for o in offs],simultaneous=sim,bliss=bl,excess=k-bl,
            seq_benefit=k-sim,burden=B[dls],dls=dls,burden_total=tot,
            share=(O[dls]/Tc if Tc else 0.0),
            burden_pm=Bm[dlsm],dls_pm=dlsm,share_pm=(Om[dlsm]/Tm if Tm else 0.0),
            pinned=sorted(pin),exact_surface=bool(pin)))

print("AGENT INVENTORY (dose-matched to equal monotherapy kill where reachable)")
print("  %-15s %-17s %7s %8s %9s" % ("agent","action","t1/2 h","dose","mono kill"))
for n,a in AGENTS.items():
    print("  %-15s %-17s %7.2f %8.3f %9.3f%s"%(n,CLASS_NAME[a["cls"]],a["t_half"],DOSE[n],
          MONO[n],"" if CEIL[n]>=a.get("target_kill",0.25) else "   (ceiling %.3f)"%CEIL[n]))

for size,title in ((2,"VALID PAIRS"),(3,"VALID TRIPLES")):
    sub=[r for r in rows if r["n"]==size]
    print("\n%s (%d), best over order and interval 0-24 h"%(title,len(sub)))
    print("  %-42s %7s %8s %8s | %8s %7s %6s | %8s %7s %6s | %s"
          %("combination","killed","excess","seq gain",
            "burden","kill/kb","share","burd/mo","kill/kb","share","pinned"))
    print("  %-42s %7s %8s %8s | %-24s | %-24s |"%("","","","","CRUDE INCIDENCE","PER TREATMENT-MONTH"))
    for r in sorted(sub,key=lambda r:-r["killed"]):
        print("  %-42s %7.3f %+8.3f %+8.3f | %8.0f %7.3f %5.1f%% | %8.1f %7.3f %5.1f%% | %s"
              %(" + ".join(r["agents"]),r["killed"],r["excess"],r["seq_benefit"],
                r["burden"],1000*r["killed"]/r["burden"],100*r["share"],
                r["burden_pm"],1000*r["killed"]/r["burden_pm"],100*r["share_pm"],
                ",".join(r["pinned"]) or "-"))

# which conclusions survive BOTH conventions
pairs=[r for r in rows if r["n"]==2]
for tag,key in (("CRUDE INCIDENCE","share"),("PER TREATMENT-MONTH","share_pm")):
    q =[r[key] for r in pairs if "quercetin" in " ".join(r["agents"])]
    o =[r[key] for r in pairs if "quercetin" not in " ".join(r["agents"])]
    print("\n%s"%tag)
    print("  overlap share: quercetin pairs %.1f%%-%.1f%%, all others %.1f%%-%.1f%%  gap %s"
          %(100*min(q),100*max(q),100*min(o),100*max(o),
            "CLEAN" if max(q)<min(o) else "OVERLAPS"))
    bk="burden" if key=="share" else "burden_pm"
    rank=sorted(pairs,key=lambda r:-r["killed"]/r[bk])
    qi=[i for i,r in enumerate(rank) if "quercetin" in " ".join(r["agents"])][0]
    print("  best quercetin pair by kill per unit burden: rank %d of %d (%s)"
          %(qi+1,len(rank)," + ".join(rank[qi]["agents"])))
    print("  leader: %s"%" + ".join(rank[0]["agents"]))

json.dump(dict(dose=DOSE,ceiling=CEIL,mono=MONO,rows=rows,
               exposure={n:organ.EXPOSURE[n]["months"] for n in organ.EXPOSURE}),
          open(_J("allcombo/final.json"),"w"),indent=1)
print("\nwritten: final.json")
