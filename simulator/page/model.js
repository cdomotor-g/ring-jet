/* Shape + quick sums behind the sliders. Used by the page and, through node, by fit.py.
   dims/build mirror ../flow/shape.py. Lengths in mm, everything else in SI units. */
const M = (() => {
  const BASE = {kind:"ring",Rin:76,rt:76,s:12,Lm:120,re:null,kt:3.2,an:58,intake:"front",xi:0,gap:20,lip:14,ib:0,ja:0};        // ja: jet angle, degrees toward the centre line (minus = outward). ib: how far the inside wall swells into the tube halfway (mm), minus hollows it out
  const TB=4.15,TO=7.7,WP=37.35,LP=80,LIP=1.5,TE=1.5,RHO=1000,Q0=.0177;
  const LA=40,tan=d=>Math.tan(d*Math.PI/180);            // an outward jet bends over the last 40 mm; an inward one over the whole nozzle
  const lift=ja=>4/27*LA*tan(Math.max(-(ja||0),0));       // the lip inside the slit grows by this much, so the inner wall has room to dip before it turns outward
  const STEEP=[.27,1];                                    // a tail can only close by 15 or open by 45 degrees: with no tail the outlet IS the slit ring
  const lin=(a,b,n)=>Array.from({length:n},(_,i)=>a+(b-a)*i/(n-1));
  const smooth=(x0,r0,x1,r1,n=24)=>lin(0,1,n).map(t=>[x0+(x1-x0)*t,r0+(r1-r0)*(3*t*t-2*t*t*t)]);
  const ell=(xc,rc,a,b,t0,t1,n=20)=>lin(t0,t1,n).map(d=>[xc+a*Math.cos(d*Math.PI/180),rc+b*Math.sin(d*Math.PI/180)]);
  const clip=(v,a,b)=>Math.max(a,Math.min(b,v));
  function dims(p){
    const P={...BASE};for(const k in p)if(p[k]!=null)P[k]=p[k];
    if(P.intake==="outside")P.an=Math.min(P.an,Math.max(P.xi,20));      // the nose has to end before an inlet in the outside wall
    const Lb=45,{rt,Rin,s}=P,xb1=P.intake==="front"?100:P.xi+90,xb2=xb1+LP;
    const boreAt=(x,xj)=>{const t=clip((x-Lb)/Math.max(xj-10-Lb,1),0,1);return Rin+(rt-Rin)*(3*t*t-2*t*t*t)-P.ib*16*t*t*(1-t)*(1-t)};
    const top=xj=>P.ib?Math.max(...lin(xb1,xb2,9).map(x=>boreAt(x,xj))):Math.max(boreAt(xb1,xj),boreAt(xb2,xj)),rs=rt+LIP+lift(P.ja),Rm=rs+s,want=P.re||Rm,re=clip(want,Rm-STEEP[0]*P.Lm,Rm+STEEP[1]*P.Lm);let xj=xb2+65,Ri,Rop,Rh,Lnz;
    for(let i=0;i<6;i++){Ri=top(xj)+TB;Rop=Ri+WP;Rh=Math.max(Rop+TO,P.intake==="front"?0:Rin+P.lip+6);
      Lnz=Math.max(65,1.5*Math.abs(Ri-rs),1.5*(Rop-Rm),1.9*(Rh-re-TE)+12-P.Lm);xj=xb2+Lnz}
    Object.assign(P,{Lb,xb1,xb2,xj,Ri,Rop,Rh,rs,Rm,re,Lnz,xe:xj+P.Lm,want,Rx:Math.max(Rh,re+TE)});
    P.flare=Math.atan2(re-Rm,Math.max(P.Lm,1))*180/Math.PI;P.bore=x=>boreAt(x,xj);P.slope=Math.atan2(Rin-rt,xj-10-Lb)*180/Math.PI;return P;
  }
  const interp=(x,A)=>{let i=1;while(i<A.length-1&&A[i][0]<x)i++;const[a,b]=[A[i-1],A[i]];return a[1]+(b[1]-a[1])*(x-a[0])/(b[0]-a[0]||1)};
  /* tilt the end of a nozzle wall to the jet angle, both ends stay where they are, and it keeps clear of the outside wall */
  const aim=(P,a)=>{const L=P.ja<0?Math.min(P.Lnz-5,LA):P.Lnz-5,k=L*tan(P.ja);return a.map(([x,r])=>{const t=clip((x-P.xj)/L+1,0,1);return[x,Math.min(r-k*(t*t*t-t*t),Math.max(r,P.Rh-2.2))]})};
  function hull(P,x0,R0){
    const {xe,Rh,re}=P,xs=Math.max(P.xb2+10,re+TE>Rh?Math.min(P.xj,xe-10):xe-P.kt*(Rh-re-TE));
    let a=[[x0,R0]];if(R0>Rh+.1)a=smooth(x0,R0,Math.max(P.xb1+40,x0+30),Rh,16);
    const d=aim(P,smooth(P.xj-P.Lnz+5,P.Rop,P.xj,P.Rm,30)),t2=smooth(P.xj,P.Rm,xe,re,24);
    const tail=smooth(xs,Rh,xe,re+TE,30).map(([x,r])=>{const o=x<d[0][0]?P.Rop:x>P.xj?(P.Lm>.5?interp(x,t2):0):interp(x,d);return[x,Math.max(r,o+1.4)]});
    tail[29][1]=re+TE;return a.concat(tail);
  }
  /* walls that would touch are moved apart: keep points at least g above (or below) another surface */
  const over=(a,f,g=LIP)=>a.map(([x,r])=>[x,Math.max(r,f(x)+g)]),under=(a,f,g=LIP)=>a.map(([x,r])=>[x,Math.min(r,f(x)-g)]);
  const line2=(a,b,n=14)=>lin(0,1,n).map(t=>[a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t]);
  function build(p){
    const P=dims(p),S=[],{Lb,Rin,rt,rs,Rm,re,Ri,Rop,Rh,xb1,xb2,xj,xe}=P;
    const seg=(n,a)=>S.push([n,a]),rev=a=>a.slice().reverse();
    const inner=x=>x<Lb?Rin+P.lip-P.lip*Math.sqrt(Math.max(0,1-((x-Lb)/Lb)**2)):P.bore(x);     // the tube's own surface
    const rtip=Rin+P.lip,bell=ell(Lb,rtip,Lb,P.lip,180,270,26),bore=lin(Lb,xj,30).map(x=>[x,P.bore(x)]);
    const nzIn=over(aim(P,smooth(xj-P.Lnz+5,Ri,xj,rs)),x=>x>xj-.01?0:P.bore(x)),nzOut=aim(P,smooth(xj-P.Lnz+5,Rop,xj,Rm));
    const back=()=>{seg("bore",[[xj,rt],[xj,rs]]);seg("inside",rev(nzIn));seg("inside",over(nzIn[0][1]>Ri+.01?line2(nzIn[0],[xb2,Ri]):[nzIn[0],[xb2,Ri]],P.bore));
      seg("jet",[[xb2,Ri],[xb2,Rop]]);seg("inside",[[xb2,Rop],nzOut[0]]);seg("inside",nzOut);
      if(P.Lm>.5)seg("bore",smooth(xj,Rm,xe,re,24));seg("bore",[[xe,re],[xe,re+TE]])};
    if(P.intake==="front"){
      const rin=rtip+4,rout=rin+P.gap,xf=62,rct=rout+5,xn=2+P.an,Rf=Math.max(Rh,rct+6);
      seg("inside",rev(over(smooth(12,rin,xf,Ri),inner)).concat(ell(12,rtip,12,4,90,180,12).slice(1)));
      seg("bore",bell);seg("bore",bore);back();seg("outside",rev(hull(P,xn,Rf)));
      seg("outside",ell(xn,rct,xn-2,Rf-rct,90,180,26));seg("inside",ell(14,rct,12,5,180,270,12));
      const o=smooth(14,rout,xf,Rop);seg("inside",o);seg("inside",[[xf,Rop],[xb1,Rop]]);seg("suction",[[xb1,Rop],[xb1,Ri]]);seg("inside",P.bore(xf)+LIP>Ri?over(line2([xb1,Ri],[xf,Ri]),inner):[[xb1,Ri],[xf,Ri]]);
      P.mouth=[2,(rin+rout)/2];
    }else{
      const fit=(a,f)=>{const m=a.findIndex(q=>q[0]>xb1-22),k=a.findIndex(f);return k<0?m:Math.min(k,m)};          // no room for that opening: take the widest that fits
      const nose=ell(P.an,rtip,P.an,Rh-rtip,90,180,26),xi=P.xi;
      if(P.intake==="outside"){
        const ramp=over(smooth(xi,Rh,xb1-6,Ri,40),inner,LIP+1),lr=Rh-4.5,k=fit(ramp,q=>q[1]<lr-P.gap),xl=ramp[k][0];
        seg("inside",[[xb1,Ri],ramp[39]]);seg("inside",rev(ramp));if(xi>P.an+1)seg("outside",[[xi,Rh],[P.an,Rh]]);
        seg("outside",nose);seg("bore",bell);seg("bore",bore);back();seg("outside",rev(hull(P,xl+26,Rh)));
        seg("outside",ell(xl+26,lr,26,Rh-lr,90,180,14));seg("inside",ell(xl+12,lr,12,lr-Rop,180,270,10));
        seg("inside",[[xl+12,Rop],[xb1,Rop]]);seg("suction",[[xb1,Rop],[xb1,Ri]]);P.mouth=[xl,(lr+ramp[k][1])/2];
      }else{
        const ramp=smooth(xi,P.bore(xi),xb1-6,Rop,40),l0=P.bore(xi)+2.4,k=fit(ramp,q=>q[1]>l0+P.gap),xl=ramp[k][0],lr=Math.max(l0,P.bore(xl+22)+2.4);
        const up=x=>interp(Math.min(x,xb1-6),ramp),keep=a=>over(over(under(a,up,P.gap*.6),P.bore),()=>lr,0),top=Math.max(Ri,lr+1.7),A=[[xb1,Ri],[xl+14,top]],A2=keep(line2(...A));
        seg("inside",A2.some(q=>Math.abs(q[1]-Ri)>.01)?A2:A);seg("inside",keep(ell(xl+14,lr,14,top-lr,90,180,10)));seg("bore",ell(xl+22,lr,22,lr-P.bore(xl+22),180,270,14));
        seg("bore",lin(xl+22,xj,26).map(x=>[x,P.bore(x)]));back();seg("outside",rev(hull(P,P.an,Rh)));seg("outside",nose);seg("bore",bell);
        if(xi>Lb+1)seg("bore",lin(Lb,xi,12).map(x=>[x,P.bore(x)]));
        seg("inside",ramp);seg("inside",[ramp[39],[xb1,Rop]]);seg("suction",[[xb1,Rop],[xb1,Ri]]);P.mouth=[xl,(lr+ramp[k][1])/2];
      }
    }
    P.loops=[S];for(const[,q]of S)for(const v of q)P.Rx=Math.max(P.Rx,v[1]);return P;
  }
  function pod(p){                                       // plain straight-through jet, the rival
    const rn=p.rn,Rd=50,Ro=60,L=300,S=[],seg=(n,a)=>S.push([n,a]),rev=a=>a.slice().reverse();
    const tail=smooth(L-3.2*(Ro-rn-TE),Ro,L,rn+TE,30),nz=smooth(L-90,Rd,L,rn);
    seg("inside",[[100,Rd],[45,Rd]]);seg("inside",ell(45,Rd+5,45,5,270,180,20));seg("outside",ell(60,Rd+5,60,Ro-Rd-5,180,90,16));
    seg("outside",[[60,Ro],tail[0]]);seg("outside",tail);seg("bore",[[L,rn+TE],[L,rn]]);seg("inside",rev(nz));seg("inside",[nz[0],[100,Rd]]);
    return {...p,loops:[S],pod:true,xe:L,xj:L,Rh:Ro,Rx:Ro,Ri:0,Rop:Rd,xb1:100,xb2:140,mouth:[0,0]};
  }
  const make=p=>p.kind==="pod"?pod(p):build(p);
  /* weight ESTIMATE: every wetted face x an average part thickness x plastic density, + six motors. Set so the first design comes to 4.8 kg of parts. The solid wedges of the fishtail mouth add .15 kg to a ring. */
  const area=P=>{let A=0;for(const L of P.loops)for(const[n,q]of L)if(n!=="jet"&&n!=="suction")for(let i=1;i<q.length;i++)A+=Math.PI*(q[i][1]+q[i-1][1])*Math.hypot(q[i][0]-q[i-1][0],q[i][1]-q[i-1][1]);return A*1e-6};
  let KM=0;const mass=p=>{KM=KM||4.8/area(build({}));return area(make(p))*(p.k||1)**2*KM+.5+(p.kind==="pod"||p.kind==="tube"?0:PUMP.wedge)};
  /* IDEAL sums (no flow simulation): jet drags bore water along, pressure and momentum balance. fit.py learns what these miss. */
  function ideal(p,U,Q=Q0){
    const q=.5*RHO*U*U;
    if(p.kind==="pod"){const A=Math.PI*(p.rn/1e3)**2,V=Q/A;return{T:RHO*Q*(V-U)-q*Math.PI*.06**2*.12,P:Q*(.5*RHO*V*V*1.06-q*.9+120*(Q/Q0)**2)}}
    const d=dims(p),sq=r=>Math.PI*(r/1e3)**2,As=sq(d.rt),Am=sq(d.Rm),Ae=sq(d.re),Aj=Am-sq(d.rs),Vj=Q/Aj;
    const mix=1-Math.exp(-(d.Lm+15)/(5.5*d.s+.45*d.rt)),fr=.02*d.Lm/(2*d.Rm);
    const res=V2=>{const p2=q-.5*RHO*V2*V2*1.06,Vm=(V2*As+Q)/Am,Mj=RHO*(V2*V2*As+Vj*Vj*Aj)/Am,p3=p2+mix*(Mj-RHO*Vm*Vm)-fr*.5*RHO*Vm*Vm,Ve=Vm*Am/Ae;
      return{r:p3+.8*.5*RHO*(Vm*Vm-Ve*Ve)*(Ae>Am?1:1.25),p2,Vm,Ve,Mj}};
    let a=0,b=6;for(let i=0;i<40;i++){const c=(a+b)/2;res(c).r>0?a=c:b=c}
    const V2=a,o=res(V2),m=RHO*(V2*As+Q),Jex=mix*m*o.Ve+(1-mix)*RHO*(V2*V2*As+Vj*Vj*Aj);
    return{T:Jex-m*U-q*sq(d.Rh)*.1,P:Q*(.5*RHO*Vj*Vj*1.08*(1+Math.tan(d.ja*Math.PI/180)**2*Math.exp(-d.Lm/20))+o.p2-q*.85+250*(Q/Q0)**2),V2};
  }
  /* Water only follows a wall that opens gently. Past a few degrees it lets go, and a tail it has let go of does no more than no tail at all.
     The runs: water stays on to about 12 degrees a side (st8, st12, ho16), and from 25 to 30 the tail does nothing (st30, st45). flow/steep.py finds the two upper limits and the drag of the rim, and fit.json carries them. */
  const HOLD=[12.2,30,26],RIM=[.8,0],holds=(f,i=1)=>{const t=clip((f-HOLD[0])/(HOLD[i]-HOLD[0]),0,1);return 1-t*t*(3-2*t)};
  const split=p=>{if(p.kind==="pod")return null;const d=dims(p);if(d.flare<=HOLD[0])return null;const w=holds(d.flare),v=holds(d.flare,2),f=HOLD[0];
    return{w,v,a:{...p,re:d.Rm+Math.tan(f*Math.PI/180)*d.Lm},b:{...p,Lm:0,re:d.Rm},rim:Math.PI*(Math.max((d.re+TE)**2-d.Rh**2,0)*RIM[0]+(1-w)*(d.re**2-d.Rm**2)*RIM[1])/1e6}};
  /* jet momentum (N) and jet power (W) at Q0: the units the corrections are learned in */
  const scale=p=>{const A=p.kind==="pod"?Math.PI*(p.rn/1e3)**2:(d=>Math.PI*(d.Rm**2-d.rs**2)/1e6)(dims(p)),V=Q0/A;return[RHO*Q0*V,RHO*Q0*V*V/2]};
  const feat=p=>{const d=dims(p);return[(d.Rin-80)/14,(d.rt-76)/12,Math.log(d.s/14)/.55,d.Lm/150,d.flare*Math.min(d.Lm,120)/120/2.5,(d.an-60)/60,(d.kt-3.5)/2.5,(d.gap-22)/12,d.intake==="outside"?1.3:0,d.intake==="bore"?1.3:0,d.intake==="outside"?d.xi/150:0,d.ib/8,d.ja/12]};
  /* prediction at flow Q0: ideal + learned correction, with spread */
  function gp(G,x){const w=G.w,k=G.X.map(X=>{let s=0;for(let i=0;i<w.length;i++)s+=((x[i]-X[i])/w[i])**2;return Math.exp(-.5*s)});
    let mu=G.m,v=1;for(let i=0;i<k.length;i++)mu+=k[i]*G.a[i];for(let i=0;i<k.length;i++){let t=0;for(let j=0;j<k.length;j++)t+=G.Ki[i][j]*k[j];v-=k[i]*t}
    return[mu,G.sd*Math.sqrt(Math.max(v,0)),Math.max(...k)]}
  const raw=p=>{const x=feat(p);return{T:FIT.T.map(G=>gp(G,x)),P:FIT.P.map(G=>gp(G,x))}};
  let FIT=null;const setFit=f=>{FIT=f;if(f.steep){HOLD[1]=f.steep.hold[0];HOLD[2]=f.steep.hold[1];RIM[0]=f.steep.rim[0];RIM[1]=f.steep.rim[1]}};   // the steep-tail numbers come from flow/steep.py
  /* Standing still, the correction goes with the jet's own push and power. What moving adds is about the same newtons and watts for a narrow slit as for a wide one, so that part has its own fixed units. */
  const LO=.1,HI=1.5,MOVE=[30,60];
  function at0(p){                                       // correction at 0.1 m/s, what going to 1.5 m/s adds to it, and how far 1.0 m/s sits off the straight line between them
    if(p.kind==="pod"){const o={};for(const k of["T","P"])o[k]=[0,1,2].map(i=>{const T=FIT.pod[k][i],r=FIT.pod.rn;const j=clip(r.findIndex(v=>v>=p.rn),1,r.length-1),t=(p.rn-r[j-1])/(r[j]-r[j-1]);return[T[j-1]+(T[j]-T[j-1])*t,0,1]});return o}
    const sp=split(p);if(sp){const a=raw(sp.a),b=raw(sp.b);return{T:a.T,P:a.P,sp:{...sp,A:a,B:b}}}
    return raw(p);
  }
  function q0(p,u,c){
    if(c.sp){const{a,b,A,B,rim}=c.sp,x=q0(a,u,A),y=q0(b,u,B),m=(k,w)=>x[k]*w+y[k]*(1-w),e=(k,w)=>Math.hypot(m("s"+k,w),Math.abs(x[k]-y[k])*.5*Math.sqrt(4*w*(1-w)),.08*Math.abs(y[k])*(1-w));return{T:m("T",c.sp.w)-.5*RHO*u*u*rim,P:m("P",c.sp.v),sT:e("T",c.sp.w),sP:e("P",c.sp.v)}}
                                    // push and water power at Q0 for speed ratio u
    const I=ideal(p,u),[nT,nP]=scale(p),t=(u-LO)/(HI-LO),b=clip(t*(1-t)/.2296,-.2,1.1),on=(k,n,m)=>n*c[k][0][0]+m*(c[k][1][0]*t+c[k][2][0]*b),sd=(k,n,m)=>Math.hypot(n*c[k][0][1],m*c[k][1][1]*t,m*c[k][2][1]*b);
    return{T:I.T+on("T",nT,MOVE[0]),P:I.P+on("P",nP,MOVE[1]),sT:sd("T",nT,MOVE[0]),sP:sd("P",nP,MOVE[1])};
  }
  const PUMP={ring:52,pod:17,eta:.43,wedge:.15};          // what the page's pump choices change (setPump). Defaults FROM THE 3D RUNS: extra loss at Q0 (W) with the fishtail mouth, ring and six plain tubes. eta = blades .605 (simulated) x motor and controller .71 (ASSUMED)
  const lossOf=p=>p.kind==="pod"||p.kind==="tube"?PUMP.pod:PUMP.ring,setPump=o=>Object.assign(PUMP,o);
  /* run a shape at boat speed U on a fixed power. basis "battery" (six 34 mm pumps, PUMP.eta) or "water" (simulated power only) */
  /* no run ever pushed harder moving than standing still, so neither may the sums */
  function run(p,U,W,basis,c=at0(p)){const r=solve(p,U,W,basis,c);if(U>0&&p.kind!=="pod"){const z=solve(p,0,W,basis,c);if(r.T>z.T)r.T=z.T}return r}
  function solve(p,U,W,basis,c){
    if(p.k){const k=p.k**2,r=run({...p,k:0},U,W/k,basis,c);return{T:r.T*k,sT:r.sT*k,Q:r.Q*k,u:r.u,water:r.water*k}}   // plain jet scaled up: same water speeds, everything else grows with area
    const need=Q=>{const f=Q/Q0,r=q0(p,U/f,c);return basis==="water"?r.P*f**3:(r.P+lossOf(p))*f**3/PUMP.eta};
    let a=.004,b=.06;for(let i=0;i<36;i++){const m=(a+b)/2;need(m)<W?a=m:b=m}
    const f=a/Q0,r=q0(p,U/f,c),Pt=r.P+(basis==="water"?0:lossOf(p));return{T:r.T*f*f,sT:f*f*Math.hypot(r.sT,.667*r.T*r.sP/Math.max(Pt,5)),Q:a,u:U/f,water:r.P*f**3};
  }
  const knows=(n=12)=>FIT.T[0].w.length>=n;                 // has the inside curve (12) or the jet angle (13) been run yet?
  const near=p=>Math.max(at0(p).T[0][2]);
  return{lift,MOVE,HOLD,RIM,holds,split,BASE,Q0,PUMP,setPump,lossOf,dims,build,pod,make,area,mass,ideal,scale,feat,setFit,at0,q0,run,near,knows};
})();
if(typeof module!=="undefined")module.exports=M;
