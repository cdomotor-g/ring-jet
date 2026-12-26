import cadquery as cq,math,trimesh,glob
S=cq.importers.importStep("print/ring_jet_motor.step").solids().vals()
X=(0,1,0)
def up(s,x0,sgn): # x0 end on the bed; sgn=+1 -> +x is up
    s=s.translate(cq.Vector(-x0,0,0)); return s.rotate(cq.Vector(0,0,0),cq.Vector(0,1,0),-90 if sgn>0 else 90)
P={"intake_ring":(2,75,-1),"nozzle_and_tail":(3,185,1),"pump_ring":(4,185,-1),"outer_shell_if_printed":(1,62,1),"wire_channel":(5,94.5,-1)}
SM={"motor_cage_x6":(7,55,1),"impeller_x6":(20,107.5,1),"stator_x6":(26,124,1)}
def ex(s,f):
    cq.exporters.export(cq.Workplane(obj=s),f,tolerance=.04,angularTolerance=.1)
for d in(P,SM):
    for n,(i,x0,sg) in d.items():
        s=up(S[i],x0,sg)
        if d is SM: c=s.BoundingBox();s=s.translate(cq.Vector(-c.center.x,-c.center.y,0))
        ex(s,f"print/stl/{n}.stl")
        if d is P and n!="wire_channel":
            H=s.BoundingBox().zlen
            for k in range(1):  # three identical-size thirds; cut angles chosen midway between pump bores
                pass
            for k in range(3):
                a0=120*k+CUT.get(n,0) if False else 120*k+30
                w=[(0,0)]+[(200*math.cos(math.radians(a0+t)),200*math.sin(math.radians(a0+t))) for t in range(0,121,10)]
                q=cq.Workplane("XY",origin=(0,0,-1)).polyline(w).close().extrude(H+2).val()
                t=s.intersect(q); t=t.rotate(cq.Vector(0,0,0),cq.Vector(0,0,1),-(a0+60)+45); c=t.BoundingBox()
                t=t.translate(cq.Vector(-c.center.x,-c.center.y,-c.zmin));ex(t,f"print/stl_thirds_for_small_beds/{n}_third_{k+1}.stl")
s=S[6].rotate(cq.Vector(0,0,0),cq.Vector(1,0,0),180);c=s.BoundingBox();ex(s.translate(cq.Vector(-c.center.x,-c.center.y,-c.zmin)),"print/stl/pylon.stl")
for f in sorted(glob.glob("print/stl*/*.stl")):
    m=trimesh.load(f);print(f[6:],"watertight",m.is_watertight,"bodies",m.body_count,"size",m.extents.round(1).tolist(),"zmin",round(m.bounds[0][2],2))
