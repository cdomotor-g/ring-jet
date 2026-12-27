"""3D check of a finished 2D run: sweeps its mesh through 30 degrees (one twelfth of the motor) and blocks the pump ring down to six separate round
34 mm pumps, so the jets start as six blobs, not a perfect ring. Starts from the 2D flow. usage: solve3d.py CASE2D CASE3D [iterations=400] [cores=4]"""
import sys,json,time,os,shutil,numpy as np
from solve import *
import solve
TH=np.radians([0,2,4,6,8,10,12.5,15.5,19,24,30]);RH=17.
def poly3(c,P,xy,cells,ed):
    nl=len(TH)-1;used=np.unique(np.concatenate([np.array(q) for q in cells]));on=np.abs(xy[:,1])<1e-9;ID=-np.ones((nl+1,len(xy)),int);pts=[]
    for i in used:
        x,r=xy[i]
        for j,t in enumerate(TH):
            if on[i] and j:ID[j,i]=ID[0,i]
            else:ID[j,i]=len(pts);pts.append((x,r*np.cos(t),r*np.sin(t)))
    for q in cells:
        p=xy[q]
        if np.sum(p[:,0]*np.roll(p[:,1],-1)-np.roll(p[:,0],-1)*p[:,1])<0:q.reverse()
    n2=len(cells);ctr=np.array([xy[q].mean(0) for q in cells])*1e3;tm=(TH[1:]+TH[:-1])/2
    inp=(ctr[:,0]>P['xb1'])&(ctr[:,0]<P['xb2'])&(ctr[:,1]>P['Ri'])&(ctr[:,1]<P['Rop']);rc=(P['Ri']+P['Rop'])/2
    d=np.hypot(ctr[None,:,1]*np.cos(tm)[:,None]-rc,ctr[None,:,1]*np.sin(tm)[:,None]);keep=~(inp[None]&(d>RH));num=np.where(keep,np.cumsum(keep).reshape(keep.shape)-1,-1);zone=num[keep&inp[None]]
    own={};nei={};dr={}
    for ci,q in enumerate(cells):
        for a,b in zip(q,q[1:]+q[:1]):
            k=(a,b) if a<b else (b,a)
            if k in own:nei[k]=ci
            else:own[k]=ci;dr[k]=(a,b)
    I=[];B={n:[] for n in("inlet","outlet","far","bore","inside","outside","front","back")}
    def add(f,o,n,name):
        g=[]
        for v in f:
            if v not in g:g.append(v)
        if len(g)<3:return
        if o<0 and n<0:return
        if o<0:o,n,g=n,-1,g[::-1]
        if n<0:B[name].append((o,g))
        elif o<n:I.append((o,n,g))
        else:I.append((n,o,g[::-1]))
    for k in own:
        a,b=dr[k]
        for j in range(nl):
            f=(ID[j,a],ID[j,b],ID[j+1,b],ID[j+1,a]);o=num[j,own[k]]
            add(f,o,num[j,nei[k]] if k in nei else -1,ed.get(k,"inside") if k not in nei else "inside")
    for ci,q in enumerate(cells):
        for j in range(nl+1):
            f=[ID[j,v] for v in q]                                       # normal points to larger angle
            lo=num[j-1,ci] if j else -1;hi=num[j,ci] if j<nl else -1
            if j==0:add(f[::-1],hi,-1,"front")
            elif j==nl:add(f,lo,-1,"back")
            else:add(f,lo,hi,"inside")
    I.sort(key=lambda t:(t[0],t[1]));F=[t[2] for t in I];O=[t[0] for t in I];N=[t[1] for t in I];bnd=[]
    for n,l in B.items():
        bnd.append((n,"wall" if n in WALLS else "symmetry" if n in("front","back") else "patch",len(l),len(F)));F+=[t[1] for t in l];O+=[t[0] for t in l]
    d=f"{c}/constant/polyMesh";shutil.rmtree(d,ignore_errors=True);os.makedirs(d)
    def wr(n,cls,it):it=list(it);open(f"{d}/{n}","w").write(HDR%(cls,n)+f"{len(it)}\n(\n"+"\n".join(it)+"\n)\n")
    wr("points","vectorField",("(%.10g %.10g %.10g)"%tuple(p) for p in pts));wr("faces","faceList",(f"{len(q)}({' '.join(map(str,q))})" for q in F));wr("owner","labelList",map(str,O));wr("neighbour","labelList",map(str,N))
    wr("boundary","polyBoundaryMesh",(f"{n}{{type {t};nFaces {k};startFace {s};}}" for n,t,k,s in bnd))
    open(f"{d}/cellZones","w").write(HDR%("regIOobject","cellZones")+f"1\n(\npump{{type cellZone;cellLabels List<label> {len(zone)}(\n"+"\n".join(map(str,zone))+"\n);}\n)\n")
    np.savez(f"{c}/mesh.npz",zone=zone,xy=xy,cells=np.array([q+[-1]*(4-len(q)) for q in cells]),keep=keep,th=TH);return keep,tm
def edges(C,xy,cells):
    """which outside edge belongs to which surface, read back from the 2D mesh"""
    from scipy.spatial import cKDTree
    pt=[];nm=[]
    for n,(k,st) in C.b.items():
        if n in("front","back"):continue
        q=C.Cf[st:st+k];pt+=np.c_[q[:,0],np.hypot(q[:,1],q[:,2])].tolist();nm+=[n]*k
    T=cKDTree(np.array(pt));cnt={}
    for q in cells:
        for a,b in zip(q,q[1:]+q[:1]):k=(a,b) if a<b else (b,a);cnt[k]=cnt.get(k,0)+1
    E=[k for k in cnt if cnt[k]==1];_,i=T.query(np.array([(xy[a]+xy[b])/2*[1,np.cos(np.radians(2.5))] for a,b in E]));return{k:nm[j] for k,j in zip(E,i)}
if __name__=="__main__":
    a,c=sys.argv[1:3];it=int(sys.argv[3]) if len(sys.argv)>3 else 400;n=int(sys.argv[4]) if len(sys.argv)>4 else 4
    r=json.load(open(a+"/res.json"));p,U=r['p'],r['U'];P=make(p);t0=time.time();solve.AVG=6
    setup(c,P,U,r["h"],it,grid=False);z=np.load(a+"/mesh.npz")
    C2=Case(a);xy=z['xy'];cells=[[int(v) for v in q if v>=0] for q in z['cells']];ed=edges(C2,xy,cells)
    keep,tm=poly3(c,P,xy,cells,ed);C3=Case(c);V=C3.vol();zn=np.load(c+"/mesh.npz")['zone'];Af=V[zn].sum()/((P['xb2']-P['xb1'])*1e-3)*12;ub=Q0/Af*P.get('dir',1)
    f=open(c+"/constant/fvOptions").read();open(c+"/constant/fvOptions","w").write(re.sub(r"Ubar \([^)]*\)",f"Ubar ({ub} 0 0)",f))
    f=open(c+"/system/fvSchemes").read();open(c+"/system/fvSchemes","w").write(f.replace("Gauss linear 1;}\n","Gauss linear 1;grad(p) Gauss linear;}\n",1))    # a limited pressure slope loses push at the pump edges on this coarser mesh
    f=open(c+"/system/controlDict").read();open(c+"/system/controlDict","w").write(f.replace("writeInterval 25","writeInterval 30"))
    t=C2.times()[-1]
    for nm in("U","p","k","omega","nut"):
        v,_=C2.field(t,nm)
        if nm=="U":
            W=np.stack([np.c_[v[:,0],v[:,1]*np.cos(q),v[:,1]*np.sin(q)] for q in tm])[keep];b="List<vector> %d\n(\n"%len(W)+"\n".join("(%.6g %.6g %.6g)"%tuple(q) for q in W)
        else:W=np.stack([v]*len(tm))[keep];b="List<scalar> %d\n(\n"%len(W)+"\n".join("%.6g"%q for q in W)
        g=open(f"{c}/0/{nm}").read().replace("type wedge;","type symmetry;");g=re.sub(r"internalField uniform [^;]*;",lambda m:"internalField nonuniform "+b+"\n);",g,count=1);open(f"{c}/0/{nm}","w").write(g)
    w(c,"system/decomposeParDict","dictionary",f"numberOfSubdomains {n};method scotch;")
    print("cells",C3.nc,"pump speed %.2f"%ub,"built in %.0f s"%(time.time()-t0),flush=True);t1=time.time()
    if n>1:rc=sh(c,f"decomposePar > log.d 2>&1 && mpirun --allow-run-as-root --oversubscribe -np {n} simpleFoam -parallel > log.s 2>&1 && reconstructPar","log.r")
    else:rc=sh(c,"simpleFoam","log.s")
    if n>1:
        for q in os.listdir(c):
            if re.fullmatch(r"\d+",q) and q!="0":
                os.makedirs(f"{c}/{q}/uniform",exist_ok=True);shutil.copy(f"{c}/processor0/{q}/uniform/pumpProperties",f"{c}/{q}/uniform/pumpProperties")
        for i in range(n):shutil.rmtree(f"{c}/processor{i}")
    R=result(c,P,U,sectors=12);R.update(rc=rc,p=p,three_d=True,two_d=dict(T=r['T'],Pw=r['Pw']),tsolve=round(time.time()-t1));json.dump(R,open(c+"/res.json","w"));print(json.dumps({k:R[k] for k in("U","T","far","Pw","hist","histP","cells","tsolve","two_d")}))
