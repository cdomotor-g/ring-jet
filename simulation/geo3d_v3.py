"""quarter (y>=0,z>=0) solid of the ring-jet with separate pump cells -> multi-region STL (metres). x axis = flow. angle measured from z toward y."""
import cadquery as cq,numpy as np,sys,json,math
from geo import profile
def rev(pts):
    w=cq.Workplane("XY").polyline([tuple(map(float,p)) for p in pts]).close()
    return w.revolve(360,(0,0,0),(1,0,0))
def dedupe(a):
    o=[a[0]]
    for q in a[1:]:
        if abs(q[0]-o[-1][0])+abs(q[1]-o[-1][1])>.02:o.append(q)
    if abs(o[0][0]-o[-1][0])+abs(o[0][1]-o[-1][1])<.02:o.pop()
    return o
def oval(x,ang,rc,w,h,depth):
    """slot, long side tangential, extruded +x from x"""
    s=cq.Workplane("YZ",origin=(x,0,0)).slot2D(w,h).extrude(depth)          # long side along y
    return s.translate((0,0,rc)).rotate((0,0,0),(1,0,0),-ang)
def loftmouth(a):
    """the real pump mouth: oval 58.6 x 34.6 at x=99.5 narrowing to the 34 mm bore at x=109, floor at 122"""
    s=cq.Workplane("YZ",origin=(99.5,0,0)).slot2D(58.6,34.6).workplane(offset=9.5).slot2D(35,34).loft(ruled=True)
    s=s.union(cq.Workplane("YZ",origin=(108.9,0,0)).circle(17).extrude(13.1))
    return s.translate((0,0,98.9)).rotate((0,0,0),(1,0,0),-a)
def motorset(a):
    """motor 28 mm wide, x 59..95, its cage plate and two legs, and the impeller hub"""
    m=cq.Workplane("YZ",origin=(59,0,0)).circle(14).extrude(36)
    m=m.union(cq.Workplane("YZ",origin=(55,0,0)).circle(14.5).extrude(4.2)).union(cq.Workplane("YZ",origin=(55,0,0)).rect(48,14).extrude(4))
    g=[(-4,20),(0,24),(36,32),(36,43),(41.5,43),(41.5,31),(36,28),(1,20)]
    for k in(1,-1):
        m=m.union(cq.Workplane("XY",origin=(59,0,-7)).polyline([(x,k*y) for x,y in g]).close().extrude(14))
    m=m.union(cq.Workplane("XY").polyline([(94.9,0),(94.9,12.5),(96.5,12.5),(108,6.5),(124,6.5),(124,0)]).close().revolve(360,(0,0,0),(1,0,0)))
    return m.translate((0,0,98.9)).rotate((0,0,0),(1,0,0),-a)
def build(P,motors=True):
    inner=dedupe(np.vstack([P['inner_front'],P['inner_rear']]).tolist())
    outer=dedupe(np.vstack([P['outer_front'],P['outer_rear'][::-1]]).tolist()) if 0 else None
    of=P['outer_front'];oz=P['outer_rear']
    outer=dedupe(np.vstack([of,oz[::-1]]).tolist())                        # hull end .. tail .. te .. mix .. noz .. patch
    A=rev(inner);B=rev(outer)
    ring=cq.Workplane("YZ",origin=(100,0,0)).circle(P['Rop']+.5).circle(P['Ri']-.5).extrude(85)
    S=A.union(B).union(ring)
    for a in range(30,360,60):
        S=S.cut(loftmouth(a)).cut(oval(181,a,98.9,56,35,5))
        if motors:
            S=S.union(motorset(a))
    q=cq.Workplane("XY").box(600,300,300,centered=(False,False,False)).translate((-50,-15,-15))
    return S.intersect(q)
def group(f):
    c=f.Center();n=f.normalAt() if f.geomType()=="PLANE" else None
    if n is not None and abs(n.x)>.99:
        r=math.hypot(c.y,c.z)
        if abs(c.x-122)<.1:return "suction"
        if abs(c.x-181)<.1:return "jet"
    if n is not None and (abs(n.y)>.99 and abs(c.y)<.05 or abs(n.z)>.99 and abs(c.z)<.05):return "cut"
    r=max(math.hypot(v.Y,v.Z) for v in f.Vertices()) if f.Vertices() else math.hypot(c.y,c.z)
    return "body"
def stl(S,path,tol=.08,ang=.12):
    G={}
    for f in S.faces().vals():
        v,t=f.tessellate(tol,ang);v=np.array([p.toTuple() for p in v])*1e-3
        G.setdefault(group(f),[]).append(v[np.array(t)])
    with open(path,"w") as o:
        for g,l in G.items():
            T=np.vstack(l);o.write(f"solid {g}\n")
            for a,b,c in T:
                n=np.cross(b-a,c-a);n=n/(np.linalg.norm(n)+1e-30)
                o.write("facet normal %g %g %g\nouter loop\n"%tuple(n)+"".join("vertex %.7g %.7g %.7g\n"%tuple(p) for p in(a,b,c))+"endloop\nendfacet\n")
            o.write(f"endsolid {g}\n")
            ar=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1).sum()/2;print(g,len(T),'area %.6f'%ar)
if __name__=="__main__":
    P=profile(**json.loads(sys.argv[2]));S=build(P);print('solids',S.solids().size(),'valid',S.val().isValid(),'vol',S.val().Volume());stl(S,sys.argv[1])
