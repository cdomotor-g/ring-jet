import sys,time,numpy as np,pyvista as pv
from vtkmodules.util.numpy_support import vtk_to_numpy
c,o=sys.argv[1:3];t=time.time();r=pv.OpenFOAMReader(c+"/x.foam");r.set_active_time_value(r.time_values[-1])
m=r.read()["internalMesh"];X=m.cell_centers().points;U=np.array(m["U"]);k=(X[:,2]<.05)&(X[:,1]<.35)&(X[:,0]>-.4)&(X[:,0]<1.05)
np.savez(o,C=X[k],U=U[k]);print(k.sum(),r.active_time_value,time.time()-t,flush=True)
