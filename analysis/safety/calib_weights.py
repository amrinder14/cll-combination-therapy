"""Inverse calibration of CTCAE grade weights against adjudicated clinical preference.
Each trial contributes a constraint: the index must favor the arm the field chose.
Burden is exposure-adjusted (per month of treatment), per the ToxT argument
(Thanarajasingam et al., Lancet Oncol 2016) that crude incidence misrepresents
chronically administered agents."""
import itertools, numpy as np

# (G1-2, G3, G4, G5) as PERCENT of patients, per arm, plus median treatment months
# CLL10 Table 4, grade-resolved, top-level categories summed (see cll10.py)
from cll10 import burden as cll10_burden, CR as CLL10_CR

# For trials reporting only any-grade and grade>=3, split as (any-g3plus, g3plus, 0, deaths)
TRIALS = {
 "ELEVATE-RR": dict(
   armA="acalabrutinib", armB="ibrutinib",
   # any-grade AE total 96%/99% approx; use grade>=3 AE and fatal AE from the paper
   A=dict(low=96.0-50.0, g3=50.0, g4=0.0, g5=6.4, months=38.0),
   B=dict(low=99.0-54.0, g3=54.0, g4=0.0, g5=9.5, months=35.0),
   effA=1.00, effB=1.00,                 # PFS HR 1.00, medians 38.4 vs 38.4 mo
   choice="acalabrutinib"),
 "ALPINE": dict(
   armA="zanubrutinib", armB="ibrutinib",
   A=dict(low=98.1-67.3, g3=67.3, g4=0.0, g5=10.2, months=28.4),
   B=dict(low=99.1-70.4, g3=70.4, g4=0.0, g5=11.1, months=24.3),
   effA=0.784, effB=0.659,               # 24-month PFS
   choice="zanubrutinib"),
 "CLL8": dict(
   armA="FCR", armB="FC",
   # Hallek et al., Lancet 2010;376:1164-74, Table 6. Safety population 404 and 396.
   # Table 6 reports grade 3 AND 4 together, so the whole of it goes in g3, which is
   # the convention the other combined-report trials above already use. Any-grade
   # totals are not published for this trial, so `low` is 0: a lower bound, applied
   # symmetrically to both arms, and grade 1-2 carries weight 1 against 5 and 20.
   # Treatment-related deaths 8/404 and 10/396. Six cycles of 28 days in both arms,
   # so the exposure adjustment cancels, as it does for CLL10.
   A=dict(low=0.0, g3=76.0, g4=0.0, g5=8/404*100,  months=5.52),
   B=dict(low=0.0, g3=63.0, g4=0.0, g5=10/396*100, months=5.52),
   effA=0.65, effB=0.45,                 # progression-free at 3 years
   choice="FCR"),
 "CLL14": dict(
   armA="venetoclax-obinutuzumab", armB="chlorambucil-obinutuzumab",
   # Fischer et al., N Engl J Med 2019;380:2225-36, Tables 2 and 3. Safety 212 and 214.
   # This is the ONLY trial in this set that reports grade 3 and grade 4 SEPARATELY,
   # so its real split is used rather than the pooled convention. Grade 5 is the
   # during-treatment figure (2.4% and 1.9%), not the after-completion one, to match
   # the treatment-emergent window the other entries use. Twelve cycles of 28 days in
   # both arms, so the exposure adjustment cancels here too.
   A=dict(low=0.0, g3=38.2, g4=40.6, g5=2.4, months=11.05),
   B=dict(low=0.0, g3=43.5, g4=33.2, g5=1.9, months=11.05),
   effA=0.882, effB=0.641,               # progression-free at 24 months
   choice="venetoclax-obinutuzumab"),
 "MURANO": dict(
   armA="venetoclax-rituximab", armB="bendamustine-rituximab",
   A=dict(low=100.0-82.0, g3=82.0, g4=0.0, g5=5.2, months=22.1),
   B=dict(low=98.4-70.2, g3=70.2, g4=0.0, g5=5.9, months=6.0),
   effA=0.624, effB=0.133,               # MRD-negative at 9 mo, peripheral blood
   choice="venetoclax-rituximab"),
}

def simple_burden(d,w,adjust):
    b = d["low"]*w["G12"] + d["g3"]*w["G3"] + d["g4"]*w["G4"] + d["g5"]*w["G5"]
    return b/d["months"] if adjust else b

def check(w, adjust):
    ok, detail = True, []
    for name,t in TRIALS.items():
        bA=simple_burden(t["A"],w,adjust); bB=simple_burden(t["B"],w,adjust)
        iA=t["effA"]/bA; iB=t["effB"]/bB
        win = t["armA"] if iA>iB else t["armB"]
        good = (win==t["choice"]); ok &= good
        detail.append((name,win,good,max(iA,iB)/min(iA,iB)))
    # CLL10, grade-resolved, 6 cycles both arms so adjustment cancels
    for st,lab,expect in (("le65","CLL10 <=65","FCR"),("gt65","CLL10 >65","BR")):
        bF,_=cll10_burden("FCR",st,w); bB2,_=cll10_burden("BR",st,w)
        iF=CLL10_CR[st]["FCR"]/bF; iB2=CLL10_CR[st]["BR"]/bB2
        win="FCR" if iF>iB2 else "BR"; good=(win==expect); ok &= good
        detail.append((lab,win,good,max(iF,iB2)/min(iF,iB2)))
    return ok, detail

NCON = len(TRIALS) + 2          # five two-arm trials plus the two CLL10 strata

print("Searching grade weights that reproduce all %d adjudicated preferences\n" % NCON)
GRID = [(g3,g4,g5) for g3,g4,g5 in
        itertools.product((2,3,4,5,6,8,10),(5,8,10,15,20,30),(20,50,100,200,500))
        if g3 < g4 < g5]
NGRID = len(GRID)

for adjust in (False, True):
    sols=[]
    for g3,g4,g5 in GRID:
        w={"G12":1.0,"G3":float(g3),"G4":float(g4),"G5":float(g5)}
        ok,_=check(w,adjust)
        if ok: sols.append((g3,g4,g5))
    tag = "exposure-adjusted (per treatment-month)" if adjust else "crude incidence"
    print("%s: %d of %d weight vectors satisfy all %d constraints"
          % (tag, len(sols), NGRID, NCON))
    if sols:
        g3s,g4s,g5s = zip(*sols)
        print(f"   G3 {min(g3s)}-{max(g3s)}   G4 {min(g4s)}-{max(g4s)}   G5 {min(g5s)}-{max(g5s)}")
        mid = sols[len(sols)//2]
        print(f"   representative: G1-2=1, G3={mid[0]}, G4={mid[1]}, G5={mid[2]}")
        w={"G12":1.0,"G3":float(mid[0]),"G4":float(mid[1]),"G5":float(mid[2])}
        _,det=check(w,adjust)
        for n,win,good,r in det:
            print(f"      {n:18s} -> {win:24s} {'OK' if good else 'MISS':4s}  margin {r:.2f}")
    print()
