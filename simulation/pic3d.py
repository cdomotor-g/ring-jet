"""pic3d.py CASE OUT TITLE SUB STL : 3D motor cut in half through two pumps, with simulated water speed on the cut"""
import sys,numpy as np,pyvista as pv
from matplotlib.colors import LinearSegmentedColormap
from PIL import Image,ImageDraw,ImageFont
pv.OFF_SCREEN=True
c,out,title,sub,stl=sys.argv[1:6];
r=pv.OpenFOAMReader(c+"/x.foam");r.set_active_time_value(r.time_values[-1])
m=r.read()["internalMesh"].cell_data_to_point_data();m["speed"]=np.linalg.norm(m["U"],axis=1)
sl=m.slice(normal=(0,0,1),origin=(0,0,2e-4)).clip_box((-.3,.95,-1,.3,-1,1),invert=False);s2=sl.reflect((0,1,0))
cm=LinearSegmentedColormap.from_list("b",["#ffffff","#cde2fb","#9ec5f4","#5598e7","#2a78d6","#1c5cab","#0d366b"])
p=pv.Plotter(window_size=(1700,800),off_screen=True);p.set_background("#fcfcfb")
kw=dict(scalars="speed",cmap=cm,clim=(0,4),lighting=False,show_scalar_bar=False)
p.add_mesh(sl,**kw);p.add_mesh(s2,**kw)
S=pv.read(stl);S.points=S.points/1000;p.add_mesh(S.translate((0,0,1e-3)),color="#c3ccd4",ambient=.35,specular=.2)
p.enable_parallel_projection();p.camera_position=[(.26,0,2),(.26,0,0),(0,1,0)];p.camera.parallel_scale=.235
p.show(screenshot="/tmp/f.png",auto_close=True);im=Image.open("/tmp/f.png").convert("RGB")
W=Image.new("RGB",(1700,1000),"#fcfcfb");W.paste(im,(0,120));d=ImageDraw.Draw(W)
F=lambda s,b="":ImageFont.truetype(f"/usr/share/fonts/truetype/dejavu/DejaVuSans{b}.ttf",s)
d.text((40,24),title,font=F(34,"-Bold"),fill="#0b0b0b");d.text((40,74),sub,font=F(21),fill="#52514e")
for i in range(400):
    q=tuple(int(255*v) for v in cm(i/399)[:3]);d.line([(640+i,945),(640+i,965)],fill=q)
d.rectangle([640,945,1040,965],outline="#b8b7b2")
d.text((410,942),"Water speed, m/s",font=F(20),fill="#52514e")
for i in range(5):d.text((640+100*i-6,970),str(i),font=F(18),fill="#52514e")
W.save(out)
