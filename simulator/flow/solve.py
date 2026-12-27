"""Mesh one shape, run the steady flow (OpenFOAM simpleFoam, k-omega SST, 5 degree wedge) and add up push and water power.
usage: solve.py CASEDIR '{"s":12}' U [h] [iterations]      flow is fixed at 17.7 L/s; the results scale to any power"""
import gmsh,json,sys,os,re,math,shutil,subprocess,time,numpy as np
from shape import make
Q0=.0177;AVG=16;RELAX=json.loads(os.environ.get('RELAX','[0.4,0.7,0.5]'));G=dict(X0=-1.6,X1=3.8,R=1.5);WALLS="bore inside outside".split()
HDR='FoamFile{version 2.0;format ascii;class %s;object %s;}\n'
def mesh(P,h=1.3):
    err=None                                     # the wall-layer mesher is fussy about tiny overlaps, so nudge its thickness until it closes
    for bt,nf in((1.6,7),(1.45,7),(1.6,5),(1.3,6),(1.75,6),(1.15,5),(1.0,5)):
        try:return mesh1(P,h,bt,nf)
        except Exception as x:
            err=x
            if gmsh.isInitialized():gmsh.finalize()
    raise err
def pieces(n,q,fl):
    """a spline through one long gap next to short ones bulges, so cut long gaps out as straight lines"""
    d=np.linalg.norm(np.diff(q,axis=0),axis=1);big=np.where(d>4*np.median(d))[0] if len(q)>3 else [];o=[];a=0
    for k in big:
        if k>a:o.append((n,q[a:k+1],fl))
        o.append((n,q[k:k+2],fl));a=k+1
    if a<len(q)-1:o.append((n,q[a:],fl))
    return o
def opened(P):
    """swap the pump block for an open passage: the wall section splits into its inner and outer solids"""
    out=[]
    for L in P['loops']:
        n=[q[0] for q in L]
        if 'jet' not in n:out.append(L);continue
        j,s=n.index('jet'),n.index('suction');L=L[j+1:]+L[:j+1];s=[q[0] for q in L].index('suction')     # now: after jet ... suction ... before jet, jet
        A,B=L[:s],L[s+1:-1]
        for S in(A,B):
            if S:out.append(S+[("inside",np.array([S[-1][1][-1],S[0][1][0]]),0)])
    return out
def mesh1(P,h,bt,nf):
    gmsh.initialize();gmsh.option.setNumber("General.Terminal",0);m=gmsh.model.geo;f=gmsh.model.mesh.field;C={}
    def pt(p):
        k=(round(p[0],3),round(p[1],3))
        if k not in C:C[k]=m.addPoint(p[0]*1e-3,p[1]*1e-3,0,.01)
        return C[k]
    names={k:[] for k in (*WALLS,*P.get('ports',()))};fine={0:[],1:[],2:[]};loops=[];fans=[]
    for L in opened(P):
        ids=[]
        for n,q,fl in [z for s_ in L for z in pieces(*s_)]:
            i=[pt(q[0])]
            for a in q[1:]:
                j=pt(a)
                if j!=i[-1]:i.append(j)
            if len(i)<2:continue
            c=m.addSpline(i) if len(i)>2 else m.addLine(*i);ids.append((c,n,q,fl));names[n].append(c)
            fine[fl].append(c)
        loops.append(ids)
        a=np.vstack([q[:-1] for _,_,q,_ in ids]);ar=np.sum(a[:,0]*np.roll(a[:,1],-1)-np.roll(a[:,0],-1)*a[:,1]);sg=1 if ar>0 else -1
        for (c,n,q,_),(c2,n2,q2,_) in zip(ids,ids[1:]+(ids[:1] if not(P.get('axis') and L[0][1][0][1]==0) else [])):
            d1,d2=q[-1]-q[-2],q2[1]-q2[0];t=np.degrees(np.arctan2(d1[0]*d2[1]-d1[1]*d2[0],d1@d2))*sg
            if t>35:fans.append(pt(q[-1]))
    p0=m.addPoint(G['X0'],0,0,.08);p1=m.addPoint(G['X1'],0,0,.05);p2=m.addPoint(G['X1'],G['R'],0,.1);p3=m.addPoint(G['X0'],G['R'],0,.1)
    ou=m.addLine(p1,p2);tp=m.addLine(p2,p3);il=m.addLine(p3,p0)
    ax=[];q=p0;on=[]                                 # solids that touch the centre line cut it into pieces
    for l,L in zip(loops,opened(P)):
        if P.get('axis') and L[0][1][0][1]==0:on.append((L[0][1][0][0],l,pt(L[0][1][0]),pt(L[-1][1][-1])))
    walk=[]
    for _,l,a,b in sorted(on,key=lambda t:t[0]):ax.append(m.addLine(q,a));walk+=[ax[-1]]+[c for c,*_ in l];q=b
    ax.append(m.addLine(q,p1));walk.append(ax[-1])
    m.addPlaneSurface([m.addCurveLoop([*walk,ou,tp,il])]+[m.addCurveLoop([c for c,*_ in l]) for l in loops if not any(l is o[1] for o in on)])
    m.synchronize();W=[c for k in WALLS for c in names[k]]
    def th(cs,s0,d0,d1):
        i=f.add("Distance");f.setNumbers(i,"CurvesList",cs);f.setNumber(i,"Sampling",300);t=f.add("Threshold")
        for k,v in dict(InField=i,SizeMin=s0*h*1e-3,SizeMax=.1*h,DistMin=d0*1e-3,DistMax=d1*1e-3).items():f.setNumber(t,k,v)
        return t
    def box(x0,x1,r1,s,t=.3):
        i=f.add("Box")
        for k,v in dict(VIn=s*h*1e-3,VOut=.1,XMin=x0*1e-3,XMax=x1*1e-3,YMin=-1,YMax=r1*1e-3,Thickness=t).items():f.setNumber(i,k,v)
        return i
    sl=P['s'];xe,xj=P['xe'],P['xj'];fs=min(max(.18,sl/14),1.0)
    F=[th(W,1.4,2,1000),box(-60,xe+250,P['Rh']+35,4),box(xe,xe+1500,max(280,P['re']*2.5),12,.8)]
    if fine[1]:F.append(th(fine[1],fs*(1 if P['Lm']<1 or P.get('pod') else 1.3),3,900))
    if fine[2]:F.append(th(fine[2],min(.8,fs),2,900))
    if P['Lm']>.5:F.append(box(xj,xe+20,P['Rm'],1.8,.4))
    q=f.add("Min");f.setNumbers(q,"FieldsList",F);f.setAsBackgroundMesh(q)
    bl=f.add("BoundaryLayer");f.setNumbers(bl,"CurvesList",W)
    for k,v in dict(Size=1e-4*h,Ratio=1.35,Thickness=min(bt,.3*sl)*1e-3,Quads=1).items():f.setNumber(bl,k,v)
    if fans:f.setNumbers(bl,"FanPointsList",fans);f.setNumbers(bl,"FanPointsSizesList",[nf]*len(fans))
    f.setAsBoundaryLayer(bl)
    for o in("MeshSizeExtendFromBoundary","MeshSizeFromPoints"):gmsh.option.setNumber("Mesh."+o,0)
    gmsh.option.setNumber("Mesh.Algorithm",6);gmsh.model.mesh.generate(2)
    tags,co,_=gmsh.model.mesh.getNodes();idx=np.zeros(int(tags.max())+1,int);idx[tags.astype(int)]=np.arange(len(tags));xy=co.reshape(-1,3)[:,:2]
    cells=[];et,_,en=gmsh.model.mesh.getElements(2)
    for t,n in zip(et,en):cells+=idx[n.astype(int)].reshape(-1,{2:3,3:4}[t]).tolist()
    ed={}
    for n,cs in dict(names,axis=ax,outlet=[ou],far=[tp],inlet=[il]).items():
        for c in cs:
            _,_,en=gmsh.model.mesh.getElements(1,c)
            for e in idx[en[0].astype(int)].reshape(-1,2):ed[tuple(sorted(e.tolist()))]=n
    gmsh.finalize();return xy,cells,ed
def polymesh(c,P,xy,cells,ed):
    """write a 5 degree wedge polyMesh; edges on the centre line collapse"""
    th=np.radians(2.5);used=np.unique(np.concatenate([np.array(q) for q in cells]));on=np.abs(xy[:,1])<1e-9
    P0=-np.ones(len(xy),int);P1=P0.copy();pts=[]
    for i in used:
        x,r=xy[i];P0[i]=len(pts);pts.append((x,r*np.cos(th),-r*np.sin(th)))
        if on[i]:P1[i]=P0[i]
        else:P1[i]=len(pts);pts.append((x,r*np.cos(th),r*np.sin(th)))
    for q in cells:
        p=xy[q]
        if np.sum(p[:,0]*np.roll(p[:,1],-1)-np.roll(p[:,0],-1)*p[:,1])<0:q.reverse()
    own={};nei={};dr={}
    for ci,q in enumerate(cells):
        for a,b in zip(q,q[1:]+q[:1]):
            k=(a,b) if a<b else (b,a)
            if k in own:nei[k]=ci
            else:own[k]=ci;dr[k]=(a,b)
    def quad(a,b):
        g=[]
        for v in(P0[a],P0[b],P1[b],P1[a]):
            if v not in g:g.append(v)
        return g
    F=[];O=[];N=[]
    for k in sorted((k for k in own if k in nei),key=lambda k:(own[k],nei[k])):F.append(quad(*dr[k]));O.append(own[k]);N.append(nei[k])
    bk={};bnd=[]
    for k in own:
        if k not in nei:bk.setdefault(ed[k],[]).append(k)
    for n in("inlet","outlet","far","bore","inside","outside"):
        st=len(F)
        for k in bk[n]:F.append(quad(*dr[k]));O.append(own[k])
        bnd.append((n,"wall" if n in WALLS else "patch",len(F)-st,st))
    for n,PP in(("front",P0),("back",P1)):
        st=len(F)
        for ci,q in enumerate(cells):
            g=[PP[v] for v in q];F.append(g if n=="back" else g[::-1]);O.append(ci)
        bnd.append((n,"wedge",len(cells),st))
    d=f"{c}/constant/polyMesh";os.makedirs(d)
    def wr(n,cls,it):it=list(it);open(f"{d}/{n}","w").write(HDR%(cls,n)+f"{len(it)}\n(\n"+"\n".join(it)+"\n)\n")
    wr("points","vectorField",("(%.10g %.10g %.10g)"%tuple(p) for p in pts));wr("faces","faceList",(f"{len(q)}({' '.join(map(str,q))})" for q in F))
    wr("owner","labelList",map(str,O));wr("neighbour","labelList",map(str,N))
    wr("boundary","polyBoundaryMesh",(f"{n}{{type {t};nFaces {k};startFace {s};}}" for n,t,k,s in bnd))
    ctr=np.array([xy[q].mean(0) for q in cells])*1e3;z=np.where((ctr[:,0]>P['xb1'])&(ctr[:,0]<P['xb2'])&(ctr[:,1]>P['Ri'])&(ctr[:,1]<P['Rop']))[0]
    open(f"{d}/cellZones","w").write(HDR%("regIOobject","cellZones")+f"1\n(\npump{{type cellZone;cellLabels List<label> {len(z)}(\n"+"\n".join(map(str,z))+"\n);}\n)\n")
    np.savez(f"{c}/mesh.npz",zone=z,xy=xy,cells=np.array([q+[-1]*(4-len(q)) for q in cells]))
def w(c,p,cls,body):
    os.makedirs(os.path.dirname(f"{c}/{p}"),exist_ok=True);open(f"{c}/{p}","w").write(HDR%(cls,p.split('/')[-1])+body)
def sh(c,cmd,log):
    return subprocess.run(f"cd {c} && export WM_PROJECT_DIR=/usr/share/openfoam FOAM_ETC=/usr/share/openfoam/etc OMP_NUM_THREADS=1 && {cmd} > {log} 2>&1",shell=True).returncode
def setup(c,P,U,h,it,Q=Q0,grid=True):
    shutil.rmtree(c,ignore_errors=True);os.makedirs(c)
    Aj=math.pi*(P['Rop']**2-P['Ri']**2)*1e-6;Uj=Q/Aj;ux=Uj*P.get('dir',1)
    w(c,"system/controlDict","dictionary",f"application simpleFoam;startFrom latestTime;startTime 0;stopAt endTime;endTime {it};deltaT 1;writeControl timeStep;writeInterval 25;purgeWrite {AVG};writeFormat ascii;writePrecision 8;timeFormat general;runTimeModifiable false;")
    w(c,"system/fvSchemes","dictionary","""ddtSchemes{default steadyState;}gradSchemes{default cellLimited Gauss linear 1;}
divSchemes{default none;div(phi,U) bounded Gauss linearUpwind grad(U);div(phi,k) bounded Gauss limitedLinear 1;div(phi,omega) bounded Gauss limitedLinear 1;div((nuEff*dev2(T(grad(U))))) Gauss linear;}
laplacianSchemes{default Gauss linear limited 0.5;}interpolationSchemes{default linear;}snGradSchemes{default limited 0.5;}wallDist{method meshWave;}""")
    w(c,"system/fvSolution","dictionary",("""solvers{p{solver GAMG;smoother GaussSeidel;tolerance 1e-8;relTol 0.05;}"(U|k|omega)"{solver smoothSolver;smoother symGaussSeidel;tolerance 1e-9;relTol 0.1;}}
SIMPLE{consistent yes;nNonOrthogonalCorrectors 1;residualControl{p 5e-6;U 3e-7;}}relaxationFactors{fields{p %g;}equations{U %g;k %g;omega %g;}}""")%(*RELAX,RELAX[2]))
    w(c,"constant/fvOptions","dictionary",f"pump{{type meanVelocityForce;active yes;meanVelocityForceCoeffs{{selectionMode cellZone;cellZone pump;fields (U);Ubar ({ux} 0 0);relaxation 0.5;}}}}")
    w(c,"constant/transportProperties","dictionary","transportModel Newtonian;nu 1e-6;")
    w(c,"constant/turbulenceProperties","dictionary","simulationType RAS;RAS{RASModel kOmegaSST;turbulence on;printCoeffs off;}")
    k0=1.5*(.02*max(U,.1))**2;o0=k0/1e-5
    wed='"(front|back)"{type wedge;}';wl='"(bore|inside|outside)"'
    w(c,"0/U","volVectorField",f"""dimensions [0 1 -1 0 0 0 0];internalField uniform ({U} 0 0);boundaryField{{{wed}
inlet{{type fixedValue;value uniform ({U} 0 0);}}far{{type slip;}}outlet{{type pressureInletOutletVelocity;value uniform ({U} 0 0);}}{wl}{{type noSlip;}}}}""")
    w(c,"0/p","volScalarField",f"""dimensions [0 2 -2 0 0 0 0];internalField uniform 0;boundaryField{{{wed}outlet{{type fixedValue;value uniform 0;}}far{{type slip;}}inlet{{type zeroGradient;}}{wl}{{type zeroGradient;}}}}""")
    for n,v0,wf in(("k",k0,"kqRWallFunction"),("omega",o0,"omegaWallFunction")):
        dim="[0 2 -2 0 0 0 0]" if n=="k" else "[0 0 -1 0 0 0 0]"
        w(c,"0/"+n,"volScalarField",f"""dimensions {dim};internalField uniform {v0};boundaryField{{{wed}inlet{{type fixedValue;value uniform {v0};}}far{{type slip;}}outlet{{type inletOutlet;inletValue uniform {v0};value uniform {v0};}}{wl}{{type {wf};value uniform {v0};}}}}""")
    w(c,"0/nut","volScalarField",f"""dimensions [0 2 -1 0 0 0 0];internalField uniform 0;boundaryField{{{wed}"(inlet|far|outlet)"{{type calculated;value uniform 0;}}{wl}{{type nutUSpaldingWallFunction;value uniform 0;}}}}""")
    if grid:polymesh(c,P,*mesh(P,h))
def nums(t,vec):
    a=np.array(t.replace('(',' ').replace(')',' ').split(),float);return a.reshape(-1,3) if vec else a
class Case:
    def __init__(s,c):
        s.c=c;d=f"{c}/constant/polyMesh/";rd=lambda q:open(q).read()
        def lst(n):
            t=rd(d+n);i=t.index('(',t.index('}'));return t[i+1:t.rindex(')')]
        s.pts=nums(lst("points"),1);s.own=np.array(lst("owner").split(),int);s.nb=np.array(lst("neighbour").split(),int)
        fc=[x.split('(')[1].split() for x in lst("faces").split(')') if '(' in x];s.b={m[0]:(int(m[1]),int(m[2])) for m in re.findall(r"(\w+)\s*\{[^}]*?nFaces\s+(\d+);\s*startFace\s+(\d+);",rd(d+"boundary"))}
        n=np.array([len(q) for q in fc]);m=max(4,n.max());F=np.array([q+q[-1:]*(m-len(q)) for q in fc],int);p=s.pts[F];q=(p*(np.arange(m)<n[:,None])[...,None]).sum(1)/n[:,None]
        cr=np.cross(p-q[:,None],np.roll(p,-1,1)-q[:,None])/2;W=np.linalg.norm(cr,axis=2);s.Sf=cr.sum(1);s.Cf=(((p+np.roll(p,-1,1)+q[:,None])/3)*W[...,None]).sum(1)/np.maximum(W.sum(1),1e-30)[:,None]
        s.nc=int(max(s.own.max(),s.nb.max()))+1;A=np.linalg.norm(s.Sf,axis=1);cn=np.zeros(s.nc);cc=np.zeros((s.nc,3))
        for o,ii in((s.own,slice(None)),(s.nb,slice(0,len(s.nb)))):np.add.at(cc,o,(s.Cf*A[:,None])[ii]);np.add.at(cn,o,A[ii])
        s.Cc=cc/cn[:,None]
    def vol(s):
        f=(s.Cf*s.Sf).sum(1)/3;V=np.zeros(s.nc);np.add.at(V,s.own,f);np.add.at(V,s.nb,-f[:len(s.nb)]);return V
    def times(s):return sorted((t for t in os.listdir(s.c) if re.fullmatch(r"[\d.]+",t) and t!="0"),key=float)
    def field(s,t,n):
        x=open(f"{s.c}/{t}/{n}").read();vec='volVector' in x;i=x.index("internalField");j=x.index("boundaryField")
        def par(b,N):
            m=re.search(r"nonuniform\s+List<\w+>\s*\d*\s*\(",b)
            if m:return nums(b[m.end():b.rindex(')')],vec)
            return np.repeat(nums(re.search(r"uniform\s+(.+?);",b)[1],vec),N,0)
        I=par(x[i:j],s.nc);B={}
        for n0,(k,st) in s.b.items():
            m=re.search(r"\n\s*%s\s*\{(.*?)\n\s*\}"%n0,x[j:],re.S);v=None
            z=re.search(r"(?<![A-Za-z])value\s+(.*?;)",m[1],re.S) if m else None
            if z:v=par("internalField "+z[1],k) if 'nonuniform' in z[1] else np.repeat(nums(z[1].replace('uniform','').strip(' ;'),vec),k,0)
            B[n0]=I[s.own[st:st+k]] if v is None else v
        return I,B
def result(c,P,U,Q=Q0,sectors=72,extra=()):
    """push = force the pumps put on the water minus drag of every wetted wall. It is checked against the wake and inlet far away.
    Water power = pump pressure rise x flow, so losses in the intake, ducts and slot are all paid for."""
    C=Case(c);R=[];M=1000*sectors;z=np.load(c+"/mesh.npz")["zone"];V=C.vol()
    for t in C.times():
        p,_=C.field(t,"p");u,ub=C.field(t,"U");nt,nb=C.field(t,"nut");W={};fr=0
        for n in (*WALLS,*extra):
            k,st=C.b[n];Sf=C.Sf[st:st+k];A=np.linalg.norm(Sf,axis=1);nn=Sf/A[:,None];o=C.own[st:st+k]
            d=np.abs(((C.Cf[st:st+k]-C.Cc[o])*nn).sum(1));ut=u[o]-(u[o]*nn).sum(1)[:,None]*nn
            fv=(((1e-6+nb[n])/d)[:,None]*ut*A[:,None]).sum(0)[0];W[n]=-((p[o]*Sf[:,0]).sum()+fv)*M;fr+=fv*M
        far=0
        for n in("inlet","outlet"):
            k,st=C.b[n];Sf=C.Sf[st:st+k];o=C.own[st:st+k];far+=((ub[n]*Sf).sum(1)*(ub[n][:,0]-U)+(p[o]*Sf[:,0] if n=="inlet" else 0)).sum()*M
        g=float(re.search(r"gradient\s+([-+.\deE]+)",open(f"{c}/{t}/uniform/pumpProperties").read())[1])     # m/s2, along the pump axis
        F=g*V[z].sum()*M*P.get('dir',1);Pw=g*(u[z][:,0]*V[z]).sum()*P.get('dir',1)*M
        R.append((float(t),F+sum(W.values()),Pw,W,fr,far,F,float(p.min()*1000)))
    a=np.array([[r[1],r[2],r[5]] for r in R]);m=np.median(a,0);sp=a.std(0);r=R[-1]
    return dict(U=U,Q=Q,T=float(m[0]),Pw=float(m[1]),far=float(m[2]),spreadT=float(sp[0]/max(abs(m[0]),10)),spreadP=float(sp[1]/m[1]),hist=[round(x,2) for x in a[:,0]],histP=[round(x,1) for x in a[:,1]],histfar=[round(x,1) for x in a[:,2]],wall={k:round(float(v),3) for k,v in r[3].items()},pump_force=round(r[6],3),friction=round(float(r[4]),3),pmin=round(r[7],1),cells=int(C.nc),its=r[0])
if __name__=="__main__":
    c,p,U=sys.argv[1],json.loads(sys.argv[2]),float(sys.argv[3]);h=float(sys.argv[4]) if len(sys.argv)>4 else 1.3;it=int(sys.argv[5]) if len(sys.argv)>5 else 1000
    t0=time.time();P=make(p);six=6 if p.get('kind')=='tube' else 1;setup(c,P,U,h,it,Q0/six);t1=time.time();rc=sh(c,"simpleFoam","log.s");r=result(c,P,U,sectors=72*six)      # a tube run is one of six tubes; the numbers are for all six
    r.update(rc=rc,p=p,h=h,tmesh=round(t1-t0),tsolve=round(time.time()-t1));json.dump(r,open(c+"/res.json","w"));print(os.path.basename(c),json.dumps(r))
