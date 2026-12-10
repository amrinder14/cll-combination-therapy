import numpy as np
from scipy.optimize import brentq
from core2 import Drug, run
LN2=np.log(2)
# CLL is highly primed: large constitutive BIM held by an expanded BCL-2 pool.
# B2 (BCL-2) = 2.0, B1 (MCL-1) = 1.0, S0 = 1.8  -> buffered at baseline, but barely.
BASE=dict(B1_0=1.0,B2_0=2.0,S_0=1.8,hazard_K=0.05,hazard_n=2.0)
ibr=lambda L=0.0,E=0.70: Drug("ibr",dose=1.0,t_half=8.0,lag=L,target="B1",Emax=E,EC50=0.30)
ven=lambda L=0.0,E=0.85: Drug("ven",dose=1.0,t_half=14.0,lag=L,target="B2",Emax=E,EC50=0.30)
flu=lambda L=0.0,E=1.0:  Drug("flu",dose=1.0,t_half=15.0,lag=L,target="S",Emax=E,EC50=0.35,hill=1.5)
qrc=lambda L=0.0,E=0.90: Drug("qrc",dose=1.0,t_half=43/60,k_rel=LN2/12,lag=L,target="B1",Emax=E,EC50=0.30)

# one free scale parameter, set so fludarabine monotherapy kills 25%
f=lambda h: run([flu()],hazard_max=h,**BASE)["killed"]-0.25
H=brentq(f,1e-4,2000.0,xtol=1e-5)
print(f"hazard_max calibrated to {H:.3f} on fludarabine monotherapy = 25% only\n")
KW=dict(BASE); KW["hazard_max"]=H

print(f"{'regimen':32s}{'model':>7}   {'known clinical behaviour':<42}")
for name,dr,note in [
 ("untreated",                  [],            "indolent accumulation"),
 ("ibrutinib alone",            [ibr()],       "high ORR, few complete remissions"),
 ("venetoclax alone",           [ven()],       "active single agent, CRs occur"),
 ("fludarabine alone",          [flu()],       "active, CRs uncommon  [CALIBRATED]"),
 ("ibrutinib + venetoclax",     [ibr(),ven()], "approved, deep uMRD responses"),
 ("fludarabine + venetoclax",   [flu(),ven()], "effective but not standard"),
 ("quercetin(LNP) + fludarabine",[qrc(),flu()],"this proposal"),
 ("quercetin(LNP) + venetoclax",[qrc(),ven()], "untested prediction"),
 ("quercetin(LNP) alone",       [qrc()],       "expected minimal"),
]:
    print(f"{name:32s}{run(dr,**KW)['killed']:7.3f}   {note}")

print("\nBliss independence check (expected if no interaction = 1-(1-a)(1-b)):")
for n1,d1,n2,d2 in [("ibrutinib",ibr,"venetoclax",ven),
                    ("quercetin",qrc,"fludarabine",flu),
                    ("quercetin",qrc,"venetoclax",ven)]:
    a=run([d1()],**KW)["killed"]; b=run([d2()],**KW)["killed"]
    obs=run([d1(),d2()],**KW)["killed"]; exp=1-(1-a)*(1-b)
    print(f"  {n1:10s}+{n2:12s} alone {a:.3f}/{b:.3f}  expected {exp:.3f}  observed {obs:.3f}  "
          f"excess {obs-exp:+.3f}")
