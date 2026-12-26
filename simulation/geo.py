"""Axisymmetric profile (x, r in mm) of ring-jet body. flow +x."""
import numpy as np
def smooth(x0,r0,x1,r1,n=24):
    t=np.linspace(0,1,n);return np.c_[x0+(x1-x0)*t,r0+(r1-r0)*(3*t**2-2*t**3)]
def ell(xc,rc,a,b,t0,t1,n=20):
    t=np.radians(np.linspace(t0,t1,n));return np.c_[xc+a*np.cos(t),rc+b*np.sin(t)]
def profile(Rb=76.,tb=4.15,Ro=125.2,to=7.7,s=9.,Lm=120.,flare=0.,gap_in=20.,Lnose=45.,xj=205.,xb1=70.,xb2=140.,Lc=60.,lip=1.5,te=1.5,lipin=14.,stern=None,xe=None):
    """returns two closed solids' boundaries + open cavity patches.
    inner solid: nose lip -> bore wall -> slot lip. outer solid: cowl -> tail -> mixing wall"""
    Ri=Rb+tb;Rop=Ro-to
    # inner lip: bore side (Lnose,Rb) round tip to slit inner edge
    rtip=Rb+lipin; rin=rtip+4.0           # slit inner radius at throat
    a=ell(Lnose,rtip,Lnose,lipin,270,180,26)               # bore side bellmouth, end tip (0,rtip)
    b=ell(12.,rtip,12.,rin-rtip,180,90,12)                 # to slit side (12,rin)
    xf=min(xb1-8,62.);c=smooth(12.,rin,xf,Ri)                              # down to the pipe OD
    inner_front=np.vstack([a,b[1:],c[1:],[[xb1,Ri]]])       # ends at suction patch
    rs=Rb+lip                                              # slot inner radius at exit
    d=smooth(xj-Lc,Ri,xj,rs)
    inner_rear=np.vstack([[[xb2,Ri]],d,[[xj,Rb]],[[Lnose,Rb]]])  # from pressure patch to lip, bore wall back
    rout=rin+gap_in
    e=smooth(14.,rout,xf,Rop)
    xt=2.;rct=rout+5.                                       # cowl tip radius
    f=ell(14.,rct,14.-xt,rct-rout,270,180,12)               # slit outer lip: from (14,rout) to tip
    h=ell(60.,rct,60.-xt,Ro-rct,180,90,26)
    outer_front=np.vstack([[[xb1,Rop]],e[::-1],f[1:],h[1:]])
    Rm=rs+s
    j=smooth(xj-Lc,Rop,xj,Rm)
    xe=xj+Lm;Re=Rm+Lm*np.tan(np.radians(flare))
    k=[[xe,Re],[xe,Re+te]]
    xs=max(xj-Lc+10, xe-3.2*(Ro-Re-te))                     # boat-tail start
    tail=smooth(xe,Re+te,xs,Ro,30)
    outer_rear=np.vstack([[[xb2,Rop]],j,k,tail[1:]])
    return dict(inner_front=inner_front,inner_rear=inner_rear,outer_front=outer_front,outer_rear=outer_rear,Rm=Rm,Re=Re,Ri=Ri,Rop=Rop,xb1=xb1,xb2=xb2,xe=xe,Ro=Ro,Rb=Rb,rs=rs,xj=xj,rin=rin,rout=rout)
def jetprofile(P):pass
if __name__=="__main__":
    import matplotlib;matplotlib.use("Agg");import matplotlib.pyplot as plt
    fig,ax=plt.subplots(2,1,figsize=(11,8))
    for a,kw in zip(ax,[dict(),dict(Rb=52,tb=3.1,s=2.5,xb2=185,xj=250,Lm=100,gap_in=14,lipin=16)]):
        p=profile(**kw)
        for n in("inner_front","inner_rear","outer_front","outer_rear"):a.plot(*p[n].T,'.-',ms=2,label=n)
        a.set_aspect("equal");a.legend()
    plt.savefig("/tmp/geo.png",dpi=70)
