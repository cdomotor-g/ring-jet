"""Plain-jet comparison: one straight-through round pod, same pumps, no ring. usage: pod.py case rn[mm] Q U h it"""
import gmsh,sys,json,os,numpy as np,run2d
from geo import smooth,ell
def profile_pod(rn,Rd=50.,Ro=60.,L=300.,te=1.5):
    lip=ell(25,(72+Rd)/2-3,25,8,270,180,16);
    ins=np.vstack([[[100,Rd]],[[45,Rd]],ell(45,Rd+9,45,9,270,180,20)])     # duct wall forward to tip (0,Rd+9)
    out=np.vstack([ell(60,Rd+9,60,max(Ro+4-Rd-9,1.),180,90,16)])
    ro=out[-1,1]
    tail=smooth(L,rn+te,L-3.2*(ro-rn-te),ro,30)
    noz=smooth(L-70,Rd,L,rn)
    return dict(ins=ins,out=out,tail=tail,noz=noz,Ri=0.,Rop=Rd,xe=L,rn=rn,te=te,Rd=Rd)
def mesh(P,path,h=1.):
    G=run2d.G;gmsh.initialize();gmsh.option.setNumber("General.Terminal",0);m=gmsh.model.geo;C={}
    def pt(p):
        k=(round(p[0],4),round(p[1],4))
        if k not in C:C[k]=m.addPoint(p[0]*1e-3,p[1]*1e-3,0,.01)
        return C[k]
    def spl(a):
        i=[pt(q) for q in a];return m.addSpline(i) if len(i)>2 else m.addLine(*i)
    I,O,T,N=P['ins'],P['out'],P['tail'],P['noz'];x2=140.
    suc=spl([[100,0],[100,P['Rd']]]);i1=spl(I[:2]);i2=spl(I[1:]);o=spl(O);hull=spl([O[-1],T[-1]]);t=spl(T[::-1]);te=spl([T[0],N[-1]]);nz=spl(N[::-1]);du=spl([N[0],[x2,P['Rd']]]);jet=spl([[x2,P['Rd']],[x2,0]])
    a0=m.addPoint(G['X0'],0,0,.08);a1=m.addPoint(G['X1'],0,0,.05);a2=m.addPoint(G['X1'],G['R'],0,.1);a3=m.addPoint(G['X0'],G['R'],0,.1)
    ax0=m.addLine(a0,pt([100,0]));ax1=m.addLine(pt([x2,0]),a1);ou=m.addLine(a1,a2);tp=m.addLine(a2,a3);il=m.addLine(a3,a0)
    m.addPlaneSurface([m.addCurveLoop([ax0,suc,i1,i2,o,hull,t,te,nz,du,jet,ax1,ou,tp,il])]);m.synchronize()
    W=[i1,i2,o,hull,t,te,nz,du];f=gmsh.model.mesh.field
    def dist(cs,s0,d0,d1):
        i=f.add("Distance");f.setNumbers(i,"CurvesList",cs);f.setNumber(i,"Sampling",400);q=f.add("Threshold")
        for k,v in dict(InField=i,SizeMin=s0*h*1e-3,SizeMax=.1*h,DistMin=d0*1e-3,DistMax=1).items():f.setNumber(q,k,v)
        return q
    def box(x0,x1,r1,s,th=.3):
        i=f.add("Box")
        for k,v in dict(VIn=s*h*1e-3,VOut=.1,XMin=x0*1e-3,XMax=x1*1e-3,YMin=-1,YMax=r1*1e-3,Thickness=th).items():f.setNumber(i,k,v)
        return i
    F=[dist(W,1.4,2,0),dist([te,nz],1.,3,0),box(-60,P['xe']+250,90,3),box(P['xe'],P['xe']+1500,250,12,.8)]
    q=f.add("Min");f.setNumbers(q,"FieldsList",F);f.setAsBackgroundMesh(q)
    bl=f.add("BoundaryLayer");f.setNumbers(bl,"CurvesList",W)
    for k,v in dict(Size=1e-4*h,Ratio=1.35,Thickness=1.6e-3,Quads=1).items():f.setNumber(bl,k,v)
    f.setNumbers(bl,"FanPointsList",[pt(T[0]),pt(N[-1])]);f.setNumbers(bl,"FanPointsSizesList",[7,7]);f.setNumbers(bl,"PointsList",[pt([100,P['Rd']]),pt([x2,P['Rd']])]);f.setAsBoundaryLayer(bl)
    for o_ in("MeshSizeExtendFromBoundary","MeshSizeFromPoints"):gmsh.option.setNumber("Mesh."+o_,0)
    gmsh.option.setNumber("Mesh.Algorithm",6);gmsh.model.mesh.generate(2)
    tags,co,_=gmsh.model.mesh.getNodes();idx=np.zeros(int(tags.max())+1,int);idx[tags.astype(int)]=np.arange(len(tags));xy=co.reshape(-1,3)[:,:2]
    cells=[];et,_,en=gmsh.model.mesh.getElements(2)
    for ty,n in zip(et,en):cells+=[list(z) for z in idx[n.astype(int)].reshape(-1,{2:3,3:4}[ty])]
    ed={}
    for n,cs in dict(axis=[ax0,ax1],outlet=[ou],far=[tp],inlet=[il],suction=[suc],jet=[jet],bore=[te],inside=[i1,i2,nz,du],outside=[o,hull,t]).items():
        for z in cs:
            _,_,en=gmsh.model.mesh.getElements(1,z)
            for e in idx[en[0].astype(int)].reshape(-1,2):ed[tuple(sorted(e))]=n
    gmsh.finalize();return xy,cells,ed
if __name__=="__main__":
    c,rn,Q,U,h,it=sys.argv[1],*map(float,sys.argv[2:6]),int(sys.argv[6]);P=profile_pod(rn)
    run2d.mesh=mesh
    if it==0:
        os.makedirs(c,exist_ok=True);xy,ce,ed=mesh(P,None,h);print(len(ce));sys.exit()
    rc=run2d.case(c,P,Q,U,h,it);r=run2d.result(c,P,Q,U);r.update(rc=rc,rn=rn,h=h)
    json.dump(r,open(c+"/res.json","w"));print(os.path.basename(c),{k:(round(v,3) if isinstance(v,float) else v) for k,v in r.items() if k!='ppl'})
