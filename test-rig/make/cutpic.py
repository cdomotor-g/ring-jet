"""Cut through the middle of the old and the new outlet, with water speed from the flow runs. cutpic.py CASE_OLD CASE_NEW OUT.png"""
import sys,os;H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H)
from flow import *;import json,matplotlib;matplotlib.use("Agg");import matplotlib.pyplot as plt
from scipy.spatial import cKDTree;from matplotlib.collections import PolyCollection;from matplotlib.path import Path as MP;from matplotlib.patches import PathPatch
INK,SUB,BG="#22303c","#5b6b79","#fdfdfb";plt.rcParams["font.family"]="DejaVu Sans"
def solidcut(f,plane):
    """wall outline where the plane cuts an STL (mm)"""
    m=trimesh.load(f,file_type="stl");m.apply_scale(1000 if abs(m.extents).max()<1 else 1);m.merge_vertices();s=m.section(plane_normal=[0,1,0],plane_origin=[0,plane,0]);P=[];
    for d in s.discrete:P.append(np.asarray(d)[:,[0,2]])
    v=np.vstack([np.vstack([q,q[:1]]) for q in P]);c=np.concatenate([[1]+[2]*(len(q)-1)+[79] for q in P]);return MP(v,c)
side=lambda x,z:99.*((x>94)&(x<136)&(abs(z)>28.9))                                             # keeps the water outside the body apart from the water inside it
def field(c):
    C=Case(c);t=C.times()[-1];u,_=C.field(t,"U");x=C.Cc*1e3;k=x[:,1]<2.2;return cKDTree(np.c_[x[k][:,[0,2]],side(x[k][:,0],x[k][:,2])]),np.hypot(u[k][:,0],u[k][:,2]),u[k],x[k]
if __name__=="__main__":
    fig=plt.figure(figsize=(12.6,10.6),dpi=130,facecolor=BG);X,Z=np.meshgrid(np.arange(48,345,.5),np.arange(-52,40,.5));G=np.c_[X.ravel(),Z.ravel(),side(X.ravel(),Z.ravel())]
    fig.text(.032,.962,"Inside the pump mouth: first design and new one",fontsize=21,weight="bold",color=INK,va="center");fig.text(.032,.931,"Cut down the middle. Colour is water speed at the same flow, from the simulation.",fontsize=12.5,color=SUB,va="center")
    for i,(c,t,s) in enumerate(((sys.argv[1],"Old outlet","opens suddenly, so the water breaks away and swirls"),(sys.argv[2],"New fishtail outlet","changes shape slowly, so more of the water flows smoothly"))):
        ax=fig.add_axes([.032,.515-.435*i,.936,.365],facecolor=BG);T,sp,u,x=field(c);d,j=T.query(G,k=4);w=1/(d+.15);v=((sp[j]*w).sum(1)/w.sum(1)).reshape(X.shape)
        im=ax.imshow(v,extent=(48,345,-52,40),origin="lower",cmap="YlGnBu",vmin=0,vmax=6,interpolation="bilinear",aspect="equal")
        for n,col in(("body","#4a5966"),("hub","#222c35")):ax.add_patch(PathPatch(solidcut(f"{c}/constant/triSurface/{n}.stl",.05),fc=col,ec="none",zorder=3))
        W=json.load(open(c+"/res.json"));r=W["Pw"];ax.set_xlim(48,345);ax.set_ylim(-52,40);ax.set_xticks([]);ax.set_yticks([]);[q.set_visible(False) for q in ax.spines.values()]
        fig.text(.032,.893-.435*i,t,fontsize=15,weight="bold",color=INK,va="center");fig.text((.14,.222)[i],.893-.435*i,s,fontsize=12.5,color=SUB,va="center");fig.text(.968,.893-.435*i,f"pump work needed: {r:.0f} W",fontsize=13,weight="bold",color=INK,va="center",ha="right")
        for a,z,n in((77,0,"motor"),):ax.text(a,z,n,color="white",ha="center",va="center",fontsize=11,zorder=5)
    cb=fig.add_axes([.34,.045,.32,.014]);b=fig.colorbar(im,cax=cb,orientation="horizontal");b.outline.set_visible(False);b.ax.tick_params(colors=SUB,length=0);b.set_label("water speed, m/s",color=SUB,fontsize=11.5)
    fig.savefig(sys.argv[3],facecolor=BG)
