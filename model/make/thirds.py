import cadquery as cq,math,trimesh,sys
f,n,x0,sg,OUT=sys.argv[1],sys.argv[2],float(sys.argv[3]),int(sys.argv[4]),sys.argv[5]
S=cq.importers.importStep(f).solids().vals()
import json
if n=="list":
    for i,s in enumerate(S):
        b=s.BoundingBox();print(i,round(b.xmin,1),round(b.xmax,1),round(b.ylen,1),round(b.zlen,1),round(s.Volume()/1e3,1))
    sys.exit()
i=int(sys.argv[6]);s=S[i].translate(cq.Vector(-x0,0,0)).rotate(cq.Vector(0,0,0),cq.Vector(0,1,0),-90 if sg>0 else 90)
H=s.BoundingBox().zlen;tot=0
for k in range(3):
    a0=120*k
    w=[(0,0)]+[(200*math.cos(math.radians(a0+t)),200*math.sin(math.radians(a0+t))) for t in range(0,121,10)]
    q=cq.Workplane("XY",origin=(0,0,-1)).polyline(w).close().extrude(H+2).val()
    t=s.intersect(q);tot+=t.Volume();t=t.rotate(cq.Vector(0,0,0),cq.Vector(0,0,1),-(a0+60)+45);c=t.BoundingBox()
    t=t.translate(cq.Vector(-c.center.x,-c.center.y,-c.zmin));g=f"{OUT}/{n}_third_{k+1}.stl"
    cq.exporters.export(cq.Workplane(obj=t),g,tolerance=.04,angularTolerance=.1)
    m=trimesh.load(g);print(n,k+1,"watertight",m.is_watertight,"bodies",m.body_count,m.extents.round(1).tolist())
print("volume of thirds / whole",round(tot/s.Volume(),5))
