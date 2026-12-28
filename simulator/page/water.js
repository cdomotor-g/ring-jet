/* Live water: a rough, slow-motion flow picture for looking at. It never feeds the push figures.
   WCORE solves incompressible flow in a slice through a round body (x along the tube, r out from the centre line) on a staggered grid:
   carry the speeds along with the water, then a pressure solve that makes what goes in equal what comes out. Walls come from the exact cut of each grid face. */
const WCORE=()=>{
  let nx=0,nr=0,h=1,x0=0,u,v,u2,v2,phi,fu,fv,cW,cS,inv,div,fix,solid,U=0,Q=0,q=0,G=null,win="";
  const ix=(i,j)=>i+j*(nx+1),iv=(i,j)=>i+j*nx;
  function cuts(LL,at,ax){const o=[];for(const L of LL)for(let i=0,n=L.length;i<n;i++){const a=L[i],b=L[(i+1)%n];if((a[ax]<=at)!==(b[ax]<=at))o.push(a[1-ax]+(b[1-ax]-a[1-ax])*(at-a[ax])/(b[ax]-a[ax]))}return o.sort((a,b)=>a-b)}
  const open=(c,a,b)=>{let s=0;for(let k=0;k+1<c.length;k+=2)s+=Math.max(0,Math.min(b,c[k+1])-Math.max(a,c[k]));const f=1-s/(b-a);return f<.04?0:f>.999?1:f};
  function shape(g){
    G=g;const w=[g.nx,g.x0,g.len].join();
    if(w!==win){const old=u&&{u,v,nx,nr,h,x0};win=w;nx=g.nx;h=g.len/nx;nr=Math.round(g.rmax/h);x0=g.x0;const A=()=>new Float32Array((nx+1)*(nr+1));[u,v,u2,v2,phi,fu,fv,cW,cS,inv,div]=Array.from({length:11},A);fix=new Uint8Array((nx+1)*(nr+1));solid=new Uint8Array(nx*nr);
      if(old)for(let j=0;j<nr;j++)for(let i=0;i<=nx;i++){const x=x0+i*h,r=(j+.5)*h,a=Math.round((x-old.x0)/old.h),b=Math.floor(r/old.h);if(a>=0&&a<old.nx&&b<old.nr){u[ix(i,j)]=old.u[a+b*(old.nx+1)];if(i<nx)v[iv(i,j)]=old.v[a+b*old.nx]}else u[ix(i,j)]=U}
      else u.fill(U)}
    fix.fill(0);
    for(let i=0;i<=nx;i++){const c=cuts(g.L,x0+i*h+1e-4,0);for(let j=0;j<nr;j++)fu[ix(i,j)]=open(c,j*h,(j+1)*h)}
    for(let j=0;j<=nr;j++){const c=cuts(g.L,j*h+1e-4,1);for(let i=0;i<nx;i++)fv[iv(i,j)]=j?open(c,x0+i*h,x0+(i+1)*h):0}
    /* a wall thinner than a cell can slip between grid lines, so also shut every face whose two cell middles have a wall between them */
    for(let j=0;j<nr;j++){const c=cuts(g.L,(j+.5)*h+1e-4,1);for(let k=0;k+1<c.length;k+=2)for(let i=Math.max(0,Math.ceil((c[k]-x0)/h-.5)),e=Math.min(nx,Math.floor((c[k+1]-x0)/h+.5));i<=e;i++)fu[ix(i,j)]=0}
    for(let i=0;i<nx;i++){const c=cuts(g.L,x0+(i+.5)*h+1e-4,0);for(let k=0;k+1<c.length;k+=2)for(let j=Math.max(0,Math.ceil(c[k]/h-.5)),e=Math.min(nr,Math.floor(c[k+1]/h+.5));j<=e;j++)fv[iv(i,j)]=0}
    /* the pump: water leaves the slice at its front face and comes back at its rear face */
    g.i1=Math.round((g.xb1-x0)/h);g.i2=Math.round((g.xb2-x0)/h);g.S=[0,0];
    for(let j=0;j<nr;j++){const r=(j+.5)*h;if((j+1)*h<=g.Ri||j*h>=g.Rop)continue;[[g.i1,-1],[g.i2,1]].forEach(([i,d],k)=>{const a=ix(i,j),f=fu[a+d];fu[a]=f;if(f){fix[a]=k+1;g.S[k]+=f*r*h}})}
    for(let j=0;j<nr;j++)for(let i=0;i<nx;i++){const a=ix(i,j),r=(j+.5);
      solid[iv(i,j)]=fu[a]+fu[a+1]+fv[iv(i,j)]+fv[iv(i,j+1)]<.7||(i>=g.i1&&i<g.i2&&r*h>g.Ri&&r*h<g.Rop)?1:0}
    /* pressure coefficients per face, zero where the wall or the pump fixes the flow */
    for(let j=0;j<nr;j++)for(let i=0;i<=nx;i++){const a=ix(i,j);cW[a]=fix[a]?0:fu[a]*(j+.5);if(!fu[a])u[a]=0}
    for(let j=0;j<=nr;j++)for(let i=0;i<nx;i++){const a=iv(i,j);cS[a]=fv[a]*j;if(!fv[a])v[a]=0}
    for(let j=0;j<nr;j++)for(let i=0;i<nx;i++){const s=cW[ix(i,j)]+cW[ix(i+1,j)]+cS[iv(i,j)]+cS[iv(i,j+1)];inv[iv(i,j)]=s>1e-6?1/s:0;if(s<=1e-6)phi[iv(i,j)]=0}
  }
  /* sample u or v anywhere; outside the picture the water has the boat's speed */
  const su=(x,r)=>{if(r<0)r=-r;let a=(x-x0)/h,b=r/h-.5;if(a<0||a>nx||b>nr-1)return U;if(b<0)b=0;const i=Math.min(nx-1,a|0),j=Math.min(nr-2,b|0);a-=i;b-=j;const k=i+j*(nx+1),m=k+nx+1;return(u[k]*(1-a)+u[k+1]*a)*(1-b)+(u[m]*(1-a)+u[m+1]*a)*b};
  const sv=(x,r)=>{const s=r<0?-1:1;r*=s;let a=(x-x0)/h-.5,b=r/h;if(a<0||a>nx-1||b>nr)return 0;const i=Math.min(nx-2,a|0),j=Math.min(nr-1,b|0);a-=i;b-=j;const k=i+j*nx,m=k+nx;return s*((v[k]*(1-a)+v[k+1]*a)*(1-b)+(v[m]*(1-a)+v[m+1]*a)*b)};
  function project(n){
    const W=1.86;
    for(let j=0;j<nr;j++)for(let i=0;i<nx;i++){const a=ix(i,j),b=iv(i,j);div[b]=((fu[a+1]*u[a+1]-fu[a]*u[a])*(j+.5)+fv[b+nx]*v[b+nx]*(j+1)-fv[b]*v[b]*j)}
    for(let t=0;t<n;t++)for(let c=0;c<2;c++)for(let j=0;j<nr;j++)for(let i=(j+c)&1;i<nx;i+=2){const b=i+j*nx,k=inv[b];if(k===0)continue;const a=i+j*(nx+1);
      const s=(i?cW[a]*phi[b-1]:0)+(i<nx-1?cW[a+1]*phi[b+1]:0)+(j?cS[b]*phi[b-nx]:0)+(j<nr-1?cS[b+nx]*phi[b+nx]:0)-div[b];phi[b]+=W*(s*k-phi[b])}
    for(let j=0;j<nr;j++)for(let i=0;i<=nx;i++){const a=ix(i,j);if(cW[a])u[a]-=(i<nx?phi[iv(i,j)]:0)-(i?phi[iv(i-1,j)]:0)}
    for(let j=1;j<=nr;j++)for(let i=0;i<nx;i++){const a=iv(i,j);if(cS[a])v[a]-=(j<nr?phi[a]:0)-phi[a-nx]}
  }
  /* small eddies the grid can't hold: water swaps speed with its neighbours where the flow shears, over a distance that grows behind the slit (Prandtl's mixing length) */
  function mix(dt){
    const N=3,K=div;/* scratch */for(let j=0;j<nr;j++)for(let i=0;i<nx;i++){const b=iv(i,j),a=ix(i,j),x=x0+(i+.5)*h;if(solid[b]||!j||j>nr-2||!i||i>nx-2){K[b]=0;continue}const l=g_l(x),S=Math.abs((u[a+nx+1]+u[a+nx+2]-u[a-nx-1]-u[a-nx])/4-(v[b+1]+v[b+1+nx]-v[b-1]-v[b-1+nx])/4)/h;K[b]=Math.min(.22,l*l*S*dt/h/h/N)}
    for(let t=0;t<N;t++){
      for(let j=1;j<nr-1;j++)for(let i=1;i<nx;i++){const a=ix(i,j);u2[a]=u[a];if(!fu[a]||fix[a])continue;const k=(K[iv(i,j)]+K[iv(i-1,j)])/2;if(k<1e-4)continue;const c=u[a],p=fu[a+nx+1]?u[a+nx+1]-c:0,m=fu[a-nx-1]?u[a-nx-1]-c:0;u2[a]=c+k*((p*(j+1)+m*j)/(j+.5)+(fu[a+1]?u[a+1]-c:0)+(fu[a-1]?u[a-1]-c:0))}
      for(let j=1;j<nr-1;j++)for(let i=1;i<nx;i++){const a=ix(i,j);u[a]=u2[a]}
      for(let j=1;j<nr-1;j++)for(let i=1;i<nx-1;i++){const a=iv(i,j);v2[a]=v[a];if(!fv[a])continue;const k=(K[a]+K[a-nx])/2;if(k<1e-4)continue;const c=v[a];v2[a]=c+k*((fv[a+nx]?v[a+nx]-c:0)+(v[a-nx]-c)+(fv[a+1]?v[a+1]-c:0)+(fv[a-1]?v[a-1]-c:0))}
      for(let j=1;j<nr-1;j++)for(let i=1;i<nx-1;i++){const a=iv(i,j);v[a]=v2[a]}
    }
  }
  const g_l=x=>x<G.xj?1:Math.min(14,1+G.ml*(x-G.xj));
  function step(dt,n){
    q+=(Q-q)*.12;const up=[0,q/(2*Math.PI*G.S[0]),q/(2*Math.PI*G.S[1])];
    for(let j=0;j<nr;j++)for(let i=0;i<=nx;i++){const a=ix(i,j);if(fix[a]){u2[a]=up[fix[a]];continue}if(!fu[a]){u2[a]=0;continue}const x=x0+i*h,r=(j+.5)*h,hx=x-.5*dt*u[a],hr=r-.5*dt*sv(x,r);u2[a]=su(x-dt*su(hx,hr),r-dt*sv(hx,hr))}
    for(let j=1;j<=nr;j++)for(let i=0;i<nx;i++){const a=iv(i,j);if(!fv[a]){v2[a]=0;continue}const x=x0+(i+.5)*h,r=j*h,hx=x-.5*dt*su(x,r),hr=r-.5*dt*v[a];v2[a]=sv(x-dt*su(hx,hr),r-dt*sv(hx,hr))}
    [u,u2]=[u2,u];[v,v2]=[v2,v];mix(dt);
    /* a cold start can lock into water running backwards up the tube, which the full flow runs never show ahead of the slit. Hold that back, and only that */
    if(G.hold){const e=Math.min(nx,Math.floor((G.xj-x0)/h)),m=Math.floor(G.hold/h);for(let j=0;j<m;j++)for(let i=0;i<e;i++){const a=ix(i,j);if(u[a]<0&&!fix[a])u[a]*=.8}}
    project(n);
  }
  /* speeds at cell middles, mm/s, for drawing */
  function out(){const o=new Float32Array(nx*nr*2);for(let j=0;j<nr;j++)for(let i=0;i<nx;i++){const b=iv(i,j),a=ix(i,j);if(!solid[b]){o[2*b]=(u[a]+u[a+1])/2;o[2*b+1]=(v[b]+v[b+nx])/2}}return o}
  const left=()=>{let m=0,s=0;for(let j=0;j<nr;j++)for(let i=0;i<nx;i++){const a=ix(i,j),b=iv(i,j);if(inv[b]===0)continue;const d=Math.abs((fu[a+1]*u[a+1]-fu[a]*u[a])*(j+.5)+fv[b+nx]*v[b+nx]*(j+1)-fv[b]*v[b]*j)/(j+.5);if(d>m)m=d;s+=d}return[m,s/nx/nr]};
  return{shape,step,out,left,drive(o){Q=o.Q;U=o.U},get size(){return{nx,nr,h,x0,solid:solid.slice()}},flux(i){let s=0;for(let j=0;j<nr;j++)s+=u[ix(i,j)]*fu[ix(i,j)]*(j+.5)*h*h*2*Math.PI;return s}};
};
const slit=P=>P.N?P.N.reduce((t,z)=>t+Math.PI*(z.A[1]+z.B[1])*z.s,0):Math.PI*((P.pod?P.rn:P.Rm)**2-(P.pod?0:P.rs)**2);
/* the picture: solver in a background worker, colours for speed, dots carried by the water. Runs at about 1/30 of real speed */
const WATER=(cv,say)=>{
  const cx=cv.getContext("2d"),SLOW=1/30,DT=.0011,im=document.createElement("canvas"),ic=im.getContext("2d");let w=null,f=null,P=null,D=null,g=null,key="",busy=false,last=0,prev=0,on=false,seen=true,idle=performance.now(),raf=0,cells=26000,ms=0,ns=0,data=null,sent=0,dead=false,rest=false,need=true;
  const LUT=(()=>{const c=[[0,5,26,42],[.3,12,84,124],[.62,48,172,198],[1,214,247,214]],o=new Uint8Array(768);for(let i=0;i<256;i++){const t=i/255,k=c.findIndex(q=>q[0]>=t),b=c[Math.max(1,k)],a=c[Math.max(1,k)-1],m=(t-a[0])/(b[0]-a[0]);for(let j=0;j<3;j++)o[i*3+j]=a[j+1]+(b[j+1]-a[j+1])*m}return o})();
  const start=()=>{if(w||dead)return;const src="const WCORE="+WCORE.toString()+`;let c=WCORE(),d={},n=0;onmessage=e=>{const m=e.data;if(m.g)c.shape(m.g);if(m.d)d=m.d;const t=performance.now();n++;c.drive({Q:d.Q,U:Math.max(d.U,n<300?800:0)});c.step(${DT},20);const o=c.out(),z=c.size;postMessage({o,...z,id:m.id,ms:performance.now()-t},[o.buffer])}`;
    try{w=new Worker(URL.createObjectURL(new Blob([src],{type:"text/javascript"})))}catch(e){dead=true;say("This browser won’t run the live water.");return}
    w.onerror=()=>{dead=true;w=null;say("The live water stopped with an error. The other pictures still work.")};
    w.onmessage=e=>{f=e.data;busy=false;ns++;ms+=(f.ms-ms)/Math.min(ns,30);if(ns>40&&ms>30&&cells>11000){cells*=.65;ns=0;key="";aim()}paint()}};
  /* dots: 0 water it drags, 1 pumped water, 2 ink */
  const N=620,INK=500,X=new Float32Array(N+INK),R=new Float32Array(N+INK),K=new Uint8Array(N+INK),L=new Float32Array(N+INK),A=new Float32Array(N+INK),GG=new Int8Array(N+INK);let ink=0;
  const bad=(x,r)=>{const i=Math.floor((x-f.x0)/f.h),j=Math.floor(r/f.h);return i<0||j<0||i>=f.nx||j>=f.nr||f.solid[i+j*f.nx]};
  const vel=(x,r,o)=>{let a=(x-f.x0)/f.h-.5,b=r/f.h-.5;a=Math.max(0,Math.min(f.nx-1.001,a));b=Math.max(0,Math.min(f.nr-1.001,b));const i=a|0,j=b|0,q=f.o,k=2*(i+j*f.nx),m=k+2*f.nx;a-=i;b-=j;for(let c=0;c<2;c++)o[c]=(q[k+c]*(1-a)+q[k+2+c]*a)*(1-b)+(q[m+c]*(1-a)+q[m+2+c]*a)*b;return o};
  function seed(i,any){GG[i]=Math.random()<.5?1:-1;A[i]=0;L[i]=2.5+Math.random()*4;if(any)A[i]=Math.random()*L[i];
    if(i<N*.36){K[i]=1;const s=Math.random();X[i]=P.xb2+1.5+Math.random()*4;R[i]=Math.sqrt(P.Ri**2+(P.Rop**2-P.Ri**2)*(.04+.92*s));L[i]+=2}
    else{K[i]=0;for(let t=0;t<9;t++){X[i]=g.x0+Math.random()*g.show*.86;R[i]=Math.random()*g.see;if(!bad(X[i],R[i]))break}}}
  function move(dt){const o=[0,0],p=[0,0],dw=dt*SLOW;
    for(let i=0;i<N+ink;i++){A[i]+=dt;if(A[i]>L[i]){if(i<N)seed(i);else L[i]=0;continue}
      vel(X[i],R[i],o);vel(X[i]+o[0]*dw/2,Math.abs(R[i]+o[1]*dw/2),p);X[i]+=p[0]*dw;R[i]+=p[1]*dw;if(R[i]<0){R[i]=-R[i];GG[i]=-GG[i]}
      if(X[i]>P.xb1-2.5&&X[i]<P.xb2&&R[i]>P.Ri&&R[i]<P.Rop){X[i]=P.xb2+2;if(K[i]===0)K[i]=1;continue}
      if(X[i]>g.x0+g.show+10||X[i]<g.x0-10||R[i]>g.see+10||bad(X[i],R[i])){if(i<N)seed(i);else L[i]=0}}}
  function paint(){const ww=Math.min(f.nx,Math.ceil(g.show/f.h)),hh=Math.min(f.nr,Math.ceil(g.see/f.h));if(im.width!==ww||im.height!==hh*2){im.width=ww;im.height=hh*2;data=ic.createImageData(ww,hh*2)}const q=data.data,top=Math.max(2600,g.top);
    for(let j=0;j<hh;j++)for(let i=0;i<ww;i++){const b=2*(i+j*f.nx),s=Math.min(255,255*Math.pow((f.o[b]**2+f.o[b+1]**2)/(top*top),.34))|0,a=((hh-1-j)*ww+i)*4,c=((hh+j)*ww+i)*4;q[a]=q[c]=LUT[s*3];q[a+1]=q[c+1]=LUT[s*3+1];q[a+2]=q[c+2]=LUT[s*3+2];q[a+3]=q[c+3]=255}ic.putImageData(data,0,0)}
  function draw(){const d=Math.min(devicePixelRatio||1,2),W=Math.round(cv.clientWidth*d),H=Math.round(cv.clientHeight*d);if(!W||!H||!f||!g)return;if(cv.width!==W||cv.height!==H){cv.width=W;cv.height=H}
    const k=W/g.show,Y=(r,s)=>H/2-s*r*k,XX=x=>(x-g.x0)*k;cx.imageSmoothingEnabled=true;cx.fillStyle="#051a2a";cx.fillRect(0,0,W,H);cx.drawImage(im,0,H/2-im.height/2*f.h*k,im.width*f.h*k,im.height*f.h*k);
    const o=[0,0],T=.0034;cx.lineCap="round";
    for(const[t,c,b]of[[0,"#fff",1.5],[1,"#ff9a5c",2.1],[2,"#ffe34d",2.6]])for(let q=0;q<3;q++){cx.beginPath();for(let i=0;i<N+ink;i++){if(K[i]!==t||L[i]<=0)continue;const a=Math.min(1,A[i]/.5,(L[i]-A[i])/.8);if(Math.min(2,a*3|0)!==q)continue;vel(X[i],R[i],o);const x=XX(X[i]),y=Y(R[i],GG[i]);cx.moveTo(x-o[0]*T*k,y+GG[i]*o[1]*T*k);cx.lineTo(x+.1,y)}cx.globalAlpha=[.2,.5,.85][q]*(t?1:.8);cx.strokeStyle=c;cx.lineWidth=b*d;cx.stroke()}cx.globalAlpha=1;
    for(const s of[1,-1]){cx.beginPath();for(const l of P.loops){l.flatMap(q=>q[1]).forEach((v,i)=>i?cx.lineTo(XX(v[0]),Y(v[1],s)):cx.moveTo(XX(v[0]),Y(v[1],s)));cx.closePath()}cx.fillStyle="#fff";cx.fill();cx.fillStyle="#f47230";cx.fillRect(XX(P.xb1),Math.min(Y(P.Rop,s),Y(P.Ri,s)),(P.xb2-P.xb1)*k,(P.Rop-P.Ri)*k)}}
  /* choose the window and the grid for the shape on show */
  function aim(){if(!P)return;const asp=(cv.clientWidth||400)/(cv.clientHeight||212),len=Math.ceil(Math.max(P.xe+190,1.45*P.Rx*2*asp)/20)*20,nx=Math.round(Math.sqrt(cells*asp/.373)/10)*10,k=[len,nx,asp.toFixed(2),JSON.stringify(P.loops)].join();if(k===key)return;key=k;const see=len/asp/2;
    g={show:len,see,x0:-Math.round((len-P.xe)*.38),len:len*1.5,rmax:see*1.12,nx,ml:.012,xj:P.xj,hold:P.pod?0:P.rt,L:P.loops.map(l=>l.flatMap(s=>s[1])),xb1:P.xb1,xb2:P.xb2,Ri:P.Ri,Rop:P.Rop,id:++sent};g.top=D.Q/(slit(P))*.95;ask(true)}
  const ask=big=>{if(!w)return;if(busy&&!big)return;busy=true;w.postMessage({g:big?g:null,d:D,id:g.id})};
  function tick(t){raf=0;if(!on||document.hidden||!seen||dead){prev=0;return}if(performance.now()-idle>6e4){rest=true;say("Paused to save battery. Tap the water to go on.");prev=0;return}
    if(!busy&&t-last>31){last=t;ask()}
    if(f&&f.id!==undefined){if(need&&f.id===g.id){need=false;for(let i=0;i<N;i++)seed(i,true)}if(!need&&prev&&f.id===g.id)move(Math.min(.05,(t-prev)/1e3));draw()}prev=t;raf=requestAnimationFrame(tick)}
  const wake=()=>{idle=performance.now();if(rest){rest=false;say(null)}if(on&&!raf&&!dead)raf=requestAnimationFrame(tick)};
  for(const e of["pointerdown","input","scroll","keydown"])addEventListener(e,wake,{passive:true,capture:true});document.addEventListener("visibilitychange",wake);
  if(typeof IntersectionObserver!=="undefined")new IntersectionObserver(e=>{seen=e[e.length-1].isIntersecting;if(seen)wake()}).observe(cv);
  const drop=e=>{if(!f||!g)return;const b=cv.getBoundingClientRect(),k=b.width/g.show,x=(e.clientX-b.left)/k+g.x0,y=(b.height/2-(e.clientY-b.top))/k;for(let n=0;n<(e.type==="pointerdown"?110:14);n++){const a=Math.random()*6.283,q=Math.sqrt(Math.random())*9,X1=x+q*Math.cos(a),Y1=y+q*Math.sin(a);if(bad(X1,Math.abs(Y1)))continue;const i=N+inkAt;inkAt=(inkAt+1)%INK;ink=Math.min(INK,Math.max(ink,i-N+1));X[i]=X1;R[i]=Math.abs(Y1);GG[i]=Y1<0?-1:1;K[i]=2;A[i]=.6;L[i]=9}};let inkAt=0,down=false;
  cv.addEventListener("pointerdown",e=>{if(rest)return;down=true;drop(e)});cv.addEventListener("pointermove",e=>{if(down)drop(e)});for(const t of["pointerup","pointercancel","pointerleave"])cv.addEventListener(t,()=>down=false);
  return{show(p,d){const fresh=!P||P.pod!==p.pod;P=p;D=d;start();aim();g.top=D.Q/(slit(P))*.95;
      if(fresh)need=true;
      on=true;wake()},stop(){on=false},get info(){return{ms,nx:f&&f.nx,nr:f&&f.nr,id:f&&f.id}}};
};
if(typeof module!=="undefined")module.exports=WCORE;
