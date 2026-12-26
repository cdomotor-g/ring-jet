import cadquery as cq
S=cq.importers.importStep("../build3d/print/ring_jet_motor.step").solids().vals()
b=cq.Workplane("XY").box(1000,1000,500).translate((0,0,250)).val()
# leave the pylon out: it sits on top
h=[]
for s in S:
    if s.BoundingBox().zmax>200:continue
    r=s.cut(b)
    if r.Volume()>1:h.append(r)
print(len(S),len(h));cq.exporters.export(cq.Workplane(obj=cq.Compound.makeCompound(h)),"../out/halfz.stl",tolerance=.1,angularTolerance=.15)
