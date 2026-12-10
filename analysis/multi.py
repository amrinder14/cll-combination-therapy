import numpy as np
from scipy.optimize import brentq
from core2 import Drug, run
LN2=np.log(2)
BASE=dict(B1_0=1.0,B2_0=2.0,S_0=1.8,hazard_K=0.05,hazard_n=2.0)
flu=lambda L=0.0: Drug("flu",dose=1.0,t_half=15.0,lag=L,target="S",Emax=1.0,EC50=0.35,hill=1.5)
H=brentq(lambda h: run([flu()],hazard_max=h,**BASE)["killed"]-0.25,1e-4,2000.0,xtol=1e-5)
KW=dict(BASE); KW["hazard_max"]=H

def qrc_multi(fB1=0.90,fB2=0.0,L=0.0):
    """Quercetin modelled as hitting MCL-1 only, or MCL-1 + BCL-XL (via CK2/PI3K)."""
    ds=[Drug("q1",dose=1.0,t_half=43/60,k_rel=LN2/12,lag=L,target="B1",Emax=fB1,EC50=0.30)]
    if fB2>0:
        ds.append(Drug("q2",dose=1.0,t_half=43/60,k_rel=LN2/12,lag=L,target="B2",Emax=fB2,EC50=0.30))
    return ds

print("Quercetin + fludarabine, as quercetin's second target is added")
print(f"{'quercetin acts on':34s}{'Q alone':>9}{'combo':>8}{'Bliss exp':>11}{'excess':>9}")
a_f=run([flu()],**KW)["killed"]
for lab,fB1,fB2 in [("MCL-1 only (Emax 0.90)",0.90,0.0),
                    ("MCL-1 + 15% of BCL-2/XL pool",0.90,0.15),
                    ("MCL-1 + 30% of BCL-2/XL pool",0.90,0.30),
                    ("MCL-1 + 45% of BCL-2/XL pool",0.90,0.45)]:
    q=qrc_multi(fB1,fB2); a_q=run(q,**KW)["killed"]
    obs=run(q+[flu()],**KW)["killed"]; exp=1-(1-a_q)*(1-a_f)
    print(f"{lab:34s}{a_q:9.3f}{obs:8.3f}{exp:11.3f}{obs-exp:+9.3f}")

print("\nReported benchmark: Russo et al. 2010 found quercetin + fludarabine roughly")
print("doubled the apoptotic response over quercetin alone in primary CLL cells.")
print("\nSensitivity of the conclusion to the assumed BCL-2 : MCL-1 buffer ratio:")
print(f"{'B2/B1 ratio':>13}{'Q(MCL-1 only)+F excess':>26}")
for b2 in (0.5,1.0,1.5,2.0,3.0):
    kw=dict(KW); kw["B2_0"]=b2
    Hx=brentq(lambda h: run([flu()],**{**kw,"hazard_max":h})["killed"]-0.25,1e-5,5000.0,xtol=1e-6)
    kw["hazard_max"]=Hx
    q=qrc_multi(0.90,0.0); a_q=run(q,**kw)["killed"]; a_f=run([flu()],**kw)["killed"]
    obs=run(q+[flu()],**kw)["killed"]; exp=1-(1-a_q)*(1-a_f)
    print(f"{b2/1.0:13.1f}{obs-exp:+26.3f}")
