"""Old mouth beside new, unrolled at the pump centres and coloured by water speed. usage: mouthpic.py OUT.png OLDCASE OLDNAME NEWCASE NEWNAME oldW newW"""
import sys,json,numpy as np;from foam import Case;import duct
import matplotlib;matplotlib.use("Agg");import matplotlib.pyplot as plt;from matplotlib.tri import Triangulation,LinearTriInterpolator
out,a,an,b,bn,wa,wb=sys.argv[1:8]
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":15,"text.color":"w","axes.labelcolor":"w","xtick.color":"w"});cm=plt.get_cmap("turbo");fig,ax=plt.subplots(1,2,figsize=(12,7.9),facecolor="#071a2b")
for x,c,n,w,t in((ax[0],a,an,wa,"Old mouth"),(ax[1],b,bn,wb,"New fishtail mouth")):
    C=Case(c);C.vol();u,_=C.field(C.times()[-1],"U");s=np.linalg.norm(u,axis=1);X=C.Cc*1e3;r=np.hypot(X[:,1],X[:,2]);y=np.arctan2(X[:,1],X[:,2]);M=duct.build({},n);W=M['W']
    mid=np.interp(X[:,0],[62,100,W.xb2,W.x1-40,W.x1],[W.rc,W.rc,W.rc,(W.rin(W.x1-40)+W.rout(W.x1-40))/2,(W.rin(W.x1)+W.rout(W.x1))/2])
    k=abs(r-mid)<np.interp(X[:,0],[W.xb2,W.x1],[1.6,1.6]);px,py,ps=X[k,0],y[k]*W.rc,s[k]
    gx=np.linspace(66,W.x1-1,900);gy=np.linspace(0,np.radians(30)*W.rc,260);T=Triangulation(px,py);G=LinearTriInterpolator(T,ps)(*np.meshgrid(gx,gy)).filled(np.nan)
    from scipy.spatial import cKDTree;from scipy.ndimage import gaussian_filter
    d,i=cKDTree(np.c_[px,py]).query(np.stack(np.meshgrid(gx,gy),-1));G=np.where(np.isnan(G),ps[i],G)
    G=gaussian_filter(G,(1.2,3.5))
    lim=np.array([M['f'](q)[:,1].max()*W.rc if (not M['xa'] or q>=M['xa']) and (not M['xb'] or q<=M['xb']) else 1e9 for q in gx]);G[gy[:,None]>lim[None]]=np.nan
    B=np.array([(lambda q:q[0][:,1].max()*W.rc if not q[1] else 0)(duct.core(q,"tail" in n,W.rc,M['f'](q))) for q in gx]);G[gy[:,None]<B[None]]=np.nan
    D=np.radians(60)*W.rc;x.set_facecolor("#f47230")
    for j in(0,1):
        for g in(1,-1):x.pcolormesh(gx,j*D+g*gy,G,cmap=cm,vmin=0,vmax=6,shading="gouraud",rasterized=True)
        m=B>0;x.fill_between(gx[m],j*D-B[m],j*D+B[m],color="#8fa3ab",lw=0)
    x.set_xlim(66,W.x1-1);x.set_ylim(-D/2,1.5*D);x.set_aspect("equal");x.set_xticks([]);x.set_yticks([]);[q.set_visible(False) for q in x.spines.values()]
    x.set_title(f"{t}: {w} W wasted",loc="left",fontsize=20,fontweight="bold")
m=plt.cm.ScalarMappable(norm=plt.Normalize(0,6),cmap=cm);fig.subplots_adjust(left=.012,right=.988,top=.945,bottom=.12,wspace=.03);q=fig.add_axes([.32,.075,.36,.02]);fig.colorbar(m,cax=q,orientation="horizontal").set_label("water speed, m/s")
fig.text(.015,.05,"water goes left to right\ntwo of the six pumps",fontsize=13,va="center");fig.text(.985,.05,"orange: solid plastic\ngrey: motor and hub",fontsize=13,ha="right",va="center");fig.savefig(out,dpi=100)
