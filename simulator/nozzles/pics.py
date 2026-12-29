"""The pictures. usage: pics.py bars OUT.png | pics.py flow OUT.png RUNDIR slit n12 [name ...]"""
import sys,os,json;H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H)
import numpy as np,matplotlib;matplotlib.use("Agg");import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
BG,INK,MUTE="#071a2b","#ffffff","#a9b8c4";plt.rcParams.update({"font.family":"DejaVu Sans","font.size":15,"text.color":INK,"axes.labelcolor":INK,"xtick.color":MUTE,"ytick.color":INK})
SEA=LinearSegmentedColormap.from_list("sea",["#0b2438","#12497a","#257de0","#5fc4ee","#d6f6ff","#ffffff"])
def bars(out):
    S={r['n']:r for r in json.load(open(H+"/../results/nozzles/summary.json"))};rows=[("plain6","Plain jets, no ring\n6 pumps"),("slit","Best slit ring\n6 pumps"),("n6","6 nozzles\n6 pumps"),("n6r40","6 nozzles, 80 mm tube\n6 pumps"),("n6s2","12 nozzles\n6 pumps"),("n8","8 nozzles\n8 smaller pumps"),("n12","12 nozzles\n12 smaller pumps"),("n12r40","12 nozzles, 80 mm tube\n12 smaller pumps")];rows=[r for r in rows if r[0] in S]
    f,ax=plt.subplots(1,2,figsize=(14,10.2),facecolor=BG,sharey=True);y=np.arange(len(rows))
    for j,(a,t) in enumerate(zip(ax,("Standing still","At 1 m/s"))):
        a.set_facecolor(BG)
        for i,(n,_) in enumerate(rows):
            r=S[n];v,s=r['own_loss'][j],r['same_loss'][j];c="#3987e5" if n not in("plain6","slit") else "#7d8f9d"
            a.barh(i,v,.56,color=c,lw=0)
            if s-v>.5:a.barh(i,s-v-.35,.56,left=v+.35,facecolor="none",edgecolor=c,hatch="///",lw=1.2)
            a.text(v-1.2,i,f"{v:.0f} N",va="center",ha="right",fontsize=18,fontweight="bold",color="#071a2b")
        a.axvline(S['slit']['own_loss'][j],color=MUTE,lw=1.2,ls=(0,(4,4)),zorder=0);a.set_xlim(0,80 if not j else 64);a.set_ylim(len(rows)-.5,-.6);a.set_title(t,loc="left",fontsize=20,fontweight="bold",pad=10);a.set_xticks([]);a.tick_params(length=0);[q.set_visible(False) for q in a.spines.values()]
    ax[0].set_yticks(y,[t for _,t in rows],fontsize=15);f.suptitle("Push on 350 W from the battery (simulated)",x=.02,ha="left",fontsize=24,fontweight="bold",y=.975)
    f.text(.02,.03,"Striped: push lost because smaller pumps and motors waste more (blades simulated, motors estimated).   Dashed line: the slit ring.",fontsize=13.5,color=MUTE);f.subplots_adjust(left=.215,right=.985,top=.865,bottom=.08,wspace=.04);f.savefig(out,dpi=100,facecolor=BG)
def flow(out,R,names):
    from nozzle import bodies,Case,rot
    from scipy.spatial import cKDTree
    T=dict(slit="Best slit ring",n6="6 round nozzles",n12="12 round nozzles",n6s2="12 nozzles from six pumps",n8="8 round nozzles",n12r40="12 nozzles, 80 mm tube",n12open="12 nozzles, no tail");f=plt.figure(figsize=(15,5.1*len(names)+1.0),facecolor=BG);hh=f.get_figheight()
    for i,n in enumerate(names):
        c=f"{R}/{n}_u10";p=json.load(open(c+"/res.json"))['p'];P=bodies(p);C=Case(c);C.vol();u,_=C.field(C.times()[-1],"U");X=C.Cc*1e3;k=(X[:,0]>-80)&(X[:,0]<620)&(np.hypot(X[:,1],X[:,2])<230);K=cKDTree(X[k]);S=np.linalg.norm(u,axis=1)[k];dm=P['dom']
        def at(x,r,t):q=np.abs((t+dm)%(2*dm)-dm);d,j=K.query(np.stack([x,r*np.sin(q),r*np.cos(q)],-1).reshape(-1,3),k=4);w=1/(d+.3)**2;return ((S[j]*w).sum(1)/w.sum(1)).reshape(r.shape)
        y0=(5.1*(len(names)-1-i)+1.25)/hh;a=f.add_axes([.01,y0,.655,4.3/hh]);x,r=np.meshgrid(np.linspace(-45,610,1500),np.linspace(0,150,360))
        for s,t in((1,0.),(-1,dm)):
            a.pcolormesh(x,s*r,at(x,r,np.full(r.shape,t)),cmap=SEA,vmin=0,vmax=5,shading="gouraud",rasterized=True)
            for b,co in((P['body'],"#f47230"),(P['hubs'][0],"#93a4ae")):
                m=rot(b,t if t==0 else -t).transform(np.array([[1,0,0,0],[0,0,1,0],[0,-1,0,0]],float)).slice(.01)
                for q in m.to_polygons():
                    q=np.asarray(q)
                    if q[:,1].min()>0:a.fill(q[:,0],s*q[:,1],color=co,lw=0)
        a.set_xlim(-45,610);a.set_ylim(-150,150);a.set_aspect("equal",anchor="W");a.axis("off");a.text(-40,138,"cut through a nozzle" if n!="slit" else "cut through a pump",fontsize=13,color=MUTE,va="top");a.text(-40,-146,"cut between two nozzles" if n!="slit" else "cut between two pumps",fontsize=13,color=MUTE)
        b=f.add_axes([.675,y0,.32,4.3/hh]);v=np.linspace(-125,125,520);Y,Z=np.meshgrid(v,v);xx=P['xj']+(P['xe']-P['xj'])*.5 if P['xe']>P['xj'] else P['xj']+20.;r=np.hypot(Y,Z);G=at(np.full(Y.shape,xx),r,np.arctan2(Y,Z));b.pcolormesh(Y,Z,G,cmap=SEA,vmin=0,vmax=5,shading="gouraud",rasterized=True)
        q=np.linspace(0,2*np.pi,400);Rs=P['Rs'];b.fill(np.r_[(Rs+1.8)*np.cos(q),Rs*np.cos(q[::-1])],np.r_[(Rs+1.8)*np.sin(q),Rs*np.sin(q[::-1])],color="#f47230",lw=0);b.set_xlim(-125,125);b.set_ylim(-125,125);b.set_aspect("equal");b.axis("off");b.text(-120,118,"end on, just behind the openings",fontsize=13,color=MUTE,va="top");a.set_title(T.get(n,n),loc="left",fontsize=20,fontweight="bold")
    e=f.add_axes([.69,.5/hh,.28,.16/hh]);f.colorbar(plt.cm.ScalarMappable(norm=plt.Normalize(0,5),cmap=SEA),cax=e,orientation="horizontal").outline.set_visible(False);e.tick_params(length=0,labelsize=12);e.set_title("water speed, m/s",fontsize=13,loc="left");f.text(.012,.5/hh,"Simulated, standing still. Orange: plastic. Grey: motors.",fontsize=14,color=MUTE);f.savefig(out,dpi=90,facecolor=BG)
if __name__=="__main__":bars(sys.argv[2]) if sys.argv[1]=="bars" else flow(sys.argv[2],sys.argv[3],sys.argv[4:])
