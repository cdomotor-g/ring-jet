"""Parametric cross-section of the ring-jet (mm). x = flow direction, r = distance from the centre line.
build(p) returns closed loops. Each loop is a list of segments (name, points, fine). The solid is inside the loop.
Every shape is one wall section with a channel cut through it: intake -> pump block -> slot."""
import numpy as np
BASE=dict(kind="ring",Rin=76.,rt=76.,s=12.,Lm=120.,re=None,kt=3.2,an=58.,intake="front",xi=0.,gap=20.,lip=14.,ib=0.,ja=0.,th=0.,e=0.,J=None,ci=None,co=None)       # ja: jet angle, degrees toward the centre line (minus = outward). ib: how far the inside wall swells into the tube halfway, minus hollows it out
TB,TO,WP,LP=4.15,7.7,37.35,80.          # bore wall, hull shell, pump annulus height, pump block length
LIP,TE=1.5,1.5
def smooth(x0,r0,x1,r1,n=24):
    t=np.linspace(0,1,n);return np.c_[x0+(x1-x0)*t,r0+(r1-r0)*(3*t**2-2*t**3)]
def ell(xc,rc,a,b,t0,t1,n=20):
    t=np.radians(np.linspace(t0,t1,n));return np.c_[xc+a*np.cos(t),rc+b*np.sin(t)]
LA=40.          # an outward jet bends over the last 40 mm; an inward one over the whole nozzle
lift=lambda ja:4/27*LA*float(np.tan(np.radians(max(-ja,0))))      # the lip inside the slot grows by this much, so the inner wall has room to dip before it turns outward
STEEP=(.27,1.)                          # a tail can only close by 15 or open by 45 degrees: with no tail the outlet IS the slot ring
# ---- aimed openings, several jets, drawn curves. A shape that uses none of them never comes here
def fancy(p):return any(p.get(k) for k in("J","th","e","ci","co"))
def jets(p):
    """the outlet jets, front to back: [mm behind the earliest place a jet can sit, slit width, degrees the whole opening turns toward the centre line]"""
    J=p.get("J");return sorted(([float(v) for v in j] for j in J),key=lambda j:j[0]) if J else [[float(p["e"]),float(p["s"]),float(p["th"]+p["ja"])]]
def curve(c):
    """drawn curve: points [where 0..1, mm], level and zero at both ends, smooth through every point"""
    if not c:return lambda u:0.
    q=[[0.,0.]]
    for a,b in sorted([float(a),float(b)] for a,b in c):
        if a-q[-1][0]>.0299 and a<=.9701:q.append([a,b])                          # points on top of each other would fold the wall
    q.append([1.,0.]);n=len(q);h=[max(q[i+1][0]-q[i][0],1e-6) for i in range(n-1)];d=[(q[i+1][1]-q[i][1])/h[i] for i in range(n-1)]
    m=[0.]+[(d[i-1]*h[i]+d[i]*h[i-1])/(h[i-1]+h[i]) for i in range(1,n-1)]+[0.]
    def f(u):
        if u<=0 or u>=1:return 0.
        i=0
        while i<n-2 and q[i+1][0]<u:i+=1
        t=(u-q[i][0])/h[i];return q[i][1]*(1+2*t)*(1-t)**2+m[i]*h[i]*t*(1-t)**2+q[i+1][1]*t*t*(3-2*t)+m[i+1]*h[i]*t*t*(t-1)
    return f
WIDE,TN=1.35,3.                         # a channel starts its turn this much wider than its slit; nose thickness of a splitter ring
def node(x,r,j):
    """one slit whose inside edge is at (x,r). The channel comes in level, turns by the whole angle and runs straight to the opening"""
    _,s,a=j;t=np.radians(a);c,n=np.cos(t),np.sin(t);Lc,Rb=.8*s,s+4.;up=0. if a>=0 else -Lc*n+(Rb+s/2)*(1-c)
    A=(x+LIP*n,r+LIP*c+up);B=(A[0]+s*n,A[1]+s*c);E=((A[0]+B[0])/2,(A[1]+B[1])/2);k=1 if a>=0 else -1
    return dict(x=x,r=r,s=s,a=a,t=t,A=A,B=B,Lc=Lc,Rb=Rb,S=(E[0]-Lc*c-Rb*n*k,E[1]+Lc*n+k*Rb*(1-c)))
def channel(N,out,m=26):
    """one wall of the turning channel, from where the turn starts to the edge of the slit"""
    s,Rb,La=N["s"],N["Rb"],N["Rb"]*abs(N["t"]);T=La+N["Lc"];k=1 if N["t"]>=0 else -1;a=[]
    for i in range(m):
        l=T*i/(m-1);f=min(l,La)/Rb;q=l-min(l,La);x=N["S"][0]+Rb*np.sin(f)+q*np.cos(f);r=N["S"][1]-k*(Rb*(1-np.cos(f))+q*np.sin(f));v=l/T
        h=s*(WIDE-.5-(WIDE-1)*(3*v*v-2*v**3)) if out else -s/2;a.append([x+h*k*np.sin(f),r+h*np.cos(f)])
    return np.array(a)
def dims2(P):
    if P['intake']=="outside":P['an']=min(P['an'],max(P['xi'],20))
    Lb=45.;rt,Rin,Lm=P['rt'],P['Rin'],P['Lm'];js=jets(P);xb1=100. if P['intake']=="front" else P['xi']+90.;xb2=xb1+LP
    C=curve(P['ci']);x1=xb2+65.+js[0][0];xe=x1+js[-1][0]-js[0][0]+Lm+5
    def bore_at(x,x1,xe):
        t=min(max((x-Lb)/max(x1-10-Lb,1),0),1);return max(12.,Rin+(rt-Rin)*(3*t**2-2*t**3)-P['ib']*16*t*t*(1-t)**2+C((x-Lb)/(xe-Lb)))
    for _ in range(12):
        X1,XE=x1,xe;Ri=max(bore_at(x,x1,xe) for x in np.linspace(xb1-20,xb2+5,17))+TB;Rop=Ri+WP;Rh=max(Rop+TO,0 if P['intake']=="front" else Rin+P['lip']+6)
        N=[];x,r=x1,bore_at(x1,x1,xe)
        for k,j in enumerate(js):
            if k:
                q=N[-1];z=node(0.,0.,j);x=max(x1+j[0]-js[0][0],max(q["B"][0],q["x"])+30-z["S"][0]);r=max(12.,q["D"]+C((x-Lb)/(xe-Lb)))
            z=node(x,r,j);z["D"]=z["B"][1]-C((z["B"][0]-Lb)/(xe-Lb));N.append(z)
        Rm=N[-1]["B"][1];want=P['re'] or Rm;Re=float(np.clip(want,Rm-STEEP[0]*Lm,Rm+STEEP[1]*Lm));xe=N[-1]["B"][0]+Lm
        a=N[0];c0=sum(WIDE*j[1] for j in js)+TN*(len(js)-1);si=a["S"][1]-a["s"]/2;b=a["x"]-a["S"][0]
        Lnz=max(65.,1.5*abs(Ri-si)+b,1.5*(Rop-si-c0)+b,1.9*(Rh-Re-TE)+12-(xe-x1));x1=xb2+Lnz+js[0][0]
    P.update(Lb=Lb,xb1=xb1,xb2=xb2,xj=X1,Ri=Ri,Rop=Rop,Rh=Rh,rs=N[0]["A"][1],Rm=Rm,re=Re,Lnz=Lnz,xe=N[-1]["B"][0]+Lm,te=TE,want=want,N=N,XE=XE,s=min(j[1] for j in js),clash=0.)
    P['flare']=float(np.degrees(np.arctan2(Re-Rm,max(Lm,1))));P['slope']=float(np.degrees(np.arctan2(Rin-rt,X1-10-Lb)))
    P['bore']=lambda x:float(bore_at(x,X1,XE));P['C']=lambda x:C((x-Lb)/(XE-Lb));return P
def tail2(P):
    N=P['N'][-1];b0=N["D"];c,Re=P['C'],P['re'];o=[]
    for x,y in smooth(N["B"][0],b0,P['xe'],Re,40):o.append([x,max(10.,y+c(x))])
    o[0]=list(N["B"]);o[-1][1]=Re;return np.array(o)
def back2(P,seg,loops):
    """slits, channels, splitter rings and tail for aimed or several jets"""
    N,B,xb2=P['N'],P['bore'],P['xb2'];n=len(N);x0=xb2+5;f=lambda x,A:float(np.interp(x,*np.asarray(A).T))
    c=[sum(WIDE*z["s"] for z in N[k:])+TN*(n-1-k) for k in range(n)]+[0.]
    clear=lambda a,g:np.array([[x,max(r,g(x)+LIP)] for x,r in a[:-1]]+[a[-1]])
    a=N[0];ch=channel(a,0);W=clear(np.vstack([smooth(x0,P['Ri'],ch[0,0],ch[0,1],36),ch[1:]]),B);k0=len(W)-25
    seg("bore",[[a["x"],a["r"]],a["A"]],2);seg("inside",W[k0-1:][::-1],1);seg("inside",W[:k0][::-1]);seg("inside",over([W[0],[xb2,P['Ri']]],B))
    seg("jet",[[xb2,P['Ri']],[xb2,P['Rop']]])
    lvl=lambda A,x:f(x,A[:len(A)-25])                                       # the inner wall of this channel, ahead of the turn
    xn=a["S"][0]-(6 if n>1 else 0);D=[smooth(x0,P['Rop'],xn,lvl(W,xn)+c[0],36)]
    for k in range(n-1):
        z,y=N[k],N[k+1];xn=z["S"][0]-6;yb=lvl(W,xn)+WIDE*z["s"];co=channel(z,1);low=np.vstack([[[xn,yb]],co]);ci=channel(y,0)
        C=P['C'];ring=np.array([[x,max(12.,z["D"]+C(x))] for x in np.linspace(z["B"][0],y["x"],40)]);ring[0]=z["B"];ring[-1]=(y["x"],y["r"])
        g=lambda x,low=low,ring=ring,z=z:f(x,low) if x<z["B"][0] else f(x,ring)
        T=clear(np.vstack([smooth(xn,yb+TN,ci[0,0],ci[0,1],36),ci[1:]]),g);T[0,1]=yb+TN;I=[]
        s2=lambda nm,q,fl=0:I.append((nm,np.asarray(q,float),fl))
        s2("inside",low,1);s2("bore",ring,1);s2("bore",[ring[-1],y["A"]],2);kt=len(T)-25
        s2("inside",T[kt-1:][::-1],1);s2("inside",T[:kt][::-1],1);s2("inside",ell(xn,yb+TN/2,4,TN/2,90,270,12),1);loops.append(I)
        xm=y["S"][0]-6 if k<n-2 else 1e9;q=np.array([[x,r+c[k+1]] for x,r in T[:kt] if x<xm-.5]);D.append(q[1:]);W=T
    z=N[-1];co=channel(z,1);D=np.vstack([*D,co[1:]]);kd=len(D)-25
    P['dout']=D;seg("inside",[[xb2,P['Rop']],D[0]]);seg("inside",D[:kd]);seg("inside",D[kd-1:],1)
    if P['Lm']>.5:P['tail']=tail2(P);seg("bore",P['tail'],1)
    xe,Re=P['xe'],P['re'];e=z["B"] if P['Lm']<=.5 else (xe,Re);P['end']=e;seg("bore",[e,[e[0],e[1]+TE]],2)
def hull2(P,x0,R0,floor):
    """outer surface with the drawn curve on it. It always covers the pumps, the ducts and the tail"""
    xe,ye=P['end'];Rh=P['Rh'];Re=ye;xs=max(P['xb2']+10,min(P['N'][-1]["x"],xe-10) if Re+TE>Rh else xe-P['kt']*(Rh-Re-TE));xs=min(xs,xe-4);C=curve(P['co']);D=P['dout'];x9=max(P['xb1']+40,x0+30);o=[]
    st=lambda t:3*t*t-2*t**3
    for x in np.linspace(x0,xe,90):
        r=R0+(Rh-R0)*st(min((x-x0)/(x9-x0),1)) if R0>Rh+.1 else Rh
        if x>xs:r=Rh+(Re+TE-Rh)*st((x-xs)/(xe-xs))
        d=floor(x) if x<D[0,0] else float(np.interp(x,*D.T))+1.4 if x<D[-1,0] else (float(np.interp(x,*P['tail'].T)) if P['Lm']>.5 else 0)+1.4
        o.append([x,max(r+C((x-x0)/(xe-x0)),d)])
    o[0][1]=max(R0,o[0][1]) if R0>Rh+.1 else R0;o[-1][1]=Re+TE;return np.array(o)
# ---------------------------------------------------------------------------------------------
def dims(p):
    """all derived sizes, shared by the mesher, the mass sum and the page (keep the JavaScript copy in step, compare.py checks it)"""
    q=dict(BASE);q.update({k:v for k,v in p.items() if v is not None});P=q
    if fancy(P):return dims2(P)
    if P['intake']=="outside":P['an']=min(P['an'],max(P['xi'],20))               # the nose has to end before an inlet in the outside wall
    Lb=45.;rt,Rin,s=P['rt'],P['Rin'],P['s']
    xb1=100. if P['intake']=="front" else P['xi']+90.
    xb2=xb1+LP
    # bore narrows smoothly from the front mouth to the slot; ib swells it into the tube halfway
    def bore_at(x,xj):
        t=np.clip((x-Lb)/max(xj-10-Lb,1),0,1);return Rin+(rt-Rin)*(3*t**2-2*t**3)-P['ib']*16*t*t*(1-t)**2
    top=lambda xj:max(bore_at(x,xj) for x in (np.linspace(xb1,xb2,9) if P['ib'] else (xb1,xb2)))
    rs=rt+LIP+lift(P['ja']);Rm=rs+s;want=P['re'] or Rm;Re=float(np.clip(want,Rm-STEEP[0]*P['Lm'],Rm+STEEP[1]*P['Lm']))
    xj=xb2+65.
    for _ in range(6):
        Ri=top(xj)+TB;Rop=Ri+WP;Rh=max(Rop+TO,0 if P['intake']=="front" else Rin+P['lip']+6)
        Lnz=max(65.,1.5*abs(Ri-rs),1.5*(Rop-Rm),1.9*(Rh-Re-TE)+12-P['Lm']);xj=xb2+Lnz
    P.update(Lb=Lb,xb1=xb1,xb2=xb2,xj=xj,Ri=Ri,Rop=Rop,Rh=Rh,rs=rs,Rm=Rm,re=Re,Lnz=Lnz,xe=xj+P['Lm'],te=TE,want=want)
    P['flare']=float(np.degrees(np.arctan2(Re-Rm,max(P['Lm'],1))));P['slope']=float(np.degrees(np.arctan2(Rin-rt,xj-10-Lb)))
    P['bore']=lambda x:float(bore_at(x,xj))
    return P
def aim(P,a):
    """tilt the end of a nozzle wall to the jet angle, both ends stay where they are"""
    L=min(P['Lnz']-5,LA) if P['ja']<0 else P['Lnz']-5;t=np.clip((a[:,0]-P['xj'])/L+1,0,1);a[:,1]=np.minimum(a[:,1]-L*np.tan(np.radians(P['ja']))*(t**3-t**2),np.maximum(a[:,1],P['Rh']-2.2));return a
def hull(P,x0,R0):
    """outer surface from (x0,R0) back to the tail edge"""
    xe,Rh,Re=P['xe'],P['Rh'],P['re'];xs=max(P['xb2']+10,min(P['xj'],xe-10) if Re+TE>Rh else xe-P['kt']*(Rh-Re-TE))
    a=[[x0,R0]]
    if R0>Rh+.1:a=smooth(x0,R0,max(P['xb1']+40,x0+30),Rh,16).tolist()
    tail=smooth(xs,Rh,xe,Re+TE,30)
    # never cut into the slot duct, or into the inside of the tail
    d=aim(P,smooth(P['xj']-P['Lnz']+5,P['Rop'],P['xj'],P['Rm'],30));t2=smooth(P['xj'],P['Rm'],xe,Re,24) if P['Lm']>.5 else None
    o=np.array([P['Rop'] if x<d[0,0] else ((np.interp(x,*t2.T) if t2 is not None else 0) if x>P['xj'] else np.interp(x,*d.T)) for x in tail[:,0]])
    P['clash']=float(np.max(o+1.4-tail[:,1]));tail[:,1]=np.maximum(tail[:,1],o+1.4);tail[-1,1]=Re+TE
    return np.vstack([a,tail])
# walls that would touch are moved apart: keep points at least g above (or below) another surface
def over(a,f,g=LIP):return np.array([[x,max(r,f(x)+g)] for x,r in np.asarray(a,float)])
def under(a,f,g=LIP):return np.array([[x,min(r,f(x)-g)] for x,r in np.asarray(a,float)])
def line2(a,b,n=14):return np.c_[np.linspace(a[0],b[0],n),np.linspace(a[1],b[1],n)]
def build(p):
    P=dims(p);L=[];X=[];new='N' in P
    Lb,Rin,rt,rs,Rm,Re,Ri,Rop,Rh,xb1,xb2,xj,xe=(P[k] for k in"Lb Rin rt rs Rm re Ri Rop Rh xb1 xb2 xj xe".split());B=P['bore'];lip=P['lip']
    inner=lambda x:Rin+lip-lip*np.sqrt(max(0,1-((x-Lb)/Lb)**2)) if x<Lb else B(x)                      # the tube's own surface
    rtip=Rin+lip;bell=ell(Lb,rtip,Lb,lip,180,270,26)                              # tip (0,rtip) -> (Lb,Rin)
    bore=np.array([[x,B(x)] for x in np.linspace(Lb,xj,60 if new else 30)])
    if not new:nz_in=over(aim(P,smooth(xj-P['Lnz']+5,Ri,xj,rs)),lambda x:0 if x>xj-.01 else B(x));nz_out=aim(P,smooth(xj-P['Lnz']+5,Rop,xj,Rm))
    seg=lambda n,a,f=0:L.append((n,np.asarray(a,float),f))
    def back():                                                                   # slot, pump outlet, tail: same for every intake
        if new:return back2(P,seg,X)
        seg("bore",[[xj,rt],[xj,rs]],2);seg("inside",nz_in[::-1],1);seg("inside",over(line2(nz_in[0],[xb2,Ri]) if nz_in[0,1]>Ri+.01 else [nz_in[0],[xb2,Ri]],B))
        seg("jet",[[xb2,Ri],[xb2,Rop]]);seg("inside",[[xb2,Rop],nz_out[0]]);seg("inside",nz_out,1)
        if P['Lm']>.5:seg("bore",smooth(xj,Rm,xe,Re,24),1)
        seg("bore",[[xe,Re],[xe,Re+TE]],2)
    if P['intake']=="front":
        rin=rtip+4.;rout=rin+P['gap'];xf=62.;rct=rout+5
        xn=2+P['an'];Rf=max(Rh,rct+6)
        seg("inside",np.vstack([over(smooth(12.,rin,xf,Ri),inner)[::-1],ell(12.,rtip,12.,4.,90,180,12)[1:]]))
        seg("bore",bell);seg("bore",bore);back()
        o=smooth(14.,rout,xf,Rop);seg("outside",(hull2(P,xn,Rf,lambda x:float(np.interp(x,*o.T))+3) if new else hull(P,xn,Rf))[::-1])
        seg("outside",ell(xn,rct,xn-2,Rf-rct,90,180,26));seg("inside",ell(14.,rct,12.,5.,180,270,12))
        seg("inside",o);seg("inside",[o[-1],[xb1,Rop]]);seg("suction",[[xb1,Rop],[xb1,Ri]])
        seg("inside",over(line2([xb1,Ri],[xf,Ri]),inner) if B(xf)+LIP>Ri else [[xb1,Ri],[xf,Ri]])
        P['mouth']=(1.,(rtip+4+rout)/2)
    else:
        def fit(a,ok):                                                            # no room for that opening: take the widest that fits
            m=int(np.argmax(a[:,0]>xb1-22));k=np.nonzero(ok)[0];return min(int(k[0]),m) if len(k) else m
        nose=ell(P['an'],rtip,P['an'],Rh-rtip,90,180,26);xi=P['xi']
        if P['intake']=="outside":
            ramp=over(smooth(xi,Rh,xb1-6,Ri,40),inner,LIP+1);lr=Rh-4.5;k=fit(ramp,ramp[:,1]<lr-P['gap']);xl=ramp[k,0]
            seg("inside",[[xb1,Ri],ramp[-1]]);seg("inside",ramp[::-1])
            if xi>P['an']+1:seg("outside",[[xi,Rh],[P['an'],Rh]])
            seg("outside",nose);seg("bore",bell);seg("bore",bore);back()
            seg("outside",(hull2(P,xl+26,Rh,lambda x:Rop+3) if new else hull(P,xl+26,Rh))[::-1])
            seg("outside",ell(xl+26,lr,26,Rh-lr,90,180,14));seg("inside",ell(xl+12,lr,12,lr-Rop,180,270,10))
            seg("inside",[[xl+12,Rop],[xb1,Rop]]);seg("suction",[[xb1,Rop],[xb1,Ri]])
            P['mouth']=(xl,(lr+ramp[k,1])/2)
        else:                                                                     # intake inside the bore, ahead of the slot
            ramp=smooth(xi,B(xi),xb1-6,Rop,40);l0=B(xi)+2.4;k=fit(ramp,ramp[:,1]>l0+P['gap']);xl=ramp[k,0];lr=max(l0,B(xl+22)+2.4)
            up=lambda x:float(np.interp(min(x,xb1-6),*ramp.T));keep=lambda a:over(over(under(a,up,P['gap']*.6),B),lambda x:lr,0)
            tp=max(Ri,lr+1.7);A=[[xb1,Ri],[xl+14,tp]];A2=keep(line2(*A))
            seg("inside",A2 if np.any(np.abs(A2[:,1]-Ri)>.01) else A);seg("inside",keep(ell(xl+14,lr,14,tp-lr,90,180,10)));seg("bore",ell(xl+22,lr,22,lr-B(xl+22),180,270,14))
            seg("bore",[[x,B(x)] for x in np.linspace(xl+22,xj,56 if new else 26)]);back()
            seg("outside",(hull2(P,P['an'],Rh,lambda x:up(x)+3 if x>xi else B(x)+5) if new else hull(P,P['an'],Rh))[::-1]);seg("outside",nose);seg("bore",bell)
            if xi>Lb+1:seg("bore",[[x,B(x)] for x in np.linspace(Lb,xi,12)])
            seg("inside",ramp);seg("inside",[ramp[-1],[xb1,Rop]]);seg("suction",[[xb1,Rop],[xb1,Ri]])
            P['mouth']=(xl,(lr+ramp[k,1])/2)
    P['loops']=[L,*X];P['dir']=1;return P
def pod(p):
    """the rival: one straight-through round pod with the same pumps and no ring. rn = nozzle radius"""
    rn=p['rn'];Rd,Ro,Len=p.get('Rd',50.),p.get('Ro',60.),p.get('L',300.);L=[]
    seg=lambda n,a,f=0:L.append((n,np.asarray(a,float),f))
    tail=smooth(Len-p.get('kt',3.2)*(Ro-rn-TE),Ro,Len,rn+TE,30)
    seg("suction",[[100,0],[100,Rd]]);seg("inside",[[100,Rd],[45,Rd]]);seg("inside",ell(45,Rd+5,45,5,270,180,20))
    seg("outside",ell(60,Rd+5,60,Ro-Rd-5,180,90,16))
    seg("outside",[[60,Ro],tail[0]]);seg("outside",tail);seg("bore",[[Len,rn+TE],[Len,rn]],2)
    nz=smooth(Len-90,Rd,Len,rn);seg("inside",nz[::-1],1);seg("inside",[nz[0],[140,Rd]]);seg("jet",[[140,Rd],[140,0]])
    return dict(p,loops=[L],pod=True,dir=1,xe=Len,xj=Len,Rm=rn,rs=0.,s=rn,Rh=Ro,Ri=0.,Rop=Rd,xb1=100.,xb2=140.,Lm=0.,te=TE,re=rn)
def make(p):return pod(p) if p.get("kind")=="pod" else SPECIAL[p["kind"]](p) if p.get("kind") in SPECIAL else build(p)
def twin(p):
    """two slots in series: a thin ring vane splits the pumped water, half leaves at the first slot, half further back"""
    s1,s2,dx=p.get('s',6.),p.get('s2',6.),p.get('dx',120.);P=dims(dict(s=s1,Lm=p.get('Lm',240.)));L=[];I=[]
    rt,rs,Ri,Rop,Rh,xb1,xb2,xj=(P[k] for k in"rt rs Ri Rop Rh xb1 xb2 xj".split());R1=rs+s1;R2=R1+LIP+s2;x2=xj+dx;xe=xj+P['Lm']
    seg=lambda T,n,a,f=0:T.append((n,np.asarray(a,float),f))
    rtip=P['Rin']+14;rin=rtip+4;rout=rin+20;xf=62.;rct=rout+5;xn=60.
    seg(L,"inside",np.vstack([smooth(12.,rin,xf,Ri)[::-1],ell(12.,rtip,12.,4.,90,180,12)[1:]]));seg(L,"bore",ell(45,rtip,45,14,180,270,26));seg(L,"bore",[[45,rt],[xj,rt]]);seg(L,"bore",[[xj,rt],[xj,rs]],2)
    seg(L,"inside",smooth(xb2+5,Ri,xj,rs)[::-1],1);seg(L,"inside",[[xb2+5,Ri],[xb2,Ri]]);seg(L,"jet",[[xb2,Ri],[xb2,Rop]]);seg(L,"inside",[[xb2,Rop],[xj-30,Rop]])
    seg(L,"inside",smooth(xj-30,Rop,x2,R2),1);seg(L,"bore",[[x2,R2],[xe,R2]],1);seg(L,"bore",[[xe,R2],[xe,R2+TE]],2)
    P.update(re=R2);seg(L,"outside",hull(dict(P,xj=x2,Lnz=dx+30,Rm=R2),xn,Rh)[::-1]);seg(L,"outside",ell(xn,rct,xn-2,Rh-rct,90,180,26));seg(L,"inside",ell(14,rct,12,5,180,270,12))
    seg(L,"inside",smooth(14,rout,xf,Rop));seg(L,"inside",[[xf,Rop],[xb1,Rop]]);seg(L,"suction",[[xb1,Rop],[xb1,Ri]]);seg(L,"inside",[[xb1,Ri],[xf,Ri]])
    m=R1+11;x0=xj-48
    seg(I,"inside",smooth(x0+8,m-3,xj,R1),1);seg(I,"bore",[[xj,R1],[x2,R1]],1);seg(I,"bore",[[x2,R1],[x2,R1+LIP]],2);seg(I,"inside",smooth(x0+8,m+3,x2,R1+LIP)[::-1],1);seg(I,"inside",ell(x0+8,m,8,3,90,270,14))
    P.update(loops=[L,I],dir=1,s=min(s1,s2),Rm=R2,xe=xe);return P
def recirc(p):
    """the pump intake sits inside the bore BEHIND the slot, so the pumps draw from the mixed stream"""
    rt,rs,Rm,Ri,Rop,Rh=76.,77.5,77.5+p.get('s',12.),0,0,0;Ri=Rm+5.5;Rop=Ri+WP;Rh=Rop+TO;xj=130.;xi=p.get('xi',300.);xe=xi+130;L=[]
    seg=lambda n,a,f=0:L.append((n,np.asarray(a,float),f))
    seg("inside",[[220,Ri],[xi-20,Ri]]);seg("inside",ell(xi-20,(Ri+Rm)/2,20,2.75,90,-90,20));seg("bore",[[xi-20,Rm],[xj,Rm]]);seg("inside",[[xj,Rm],[108,Rm]],1);seg("inside",ell(108,(Ri+Rm)/2,8,2.75,270,90,16),1)
    seg("inside",[[108,Ri],[140,Ri]]);seg("jet",[[140,Ri],[140,Rop]]);seg("inside",[[140,Rop],[95,Rop]]);seg("inside",ell(95,(Rop+rs)/2,40,(Rop-rs)/2,90,270,36));seg("inside",[[95,rs],[xj,rs]],1);seg("bore",[[xj,rs],[xj,rt]],2)
    seg("bore",[[xj,rt],[45,rt]]);seg("bore",ell(45,rt+14,45,14,270,180,26));seg("outside",ell(70,rt+14,70,Rh-rt-14,180,90,26))
    tail=smooth(xe-150,Rh,xe,Rm+TE,30);seg("outside",[[70,Rh],tail[0]]);seg("outside",tail);seg("bore",[[xe,Rm+TE],[xe,Rm]],2);seg("bore",[[xe,Rm],[xi+45,Rm]])
    seg("inside",smooth(230,Rop,xi+45,Rm,30)[::-1]);seg("inside",[[230,Rop],[220,Rop]]);seg("suction",[[220,Rop],[220,Ri]])
    return dict(p,loops=[L],dir=-1,xe=xe,xj=xj,Rm=Rm,re=Rm,rs=rs,rt=rt,s=p.get('s',12.),Rh=Rh,Ri=Ri,Rop=Rop,xb1=140.,xb2=220.,Lm=xe-xj)
def tube(p):
    """one pump of the plain jet: a straight round tube with a rounded mouth, the motor and hub on the centre line, and a round nozzle of radius rn"""
    rn=p.get('rn',15.5);rm,rb,hub,wt=p.get('rm',27.),17.,6.5,3.;xf=p.get('xf',37.);x1=p.get('x1',58.);x2=x1+31.5;xt=x2+14;xe=x2+p.get('Ln',60.);L=[];B=[];f=p.get('fr',9.)
    seg=lambda T,n,a,f=0:T.append((n,np.asarray(a,float),f))
    seg(L,"inside",smooth(xf,rm,x1-2,rb,30)[::-1]);seg(L,"inside",ell(xf,rm+4,12,4,270,180,14));seg(L,"outside",ell(xf,rm+4,12,wt+2,180,90,14));seg(L,"outside",smooth(xf,rm+9,xe,rn+TE,40))
    seg(L,"bore",[[xe,rn+TE],[xe,rn]],2);seg(L,"inside",smooth(x2+4,rb,xe,rn,30)[::-1],1);seg(L,"inside",[[x2+4,rb],[x1-2,rb]])
    c=x1-12.5;a=c-36;seg(B,"inside",ell(a,0,14,14,180,90,18));seg(B,"inside",[[a,14],[c,14]]);seg(B,"inside",smooth(c,14,x1,hub,14));seg(B,"inside",[[x1,hub],[x2,hub]]);t=np.radians(np.linspace(90,0,16));seg(B,"inside",np.c_[x2+14*np.cos(t),hub*np.sin(t)*(1-1e-12)])
    B[0][1][0]=[a-14,0.];B[-1][1][-1]=[x2+14,0.]
    return dict(p,loops=[L,B],axis=True,pod=True,dir=1,xe=xe,xj=xe,Rm=rn,rs=0.,s=rn,Rh=rm+9,Ri=hub,Rop=rb,xb1=x1,xb2=x2,Lm=0.,te=TE,re=rn)
SPECIAL=dict(tube=tube,twin=twin,recirc=recirc)
def poly(L):
    a=[]
    for _,q,_f in L:a+=q[:-1].tolist()
    return np.array(a)
def draw(ax,P):
    for L in P['loops']:
        a=poly(L);ax.fill(a[:,0],a[:,1],color="#c9d3dc",ec="#333",lw=.7)
        for n,q,f in L:
            if n in("jet","suction"):ax.plot(*q.T,color={"jet":"#1c5cab","suction":"#c26a00"}[n],lw=2)
if __name__=="__main__":
    import matplotlib;matplotlib.use("Agg");import matplotlib.pyplot as plt
    T=[dict(),dict(Lm=0),dict(Rin=95,rt=72,s=14,Lm=250,re=98),dict(rt=60,s=6,Lm=300,re=85,kt=5,an=100),dict(intake="outside",xi=70,s=12),dict(intake="bore",xi=50),dict(s=30,Lm=0,kt=6),dict(Rin=100,rt=85,s=25,Lm=80,re=110,an=30),dict(kind="pod",rn=38.),dict(intake="outside",xi=140,s=12,Lm=0)]
    f,ax=plt.subplots(5,2,figsize=(15,15))
    for a,t in zip(ax.flat,T):
        P=make(t);draw(a,P);a.set_aspect("equal");a.set_ylim(0,170);a.set_xlim(-20,680);a.set_title(str(t)+" L%.0f OD%.0f flare%.1f clash%.1f"%(P['xe'],2*P['Rh'],P.get('flare',0),P.get('clash',0)),fontsize=8)
    plt.tight_layout();plt.savefig("/tmp/shapes.png",dpi=70)
