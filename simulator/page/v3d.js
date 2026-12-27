/* 3D view of the shape on the sliders: the cross-section spun round its centre line. Small and self-contained, draws only when something changes. */
const V3D=cv=>{
  const gl=cv.getContext&&cv.getContext("webgl",{alpha:true,antialias:true,premultipliedAlpha:true});if(!gl)return null;
  const sh=(t,s)=>{const o=gl.createShader(t);gl.shaderSource(o,s);gl.compileShader(o);return o};let pr,loc,buf;
  const init=()=>{pr=gl.createProgram();
    gl.attachShader(pr,sh(gl.VERTEX_SHADER,"attribute vec3 p,n;uniform mat4 m;uniform mat3 r;varying vec3 N,V;uniform vec3 c;uniform float d;void main(){N=r*n;V=vec3(0.,0.,d)-r*(p-c);gl_Position=m*vec4(p,1.);}"));
    gl.attachShader(pr,sh(gl.FRAGMENT_SHADER,"precision mediump float;varying vec3 N,V;uniform vec3 k;uniform float g;void main(){vec3 n=normalize(N),v=normalize(V);float f=dot(n,v);if(f<0.){n=-n;f=-f;}float l=.42+.5*max(dot(n,normalize(vec3(-.35,.8,.55))),0.)+.18*max(dot(n,normalize(vec3(.7,-.2,.5))),0.);vec3 h=normalize(v+normalize(vec3(-.35,.8,.55)));float s=.22*pow(max(dot(n,h),0.),40.);float a=g>0.?.1+.55*pow(1.-f,2.):1.;gl_FragColor=vec4((k*l+s)*a,a);}"));
    gl.linkProgram(pr);loc={p:gl.getAttribLocation(pr,"p"),n:gl.getAttribLocation(pr,"n")};for(const u of["m","r","c","d","k","g"])loc[u+"_"]=gl.getUniformLocation(pr,u);buf={};key=""};
  let key="",P=null,mode="cut",yaw=.62,pit=.36,zoom=1,part={};init();
  cv.addEventListener("webglcontextlost",e=>e.preventDefault());cv.addEventListener("webglcontextrestored",()=>{init();P&&(mesh(),draw())});
  const put=(id,v,i)=>{const b=buf[id]??={v:gl.createBuffer(),i:gl.createBuffer()};gl.bindBuffer(gl.ARRAY_BUFFER,b.v);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(v),gl.DYNAMIC_DRAW);gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,b.i);gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,new Uint16Array(i),gl.DYNAMIC_DRAW);part[id]=i.length};
  /* angle 0 is up; the cut takes out a third, facing the viewer */
  const CUT=[Math.PI/6,Math.PI/6+2*Math.PI/3],at=(x,r,t)=>[x,r*Math.cos(t),r*Math.sin(t)];
  function mesh(){
    const[a0,a1]=mode==="cut"?[CUT[1],CUT[0]+2*Math.PI]:[0,2*Math.PI],N=mode==="cut"?66:96,v=[],ix=[];let n0=0;
    for(const[,q0]of P.loops[0]){const q=q0.filter((u,i)=>!i||Math.hypot(u[0]-q0[i-1][0],u[1]-q0[i-1][1])>1e-4),n=q.length;if(n<2)continue;
      for(let i=0;i<n;i++){const u=q[Math.max(i-1,0)],w=q[Math.min(i+1,n-1)],l=Math.hypot(w[0]-u[0],w[1]-u[1])||1,nx=(w[1]-u[1])/l,nr=-(w[0]-u[0])/l;
        for(let k=0;k<=N;k++){const t=a0+(a1-a0)*k/N;v.push(...at(q[i][0],q[i][1],t),...at(nx,nr,t))}}
      for(let i=0;i<n-1;i++)for(let k=0;k<N;k++){const a=n0+i*(N+1)+k,b=a+N+1;ix.push(a,b,b+1,a,b+1,a+1)}n0+=n*(N+1)}
    put("body",v,ix);
    if(mode==="cut"){const q=P.loops[0].flatMap(s=>s[1]).filter((u,i,a)=>{const w=a[(i+a.length-1)%a.length];return Math.hypot(u[0]-w[0],u[1]-w[1])>.02}),T=ears(q),cv=[],ci=[];
      for(const t of CUT){const o=cv.length/6,nn=[0,-Math.sin(t),Math.cos(t)];for(const u of q)cv.push(...at(u[0],u[1],t),...nn);ci.push(...T.map(i=>i+o))}put("cap",cv,ci)}else part.cap=0;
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
  function draw(){
    if(!P)return;const dpr=Math.min(devicePixelRatio||1,2),W=Math.round(cv.clientWidth*dpr),H=Math.round(cv.clientHeight*dpr);if(!W||!H)return;if(cv.width!==W||cv.height!==H){cv.width=W;cv.height=H}
    const cy=Math.cos(yaw),sy=Math.sin(yaw),cp=Math.cos(pit),sp=Math.sin(pit),R=[cy,sp*sy,-cp*sy, 0,cp,sp, sy,-sp*cy,cp*cy],as=W/H,f=2.6,
      hw=P.xe/2*Math.abs(cy)+P.Rx*Math.abs(sy),hh=P.Rx*(cp+.25)+P.xe/2*Math.abs(sy)*Math.abs(sp),D=(Math.max(hw*f/as,hh*f)*1.1+Math.max(P.xe/2*Math.abs(sy),P.Rx)*.8)/zoom,cx=P.xe/2,zn=D*.05,zf=D*4+P.xe,A=(zf+zn)/(zn-zf),B=2*zf*zn/(zn-zf);
    /* view = R*(p-c) moved back by D; projection f/aspect, f */
    const m=[];for(let c=0;c<3;c++){const x=R[c*3],y=R[c*3+1],z=R[c*3+2];m.push(x*f/as,y*f,z*A,-z)}const tx=-R[0]*cx,ty=-R[1]*cx,tz=-R[2]*cx-D;m.push(tx*f/as,ty*f,tz*A+B,-tz);
    gl.viewport(0,0,W,H);gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);gl.enable(gl.DEPTH_TEST);gl.useProgram(pr);gl.uniformMatrix4fv(loc.m_,false,m);gl.uniformMatrix3fv(loc.r_,false,R);gl.uniform3f(loc.c_,cx,0,0);gl.uniform1f(loc.d_,D);
    const go=(id,k,g)=>{if(!part[id])return;gl.bindBuffer(gl.ARRAY_BUFFER,buf[id].v);gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,buf[id].i);for(const[a,o]of[[loc.p,0],[loc.n,12]]){gl.enableVertexAttribArray(a);gl.vertexAttribPointer(a,3,gl.FLOAT,false,24,o)}gl.uniform3f(loc.k_,...k);gl.uniform1f(loc.g_,g);gl.drawElements(gl.TRIANGLES,part[id],gl.UNSIGNED_SHORT,0)};
    gl.disable(gl.BLEND);gl.depthMask(true);go("pump",[.98,.46,.16],0);
    if(mode==="glass"){gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);gl.depthMask(false);go("body",[.95,.99,1],1);gl.depthMask(true)}
    else{go("body",[.93,.96,.97],0);go("cap",[.55,.72,.8],0)}
  }
  /* one finger or mouse spins, two fingers or wheel (in the big view) zoom, arrow keys spin */
  const pt=new Map;let gap=0;const lim=()=>{pit=Math.max(-1.5,Math.min(1.5,pit));zoom=Math.max(.6,Math.min(5,zoom))};let q=0;const ask=()=>{if(!q)q=requestAnimationFrame(()=>{q=0;draw()})};
  cv.addEventListener("pointerdown",e=>{pt.set(e.pointerId,[e.clientX,e.clientY]);try{cv.setPointerCapture(e.pointerId)}catch(_){}gap=0});
  cv.addEventListener("pointermove",e=>{const o=pt.get(e.pointerId);if(!o)return;if(pt.size===1){yaw+=(e.clientX-o[0])*.009;pit+=(e.clientY-o[1])*.009}pt.set(e.pointerId,[e.clientX,e.clientY]);if(pt.size===2){const[a,b]=[...pt.values()],g=Math.hypot(a[0]-b[0],a[1]-b[1]);if(gap)zoom*=g/gap;gap=g}lim();ask()});
  for(const t of["pointerup","pointercancel"])cv.addEventListener(t,e=>{pt.delete(e.pointerId);gap=0});
  cv.addEventListener("wheel",e=>{if(!cv.closest(".big"))return;e.preventDefault();zoom*=Math.exp(-e.deltaY*.0015);lim();ask()},{passive:false});
  cv.addEventListener("keydown",e=>{const k={ArrowLeft:[-.12,0],ArrowRight:[.12,0],ArrowUp:[0,-.12],ArrowDown:[0,.12]}[e.key];if(k){e.preventDefault();yaw+=k[0];pit+=k[1];lim();ask()}else if(e.key==="+"||e.key==="-"){zoom*=e.key==="+"?1.15:.87;lim();ask()}});
  return{show(p,m){const k=m+JSON.stringify(p.loops[0]);mode=m;P=p;if(k!==key){key=k;mesh()}ask()},ears};
};
