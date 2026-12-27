"""Writes OpenFOAM cases for the pump runs and adds up where the pump power goes."""
import sys,os,re,json,time,shutil,numpy as np
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H+"/../flow")
import solve
from solve import w,sh,HDR,Q0,Case
def write_mesh(c,parts,types):
    """parts: list of dicts from duct.faces (separate blocks, joined only through cyclicAMI pairs)"""
    pts=[];IO=[];IN=[];IF=[];B={};zone=[];npt=nc=0
    for m in parts:
        O,N,G=m['I'];IO.append(O+nc);IN.append(N+nc);IF+=[(g+npt).tolist() for g in G] if isinstance(G,np.ndarray) else [[v+npt for v in g] for g in G]
        for k,(o,f) in m['B'].items():B.setdefault(k,[[],[]]);B[k][0]+=(np.asarray(o)+nc).tolist();B[k][1]+=[[int(v)+npt for v in g] for g in f]
        zone+=(np.asarray(m['zone'],int)+nc).tolist();pts.append(m['p']);npt+=len(m['p']);nc+=m['nc']
    def cl(g):
        o=[]
        for v in g:
            if v not in o:o.append(v)
        return o
    IF=[cl(g) for g in IF];ok=[len(g)>2 for g in IF];O=np.concatenate(IO);N=np.concatenate(IN);F=[g for g,k in zip(IF,ok) if k];O=O[ok].tolist();N=N[ok].tolist();bnd=[]
    for k,(o,f) in B.items():
        f=[cl(g) for g in f];s=[i for i,g in enumerate(f) if len(g)>2];bnd.append((k,types.get(k,"wall"),len(s),len(F)));F+=[f[i] for i in s];O+=[o[i] for i in s]
    d=f"{c}/constant/polyMesh";os.makedirs(d,exist_ok=True)
    def wr(n,cls,it):it=list(it);open(f"{d}/{n}","w").write(HDR%(cls,n)+f"{len(it)}\n(\n"+"\n".join(it)+"\n)\n")
    wr("points","vectorField",("(%.10g %.10g %.10g)"%tuple(p) for p in np.vstack(pts)));wr("faces","faceList",(f"{len(q)}({' '.join(map(str,q))})" for q in F));wr("owner","labelList",map(str,O));wr("neighbour","labelList",map(str,N))
    wr("boundary","polyBoundaryMesh",(f"{n}{{type {t};nFaces {k};startFace {s};}}" for n,t,k,s in bnd))
    open(f"{d}/cellZones","w").write(HDR%("regIOobject","cellZones")+f"1\n(\npump{{type cellZone;cellLabels List<label> {len(zone)}(\n"+"\n".join(map(str,zone))+"\n);}\n)\n")
    np.savez(f"{c}/mesh.npz",zone=np.array(zone));return nc
def fluid(c,U,it,ub,bc,k0=1e-3,init=None,wi=25,keep=8,relax=(.4,.7,.5)):
    """bc: patch pattern -> (U text, p text, 'wall' | 'in' | 'out' | raw text)"""
    w(c,"system/controlDict","dictionary",f"application simpleFoam;startFrom latestTime;startTime 0;stopAt endTime;endTime {it};deltaT 1;writeControl timeStep;writeInterval {wi};purgeWrite {keep};writeFormat ascii;writePrecision 8;timeFormat general;runTimeModifiable false;")
    w(c,"system/fvSchemes","dictionary","""ddtSchemes{default steadyState;}gradSchemes{default cellLimited Gauss linear 1;grad(p) Gauss linear;}
divSchemes{default none;div(phi,U) bounded Gauss linearUpwind grad(U);div(phi,k) bounded Gauss limitedLinear 1;div(phi,omega) bounded Gauss limitedLinear 1;div((nuEff*dev2(T(grad(U))))) Gauss linear;}
laplacianSchemes{default Gauss linear limited 0.5;}interpolationSchemes{default linear;}snGradSchemes{default limited 0.5;}wallDist{method meshWave;}""")
    w(c,"system/fvSolution","dictionary",("""solvers{p{solver GAMG;smoother GaussSeidel;tolerance 1e-8;relTol 0.05;}"(U|k|omega)"{solver smoothSolver;smoother symGaussSeidel;tolerance 1e-9;relTol 0.1;}}
SIMPLE{consistent yes;nNonOrthogonalCorrectors 1;pRefCell 0;pRefValue 0;residualControl{p 5e-6;U 3e-7;}}relaxationFactors{fields{p %g;}equations{U %g;k %g;omega %g;}}""")%(*relax,relax[2]))
    if ub:w(c,"constant/fvOptions","dictionary",f"pump{{type meanVelocityForce;active yes;meanVelocityForceCoeffs{{selectionMode cellZone;cellZone pump;fields (U);Ubar ({ub} 0 0);relaxation 0.5;}}}}")
    w(c,"constant/transportProperties","dictionary","transportModel Newtonian;nu 1e-6;")
    w(c,"constant/turbulenceProperties","dictionary","simulationType RAS;RAS{RASModel kOmegaSST;turbulence on;printCoeffs off;}")
    o0=k0/1e-5;dim=dict(U="[0 1 -1 0 0 0 0]",p="[0 2 -2 0 0 0 0]",k="[0 2 -2 0 0 0 0]",omega="[0 0 -1 0 0 0 0]",nut="[0 2 -1 0 0 0 0]")
    U=np.atleast_1d(U);v0=dict(U="uniform (%g 0 0)"%U[0],p="uniform 0",k=f"uniform {k0}",omega=f"uniform {o0}",nut="uniform 0");init=init or {}
    for n in dim:
        t=""
        for pat,(bu,bp,kind) in bc.items():
            if kind not in("wall","in","out"):b=kind
            elif n=="U":b=bu
            elif n=="p":b=bp
            elif n=="nut":b="type nutUSpaldingWallFunction;value uniform 0;" if kind=="wall" else "type calculated;value uniform 0;"
            else:
                u=v0[n];b=f"type {'kqRWallFunction' if n=='k' else 'omegaWallFunction'};value {u};" if kind=="wall" else f"type fixedValue;value {u};" if kind=="in" else f"type inletOutlet;inletValue {u};value {u};"
            t+=f'"({pat})"{{{b}}}\n'
        w(c,"0/"+n,"volVectorField" if n=="U" else "volScalarField",f"dimensions {dim[n]};internalField {init.get(n) or v0[n]};boundaryField{{{t}}}")
SYM='type symmetry;';NOSLIP=("type noSlip;","type zeroGradient;","wall")
def nonuni(v):return ("nonuniform List<vector> %d\n(\n"%len(v)+"\n".join("(%.6g %.6g %.6g)"%tuple(q) for q in v) if v.ndim==2 else "nonuniform List<scalar> %d\n(\n"%len(v)+"\n".join("%.6g"%q for q in v))+"\n)\n"
def grad(c,t):return float(re.search(r"gradient\s+([-+.\deE]+)",open(f"{c}/{t}/uniform/pumpProperties").read())[1])
def flux(C,p,u,ub,pb,n):
    """flow, total-pressure power (W) and forward push (N) through a patch, half a pump"""
    k,st=C.b[n];S=C.Sf[st:st+k];q=(ub[n]*S).sum(1);return q.sum(),1000*(q*(pb[n]+.5*(ub[n]**2).sum(1))).sum(),1000*(q*ub[n][:,0]).sum()
