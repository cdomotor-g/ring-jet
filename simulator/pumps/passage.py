"""The same water path as duct.py, meshed by cutting the pump block out of a plain slice of ring (snappyHexMesh). Shapes come from duct.py.
mesh(c, params, mouth, h) leaves a mesh in case c with patches din dout front back duct mouth hub and the cell zone 'pump'."""
import sys;from foam import *;import duct
from duct import RB,HUB,TH,XP1,XP2,SHAPES
def skin(rings,close=(0,0)):
    P=np.array(rings);n,m,_=P.shape;k=(np.arange(m)+1)%m;a,b,c,d=P[:-1],P[:-1][:,k],P[1:][:,k],P[1:];T=[np.stack([a,b,c],2).reshape(-1,3,3),np.stack([a,c,d],2).reshape(-1,3,3)]
    for e,on in zip((0,-1),close):
        if on:q=np.repeat(P[e].mean(0)[None],m,0);T.append(np.stack([q,P[e][k],P[e]],1))
    return np.concatenate(T)
def stl(f,T,n):
    N=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);l=np.linalg.norm(N,axis=1);T,N=T[l>1e-9],N[l>1e-9]/l[l>1e-9][:,None]
    open(f,"w").write(f"solid {n}\n"+"".join("facet normal %.5g %.5g %.5g\nouter loop\nvertex %.8g %.8g %.8g\nvertex %.8g %.8g %.8g\nvertex %.8g %.8g %.8g\nendloop\nendfacet\n"%(*q,*(t*1e-3).ravel()) for t,q in zip(T,N))+f"endsolid {n}\n")
def ring(x,o):
    """half outline (r,th) -> full closed loop in xyz"""
    p=duct.xyz(x,o);q=p[1:-1][::-1].copy();q[:,1]*=-1;p[[0,-1],1]=0;return np.vstack([p,q])
def nose(x,tail):
    if x<59:return 14*np.sqrt(max(0,1-((59-x)/14)**2))
    if x<95:return 14.
    if x<107.5:return 14-(14-HUB)*duct.sm((x-95)/12.5)
    if x<139:return HUB
    return HUB*np.sqrt(max(0,1-((x-139)/14)**2)) if not tail else HUB*(1-((x-139)/45.)**1.7)
def surfaces(c,p,name):
    fr,bk=SHAPES[name] if isinstance(name,str) else name;W=duct.Path(p);rc=W.rc;tail="tail" in bk;g=.8;S0=duct.sector
    duct.sector=lambda a,b:S0(a-g,b+g,TH+g/rc)                                             # a passage that opens to the full slice pokes just through the walls
    try:
        f,xa,xb=duct.outline(W,fr,bk);a=xa or 62.;b=xb or W.x1;X=np.unique(np.r_[a+(16 if xa else 44)*(1-np.cos(np.linspace(0,np.pi/2,33))),np.linspace(118,139,4),np.linspace(139,b,61)]);R=[ring(x,f(x)) for x in X]
    finally:duct.sector=S0
    big=lambda x:ring(x,S0(W.rin(x)-6,W.rout(x)+6,TH*1.25));Z=[skin(R)];
    if xa:Z.append(skin([big(xa),R[0]]))
    if xb:Z.append(skin([R[-1],big(xb)]))
    if xa and xb:pass
    e=np.linspace(0,2*np.pi,72,endpoint=False);xt=184. if tail else 153.;xs=np.unique(np.r_[59-14*np.cos(np.linspace(0,np.pi/2,14)),np.linspace(59,95,3),np.linspace(95,107.5,9),139.,139+(xt-139)*np.sin(np.linspace(0,np.pi/2,14))])
    hub=skin([np.c_[np.full(72,x),nose(x,tail)*np.sin(e),rc+nose(x,tail)*np.cos(e)] for x in xs]);os.makedirs(c+"/constant/triSurface",exist_ok=True)
    stl(c+"/constant/triSurface/mouth.stl",np.concatenate(Z),"mouth");stl(c+"/constant/triSurface/hub.stl",hub,"hub");return W,f,xa,xb
def base(W,h):
    X=[W.x0];fix=[W.x0,46,XP1,XP2,W.x1]
    for a,b in zip(fix,fix[1:]):n=max(1,round((b-a)/h));X+=np.linspace(a,b,n+1)[1:].tolist()
    nr=max(8,round(37.35/h));nt=round(TH*W.rc/h);nx=len(X);i=np.arange(nx*(nr+1)*(nt+1)).reshape(nx,nr+1,nt+1);t=np.linspace(0,TH,nt+1);u=np.linspace(0,1,nr+1)
    P=np.array([[[ (x,(W.rin(x)+v*(W.rout(x)-W.rin(x)))*np.sin(q),(W.rin(x)+v*(W.rout(x)-W.rin(x)))*np.cos(q)) for q in t] for v in u] for x in X]).reshape(-1,3)
    c=[i[:-1,:-1,:-1],i[1:,:-1,:-1],i[1:,1:,:-1],i[:-1,1:,:-1],i[:-1,:-1,1:],i[1:,:-1,1:],i[1:,1:,1:],i[:-1,1:,1:]]
    return duct.faces(dict(pts=P,hex=np.stack([q.reshape(-1) for q in c],1),zone=np.array([],int),W=W,X=X,hubid=np.array([],int)))
def mesh(c,p,name,h=1.6):
    os.makedirs(c,exist_ok=True);W,f,xa,xb=surfaces(c,p,name);write_mesh(c,[base(W,h)],dict(din="patch",dout="patch",front="symmetry",back="symmetry"));os.remove(c+"/constant/polyMesh/cellZones")
    w(c,"system/surfaceFeatureExtractDict","dictionary","".join(f"{s}.stl{{extractionMethod extractFromSurface;extractFromSurfaceCoeffs{{includedAngle 140;}}writeObj no;}}" for s in("mouth","hub")))
    w(c,"system/snappyHexMeshDict","dictionary","castellatedMesh true;snap true;addLayers false;geometry{"+"".join(f"{s}.stl{{type triSurfaceMesh;name {s};}}" for s in("mouth","hub"))+"slitend{type searchableBox;min (%g -1 -1);max (%g 1 1);}}"%((W.x1-30)*1e-3,W.x1*1e-3)+"castellatedMeshControls{maxLocalCells 4000000;maxGlobalCells 6000000;minRefinementCells 0;nCellsBetweenLevels 3;resolveFeatureAngle 30;features ("+"".join(f'{{file "{s}.eMesh";level 1;}}' for s in("mouth","hub"))+");refinementSurfaces{mouth{level (1 1);}hub{level (1 1);}}refinementRegions{}locationInMesh (%.6g %.6g %.6g);allowFreeStandingZoneFaces true;}"%(.0301,.00231,(W.rin(30.1)+.45*(W.rout(30.1)-W.rin(30.1)))*1e-3)+"snapControls{nSmoothPatch 3;tolerance 2.0;nSolveIter 40;nRelaxIter 5;nFeatureSnapIter 10;implicitFeatureSnap false;explicitFeatureSnap true;multiRegionFeatureSnap false;}addLayersControls{relativeSizes true;layers{}expansionRatio 1.2;finalLayerThickness 0.4;minThickness 0.1;nGrow 0;featureAngle 60;nRelaxIter 3;nSmoothSurfaceNormals 1;nSmoothNormals 3;nSmoothThickness 10;maxFaceThicknessRatio 0.5;maxThicknessToMedialRatio 0.3;minMedianAxisAngle 90;nBufferCellsNoExtrude 0;nLayerIter 20;}meshQualityControls{maxNonOrtho 65;maxBoundarySkewness 20;maxInternalSkewness 4;maxConcave 80;minVol 1e-16;minTetQuality -1;minArea -1;minTwist 0.02;minDeterminant 0.001;minFaceWeight 0.05;minVolRatio 0.01;minTriangleTwist -1;nSmoothScale 4;errorReduction 0.75;}mergeTolerance 1e-6;")
    w(c,"system/topoSetDict","dictionary",f"actions ({{name rot;type cellSet;action new;source boxToCell;sourceInfo{{box ({XP1*1e-3} -1 -1) ({XP2*1e-3} 1 1);}}}}{{name pump;type cellZoneSet;action new;source setToCellZone;sourceInfo{{set rot;}}}});")
    return W,sh(c,"(surfaceFeatureExtract && snappyHexMesh -overwrite && topoSet && checkMesh)","log.m")
def pumpzone(C):return np.where((C.Cc[:,0]>XP1*1e-3)&(C.Cc[:,0]<XP2*1e-3))[0]
if __name__=="__main__":
    c,n=sys.argv[1:3];h=float(sys.argv[3]) if len(sys.argv)>3 else 1.6;shutil.rmtree(c,ignore_errors=True);os.makedirs(c);t=time.time();fluid(c,1.,1,None,{});print(mesh(c,{},n,h)[1],time.time()-t)
    C=Case(c);V=C.vol();print(n,C.nc,V.min(),{k:v[0] for k,v in C.b.items()},"pump volume ratio",V[pumpzone(C)].sum()/(np.pi*(RB**2-HUB**2)*(XP2-XP1)*.5e-9));os.system(f"grep -E 'non-orth|skew|[*][*]|Failed|regions|Mesh OK' {c}/log.m | tail -n 9")
