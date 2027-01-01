"""The preview pictures of the one-pump test pieces. pictures.py ASM_FOLDER OUT_FOLDER pieces|assembly|setup   (ASM_FOLDER: filled by pieces.py, then fit.py)"""
import sys,os,numpy as np,pyvista as pv,matplotlib;matplotlib.use("Agg");import matplotlib.pyplot as plt
H=os.path.dirname(os.path.abspath(__file__));RIG=H+"/..";asm,out,what=sys.argv[1:4];pv.OFF_SCREEN=True
INK,SUB,BG="#22303c","#5b6b79","#fdfdfb";BLUE,GREEN,ORANGE,GREY,YEL="#2f7de1","#16a37f","#f47230","#aab4bd","#e5b93c"
plt.rcParams["font.family"]="DejaVu Sans"
def shot(parts,cam,size,scale=None,up=(0,0,1)):
    """parts: list of (mesh, colour). cam: direction to look from. scale: half the height shown, mm. Gives a cropped picture with a clear background"""
    p=pv.Plotter(off_screen=True,window_size=size);p.enable_anti_aliasing("ssaa")
    for m,c in parts:
        m=m.compute_normals(feature_angle=28,split_vertices=True,auto_orient_normals=False);p.add_mesh(m,color=c,smooth_shading=True,specular=.15,ambient=.28,diffuse=.75)
    b=np.array(parts[0][0].bounds)
    for m,_ in parts[1:]:q=np.array(m.bounds);b[::2]=np.minimum(b[::2],q[::2]);b[1::2]=np.maximum(b[1::2],q[1::2])
    f=b.reshape(3,2).mean(1);d=np.array(cam,float);p.camera.position=f+d/np.linalg.norm(d)*900;p.camera.focal_point=f;p.camera.up=up;p.enable_parallel_projection()
    if scale:p.camera.parallel_scale=scale
    else:p.reset_camera();p.camera.zoom(1.25)
    im=p.screenshot(transparent_background=True,return_img=True);p.close();return im
def place(ax,im,x,y,mm,half):
    h,w=im.shape[:2];s=half/h*2;ax.imshow(im,extent=(x-w*s/2,x+w*s/2,y-half,y+half),zorder=2,interpolation="lanczos")
if __name__=="__main__" and what=="pieces":
    L=[("test_pump_body","Pump body","print 1",BLUE),("test_outlet_fishtail","Outlet 1: fishtail","the new mouth",GREEN),("test_outlet_old","Outlet 2: old","the first design",ORANGE),("test_outlet_plain","Outlet 3: plain","a round nozzle",GREY),
       ("test_pole_socket","Pole socket","print 1",BLUE),("test_impeller","Impeller","new blades",YEL),("test_vanes","Straightening vanes","print 1",YEL),("test_motor_cage","Motor cage","measure your motor first",YEL)]
    fig=plt.figure(figsize=(12.6,8.2),dpi=130,facecolor=BG);ax=fig.add_axes([0,0,1,1]);ax.set_xlim(0,630);ax.set_ylim(0,410);ax.axis("off")
    ax.text(20,384,"What to print: eight pieces, one pump",fontsize=21,weight="bold",color=INK,va="center");ax.text(20,362,"The three outlets swap over on the same body. All drawn to the same scale.",fontsize=12.5,color=SUB,va="center")
    for i,(n,t,s,c) in enumerate(L):
        x=85+153*(i%4);y=262 if i<4 else 92;m=pv.read(f"{RIG}/{n}.stl");im=shot([(m,c)],(1,-1.25,.85),(900,900),85);place(ax,im,x,y,0,82)
        yy=y-85 if i<4 else y-62;ax.text(x,yy,t,ha="center",fontsize=13.5,weight="bold",color=INK,zorder=4);ax.text(x,yy-13,s,ha="center",fontsize=11,color=SUB,zorder=4)
    fig.savefig(out+"/test-pieces.png",facecolor=BG)
TXT=lambda d:f"Agrees: each number is within 20% of the table, and\nfishtail is 5 to 20% ahead of old. Average your five\nreadings, and go by 58 W.\n\nDisagrees: fishtail and old come out level. Then the\nnew mouth isn't worth it, and the sums need fixing.\n\nAll three low by the same share: the motor or blades\nare weaker than assumed, and the mouths are fine."
LAB=[(95,262,"Motor cage","2 screws into the body"),(290,262,"Motor","bolts to the cage"),(355,345,"Impeller","fixed on the shaft"),(745,530,"Pole socket","4 screws into the top"),(555,75,"Pump body",""),(752,185,"Vanes","slide in from the back"),(1060,430,"Outlet","4 long screws from the front")]
CY=lambda x0,x1,r,y=0,z=0:pv.Cylinder(center=((x0+x1)/2,y,z),direction=(1,0,0),radius=r,height=x1-x0,resolution=90)
def parts(shift=None):
    """every piece in its working position; shift moves each one along x for the exploded view"""
    import pickle;M=pickle.load(open(asm+"/asm.pkl","rb"));s=shift or {};g=lambda n:pv.PolyData(M[n][0]+[s.get(n,0),0,0],np.c_[np.full(len(M[n][1]),3),M[n][1]].ravel())
    return {n:g(n) for n in("body","fish","old","plain","socket","impeller","vanes","cage","motor","shaft")}
if __name__=="__main__" and what=="assembly":
    s=dict(cage=-128,motor=-72,shaft=-72,impeller=-16,vanes=62,fish=110,socket=0);P=parts(s);P["socket"].translate((0,0,34),inplace=True)
    col=dict(body=BLUE,fish=GREEN,socket=BLUE,impeller=YEL,vanes=YEL,cage=YEL,motor="#39444e",shaft="#c9d1d8");L=[(P[n],c) for n,c in col.items()]
    im=shot(L,(-.55,-1,.42),(2600,1300));a=im[...,3]>0;ys,xs=np.where(a);im=im[ys.min():ys.max()+1,xs.min():xs.max()+1]
    fig=plt.figure(figsize=(12.6,6.4),dpi=130,facecolor=BG);ax=fig.add_axes([0,0,1,1]);ax.axis("off");w,h=1180,1180*im.shape[0]/im.shape[1];ax.imshow(im,extent=(40,40+w,95,95+h),interpolation="lanczos");ax.set_xlim(0,1260);ax.set_ylim(0,640)
    ax.text(40,606,"How it goes together",fontsize=21,weight="bold",color=INK,va="center");
    for x,y,t,u in LAB:ax.text(x,y,t,fontsize=13,weight="bold",color=INK,ha="center",va="center");ax.text(x,y-19,u,fontsize=11,color=SUB,ha="center",va="center")
    ax.plot([400,468],[315,262],color=SUB,lw=1.2,zorder=5)
    ax.annotate("",(1225,60),(1060,60),arrowprops=dict(arrowstyle="-|>",color=GREEN,lw=3));ax.text(1045,60,"Water goes this way",ha="right",va="center",fontsize=12,color=GREEN,weight="bold")
    fig.savefig(out+"/test-assembly.png",facecolor=BG);print(w,h)
if __name__=="__main__" and what=="setup":
    import json;from matplotlib.patches import Rectangle,Circle,FancyBboxPatch
    E=json.load(open(RIG+"/results/expected-push.json"))["cases"];P=parts();col=dict(body=BLUE,fish=GREEN,socket=BLUE,impeller=YEL,vanes=YEL,cage=YEL,motor="#39444e",shaft="#c9d1d8")
    im=shot([(P[n],c) for n,c in col.items()],(0,-1,0),(1600,1000),80)                                       # true side view, 160 mm high
    fig=plt.figure(figsize=(12.6,9.2),dpi=130,facecolor=BG);ax=fig.add_axes([0,0,1,1]);ax.set_xlim(0,1260);ax.set_ylim(0,920);ax.axis("off");T=lambda x,y,t,s=12.5,c=INK,w="normal",**k:ax.text(x,y,t,fontsize=s,color=c,weight=w,va="center",**k)
    T(40,886,"How to set up the push test",21,w="bold")
    px=400;ya,yh,ys=170,500,830-0;ys=yh+(yh-ya);ax.add_patch(Rectangle((40,60),690,330,color="#d9edfa",zorder=0));ax.plot([40,730],[390,390],color="#8cc3e6",lw=2);T(55,372,"Water: pool, jetty or dam",11.5,SUB)
    ax.add_patch(Rectangle((px-13,ya+35),26,ys-ya-5,color=GREY,zorder=2));ax.add_patch(Rectangle((40,yh-14),690,28,color="#a87d51",zorder=1));ax.add_patch(Circle((px,yh),17,fc="white",ec=INK,lw=3,zorder=5))
    b=[np.array(m.bounds) for m in P.values()];cx=(59+245)/2
    k=330/450*1.9;h,w=im.shape[:2];bb=np.array([P[n].bounds for n in col]);mx=(bb[:,0].min()+bb[:,1].max())/2;mz=(bb[:,4].min()+bb[:,5].max())/2;s=160/h*k;x0=px+(mx-115)*k;y0=ya+mz*k;ax.imshow(im,extent=(x0-w*s/2,x0+w*s/2,y0-h*s/2,y0+h*s/2),zorder=3,interpolation="lanczos");ax.set_xlim(0,1260);ax.set_ylim(0,920)
    ar=lambda a,b,c:ax.annotate("",b,a,arrowprops=dict(arrowstyle="-|>",color=c,lw=4,mutation_scale=18),zorder=6)
    ar((600,ya-25),(700,ya-25),GREEN);T(600,ya-55,"Jet",13,GREEN,"bold");ar((290,ya+5),(190,ya+5),ORANGE);T(60,ya+5,"Push",13,ORANGE,"bold")
    ax.plot([165,px],[ys-20]*2,color=INK,lw=2);ax.plot([50,75],[ys-20]*2,color=INK,lw=2);ax.add_patch(FancyBboxPatch((75,ys-42),90,44,boxstyle="round,pad=0,rounding_size=8",fc="#e8f1fd",ec=BLUE,lw=2));T(120,ys-20,"Scale",13,w="bold",ha="center");T(50,ys-74,"Luggage scale, other end\ntied to something fixed",11.5,SUB);ar((px+20,ys-20),(px+100,ys-20),ORANGE)
    T(px+28,yh+38,"Hinge bolt through the pole",11.5,SUB);T(55,yh+32,"Plank",11.5,SUB);T(px+25,yh+130,"DN40 pipe, 1 m",12)
    for a,b in((ya,yh),(yh,ys-20)):ax.annotate("",(690,b),(690,a),arrowprops=dict(arrowstyle="<->",color=SUB,lw=1.5))
    T(680,(yh+ys-20)/2,"450 mm",12,SUB,ha="right");T(680,(ya+yh)/2+95,"450 mm",12,SUB,ha="right")
    ax.annotate("",(560,390),(560,ya+35),arrowprops=dict(arrowstyle="<->",color="#5b9cc7",lw=1.5));T(548,300,"300 mm\nor more",11.5,"#3b7ba6",ha="right");T(725,40,"Not to scale. Pole, pump and outlet swing together on the hinge.",11,SUB,ha="right")
    x=780;T(x,820,"What to do",16,w="bold")
    for i,t in enumerate(["Put the fishtail outlet on. Pump off, scale zeroed.","Turn up to 40 W on the watt meter.\nWait 20 seconds, read the scale.","Do that five times. Then again at 20 W and 58 W.","Swap to the old outlet, then the plain one.\nSame watts each time."]):y=780-i*56;T(x,y,f"{i+1}.",13,BLUE,"bold");T(x+24,y,t,12.2)
    T(x,540,"What the scale should show",16,w="bold");T(x,512,"Grams, simulated and worked out, not measured",11.5,SUB);X=[x,x+150,x+250,x+350]
    for a,t in zip(X[1:],("20 W","40 W","58 W")):T(a+40,478,t,12.5,SUB,"bold",ha="right")
    for i,(n,t,c) in enumerate((("plain","Plain",GREY),("fishtail","Fishtail",GREEN),("old","Old",ORANGE))):
        y=444-i*36;ax.add_patch(Rectangle((x,y-9),18,18,color=c));T(x+28,y,t,13.5)
        for a,W in zip(X[1:],("20 W","40 W","58 W")):T(a+40,y,str(E[n][W]["scale_g"]),13.5,w="bold",ha="right")
    d=E["fishtail"]["58 W"]["scale_g"]-E["old"]["58 W"]["scale_g"];T(x,312,"How to read it",16,w="bold")
    T(x,182,TXT(d),12,linespacing=1.45);fig.savefig(out+"/test-setup.png",facecolor=BG)
