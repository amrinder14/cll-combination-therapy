import numpy as np
from scipy.optimize import brentq
from core2 import Drug, run
LN2=np.log(2)
BASE=dict(B1_0=1.0,B2_0=2.0,S_0=1.8,hazard_K=0.05,hazard_n=2.0,S_amp=1.5)
ibr=lambda L=0.0: Drug("ibr",dose=1.0,t_half=8.0,lag=L,target="B1",Emax=0.70,EC50=0.30)
ven=lambda L=0.0: Drug("ven",dose=1.0,t_half=14.0,lag=L,target="B2",Emax=0.85,EC50=0.30)
flu=lambda L=0.0: Drug("flu",dose=1.0,t_half=15.0,lag=L,target="S",Emax=1.0,EC50=0.35,hill=1.5)
qrc=lambda L=0.0: Drug("qrc",dose=1.0,t_half=43/60,k_rel=LN2/12,lag=L,target="B1",Emax=0.90,EC50=0.30)
H=brentq(lambda h: run([flu()],hazard_max=h,**BASE)["killed"]-0.25,1e-4,5000.0,xtol=1e-6)
KW=dict(BASE); KW["hazard_max"]=H
print(f"single free parameter (hazard scale) = {H:.3f}, set on fludarabine monotherapy = 0.25\n")
print(f"{'regimen':31s}{'model':>7}{'Bliss':>8}{'excess':>8}   known behaviour")
def K(d): return run(d,**KW)["killed"]
rows=[("ibrutinib",[ibr()],None,"ORR high, CR rare"),
      ("venetoclax",[ven()],None,"active alone"),
      ("fludarabine",[flu()],None,"CALIBRATION ANCHOR"),
      ("quercetin (LNP)",[qrc()],None,"expected minimal"),
      ("ibrutinib + venetoclax",[ibr(),ven()],(ibr,ven),"approved, deep uMRD"),
      ("quercetin + venetoclax",[qrc(),ven()],(qrc,ven),"Russo 2013: CI<1 vs ABT-737"),
      ("quercetin + fludarabine",[qrc(),flu()],(qrc,flu),"Russo 2010: ~2x over Q alone"),
      ("fludarabine + venetoclax",[flu(),ven()],(flu,ven),"effective, not standard")]
for name,ds,pair,note in rows:
    k=K(ds)
    if pair:
        a,b=K([pair[0]()]),K([pair[1]()]); e=1-(1-a)*(1-b)
        print(f"{name:31s}{k:7.3f}{e:8.3f}{k-e:+8.3f}   {note}")
    else:
        print(f"{name:31s}{k:7.3f}{'':8s}{'':8s}   {note}")
