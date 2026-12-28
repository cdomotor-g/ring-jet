const FIT=/*FIT*/,PICS=/*PICS*/,PRE=/*PRE*/,R3=/*R3D*/,MOUTHS=/*MOUTHS*/,BLADES=/*BLADES*/;M.setFit(FIT);
const $=i=>document.getElementById(i),B=M.BASE,clone=o=>({...o}),fmt=(v,d=0)=>(Math.abs(v)<.05?0:v).toFixed(d);
const first={...B},esc=s=>String(s).replace(/[&<>"']/g,c=>"&#"+c.charCodeAt(0)+";");
const S={p:{...M.BASE,...PRE[1].p},U:1,W:350,basis:"battery",pm:{m:"fish",b:"new",r:0,mot:71},view:matchMedia("(prefers-reduced-motion:reduce)").matches?"shape":"water"};
/* pump choices -> the two numbers the sums need: watts lost in the passages, and battery-to-water share */
const mouth=q=>MOUTHS.find(m=>m.k===q.m)||MOUTHS[0],blade=q=>BLADES.find(b=>b.k===q.b)||BLADES[0],brun=q=>blade(q).runs[q.r]||blade(q).runs[0];
const share=q=>Math.round(brun(q).eff*q.mot*10)/1000,usePump=q=>M.setPump({ring:mouth(q).loss,eta:share(q),wedge:q.m==="fish"||q.m==="pier"?.15:0});
const withPump=(q,f)=>{usePump(q);const v=f();usePump(S.pm);return v};
/* sliders: key, group, label, min, max, step, unit, get, set. lo/hi = what the flow runs covered */
const keepTail=(p,f)=>{const d=M.dims(p),k=d.want-d.Rm;f();p.re=M.dims({...p,re:null}).Rm+k};     // the outlet moves with the slit, so the tail keeps its opening
const pickJ=p=>{const L=jl(p);return L[Math.min(selJ,L.length-1)]};
const C=[
["Din","g1","Front opening",100,210,2,"mm wide",p=>2*(p.Rin??76),(p,v)=>p.Rin=v/2,/*R_in*/],
["Dt","g1","Bore at the slit",100,200,2,"mm wide",p=>2*(p.rt??76),(p,v)=>{keepTail(p,()=>p.rt=v/2)},/*R_t*/],
["Dout","g1","Outlet",130,280,2,"mm wide",p=>Math.round(2*M.dims(p).re),(p,v)=>p.re=v/2],
["Lm","g1","Tail behind the slit",0,400,10,"mm long",p=>p.Lm??120,(p,v)=>{const d=M.dims(p),held=Math.abs(d.want-d.re)>1,t=Math.tan(d.flare*Math.PI/180);p.Lm=v;if(!held&&d.flare<6)p.re=Math.min(140,d.Rm+(d.Lm>5?t*v:0))}],
["sl","g5","Slope",-8,12,.5,"",p=>+M.dims(p).slope.toFixed(2),(p,v)=>{const rt=p.rt??76;for(let i=0;i<6;i++)p.Rin=Math.min(105,Math.max(50,rt+Math.tan(v*Math.PI/180)*(M.dims(p).xj-55)))}],
["ib","g5","Curve",-10,20,1,"",p=>p.ib||0,(p,v)=>p.ib=v],
["ja","g6","Which way it points",-15,60,1,"",p=>pickJ(p)[2],(p,v)=>onJet(p,2,v)],
["s","g6","Slit width",3,30,.5,"mm",p=>pickJ(p)[1],(p,v)=>onJet(p,1,v)],
["e","g6","How far back",0,300,5,"mm",p=>pickJ(p)[0],(p,v)=>onJet(p,0,selJ?Math.max(v,jl(p)[selJ-1][0]+30):v)],
["an","g2","Nose curve, outside",20,115,5,"mm long",p=>p.an??58,(p,v)=>p.an=v],
["kt","g2","Tail taper, outside",2,6,.2,"× (longer is gentler)",p=>p.kt??3.2,(p,v)=>p.kt=v],
["gap","g3","Inlet opening",18,34,1,"mm",p=>p.gap??20,(p,v)=>p.gap=v],
["xi","g3","How far back",60,200,5,"mm",p=>p.xi||60,(p,v)=>p.xi=v],
["U","g4","Boat speed",0,1.5,.05,"",()=>S.U,(p,v)=>S.U=v],
["W","g4","Power",50,600,10,"W",()=>S.W,(p,v)=>S.W=v]];
const IN=[["front","Front edge"],["outside","Outside wall"],["bore","Inside the tube"]];
for(const c of C)$(c[1]).insertAdjacentHTML("beforeend",`<div class="ctl" id="w_${c[0]}"><label for="${c[0]}"><span>${c[2]}</span><output id="o_${c[0]}"></output></label><input type="range" id="${c[0]}" min="${c[3]}" max="${c[4]}" step="${c[5]}">${c[0]==="sl"?'<p class="hint">This moves the front opening too.</p>':""}${c[0]==="Dout"?'<p class="hint" id="n_Dout" hidden></p>':""}</div>`);
$("intake").innerHTML=IN.map(([k,t])=>`<button data-k="${k}">${t}</button>`).join("");
$("basis").innerHTML=[["battery","Battery power"],["water","Water power"]].map(([k,t])=>`<button data-k="${k}">${t}</button>`).join("");
$("pre").innerHTML=PRE.map((q,i)=>`<button data-i="${i}">${esc(q.t)}</button>`).join("");
for(const k of document.querySelectorAll("[data-key]"))k.innerHTML='<span><i style="background:var(--you)"></i>Your shape</span><span><i style="background:var(--jet)"></i>Plain jet</span><span><i style="background:var(--first)"></i>First design</span>';
const pod=()=>({kind:"pod",rn:bestpod(),k:S.basis==="water"?M.dims(S.p).Rh/60:0});
/* the plain jet is always given its best nozzle for the power and speed on show */
let pc={};function bestpod(){const wide=S.basis==="water"?M.dims(S.p).Rh/60:0,k=[S.U,S.W,S.basis,wide,M.PUMP.eta].join();if(pc.k===k)return pc.v;let b=0,v=38;for(let r=30;r<=50;r+=1){const p={kind:"pod",rn:r,k:wide},t=M.run(p,0,S.W,S.basis).T+M.run(p,S.U,S.W,S.basis).T;if(t>b){b=t;v=r}}pc={k,v};return v}
/*EDIT*/
const vs=(a,b)=>{if(a<=0)return"more drag than push";if(b<=0)return"a plain jet only drags here";const d=(a/b-1)*100;return Math.abs(d)<4?"level with a plain jet":`${Math.abs(d).toFixed(0)}% ${d>0?"more":"less"} than a plain jet`};
function speeds(p,c){return Array.from({length:16},(_,i)=>{const r=M.run(p,i/10,S.W,S.basis,c);return[i/10,r.T,r.sT]})}
function line(id,D,xl,xt,yl,at){
  const el=$(id),W=el.clientWidth||340,H=270,l=34,r=14,t=16,b=36,xs=D[0].d.map(q=>q[0]),x0=xs[0],x1=xs[xs.length-1],ym=Math.max(10,...D.flatMap(s=>s.d.map(q=>q[1])))*1.08,y0=Math.min(0,...D.flatMap(s=>s.d.map(q=>q[1])));
  const X=v=>l+(W-l-r)*(v-x0)/(x1-x0),Y=v=>H-b-(H-t-b)*(v-y0)/(ym-y0),st=ym>160?50:ym>80?20:ym>35?10:5;let h="";
  for(let v=Math.ceil(y0/st)*st;v<ym;v+=st)h+=`<line x1="${l}" x2="${W-r}" y1="${Y(v)}" y2="${Y(v)}" stroke="var(--line)"/><text x="${l-6}" y="${Y(v)+4}" text-anchor="end">${v}</text>`;
  for(const v of xt)h+=`<text x="${X(v)}" y="${H-20}" text-anchor="middle">${v}</text>`;h+=`<text x="${W-r}" y="${H-5}" text-anchor="end">${xl}</text><text x="0" y="11">${yl}</text>`;
  const s0=D[0].d;if(s0[0][2]!=null)h+=`<path d="${s0.map((q,i)=>(i?"L":"M")+X(q[0])+" "+Y(q[1]+2*q[2])).join("")}${s0.slice().reverse().map(q=>"L"+X(q[0])+" "+Y(q[1]-2*q[2])).join("")}Z" fill="var(--you)" opacity=".16"/>`;
  h+=`<line x1="${X(at)}" x2="${X(at)}" y1="${t}" y2="${H-b}" stroke="var(--dim)" stroke-dasharray="3 4"/>`;
  for(const s of D.slice().reverse()){h+=`<path d="${s.d.map((q,i)=>(i?"L":"M")+X(q[0]).toFixed(1)+" "+Y(q[1]).toFixed(1)).join("")}" fill="none" stroke="var(--bg)" stroke-width="6"/><path d="${s.d.map((q,i)=>(i?"L":"M")+X(q[0]).toFixed(1)+" "+Y(q[1]).toFixed(1)).join("")}" fill="none" stroke="var(${s.c})" stroke-width="${s.c==="--you"?3.5:2.2}" stroke-linejoin="round"/>`;for(const q of s.dots||[])h+=`<circle cx="${X(q[0])}" cy="${Y(q[1])}" r="5" fill="var(${s.c})" stroke="var(--bg)" stroke-width="2"/>`}
  el.innerHTML=h;const tip=el.parentNode.querySelector(".tip");
  el.onpointermove=el.onpointerdown=e=>{const bx=el.getBoundingClientRect(),v=x0+(e.clientX-bx.left-l)/(W-l-r)*(x1-x0),i=xs.reduce((a,q,j)=>Math.abs(q-v)<Math.abs(xs[a]-v)?j:a,0);tip.innerHTML=`<b>${xs[i]} ${xl.split(",").pop()}</b><br>`+D.map(s=>`${s.n}: ${fmt(s.d[i][1])} N`).join("<br>");tip.style.display="block";tip.style.top=el.offsetTop+20+"px";tip.style.left=Math.min(Math.max(X(xs[i])-60,0),W-150)+"px"};
  el.onpointerleave=()=>tip.style.display="none";
}
/* limits the flow runs covered */
const LIM=/*LIM*/;
const extra=p=>JSON.stringify([p.th||0,p.e||0,p.J&&p.J.length?p.J:0,p.ci&&p.ci.length?p.ci:0,p.co&&p.co.length?p.co:0]);
const sameAs=(q,p)=>extra(q)===extra(p)&&["Rin","rt","s","Lm","an","kt","gap","ib","ja","intake"].every(k=>(q[k]??B[k]??0)===(p[k]??B[k]??0))&&(p.intake==="front"||q.xi===p.xi)&&Math.abs(M.dims(q).re-M.dims(p).re)<.6;
function warn(p,c){
  const d=M.dims(p),o=[],w=[["Rin",d.Rin,"front opening"],["rt",d.rt,"bore at the slit"],["s",d.s,"slit"],["Lm",d.Lm,"tail length"],["fl",Math.abs(d.re-d.Rm)>1.5?d.flare:0,"outlet"],["an",d.an,"nose"],["kt",d.kt,"taper"],["gap",d.gap,"inlet opening"],["ib",d.ib,"inside curve"],["ja",d.ja,"jet angle"]];
  for(const[k,v,n]of w)if(LIM[k]&&v<LIM[k][0]-.3||LIM[k]&&v>LIM[k][1]+.3)o.push(n);
  if(M.fancy(p)&&!FIT.T2)return"Rough figures: aimed openings, extra jets and drawn curves are still being run. The drawing is exact, the push is a quick sum.";
  if(d.flare>M.HOLD[0]+1){const far=M.holds(d.flare)<.15;return`The outlet opens at ${Math.round(d.flare)}° a side. Water ${far?"lets go of a wall that steep, so this tail adds nothing":"starts to let go of a wall that steep, so the tail loses its effect"}. ${far?"The runs on steep tails agree.":"This is between the steep tails that were run, so allow a few newtons either way."}`}
  if(p.ib&&!M.knows())return"The inside curve hasn’t been run yet. The drawing and the live water show it, but the push figures leave it out.";
  if(p.ja&&!M.knows(13))return"Angled jets haven’t been run yet. The push figures only count the narrower gap the water squeezes through, not how it mixes.";
  if(FIT.runs.some(r=>!r.p.kind&&sameAs(r.p,p)))return""; /* this very shape was run */
  const far=(l,a,b)=>(l||[]).some(q=>q[1]<a||q[1]>b);if(far(p.ci,-11,9))o.push("inside curve");if(far(p.co,-16,31))o.push("outside curve");
  if(o.length)return`Outside what was run (${o.join(", ")}). Treat the numbers as a guess.`;
  const sd=M.run(p,0,S.W,S.basis,c),q=2*sd.sT/Math.max(sd.T,1);
  if(p.intake!=="front")return`Only two shapes have been run with the inlet here, so this is a rough guide.`;
  return q>.13?`Rough figures: no flow run is close to this mix. Push could be off by about ${Math.round(Math.min(q,1)*100)}%.`:"";
}
let busy=0;function draw(){busy=0;usePump(S.pm);
  const p=S.p,c=M.at0(p),P=M.build(p),J=pod(),j=M.at0(J),f=M.at0(first);
  for(const q of C){const v=q[7](p),e=$(q[0]);if(+e.value!==v)e.value=v;$("o_"+q[0]).textContent=q[0]==="U"?`${fmt(v,2)} m/s, ${fmt(v*3.6,1)} km/h`:q[0]==="W"?`${v} W`:q[0]==="sl"?(Math.abs(v)<.25?"level":`${fmt(Math.abs(v),1)}°, ${v>0?"narrows":"widens"} to the slit`):q[0]==="ib"?(v?`${Math.abs(v)} mm, ${v>0?"swells in":"hollowed out"}`:"none"):q[0]==="ja"?(v?`${Math.abs(Math.round(v))}° ${v>0?"inward":"outward"}`:"straight back"):q[0]==="kt"?fmt(v,1)+" "+q[6]:(q[0]==="s"?+fmt(v,1):Math.round(v))+" "+q[6];if(q[0]==="e")$("o_e").textContent=v?Math.round(v)+" mm":"right behind the pumps"}
  $("s").min=p.J&&p.J.length?3:6;{const n=jl(p).length;selJ=Math.min(selJ,n-1);$("jpick").innerHTML=Array.from({length:n},(_,i)=>`<button data-j="${i}" aria-pressed="${i===selJ}">Jet ${i+1}</button>`).join("");$("jpick").hidden=n<2;$("jadd").disabled=n>3;$("jcut").disabled=n<2;const on=M.dims(p).Lm<1;$("jend").textContent=on?"End jet: on":"End jet: off";$("jend").setAttribute("aria-pressed",on)}
  {const d=M.dims(p),w=$("n_Dout"),x=Math.abs(d.want-d.re)>1;w.hidden=!x;if(x)w.textContent=d.Lm<1?"Held at the slit’s width: with no tail there is nothing to widen. Add some tail to open it.":`Held at ${Math.round(2*d.re)} mm: the tail is too short to go to ${Math.round(2*d.want)}. Add tail to open it further.`}
  $("w_xi").hidden=p.intake!=="outside";
  for(const b of $("intake").children)b.setAttribute("aria-pressed",b.dataset.k===p.intake);for(const b of $("basis").children)b.setAttribute("aria-pressed",b.dataset.k===S.basis);
  const same=q=>sameAs(q,p);for(const b of $("pre").children)b.setAttribute("aria-pressed",same(PRE[b.dataset.i].p));
  $("bnote").textContent=S.basis==="battery"?`What the battery supplies to six small pumps. ${fmt(M.PUMP.eta*100)}% of it reaches the water.`:"As if the pumps lost nothing. The plain jet is scaled up to the same outside width as your ring.";
  show(P,p,c);pumps(p,c);
  const a=M.run(p,0,S.W,S.basis,c),a1=M.run(p,S.U,S.W,S.basis,c),b=M.run(J,0,S.W,S.basis,j),b1=M.run(J,S.U,S.W,S.basis,j),m=M.mass(p),mj=M.mass(J);
  const gu=M.fancy(S.p)&&warn(S.p,M.at0(S.p))?"~":"";$("n1").textContent=gu+fmt(a.T)+" N";$("c1").textContent=vs(a.T,b.T);$("l2").textContent=`Push at ${fmt(S.U*3.6,1)} km/h`;$("n2").textContent=gu+fmt(a1.T)+" N";$("c2").textContent=vs(a1.T,b1.T);$("n3").textContent=gu+fmt(a.T/m,1)+" N";$("c3").textContent=vs(a.T/m,b.T/mj);
  const rr=realOf(p),rv=rr&&[real2(rr,0),real2(rr,S.U)],w=rv&&rv[0]!=null&&rv[1]!=null?`This shape has its own real run: ${fmt(rv[0])} N standing still, ${fmt(rv[1])} N at ${fmt(S.U*3.6,1)} km/h. The big figures are the sliders’ guess.`:warn(p,c);$("flag").hidden=!w;$("flagt").textContent=w;
  if(drag)return;       // while a finger is down only the drawing and the big figures follow it
  const you=speeds(p,c),jet=speeds(J,j),fd=speeds(first,f);$("h1c").textContent=`Push as the boat speeds up, on ${S.W} W`;
  line("spd",[{n:"Your shape",c:"--you",d:you},{n:"Plain jet",c:"--jet",d:jet},{n:"First design",c:"--first",d:fd}],"boat speed, m/s",[0,.5,1,1.5],"newtons",S.U);
  const wt=S.basis==="water",ws=Array.from({length:12},(_,i)=>50+i*(wt?25:50)),pw=(q,k)=>ws.map(v=>[v,M.run(q,S.U,v,S.basis,k).T]);$("pwn").textContent=`At ${fmt(S.U*3.6,1)} km/h. A dashed line marks your power setting.`;
  line("pow",[{n:"Your shape",c:"--you",d:pw(p,c)},{n:"Plain jet",c:"--jet",d:pw(J,j)},{n:"First design",c:"--first",d:pw(first,f)}],(wt?"water":"battery")+" power, W",wt?[50,100,150,200,250,300]:[100,200,300,400,500,600],"newtons",S.W);
  const K=[["Your shape","--you",a.T/m,m],["Plain jet","--jet",b.T/mj,mj],["First design","--first",M.run(first,0,S.W,S.basis,f).T/M.mass(first),M.mass(first)]],mx=Math.max(...K.map(q=>q[2]));
  $("kg").innerHTML=K.map(q=>`<div class="r"><span>${q[0]}<br><small class="dim">${fmt(q[3],1)} kg</small></span><span class="t"><i style="width:${Math.max(1,q[2]/mx*100)}%;background:var(${q[1]})"></i></span><span class="v">${fmt(q[2],1)} N/kg</span></div>`).join("");
  compare(p,c,J,j);reals();
  if($("runs").open)table();
  try{localStorage.ringjet=JSON.stringify(S)}catch(e){}
}
const go=()=>{if(!busy)busy=requestAnimationFrame(draw)};
/* table: runs scaled to the power on show, straight from each run's own numbers */
function own(r,U){const f0=r.r.filter(q=>q[3]);if(f0.length<2)return null;const need=(Q,u)=>{const f=Q/M.Q0,g=at(f0,u);return S.basis==="water"?g[1]*f**3:(g[1]+M.lossOf(r.p))*f**3/M.PUMP.eta};let a=.004,b=.06;for(let i=0;i<34;i++){const m=(a+b)/2;need(m,U*M.Q0/m)<S.W?a=m:b=m}const f=a/M.Q0;return at(f0,U/f)[0]*f*f}
function at(d,u){let i=1;while(i<d.length-1&&d[i][0]<u)i++;const t=(u-d[i-1][0])/(d[i][0]-d[i-1][0]);return[1,2].map(k=>d[i-1][k]+(d[i][k]-d[i-1][k])*t)}
const NAME=/*NAMES*/;
function table(){const L=FIT.runs.map(r=>({r,a:own(r,0),b:own(r,S.U)})).sort((x,y)=>(y.a??-99)-(x.a??-99));
  $("tab").innerHTML=`<tr><th>Shape</th><th>Still</th><th>${fmt(S.U*3.6,1)} km/h</th><th>N per kg</th></tr>`+L.map(q=>`<tr><td>${q.r.p.kind?esc(NAME[q.r.n]||q.r.n):`<button data-n="${esc(q.r.n)}">${esc(NAME[q.r.n]||q.r.n)}</button>`}</td>`+(q.a==null?'<td colspan="3">wobbly</td>':`<td>${fmt(q.a)}</td><td>${fmt(q.b)}</td><td>${q.r.p.kind&&q.r.p.kind!=="pod"?"–":fmt(q.a/q.r.m,1)}</td>`)+"</tr>").join("")}
$("runs").ontoggle=table;
$("tab").onclick=e=>{const n=e.target.dataset.n;if(n){S.p={...B,...FIT.runs.find(r=>r.n===n).p};go();toTop()}};
const toTop=()=>scrollTo({top:0,behavior:matchMedia("(prefers-reduced-motion:reduce)").matches?"auto":"smooth"});
for(const q of C){$(q[0]).onpointerdown=keepPast;$(q[0]).oninput=e=>{held="";S.p=clone(S.p);if(S.p.re==null)S.p.re=M.dims(S.p).re;q[8](S.p,+e.target.value);if(!M.fancy(S.p))S.p.re=Math.max(S.p.re,(S.p.rt??76)-4);go()}}
$("intake").onclick=e=>{const k=e.target.dataset.k;if(k){S.p={...S.p,intake:k,xi:k==="outside"?Math.max(70,S.p.xi||70,(S.p.an??58)+2):k==="bore"?60:0};if(k==="outside"&&S.p.an>S.p.xi-2)S.p.an=S.p.xi-2;go()}};
$("basis").onclick=e=>{const k=e.target.dataset.k;if(k){S.basis=k;S.W=k==="water"?130:350;go()}};
$("pre").onclick=e=>{const i=e.target.dataset.i;if(i){S.p={...B,...PRE[i].p};go()}};
$("copy").onclick=()=>{const d=M.dims(S.p),t=`Ring-jet: front ${2*d.Rin} mm, bore at slit ${2*d.rt} mm, outlet ${Math.round(2*d.re)} mm, tail ${d.Lm} mm, slit ${d.s} mm, nose ${d.an} mm, taper ${d.kt}, inside curve ${d.ib} mm, jets ${jl(S.p).map(j=>`${+fmt(j[1],1)} mm at ${Math.round(j[2])}°, ${Math.round(j[0])} mm back`).join(" / ")}${S.p.ci?", drawn inside curve":""}${S.p.co?", drawn outside curve":""}, inlet ${d.intake} ${d.xi||""} gap ${d.gap} mm, ${S.W} W ${S.basis}\n${link()}`;navigator.clipboard.writeText(t).then(()=>$("copied").textContent="Copied, with a link that opens it",()=>$("copied").textContent=t)};
/* a shape in the address, so it can go from phone to computer. Anything odd in it is dropped */
const NUM={Rin:[50,105],rt:[50,100],s:[6,30],Lm:[0,400],re:[50,150],kt:[2,6],an:[20,198],xi:[0,200],gap:[18,34],ib:[-10,20],ja:[-15,30],th:[-15,60],e:[0,500],U:[0,1.5],W:[50,600],mot:[50,90],r:[0,1]},ok=(k,v)=>typeof v==="number"&&v>=NUM[k][0]-.01&&v<=NUM[k][1]+.01;
/* lists: several jets [mm back, slit, angle] and drawn curves [how far along, mm] */
const LISTS={J:[[0,500],[3,30],[-15,60]],ci:[[.03,.97],[-25,15]],co:[[.03,.97],[-20,40]]},okList=(k,a)=>Array.isArray(a)&&a.length>=(k==="J"?2:1)&&a.length<=(k==="J"?4:6)&&a.every(r=>Array.isArray(r)&&r.length===LISTS[k].length&&r.every((v,i)=>Number.isFinite(v)&&v>=LISTS[k][i][0]-.001&&v<=LISTS[k][i][1]+.001));
const tidy=o=>{const p={...B};for(const k of["Rin","rt","s","Lm","re","kt","an","xi","gap","ib","ja","th","e"])if(ok(k,o[k]))p[k]=o[k];for(const k in LISTS)if(okList(k,o[k]))p[k]=o[k].map(r=>r.slice());if(IN.some(q=>q[0]===o.intake))p.intake=o.intake;return p};
const tidyPump=o=>{const q={m:"fish",b:"new",r:0,mot:71};if(o){if(MOUTHS.some(m=>m.k===o.m))q.m=o.m;if(BLADES.some(b=>b.k===o.b))q.b=o.b;if(o.r===1&&blade(q).runs[1])q.r=1;if(ok("mot",o.mot))q.mot=o.mot}return q};
const link=()=>{const p={};for(const k of["Rin","rt","s","Lm","re","kt","an","xi","gap","ib","ja","th","e","intake"])if(S.p[k]!=null)p[k]=typeof S.p[k]==="number"?+S.p[k].toFixed(1):S.p[k];for(const k in LISTS)if(S.p[k]&&S.p[k].length)p[k]=S.p[k];return location.href.split("#")[0]+"#"+encodeURIComponent(JSON.stringify({p,pm:S.pm,U:S.U,W:S.W,basis:S.basis}))};
const take=o=>{if(!o||typeof o!=="object"||!o.p||o.p.kind)return;S.p=tidy(o.p);S.pm=tidyPump(o.pm);if(ok("U",o.U))S.U=o.U;if(ok("W",o.W))S.W=o.W;if(o.basis==="water"||o.basis==="battery")S.basis=o.basis;if(VIEWS.some(v=>v[0]===o.view))S.view=o.view};

/* ---- pumps: mouth, blades, speed, motor ---- */
{const mx=Math.max(...MOUTHS.map(m=>m.loss));$("mouths").innerHTML=MOUTHS.map(m=>`<button data-k="${m.k}"><span>${esc(m.t)}</span><span class="t"><i style="width:${m.loss/mx*100}%"></i></span><b>${m.loss} W</b></button>`).join("")}
$("blades").innerHTML=BLADES.map(b=>`<button data-k="${b.k}">${esc(b.t)}</button>`).join("");
/* motor speed these blades need for the pressure this shape asks for: pump laws between the blade runs (same flow in every run) */
function speedNeeded(b,W,Q){
  const R=[...(b.low?[b.low]:[]),...b.runs];if(R.length<2)return null;const q0=M.Q0/6,q=Q/6,dp=W/Q,P=R.map(r=>[q0/r.rpm,r.dp/r.rpm**2]).sort((x,y)=>x[0]-y[0]);
  const head=n=>{const f=q/n;let i=1;while(i<P.length-1&&P[i][0]<f)i++;const[a,c]=[P[i-1],P[i]];return n*n*(a[1]+(c[1]-a[1])*(f-a[0])/(c[0]-a[0]))};
  let a=q/P[P.length-1][0]*.7,c=2e4;for(let i=0;i<40;i++){const m=(a+c)/2;head(m)<dp?a=m:c=m}
  const f=q/a;return{n:a,in:f>P[0][0]*.95&&f<q0/b.runs[0].rpm*1.05};
}
function pumps(p,c){
  const q=S.pm,b=blade(q),wt=S.basis==="water";$("gp").classList.toggle("off",wt);$("poff").hidden=!wt;
  for(const e of $("mouths").children)e.setAttribute("aria-pressed",e.dataset.k===q.m);for(const e of $("blades").children)e.setAttribute("aria-pressed",e.dataset.k===q.b);$("mnote").textContent=mouth(q).c;
  $("rpm").innerHTML=b.runs.map((r,i)=>`<button data-r="${i}" aria-pressed="${i===(b.runs[q.r]?q.r:0)}">${r.rpm.toLocaleString("en-AU")} rpm, ${fmt(r.eff*100)}%</button>`).join("");
  $("mot").value=q.mot;$("o_mot").textContent=q.mot+"%"+(q.mot===71?" (assumed)":"");
  const Q=M.run(p,0,S.W,"battery",c).Q,n=speedNeeded(b,S.W*M.PUMP.eta,Q),r=brun(q);let t="The % is how much of the motor’s work the blades pass to the water. ";
  if(!n)t+="Only one speed was run with these blades.";else{const k=Math.round(n.n/50)*50,off=k/r.rpm-1;t+=`This shape needs about ${k.toLocaleString("en-AU")} rpm on ${S.W} W`+(n.in?"":", outside the speeds that were run")+"."+(Math.abs(off)>.07?` The other figures assume the ${r.rpm.toLocaleString("en-AU")} rpm run, so read them as a guide.`:"")}
  if(b.low)t+=" At 5,000 rpm these blades made no pressure at all.";$("rnote").textContent=t;
}
const setPm=o=>{S.pm=tidyPump({...S.pm,...o});go()};
$("mouths").onclick=e=>{const k=e.target.closest("button")?.dataset.k;if(k)setPm({m:k})};$("blades").onclick=e=>{const k=e.target.dataset.k;if(k)setPm({b:k,r:0})};
$("rpm").onclick=e=>{const k=e.target.dataset.r;if(k)setPm({r:+k})};$("mot").oninput=e=>setPm({mot:+e.target.value});

/* ---- the picture at the top: outline, live water or 3D ---- */
let v3=null,m3="cut";let wt=null,who="you",wmsg=null;const VIEWS=[["water","Live water","vw",(on,P,p,c)=>{if(!on){if(wt)wt.stop();return}
  const k=p2=>p2.k||1,J=pod(),me=who==="you",q=me?p:J,Q=M.run(q,S.U,S.W,S.basis,me?c:undefined).Q/k(q)**2;wt=wt||WATER($("wat"),m=>{wmsg=m;wnote()});wt.show(me?P:M.make({...J,k:0}),{Q:Q*1e9,U:S.U*1e3});for(const b of $("mw").children)b.setAttribute("aria-pressed",b.dataset.k===who);wnote()}],["shape","Draw it","ved"],["3d","3D","v3",(on,P)=>{if(!on)return;v3=v3||V3D($("gl"));v3.show(P,m3);$("vnote").textContent="Drag to spin"+($("pool").classList.contains("big")?", pinch to zoom":"")+". Grilles, mount and pump mouths aren’t drawn.";for(const b of $("m3").children)b.setAttribute("aria-pressed",b.dataset.k===m3)}]];
const wnote=()=>{if(S.view==="water")$("vnote").textContent=wmsg||"Rough live picture in slow motion. The push figures don’t use it. Orange is pumped water, white is dragged along. Tap to drop ink."};
$("mw").innerHTML=[["you","Your shape"],["jet","Plain jet"]].map(([k,t])=>`<button data-k="${k}">${t}</button>`).join("");$("mw").onclick=e=>{const k=e.target.dataset.k;if(k){who=k;go()}};
$("m3").innerHTML=[["cut","Cut open"],["whole","Whole"],["glass","See-through"]].map(([k,t])=>`<button data-k="${k}">${t}</button>`).join("");$("m3").onclick=e=>{const k=e.target.dataset.k;if(k){m3=k;go()}};
$("view").innerHTML=VIEWS.map(([k,t])=>`<button data-k="${k}">${t}</button>`).join("");$("view").hidden=VIEWS.length<2;
function show(P,p,c){
  for(const b of $("view").children)b.setAttribute("aria-pressed",b.dataset.k===S.view);
  for(const[k,,id]of VIEWS)$(id).toggleAttribute("hidden",k!==S.view);
  if(S.view==="shape")picture(P,p);
  for(const v of VIEWS)if(v[3])v[3](S.view===v[0],P,p,c);
}
$("view").onclick=e=>{const k=e.target.dataset.k;if(k){S.view=k;go()}};
const big=on=>{$("pool").classList.toggle("big",on);document.documentElement.classList.toggle("lock",on);$("big").textContent=on?"Close":"Bigger";$("big").setAttribute("aria-pressed",on);go()};
$("big").onclick=()=>big(!$("pool").classList.contains("big"));addEventListener("keydown",e=>{if(e.key==="Escape"&&$("pool").classList.contains("big"))big(false)});
new ResizeObserver(()=>document.documentElement.style.setProperty("--ph",$("pool").offsetHeight+"px")).observe($("pool"));

/* ---- best-shape finder, in a background worker so the page never freezes ---- */
const GOALS=[["still","Standing still"],["speed","Moving"],["all","A bit of both"],["kilo","For its weight"]];let goal="all",W0=null,before=null;
const goals=()=>{for(const b of $("goal").children)b.setAttribute("aria-pressed",b.dataset.k===goal)};
$("goal").innerHTML=GOALS.map(([k,t])=>`<button data-k="${k}">${t}</button>`).join("");goals();$("goal").onclick=e=>{const k=e.target.dataset.k;if(k){goal=k;goals()}};
const snap=(p,q)=>{const r=(v,s)=>Math.round(v/s)*s,o={...B,Rin:r(p.Rin,1),rt:r(p.rt,1),s:r(p.s,.5),Lm:r(p.Lm,5),an:r(p.an,5),kt:+r(p.kt,.2).toFixed(1),gap:r(p.gap,1),ib:r(p.ib||0,1),ja:r(p.ja||0,1)};o.re=r(p.re-(p.rt+p.s+M.lift(p.ja))+(o.rt+o.s+M.lift(o.ja)),.5);if(M.fancy(p)){const m=q=>M.dims({...q,re:null}).Rm,w=p.re-m(p);if(p.J)o.J=p.J.map(j=>[r(j[0],5),r(j[1],.5),r(j[2],1)]);if(p.th)o.th=r(p.th,1);if(p.e)o.e=r(p.e,5);o.re=r(m(o)+w,.5)}if(q){o.Rin=q.Rin;o.rt=q.rt}return o};
$("find").onclick=()=>{
  if(W0){W0.terminate();W0=null;done("Stopped.");return}
  const keep=$("keep").checked?{Rin:S.p.Rin??76,rt:S.p.rt??76}:null,U=S.U||1,g=goal,jets=$("many").checked?4:1,src=$("model").textContent+";"+$("search").textContent+`;onmessage=e=>{const o=e.data;M.setFit(o.fit);M.setPump(o.pump);const r=SEARCH(M,{...o,tick:t=>postMessage({t})});postMessage(r)}`;
  try{W0=new Worker(URL.createObjectURL(new Blob([src],{type:"text/javascript"})))}catch(e){done("This browser won’t run the search.");return}
  $("find").textContent="Stop";$("prog").hidden=false;$("prog").value=0;$("fres").textContent="Trying shapes…";
  W0.onerror=()=>{W0=null;done("The search stopped with an error. Try again.")};
  W0.onmessage=e=>{const m=e.data;if(m.t){$("prog").value=m.t;return}W0.terminate();W0=null;before=S.p;S.p=snap(m.p,keep);selJ=0;const val=p=>{const T=M.run(p,g==="speed"?U:0,S.W,S.basis).T;return g==="kilo"?T/M.mass(p):T},V=m.by.map(b=>val(b.p)),top=Math.max(...V),won=jl(S.p).length,vsn=n=>n===1?"One jet":["","","Two","Three","Four"][n]+" jets";
    const J=pod(),u=g==="speed"?U:0,a=M.run(S.p,u,S.W,S.basis),b=M.run(J,u,S.W,S.basis),k=g==="kilo",jetline=m.by.length<2?"":`<div class="byj">${m.by.map((q,i)=>`<span>${vsn(q.J)}</span><i style="width:${Math.max(2,V[i]/top*100)}%"${q.J===won?' class="on"':""}></i><b>${fmt(V[i],k?1:0)} N</b>`).join("")}</div>${won===1?V[0]<top*.99?"One jet wins. More jets read a touch higher here, but by less than the figures can tell apart.":"More jets don’t help: the best shape has one.":`${vsn(won)} came out ahead.`} `,x=k?a.T/M.mass(S.p):a.T,y=k?b.T/M.mass(J):b.T;
    done(`<b>${k?fmt(x,1)+" N per kilo":fmt(x)+" N"} ${g==="speed"?`at ${fmt(U*3.6,1)} km/h`:"standing still"}</b>, ${vs(x,y)}. Best of ${m.n.toLocaleString("en-AU")} shapes, and now on the sliders. It’s an estimate between the flow runs, give or take ${fmt(Math.max(1,2*a.sT/a.T*100))}%.${jetline}<span class="acts"><button data-a="save">Save it</button><button data-a="back">Put mine back</button></span>`);go()};
  W0.postMessage({fit:{T:FIT.T,P:FIT.P,pod:FIT.pod,steep:FIT.steep,T2:FIT.T2,P2:FIT.P2},pump:{...M.PUMP},W:S.W,basis:S.basis,U,goal:g,keep,jets});
};
function done(h){$("find").textContent="Find it";$("prog").hidden=true;$("fres").innerHTML=h}
$("fres").onclick=e=>{const a=e.target.dataset.a;if(a==="save"){save(GOALS.find(q=>q[0]===goal)[1]+", found")}if(a==="back"&&before){S.p=before;$("fres").textContent="Your shape is back.";go()}};

$("jpick").onclick=e=>{const j=e.target.dataset.j;if(j){selJ=+j;go()}};$("jadd").onclick=()=>change(addJet);$("jcut").onclick=()=>change(cutJet);$("jend").onclick=()=>change(endJet);

/* ---- saved shapes: kept in this browser only ---- */
let SAVED=[],gone=null,met="still";try{SAVED=(JSON.parse(localStorage.ringjetSaved||"[]")||[]).filter(q=>q&&q.p).slice(0,30).map(q=>({n:String(q.n).slice(0,40),p:tidy(q.p),pm:tidyPump(q.pm)}))}catch(e){}
const keepAll=()=>{try{localStorage.ringjetSaved=JSON.stringify(SAVED)}catch(e){$("smsg").textContent="This browser won’t keep saved shapes after you close the page."}};
const same2=(a,b)=>JSON.stringify([tidy(a.p),a.pm])===JSON.stringify([tidy(b.p),b.pm]);
function save(n){const q={n:n||"Shape "+(SAVED.length+1),p:{...S.p},pm:{...S.pm}},h=SAVED.find(s=>same2(s,q));if(h){$("smsg").textContent=`Already saved as “${h.n}”.`}else if(SAVED.length>=30){$("smsg").textContent="That’s 30 shapes, the most it keeps. Remove one first."}else{SAVED.push(q);$("smsg").textContent=`Saved as “${q.n}”. Tap its name below to change it.`;keepAll()}list();go()}
$("save").onclick=()=>save();$("save2").onclick=()=>{save();$("copied").textContent=$("smsg").textContent};
function mini(p){const P=M.build(p),k=Math.min(68/(P.xe+4),21/P.Rx),d=g=>flat(P).map(q=>q.map((v,i)=>(i?"L":"M")+(1+v[0]*k).toFixed(1)+" "+(23-g*v[1]*k).toFixed(1)).join("")+"Z").join("");return`<svg viewBox="0 0 72 46" width="72" height="46" aria-hidden="true"><path d="${d(1)}${d(-1)}" fill="currentColor"/>${[1,-1].map(g=>`<rect x="${1+P.xb1*k}" y="${23-(g>0?P.Rop:-P.Ri)*k}" width="${80*k}" height="${(P.Rop-P.Ri)*k}" fill="var(--you)"/>`).join("")}</svg>`}
function list(){$("saved").innerHTML=SAVED.map((q,i)=>{const d=M.dims(q.p);return`<li>${mini(q.p)}<div><input aria-label="Name of this shape" maxlength="40" value="${esc(q.n)}" data-i="${i}"><small class="dim">${Math.round(2*d.rt)} mm bore, ${jl(q.p).length>1?jl(q.p).length+" jets":+fmt(d.s,1)+" mm slit"}, ${esc(mouth(q.pm).t.toLowerCase())} mouths</small><span class="acts"><button data-a="load" data-i="${i}">Load</button><button data-a="del" data-i="${i}">Remove</button></span></div></li>`}).join("");$("none").hidden=SAVED.length>0}
$("saved").oninput=e=>{const i=e.target.dataset.i;if(SAVED[i]){SAVED[i].n=e.target.value||"Shape";keepAll();go()}};
$("saved").onclick=e=>{const{a,i}=e.target.dataset;if(a==="load"){S.p={...SAVED[i].p};S.pm={...SAVED[i].pm};go();toTop()}if(a==="del"){gone=[i,SAVED.splice(i,1)[0]];keepAll();list();$("smsg").innerHTML=`Removed “${esc(gone[1].n)}”. <button data-a="undo">Undo</button>`;go()}};
$("smsg").onclick=e=>{if(e.target.dataset.a==="undo"&&gone){SAVED.splice(gone[0],0,gone[1]);gone=null;keepAll();list();$("smsg").textContent="It’s back.";go()}};
const METS=[["still","Standing still"],["speed","Moving"],["kilo","Per kilo"]];$("met").innerHTML=METS.map(([k,t])=>`<button data-k="${k}">${t}</button>`).join("");$("met").onclick=e=>{const k=e.target.dataset.k;if(k){met=k;go()}};
function compare(p,c,J,j){
  for(const b of $("met").children)b.setAttribute("aria-pressed",b.dataset.k===met);
  const val=(p,c)=>{const r=M.run(p,met==="speed"?S.U:0,S.W,S.basis,c);return met==="kilo"?r.T/M.mass(p):r.T},now={p,pm:S.pm},R=[["Plain jet",val(J,j),"--jet"],["On the sliders",val(p,c),"--you"],["First design",val(first),"--first"],...SAVED.filter(q=>!same2(q,now)).map(q=>[q.n,withPump(q.pm,()=>val(q.p)),"--dim"])].sort((a,b)=>b[1]-a[1]),mx=Math.max(1,...R.map(q=>q[1]));
  $("cmpn").textContent=`On ${S.W} W, ${met==="speed"?`at ${fmt(S.U*3.6,1)} km/h`:"standing still"}. Saved shapes keep their own pump choices. The plain jet uses the blades and motors picked above.`;
  $("cmp").innerHTML=R.map(q=>`<div class="r"><span>${esc(q[0])}</span><span class="t"><i style="width:${Math.max(1,q[1]/mx*100)}%;background:var(${q[2]})"></i></span><span class="v">${fmt(q[1],met==="kilo"?1:0)} ${met==="kilo"?"N/kg":"N"}</span></div>`).join("");
}
list();
/* a printable look-alike of the shape on show: the cross-section spun round, as a binary STL */
$("stl").onclick=()=>{
  const LP=flat(M.build(S.p)).map(l=>l.filter((v,i,a)=>{const u=a[(i+a.length-1)%a.length];return Math.hypot(v[0]-u[0],v[1]-u[1])>.02})),N=96,n=LP.reduce((t,l)=>t+l.length,0),b=new DataView(new ArrayBuffer(84+n*N*100));let o=84,A=0;
  const at=(v,t)=>[v[0],v[1]*Math.cos(t),v[1]*Math.sin(t)],tri=(a,c,d)=>{if(A<0)[c,d]=[d,c];const x=c.map((v,i)=>v-a[i]),y=d.map((v,i)=>v-a[i]),m=[x[1]*y[2]-x[2]*y[1],x[2]*y[0]-x[0]*y[2],x[0]*y[1]-x[1]*y[0]],l=Math.hypot(...m)||1;for(const v of[...m.map(k=>k/l),...a,...c,...d]){b.setFloat32(o,v,true);o+=4}o+=2};
  for(const q of LP){const n=q.length;A=0;for(let i=0;i<n;i++){const u=q[i],v=q[(i+1)%n];A+=u[0]*v[1]-v[0]*u[1]}
    for(let i=0;i<n;i++)for(let k=0;k<N;k++){const t=k/N*2*Math.PI,s=(k+1)%N/N*2*Math.PI,u=q[i],v=q[(i+1)%n];tri(at(u,t),at(v,t),at(v,s));tri(at(u,t),at(v,s),at(u,s))}}
  b.setUint32(80,n*N*2,true);const a=document.createElement("a");a.href=URL.createObjectURL(new Blob([b.buffer],{type:"model/stl"}));a.download="my-ring-jet-shape.stl";a.click();setTimeout(()=>URL.revokeObjectURL(a.href),6e4);
};

/* ---- pictures: strip, and one at a time when tapped ---- */
let pi=0;const pic=i=>{pi=(i+PICS.length)%PICS.length;const q=PICS[pi];$("pimg").src=q.src;$("pimg").alt=q.t;$("pcap").innerHTML=`<b>${esc(q.t)}</b><br>${esc(q.c)}<br><small>${pi+1} of ${PICS.length}</small>`};
$("flow").onclick=e=>{const b=e.target.closest("button");if(b){pic(+b.dataset.i);$("pdlg").showModal()}};$("pprev").onclick=()=>pic(pi-1);$("pnext").onclick=()=>pic(pi+1);$("pclose").onclick=()=>$("pdlg").close();
$("pdlg").onkeydown=e=>{if(e.key==="ArrowLeft")pic(pi-1);if(e.key==="ArrowRight")pic(pi+1)};
$("flow").innerHTML=PICS.map((q,i)=>`<figure><button data-i="${i}" aria-label="Open ${esc(q.t)}"><img alt="${esc(q.t)}" src="${q.src}"></button><figcaption><b>${esc(q.t)}</b><br>${esc(q.c)}</figcaption></figure>`).join("");
{const mx=Math.max(...R3.map(q=>q.v));let h="",g="";for(const q of R3){if(q.g!==g){g=q.g;h+=`<h3 style="margin-top:14px">${esc(g)}</h3>`}h+=`<div class="r"><span>${esc(q.n)}</span><span class="t"><i style="width:${q.v/mx*100}%;background:var(${q.c})"></i></span><span class="v">${fmt(q.v)} N</span></div>`}$("r3").innerHTML=h;$("d3").hidden=!R3.length}
try{take(JSON.parse(localStorage.ringjet||"null"))}catch(e){}
const fromLink=()=>{if(location.hash.length>9){try{take(JSON.parse(decodeURIComponent(location.hash.slice(1))));history.replaceState(null,"",location.pathname+location.search)}catch(e){}go()}};fromLink();addEventListener("hashchange",fromLink);
/*REAL*/
reals();look();
const ro=new ResizeObserver(go);ro.observe($("spd"));go();
