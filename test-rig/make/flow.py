"""Flow run of one test piece in open water, standing still: pump body + outlet, half of it, cut at the middle.
usage: flow.py CASE fishtail|plain|old [flow_Ls=2.95] [iterations=300] [cell=1.6]   Needs OpenFOAM 1912. Push = pump force minus drag of every wetted wall."""
import sys,os;H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H+"/../../simulator/pumps",H]
from foam import *;import duct,passage,trimesh,pieces
def solid(name):
    sh_=lambda w:(w.val().tessellate(.03,.08));m=lambda w:(lambda t:trimesh.Trimesh([v.toTuple() for v in t[0]],t[1]))(sh_(w))
    b=[m(pieces.body()),m(dict(fishtail=pieces.fishtail,plain=pieces.plain,old=pieces.old)[name]())]
    c=lambda x0,x1,r,y,z:trimesh.creation.cylinder(radius=r,segment=[[x0,y,z],[x1,y,z]],sections=48)
    f=[c(pieces.XF,145,3.4,y,z) for y,z in pieces.SCREWS]+[c(100,109,2.1,y,0) for y in(-38,38)]+[trimesh.creation.box(bounds=[[pieces.XF,min(y*.72,y*1.13),-7],[100.5,max(y*.72,y*1.13),7]]) for y in(-38,38)]+[trimesh.creation.cylinder(radius=2.1,segment=[[x,y,20],[x,y,29]],sections=48) for x in(108,122) for y in(-30,30)]   # fill the screw holes
    s=trimesh.boolean.difference([c(123.5,139.15,18.2,0,0),c(120,141,17,0,0)],engine="manifold")                                                                              # the ring of the straightening vanes
    u=trimesh.boolean.union(b+f+[s],engine="manifold");assert u.is_watertight and u.body_count==1,(u.is_watertight,u.body_count);return u
def build(c,name,h):
    shutil.rmtree(c,ignore_errors=True);os.makedirs(c+"/constant/triSurface");u=solid(name);u.fix_normals();passage.stl(c+"/constant/triSurface/body.stl",u.triangles,"body")
    e=np.linspace(0,2*np.pi,72,endpoint=False);xs=np.unique(np.r_[59-14*np.cos(np.linspace(0,np.pi/2,14)),np.linspace(59,95,3),np.linspace(95,107.5,9),139.,139+14*np.sin(np.linspace(0,np.pi/2,14))]);r=lambda x:max(passage.nose(x,False),.02)
    passage.stl(c+"/constant/triSurface/hub.stl",passage.skin([np.c_[np.full(72,x),r(x)*np.sin(e),r(x)*np.cos(e)] for x in xs],(1,1)),"hub")
    B=16*h;X0,X1,Y,Z=-12*B,38*B,11*B,11*B;v=[(X0,0,-Z),(X1,0,-Z),(X1,Y,-Z),(X0,Y,-Z),(X0,0,Z),(X1,0,Z),(X1,Y,Z),(X0,Y,Z)]
    fluid(c,.01,1,None,{});w(c,"system/blockMeshDict","dictionary","convertToMeters 0.001;vertices ("+" ".join("(%g %g %g)"%q for q in v)+");blocks (hex (0 1 2 3 4 5 6 7) (50 11 22) simpleGrading (1 1 1));edges ();boundary (mid{type symmetryPlane;faces ((0 1 5 4));}outlet{type patch;faces ((1 2 6 5));}open{type patch;faces ((0 4 7 3)(3 7 6 2)(0 3 2 1)(4 5 6 7));});")
    w(c,"system/surfaceFeatureExtractDict","dictionary","".join(f"{s}.stl{{extractionMethod extractFromSurface;extractFromSurfaceCoeffs{{includedAngle 140;}}writeObj no;}}" for s in("body","hub")))
    box=lambda n,a,b:f"{n}{{type searchableBox;min (%g %g %g);max (%g %g %g);}}"%tuple(k*1e-3 for k in(*a,*b))
    t=open(H+"/../../simulator/pumps/passage.py").read();i=t.index("snapControls{");ctl=t[i:t.index('"',i)]                                                                        # the same snapping and quality settings as the earlier pump runs
    w(c,"system/snappyHexMeshDict","dictionary","castellatedMesh true;snap true;addLayers false;geometry{"+"".join(f"{s}.stl{{type triSurfaceMesh;name {s};}}" for s in("body","hub"))+box("core",(85,-1,-33),(262,48,22))+box("near",(45,-1,-70),(480,75,45))+box("wake",(300,-1,-110),(900,120,90))
      +"}castellatedMeshControls{maxLocalCells 4000000;maxGlobalCells 6000000;minRefinementCells 0;nCellsBetweenLevels 3;resolveFeatureAngle 30;features ("+"".join(f'{{file "{s}.eMesh";level 4;}}' for s in("body","hub"))+");refinementSurfaces{body{level (3 4);}hub{level (4 4);}}refinementRegions{core{mode inside;levels ((1 4));}near{mode inside;levels ((1 3));}wake{mode inside;levels ((1 2));}}locationInMesh (-0.1003 0.1007 0.1009);allowFreeStandingZoneFaces true;}"+ctl)
    w(c,"system/topoSetDict","dictionary","actions ({name rot;type cellSet;action new;source cylinderToCell;sourceInfo{p1 (%g 0 0);p2 (%g 0 0);radius 0.0172;}}{name pump;type cellZoneSet;action new;source setToCellZone;sourceInfo{set rot;}});"%(duct.XP1*1e-3,duct.XP2*1e-3))
    return sh(c,"(blockMesh && surfaceFeatureExtract && snappyHexMesh -overwrite && topoSet && checkMesh)","log.m")
def zone(C):return np.where((C.Cc[:,0]>duct.XP1*1e-3)&(C.Cc[:,0]<duct.XP2*1e-3)&(np.hypot(C.Cc[:,1],C.Cc[:,2])<.0172))[0]
def drag(C,u,ub,p,nb,n):
    k,st=C.b[n];S=C.Sf[st:st+k];A=np.linalg.norm(S,axis=1);nn=S/A[:,None];o=C.own[st:st+k];d=np.abs(((C.Cf[st:st+k]-C.Cc[o])*nn).sum(1));ut=u[o]-(u[o]*nn).sum(1)[:,None]*nn
    return 2000*((p[o]*S[:,0]).sum()+((1e-6+nb[n])/d*ut[:,0]*A).sum())
if __name__=="__main__":
    c,name=sys.argv[1:3];Q=float(sys.argv[3])*1e-3 if len(sys.argv)>3 else Q0/6;it=int(sys.argv[4]) if len(sys.argv)>4 else 300;h=float(sys.argv[5]) if len(sys.argv)>5 else 1.6;t0=time.time()
    rc=build(c,name,h);assert rc==0,"mesh";C=Case(c);V=C.vol();z=zone(C);ub=Q/2/(V[z].sum()/((duct.XP2-duct.XP1)*1e-3));x=C.Cc*1e3;r=np.hypot(x[:,1],x[:,2]);u=np.zeros((C.nc,3));u[(x[:,0]>100)&(x[:,0]<185)&(r<17.2),0]=ub;u[:,0]+=.005
    print(name,"cells",C.nc,"smallest",V.min(),"pump volume",V[z].sum()/(np.pi*(17**2-6.5**2)*31.5*.5e-9),"built in",round(time.time()-t0),"s",flush=True)
    fluid(c,.01,it,ub,{"mid":("","","type symmetryPlane;"),"open":("type pressureInletOutletVelocity;value uniform (0 0 0);","type totalPressure;p0 uniform 0;value uniform 0;","out"),"outlet":("type inletOutlet;inletValue uniform (0 0 0);value uniform (0 0 0);","type fixedValue;value uniform 0;","out"),"body|hub":NOSLIP},init=dict(U=nonuni(u)),k0=1e-4,wi=20,keep=8,relax=(.3,.7,.5))
    t1=time.time();rc=sh(c,"simpleFoam","log.s");R=[]
    for t in C.times():
        p,_=C.field(t,"p");u,uw=C.field(t,"U");_,nb=C.field(t,"nut");g=grad(c,t);F=2000*g*V[z].sum();R.append((F-sum(drag(C,u,uw,p,nb,n) for n in("body","hub")),2000*g*(u[z][:,0]*V[z]).sum(),F))
    R=np.array(R);m=np.median(R,0);json.dump(dict(piece=name,Q=Q,T=float(m[0]),Pw=float(m[1]),pump_force=float(m[2]),spreadT=float(R[:,0].std()),spreadP=float(R[:,1].std()),hist=R.round(2).tolist(),cells=C.nc,h=h,its=C.times()[-1],rc=rc,t=round(time.time()-t1)),open(c+"/res.json","w"));print(open(c+"/res.json").read())
