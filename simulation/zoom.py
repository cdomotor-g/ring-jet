import sys,numpy as np,pyvista as pv
pv.OFF_SCREEN=True
c,out=sys.argv[1:3];open(c+"/x.foam","w").close()
r=pv.OpenFOAMReader(c+"/x.foam");r.set_active_time_value(r.time_values[-1]);b=r.read()
m=b["internalMesh"].clip_box((-.03,.3,0,.15,0,.15),invert=False,crinkle=True)
m["speed"]=np.linalg.norm(m["U"],axis=1);m["kPa"]=m["p"]
p=pv.Plotter(shape=(2,2),window_size=(1800,1100),off_screen=True)
for j,(n,t) in enumerate((((0,0,1),"through a motor"),((0,1,0),"between motors"))):
    s=m.slice(normal=n,origin=(0,1e-4,1e-4))
    for i,(f,cl) in enumerate((("speed",(0,5)),("kPa",(-10,6)))):
        p.subplot(i,j);p.add_mesh(s,scalars=f,clim=cl,cmap="turbo",show_edges=False,scalar_bar_args=dict(title=f+str(j)));p.add_text(t+" "+f,font_size=9)
        if j==0:p.view_xy()
        else:p.view_xz()
        p.camera.zoom(1.5)
p.screenshot(out)
C=m.cell_centers();P=C.points
for x in (0,.01,.02,.03,.045,.057,.065,.08,.09,.098):
    k=(abs(P[:,0]-x)<.002);R=np.hypot(P[:,1],P[:,2]);k&=(R>.078)&(R<.118)
    if k.sum():
        q=m["p"][k];u=m["speed"][k];ux=m["U"][k,0]
        print(x,k.sum(),"pmean %.2f pmin %.2f pmax %.2f umean %.2f umax %.2f  ptot %.2f"%(q.mean(),q.min(),q.max(),u.mean(),u.max(),(np.clip(ux,0,9)*(q+u*u/2)).sum()/np.clip(ux,0,9).sum()))
for n in ("suction","jet"):
    a=b["boundary"][n];s=a.compute_cell_sizes();print(n,a.n_cells,s["Area"].sum()*1e6,"mm2 (quarter)",(a["p"]*s["Area"]).sum()/s["Area"].sum())
