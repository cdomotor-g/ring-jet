import numpy as np
from scipy.optimize import brentq
rho=1000.;g=9.81;gph=3.785411784/3600*1e-3
# Rule 27D datasheet (quoted) flow m3/s vs head m
PTS={12.0:([1050,720,480],[0,3.35*.3048,6.7*.3048]),13.6:([1100,860,600],[0,3.35*.3048,6.7*.3048])}
def rule(v=12.0):
    q=np.array(PTS[v][0])*gph;h=np.array(PTS[v][1])
    def H(Q):   # piecewise linear through the three quoted points, end slopes extended
        if Q>=q[1]: return h[1]+(h[0]-h[1])/(q[0]-q[1])*(Q-q[1])
        return h[1]+(h[2]-h[1])/(q[2]-q[1])*(Q-q[1])
    return H
def power(P,eta):   # constant electrical power pump, wire-to-water eta
    return lambda Q:P*eta/(rho*g*Q)
def ejector(H,N,D,s,U=0,ad=1.0,kin=0.05,kpipe=1.0,L=0.25,f=.02,etad=.8,rec=0.5,capt=1.0):
    """D bore dia, s slit gap; ad exit/bore area; kpipe = internal loss in slot velocity heads"""
    A=np.pi/4*D**2;As=np.pi*D*s;Ap=A-As
    def pt(Q):
        Vj=Q/As
        def r(Vp):
            p=.5*rho*U*U-(1+kin)*.5*rho*Vp*Vp       # throat static (gauge)
            Vm=(Vj*As+Vp*Ap)/A
            fr=f*L/D*.5*rho*Vm**2*A
            p2=(p*A+rho*Vj**2*As+rho*Vp**2*Ap-fr)/A-rho*Vm**2
            Ve=Vm/ad
            pe=p2+etad*.5*rho*(Vm**2-Ve**2)
            return pe
        Vp=brentq(r,1e-6,Vj*3+5*U+1)
        return Vp,.5*rho*U*U-(1+kin)*.5*rho*Vp*Vp,Vj
    def bal(q):
        Q=q*N;Vp,p,Vj=pt(Q)
        need=(p+.5*rho*Vj**2*(1+kpipe))/(rho*g)-rec*U*U/2/g
        return H(q)-need
    q=brentq(bal,2e-5,8e-3);Q=q*N;Vp,p,Vj=pt(Q)
    Vm=(Vj*As+Vp*Ap)/A;Ve=Vm/ad;Qt=Vm*A
    return dict(T=rho*Qt*(Ve-U),q=q,Vj=Vj,Vp=Vp,Ve=Ve,Qt=Qt,p=p,H=H(q))
def jet(H,N,An,U=0,k=0.3,rec=0.5):
    f=lambda q:H(q)-(q*N/An)**2*(1+k)/2/g+rec*U*U/2/g
    q=brentq(f,2e-5,8e-3);V=q*N/An
    return dict(T=rho*q*N*(V-U),q=q,V=V)
def bestjet(H,N,U,k=.3):
    return max((jet(H,N,a,U,k) for a in np.linspace(2e-4,6e-3,120)),key=lambda r:r['T'])
