"""The whole motor in 3D with real pump passages: open water swept from the 2D mesh through 30 degrees (one twelfth), joined to the passage mesh of
passage.py at the front opening and just before the slit. usage: ring.py OUT MOUTH '{"s":12}' SPEED CASE2D [h=1.6] [iterations=300]"""
import sys;from foam import *;import duct,passage,shape
from scipy.spatial import cKDTree
def outer2d(p,h):
    """2D mesh of the water with the pump channel cut off: patches din at the front opening, dout just before the slit"""
    P=shape.make(p);W=duct.Path(p);L=P['loops'][0];o=[];f=lambda a,b,x:np.array([[x,b(x)]]);x0,x1=W.x0,W.x1
    for n,q,fl in L:
        q=np.asarray(q)
        if n=="jet":o.append(("dout",np.array([[x1,W.rin(x1)],[x1,W.rout(x1)]]),2));continue
        if n=="suction":o.append(("din",np.array([[x0,W.rout(x0)],[x0,W.rin(x0)]]),0));continue
        if n=="inside":
            m=(q[:,0]>x0)&(q[:,0]<x1)
            if m.all():continue
            if m.any():
                i=np.where(~m)[0];cut=x0 if q[i,0].max()<=x0 else x1;r=(W.rin if q[:,1].mean()<W.rc else W.rout)(cut);k=q[i];e=np.array([[cut,r]]);q=np.vstack([k,e]) if i[0]==0 else np.vstack([e,k])
        o.append((n,q,fl))
    i=[n for n,_,_ in o].index("dout");k=0                                       # close the loop: each piece starts where the last one ended
    for j in range(len(o)):
        a,b=o[j-1][1],o[j][1];assert np.hypot(*(a[-1]-b[0]))<.05,(j,o[j-1][0],a[-1],o[j][0],b[0]);b[0]=a[-1]
    P=dict(P,loops=[o],ports=("din","dout"));return (*solve.mesh(P,h),P,W)
def sweep(xy,cells,ed,n=13):
    TH=np.linspace(0,np.pi/6,n+1);used=np.unique(np.concatenate([np.array(q) for q in cells]));on=np.abs(xy[:,1])<1e-9;ID=-np.ones((n+1,len(xy)),int);pts=[]
    for i in used:
        for j,t in enumerate(TH):
            if on[i] and j:ID[j,i]=ID[0,i]
            else:ID[j,i]=len(pts);pts.append((xy[i,0],xy[i,1]*np.sin(t),xy[i,1]*np.cos(t)))
    pts=np.array(pts);own={};nei={};dr={};n2=len(cells);ctr=[]
    for ci,q in enumerate(cells):
        for a,b in zip(q,q[1:]+q[:1]):
            k=(a,b) if a<b else (b,a)
            if k in own:nei[k]=ci
            else:own[k]=ci;dr[k]=(a,b)
    F=[];O=[];N=[];nm=[]
    for k in own:
        a,b=dr[k]
        for j in range(n):F.append([ID[j,a],ID[j,b],ID[j+1,b],ID[j+1,a]]);O.append(j*n2+own[k]);N.append(j*n2+nei[k] if k in nei else -1);nm.append(None if k in nei else ed[k])
    for ci,q in enumerate(cells):
        for j in range(n+1):F.append([ID[j,v] for v in q]);O.append(max(j-1,0)*n2+ci);N.append(j*n2+ci if 0<j<n else -1);nm.append(None if 0<j<n else "front" if j==0 else "back")
    cc=np.array([xy[q].mean(0) for q in cells]);tm=(TH[1:]+TH[:-1])/2;cc[:,1]*=np.cos(TH[1]/2);C=np.vstack([np.c_[cc[:,0],cc[:,1]*np.sin(t),cc[:,1]*np.cos(t)] for t in tm]);I=[];B={}      # cc: true middle of each flat-sided cell
    for f,o,m,k in zip(F,O,N,nm):
        g=[]
        for v in f:
            if v not in g:g.append(v)
        if len(g)<3:continue
        p=pts[g];q=p.mean(0);s=np.cross(p-q,np.roll(p,-1,0)-q).sum(0)
        if m>=0 and m<o:o,m=m,o
        if s@(q-C[o])<0:g=g[::-1]
        if m>=0:I.append((o,m,g))
        else:B.setdefault(k,([],[]));B[k][0].append(o);B[k][1].append(g)
    I.sort(key=lambda t:t[:2]);return dict(p=pts,nc=n2*n,I=(np.array([t[0] for t in I]),np.array([t[1] for t in I]),[t[2] for t in I]),B=B,zone=np.array([],int))
def read(c):
    C=Case(c);t=open(c+"/constant/polyMesh/faces").read();i=t.index('(',t.index('}'));f=[[int(v) for v in x.split('(')[1].split()] for x in t[i+1:t.rindex(')')].split(')') if '(' in x];n=len(C.nb)
    return dict(p=C.pts,nc=C.nc,I=(C.own[:n],C.nb,f[:n]),B={k:(C.own[s:s+m],f[s:s+m]) for k,(m,s) in C.b.items() if m},zone=passage.pumpzone(C)),C
def ami(a):return f'cyclicAMI;neighbourPatch {a};transform noOrdering;lowWeightCorrection 0.2'
def case(c,name,p,U,c2,h,it):
    shutil.rmtree(c,ignore_errors=True);os.makedirs(c);t0=time.time();fluid(c+"/duct",1.,1,None,{});_,rc=passage.mesh(c+"/duct",p,name,h);assert rc==0
    D,Cd=read(c+"/duct");D['B']['din_p']=D['B'].pop('din');D['B']['dout_p']=D['B'].pop('dout');xy,cells,ed,P,W=outer2d(p,1.7*h/1.6)
    for q in cells:
        a=xy[q]
        if np.sum(a[:,0]*np.roll(a[:,1],-1)-np.roll(a[:,0],-1)*a[:,1])<0:q.reverse()
    E=sweep(xy,cells,ed);T=dict(front="symmetry",back="symmetry",inlet="patch",outlet="patch",far="patch",din=ami("din_p"),din_p=ami("din"),dout=ami("dout_p"),dout_p=ami("dout"));write_mesh(c,[E,D],T)
    C=Case(c);V=C.vol();assert V.min()>0,(V.min(),(V<=0).sum());z=np.load(c+"/mesh.npz")["zone"];k,st=Cd.b['din'];q=Q0/12;L=(duct.XP2-duct.XP1)*1e-3;ub=q/(V[z].sum()/L)
    k0=1.5*(.02*max(U,.1))**2;wf=lambda a:(a,"type zeroGradient;")
    cyc="type cyclicAMI;value $internalField;"
    fluid(c,U,it,ub,{"front|back":("","",SYM),"inlet":(f"type fixedValue;value uniform ({U} 0 0);","type zeroGradient;","in"),"far":("type slip;","type slip;","out"),"outlet":(f"type pressureInletOutletVelocity;value uniform ({U} 0 0);","type fixedValue;value uniform 0;","out"),"bore|inside|outside|duct|mouth|hub":NOSLIP,"din|dout|din_p|dout_p":("","",'type cyclicAMI;')},k0=k0,wi=20,keep=8,relax=(.4,.7,.5))
    C2=Case(c2);t=C2.times()[-1];g=C2.Cc;tr=cKDTree(np.c_[g[:,0],np.hypot(g[:,1],g[:,2])]);n0=E['nc'];x=C.Cc;r=np.hypot(x[:,1],x[:,2]);_,i=tr.query(np.c_[x[:,0],r])   # start from the 2D flow
    for n in("U","p","k","omega","nut"):
        v,_=C2.field(t,n);v=v[i]
        if n=="U":
            v=np.c_[v[:,0],v[:,1]*x[:,1]/r,v[:,1]*x[:,2]/r];A=np.interp(x[n0:,0]*1e3,[W.x0,90,107,139,180,W.x1-40,W.x1],[1,1,0,0,1,1,1.]);v[n0:,0]=A*v[n0:,0]+(1-A)*ub;v[n0:,1:]*=A[:,None]
        s=open(f"{c}/0/{n}").read();s=re.sub(r"internalField uniform [^;]*;",lambda m:"internalField "+nonuni(v)+";",s,count=1);open(f"{c}/0/{n}","w").write(s)
    return P,C,round(time.time()-t0),ub
if __name__=="__main__":
    c,n=sys.argv[1:3];p=json.loads(sys.argv[3]);U=float(sys.argv[4]);c2=sys.argv[5];h=float(sys.argv[6]) if len(sys.argv)>6 else 1.6;it=int(sys.argv[7]) if len(sys.argv)>7 else 300
    P,C,tm,ub=case(c,n,p,U,c2,h,it);print("cells",C.nc,"built in",tm,"s",flush=True);t1=time.time();rc=sh(c,"simpleFoam","log.s")
    r=solve.result(c,P,U,sectors=12,extra=("duct","mouth","hub"));f=C.b
    r.update(rc=rc,mouth=n,p=p,h=h,tmesh=tm,tsolve=round(time.time()-t1));json.dump(r,open(c+"/res.json","w"));print(json.dumps(r),flush=True)
