"""The water path of ONE pump, from the front opening to the slit, as a neat block mesh (half of it, mirrored at the middle).
A mouth is a front opening + a back opening. Lengths in mm. x = flow direction, r = distance from the motor's centre line,
th = angle round the motor. Pump centre at th=0, halfway to the next pump at th=30 degrees."""
import sys,os,numpy as np
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H+"/../flow")
import shape
RB=17.;HUB=6.5;NI,I1,I2,IW=54,15,39,7;TH=np.radians(30.);MID=NI//2                  # bore radius, hub radius, cells round the half circle, the two corners
XP1,XP2=107.5,139.                                                                 # the pump block: impeller front to vane back, as drawn in the 3D model
sm=lambda t:(lambda t:t*t*(3-2*t))(np.clip(t,0,1))
SHAPES=dict(blunt=("blunt","blunt"),drawn=("drawn","drawn"),round4=("r4","drawn"),round9=("r9","drawn"),round17=("r17","drawn"),pier=("pier","drawn"),
    r9_blunt=("r9","blunt"),r9_wide=("r9","wide80"),r9_full=("r9","full"),r9_fish=("r9","fish"),pier_fish=("pier","fish"),r9_fish_tail=("r9","fish+tail"),print_fish=("print","fish"))            # print = the lip as drawn in the 3D model: 9 mm out, 6 mm deep, flush with the front
class Path:
    """annulus walls of a ring shape: rin(x), rout(x)"""
    def __init__(s,p,x0=16.,inset=4.):
        P=shape.make(p);s.P=P;rtip=P['Rin']+P['lip'];a=shape.smooth(12.,rtip+4,62.,P['Ri']);b=shape.smooth(14.,rtip+4+P['gap'],62.,P['Rop'])
        c=shape.smooth(P['xj']-P['Lnz']+5,P['Ri'],P['xj'],P['rs'],60);d=shape.smooth(P['xj']-P['Lnz']+5,P['Rop'],P['xj'],P['Rm'],60)
        A=np.vstack([a,c]);B=np.vstack([b,d]);s.rin=lambda x:np.interp(x,A[:,0],A[:,1]);s.rout=lambda x:np.interp(x,B[:,0],B[:,1])
        s.x0,s.x1=x0,P['xj']-inset;s.rc=P['Ri']+shape.WP/2;s.xb2=P['xb2']+5
def ang():
    i=np.arange(NI+1.);a=np.interp(i,[0,I1,I2,NI],[0,54,126,180]);k=np.array([1,2,3,2,1])/9.;b=np.pad(a,2,mode="reflect",reflect_type="odd");return np.radians(np.convolve(b,k,"valid"))
def circle(rc,R):
    f=ang();y=R*np.sin(f);z=rc+R*np.cos(f);return np.c_[np.hypot(y,z),np.arctan2(y,z)]                                                            # (r, th)
def slot(rc,w,hh):
    """a slot of total width w and total height hh with round ends"""
    f=ang();R=hh/2;y=R*np.sin(f)+(w/2-R)*sm(f/np.radians(54))*sm((np.pi-f)/np.radians(54));z=rc+R*np.cos(f);return np.c_[np.hypot(y,z),np.arctan2(y,z)]
def flare(rc,e,hmax):
    """bore grown sideways by e, and up and down as far as the duct allows"""
    f=ang();y=(RB+e)*np.sin(f);z=rc+min(RB+e,hmax)*np.cos(f);return np.c_[np.hypot(y,z),np.arctan2(y,z)]
def side(ri,ro,o,th=TH):
    """the same slice of ring, with points placed to sit straight above the opening o (used beside flat faces)"""
    r=np.interp(np.arange(NI+1.),[0,I1+IW,I2-IW,NI],[ro,ro,ri,ri]);t=np.zeros(NI+1);a,b=o[I1,1],o[I2,1];i=np.arange(NI+1)
    t[:I1+1]=o[:I1+1,1];t[I2:]=o[I2:,1];q=np.linspace(0,1,IW+1);t[I1:I1+IW+1]=a+(th-a)*q**1.25;t[I2-IW:I2+1]=(b+(th-b)*q**1.25)[::-1];t[I1+IW:I2-IW+1]=th;return np.c_[r,t]
def sector(ri,ro,th=TH):
    i=np.arange(NI+1.);r=np.interp(i,[0,I1,I2,NI],[ro,ro,ri,ri]);t=np.interp(i,[0,I1,I2,NI],[0,th,th,0]);return np.c_[r,t]
def outline(W,front,back):
    """returns f(x)->outline and the x where flat faces sit (None = no flat face)"""
    rc=W.rc;C=circle(rc,RB);hm=shape.WP/2-.15;S=lambda x:sector(W.rin(x),W.rout(x));L=6.
    if front=="blunt":xa=100.;fa=lambda x:C
    elif front=="drawn":xa=100.;m=slot(rc,58.6,34.6);fa=lambda x:m+(C-m)*np.clip((x-xa)/9.,0,1)
    elif front[0]=="r":
        e=float(front[1:]);xe=106.;xa=xe-min(e,17.) if e>6 else 100.;l=e if e<=6 else xe-xa
        fa=lambda x:flare(rc,e*(1-np.sqrt(max(0,1-(1-np.clip((x-xa)/l,0,1))**2))),hm)
    elif front=="print":xa=100.;fa=lambda x:flare(rc,9*(1-np.sqrt(max(0,1-(1-np.clip((x-xa)/6.,0,1))**2))),17.75)
    elif front=="pier":xa=None;fa=lambda x:S(x)+(C-S(x))*sm((x-62.)/44.)
    b,xe=back.split("+")[0],W.xb2;x0=139.;end=S(W.x1)
    if b=="blunt":xb=xe;fb=lambda x:C
    elif b=="drawn":xb=xe;m2=slot(rc,56.,35.);fb=lambda x:C+(m2-C)*np.clip((x-x0)/(xe-x0),0,1)
    elif b[:4]=="wide":xb=xe;m2=slot(rc,float(b[4:]),35.);fb=lambda x:C+(m2-C)*sm((x-x0)/(xe-x0)) if x<=xe else m2
    elif b=="full":xb=None;fb=lambda x:C+(S(x)-C)*sm((x-x0)/(xe-x0))
    elif b[:4]=="fish":
        xb=None;n=float(b[4:] or 1.)
        def fb(x):
            t=np.clip((x-x0)/(W.x1-x0),0,1);o=C+(end-C)*sm(t)**n;return o
    return (lambda x:fa(x) if x<120 else fb(x)),xa,xb
R0=3.                                                                              # nose and tail end in a flat disc this big
def core(x,tail,rc,o):
    """middle of the mesh as (r,th): motor (28 mm wide), cone, hub and tail. In open water it is just the edge of a central block of cells"""
    f=ang();xt=171. if tail else 153.;c=lambda R:np.c_[np.hypot(R*np.sin(f),rc+R*np.cos(f)),np.arctan2(R*np.sin(f),rc+R*np.cos(f))]
    if x<=46 or x>=xt-1e-6:
        d=max(46-x,x-xt);t=o[:,1]*rc;hw,hh=t.max(),(o[0,0]-o[-1,0])/2;l=t*max(hw-hh,0)/hw;m=np.c_[rc+.36*(o[:,0]-rc),(l+.36*(t-l))/rc];return c(R0)+(m-c(R0))*sm(d/24.),True
    if x<59:R=R0+(14-R0)*np.sqrt(1-((59-x)/13)**2)
    elif x<95:R=14.
    elif x<107.5:R=14-(14-HUB)*(x-95)/12.5
    elif x<139:R=HUB
    else:t=(x-139)/(xt-139);R=R0+(HUB-R0)*(np.sqrt(1-t*t) if not tail else 1-sm(t))
    return c(R),False
def stations(W,xa,xb,h=1.,xt=153.):
    k=[(W.x0,2.5),(46,1.6),(59,1.2),(92,1.2),(100,.8),(107.5,.9),(125,1.6),(139,1.1),(xt,1.1),(W.xb2,1.1),(W.xb2+30,1.6),(W.x1,1.3)];x=[W.x0]
    if xa:k.append((xa,.6))
    k=sorted(k);X=np.array([a for a,_ in k]);D=np.array([b for _,b in k])*h
    fix=sorted({W.x0,W.x1,XP1,XP2,46.,xt,*(v for v in(xa,xb) if v)});out=[W.x0]
    for a,b in zip(fix,fix[1:]):
        t=np.linspace(a,b,400);n=np.cumsum(np.r_[0,np.diff(t)/np.interp((t[1:]+t[:-1])/2,X,D)]);N=max(1,round(n[-1]));out+=np.interp(np.arange(1,N+1)*n[-1]/N,n,t).tolist();out[-1]=b
    return np.array(out)
def grade(n,a,b):
    """0..1 with small cells at both ends"""
    t=np.linspace(0,1,n+1);s=.5*(1+np.tanh(1.7*(t-.5))/np.tanh(.85));return s if a and b else t
def oneside(n):
    t=np.linspace(0,1,n+1);return np.tanh(1.5*t)/np.tanh(1.5)
def xyz(x,rt):return np.stack([np.full(rt.shape[:-1],x),rt[...,0]*np.sin(rt[...,1]),rt[...,0]*np.cos(rt[...,1])],-1)
def build(p,name,h=1.,nj=22,nm=14):
    fr,bk=SHAPES[name] if isinstance(name,str) else name;W=Path(p);f,xa,xb=outline(W,fr,bk);tail="tail" in bk;X=stations(W,xa,xb,h,171. if tail else 153.);nk=len(X);ka=int(np.argmin(abs(X-xa))) if xa else -1;kb=int(np.argmin(abs(X-xb))) if xb else nk
    nz=lambda o,x:np.c_[(o[:,0]-W.rin(x))/(W.rout(x)-W.rin(x)),o[:,1]]
    na=nz(f(xa),xa) if xa else None;nb=nz(f(xb),xb) if xb else None;a=ang();g2=grade(nj,1,1);g1=oneside(nj);gm=grade(nm,1,1);P=np.zeros((nk,NI+1,nj+1,3));Q=np.zeros((nk,NI+1,nm+1,3));line=np.zeros(nk,bool);Bs=np.zeros((nk,NI+1,2))
    for k,x in enumerate(X):
        den=lambda n:np.c_[W.rin(x)+n[:,0]*(W.rout(x)-W.rin(x)),n[:,1]]
        o=den(na) if k<ka else den(nb) if k>kb else f(x);o=o.copy();O=xyz(x,o)
        cz=np.interp(x,[W.x0,50,155,W.x1],[(W.rin(W.x0)+W.rout(W.x0))/2,W.rc,W.rc,(W.rin(W.x1)+W.rout(W.x1))/2]);o[[0,-1],1]=0
        B,ln=core(x,tail,cz,o);line[k]=ln;Bs[k]=B;xt=171. if tail else 153.;q=np.clip(max(46-x,x-xt)/14.,0,1);gz=q*g1+(1-q)*g2;P[k]=xyz(x,B[:,None]+(o-B)[:,None]*gz[None,:,None])           # rays bend with the ring
        s=side(W.rin(x),W.rout(x),o);Q[k]=xyz(x,o[:,None]+(s-o)[:,None]*gm[None,:,None])
    idP=np.arange(nk*(NI+1)*(nj+1)).reshape(nk,NI+1,nj+1);n0=idP.size;nb=I2-I1;K=np.zeros((nk,I1+1,nb+1,2));a_=np.linspace(0,1,I1+1)[None,:,None,None];b_=np.linspace(0,1,nb+1)[None,None,:,None]
    T=Bs[:,:I1+1][:,:,None];Bo=Bs[:,I2:][:,::-1][:,:,None];Rt=Bs[:,I1:I2+1][:,None];Lf=Bs[:,:1][:,None]*(1-b_)+Bs[:,-1:][:,None]*b_;cc=lambda i:Bs[:,i][:,None,None]
    K=(1-b_)*T+b_*Bo+(1-a_)*Lf+a_*Rt-((1-a_)*(1-b_)*cc(0)+(1-a_)*b_*cc(NI)+a_*(1-b_)*cc(I1)+a_*b_*cc(I2))
    idK=n0+nk*(NI+1)*(nm+1)+np.arange(nk*(I1+1)*(nb+1)).reshape(nk,I1+1,nb+1);idK[:,:,0]=idP[:,:I1+1,0];idK[:,I1,:]=idP[:,I1:I2+1,0];idK[:,:,-1]=idP[:,I2:,0][:,::-1];KX=np.stack([xyz(x,q) for x,q in zip(X,K)])
    idQ=n0+np.arange(nk*(NI+1)*(nm+1)).reshape(nk,NI+1,nm+1);idQ[:,:,0]=idP[:,:,-1]
    pts=np.vstack([P.reshape(-1,3),Q.reshape(-1,3),KX.reshape(-1,3)])
    def hexes(I,ks):
        c=[I[:-1,:-1,:-1],I[1:,:-1,:-1],I[1:,1:,:-1],I[:-1,1:,:-1],I[:-1,:-1,1:],I[1:,:-1,1:],I[1:,1:,1:],I[:-1,1:,1:]];return np.stack([q[ks].reshape(-1) for q in c],1)
    kk=np.arange(nk-1);A=hexes(idP,kk);out=kk[(kk<ka)|(kk>=kb)];B=hexes(idQ,out);D=hexes(idK,kk[line[:-1]&line[1:]&((X[1:]<=46+1e-6)|(X[:-1]>100))]);hx=np.vstack([A,B,D]);xm=(X[:-1]+X[1:])/2
    kc=np.repeat(kk,NI*nj);zone=np.where((xm[kc]>XP1)&(xm[kc]<XP2))[0]
    return dict(pts=pts,hex=hx,zone=zone,W=W,X=X,hubid=(lambda a,b:np.r_[idP[a:b+1,:,0].ravel(),idK[a].ravel(),idK[b].ravel()])(int(np.where(line&(X<60))[0][-1]),int(np.where(line&(X>120))[0][0])),f=f,xa=xa,xb=xb,name=name)
FAC=np.array([[0,3,2,1],[4,5,6,7],[0,1,5,4],[3,7,6,2],[0,4,7,3],[1,2,6,5]])
def faces(M,scale=1e-3):
    """hexes -> OpenFOAM faces. Collapsed corners are fine. Points come out in metres"""
    p,hx=M['pts'],M['hex'];used=np.unique(hx);mp=-np.ones(len(p),int);mp[used]=np.arange(len(used));p=p[used];hx=mp[hx];nc=len(hx)
    F=hx[:,FAC];v=p[F];sg=((v.mean(2)-p[hx].mean(1)[:,None])*np.cross(v[:,:,2]-v[:,:,0],v[:,:,3]-v[:,:,1])).sum((1,2));F[sg<0]=F[sg<0][:,:,::-1]       # faces look out of their cell
    F=F.reshape(-1,4);o=np.repeat(np.arange(nc),6);key=np.sort(F,1);u,ix,inv,ct=np.unique(key,axis=0,return_index=True,return_inverse=True,return_counts=True);inv=inv.reshape(-1)
    od=np.argsort(inv,kind="stable");first=od[np.r_[0,np.cumsum(ct)[:-1]]];sec=np.where(ct==2,od[np.minimum(np.r_[0,np.cumsum(ct)[:-1]]+1,len(od)-1)],-1);i=ct==2
    a,b=first[i],sec[i];O,N=o[a],o[b];G=F[a].copy();sw=O>N;G[sw]=F[b][sw];O,N=np.minimum(O,N),np.maximum(O,N);q=np.lexsort((N,O));I=(O[q],N[q],G[q])
    bf=first[~i];Fb,Ob=F[bf],o[bf];c=p[Fb].mean(1);hub=np.zeros(len(M['pts']),bool);hub[M['hubid'].ravel()]=True;hub=hub[used];W=M['W']
    th=np.arctan2(p[Fb][...,1],p[Fb][...,2]);nm=np.full(len(Fb),"duct ",dtype="U8");nm[hub[Fb].all(1)]="hub";nm[np.all(abs(th)<1e-7,1)]="front";nm[np.all(abs(th-TH)<1e-6,1)]="back"
    nm[np.all(abs(p[Fb][...,0]-W.x0)<1e-7,1)]="din";nm[np.all(abs(p[Fb][...,0]-W.x1)<1e-7,1)]="dout";nm=np.char.strip(nm)
    return dict(p=p*scale,nc=nc,I=I,B={n:(Ob[nm==n],Fb[nm==n]) for n in("din","dout","front","back","duct","hub") if (nm==n).any()},zone=M['zone'])
if __name__=="__main__":
    import matplotlib;matplotlib.use("Agg");import matplotlib.pyplot as plt
    f,ax=plt.subplots(4,3,figsize=(16,14))
    for a,n in zip(ax.flat,SHAPES):
        M=build({},n);W=M['W'];X=M['X'];w=np.array([M['f'](x)[:,1].max()*W.rc if (not M['xa'] or x>=M['xa']) and (not M['xb'] or x<=M['xb']) else TH*W.rc for x in X]);A=[]
        for x in X:
            o=xyz(x,M['f'](x));A.append(np.abs(np.sum(o[:-1,1]*o[1:,2]-o[1:,1]*o[:-1,2])))
        a.plot(X,w);a.plot(X,[core(x,"tail" in SHAPES[n][1],W.rc,circle(W.rc,17))[0][0,0]-W.rc for x in X]);a.plot(X,np.array(A)/50,"k:");Fc=faces(M);a.set_title(f"{n} {len(M['hex'])//1000}k {({k:len(v[0]) for k,v in Fc['B'].items()})}",fontsize=7)
    plt.savefig("/tmp/ducts.png",dpi=60)
