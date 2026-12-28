/* ---- the drawing you can pull about: jets, the inside curve and the outside curve ----
   Works on the shape in S.p: a jet is [mm back from the earliest place, slit width, degrees the opening turns inward]; a curve is a list of [how far along 0..1, mm moved]. */
const PMAX=6,END=["inside","outside"],CV={inside:{k:"ci",lo:-25,hi:15},outside:{k:"co",lo:-20,hi:40}};
let ed="jets",selJ=0,selP=-1,drag=null,hits=[],past=[],lastLm=100,held="";
const jl=p=>M.jets(p).map(j=>j.slice()),round=(v,s=1)=>Math.round(v/s)*s,lim=(v,a,b)=>Math.max(a,Math.min(b,v));
const setJets=(p,L)=>{L=L.map(j=>[round(lim(j[0],0,500),.5),round(lim(j[1],L.length>1?3:6,30),.1),round(lim(j[2],-15,60))]);if(L.length===1){const[e,s,a]=L[0];Object.assign(p,{J:null,e,s,th:a,ja:0})}else Object.assign(p,{J:L,e:0,th:0,ja:0})};
/* change one thing on the jet that is picked. The outlet moves with the last slit, so the tail keeps its opening */
const onJet=(p,i,v)=>keepTail(p,()=>{const L=jl(p);L[Math.min(selJ,L.length-1)][i]=v;setJets(p,L)});
const keepPast=()=>{const s=JSON.stringify(S.p);if(past[past.length-1]!==s){past.push(s);if(past.length>40)past.shift()}};
const change=f=>{keepPast();S.p=clone(S.p);f(S.p);go()};
const ghost=[.2,.4,.6,.8].map(u=>[u,0]),pts=p=>{const c=p[CV[ed].k];return c&&c.length?c:ghost};
/* where each jet leaves, and where it points */
const mouths=P=>P.N?P.N.map(z=>({E:[(z.A[0]+z.B[0])/2,(z.A[1]+z.B[1])/2],t:z.t,s:z.s,S:z.S,B:z.B})):[{E:[P.xj,(P.rs+P.Rm)/2],t:(P.ja||0)*Math.PI/180,s:P.s,S:[P.xj-16,(P.rs+P.Rm)/2],B:[P.xj,P.Rm]}];
const flat=P=>P.loops.map(l=>l.flatMap(s=>s[1]));
function picture(P,p){
  const el=$("pic"),bigv=$("pool").classList.contains("big"),VW=Math.max(300,el.parentNode.clientWidth||400),half=ed==="jets",U=v=>v.toFixed(1);
  const m=mouths(P),xa=half?Math.max(-10,P.xb2-34):-16,xb=P.xe+(half?46:30),top=half?52:14,V0=Math.round(bigv?lim(innerHeight*.56,200,VW*1.05):VW*(VW<600?.55:.33)),VH=drag?drag.VH:half?Math.min(V0,Math.max(150,Math.round(top+22+P.Rx*(VW-12)/(xb-xa)))):V0,kk=drag?drag.kk:Math.min((VW-12)/(xb-xa),half?(VW-86)/(m[m.length-1].E[0]-xa):9e9,half?(VH-top-20)/P.Rx:(VH/2-8)/(P.Rx+(ed==="outside"?6:0))),cy=half?VH-20:VH/2,x0=drag?drag.x0:(half?6:(VW-(xb-xa)*kk)/2)-xa*kk;
  const X=x=>x0+x*kk,Y=(r,g=1)=>cy-g*r*kk,at=(x,r,g)=>U(X(x))+" "+U(Y(r,g)),path=(a,g)=>a.map((q,i)=>(i?"L":"M")+at(q[0],q[1],g)).join("");
  el.setAttribute("viewBox",`0 0 ${VW} ${VH}`);let h=half?`<line x1="0" x2="${VW}" y1="${cy}" y2="${cy}" stroke="#fff" stroke-width="1.2" stroke-dasharray="9 5 2 5" opacity=".7"/><text x="6" y="${cy+15}" fill="#fff" font-size="12.5">Centre of the tube</text>`:"";
  const curve=(a,g)=>{const q=a.map(v=>[X(v[0]),Y(v[1],g)]);let d="M"+U(q[0][0])+" "+U(q[0][1]);for(let i=0;i<q.length-1;i++){const A=q[Math.max(i-1,0)],B=q[i],C=q[i+1],D=q[Math.min(i+2,q.length-1)];d+=`C${U(B[0]+(C[0]-A[0])/6)} ${U(B[1]+(C[1]-A[1])/6)} ${U(C[0]-(D[0]-B[0])/6)} ${U(C[1]-(D[1]-B[1])/6)} ${U(C[0])} ${U(C[1])}`}return d};
  const sl=(a,g,c,w,o)=>`<path class="stream" d="${curve(a,g)}" fill="none" stroke="${c}" stroke-width="${U(w)}" stroke-linecap="round" opacity="${o}"/>`;
  for(const g of half?[1]:[1,-1]){
    const out=P.Rm+(P.re-P.Rm)*M.holds(P.flare||0),end=P.Lm>30?out:m[m.length-1].B[1];
    for(const f of[.12,.42,.72])h+=sl([[-60,(P.Rin+18)*f],[40,P.Rin*f],[(P.xj+35)/2,P.bore((P.xj+35)/2)*f],[P.xj,P.bore(P.xj)*f],[P.xe+90,end*f]],g,"#fff",1.6,.45);
    /* the pumped water: straight out of each opening, then carried along the tube */
    m.forEach((z,k)=>{const c=Math.cos(z.t),n=Math.sin(z.t),wd=Math.max(3,z.s*kk*.62),nx=m[k+1],L=Math.max(18,34*c+8),r1=Math.max(4,z.E[1]-L*n),x1=z.E[0]+L*c,xe=Math.max(P.xe+90,x1+50),r2=Math.max(3,r1-Math.max(0,n)*26);
      h+=sl([z.S,z.E,[x1,r1],[x1+46,r2],...(xe>x1+70?[[xe,Math.max(3,r2-n*12)]]:[])],g,"#ffb27d",wd,.95)});
    const mm=(P.Ri+P.Rop)/2,q=P.mouth;h+=sl(P.intake==="front"?[[-55,q[1]+4],[2,q[1]],[60,mm],[P.xb1,mm]]:P.intake==="outside"?[[P.xi-45,P.Rh+9],[P.xi+4,P.Rh+5],[q[0]+3,q[1]+2],[P.xb1-16,mm+3],[P.xb1,mm]]:[[P.xi-55,P.bore(P.xi)-9],[P.xi,P.bore(P.xi)-5],[q[0]+2,q[1]],[P.xb1-10,mm],[P.xb1,mm]],g,"#fff",3,.9);
    for(const l of flat(P))h+=`<path d="${path(l,g)}Z" fill="#fff" fill-opacity=".97"/>`;
    h+=`<rect x="${U(X(P.xb1))}" y="${U(Y(g>0?P.Rop:P.Ri,g))}" width="${U((P.xb2-P.xb1)*kk)}" height="${U((P.Rop-P.Ri)*kk)}" fill="var(--you)"/>`;
  }
  /* handles */
  hits=[];const hit=(x,y,o)=>{hits.push({x,y,...o});return`<circle class="grab" cx="${U(x)}" cy="${U(y)}" r="22" fill="transparent"/>`};
  if(half){
    const J=jl(p),kn=[];selJ=Math.min(selJ,J.length-1);
    m.forEach((z,k)=>{const on=k===selJ,x=X(z.E[0]),y=Y(z.E[1]),R=58,c=Math.cos(z.t),n=Math.sin(z.t),kx=x+R*c,ky=y+R*n,gx=x,gy=20;
      h+=`<line x1="${U(gx)}" x2="${U(x)}" y1="${gy}" y2="${U(y)}" stroke="#0c2129" stroke-width="${on?2:1.2}" stroke-dasharray="3 4" opacity="${on?.8:.45}"/>`;
      if(on)h+=`<path d="M${U(x+R*.72)} ${U(y)}A${R*.72} ${R*.72} 0 0 ${z.t>=0?1:0} ${U(x+R*.72*c)} ${U(y+R*.72*n)}" fill="none" stroke="#ffe34d" stroke-width="2"/>`;
      h+=`<line x1="${U(x)}" y1="${U(y)}" x2="${U(kx-15*c)}" y2="${U(ky-15*n)}" stroke="#0c2129" stroke-width="7" stroke-linecap="round" opacity=".55"/><line x1="${U(x)}" y1="${U(y)}" x2="${U(kx-15*c)}" y2="${U(ky-15*n)}" stroke="#ffe34d" stroke-width="3.5" stroke-linecap="round"/>`;
      kn.push(`<g data-h="aim${k}">${hit(kx,ky,{t:"aim",k})}<circle cx="${U(kx)}" cy="${U(ky)}" r="${on?15:12}" fill="#ffe34d" stroke="#0c2129" stroke-width="2"/><text x="${U(kx)}" y="${U(ky+4.5)}" text-anchor="middle" font-size="12.5" font-weight="700" fill="#0c2129">${Math.round(z.t*180/Math.PI)}°</text></g>`,
        `<g data-h="slide${k}">${hit(gx,gy,{t:"slide",k})}<rect x="${U(gx-19)}" y="${gy-14}" width="38" height="28" rx="14" fill="${on?"#fff":"#cfe6ec"}" stroke="#0c2129" stroke-width="2"/><text x="${U(gx)}" y="${gy+5}" text-anchor="middle" font-size="14" font-weight="700" fill="#0c2129">‹${k+1}›</text></g>`)});
    h+=kn.join("");
  }else{
    const q=pts(p),real=q!==ghost;let line,xp;
    if(ed==="inside"){xp=u=>45+u*((P.XE||P.xe)-45);line=u=>{const x=xp(u);return x<=P.xj?P.bore(x):inside(P,x)}}
    else{const o=rim(P);xp=u=>o[0][0]+u*(o[o.length-1][0]-o[0][0]);line=u=>lerp(o,xp(u))}
    h+=`<path d="${path(Array.from({length:61},(_,i)=>[xp(i/60),line(i/60)]),1)}" fill="none" stroke="#ffe34d" stroke-width="4" stroke-linejoin="round"/>`;
    q.forEach(([u],i)=>{const x=X(xp(u)),y=Y(line(u)),on=i===selP&&real;h+=`<g data-h="pt${i}">${hit(x,y,{t:"pt",k:i})}<circle cx="${U(x)}" cy="${U(y)}" r="${on?12:10}" fill="${real&&Math.abs(q[i][1])>.05||on?"#ffe34d":"#fff"}" stroke="#0c2129" stroke-width="${on?3.5:2}"/></g>`});
    hits.line=x=>{const u=((x-x0)/kk-xp(0))/(xp(1)-xp(0));return{u,y:u>0&&u<1?Y(line(u)):1e9}};hits.span=xp(1)-xp(0);
  }
  el.innerHTML=h;el.kk=kk;el.VH=VH;el.x0=x0;bar(P,p);
}
const lerp=(a,x)=>{let i=1;while(i<a.length-1&&a[i][0]<x)i++;const[p,q]=[a[i-1],a[i]];return p[1]+(q[1]-p[1])*lim((x-p[0])/(q[0]-p[0]||1),0,1)};
/* the inside surface behind the first slit: from each slit to the next, then the tail */
const inside=(P,x)=>{if(!P.N)return lerp(tailOf(P),x);for(let k=P.N.length-1;k>=0;k--){const z=P.N[k];if(x>=z.B[0]){if(k===P.N.length-1)return P.Lm>.5?lerp(P.tail,x):P.end[1];return Math.max(12,z.D+P.C(x))}if(x>=z.x)return z.B[1]}return P.bore(x)};
const tailOf=P=>P.Lm>.5?P.loops[0].filter(s=>s[0]==="bore").map(s=>s[1]).find(a=>a.length===24&&Math.abs(a[0][0]-P.xj)<.01)||[[P.xj,P.Rm],[P.xe,P.re]]:[[P.xj,P.Rm],[P.xe,P.re]];
/* the outside line that the drawn curve sits on: the same stretch whether or not it has been drawn on yet */
const rim=P=>P.top1||M.build({...S.p,co:[[.5,1e-4]]}).top1;
const say=()=>{const p=S.p,d=M.dims(p);if(held)return held;
  if(ed==="jets"){const J=jl(p),j=J[selJ],n=J.length,end=selJ===n-1&&d.Lm<1;return`Jet ${selJ+1}${n>1?" of "+n:""}: ${j[2]?`${Math.abs(j[2])}° ${j[2]>0?"inward":"outward"}`:"straight back"}, ${+fmt(j[1],1)} mm slit, ${end?"at the very end":`${Math.round((d.N?d.xe-d.N[selJ].B[0]:d.Lm))} mm before the end`}. Drag ‹${selJ+1}› to slide it, the yellow knob to swing it.`}
  const c=p[CV[ed].k];if(selP>=0&&c&&c[selP]){const v=c[selP][1],i=ed==="inside";return`This point is ${Math.abs(v)<.1?"level":`${fmt(Math.abs(v),0)} mm ${v>0?(i?"wider":"fatter"):(i?"narrower":"slimmer")}`}. Tap the line to add a point.`}
  return`Drag a point to bend the ${ed} surface. Tap the yellow line to add a point.`};
function bar(P,p){
  for(const b of $("edm").children)b.setAttribute("aria-pressed",b.dataset.k===ed);const n=jl(p).length,c=p[CV[ed]?.k],B=[];
  if(ed==="jets")B.push(["add","Add a jet",n<4],["cut","Remove jet",n>1],["end",P.Lm<1?"End jet: on":"End jet: off",1,P.Lm<1]);else B.push(["cutp","Remove point",!!c&&selP>=0],["flat","Reset curve",!!c]);
  B.push(["undo","Undo",past.length>0]);$("edb").innerHTML=B.map(([k,t,ok,on])=>`<button data-k="${k}"${ok?"":" disabled"}${on===undefined?"":` aria-pressed="${on}"`}>${t}</button>`).join("");$("vnote").textContent=say();
}
$("edm").innerHTML=[["jets","Jets"],["inside","Inside curve"],["outside","Outside curve"]].map(([k,t])=>`<button data-k="${k}">${t}</button>`).join("");
$("edm").onclick=e=>{const k=e.target.dataset.k;if(k){ed=k;selP=-1;held="";go()}};
const addJet=p=>{const d=M.dims(p),L=jl(p),n=L.length;if(n>3)return;const l=L[n-1],k=n/(n+1),tail=d.Lm;for(const j of L)j[1]=Math.max(3,j[1]*k);
  if(tail>75){L.push([l[0]+60,l[1],0]);p.Lm=tail-60}else L.push([l[0]+60,l[1],0]);const re=d.re;setJets(p,L);p.re=p.Lm>1?re:null;if(p.re==null)p.re=M.dims(p).re;selJ=n};
const cutJet=p=>{const L=jl(p),n=L.length;if(n<2)return;const d=M.dims(p);L.splice(selJ,1);for(const j of L)j[1]=Math.min(30,j[1]*n/(n-1));setJets(p,L);const f=M.dims(p);if(d.Lm>1)p.Lm=round(Math.max(0,d.Lm+(selJ===n-1?60:0)));p.re=d.Lm>1?d.re:M.dims({...p,re:null}).Rm;selJ=Math.max(0,Math.min(selJ,n-2))};
const endJet=p=>{const d=M.dims(p);if(d.Lm<1){p.Lm=lastLm;p.re=d.Rm+Math.tan(Math.PI/90)*lastLm}else{lastLm=Math.max(40,d.Lm);p.Lm=0;p.re=d.Rm}};
$("edb").onclick=e=>{const k=e.target.dataset.k;held="";if(k==="undo"&&past.length){S.p=JSON.parse(past.pop());selP=-1;go()}
  if(k==="add")change(addJet);if(k==="cut")change(cutJet);if(k==="end")change(endJet);
  if(k==="flat")change(p=>{p[CV[ed].k]=null;selP=-1});if(k==="cutp")change(p=>{const c=p[CV[ed].k].filter((_,i)=>i!==selP);p[CV[ed].k]=c.some(q=>Math.abs(q[1])>.05)?c:null;selP=-1})};
/* fingers. The nearest handle within reach is taken, and it moves by as much as the finger does, so the finger never has to cover it */
{const el=$("pic"),where=e=>{const b=el.getBoundingClientRect(),v=el.viewBox.baseVal;return[(e.clientX-b.left)*v.width/b.width,(e.clientY-b.top)*v.height/b.height]};
  const near=(x,y,r=34)=>hits.map(q=>({q,d:Math.hypot(q.x-x,q.y-y)})).filter(o=>o.d<r).sort((a,b)=>a.d-b.d)[0]?.q;
  const onLine=(x,y)=>{if(!hits.line)return null;const l=hits.line(x);return l.u>.04&&l.u<.96&&Math.abs(l.y-y)<20?l.u:null};
  const start=(x,y)=>{let q=near(x,y),p=S.p;if(!q){const u=onLine(x,y);if(u==null)return false;const c=pts(p).map(a=>a.slice());if(c.length>=PMAX||c.some(a=>Math.abs(a[0]-u)<.06))return false;keepPast();const f=M.curve(c);c.push([round(u,.01),round(f(u),.1)]);c.sort((a,b)=>a[0]-b[0]);S.p=clone(p);S.p[CV[ed].k]=c;selP=c.findIndex(a=>Math.abs(a[0]-u)<.011);drag={t:"pt",k:selP}}
    else{keepPast();drag={t:q.t,k:q.k};if(q.t==="pt")selP=q.k;else selJ=q.k}
    held="";const d=M.dims(S.p);Object.assign(drag,{x,y,VH:el.VH,kk:el.kk,x0:el.x0,p:JSON.stringify(S.p),re:d.re,Lm:d.Lm,hx:q?q.x:x,hy:q?q.y:y,span:hits.span});if(drag.t==="aim"){const z=mouths(M.build(S.p))[drag.k];drag.ex=el.x0+z.E[0]*el.kk;drag.ey=q.y-58*Math.sin(z.t);}go();return true};
  const move=(x,y)=>{const g=drag,dx=(x-g.x)/g.kk,dy=(y-g.y)/g.kk,p=JSON.parse(g.p);held="";if(!g.go&&Math.hypot(x-g.x,y-g.y)<3)return;g.go=1;
    if(g.t==="aim"){let a=Math.atan2(g.hy+y-g.y-g.ey,g.hx+x-g.x-g.ex)*180/Math.PI;if(a>120||a<-120)a=a<0?-15:60;a=lim(a,-15,60);if(Math.abs(a)<2.5)a=0;S.p=p;onJet(p,2,round(a))}
    if(g.t==="slide"){const L=jl(p),n=L.length,last=g.k===n-1;let e=L[g.k][0]+dx;if(e<0){held="That’s as far forward as the pumps let it go.";e=0}
      if(g.k)e=Math.max(e,L[g.k-1][0]+30+L[g.k].at(1));if(!last)e=Math.min(e,L[g.k+1][0]-30);e=lim(e,0,450);
      const by=e-L[g.k][0];L[g.k][0]=e;setJets(p,L);if(last){p.Lm=round(Math.max(0,g.Lm-by));p.re=p.Lm>1?g.re:M.dims({...p,re:null}).Rm;if(p.Lm<1&&g.Lm>1)held=`Jet ${n} is now at the very end.`}S.p=p}
    if(g.t==="pt"){const v=CV[ed],c=(p[v.k]&&p[v.k].length?p[v.k]:ghost).map(a=>a.slice()),i=g.k,u=lim(c[i][0]+dx/(g.span||1),(i?c[i-1][0]:0)+.06,(i<c.length-1?c[i+1][0]:1)-.06);let r=c[i][1]-dy;
      if(r<v.lo||r>v.hi)held="That’s as far as this point goes.";r=lim(r,v.lo,v.hi);if(Math.abs(r)<.8)r=0;c[i]=[round(u,.01),round(r,.1)];p[v.k]=c;S.p=p;
      if(ed==="outside"&&r<0){const P=M.build(p);if(P.top1){const x=P.top0[0][0]+c[i][0]*(P.top0[89][0]-P.top0[0][0]),lo=lerp(P.top1,x)-lerp(P.top0,x);if(lo>r+.6){c[i][1]=round(lo,.1);held="The pumps and passages are right underneath, so it stops here."}}}}
    go()};
  el.addEventListener("pointerdown",e=>{if(!e.isPrimary||S.view!=="shape")return;const[x,y]=where(e);if(start(x,y)){e.preventDefault();try{el.setPointerCapture(e.pointerId)}catch(_){}drag.id=e.pointerId;el.focus({preventScroll:true,focusVisible:false})}});
  el.addEventListener("pointermove",e=>{if(drag&&drag.id===e.pointerId){const[x,y]=where(e);move(x,y)}});
  const stop=e=>{if(!drag||drag.id!==e.pointerId)return;if(!drag.go&&past.length&&past[past.length-1]===JSON.stringify(S.p))past.pop();drag=null;go()};for(const t of["pointerup","pointercancel"])el.addEventListener(t,stop);
  /* iPhones decide on scrolling at the first touch, so claim the touch here when it lands on a handle or the line */
  el.addEventListener("touchstart",e=>{if(e.touches.length===1){const[x,y]=where(e.touches[0]);if(near(x,y)||onLine(x,y)!=null)e.preventDefault()}},{passive:false});
  el.addEventListener("touchmove",e=>{if(drag)e.preventDefault()},{passive:false});
  el.addEventListener("keydown",e=>{const k={ArrowLeft:[-1,0],ArrowRight:[1,0],ArrowUp:[0,1],ArrowDown:[0,-1]}[e.key];if(!k)return;e.preventDefault();held="";
    if(ed==="jets")change(p=>{const j=jl(p)[selJ];if(k[1])onJet(p,2,j[2]-k[1]);else if(jl(p).length===1||selJ)onJet(p,0,j[0]+2*k[0])});
    else change(p=>{const v=CV[ed],c=pts(p).map(a=>a.slice()),i=selP=Math.max(0,selP);c[i][1]=round(lim(c[i][1]+k[1],v.lo,v.hi),.1);c[i][0]=round(lim(c[i][0]+.01*k[0],(i?c[i-1][0]:0)+.06,(i<c.length-1?c[i+1][0]:1)-.06),.01);p[v.k]=c})});
}
