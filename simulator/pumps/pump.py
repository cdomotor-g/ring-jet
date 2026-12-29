"""One whole pump with its spinning blades and its fixed straightening vanes, in the 34 mm bore. x=0 is the impeller's back plane as in the 3D model.
usage: pump.py OUT RPM '{"lead_in":46,...}' [flow_Ls=2.95] [iterations=350] [cores=1] [fine=1.0] [nu=1e-6]
A smaller pump of the same shape is run at this size with thicker water: nu = 1e-6 / (its size as a share of this one)."""
import sys;from foam import *
D=dict(tip=33.2,hub=13.,long=15.,lead_in=46.,lead_out=70.,sweep=5.,nb=3,root_t=4.2,tip_t=2.6,nv=5,vt=1.6,vang=[0,-11,-17,-19],vlong=15.,vx=16.5,bevel=0.,vbevel=0.)
R0,R1=6.5,17.;X=[-18.,-2.5,15.75,33.5,60.]
def twist(d,x):
    """turn of the blade (radians) at x: the screw pitch changes evenly from lead_in to lead_out"""
    L=d['long']-1;t=np.clip((x-.5)/L,0,1);a,b=1/d['lead_in'],1/d['lead_out'];return 2*np.pi*L*(a*t+(b-a)*t*t/2)
def solid(rings):
    """closed skin through a stack of outlines"""
    P=np.array(rings);n,m,_=P.shape;T=[]
    for i in range(n-1):
        for j in range(m):k=(j+1)%m;T+=[[P[i,j],P[i,k],P[i+1,k]],[P[i,j],P[i+1,k],P[i+1,j]]]
    for e in(0,-1):c=P[e].mean(0);T+=[[c,P[e,(j+1)%m],P[e,j]] if e==0 else [c,P[e,j],P[e,(j+1)%m]] for j in range(m)]
    return np.array(T)
def section(x,t,ri,ro,wi,wo,nr=9):
    r=np.linspace(ri,ro,nr);w=np.interp(r,[ri,ro],[wi,wo])/2;y=np.r_[w,-w[::-1]];z=np.r_[r,r[::-1]]          # flat-sided slab, thickness measured round the circle, turned by t
    return np.c_[np.full(2*nr,x),y*np.cos(t)-z*np.sin(t),y*np.sin(t)+z*np.cos(t)]
def blades(d):
    xs=np.linspace(.5,d['long']-.5,41);T=[]
    for b in range(d['nb']):
        o=[]
        for x in xs:
            s=(x-.5)/(d['long']-1);tip=d['tip']/2-d['sweep']*max(0,1-3*s);rt=d['hub']/2-2;e=min(1.,(x-.5+1e-9)/d['bevel'] if d['bevel'] and x-.5<d['bevel'] else 1.,(d['long']-.5-x+1e-9)/d['bevel'] if d['bevel'] and d['long']-.5-x<d['bevel'] else 1.);e=.35+.65*np.sqrt(e) if d['bevel'] else 1.
            tw=np.interp(tip,[rt,d['tip']/2],[d['root_t'],d['tip_t']]) if False else d['tip_t'];o.append(section(x,twist(d,x)+2*np.pi*b/d['nb'],rt,tip,d['root_t']*e,tw*e))
        T.append(solid(o))
    return np.concatenate(T)
def vanes(d):
    n=len(d['vang'])-1;xs=np.linspace(0,d['vlong'],31);from scipy.interpolate import PchipInterpolator as I
    f=I(np.linspace(0,d['vlong'],n+1),np.radians(d['vang']));e=lambda x:.5+.5*np.sqrt(min(1.,min(x+1e-9,d['vlong']-x+1e-9)/d['vbevel'])) if d['vbevel'] else 1.      # rounded front and tapered back edge, never thinner than half
    return np.concatenate([solid([section(d['vx']+x,float(f(x))+2*np.pi*b/d['nv'],d['hub']/2-2,R1+.4,d['vt']*e(x),d['vt']*e(x)) for x in xs]) for b in range(d['nv'])])
def stl(f,T,n):
    N=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);N/=np.maximum(np.linalg.norm(N,axis=1),1e-30)[:,None]
    with open(f,"w") as h:
        h.write(f"solid {n}\n")
        for t,q in zip(T*1e-3,N):h.write("facet normal %.5g %.5g %.5g\nouter loop\n"%tuple(q)+"".join("vertex %.8g %.8g %.8g\n"%tuple(p) for p in t)+"endloop\nendfacet\n")
        h.write(f"endsolid {n}\n")
def mesh(c,d,fine):
    n=6;V=[];Bk=[];E=[];a=np.radians(np.arange(n)*60.)
    for x in X:
        for r in(R0,R1):V+=[(x,-r*np.sin(t),r*np.cos(t)) for t in a]
    id=lambda i,j,k:i*2*n+j*n+k%n;nr,nt=round(17*fine),round(19*fine);hx=[1.1,.62,.62,1.3];nx=[max(3,round((b-q)/h*fine)) for q,b,h in zip(X,X[1:],hx)];gx=[.55,1,1,2.2];pat=dict(inlet=[],outlet=[],hub=[],hubspin=[],shroud=[],shroudspin=[])
    for i in range(4):
        for k in range(n):
            Bk.append(f"hex ({id(i,0,k+1)} {id(i,0,k)} {id(i,1,k)} {id(i,1,k+1)} {id(i+1,0,k+1)} {id(i+1,0,k)} {id(i+1,1,k)} {id(i+1,1,k+1)}) ({nt} {nr} {nx[i]}) simpleGrading (1 ((0.3 0.35 2)(0.4 0.38 1)(0.3 0.27 0.3)) {gx[i]})")
            s="spin" if i==1 else "";pat["hub"+s].append((id(i,0,k),id(i,0,k+1),id(i+1,0,k+1),id(i+1,0,k)));pat["shroud"+s].append((id(i,1,k),id(i,1,k+1),id(i+1,1,k+1),id(i+1,1,k)))
    for k in range(n):pat["inlet"].append((id(0,0,k),id(0,0,k+1),id(0,1,k+1),id(0,1,k)));pat["outlet"].append((id(4,0,k),id(4,0,k+1),id(4,1,k+1),id(4,1,k)))
    for i,x in enumerate(X):
        for j,r in enumerate((R0,R1)):
            for k in range(n):t=a[k]+np.radians(30);E.append(f"arc {id(i,j,k)} {id(i,j,k+1)} ({x} {-r*np.sin(t)} {r*np.cos(t)})")
    w(c,"system/blockMeshDict","dictionary","convertToMeters 0.001;vertices ("+" ".join("(%.9g %.9g %.9g)"%v for v in V)+");\nblocks ("+"\n".join(Bk)+");\nedges ("+"\n".join(E)+");\nboundary ("+"".join(f"{n_}{{type {'patch' if n_ in('inlet','outlet') else 'wall'};faces ({' '.join('(%d %d %d %d)'%f for f in fs)});}}" for n_,fs in pat.items())+");")
    os.makedirs(c+"/constant/triSurface");stl(c+"/constant/triSurface/blades.stl",blades(d),"blades")
    if d['nv']:stl(c+"/constant/triSurface/vanes.stl",vanes(d),"vanes")
    S=["blades"]+(["vanes"] if d['nv'] else [])
    w(c,"system/surfaceFeatureExtractDict","dictionary","".join(f"{s}.stl{{extractionMethod extractFromSurface;extractFromSurfaceCoeffs{{includedAngle 140;}}writeObj no;}}" for s in S))
    w(c,"system/snappyHexMeshDict","dictionary","castellatedMesh true;snap true;addLayers false;geometry{"+"".join(f"{s}.stl{{type triSurfaceMesh;name {s};}}" for s in S)+"}castellatedMeshControls{maxLocalCells 4000000;maxGlobalCells 6000000;minRefinementCells 0;nCellsBetweenLevels 2;resolveFeatureAngle 30;features ("+"".join(f'{{file "{s}.eMesh";level 1;}}' for s in S)+");refinementSurfaces{"+"".join(f"{s}{{level (1 1);}}" for s in S)+"}refinementRegions{}locationInMesh (-0.01503 0.00107 0.0118);allowFreeStandingZoneFaces true;}snapControls{nSmoothPatch 3;tolerance 2.0;nSolveIter 40;nRelaxIter 5;nFeatureSnapIter 10;implicitFeatureSnap false;explicitFeatureSnap true;multiRegionFeatureSnap false;}addLayersControls{relativeSizes true;layers{}expansionRatio 1.2;finalLayerThickness 0.4;minThickness 0.1;nGrow 0;featureAngle 60;nRelaxIter 3;nSmoothSurfaceNormals 1;nSmoothNormals 3;nSmoothThickness 10;maxFaceThicknessRatio 0.5;maxThicknessToMedialRatio 0.3;minMedianAxisAngle 90;nBufferCellsNoExtrude 0;nLayerIter 20;}meshQualityControls{maxNonOrtho 65;maxBoundarySkewness 20;maxInternalSkewness 4;maxConcave 80;minVol 1e-16;minTetQuality -1;minArea -1;minTwist 0.02;minDeterminant 0.001;minFaceWeight 0.05;minVolRatio 0.01;minTriangleTwist -1;nSmoothScale 4;errorReduction 0.75;}mergeTolerance 1e-6;")
    w(c,"system/topoSetDict","dictionary",f"actions ({{name rot;type cellSet;action new;source boxToCell;sourceInfo{{box ({X[1]*1e-3} -1 -1) ({X[2]*1e-3} 1 1);}}}}{{name rotor;type cellZoneSet;action new;source setToCellZone;sourceInfo{{set rot;}}}});")
    return sh(c,"(blockMesh && surfaceFeatureExtract && snappyHexMesh -overwrite && topoSet && checkMesh)","log.m")
NU=1e-6
def torque(C,t,n,rho=1000.):
    """turning force and forward push of the water on a surface"""
    p,_=C.field(t,"p");u,ub=C.field(t,"U");nt,nb=C.field(t,"nut");k,st=C.b[n];S=C.Sf[st:st+k];A=np.linalg.norm(S,axis=1);nn=S/A[:,None];o=C.own[st:st+k];d=np.abs(((C.Cf[st:st+k]-C.Cc[o])*nn).sum(1));v=u[o]-ub[n];vt=v-(v*nn).sum(1)[:,None]*nn
    F=rho*(p[o][:,None]*S+((NU+nb[n])/d*A)[:,None]*vt);M=np.cross(C.Cf[st:st+k],F).sum(0);return M[0],F.sum(0)[0]
if __name__=="__main__":
    c,rpm=sys.argv[1],float(sys.argv[2]);d=dict(D,**json.loads(sys.argv[3] if len(sys.argv)>3 else "{}"));Q=float(sys.argv[4])*1e-3 if len(sys.argv)>4 else Q0/6;it=int(sys.argv[5]) if len(sys.argv)>5 else 350;n=int(sys.argv[6]) if len(sys.argv)>6 else 1;fine=float(sys.argv[7]) if len(sys.argv)>7 else 1.;NU=float(sys.argv[8]) if len(sys.argv)>8 else 1e-6
    shutil.rmtree(c,ignore_errors=True);os.makedirs(c);t0=time.time();Uz=Q/(np.pi*(R1**2-R0**2)*1e-6);om=-rpm*2*np.pi/60
    spin="type movingWallVelocity;"
    fluid(c,Uz,it,None,{"inlet":(f"type fixedValue;value uniform ({Uz} 0 0);","type zeroGradient;","in"),"outlet":("type inletOutlet;inletValue uniform (0 0 0);value uniform (0 0 0);","type fixedValue;value uniform 0;","out"),"blades|hubspin":(f"type rotatingWallVelocity;origin (0 0 0);axis (1 0 0);omega {om};value uniform (0 0 0);","type zeroGradient;","wall"),"shroud|shroudspin|hub|vanes":NOSLIP},k0=.02,wi=25,keep=6,relax=(.3,.7,.5));w(c,"constant/transportProperties","dictionary",f"transportModel Newtonian;nu {NU:g};")
    rc=mesh(c,d,fine);tm=time.time()-t0
    if rc:print("mesh failed",rc);sys.exit(1)
    w(c,"constant/MRFProperties","dictionary",f"MRF1{{cellZone rotor;active yes;nonRotatingPatches (shroudspin shroud hub vanes inlet outlet);origin (0 0 0);axis (1 0 0);omega {om};}}")
    if n>1:
        w(c,"system/decomposeParDict","dictionary",f"numberOfSubdomains {n};method scotch;");sh(c,f"decomposePar && mpirun --allow-run-as-root --oversubscribe -np {n} simpleFoam -parallel > log.s 2>&1 ; reconstructPar","log.r")
    else:sh(c,"simpleFoam","log.s")
    C=Case(c);R=[]
    for t in C.times():
        T=sum(torque(C,t,q)[0] for q in("blades","hubspin"));p,pb=C.field(t,"p");u,ub=C.field(t,"U");e={}
        for q in("inlet","outlet"):
            k,st=C.b[q];S=C.Sf[st:st+k];f=(ub[q]*S).sum(1);pp=pb[q] if q=="outlet" else p[C.own[st:st+k]];e[q]=1000*(f*(pp+.5*(ub[q]**2).sum(1))).sum();e[q+"x"]=1000*(f*(pp+.5*ub[q][:,0]**2)).sum()
        R.append((T*om,e["outlet"]+e["inlet"],e["outletx"]+e["inletx"],T))
    R=np.array(R);m=np.median(R,0);r=dict(rpm=rpm,Q=Q,nu=NU,d=d,cells=int(C.nc),shaft=abs(m[0]),water=m[1],water_x=m[2],eff=m[2]/abs(m[0]),head=m[2]/Q/9810,hist=[[round(float(v),2) for v in q[:3]] for q in R],spread=float(np.std(R[:,2]/abs(R[:,0]))),tmesh=round(tm),t=round(time.time()-t0),its=C.times()[-1])
    json.dump(r,open(c+"/res.json","w"));print(json.dumps(r))
