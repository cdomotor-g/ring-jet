"""Draws the one-pump test pieces (mm) and saves STEP and STL. Runs with cadquery 2.8.
One real pump (motor, cage, impeller and straightening vanes from the full motor) in a small printed body, with three outlets that swap over.
x is the way the water goes, on the same scale as the full motor: 94 front of the mouth, 139 back of the vanes, 245 the slit. y=z=0 is the pump's centre.
The fishtail and the old outlet come straight from simulator/pumps/duct.py, the shapes that were run in the flow simulation."""
import sys,os,numpy as np,cadquery as cq
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H+"/../../simulator/pumps");import duct
W=duct.Path({});RC=98.9;BORE=34.;SEAT=35.95;XF,XC,XB,XV,XE=94.,100.,136.,139.,245.                 # front face, where the cage sits, joint face, back of the vanes, end of the slit
SCREWS=[(y,z) for y in(-38,38) for z in(-17,17)];TOP,LOW=29.,-29.
PICK=np.r_[0,4,8,11,13,15,18,22,27,32,36,39,41,43,46,50,54]
V=cq.Vector
def loop(o):
    """half outline (r, angle) -> closed loop (y,z) round the pump's centre"""
    y=o[:,0]*np.sin(o[:,1]);z=o[:,0]*np.cos(o[:,1])-RC;q=np.c_[y,z][PICK];q[[0,-1],0]=0;m=q[1:-1][::-1]*[-1,1];return np.vstack([q,m])
def grow(q,t):
    """the same loop, moved out by t all round"""
    a=np.roll(q,1,0);b=np.roll(q,-1,0);n=lambda d:np.c_[-d[:,1],d[:,0]]/np.linalg.norm(d,axis=1)[:,None];n1,n2=n(q-a),n(b-q);s=-np.sign(np.sum(q[:,0]*np.roll(q[:,1],-1)-np.roll(q[:,0],-1)*q[:,1]))
    m=n1+n2;m/=np.linalg.norm(m,axis=1)[:,None];return q+s*t*m/np.maximum((m*n1).sum(1),.5)[:,None]
def loft(xs,loops):
    ws=[cq.Wire.makePolygon([V(x,*map(float,p)) for p in q],close=True) for x,q in zip(xs,loops)];s=cq.Solid.makeLoft(ws,True);s=s if s.Volume()>0 else s.scale(-1);return cq.Workplane(obj=s)
def cyl(x0,x1,d,y=0,z=0):return cq.Workplane("YZ",origin=(x0,0,0)).center(y,z).circle(d/2).extrude(x1-x0)
def block(x0,x1,w=92.,top=TOP,low=LOW,r=8.):return cq.Workplane("YZ",origin=(x0,0,0)).center(0,(top+low)/2).rect(w,top-low).extrude(x1-x0).edges("|X").fillet(r)
def body():
    b=block(XF,XB);e=[];xs=12*(1-np.cos(np.linspace(0,np.pi/2,9)));a=np.linspace(0,2*np.pi,73)[:-1]      # the mouth: a lip 10 mm out and 12 mm deep, all the way round. In the full motor the ring guides the water in above and below, here the lip has to
    for x in xs:r=BORE/2+10*(1-np.sqrt(max(0,1-(1-x/12)**2)));e.append(np.c_[r*np.sin(a),r*np.cos(a)])
    b=b.cut(loft(np.r_[XF-.5,XF+xs],[e[0]]+e)).cut(cyl(XF+11.9,XB+1,BORE)).cut(cyl(XV-15.2,XB+1,SEAT))
    for y in(-38,38):b=b.cut(cyl(XC-1,XC+8,4,y)).cut(cq.Workplane("XY").box(XC-XF+1,21,15).translate(((XC+XF-1)/2,np.sign(y)*37.5,0)))     # brass M3 inserts for the motor cage, and the two pockets its feet sit in
    for y,z in SCREWS:b=b.cut(cyl(XF-1,XB+1,3.4,y,z)).cut(cyl(XF-1,118,6.6,y,z))                     # M3 x 25 screws go in from the front
    for x in(108,122):
        for y in(-30,30):b=b.cut(cq.Workplane("XY",origin=(x,y,TOP-8)).circle(2).extrude(9))         # inserts for the pole socket
    return b
def flange(s):
    s=s.cut(cyl(XB-1,XV+.1,SEAT))
    for y,z in SCREWS:s=s.cut(cyl(XB-1,XB+8.5,4,y,z))
    return s
X1=np.unique(np.r_[XV,np.linspace(XV+4,W.x1-4,15),W.x1]);fish=duct.outline(W,"r9","fish")[0];drawn=duct.outline(W,"r9","drawn")[0]
sect=lambda x:duct.sector(float(W.rin(x)),float(W.rout(x)))
def fishtail(cut=False):
    q=[loop(fish(x)) for x in X1];q=[q[0]]+q+[q[-1]];xs=np.r_[XV-.05,X1,XE]
    if cut:return loft(xs,q)
    o=loft(np.r_[XB,xs[1:]],[grow(k,2.4) for k in q]);return flange(block(XB,XB+10).union(o).cut(loft(np.r_[xs[:-1],XE+1],q)))
def old(cut=False):
    xa=np.linspace(XV,W.xb2,7);a=[loop(drawn(min(x,W.xb2-1e-6))) for x in xa];xb=np.r_[W.xb2,np.linspace(190,241,12),XE];b=[loop(sect(min(x,XE))) for x in xb]
    w=loft(np.r_[XV-.05,xa[1:-1],W.xb2+.05],a).union(loft(np.r_[xb[:-1],XE if cut else XE+1],b))
    if cut:return w
    th=np.radians(30);ob=[grow(k,2.4) for k in b];n=len(ob[0]);c=np.array([[0,.5*(TOP+LOW)]]);f=[]
    k=ob[0];ang=np.arctan2(k[:,0],k[:,1]-c[0,1]);hw,hh=45.,27.;s=1/np.maximum(abs(np.sin(ang))/hw,abs(np.cos(ang))/hh);base=c+np.c_[np.sin(ang),np.cos(ang)]*s[:,None]      # starts as the joint block, ends round the duct
    return flange(block(XB,XB+10).union(loft(np.r_[XB,XB+10,W.xb2-5,xb[1:]],[base,base,ob[0]]+ob[1:])).cut(w))
AREA=float(np.pi/6*(W.rout(XE)**2-W.rin(XE)**2));DJ=(4*AREA/np.pi)**.5;XP=205.
def plain(cut=False):
    a=np.linspace(0,2*np.pi,73)[:-1];xs=np.linspace(XV,XP,14);r=[16.9+(DJ/2-16.9)*float(duct.sm((x-XV)/(XP-10-XV))) for x in xs];q=[np.c_[k*np.sin(a),k*np.cos(a)] for k in r]
    w=loft(np.r_[XV-.05,xs[1:-1],XP if cut else XP+1],q)
    if cut:return w
    s=block(XB,XB+10).union(cyl(XB,XP,DJ+4.8));return flange(s.cut(w))
def socket():
    """holds a DN40 drain pipe (about 43 mm) above the body. Prints on its flat base"""
    z=TOP;s=cq.Workplane("XY",origin=(115,0,z)).rect(54,76).extrude(6).edges("|Z").fillet(6).union(cq.Workplane("XY",origin=(115,0,z)).circle(26).extrude(56)).cut(cq.Workplane("XY",origin=(115,0,z+6)).circle(21.8).extrude(60))
    for x in(108,122):
        for y in(-30,30):s=s.cut(cq.Workplane("XY",origin=(x,y,z-1)).circle(1.7).extrude(60)).cut(cq.Workplane("XY",origin=(x,y,z+3.4)).circle(3.2).extrude(60))
    return s.cut(cq.Workplane("YZ",origin=(80,0,0)).center(0,z+36).circle(2.15).extrude(80))         # M4 bolt right through, in line with the push
PARTS=dict(test_pump_body=body,test_outlet_fishtail=fishtail,test_outlet_plain=plain,test_outlet_old=old,test_pole_socket=socket)
BED=dict(test_pump_body=((0,1,0),-90,XB),test_pole_socket=None)                                      # which way up it prints
def lay(n,w):
    """turned the way it should sit on the printer"""
    if n!="test_pole_socket":w=w.rotate((0,0,0),(0,1,0),90 if n=="test_pump_body" else -90)
    b=w.val().BoundingBox();return w.translate((-b.center.x,-b.center.y,-b.zmin))
if __name__=="__main__":
    out=H+"/..";print("slit area",round(AREA,1),"mm2, plain nozzle",round(DJ,2),"mm across")
    for n,f in PARTS.items():
        w=f();v=w.val();b=lay(n,w);bb=b.val().BoundingBox();print(f"{n:22s} valid {v.isValid()} solids {len(w.solids().vals())} {v.Volume()/1e3:6.1f} cm3  {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm",flush=True)
        cq.exporters.export(b,f"{out}/{n}.step");cq.exporters.export(b,f"{out}/{n}.stl",tolerance=.03,angularTolerance=.08)
        if len(sys.argv)>1:os.makedirs(sys.argv[1],exist_ok=True);cq.exporters.export(w,f"{sys.argv[1]}/{n}.stl",tolerance=.03,angularTolerance=.08)                # a folder name saves them in their working positions too
