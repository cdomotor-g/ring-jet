# hand model of the one-pump test: Rule 1100 pump curve (13.6 V, maker), jet, mixing tube with losses. SI units.
import numpy as np
from scipy.optimize import brentq
rho=998;g=9.81;gph=3.785e-3/3600
H=np.array([0,3.35,6.7])*.3048;Qp=np.array([1100,860,600])*gph
def pump(Q):return np.interp(-Q,-Qp,H)
def run(Aj,ring,k_line=1.3,cd=.95,As=np.pi*.0257**2,Am=np.pi*.0291**2,f=.02,Lm=.104,kin=.15):
    Ah=np.pi*.0118**2
    def ps_of(Vs):return -.5*rho*(1+kin)*Vs**2
    def solve(Vs):
        ps=ps_of(Vs) if ring else 0
        def e(Q):
            v=Q/(cd*Aj);return pump(Q)-ps/rho/g-v*v/2/g-k_line*(Q/Ah)**2/2/g
        Q=brentq(e,1e-5,Qp[0]-1e-9) if e(Qp[0]-1e-9)<0 else Qp[0];return Q,Q/(cd*Aj),ps
    if not ring:
        Q,v,_=solve(0);return dict(Q=Q*1e3,v=v,T=rho*Q*v)
    Aj_=Aj;Dh=2*.0291
    def bal(Vs):
        Q,v,ps=solve(Vs);Vm=(Q+Vs*As)/Am
        return ps*Am+rho*Q*v+rho*As*Vs**2-rho*Am*Vm**2*(1+.5*f*Lm/Dh)
    Vs=brentq(bal,0,3);Q,v,ps=solve(Vs);Vm=(Q+Vs*As)/Am
    return dict(Q=Q*1e3,v=v,Vs=Vs,Vm=Vm,T=rho*Am*Vm**2)
if __name__=="__main__":
    print("nozzle",run(211e-6,0));print("ring good",run(209e-6,1));print("ring rough",run(209e-6,1,kin=.6,f=.06));
    print("nozzle low",run(211e-6,0,k_line=3,cd=.88))
