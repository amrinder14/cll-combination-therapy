import numpy as np
from scipy.optimize import brentq
from core2 import Drug, run
LN2=np.log(2)
BASE=dict(B1_0=1.0,B2_0=2.0,S_0=1.8,hazard_K=0.05,hazard_n=2.0,S_amp=1.5)
flu0=Drug("flu",dose=1.0,t_half=15.0,target="S",Emax=1.0,EC50=0.35,hill=1.5)
H=brentq(lambda h: run([flu0],hazard_max=h,**BASE)["killed"]-0.25,1e-4,5000.0,xtol=1e-6)
KW=dict(BASE); KW["hazard_max"]=H

def primer(route,L=0.0,th=12.0):
    kw=dict(dose=1.0,t_half=43/60,lag=L,target="B1",Emax=0.90,EC50=0.30)
    return Drug("Q",**kw) if route=="infusion" else Drug("Q",k_rel=LN2/th,**kw)
def execu(route,L=0.0,th=12.0,kind="flu"):
    if kind=="flu": kw=dict(dose=1.0,t_half=15.0,lag=L,target="S",Emax=1.0,EC50=0.35,hill=1.5)
    else:           kw=dict(dose=1.0,t_half=14.0,lag=L,target="B2",Emax=0.85,EC50=0.30)
    return Drug("X",**kw) if route=="infusion" else Drug("X",k_rel=LN2/th,**kw)

lags=np.arange(0,24.5,0.5)
print("Q3  ROUTE COMBINATIONS  (best over priming interval 0-24 h)")
for kind,lab in (("flu","second agent = fludarabine"),("ven","second agent = venetoclax")):
    print(f"\n  {lab}")
    print(f"  {'primer':>10} {'executioner':>12} {'killed':>8} {'best lag':>9}")
    for pr in ("infusion","LNP"):
        for ex in ("infusion","LNP"):
            k=np.array([run([primer(pr),execu(ex,L,kind=kind)],**KW)["killed"] for L in lags])
            print(f"  {pr:>10} {ex:>12} {k.max():8.3f} {lags[k.argmax()]:8.1f} h")
