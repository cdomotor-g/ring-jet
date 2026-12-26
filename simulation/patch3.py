import re
s=open("geo3d.py").read()
s=s.replace('''def build(P,motors=True):''','''def loftmouth(a):
    """the real pump mouth: oval 58.6 x 34.6 at x=99.5 narrowing to the 34 mm bore at x=109, floor at 109.5"""
    s=cq.Workplane("YZ",origin=(99.5,0,0)).slot2D(58.6,34.6).workplane(offset=9.5).slot2D(35,34).loft(ruled=True)
    s=s.union(cq.Workplane("YZ",origin=(108.9,0,0)).circle(17).extrude(.6))
    return s.translate((0,0,98.9)).rotate((0,0,0),(1,0,0),-a)
def motorset(a):
    """motor 28 mm wide, x 59..95, its cage plate and two legs, and the impeller hub"""
    m=cq.Workplane("YZ",origin=(59,0,0)).circle(14).extrude(36)
    m=m.union(cq.Workplane("YZ",origin=(55,0,0)).circle(14.5).extrude(4.2)).union(cq.Workplane("YZ",origin=(55,0,0)).rect(48,14).extrude(4))
    g=[(-4,20),(0,24),(36,32),(36,43),(41.5,43),(41.5,31),(36,28),(1,20)]
    for k in(1,-1):
        m=m.union(cq.Workplane("XY",origin=(59,0,-7)).polyline([(x,k*y) for x,y in g]).close().extrude(14))
    m=m.union(cq.Workplane("YZ",origin=(107.5,0,0)).circle(6.5).extrude(4))
    return m.translate((0,0,98.9)).rotate((0,0,0),(1,0,0),-a)
def build(P,motors=True):''')
s=s.replace("S=S.cut(oval(99,a,98.9,58.6,34.6,3)).cut(oval(181,a,98.9,56,35,5))","S=S.cut(loftmouth(a)).cut(oval(181,a,98.9,56,35,5))")
s=re.sub(r"            m=cq.Workplane\(\"YZ\",origin=\(59,0,98.9\)\).*\n","            S=S.union(motorset(a))\n",s)
s=s.replace("abs(c.x-102)<.1","abs(c.x-109.5)<.1")
open("geo3d_v2.py","w").write(s)
r=open("run3d.py").read().replace("import geo3d\n","import geo3d_v2 as geo3d\n")
r=r.replace("slot{{type searchableCylinder;","mouth{{type searchableCylinder;point1 (.054 0 0);point2 (.111 0 0);radius .1165;}}slot{{type searchableCylinder;")
r=r.replace("slot{{mode inside;levels ((1e15 {s}));}}","slot{{mode inside;levels ((1e15 {s}));}}")
r=r.replace("suction{{level ({b} {b})","suction{{level ({s} {s})").replace("{{q{{level ({b} {b});regions","{{q{{level ({b} {b});regions")
open("run3d_v2.py","w").write(r)
