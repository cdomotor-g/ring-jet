"""One mouth, one pump. usage: one.py OUT MOUTH [h=1.6] [iterations=450] ['{"rt":60}']. All powers are for six pumps at 17.7 L/s."""
import sys;from foam import *;import duct,passage
c,n=sys.argv[1:3];h=float(sys.argv[3]) if len(sys.argv)>3 else 1.6;it=int(sys.argv[4]) if len(sys.argv)>4 else 450;p=json.loads(sys.argv[5]) if len(sys.argv)>5 else {}
shutil.rmtree(c,ignore_errors=True);os.makedirs(c);t0=time.time()
fluid(c,1.,1,None,{});W,rc=passage.mesh(c,p,n,h);assert rc==0,"mesh"
C=Case(c);V=C.vol();nc=C.nc;z=passage.pumpzone(C);k,st=C.b['din'];Ai=-C.Sf[st:st+k][:,0].sum();q=Q0/12;L=(duct.XP2-duct.XP1)*1e-3;ub=q/(V[z].sum()/L);tm=time.time()-t0
u=np.zeros((nc,3));A=np.interp(C.Cc[:,0]*1e3,[90,107,139,180],[Ai,V[z].sum()/L,V[z].sum()/L,Ai]);u[:,0]=q/A
fluid(c,q/Ai,it,ub,{"front|back":("","",SYM),"din":(f"type pressureInletVelocity;value uniform ({q/Ai} 0 0);","type totalPressure;p0 uniform 0;value uniform 0;","in"),"dout":("type inletOutlet;inletValue uniform (0 0 0);value uniform (0 0 0);","type fixedValue;value uniform 0;","out"),"duct|mouth|hub":NOSLIP},init=dict(U=nonuni(u)),wi=20,keep=8,relax=(.4,.8,.6))
rc=sh(c,"rm -rf 1 constant/polyMesh/sets && simpleFoam","log.s");R=[]
for t in C.times():
    p_,pb=C.field(t,"p");u,ub_=C.field(t,"U");P=grad(c,t)*(u[z][:,0]*V[z]).sum()*12000;a=flux(C,p_,u,ub_,pb,'din');b=flux(C,p_,u,ub_,pb,'dout');J=b[2]*12
    R.append((P,P+12*(-a[1])-12*b[1],P+12*(-a[1])-J*J/(2*1000*Q0),J))
R=np.array(R);xf=duct.XP1*1e-3;s=z[C.Cc[z,0]<xf+.0015];us=u[s,0];vs=V[s];mu=(us*vs).sum()/vs.sum();un=float(np.sqrt(((us/mu-1)**2*vs).sum()/vs.sum()))
r=dict(mouth=n,p=p,cells=nc,pump=float(np.median(R[:,0])),loss=float(np.median(R[:,1])),waste=float(np.median(R[:,2])),jet=float(np.median(R[:,3])),spread=float(R[:,2].std()),uneven=un,hist=R[:,2].round(1).tolist(),rc=rc,tmesh=round(tm),t=round(time.time()-t0),h=h,its=C.times()[-1])
json.dump(r,open(c+"/res.json","w"));print(json.dumps(r),flush=True)
