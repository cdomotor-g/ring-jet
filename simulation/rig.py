"""One-pump thrust test parts (mm). Ring head slides over the end of a DN50 DWV pipe; plain nozzle has the same jet area."""
import cadquery as cq, math
out="../rig/"
rp=27.9; slit=1.2; rs=rp+slit
# ring head: x along the axis -> drawn on XZ and revolved round Z; z=0 is the outlet end (print this end down)
o=[(rs+2.4,0),(rs+2.4,95),(44.5,125),(44.5,172),(40,178),(rp+.25,178)]
i=[(rp+.25,168),(41.5,154.75),(41.5,126),(rs,104),(rs,0)]
head=cq.Workplane("XZ").polyline(o+i).close().revolve(360,(0,0,0),(0,1,0))
sp=cq.Workplane("XZ").polyline([(0,36),(14.3,36),(14.3,66),(15,68),(14.3,74),(14.3,80),(0,80)]).close().revolve(360,(0,0,0),(0,1,0)).rotate((0,0,0),(0,1,0),90).translate((0,0,141))
bore=cq.Workplane("YZ",origin=(35,0,141)).circle(11.8).extrude(50)
cav=cq.Workplane("XZ").polyline([(0,-1),(0,179),(rp+.25,179)]+i+[(rs,-1)]).close().revolve(360,(0,0,0),(0,1,0))
print('h',head.val().isValid());head=head.union(sp);print('u',head.val().isValid());head=head.cut(cav);print('c',head.val().isValid());head=head.cut(bore);print('b',head.val().isValid())
for k in range(3):
    a=30+120*k
    rib=cq.Workplane("XY",origin=(0,0,104)).center(0,0).rect(3,1.6).extrude(14).translate((rs+.3,0,0))
    rib=rib.intersect(cq.Workplane("XY",origin=(0,0,100)).circle(rs+1).circle(rp+.1).extrude(30))
    head=head.union(rib.rotate((0,0,0),(0,0,1),a))
stop=[]
nz=(cq.Workplane("XZ").polyline([(14.3,0),(14.3,28),(15,30),(14.3,36),(16,42),(11,82),(8.2,82),(8.2,74),(11.8,40),(11.8,0)]).close().revolve(360,(0,0,0),(0,1,0)))
# saddle that straps either part's hose end to the DN40 test pole
sad=cq.Workplane("XY").box(60,40,34).cut(cq.Workplane("XZ",origin=(0,30,27)).circle(21.8).extrude(60)).cut(cq.Workplane("YZ",origin=(-40,0,-27)).circle(18.2).extrude(80))
for x in(-25,25):sad=sad.cut(cq.Workplane("XY",origin=(x,0,-30)).rect(5.5,12).extrude(60)) if False else sad
for n,b in(("test_ring_head",head),("test_plain_nozzle",nz),("test_pole_saddle",sad)):
    s=b.val();print(n,"valid",s.isValid(),"solids",len(b.solids().vals()),"vol cm3",round(s.Volume()/1000,1),"box",[round(v,1) for v in(s.BoundingBox().xlen,s.BoundingBox().ylen,s.BoundingBox().zlen)])
    cq.exporters.export(b,out+n+".stl",tolerance=.05,angularTolerance=.1);cq.exporters.export(b,out+n+".step")
print("slit mm2",round(math.pi*(rs**2-rp**2)-3*1.6*slit),"nozzle mm2",round(math.pi*8.2**2))
half=head.intersect(cq.Workplane("XY",origin=(0,100,90)).box(300,200,300));cq.exporters.export(half,out+"half.stl",tolerance=.05)
