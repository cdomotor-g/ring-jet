import pyvista as pv
pv.OFF_SCREEN=True
p=pv.Plotter(shape=(1,3),window_size=(1500,650),off_screen=True)
for i,(f,t) in enumerate((("half","Ring head, cut in half"),("test_ring_head","Ring head"),("test_plain_nozzle","Plain nozzle, same jet area"))):
    p.subplot(0,i);m=pv.read(f"../rig/{f}.stl");p.add_mesh(m,color="#2f7fb8" if i<2 else "#f47230",smooth_shading=False,specular=.2)
    if i==0:
        pipe=pv.CylinderStructured(radius=[25.7,27.9],height=150,center=(0,0,108+75),direction=(0,0,1),theta_resolution=80).extract_surface() if False else pv.Cylinder(center=(0,0,160),direction=(0,0,1),radius=27.9,height=100,capping=False).clip(normal=(0,-1,0),origin=(0,0,0),invert=True);p.add_mesh(pipe,color="#e8e8e8")
        p.camera_position=[(120,-420,240),(10,0,115),(0,0,1)]
    else:p.camera_position=[(300,-300,250 if i==1 else 160),(10 if i==1 else 0,0,90 if i==1 else 41),(0,0,1)]
    if i==2:p.camera.zoom(2.2)
    if i==0:p.camera.zoom(.78)
    p.add_text(t,font_size=11,color="black",position="upper_edge");p.set_background("#fcfcfb")
p.screenshot("../out/rig.png")
