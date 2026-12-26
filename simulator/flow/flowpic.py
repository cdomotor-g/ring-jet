"""Picture of one finished run: water speed, with the solid cross-section on top. usage: flowpic.py CASEDIR OUT.png [xmax] [title]"""
import sys,json,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,matplotlib;matplotlib.use("Agg");import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from matplotlib.colors import LinearSegmentedColormap
from solve import Case;from shape import make
CM=LinearSegmentedColormap.from_list("w",["#071a2b","#0b3a5e","#1377a8","#35b6c9","#a8ecd3","#fff7c2"])
def panel(ax,c,x0=-120,x1=900,vmax=6.,rmax=230):
    C=Case(c);r=json.load(open(c+"/res.json"));P=make(r['p']);ts=C.times();U=np.mean([C.field(t,"U")[0] for t in ts],0)
    z=np.load(c+"/mesh.npz",allow_pickle=True);xy=z['xy']*1e3;cells=z['cells'];q=[xy[np.asarray(k)[np.asarray(k)>=0]] for k in cells]
    ctr=np.array([a.mean(0) for a in q]);m=(ctr[:,0]>x0-40)&(ctr[:,0]<x1+40)&(ctr[:,1]<rmax+40);v=np.linalg.norm(U[:,:2],axis=1)
    for sg in(1,-1):
        ax.add_collection(PolyCollection([q[i]*[1,sg] for i in np.where(m)[0]],array=v[m],cmap=CM,clim=(0,vmax),edgecolors="face",linewidths=.3,rasterized=True))
        if not P.get('pod'):
            from shape import poly
            for L in P['loops']:a=poly(L)*[1,sg];ax.fill(a[:,0],a[:,1],fc="#e8edf2",ec="#fff",lw=.6)
            ax.fill([P['xb1'],P['xb2'],P['xb2'],P['xb1']],[sg*P['Ri'],sg*P['Ri'],sg*P['Rop'],sg*P['Rop']],fc="#f28c38",ec="none")
        else:
            a=np.vstack([s[1] for s in P['loops'][0] if s[0] not in("jet","suction")]);out=np.vstack([s[1] for s in P['loops'][0] if s[0] in("inside","outside","bore")])
            ax.fill([100,140,140,100],[0,0,sg*50,sg*50],fc="#f28c38",ec="none")
            ax.fill(out[:,0],sg*out[:,1],fc="#e8edf2",ec="#fff",lw=.6)
    ax.set_xlim(x0,x1);ax.set_ylim(-rmax,rmax);ax.set_aspect("equal");ax.axis("off");return r
if __name__=="__main__":
    c,o=sys.argv[1:3];f,ax=plt.subplots(figsize=(10,4.6));f.subplots_adjust(0,0,1,1);panel(ax,c,x1=float(sys.argv[3]) if len(sys.argv)>3 else 900)
    if len(sys.argv)>4:ax.text(-110,205,sys.argv[4],color="w",fontsize=13,va="top")
    f.savefig(o,dpi=110,facecolor="#071a2b")
