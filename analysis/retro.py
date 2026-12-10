import numpy as np
from core2 import Drug, run
LN2=np.log(2)
# Doses are nominal; no refitting between arms. Only mechanism differs.
ibr = lambda L=0.0: Drug("ibr",dose=1.0,t_half=8.0,lag=L,target="B1",Emax=0.70,EC50=0.30)
ven = lambda L=0.0: Drug("ven",dose=1.0,t_half=14.0,lag=L,target="B2",Emax=0.85,EC50=0.30)
flu = lambda L=0.0: Drug("flu",dose=1.0,t_half=15.0,lag=L,target="S", Emax=1.00,EC50=0.35,hill=1.5)
qrc = lambda L=0.0: Drug("qrc",dose=1.0,t_half=43/60,k_rel=LN2/12,lag=L,target="B1",Emax=0.90,EC50=0.30)

print("RETRODICTION TEST - no parameters fitted to these outcomes")
print(f"{'regimen':34s}{'killed':>8}   known clinical behaviour")
cases=[("untreated",                 [],                 "indolent accumulation"),
       ("ibrutinib alone",           [ibr()],            "high ORR, few CRs; cytostatic"),
       ("venetoclax alone",          [ven()],            "active single agent; CRs occur"),
       ("fludarabine alone",         [flu()],            "active; CRs uncommon"),
       ("ibrutinib + venetoclax",    [ibr(),ven()],      "approved; deep uMRD responses"),
       ("fludarabine + venetoclax",  [flu(),ven()],      "not a standard regimen"),
       ("quercetin(LNP) + fludarabine",[qrc(),flu()],    "this proposal"),
       ("quercetin(LNP) + venetoclax", [qrc(),ven()],    "untested prediction")]
for name,dr,note in cases:
    r=run(dr)
    print(f"{name:34s}{r['killed']:8.3f}   {note}")

print("\nBuffer trajectories (ibrutinib + venetoclax):")
r=run([ibr(),ven()]); t=r["t"]
for x in (0,2,6,12,24,48):
    i=np.argmin(abs(t-x))
    print(f"   t={x:3d} h  B1(MCL-1)={r['B1'][i]:.3f}  B2(BCL-2)={r['B2'][i]:.3f}  S={r['S'][i]:.3f}")
