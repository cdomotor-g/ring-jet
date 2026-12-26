import sys,os,json,shutil,math,numpy as np,subprocess
from run2d import w,sh,Case,HDR
from geo import profile
import geo3d_v2 as geo3d
FO=dict(sym='"(symY|symZ)"{type symmetryPlane;}')
def setup(c,P,Q,U,it,n=4,base=.04,lv=(3,4,5)):
    shutil.rmtree(c,ignore_errors=True);os.makedirs(c+"/constant/triSurface")
    geo3d.stl(geo3d.build(P),c+"/constant/triSurface/q.stl")
    X0,X1,R=-.92,2.6,.8;nx,ny=round((X1-X0)/base),round(R/base)
    w(c,"system/blockMeshDict","dictionary",f"""convertToMeters 1;vertices (({X0} 0 0)({X1} 0 0)({X1} {R} 0)({X0} {R} 0)({X0} 0 {R})({X1} 0 {R})({X1} {R} {R})({X0} {R} {R}));
blocks (hex (0 1 2 3 4 5 6 7) ({nx} {ny} {ny}) simpleGrading (1 1 1));edges ();boundary (inlet{{type patch;faces ((0 4 7 3));}}outlet{{type patch;faces ((1 2 6 5));}}far{{type patch;faces ((3 7 6 2)(4 5 6 7));}}symY{{type symmetryPlane;faces ((0 1 5 4));}}symZ{{type symmetryPlane;faces ((0 3 2 1));}});mergePatchPairs ();""")
    w(c,"system/controlDict","dictionary",f"application simpleFoam;startFrom latestTime;startTime 0;stopAt endTime;endTime {it};deltaT 1;writeControl timeStep;writeInterval 100;purgeWrite 3;writeFormat ascii;writePrecision 8;timeFormat general;runTimeModifiable true;")
    w(c,"system/fvSchemes","dictionary","""ddtSchemes{default steadyState;}gradSchemes{default cellLimited Gauss linear 1;}
divSchemes{default none;div(phi,U) bounded Gauss linearUpwind grad(U);div(phi,k) bounded Gauss upwind;div(phi,omega) bounded Gauss upwind;div((nuEff*dev2(T(grad(U))))) Gauss linear;}
laplacianSchemes{default Gauss linear limited 0.5;}interpolationSchemes{default linear;}snGradSchemes{default limited 0.5;}wallDist{method meshWave;}""")
    w(c,"system/fvSolution","dictionary","""solvers{p{solver GAMG;smoother GaussSeidel;tolerance 1e-8;relTol 0.05;}"(U|k|omega)"{solver smoothSolver;smoother symGaussSeidel;tolerance 1e-9;relTol 0.1;}}
SIMPLE{consistent yes;nNonOrthogonalCorrectors 0;}relaxationFactors{fields{p 0.5;}equations{U 0.7;k 0.5;omega 0.5;}}""")
    a,b,s=lv;xe=P['xe']/1e3;xj=P['xj']/1e3
    w(c,"system/snappyHexMeshDict","dictionary",f"""castellatedMesh true;snap true;addLayers false;
geometry{{q.stl{{type triSurfaceMesh;name q;regions{{body{{name body;}}suction{{name suction;}}jet{{name jet;}}}}}}
near{{type searchableCylinder;point1 (-0.08 0 0);point2 ({xe+.12} 0 0);radius .17;}}wake{{type searchableCylinder;point1 ({xe} 0 0);point2 (1.6 0 0);radius .2;}}
mix{{type searchableCylinder;point1 ({xj-.02} 0 0);point2 ({xe+.1} 0 0);radius .105;}}mouth0{{type searchableCylinder;point1 (.053 0.04945 0.08565);point2 (.111 0.04945 0.08565);radius .036;}}mouth1{{type searchableCylinder;point1 (.053 0.09890 0.00000);point2 (.111 0.09890 0.00000);radius .036;}}slot{{type searchableCylinder;point1 ({xj-.06} 0 0);point2 ({xj+.03} 0 0);radius .1;}}}}
castellatedMeshControls{{maxLocalCells 1500000;maxGlobalCells 2500000;minRefinementCells 5;nCellsBetweenLevels 3;resolveFeatureAngle 30;allowFreeStandingZoneFaces true;features ();locationInMesh (-.513 .411 .433);
refinementSurfaces{{q{{level ({b} {b});regions{{suction{{level ({s} {s});patchInfo{{type patch;}}}}jet{{level ({b} {b});patchInfo{{type patch;}}}}}}}}}}
refinementRegions{{near{{mode inside;levels ((1e15 {a}));}}wake{{mode inside;levels ((1e15 {a-1}));}}mix{{mode inside;levels ((1e15 {b}));}}mouth0{{mode inside;levels ((1e15 {s}));}}mouth1{{mode inside;levels ((1e15 {s}));}}slot{{mode inside;levels ((1e15 {s}));}}}}}}
snapControls{{nSmoothPatch 3;tolerance 2;nSolveIter 40;nRelaxIter 5;nFeatureSnapIter 12;implicitFeatureSnap true;explicitFeatureSnap false;multiRegionFeatureSnap true;}}
addLayersControls{{relativeSizes true;layers{{}}expansionRatio 1.2;finalLayerThickness .3;minThickness .1;nGrow 0;featureAngle 60;nRelaxIter 3;nSmoothSurfaceNormals 1;nSmoothNormals 3;nSmoothThickness 10;maxFaceThicknessRatio .5;maxThicknessToMedialRatio .3;minMedianAxisAngle 90;nBufferCellsNoExtrude 0;nLayerIter 50;}}
meshQualityControls{{maxNonOrtho 65;maxBoundarySkewness 20;maxInternalSkewness 4;maxConcave 80;minVol 1e-16;minTetQuality 1e-15;minArea -1;minTwist .02;minDeterminant .001;minFaceWeight .05;minVolRatio .01;minTriangleTwist -1;nSmoothScale 4;errorReduction .75;}}
mergeTolerance 1e-6;""")
    w(c,"system/decomposeParDict","dictionary",f"numberOfSubdomains {n};method hierarchical;coeffs{{n ({n} 1 1);order xyz;}}")
    w(c,"constant/transportProperties","dictionary","transportModel Newtonian;nu 1e-6;")
    w(c,"constant/turbulenceProperties","dictionary","simulationType RAS;RAS{RASModel kOmegaSST;turbulence on;printCoeffs off;}")
    Uj=Q/6/1696e-6;kj=1.5*(.05*Uj)**2;oj=kj**.5/(.09**.25*.07*.03);k0=1.5*(.02*max(U,.1))**2;o0=k0/1e-5;sy=FO['sym'];wl="body"
    w(c,"0/U","volVectorField",f"""dimensions [0 1 -1 0 0 0 0];internalField uniform ({U} 0 0);boundaryField{{{sy}inlet{{type fixedValue;value uniform ({U} 0 0);}}far{{type slip;}}outlet{{type pressureInletOutletVelocity;value uniform ({U} 0 0);}}
jet{{type flowRateInletVelocity;volumetricFlowRate {Q/4:.8g};value uniform (0 0 0);}}suction{{type flowRateOutletVelocity;volumetricFlowRate {Q/4:.8g};value uniform (0 0 0);}}{wl}{{type noSlip;}}}}""")
    w(c,"0/p","volScalarField",f"""dimensions [0 2 -2 0 0 0 0];internalField uniform 0;boundaryField{{{sy}outlet{{type fixedValue;value uniform 0;}}far{{type slip;}}"(inlet|jet|suction|{wl})"{{type zeroGradient;}}}}""")
    for n_,v0,vj,wf in(("k",k0,kj,"kqRWallFunction"),("omega",o0,oj,"omegaWallFunction")):
        dim="[0 2 -2 0 0 0 0]" if n_=="k" else "[0 0 -1 0 0 0 0]"
        w(c,"0/"+n_,"volScalarField",f"""dimensions {dim};internalField uniform {v0};boundaryField{{{sy}inlet{{type fixedValue;value uniform {v0};}}jet{{type fixedValue;value uniform {vj};}}suction{{type zeroGradient;}}far{{type slip;}}outlet{{type inletOutlet;inletValue uniform {v0};value uniform {v0};}}{wl}{{type {wf};value uniform {v0};}}}}""")
    w(c,"0/nut","volScalarField",f"""dimensions [0 2 -1 0 0 0 0];internalField uniform 0;boundaryField{{{sy}"(inlet|far|outlet|jet|suction)"{{type calculated;value uniform 0;}}{wl}{{type nutUSpaldingWallFunction;value uniform 0;}}}}""")
def mesh(c):
    return sh(c,"blockMesh","log.b"),sh(c,"snappyHexMesh -overwrite","log.m"),sh(c,"checkMesh","log.c")
if __name__=="__main__":
    c,kw,Q,U,it=sys.argv[1],json.loads(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4]),int(sys.argv[5])
    lv=tuple(json.loads(sys.argv[6])) if len(sys.argv)>6 else (3,4,5)
    setup(c,profile(**kw),Q,U,it,lv=lv);print(mesh(c))
