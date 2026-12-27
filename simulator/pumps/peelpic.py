"""The pump ring and nozzle with the outer half peeled off, old beside new. usage: peelpic.py OLD.step NEW.step OUT.png"""
import cadquery as cq,sys,numpy as np
from PIL import Image,ImageDraw,ImageFont
from concurrent.futures import ProcessPoolExecutor
RC=99.5
def load(a):
    f,i=a;S=cq.importers.importStep(f).solids().vals();s=S[i]
    if i in(3,4):s=s.intersect(cq.Workplane("YZ",origin=(60,0,0)).circle(RC).extrude(200).val())
    v,t=s.tessellate(.08,.12);return i,np.array([p.toTuple() for p in v]),np.array(t)
def draw(g,C,W,H,foc,frm,span):
    """tiny software renderer: straight-on view, nearest surface wins, shaded by how it faces the lights"""
    f=np.array(foc,float);d=f-np.array(frm,float);d/=np.linalg.norm(d);rt=np.cross(d,[0,0,1.]);rt/=np.linalg.norm(rt);up=np.cross(rt,d);k=W/span;Z=np.full((H,W),1e9);I=np.ones((H,W,3))
    L=[(.75,np.array([-.35,-.55,.76])),(.35,np.array([.8,-.5,.3]))]
    for i,v,t in g:
        q=v-f;P=np.c_[W/2+k*q@rt,H/2-k*q@up,q@d];T=P[t];n=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]);ln=np.linalg.norm(n,axis=1);ok=ln>1e-9;n[ok]/=ln[ok,None]
        # smooth shading: average the normals of facets that meet at a shared vertex of one face
        N=np.zeros_like(v);[np.add.at(N,t[:,j],n*ln[:,None]) for j in range(3)];N/=np.linalg.norm(N,axis=1)[:,None]+1e-12;NT=N[t];c=np.array(C(i));lo=np.floor(T[:,:,:2].min(1)).astype(int);hi=np.ceil(T[:,:,:2].max(1)).astype(int)
        for j in np.where(ok&(n@d<.0)&(hi[:,0]>=0)&(hi[:,1]>=0)&(lo[:,0]<W)&(lo[:,1]<H))[0]:
            x0,y0=max(lo[j,0],0),max(lo[j,1],0);x1,y1=min(hi[j,0]+1,W),min(hi[j,1]+1,H);A,B,D=T[j];den=(B[1]-D[1])*(A[0]-D[0])+(D[0]-B[0])*(A[1]-D[1])
            if abs(den)<1e-9 or x1<=x0 or y1<=y0:continue
            X,Y=np.meshgrid(np.arange(x0,x1)+.5,np.arange(y0,y1)+.5);a=((B[1]-D[1])*(X-D[0])+(D[0]-B[0])*(Y-D[1]))/den;b=((D[1]-A[1])*(X-D[0])+(A[0]-D[0])*(Y-D[1]))/den;e=1-a-b
            z=a*A[2]+b*B[2]+e*D[2];S=Z[y0:y1,x0:x1];m=(a>=-1e-6)&(b>=-1e-6)&(e>=-1e-6)&(z<S)
            if not m.any():continue
            S[m]=z[m];w=a[m][:,None]*NT[j,0]+b[m][:,None]*NT[j,1]+e[m][:,None]*NT[j,2];w=np.where((w@n[j]>.85)[:,None],w,n[j]);sh=.30+sum(s*np.clip(w@l,0,1) for s,l in L);I[y0:y1,x0:x1][m]=np.clip(c*sh[:,None],0,1)
    return Image.fromarray((I*255).astype("uint8"))
def one(a):
    f,t=a;col={0:(.93,.94,.95),3:(.20,.48,.62),4:(.22,.66,.60)};C=lambda i:col.get(i) or ((.95,.76,.25) if i<19 else (.96,.45,.19) if i<25 else (.80,.87,.88))
    im=draw([load((f,i)) for i in [0,3,4,*range(13,31)]],C,1600,1480,(172,0,0),(70,-420,250),300).resize((800,740),3);d=ImageDraw.Draw(im);d.text((24,14),t,fill=(13,33,41),font=ImageFont.truetype("DejaVuSans-Bold.ttf",27));return im
if __name__=="__main__":
    with ProcessPoolExecutor(2) as ex:a,b=ex.map(one,[(sys.argv[1],"Old: blunt outlets"),(sys.argv[2],"New: fishtail outlets")])
    o=Image.new("RGB",(1610,740),(255,255,255));o.paste(a,(0,0));o.paste(b,(810,0));o.save(sys.argv[3])
