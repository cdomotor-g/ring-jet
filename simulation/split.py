import cadquery as cq,math,os
os.makedirs("print/stl",exist_ok=True);os.makedirs("print/stl_thirds_for_small_beds",exist_ok=True)
S=cq.importers.importStep("print/ring_jet_motor.step").solids().vals()
print(len(S))
for i,s in enumerate(S):
    b=s.BoundingBox();print(i,round(s.Volume()/1e3,1),[round(v,1) for v in(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax)])
