import gmsh,os,subprocess,sys,json,numpy as np,shutil,math
from geo import profile
G=dict(X0=-1.5,X1=3.5,R=1.3)
def mesh(P,path,h=1.0):
    """h: refinement factor (1 = base)"""
    gmsh.initialize();gmsh.option.setNumber("General.Terminal",0);m=gmsh.model.geo;mm=1e-3
    def pt(p,l=.01):return m.addPoint(p[0]*mm,p[1]*mm,0,l)
    a,b,c,d=P["inner_front"],P["inner_rear"],P["outer_front"],P["outer_rear"]
    corners=dict()
    def key(p):return (round(p[0],4),round(p[1],4))
    def P_(p):
        k=key(p)
        if k not in corners:corners[k]=pt(p)
        return corners[k]
    def spl(arr):
        ids=[P_(q) for q in arr]
        return m.addSpline(ids) if len(ids)>2 else m.addLine(*ids)
    walls=[];nb=len(b)-3 # b: patch pt, nozzle pts, (xj,Rb),(Lnose,Rb)
    n=len(a);
    # inner lip : bore bell (26), slit side
    L={}
    L['bell']=spl(a[:26]);L['slitin']=spl(a[25:-1]);L['s2']=m.addLine(P_(a[-2]),P_(a[-1]))
    noz=b[1:-2];L['pi']=m.addLine(P_(b[0]),P_(noz[0]));L['nozi']=spl(noz)
    L['lip']=m.addLine(P_(noz[-1]),P_(b[-2]));L['bore']=m.addLine(P_(b[-1]),P_(b[-2]))
    L['co0']=m.addLine(P_(c[0]),P_(c[1]));L['co1']=spl(c[1:36]);L['cowl']=spl(c[35:])
    j=d[1:25];L['po']=m.addLine(P_(d[0]),P_(j[0]));L['nozo']=spl(j);L['mix']=m.addLine(P_(j[-1]),P_(d[25]))
    L['te']=m.addLine(P_(d[25]),P_(d[26]));L['tail']=spl(d[26:]);L['hull']=m.addLine(P_(c[-1]),P_(d[-1]))
    suc=m.addLine(P_(a[-1]),P_(c[0]));jet=m.addLine(P_(b[0]),P_(d[0]))
    loop=[-L['s2'],-L['slitin'],-L['bell'],L['bore'],-L['lip'],-L['nozi'],-L['pi'],jet,L['po'],L['nozo'],L['mix'],L['te'],L['tail'],-L['hull'],-L['cowl'],-L['co1'],-L['co0'],-suc]
    p0=m.addPoint(G['X0'],0,0,.08);p1=m.addPoint(G['X1'],0,0,.05);p2=m.addPoint(G['X1'],G['R'],0,.1);p3=m.addPoint(G['X0'],G['R'],0,.1)
    ax=m.addLine(p0,p1);ou=m.addLine(p1,p2);tp=m.addLine(p2,p3);il=m.addLine(p3,p0)
    s=m.addPlaneSurface([m.addCurveLoop([ax,ou,tp,il]),m.addCurveLoop(loop)]);m.synchronize()
    W=list(L.values());f=gmsh.model.mesh.field
    def dist(cs,s0,s1,d0,d1):
        i=f.add("Distance");f.setNumbers(i,"CurvesList",cs);f.setNumber(i,"Sampling",400)
        t=f.add("Threshold");f.setNumber(t,"InField",i);f.setNumber(t,"SizeMin",s0*h*1e-3);f.setNumber(t,"SizeMax",s1*h*1e-3);f.setNumber(t,"DistMin",d0*1e-3);f.setNumber(t,"DistMax",d1*1e-3);return t
    slot=max(.18,(P['Rm']-P['rs'])/14)
    F=[dist(W,1.4,100,2,1000),dist([L['nozi'],L['nozo'],L['lip']],min(slot,1.0),100,3,900),dist([L['mix'],L['te']],min(.9,slot*2),100,4,900)]
    def box(x0,x1,r1,s,th=.3):
        i=f.add("Box");f.setNumber(i,"VIn",s*h*1e-3);f.setNumber(i,"VOut",.1);f.setNumber(i,"XMin",x0*1e-3);f.setNumber(i,"XMax",x1*1e-3);f.setNumber(i,"YMin",-1);f.setNumber(i,"YMax",r1*1e-3);f.setNumber(i,"Thickness",th);return i
    F+=[box(-60,P['xe']+250,160,4),box(P['xj'],P['xe']+20,P['Rm'],1.8,.4),box(P['xe'],P['xe']+1500,280,12,.8)]
    q=f.add("Min");f.setNumbers(q,"FieldsList",F);f.setAsBackgroundMesh(q)
    bl=f.add("BoundaryLayer");f.setNumbers(bl,"CurvesList",W);f.setNumber(bl,"Size",.10e-3*h);f.setNumber(bl,"Ratio",1.35);f.setNumber(bl,"Thickness",min(1.6,.3*(P['Rm']-P['rs']))*1e-3);f.setNumber(bl,"Quads",1)
    fans=[corners[key(x)] for x in (b[-2],noz[-1],d[25],d[26])];f.setNumbers(bl,"FanPointsList",fans);f.setNumbers(bl,"FanPointsSizesList",[7]*4)
    f.setAsBoundaryLayer(bl)
    for o in("MeshSizeExtendFromBoundary","MeshSizeFromPoints"):gmsh.option.setNumber("Mesh."+o,0)
    gmsh.option.setNumber("Mesh.Algorithm",6);gmsh.option.setNumber("Mesh.MshFileVersion",2.2)
    gmsh.model.mesh.generate(2)
    tags,co,_=gmsh.model.mesh.getNodes();idx=np.zeros(int(tags.max())+1,int);idx[tags.astype(int)]=np.arange(len(tags));xy=co.reshape(-1,3)[:,:2]
    cells=[]
    et,_,en=gmsh.model.mesh.getElements(2)
    for t,n in zip(et,en):
        k={2:3,3:4}[t];cells+=[list(q) for q in idx[n.astype(int)].reshape(-1,k)]
    names=dict(axis=[ax],outlet=[ou],far=[tp],inlet=[il],suction=[suc],jet=[jet])
    groups=dict(bore=['bell','bore','lip','mix','te'],inside=['slitin','s2','pi','nozi','co0','co1','po','nozo'],outside=['cowl','hull','tail'])
    for n,ks in groups.items():names[n]=[L[k] for k in ks]
    ed={}
    for n,cs in names.items():
        for q in cs:
            t,_,en=gmsh.model.mesh.getElements(1,q)
            for e in idx[en[0].astype(int)].reshape(-1,2):ed[tuple(sorted(e))]=n
    gmsh.finalize();return xy,cells,ed
def polymesh(c,xy,cells,ed):
    """write a 5 degree wedge polyMesh; axis edges collapse"""
    th=np.radians(2.5);used=np.unique(np.concatenate([np.array(q) for q in cells]))
    onax=np.abs(xy[:,1])<1e-9;P0=-np.ones(len(xy),int);P1=P0.copy();pts=[]
    for i in used:
        x,r=xy[i];P0[i]=len(pts);pts.append((x,r*np.cos(th),-r*np.sin(th)))
        if onax[i]:P1[i]=P0[i]
        else:P1[i]=len(pts);pts.append((x,r*np.cos(th),r*np.sin(th)))
    for q in cells:                      # make counter-clockwise in x-r
        p=xy[q];ar=np.sum(p[:,0]*np.roll(p[:,1],-1)-np.roll(p[:,0],-1)*p[:,1])
        if ar<0:q.reverse()
    own={};nei={};dirn={}
    for ci,q in enumerate(cells):
        for a,b in zip(q,q[1:]+q[:1]):
            k=(a,b) if a<b else (b,a)
            if k in own:nei[k]=ci
            else:own[k]=ci;dirn[k]=(a,b)
    def quad(a,b):                       # outward of ccw cell on left: a0 a1 b1 b0 reversed -> check below
        f=[P0[a],P0[b],P1[b],P1[a]];g=[]
        for v in f:
            if v not in g:g.append(v)
        return g
    inte=sorted((k for k in own if k in nei),key=lambda k:(own[k],nei[k]))
    F=[];O=[];N=[]
    for k in inte:F.append(quad(*dirn[k]));O.append(own[k]);N.append(nei[k])
    bnd=[]
    bk={}
    for k in own:
        if k not in nei:bk.setdefault(ed[k],[]).append(k)
    for n in ("inlet","outlet","far","suction","jet","bore","inside","outside"):
        st=len(F)
        for k in bk[n]:F.append(quad(*dirn[k]));O.append(own[k])
        bnd.append((n,"wall" if n in WALLS else "patch",len(F)-st,st))
    for n,PP in(("front",P0),("back",P1)):
        st=len(F)
        for ci,q in enumerate(cells):
            f=[PP[v] for v in q];F.append(f if n=="back" else f[::-1]);O.append(ci)
        bnd.append((n,"wedge",len(cells),st))
    pts=np.array(pts)
    d=f"{c}/constant/polyMesh";os.makedirs(d)
    def wr(n,cls,body):open(f"{d}/{n}","w").write(HDR%(cls,n)+body)
    wr("points","vectorField",f"{len(pts)}\n(\n"+"\n".join("(%.10g %.10g %.10g)"%tuple(p) for p in pts)+"\n)\n")
    wr("faces","faceList",f"{len(F)}\n(\n"+"\n".join(f"{len(f)}({' '.join(map(str,f))})" for f in F)+"\n)\n")
    wr("owner","labelList",f"{len(O)}\n(\n"+"\n".join(map(str,O))+"\n)\n")
    wr("neighbour","labelList",f"{len(N)}\n(\n"+"\n".join(map(str,N))+"\n)\n")
    wr("boundary","polyBoundaryMesh",f"{len(bnd)}\n(\n"+"".join(f"{n}{{type {t};nFaces {k};startFace {s};}}\n" for n,t,k,s in bnd)+")\n")
    np.savez(f"{c}/mesh.npz",xy=xy,cells=np.array([q+[-1]*(4-len(q)) for q in cells]))
HDR='FoamFile{version 2.0;format ascii;class %s;object %s;}\n'
def w(c,p,cls,body):
    os.makedirs(os.path.dirname(f"{c}/{p}"),exist_ok=True);open(f"{c}/{p}","w").write(HDR%(cls,p.split('/')[-1])+body)
def sh(c,cmd,log):
    r=subprocess.run(f"cd {c} && export WM_PROJECT_DIR=/usr/share/openfoam FOAM_ETC=/usr/share/openfoam/etc OMP_NUM_THREADS=1 && {cmd} > {log} 2>&1",shell=True);return r.returncode
WALLS="bore inside outside".split()
def case(c,P,Q,U,h=1.,it=2500):
    shutil.rmtree(c,ignore_errors=True);os.makedirs(c)
    Aj=math.pi*(P['Rop']**2-P['Ri']**2)*1e-6;Uj=Q/Aj;Us=Uj
    w(c,"system/controlDict","dictionary",f"""application simpleFoam;startFrom latestTime;startTime 0;stopAt endTime;endTime {it};deltaT 1;writeControl timeStep;writeInterval {max(50,it//10)};purgeWrite 3;writeFormat ascii;writePrecision 8;timeFormat general;runTimeModifiable false;""")
    w(c,"system/fvSchemes","dictionary","""ddtSchemes{default steadyState;}gradSchemes{default cellLimited Gauss linear 1;}
divSchemes{default none;div(phi,U) bounded Gauss linearUpwind grad(U);div(phi,k) bounded Gauss limitedLinear 1;div(phi,omega) bounded Gauss limitedLinear 1;div((nuEff*dev2(T(grad(U))))) Gauss linear;}
laplacianSchemes{default Gauss linear limited 0.5;}interpolationSchemes{default linear;}snGradSchemes{default limited 0.5;}wallDist{method meshWave;}""")
    w(c,"system/fvSolution","dictionary","""solvers{p{solver GAMG;smoother GaussSeidel;tolerance 1e-8;relTol 0.05;}"(U|k|omega)"{solver smoothSolver;smoother symGaussSeidel;tolerance 1e-9;relTol 0.1;}}
SIMPLE{consistent yes;nNonOrthogonalCorrectors 1;residualControl{p 2e-6;U 1e-7;}}relaxationFactors{fields{p 0.4;}equations{U 0.7;k 0.5;omega 0.5;}}""")
    w(c,"constant/transportProperties","dictionary","transportModel Newtonian;nu 1e-6;")
    w(c,"constant/turbulenceProperties","dictionary","simulationType RAS;RAS{RASModel kOmegaSST;turbulence on;printCoeffs off;}")
    polymesh(c,*mesh(P,None,h))
    kj=1.5*(.05*Uj)**2;oj=kj**.5/(.09**.25*.07*.03);k0=1.5*(.02*max(U,.1))**2;o0=k0/(10*1e-6)
    wed='"(front|back)"{type wedge;}';wl='"(bore|inside|outside)"'
    w(c,"0/U","volVectorField",f"""dimensions [0 1 -1 0 0 0 0];internalField uniform ({U} 0 0);boundaryField{{{wed}
inlet{{type fixedValue;value uniform ({U} 0 0);}}far{{type slip;}}outlet{{type pressureInletOutletVelocity;value uniform ({U} 0 0);}}
jet{{type fixedValue;value uniform ({Uj} 0 0);}}suction{{type flowRateOutletVelocity;volumetricFlowRate {Q/72:.8g};value uniform ({Us} 0 0);}}{wl}{{type noSlip;}}}}""")
    w(c,"0/p","volScalarField",f"""dimensions [0 2 -2 0 0 0 0];internalField uniform 0;boundaryField{{{wed}outlet{{type fixedValue;value uniform 0;}}far{{type slip;}}"(inlet|jet|suction)"{{type zeroGradient;}}{wl}{{type zeroGradient;}}}}""")
    for n,v0,vj,wf in(("k",k0,kj,"kqRWallFunction"),("omega",o0,oj,"omegaWallFunction")):
        dim="[0 2 -2 0 0 0 0]" if n=="k" else "[0 0 -1 0 0 0 0]"
        w(c,"0/"+n,"volScalarField",f"""dimensions {dim};internalField uniform {v0};boundaryField{{{wed}inlet{{type fixedValue;value uniform {v0};}}jet{{type fixedValue;value uniform {vj};}}"(suction)"{{type zeroGradient;}}far{{type slip;}}outlet{{type inletOutlet;inletValue uniform {v0};value uniform {v0};}}{wl}{{type {wf};value uniform {v0};}}}}""")
    w(c,"0/nut","volScalarField",f"""dimensions [0 2 -1 0 0 0 0];internalField uniform 0;boundaryField{{{wed}"(inlet|far|outlet|jet|suction)"{{type calculated;value uniform 0;}}{wl}{{type nutUSpaldingWallFunction;value uniform 0;}}}}""")
    sh(c,"checkMesh","log.c")
    rc=sh(c,"simpleFoam","log.s")
    return rc
import re
def rd(path):return open(path).read()
def nums(t,vec):
    a=np.fromstring(t.replace('(',' ').replace(')',' '),sep=' ');return a.reshape(-1,3) if vec else a
class Case:
    def __init__(s,c):
        s.c=c;d=f"{c}/constant/polyMesh/"
        def lst(n):
            t=rd(d+n);i=t.index('(',t.index('}'));return t[i+1:t.rindex(')')]
        s.pts=nums(lst("points"),1);s.own=np.array(lst("owner").split(),int);s.nb=np.array(lst("neighbour").split(),int)
        s.faces=[list(map(int,x.split('(')[1].split())) for x in lst("faces").split(')') if '(' in x]
        s.b={m[0]:(int(m[1]),int(m[2])) for m in re.findall(r"(\w+)\s*\{[^}]*?nFaces\s+(\d+);\s*startFace\s+(\d+);",rd(d+"boundary"))}
        n=len(s.faces);s.Sf=np.zeros((n,3));s.Cf=np.zeros((n,3))
        for i,f in enumerate(s.faces):
            p=s.pts[f];q=p.mean(0);cr=np.cross(p-q,np.roll(p,-1,0)-q)/2;s.Sf[i]=cr.sum(0);w=np.linalg.norm(cr,axis=1);s.Cf[i]=((p+np.roll(p,-1,0)+q)/3*w[:,None]).sum(0)/max(w.sum(),1e-30)
        nc=s.own.max()+1;s.nc=nc;cnt=np.zeros(nc);cc=np.zeros((nc,3));A=np.linalg.norm(s.Sf,axis=1)
        for o,ii in((s.own,slice(None)),(s.nb,slice(0,len(s.nb)))):
            np.add.at(cc,o,(s.Cf*A[:,None])[ii]);np.add.at(cnt,o,A[ii])
        s.Cc=cc/cnt[:,None]
    def times(s):return sorted((t for t in os.listdir(s.c) if re.fullmatch(r"[\d.]+",t) and t!="0"),key=float)
    def field(s,t,n):
        x=rd(f"{s.c}/{t}/{n}");vec='volVector' in x;i=x.index("internalField");j=x.index("boundaryField")
        def par(b,N):
            m=re.search(r"nonuniform\s+List<\w+>\s*\d*\s*\(",b)
            if m:return nums(b[m.end():b.rindex(')')],vec)
            m=re.search(r"uniform\s+(.+?);",b);v=nums(m[1],vec);return np.repeat(v,N,0)
        I=par(x[i:j],s.nc);B={}
        for n0,(k,st) in s.b.items():
            m=re.search(r"\n\s*%s\s*\{(.*?)\n\s*\}"%n0,x[j:],re.S);v=None
            if m:
                q=m[1];z=re.search(r"(?<![A-Za-z])value\s+(.*?;)",q,re.S)
                if z:v=par("internalField "+z[1],k) if 'nonuniform' in z[1] else np.repeat(nums(z[1].replace('uniform','').strip(' ;'),vec),k,0)
            B[n0]=I[s.own[st:st+k]] if v is None else v
        return I,B
def result(c,P,Q,U,mult=72,walls=WALLS):
    C=Case(c);res=[]
    for t in C.times():
        p,pb=C.field(t,"p");u,ub=C.field(t,"U");nt,nb=C.field(t,"nut");w={};visc=0
        for n in walls:
            k,st=C.b[n]
            if k==0:continue
            Sf=C.Sf[st:st+k];A=np.linalg.norm(Sf,axis=1);nn=Sf/A[:,None];o=C.own[st:st+k]
            d=np.abs(((C.Cf[st:st+k]-C.Cc[o])*nn).sum(1));ut=u[o]-(u[o]*nn).sum(1)[:,None]*nn
            tau=((1e-6+nb[n])/d)[:,None]*ut
            fp=(p[o][:,None]*Sf).sum(0)[0];fv=(tau*A[:,None]).sum(0)[0];w[n]=-(fp+fv)*1000*mult;visc+=fv*1000*mult
        M=0
        for n in("inlet","outlet"):
            k,st=C.b[n];Sf=C.Sf[st:st+k];o=C.own[st:st+k];M+=((ub[n]*Sf).sum(1)*ub[n][:,0]+(p[o]*Sf[:,0] if n=="inlet" else 0)).sum()*1000*mult
        ent=0;out={}
        for n in("jet","suction"):
            k,st=C.b[n];Sf=C.Sf[st:st+k];o=C.own[st:st+k];A=np.linalg.norm(Sf,axis=1);phi=(ub[n]*Sf).sum(1)
            pn=(p[o]*Sf[:,0]).sum()*1000*mult;mo=(phi*ub[n][:,0]).sum()*1000*mult;dd=np.abs(((C.Cf[st:st+k]-C.Cc[o])*Sf).sum(1))/A
            nf=nb[n] if np.any(nb[n]) else nt[o]
            vs=-(2*(1e-6+nf)*(ub[n]-u[o])[:,0]/dd*A).sum()*1000*mult;ent+=pn+mo+vs
            out[n]=dict(pav=float((p[o]*A).sum()/A.sum()*1000),q=float(phi.sum()*mult))
        res.append((float(t),sum(w.values())-ent,(out['jet']['pav']-out['suction']['pav']),w,visc,out,M))
    t,T,dp,w,visc,out,M=res[-1]
    # bore through-flow at slot station
    return dict(Q=Q,U=U,T=T,bal=M,balh=[round(r[6],1) for r in res],hist=[round(r[1],2) for r in res],head=dp/9810,Phyd=dp*Q,wall={k:float(v) for k,v in w.items()},visc=visc,ppl=out,cells=int(C.nc),its=t,pmin=float(p.min()*1000),sheads=[round(r[2]/9810,3) for r in res])
if __name__=="__main__":
    c=sys.argv[1];kw=json.loads(sys.argv[2]);Q=float(sys.argv[3]);U=float(sys.argv[4]);h=float(sys.argv[5]) if len(sys.argv)>5 else 1.;it=int(sys.argv[6]) if len(sys.argv)>6 else 2500
    P=profile(**kw);rc=case(c,P,Q,U,h,it);r=result(c,P,Q,U);r['rc']=rc;r['kw']=kw;r['h']=h
    json.dump(r,open(f"{c}/res.json","w"));print(os.path.basename(c),{k:(round(v,3) if isinstance(v,float) else v) for k,v in r.items() if k not in('kw','ppl')})
