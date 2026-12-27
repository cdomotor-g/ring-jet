"""Picture of one finished run: water speed, with the solid cross-section on top. usage: flowpic.py CASEDIR OUT.jpg [x0 x1 rmax vmax]"""
import sys,json,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image,ImageDraw
from solve import Case;from shape import make,poly
CM=np.array([[7,26,43],[11,58,94],[19,119,168],[53,182,201],[168,236,211],[255,247,194]],float)
def colour(v,vmax):t=np.clip(v/vmax,0,1)*(len(CM)-1);i=np.minimum(t.astype(int),len(CM)-2);return(CM[i]+(CM[i+1]-CM[i])*(t-i)[:,None]).astype(int)
def panel(c,W=1170,H=585,x0=-110.,x1=790.,rmax=225.,vmax=4.6,up=3):
    """drawn three times too big and shrunk, so edges come out smooth"""
    C=Case(c);r=json.load(open(c+"/res.json"));P=make(r['p']);U=np.mean([C.field(t,"U")[0] for t in C.times()],0)
    z=np.load(c+"/mesh.npz",allow_pickle=True);xy=z['xy']*1e3;cells=z['cells'];k=W*up/(x1-x0);im=Image.new("RGB",(W*up,H*up),(7,26,43));d=ImageDraw.Draw(im);v=np.linalg.norm(U[:,:2],axis=1);col=colour(v,vmax)
    X=lambda a,g:[(float((x-x0)*k),float(H*up/2-g*y*k)) for x,y in a]
    for q,cc in zip(cells,col):
        a=xy[q[q>=0]]
        if a[:,0].max()<x0 or a[:,0].min()>x1 or a[:,1].min()>rmax:continue
        for g in(1,-1):d.polygon(X(a,g),fill=tuple(cc),outline=tuple(cc))
    for g in(1,-1):
        if P.get('pod'):
            d.polygon(X(np.vstack([s[1] for s in P['loops'][0] if s[0] in("inside","outside","bore")]),g),fill=(232,237,242));d.polygon(X([(100,0),(140,0),(140,50),(100,50)],g),fill=(242,140,56))
        else:
            for L in P['loops']:d.polygon(X(poly(L),g),fill=(232,237,242),outline=(255,255,255))
            d.polygon(X([(P['xb1'],P['Ri']),(P['xb2'],P['Ri']),(P['xb2'],P['Rop']),(P['xb1'],P['Rop'])],g),fill=(242,140,56))
    return im.resize((W,H),Image.LANCZOS)
if __name__=="__main__":
    c,o=sys.argv[1:3];a=dict(zip(("x0","x1","rmax","vmax"),map(float,sys.argv[3:7])));panel(c,**a).save(o,quality=84,optimize=True)
