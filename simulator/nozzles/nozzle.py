"""The motor with round nozzles, cut out of a solid and meshed whole in 3D: N pumps in a ring, each with its own round nozzle.
Every kind (nozzles, the old slit, plain jets) goes through the same steps, so they can be compared.
usage: nozzle.py OUT '{"N":12,"Rt":60,"Lm":42}' SPEED CASE2D [iterations=360] [fine=1.0]
kind   nozzle: round nozzles in the ring   slit: the best ring slit, for checking   plain: separate tubes with no ring, for checking
N pumps   Rt bore radius   Lm tail behind the nozzles   A total nozzle area (mm2)   split: nozzles per pump   open: no tail, water flows between the nozzles"""
import sys,os;H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H+"/../pumps")
from foam import *;import duct,passage,shape
import manifold3d as m3
from scipy.spatial import cKDTree
sm=duct.sm
D=dict(kind="nozzle",N=6,Rt=60.,Lm=42.,A=4530.,split=1,open=0,kt=5.5,poke=.5,Ain=10000.,pumps=None)
SLIT=dict(Rin=60,rt=60,s=10.4,Lm=42,an=40,kt=5.5,gap=18.5)
def loft(R):
    """solid through a stack of closed outlines"""
    P=np.asarray(R,float);n,m,_=P.shape;V=np.vstack([P.reshape(-1,3),P[0].mean(0),P[-1].mean(0)]);k=(np.arange(m)+1)%m;j=np.arange(m);T=[]
    for i in range(n-1):a=i*m;T+=[np.c_[a+j,a+k,a+m+k],np.c_[a+j,a+m+k,a+m+j]]
    e=(n-1)*m;T+=[np.c_[np.full(m,n*m),k,j],np.c_[np.full(m,n*m+1),e+j,e+k]];T=np.concatenate(T)
    if np.einsum('ij,ij->i',V[T[:,0]],np.cross(V[T[:,1]],V[T[:,2]])).sum()<0:T=T[:,::-1]
    s=m3.Manifold(m3.Mesh(V.astype(np.float32),T.astype(np.uint32)));assert s.status()==m3.Error.NoError and s.volume()>0,(s.status(),s.volume());return s
def turn(poly,half):
    """spin a (x,r) outline about the x axis, from -half to +half radians (or all the way round)"""
    q=np.asarray(poly,float);q=q[np.r_[True,np.linalg.norm(np.diff(q,axis=0),axis=1)>1e-6]];ar=np.sum(q[:,0]*np.roll(q[:,1],-1)-np.roll(q[:,0],-1)*q[:,1])
    if ar>0:q=q[::-1]                                                             # (r,x) flips the turning sense
    deg=min(360.,np.degrees(2*half));s=m3.CrossSection([q[:,::-1]]).revolve(int(np.ceil(360/1.25)),deg)
    a=np.radians(-deg/2);ca,sa=np.cos(a),np.sin(a)                                 # revolve gives (r cos t, r sin t, x); we want (x, r sin t, r cos t)
    return s.transform(np.array([[0,0,1,0],[sa,ca,0,0],[ca,-sa,0,0]],float)) if deg<360 else s.transform(np.array([[0,0,1,0],[0,1,0,0],[1,0,0,0]],float))
e_=np.linspace(0,2*np.pi,72,endpoint=False)
def circ(x,rc,R,th=0.,up=1.,):
    y=R*np.sin(e_);z=rc+R*up*np.cos(e_);return np.c_[np.full(72,x),y*np.cos(th)+z*np.sin(th),z*np.cos(th)-y*np.sin(th)]
def rot(s,t):return s.rotate((-np.degrees(t),0,0))
def sizes(p):
    P=dict(D,**p);N=P['N'];l=(6/N)**.5;P['l']=l;RB=17*l;HB=6.5*l;x=lambda v:14+(v-14)*l;Rt=P['Rt'];n=N*P['split'];rn=(P['A']/np.pi/n)**.5
    WP=2*RB+3.35;Ri=Rt+4.15;Rop=Ri+WP;rc=Ri+WP/2;Rh=Rop+7.7*max(l,.8);lip=14*l;rtip=Rt+lip;rin=rtip+4*l;gap=min((rin**2+P['Ain']/np.pi)**.5-rin,1.0*WP);rout=rin+gap
    P.update(RB=RB,HB=HB,rn=rn,n=n,WP=WP,Ri=Ri,Rop=Rop,rc=rc,Rh=Rh,lip=lip,rtip=rtip,rin=rin,rout=rout,gap=gap,xf=x(62.),xa=x(97.),xe1=x(106.),XP1=x(107.5),XP2=x(139.),xm0=x(46.),xc0=x(95.),flare=9*l,Lb=45*l)
    rj=Rt+P['poke']*rn
    if P['open']:rj=max(Rt+rn+3,min(rc,Rt+rn+3))
    rj=max(rj,(rn+1.6)/np.sin(np.pi/n));P['rj']=rj;P['Rs']=rj+rn+1.;P['Ln']=max(70*l+10,3.2*abs(rc-rj)) if P['split']==1 else 100*l+10;P['xj']=P['XP2']+P['Ln'];P['xe']=P['xj']+(P['Lm'] if not P['open'] else 0)
    assert np.sin(np.pi/N)*rc>RB+2,("pumps touch",N,Rt,np.sin(np.pi/N)*rc,RB);assert np.sin(np.pi/n)*rj>rn+1.2,("nozzles touch",n,rj,rn);return P
def ringbody(P,half):
    """the ring as a solid of revolution, pumps and nozzles not yet cut. The water intake at the front is open"""
    l,Rt,Ri,Rop,Rh=(P[k] for k in"l Rt Ri Rop Rh".split());Lb,rtip,lip,rin,rout,xf,xa,xj,xe=(P[k] for k in"Lb rtip lip rin rout xf xa xj xe".split());ell=shape.ell;S=shape.smooth;TE=1.5
    rct=rout+5*l;xn=42*l;Rf=max(Rh,rct+6*l);o=[]
    if P['open']:                                                                  # the ring closes to a thin edge well ahead of the nozzle ends
        xt=P['XP2']+.55*P['Ln'];rt=P['rj'];ins=S(P['XP2']-10*l,Rt,xt,rt-.75,40);re=rt-.75;end=xt
    else:
        Rs=P['Rs'];w=4*(Rs-Rt);x0=max(P['XP2']-10*l,xj-2-w);ins=np.vstack([S(x0,Rt,xj-2,Rs,40),[[xe,Rs]]]) if xe>xj else np.vstack([S(x0,Rt,xj-2,Rs,40)[:-1],[[xe,Rs]]]);re=Rs;end=xe
    xs=max(P['XP2']+4*l if P['open'] else P['XP1']+10,end-P['kt']*(Rh-re-TE));hull=[[xn,Rf]]
    if Rf>Rh+.1:hull=S(xn,Rf,max(P['XP1'],xn+30),Rh,16).tolist()
    hull=np.vstack([hull,S(xs,Rh,end,re+TE,40)])
    return turn(np.vstack([ell(Lb,rtip,Lb,lip,270,180,26),ell(12*l,rtip,12*l,4*l,180,90,12)[1:],S(12*l,rin,xf,Ri,30)[1:],[[xa,Ri],[xa,Rop]],S(14*l,rout,xf,Rop,30)[::-1],ell(14*l,rct,12*l,5*l,270,180,12)[1:],ell(xn,rct,xn-2*l,Rf-rct,180,90,26)[1:],hull[1:],ins[::-1]]),half),hull,ins
def motor(P,rc,l,x):
    """motor, cone, hub and rounded tail on the pump's centre line (as in passage.py)"""
    xs=np.unique(np.r_[59-14*np.cos(np.linspace(0,np.pi/2,14))[1:-1],np.linspace(59,95,3),np.linspace(95,107.5,9),139.,139+14*np.sin(np.linspace(0,np.pi/2,14))[:-1]])
    return loft([circ(x(v),rc,l*passage.nose(v,False)) for v in xs])
def bodies(p):
    P=sizes({k:v for k,v in p.items() if k!='kind'}) if p.get('kind','nozzle')=="nozzle" else dict(D,**p);N=P['N'];k=P['kind']
    if k=="nozzle":
        l,rc,RB=P['l'],P['rc'],P['RB'];half=min(1.7*2*np.pi/N,np.pi);B,_,_=ringbody(P,half);x=lambda v:14+(v-14)*l;a=P['split'];cut=[];pod=[];hm=P['WP']/2-.15;XP2,xj=P['XP2'],P['xj'];hub=motor(P,rc,l,x);ang=[0.] if a==1 else [-np.pi/P['n'],np.pi/P['n']]
        t=np.linspace(0,1,17);xa,xe1=P['xa'],P['xe1'];fl=[circ(xa-1.5,rc,RB+P['flare'],up=hm/(RB+P['flare']))]
        for u in 1-np.cos(t*np.pi/2):
            e=P['flare']*(1-np.sqrt(max(0,1-(1-u)**2)));fl.append(circ(xa+u*(xe1-xa),rc,RB+e,up=min(RB+e,hm)/(RB+e)))
        cut.append(loft(fl+[circ(XP2+.5,rc,RB)]))
        for th in ang:
            u=np.linspace(0,1,49);X=XP2+u*(xj-XP2);R0=RB
            c1=[circ(q,rc+(P['rj']-rc)*sm(v),R0+(P['rn']-R0)*sm(v),0) for q,v in zip(X,u)];c2=[circ(q,rc+(P['rj']-rc)*sm(v),R0+(P['rn']-R0)*sm(v)+2.2-.8*v,0) for q,v in zip(X,u)]
            if a>1:                                                                # one pump feeds two nozzles: both legs start at the pump and swing apart
                T=[th*sm(v) for v in u]
                c1=[circ(q,rc+(P['rj']-rc)*sm(v),R0+(P['rn']-R0)*sm(min(1,v*1.35)),w) for q,v,w in zip(X,u,T)];c2=[circ(q,rc+(P['rj']-rc)*sm(v),R0+(P['rn']-R0)*sm(min(1,v*1.35))+2.2-.8*v,w) for q,v,w in zip(X,u,T)]
            last=c1[-1].copy();last[:,0]+=3;cut.append(loft(c1+[last]));pod.append(loft(c2))
        def every(S):
            o=S
            for s in(-1,1):o=o+rot(S,s*2*np.pi/N)
            return o
        Pd=pod[0]
        for q in pod[1:]:Pd=Pd+q
        Ct=cut[0]
        for q in cut[1:]:Ct=Ct+q
        # a nozzle's lip pokes a little through the tail tube: cut the tube free where the nozzle is open
        body=B+every(Pd)-every(Ct);P.update(hubs=[hub],dom=np.pi/N)
    elif k=="slit":
        W=duct.Path(SLIT);S=W.P;rc=W.rc;N=6;half=np.radians(75);o=[]
        for n,q,f in S['loops'][0]:o.append((n,np.asarray(q)))
        j=[n for n,_ in o].index("jet");s=[n for n,_ in o].index("suction");o[j]=("jet",o[j][1][:0]);full=[]
        # fill the channel from the front plate to the slit
        xa=97.;xj=S['xj']
        for n,q in o:
            if n in("jet","suction"):continue
            if n=="inside":
                q=q[(q[:,0]<=xa)|(q[:,0]>=xj-1e-6)]
                if not len(q):continue
            full.append(q)
        q=np.vstack(full);i=[a for a in range(len(q)) if abs(q[a,0]-62)<.01 and abs(q[(a+1)%len(q),0]-62)<.01 and abs(q[a,1]-q[(a+1)%len(q),1])>20];assert len(i)==1;i=i[0]
        q=np.insert(q,i+1,[[xa,q[i,1]],[xa,q[(i+1)%len(q),1]]],0)                     # the open ring of water reaches back to the pumps' front plate
        B=turn(q,half);X=np.linspace(xa,xj+3,90);ch=turn(np.vstack([np.c_[X,[W.rin(v) for v in X]],np.c_[X,[W.rout(v) for v in X]][::-1]]),half)
        s0=duct.sector;g=.8;duct.sector=lambda a,b:s0(a-g,b+g,duct.TH+g/rc)
        f,_,_=duct.outline(W,"r9","fish");X=np.unique(np.r_[xa-1.5,xa+9*(1-np.cos(np.linspace(0,np.pi/2,17))),np.linspace(107,139,3),np.linspace(139,W.x1,50),xj+3]);R=[passage.ring(v,f(min(max(v,xa),W.x1))) for v in X];duct.sector=s0
        for r,v in zip(R,X):r[:,0]=v
        c=loft(R);c=c+rot(c,np.radians(60))+rot(c,-np.radians(60));body=B-(c^ch);x=lambda v:v
        P.update(l=1.,rc=rc,RB=17.,HB=6.5,XP1=107.5,XP2=139.,xj=xj,xe=S['xe'],Rh=S['Rh'],rn=5.,Rt=60.,Rs=S['Rm'],hubs=[motor(P,rc,1.,x)],dom=np.pi/6,xf=62.,n=6,Rop=S['Rop'],xm0=46.)
    else:                                                                          # plain jets: the tube of shape.py, six of them standing well apart
        rn=(P['A']/np.pi/N)**.5;l=(6/N)**.5;rc=P.get('Rp',170.);T=shape.tube(dict(rn=rn/l));dx=107.5-T['xb1'];q=np.vstack([np.asarray(v) for _,v,_ in T['loops'][0]])*1.;q[:,0]+=dx;s=lambda a:np.c_[14+(a[:,0]-14)*l,a[:,1]*l];q=s(q);hq=s(np.vstack([np.asarray(v) for _,v,_ in T['loops'][1]])+[dx,0])
        def own(a):
            a=a[np.r_[True,np.linalg.norm(np.diff(a,axis=0),axis=1)>1e-6]];b=turn(np.maximum(a,[-1e9,0]),np.pi);return b.translate((0,0,rc))
        body=own(q);x=lambda v:14+(v-14)*l;P.update(l=l,rc=rc,RB=17*l,HB=6.5*l,XP1=x(107.5),XP2=x(139.),xj=x(T['xe']+dx),xe=x(T['xe']+dx),Rh=rc+45*l,rn=rn,Rt=max(rc-60,20),Rs=rc+rn,hubs=[own(hq)],dom=np.pi/N,xf=x(80),n=N,Rop=rc+20,xm0=x(46.))
    P['body']=body;return P
def save(f,s,n):
    m=s.to_mesh();passage.stl(f,np.asarray(m.vert_properties)[:,:3].astype(float)[np.asarray(m.tri_verts)],n)
def grow(a,b,h,g,mx):
    """from a to b, steps start at h and grow"""
    o=[];x=0.;L=abs(b-a)
    while x<L:h=min(h*g,mx);x+=h;o.append(x)
    return a+np.sign(b-a)*np.array(o)*L/o[-1]
def base(P,h):
    e=P['xe'];fix=[-60.,0.,P['XP1'],P['XP2'],P['xj'],e+160] if e-P['xj']<8 else [-60.,0.,P['XP1'],P['XP2'],P['xj'],e,e+160];X=[-60.]
    for a,b in zip(fix,fix[1:]):n=max(1,round((b-a)/h));X+=np.linspace(a,b,n+1)[1:].tolist()
    X=np.r_[grow(-60,-1600,h,1.18,160)[::-1],X,grow(e+160,3800,h,1.07,110)];r1=P['Rh']+30;nr=round((r1-2)/h);R=np.r_[np.linspace(2,r1,nr+1),grow(r1,1500,h,1.16,160)];nt=max(3,round(P['dom']*(.75*P['Rh'])/h));T=np.linspace(0,P['dom'],nt+1)
    nx,nR=len(X)-1,len(R)-1;i=np.arange((nx+1)*(nR+1)*(nt+1)).reshape(nx+1,nR+1,nt+1);x,r,t=np.meshgrid(X,R,T,indexing="ij");p=np.stack([x,r*np.sin(t),r*np.cos(t)],-1).reshape(-1,3)*1e-3;c=np.arange(nx*nR*nt).reshape(nx,nR,nt)
    q=lambda a,b,d,e_:np.stack([a,b,d,e_],-1).reshape(-1,4);fx=lambda k:q(i[k,:-1,:-1],i[k,:-1,1:],i[k,1:,1:],i[k,1:,:-1]);fr=lambda k:q(i[:-1,k,:-1],i[1:,k,:-1],i[1:,k,1:],i[:-1,k,1:]);ft=lambda k:q(i[:-1,:-1,k],i[:-1,1:,k],i[1:,1:,k],i[1:,:-1,k])
    F=[];O=[];M=[];sl=slice
    F.append(fx(sl(1,-1)));O.append(c[:-1].ravel());M.append(c[1:].ravel());F.append(fr(sl(1,-1)));O.append(c[:,:-1].ravel());M.append(c[:,1:].ravel());F.append(ft(sl(1,-1)));O.append(c[:,:,:-1].ravel());M.append(c[:,:,1:].ravel())
    F,O,M=map(np.concatenate,(F,O,M));s=np.lexsort((M,O));F,O,M=F[s],O[s],M[s];cc=(p[i[:-1,:-1,:-1]]+p[i[1:,1:,1:]]).reshape(-1,3)/2
    def out(f,o):
        a=p[f];n=np.cross(a[:,2]-a[:,0],a[:,3]-a[:,1]);b=((a.mean(1)-cc[o])*n).sum(1)<0;f=f.copy();f[b]=f[b][:,::-1];return f
    F=out(F,O);B=dict(inlet=(c[0].ravel(),fx(0)),outlet=(c[-1].ravel(),fx(-1)),axis=(c[:,0].ravel(),fr(0)),far=(c[:,-1].ravel(),fr(-1)),front=(c[:,:,0].ravel(),ft(0)),back=(c[:,:,-1].ravel(),ft(-1)));B={k:(o,out(f,o)) for k,(o,f) in B.items()}
    return dict(p=p,nc=c.size,I=(O,M,F),B=B,zone=np.array([],int))
def mesh(c,P,h):
    os.makedirs(c+"/constant/triSurface",exist_ok=True);tr=c+"/constant/triSurface/";save(tr+"body.stl",P['body'],"body");hb=P['hubs'][0];save(tr+"hub.stl",hb,"hub")
    write_mesh(c,[base(P,h)],dict(inlet="patch",outlet="patch",far="patch",axis="patch",front="symmetry",back="symmetry"));os.remove(c+"/constant/polyMesh/cellZones");S=("body","hub")
    w(c,"system/surfaceFeatureExtractDict","dictionary","".join(f"{s}.stl{{extractionMethod extractFromSurface;extractFromSurfaceCoeffs{{includedAngle 145;}}writeObj no;}}" for s in S))
    m=lambda v:"%.6g"%(v*1e-3);cyl=lambda n,a,b,r,rc:f"{n}{{type searchableCylinder;point1 ({m(a)} 0 {m(rc)});point2 ({m(b)} 0 {m(rc)});radius {m(r)};}}"
    l=P['l'];G=cyl("pas",P['xm0']-6*l,P['xj'],P['RB']+2.5*l,P['rc'])+(cyl("near",P['xj']-30,P['xe']+60,45,P['rc'])+cyl("wake",-25,P['xe']+150,60,P['rc']) if P['kind']=="plain" else cyl("near",P['xj']-30,P['xe']+60,P['Rh']+4,0)+cyl("wake",-25,P['xe']+150,P['Rh']+14,0))
    w(c,"system/snappyHexMeshDict","dictionary","castellatedMesh true;snap true;addLayers false;geometry{"+"".join(f"{s}.stl{{type triSurfaceMesh;name {s};}}" for s in S)+G+"}castellatedMeshControls{maxLocalCells 6000000;maxGlobalCells 8000000;minRefinementCells 0;nCellsBetweenLevels 3;resolveFeatureAngle 30;features ("+"".join(f'{{file "{s}.eMesh";level {k};}}' for s,k in zip(S,(2,3)))+");refinementSurfaces{body{level (2 3);}hub{level (3 3);}}refinementRegions{pas{mode inside;levels ((1 3));}near{mode inside;levels ((1 2));}wake{mode inside;levels ((1 1));}}locationInMesh (%.6g %.6g %.6g);allowFreeStandingZoneFaces true;}"%(-.0303,.0123*np.sin(P['dom']*.41),.0123*np.cos(P['dom']*.41))+"snapControls{nSmoothPatch 3;tolerance 2.0;nSolveIter 40;nRelaxIter 5;nFeatureSnapIter 10;implicitFeatureSnap false;explicitFeatureSnap true;multiRegionFeatureSnap false;}addLayersControls{relativeSizes true;layers{}expansionRatio 1.2;finalLayerThickness 0.4;minThickness 0.1;nGrow 0;featureAngle 60;nRelaxIter 3;nSmoothSurfaceNormals 1;nSmoothNormals 3;nSmoothThickness 10;maxFaceThicknessRatio 0.5;maxThicknessToMedialRatio 0.3;minMedianAxisAngle 90;nBufferCellsNoExtrude 0;nLayerIter 20;}meshQualityControls{maxNonOrtho 65;maxBoundarySkewness 20;maxInternalSkewness 4;maxConcave 80;minVol 1e-16;minTetQuality -1;minArea -1;minTwist 0.02;minDeterminant 0.001;minFaceWeight 0.05;minVolRatio 0.01;minTriangleTwist -1;nSmoothScale 4;errorReduction 0.75;}mergeTolerance 1e-6;")
    return sh(c,"(surfaceFeatureExtract && snappyHexMesh -overwrite && checkMesh)","log.m")
def pumpzone(C,P):return np.where((C.Cc[:,0]>P['XP1']*1e-3)&(C.Cc[:,0]<P['XP2']*1e-3)&(np.hypot(C.Cc[:,1],C.Cc[:,2]-P['rc']*1e-3)<(P['RB']+1)*1e-3))[0]
def case(c,p,U,c2,it,fine):
    shutil.rmtree(c,ignore_errors=True);os.makedirs(c);t0=time.time();P=bodies(p);fluid(c,1.,1,None,{});rc=mesh(c,P,6.4*(.5+.5*P['l'])/fine);assert rc==0,"mesh"
    C=Case(c);V=C.vol();assert V.min()>0,(V.min(),(V<=0).sum());z=pumpzone(C,P);z=np.array(sorted(z));open(c+"/constant/polyMesh/cellZones","w").write(HDR%("regIOobject","cellZones")+f"1\n(\npump{{type cellZone;cellLabels List<label> {len(z)}(\n"+"\n".join(map(str,z))+"\n);}\n)\n");np.savez(c+"/mesh.npz",zone=z)
    q=P.get('Q',Q0)/(2*P['N']);L=(P['XP2']-P['XP1'])*1e-3;Az=V[z].sum()/L;ub=q/Az;k0=1.5*(.02*max(U,.1))**2
    fluid(c,U,it,ub,{"front|back":("","",SYM),"inlet":(f"type fixedValue;value uniform ({U} 0 0);","type zeroGradient;","in"),"far|axis":("type slip;","type slip;","out"),"outlet":(f"type pressureInletOutletVelocity;value uniform ({U} 0 0);","type fixedValue;value uniform 0;","out"),"body|hub":NOSLIP},k0=k0,wi=20,keep=8,relax=(.4,.7,.5))
    x=C.Cc;r=np.hypot(x[:,1],x[:,2]);C2=Case(c2);t=C2.times()[-1];g=C2.Cc                                   # start from the 2D flow of the best slit ring, lined up at the nozzle ends
    X=x[:,0]*1e3;Xq=np.interp(X,[-1600,0,P['xj'],P['xj']+1200,3800],[-1600,0,245.,1445.,3800]);_,i=cKDTree(np.c_[g[:,0],np.hypot(g[:,1],g[:,2])]).query(np.c_[Xq*1e-3,r]);inn=(np.hypot(x[:,1],x[:,2]-P['rc']*1e-3)<(P['RB']+1)*1e-3)&(X>P['XP1']-10)&(X<P['xj'])
    for n in("U","p","k","omega","nut"):
        v,_=C2.field(t,n);v=v[i]
        if n=="U":
            v=np.c_[v[:,0],v[:,1]*x[:,1]/r,v[:,1]*x[:,2]/r];v[inn]=[ub,0,0]
            if P['kind']=="plain":v[~inn]=[U,0,0];v[inn]=[ub,0,0]
        if P['kind']=="plain" and n!="U":continue
        s=open(f"{c}/0/{n}").read();s=re.sub(r"internalField uniform [^;]*;",lambda m:"internalField "+nonuni(v)+";",s,count=1);open(f"{c}/0/{n}","w").write(s)
    P['tm']=round(time.time()-t0);return P,C
def run(c,it,soft=100):
    """a soft start: the first steps use a simple, smearing scheme and a speed limit, so that switching the pumps on doesn't leave a whirl behind. Then the real run"""
    F=c+"/system/fvSchemes";O=c+"/constant/fvOptions";K=c+"/system/controlDict";a,o,k=(open(f).read() for f in(F,O,K))
    open(F,"w").write(a.replace("div(phi,U) bounded Gauss linearUpwind grad(U)","div(phi,U) bounded Gauss upwind"));open(O,"w").write(o+"\nlimit{type limitVelocity;active yes;selectionMode all;max 6;}\n");open(K,"w").write(re.sub(r"endTime \d+",f"endTime {soft}",k))
    rc=sh(c,"simpleFoam","log.1");open(F,"w").write(a);open(O,"w").write(o);open(K,"w").write(re.sub(r"endTime \d+",f"endTime {it}",k));return rc or sh(c,"simpleFoam","log.s")
def again(c,p):
    """use the mesh that is already there, from the start"""
    P=bodies(p);P['tm']=0
    for f in os.listdir(c):
        if re.fullmatch(r"\d+",f) and f!="0":shutil.rmtree(f"{c}/{f}")
    return P,Case(c)
def result(c,P,U,C=None):
    solve.WALLS=[];r=solve.result(c,P,U,Q=P.get('Q',Q0),sectors=2*P['N'],extra=("body","hub"));solve.WALLS="bore inside outside".split()
    k=("kind","N","n","Rt","Lm","A","split","open","rn","rj","Rs","Rh","xj","xe","RB","gap");r.update(geo={a:(round(float(P[a]),2) if not isinstance(P[a],str) else P[a]) for a in k if a in P and P[a] is not None},vol_body_cm3=0.);return r
if __name__=="__main__":
    c=sys.argv[1];p=json.loads(sys.argv[2]);U=float(sys.argv[3]);c2=sys.argv[4];it=int(sys.argv[5]) if len(sys.argv)>5 else 360;fine=float(sys.argv[6]) if len(sys.argv)>6 else 1.
    P,C=again(c,p) if os.environ.get("AGAIN") and os.path.exists(c+"/mesh.npz") else case(c,p,U,c2,it,fine);print("cells",C.nc,"built in",P['tm'],"s",flush=True);t1=time.time();rc=run(c,it)
    r=result(c,P,U);r.update(rc=rc,p=p,fine=fine,tmesh=P['tm'],tsolve=round(time.time()-t1));json.dump(r,open(c+"/res.json","w"));print(json.dumps(r),flush=True)
