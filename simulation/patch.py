s=open('run2d.py').read()
# 1 controlDict without function objects
a=s.index("\nfunctions{{ forces");b=s.index('    w(c,"system/fvSchemes"')
s=s[:a]+'""")\n'+s[b:]
s=s.replace("writeInterval {it};purgeWrite 1;writeFormat binary;","writeInterval {max(50,it//10)};purgeWrite 3;writeFormat ascii;")
# 2 mesh: 2d only, own polyMesh writer
a=s.index("    e=gmsh.model.geo.extrude");b=s.index("HDR=")
s=s[:a]+'''    gmsh.model.mesh.generate(2)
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
    wr("points","vectorField",f"{len(pts)}\\n(\\n"+"\\n".join("(%.10g %.10g %.10g)"%tuple(p) for p in pts)+"\\n)\\n")
    wr("faces","faceList",f"{len(F)}\\n(\\n"+"\\n".join(f"{len(f)}({' '.join(map(str,f))})" for f in F)+"\\n)\\n")
    wr("owner","labelList",f"{len(O)}\\n(\\n"+"\\n".join(map(str,O))+"\\n)\\n")
    wr("neighbour","labelList",f"{len(N)}\\n(\\n"+"\\n".join(map(str,N))+"\\n)\\n")
    wr("boundary","polyBoundaryMesh",f"{len(bnd)}\\n(\\n"+"".join(f"{n}{{type {t};nFaces {k};startFace {s};}}\\n" for n,t,k,s in bnd)+")\\n")
    np.savez(f"{c}/mesh.npz",xy=xy,cells=np.array([q+[-1]*(4-len(q)) for q in cells]))
'''+s[b:]
a=s.index('    w(c,"system/extrudeMeshDict"');b=s.index("    kj=1.5*")
s=s[:a]+'    polymesh(c,*mesh(P,None,h))\n'+s[b:]
s=s.replace("axis{type empty;}","")
# 3 own post-processing
a=s.index("def last(");b=s.index("if __name__")
s=s[:a]+'''import re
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
        s.b={m[0]:(int(m[1]),int(m[2])) for m in re.findall(r"(\\w+)\\s*\\{[^}]*?nFaces\\s+(\\d+);\\s*startFace\\s+(\\d+);",rd(d+"boundary"))}
        n=len(s.faces);s.Sf=np.zeros((n,3));s.Cf=np.zeros((n,3))
        for i,f in enumerate(s.faces):
            p=s.pts[f];q=p.mean(0);cr=np.cross(p-q,np.roll(p,-1,0)-q)/2;s.Sf[i]=cr.sum(0);w=np.linalg.norm(cr,axis=1);s.Cf[i]=((p+np.roll(p,-1,0)+q)/3*w[:,None]).sum(0)/max(w.sum(),1e-30)
        nc=s.own.max()+1;s.nc=nc;cnt=np.zeros(nc);cc=np.zeros((nc,3));A=np.linalg.norm(s.Sf,axis=1)
        for o,ii in((s.own,slice(None)),(s.nb,slice(0,len(s.nb)))):
            np.add.at(cc,o,(s.Cf*A[:,None])[ii]);np.add.at(cnt,o,A[ii])
        s.Cc=cc/cnt[:,None]
    def times(s):return sorted((t for t in os.listdir(s.c) if re.fullmatch(r"[\\d.]+",t) and t!="0"),key=float)
    def field(s,t,n):
        x=rd(f"{s.c}/{t}/{n}");vec='volVector' in x;i=x.index("internalField");j=x.index("boundaryField")
        def par(b,N):
            m=re.search(r"nonuniform\\s+List<\\w+>\\s*\\d*\\s*\\(",b)
            if m:return nums(b[m.end():b.rindex(')')],vec)
            m=re.search(r"uniform\\s+(.+?);",b);v=nums(m[1],vec);return np.repeat(v,N,0)
        I=par(x[i:j],s.nc);B={}
        for n0,(k,st) in s.b.items():
            m=re.search(r"\\n\\s*%s\\s*\\{(.*?)\\n\\s*\\}"%n0,x[j:],re.S);v=None
            if m:
                q=m[1];z=re.search(r"(?<![A-Za-z])value\\s+(.*?;)",q,re.S)
                if z:v=par("internalField "+z[1],k) if 'nonuniform' in z[1] else np.repeat(nums(z[1].replace('uniform','').strip(' ;'),vec),k,0)
            B[n0]=I[s.own[st:st+k]] if v is None else v
        return I,B
def result(c,P,Q,U,mult=72,walls=WALLS):
    C=Case(c);res=[]
    for t in C.times():
        p,pb=C.field(t,"p");u,ub=C.field(t,"U");_,nb=C.field(t,"nut");w={};visc=0
        for n in walls:
            k,st=C.b[n]
            if k==0:continue
            Sf=C.Sf[st:st+k];A=np.linalg.norm(Sf,axis=1);nn=Sf/A[:,None];o=C.own[st:st+k]
            d=np.abs(((C.Cf[st:st+k]-C.Cc[o])*nn).sum(1));ut=u[o]-(u[o]*nn).sum(1)[:,None]*nn
            tau=((1e-6+nb[n])/d)[:,None]*ut
            fp=(p[o][:,None]*Sf).sum(0)[0];fv=(tau*A[:,None]).sum(0)[0];w[n]=-(fp+fv)*1000*mult;visc+=fv*1000*mult
        ent=0;out={}
        for n in("jet","suction"):
            k,st=C.b[n];Sf=C.Sf[st:st+k];o=C.own[st:st+k];A=np.linalg.norm(Sf,axis=1);phi=(ub[n]*Sf).sum(1)
            pn=(p[o]*Sf[:,0]).sum()*1000*mult;mo=(phi*ub[n][:,0]).sum()*1000*mult;ent+=pn+mo
            out[n]=dict(pav=float((p[o]*A).sum()/A.sum()*1000),q=float(phi.sum()*mult))
        res.append((float(t),sum(w.values())-ent,(out['jet']['pav']-out['suction']['pav']),w,visc,out))
    t,T,dp,w,visc,out=res[-1]
    # bore through-flow at slot station
    return dict(Q=Q,U=U,T=T,hist=[round(r[1],2) for r in res],head=dp/9810,Phyd=dp*Q,wall={k:float(v) for k,v in w.items()},visc=visc,ppl=out,cells=int(C.nc),its=t,pmin=float(p.min()*1000))
'''+s[b:]
s=s.replace("k not in('kw','pmin')","k not in('kw','ppl')")
open('run2d.py','w').write(s)
