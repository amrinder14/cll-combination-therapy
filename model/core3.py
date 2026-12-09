"""Two-buffer model with a choice of priming MECHANISM, forked from core2.

core2 represents MCL-1-directed priming as a concentration-driven acceleration
of MCL-1 turnover: the effect term multiplies the degradation rate, so the pool
falls with a half-life of about half an hour and priming is essentially
immediate. That is a reasonable shorthand for an agent that destabilises the
protein, and it is NOT the mechanism this project attributes to quercetin.
There the route is CK2 and PI3K inhibition, reassembly of the beta-catenin
destruction complex, clearance of nuclear beta-catenin, and only then reduced
transcription of MCL-1. Synthesis falls, degradation does not change, and the
cascade itself takes time.

The distinction is invisible at steady state and decisive for timing, which is
the question this fork exists to answer. A lead time can only pay while the
priming is still developing. Under accelerated degradation it never is. Under
suppressed transcription it is, for as long as the cascade and the protein's
own turnover take.

The two modes are matched at steady state so the comparison is about dynamics
and not about potency. Accelerated degradation settles at B1_0/(1+3e);
suppressing synthesis by q settles at B1_0(1-q); so q_target = 3e/(1+3e)
reproduces the same depth of priming by the other route.

`prime_tau` is the cascade time constant in hours, the only new parameter. At
prime_tau = 0 the suppression tracks drug concentration instantly and the pool
still relaxes at its own rate, which is the fastest transcriptional priming the
biology allows.
"""

import numpy as np
from scipy.integrate import solve_ivp
LN2=np.log(2)

def free_activator(S,B1,B2,Kd1,Kd2):
    if S<=0: return 0.0
    lo,hi=0.0,S
    for _ in range(60):
        m=0.5*(lo+hi)
        tot=m + B1*m/(Kd1+m) + B2*m/(Kd2+m)
        if tot<S: lo=m
        else:     hi=m
    return 0.5*(lo+hi)

class Drug:
    def __init__(self,name,dose=1.0,t_half=4.0,k_rel=None,lag=0.0,
                 target=None,Emax=0.0,EC50=1.0,hill=1.0):
        self.name,self.dose,self.ke=name,dose,LN2/t_half
        self.k_rel,self.lag=k_rel,lag
        self.target,self.Emax,self.EC50,self.hill=target,Emax,EC50,hill
    def eff(self,C):
        if C<=0: return 0.0
        return self.Emax*(C**self.hill)/(self.EC50**self.hill+C**self.hill)

def run(drugs,T=96.0,B1_0=1.0,B2_0=2.0,S_0=0.35,prime_mode="deg",prime_tau=0.0,
        t_half_B1=2.0,t_half_B2=12.0,t_half_S=6.0,
        Kd1=0.002,Kd2=0.002,hazard_max=5.0,hazard_K=0.05,hazard_n=2.0,npts=3001,S_amp=1.5):
    k1,k2,kS = LN2/t_half_B1, LN2/t_half_B2, LN2/t_half_S
    syn1,syn2,synS = k1*B1_0, k2*B2_0, kS*S_0
    idx={};n=0
    for d in drugs:
        idx[d.name]=n; n += 2 if d.k_rel is not None else 1
    iB1,iB2,iS,iH,iQ=n,n+1,n+2,n+3,n+4
    def rhs(t,y):
        dy=np.zeros_like(y); e={"B1":0.0,"B2":0.0,"S":0.0}
        for d in drugs:
            j=idx[d.name]
            if d.k_rel is not None:
                on=1.0 if t>=d.lag else 0.0
                dy[j]=-d.k_rel*y[j]; dy[j+1]=d.k_rel*y[j]*on-d.ke*y[j+1]; C=y[j+1]
            else:
                dy[j]=-d.ke*y[j]; C=y[j]
            if d.target: e[d.target]+=d.eff(max(C,0.0))
        B1,B2,S=max(y[iB1],0),max(y[iB2],0),max(y[iS],0)
        if prime_mode=="txn":
            eb=e["B1"]
            qt=3.0*eb/(1.0+3.0*eb) if eb>0 else 0.0
            if prime_tau>1e-9:
                q=min(max(y[iQ],0.0),0.99); dy[iQ]=(qt-y[iQ])/prime_tau
            else:
                q=min(qt,0.99); dy[iQ]=0.0
            dy[iB1]=syn1*(1.0-q)-k1*B1
        else:
            dy[iB1]=syn1-k1*B1*(1+3.0*min(e["B1"],0.99))
        dy[iB2]=syn2-k2*B2
        # BH3 mimetics act by occupancy, not turnover: effective B2 reduced instantaneously
        B2eff=B2*(1-min(e["B2"],0.99))
        dy[iS]=synS*(1+S_amp*e["S"])-kS*S
        Sf=free_activator(S,B1,B2eff,Kd1,Kd2)
        dy[iH]=hazard_max*(Sf**hazard_n)/(hazard_K**hazard_n+Sf**hazard_n)
        return dy
    y0=np.zeros(n+5)
    for d in drugs:
        j=idx[d.name]
        y0[j]=d.dose if (d.k_rel is not None or d.lag==0) else 0.0
    y0[iB1],y0[iB2],y0[iS]=B1_0,B2_0,S_0
    ts=np.linspace(0,T,npts)
    evs=sorted({d.lag for d in drugs if d.k_rel is None and d.lag>0})
    segs=[0.0]+[e for e in evs if e<T]+[T]; y=y0.copy()
    out={"t":ts,"B1":np.zeros(npts),"B2":np.zeros(npts),"S":np.zeros(npts),"H":np.zeros(npts)}
    for a,b in zip(segs[:-1],segs[1:]):
        for d in drugs:
            if d.k_rel is None and abs(d.lag-a)<1e-9 and d.lag>0: y[idx[d.name]]+=d.dose
        m=(ts>=a-1e-9)&(ts<=b+1e-9)
        te=np.clip(ts[m],a,b)
        # The state carried into the next segment must be the state at b. Taking
        # it from the last OUTPUT point instead silently drops up to one output
        # spacing of evolution at every dosing event, which biases every
        # sequenced result. Integrate to b explicitly and slice the output back.
        tf = te if (te.size and abs(te[-1]-b) < 1e-9) else np.append(te, b)
        sol=solve_ivp(rhs,(a,b),y,t_eval=tf,rtol=1e-7,atol=1e-9,method="LSODA")
        for k,i in (("B1",iB1),("B2",iB2),("S",iS),("H",iH)): out[k][m]=sol.y[i][:te.size]
        y=sol.y[:,-1].copy()
    out["killed"]=1-np.exp(-out["H"][-1])
    return out
