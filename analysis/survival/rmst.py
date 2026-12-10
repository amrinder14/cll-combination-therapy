"""Restricted mean survival time for the CLL10 strata, by direct integration of
the step functions recovered from the vector figure.

WHY THIS AND NOT THE MEDIAN. CLL10 is the only constraint that identifies the
grade weights, and its efficacy measure is currently the complete-response rate.
That choice was forced: median progression-free survival is NOT REACHED in the
FCR over-65 arm, so a median cannot be used. RMST is defined whether or not the
curve crosses 50%, so it lets the binding constraint rest on survival instead of
on response rate.
"""
from extract_km import curves
ARM = {(1.0,0.69,0.0,0.09):"FCR <=65", (0.59,0.0,1.0,0.07):"FCR >65",
       (0.37,1.0,0.0,0.26):"BR <=65",  (0.0,1.0,0.63,0.29):"BR >65"}
RISK = {"FCR <=65":[196,173,129,56,16,0], "FCR >65":[86,74,56,27,6,0],
        "BR <=65":[171,153,104,39,9,0],   "BR >65":[108,91,65,27,11,0]}
PUB_MEDIAN = {"FCR <=65":53.6, "BR <=65":38.5, "FCR >65":None, "BR >65":48.5}

def rmst(pts, tau):
    """area under the step function to tau; S is a percentage"""
    pts=[(max(t,0.0), s) for t,s in pts if t<=tau]
    if not pts: return 0.0
    if pts[0][0]>0: pts=[(0.0,100.0)]+pts
    a=0.0
    for i in range(len(pts)-1):
        a += pts[i][1]/100.0 * (pts[i+1][0]-pts[i][0])
    a += pts[-1][1]/100.0 * (tau-pts[-1][0])
    return a

steps,_=curves("B")
named={ARM[c]:p for c,p in steps.items() if c in ARM}
print("Curves recovered exactly from the vector figure; medians cross-checked:")
for k in ("FCR <=65","BR <=65","FCR >65","BR >65"):
    pts=named[k]; m=next((t for t,s in pts if s<=50.0), None)
    pm=PUB_MEDIAN[k]
    print("   %-9s extracted %-12s published %-12s"%(k,
        ("%.1f mo"%m) if m else "not reached",
        ("%.1f mo"%pm) if pm else "not reached"))
print()
for tau in (48.0, 57.0, 60.0):
    print("RMST to %.0f months (months of progression-free time per patient)"%tau)
    for strat,(a,b) in (("<=65",("FCR <=65","BR <=65")), (">65",("FCR >65","BR >65"))):
        ra, rb = rmst(named[a],tau), rmst(named[b],tau)
        print("   %-5s  FCR %5.2f   BR %5.2f   ratio FCR/BR %.4f"%(strat,ra,rb,ra/rb))
    print()
