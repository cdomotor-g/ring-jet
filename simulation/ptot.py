import sys,numpy as np,pyvista as pv
pv.OFF_SCREEN=True
c=sys.argv[1];open(c+"/x.foam","w").close();r=pv.OpenFOAMReader(c+"/x.foam");r.set_active_time_value(r.time_values[-1]);m=r.read()["internalMesh"].clip_box((.05,.3,0,.15,0,.15),invert=False,crinkle=True)
for x in [float(v) for v in sys.argv[2].split(",")]:
    s=m.slice(normal=(1,0,0),origin=(x,0,0)).compute_cell_sizes(length=False,volume=False);C=s.cell_centers().points;R=np.hypot(C[:,1],C[:,2]);k=(R>.079)&(R<.118)
    A=s["Area"][k];p=s["p"][k];U=s["U"][k];sp=(U**2).sum(1)/2;f=U[:,0]*A;nu=s["nut"][k];kk=s["k"][k]
    print("%.4f area %.0f flow %.3f L/s back %.3f  p_area %.2f  ptot(flux) %.2f  ke %.2f tke %.2f umax %.1f"%(x,A.sum()*1e6,f.sum()*4e3,f[f<0].sum()*4e3,(p*A).sum()/A.sum(),((p+sp)*f).sum()/f.sum(),(sp*f).sum()/f.sum(),(kk*f).sum()/f.sum(),np.sqrt(2*sp.max())))
