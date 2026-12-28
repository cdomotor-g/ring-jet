/* 3D view of the shape on the sliders: the cross-section spun round its centre line. Small and self-contained, draws only when something changes.
   It fills the picture itself, point by point with a depth check, so it needs no graphics chip and looks the same in every browser. */
const V3D=cv=>{
  const cx=cv.getContext("2d");let key="",P=null,mode="cut",yaw=.62,pit=.36,zoom=1,part={},im=null,Z=null,C=null,quick=0;
  const put=(id,v,i)=>part[id]=i.length?{v:new Float32Array(v),i:new Uint32Array(i)}:null;
  /* angle 0 is up; the cut takes out a third, facing the viewer */
  const CUT=[Math.PI/6,Math.PI/6+2*Math.PI/3],at=(x,r,t)=>[x,r*Math.cos(t),r*Math.sin(t)];
  function mesh(){
    const[a0,a1]=mode==="cut"?[CUT[1],CUT[0]+2*Math.PI]:[0,2*Math.PI],N=mode==="cut"?66:96,v=[],ix=[];let n0=0;
    for(const[,q0]of P.loops.flat()){const q=q0.filter((u,i)=>!i||Math.hypot(u[0]-q0[i-1][0],u[1]-q0[i-1][1])>1e-4),n=q.length;if(n<2)continue;
      for(let i=0;i<n;i++){const u=q[Math.max(i-1,0)],w=q[Math.min(i+1,n-1)],l=Math.hypot(w[0]-u[0],w[1]-u[1])||1,nx=(w[1]-u[1])/l,nr=-(w[0]-u[0])/l;
        for(let k=0;k<=N;k++){const t=a0+(a1-a0)*k/N;v.push(...at(q[i][0],q[i][1],t),...at(nx,nr,t))}}
      for(let i=0;i<n-1;i++)for(let k=0;k<N;k++){const a=n0+i*(N+1)+k,b=a+N+1;ix.push(a,b,b+1,a,b+1,a+1)}n0+=n*(N+1)}
    put("body",v,ix);
    if(mode==="cut"){const cv=[],ci=[];for(const l of P.loops){const q=l.flatMap(s=>s[1]).filter((u,i,a)=>{const w=a[(i+a.length-1)%a.length];return Math.hypot(u[0]-w[0],u[1]-w[1])>.02}),T=ears(q);
      for(const t of CUT){const o=cv.length/6,nn=[0,-Math.sin(t),Math.cos(t)];for(const u of q)cv.push(...at(u[0],u[1],t),...nn);ci.push(...T.map(i=>i+o))}}put("cap",cv,ci)}else part.cap=null;
    /* six pumps between the walls. In the cut view the one in the missing piece goes too */
    const pv=[],pi=[],rm=(P.Ri+P.Rop)/2,rr=(P.Rop-P.Ri)/2*.96,M=28,x0=P.xb1-.6,x1=P.xb2+.6;
    for(let j=0;j<6;j++){const t=Math.PI/6+j*Math.PI/3;if(mode==="cut"&&t>CUT[0]+.1&&t<CUT[1]-.1)continue;const c=at(0,rm,t);
      const o=pv.length/6;for(let k=0;k<=M;k++){const a=k/M*2*Math.PI,y=Math.cos(a),z=Math.sin(a);for(const[x,n]of[[x0,[0,y,z]],[x1,[0,y,z]],[x0,[-1,0,0]],[x1,[1,0,0]]])pv.push(x,c[1]+rr*y,c[2]+rr*z,...n)}
      pv.push(x0,c[1],c[2],-1,0,0,x1,c[1],c[2],1,0,0);const e=o+4*(M+1);for(let k=0;k<M;k++){const a=o+4*k;pi.push(a,a+1,a+5,a,a+5,a+4,e,a+2,a+6,e+1,a+3,a+7)}}
    put("pump",pv,pi);
  }
  function ears(q){
    const n=q.length,A=q.reduce((s,u,i)=>{const w=q[(i+1)%n];return s+u[0]*w[1]-w[0]*u[1]},0),I=[...Array(n).keys()];if(A<0)I.reverse();const T=[],cr=(a,b,c)=>(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]);
    let i=0,miss=0;while(I.length>3&&miss<I.length){const m=I.length,a=q[I[(i+m-1)%m]],b=q[I[i%m]],c=q[I[(i+1)%m]];let ok=cr(a,b,c)>1e-9;
      if(ok)for(let k=2;k<m-1&&ok;k++){const p=q[I[(i+k)%m]];if(cr(a,b,p)>=0&&cr(b,c,p)>=0&&cr(c,a,p)>=0)ok=false}
      if(ok){T.push(I[(i+m-1)%m],I[i%m],I[(i+1)%m]);I.splice(i%m,1);miss=0;i=(i+I.length-1)%I.length}else{i=(i+1)%m;miss++}}
    if(I.length===3)T.push(...I);return T;
  }
  const L1=[-.355,.812,.558],L2=[.793,-.227,.566];/* two lamps */
  function fill(g,k,glass,R,D,ax,ay,W,H,mid){
    const n=g.v.length/6,S=new Float32Array(n*7),v=g.v;
    for(let i=0;i<n;i++){const x=v[i*6]-mid,y=v[i*6+1],z=v[i*6+2],a=v[i*6+3],b=v[i*6+4],c=v[i*6+5],X=R[0]*x+R[3]*y+R[6]*z,Y=R[1]*x+R[4]*y+R[7]*z,q=D-(R[2]*x+R[5]*y+R[8]*z);
      let nx=R[0]*a+R[3]*b+R[6]*c,ny=R[1]*a+R[4]*b+R[7]*c,nz=R[2]*a+R[5]*b+R[8]*c;const l=Math.hypot(X,Y,q)||1,vx=-X/l,vy=-Y/l,vz=q/l;let f=nx*vx+ny*vy+nz*vz;if(f<0){nx=-nx;ny=-ny;nz=-nz;f=-f}
      const lit=.42+.5*Math.max(nx*L1[0]+ny*L1[1]+nz*L1[2],0)+.18*Math.max(nx*L2[0]+ny*L2[1]+nz*L2[2],0),hx=vx+L1[0],hy=vy+L1[1],hz=vz+L1[2],hl=Math.hypot(hx,hy,hz)||1,s=.22*Math.max((nx*hx+ny*hy+nz*hz)/hl,0)**40,al=glass?.1+.55*(1-Math.min(f,1))**2:1,o=i*7;
      S[o]=W/2+X/q*ax;S[o+1]=H/2-Y/q*ay;S[o+2]=q>D*.05?1/q:-1;for(let j=0;j<3;j++)S[o+3+j]=Math.min(1,k[j]*lit+s)*255*al;S[o+6]=al}
    const I=g.i;for(let t=0;t<I.length;t+=3){const a=I[t]*7,b=I[t+1]*7,c=I[t+2]*7;if(S[a+2]<0||S[b+2]<0||S[c+2]<0)continue;
      const x0=S[a],y0=S[a+1],x1=S[b]-x0,y1=S[b+1]-y0,x2=S[c]-x0,y2=S[c+1]-y0,ar=x1*y2-x2*y1;if(Math.abs(ar)<1e-6)continue;
      const X0=Math.max(0,Math.ceil(Math.min(0,x1,x2)+x0-.5)),X1=Math.min(W-1,Math.floor(Math.max(0,x1,x2)+x0-.5)),Y0=Math.max(0,Math.ceil(Math.min(0,y1,y2)+y0-.5)),Y1=Math.min(H-1,Math.floor(Math.max(0,y1,y2)+y0-.5));
      for(let y=Y0;y<=Y1;y++)for(let x=X0;x<=X1;x++){const px=x+.5-x0,py=y+.5-y0,u=(px*y2-x2*py)/ar,w=(x1*py-px*y1)/ar;if(u<0||w<0||u+w>1)continue;const p=y*W+x,m=1-u-w,z=S[a+2]*m+S[b+2]*u+S[c+2]*w;if(z<=Z[p])continue;
        const q=p*4;if(glass){const al=S[a+6]*m+S[b+6]*u+S[c+6]*w;for(let j=0;j<3;j++)C[q+j]=S[a+3+j]*m+S[b+3+j]*u+S[c+3+j]*w+C[q+j]*(1-al);C[q+3]=al+C[q+3]*(1-al)}
        else{Z[p]=z;for(let j=0;j<3;j++)C[q+j]=S[a+3+j]*m+S[b+3+j]*u+S[c+3+j]*w;C[q+3]=1}}}
  }
  /* coarser while it moves, sharp once it stops */
  function draw(sharp){
    if(!P)return;clearTimeout(quick);if(!sharp)quick=setTimeout(()=>draw(1),140);const dpr=Math.min(devicePixelRatio||1,2)*(sharp?1:.55),W=Math.round(cv.clientWidth*dpr),H=Math.round(cv.clientHeight*dpr);if(!W||!H)return;if(cv.width!==W||cv.height!==H||!im){cv.width=W;cv.height=H;im=cx.createImageData(W,H);Z=new Float32Array(W*H);C=new Float32Array(W*H*4)}
    const cy=Math.cos(yaw),sy=Math.sin(yaw),cp=Math.cos(pit),sp=Math.sin(pit),R=[cy,sp*sy,-cp*sy, 0,cp,sp, sy,-sp*cy,cp*cy],as=W/H,f=2.6,
      hw=P.xe/2*Math.abs(cy)+P.Rx*Math.abs(sy),hh=P.Rx*(cp+.25)+P.xe/2*Math.abs(sy)*Math.abs(sp),D=(Math.max(hw*f/as,hh*f)*.92+Math.max(P.xe/2*Math.abs(sy),P.Rx)*.8)/zoom,go=(id,k,g)=>part[id]&&fill(part[id],k,g,R,D,f/as*W/2,f*H/2,W,H,P.xe/2);
    Z.fill(0);C.fill(0);go("pump",[.98,.46,.16],0);if(mode==="glass")go("body",[.95,.99,1],1);else{go("body",[.93,.96,.97],0);go("cap",[.55,.72,.8],0)}
    const o=im.data;for(let i=0;i<o.length;i+=4){const a=C[i+3];if(a>0){o[i]=C[i]/a;o[i+1]=C[i+1]/a;o[i+2]=C[i+2]/a;o[i+3]=a*255}else o[i+3]=0}cx.putImageData(im,0,0);
  }
  /* one finger or mouse spins, two fingers or wheel (in the big view) zoom, arrow keys spin */
  const pt=new Map;let gap=0;const lim=()=>{pit=Math.max(-1.5,Math.min(1.5,pit));zoom=Math.max(.6,Math.min(5,zoom))};let q=0;const ask=()=>{if(!q)q=requestAnimationFrame(()=>{q=0;draw()})};
  cv.addEventListener("pointerdown",e=>{pt.set(e.pointerId,[e.clientX,e.clientY]);try{cv.setPointerCapture(e.pointerId)}catch(_){}gap=0});
  cv.addEventListener("pointermove",e=>{const o=pt.get(e.pointerId);if(!o)return;if(pt.size===1){yaw+=(e.clientX-o[0])*.009;pit+=(e.clientY-o[1])*.009}pt.set(e.pointerId,[e.clientX,e.clientY]);if(pt.size===2){const[a,b]=[...pt.values()],g=Math.hypot(a[0]-b[0],a[1]-b[1]);if(gap)zoom*=g/gap;gap=g}lim();ask()});
  for(const t of["pointerup","pointercancel"])cv.addEventListener(t,e=>{pt.delete(e.pointerId);gap=0});
  cv.addEventListener("wheel",e=>{if(!cv.closest(".big"))return;e.preventDefault();zoom*=Math.exp(-e.deltaY*.0015);lim();ask()},{passive:false});
  cv.addEventListener("keydown",e=>{const k={ArrowLeft:[-.12,0],ArrowRight:[.12,0],ArrowUp:[0,-.12],ArrowDown:[0,.12]}[e.key];if(k){e.preventDefault();yaw+=k[0];pit+=k[1];lim();ask()}else if(e.key==="+"||e.key==="-"){zoom*=e.key==="+"?1.15:.87;lim();ask()}});
  return{show(p,m){const k=m+JSON.stringify(p.loops);mode=m;P=p;if(k!==key){key=k;mesh()}ask()},ears};
};
