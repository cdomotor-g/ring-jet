import sys,json,numpy as np,matplotlib;matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from matplotlib.colors import LinearSegmentedColormap
from scipy.interpolate import LinearNDInterpolator
from run2d import Case
from geo import profile
c,out=sys.argv[1:3];r=json.load(open(c+"/res.json"));P=profile(**r["kw"]);C=Case(c);t=C.times()[-1];u,_=C.field(t,"U")
m=np.load(c+"/mesh.npz");xy=m["xy"]*1e3;ce=m["cells"]
sp=np.linalg.norm(u,axis=1)
ink="#0b0b0b";sec="#52514e";srf="#fcfcfb"
cm=LinearSegmentedColormap.from_list("b",["#ffffff","#cde2fb","#9ec5f4","#5598e7","#2a78d6","#1c5cab","#0d366b"])
fig=plt.figure(figsize=(12,8.2),facecolor=srf);ax=fig.add_axes([.02,.1,.96,.74])
polys=[xy[q[q>=0]] for q in ce];pick=[i for i,p in enumerate(polys) if -260<p[:,0].mean()<760 and p[:,1].min()<290]
vmax=np.ceil(np.percentile(sp,99.9)*2)/2
for sg in(1,-1):
    ax.add_collection(PolyCollection([polys[i]*[1,sg] for i in pick],array=sp[pick],cmap=cm,clim=(0,3.5),edgecolors="face",linewidths=.2,rasterized=True))
cc=np.c_[C.Cc[:,0],np.hypot(C.Cc[:,1],C.Cc[:,2])]*1e3;f=LinearNDInterpolator(cc,np.c_[u[:,0],(u[:,1]*C.Cc[:,1]+u[:,2]*C.Cc[:,2])/np.hypot(C.Cc[:,1],C.Cc[:,2])])
X,Y=np.meshgrid(np.linspace(-250,750,260),np.linspace(2,280,90));F=f(X,Y);U,V=F[...,0],F[...,1]
def ins(pts):
    from matplotlib.path import Path
    return Path(pts).contains_points(np.c_[X.ravel(),Y.ravel()]).reshape(X.shape)
I=np.vstack([P["inner_front"],P["inner_rear"]]);O=np.vstack([P["outer_front"],P["outer_rear"][::-1]])
ring=np.array([[P['xb1'],P['Ri']],[P['xb2'],P['Ri']],[P['xb2'],P['Rop']],[P['xb1'],P['Rop']]])
M=ins(I)|ins(O)|ins(ring);U=np.where(M,np.nan,U);V=np.where(M,np.nan,V)
seed=np.array([[-150,20],[-150,60],[-120,100],[-90,140],[-40,170],[20,190],[-170,140],[130,30],[130,60],[230,100],[300,82],[300,40],[500,60],[500,30],[500,95],[450,150],[600,170],[300,230]])
for sg in(1,-1):
    ax.streamplot(X[0],Y[:,0]*1. if sg>0 else -Y[::-1,0],U if sg>0 else U[::-1],V if sg>0 else -V[::-1],start_points=seed*[1,sg],color=sec,linewidth=.8,arrowsize=1,density=8,broken_streamlines=True)
for sg in(1,-1):
    for q,col in((I,"#8a8984"),(O,"#8a8984"),(ring,"#d9d8d3")):ax.fill(q[:,0],q[:,1]*sg,color=col,ec=ink,lw=.8,zorder=5)
    ax.text((P['xb1']+P['xb2'])/2,sg*(P['Ri']+P['Rop'])/2,"pumps",ha="center",va="center",fontsize=11,color=ink,zorder=6)
ax.set_xlim(-250,740);ax.set_ylim(-265,265);ax.set_aspect("equal");ax.axis("off")
def lab(t,xy_,xt,ha="center"):ax.annotate(t,xy_,xt,fontsize=12.5,color=ink,ha=ha,va="center",zorder=8,arrowprops=dict(arrowstyle="-",color=ink,lw=.9),bbox=dict(fc=srf,ec="none",pad=2.5,alpha=.92))
lab("Slit intake feeds the pumps",(6,104),(-120,222))
lab("Ring jet leaves a %g mm slit"%r["kw"]["s"],(P['xj'],P['rs']+6),(330,222))
lab("Water dragged\nthrough the middle",(60,0),(-160,0))
lab("Mixed stream, pushes the boat forward",(480,-78),(560,-215))
sm=plt.cm.ScalarMappable(cmap=cm);sm.set_clim(0,3.5);cb=fig.colorbar(sm,cax=fig.add_axes([.33,.065,.34,.018]),orientation="horizontal");cb.outline.set_visible(False);cb.set_label("Water speed, metres per second",color=sec,fontsize=11);cb.ax.tick_params(colors=sec,labelsize=10)
fig.text(.03,.945,sys.argv[3],fontsize=18,color=ink,weight="bold");fig.text(.03,.9,sys.argv[4],fontsize=12.5,color=sec)
fig.savefig(out,dpi=110,facecolor=srf)
