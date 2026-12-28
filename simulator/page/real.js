/* ---- real flow runs, asked for from here ----
   The button opens a filled-in request on GitHub. Once the owner sends it, a workflow runs the shape and writes the numbers and the picture on that request.
   This page only reads them back, so it holds no password or key. Only the owner's requests and GitHub's own answers count. */
const REPO="cdomotor-g/ring-jet",OWNER="cdomotor-g",API="https://api.github.com/repos/"+REPO,KEYS=["Rin","rt","s","Lm","re","kt","an","xi","gap","ib","ja"],MORE=["th","e"],WORDS={J:"jets",ci:"inside",co:"outside"},USUAL=/*USUAL*/;
const full=p=>{const d=M.dims(p),o={};for(const k of KEYS)o[k]=+(+(k==="re"?d.re:d[k]||0)).toFixed(2);for(const k of KEYS)o[k]=Math.min(Math.max(o[k],NUM[k][0]),NUM[k][1]);for(const k of MORE)if(!(p.J&&p.J.length)&&p[k])o[k]=+(+p[k]).toFixed(2);for(const k in WORDS)if(p[k]&&p[k].length)o[k]=p[k].map(r=>r.map(v=>+(+v).toFixed(2)));o.intake=p.intake||"front";return o};
const lines=p=>{const o=full(p);return[...[...KEYS,...MORE.filter(k=>o[k]!=null)].map(k=>`${k} = ${o[k]}`),...Object.keys(WORDS).filter(k=>o[k]).map(k=>`${WORDS[k]} = ${o[k].map(r=>r.join(":")).join(", ")}`),`intake = ${o.intake}`].join("\n")};
const fine=o=>MORE.every(k=>o[k]==null||ok(k,o[k]))&&Object.keys(WORDS).every(k=>o[k]==null||okList(k,o[k]));
const unlines=t=>{const o={};for(const l of String(t||"").slice(0,4000).split(/\r?\n/)){let m=/^\s*([A-Za-z]{1,3})\s*=\s*(-?\d{1,3}(?:\.\d{1,2})?)\s*$/.exec(l);if(m&&(KEYS.includes(m[1])||MORE.includes(m[1])))o[m[1]]=+m[2];m=/^\s*(jets|inside|outside)\s*=\s*([-\d.:, ]{3,200})$/.exec(l);if(m)for(const k in WORDS)if(WORDS[k]===m[1])o[k]=m[2].split(",").map(r=>r.trim().split(":").map(v=>/^-?\d{1,3}(\.\d{1,2})?$/.test(v)?+v:NaN));m=/^\s*intake\s*=\s*(front|outside|bore)\s*$/.exec(l);if(m)o.intake=m[1]}return KEYS.every(k=>ok(k,o[k]))&&fine(o)&&o.intake?tidy(o):null};
let lastR="",REAL=[],asked=null,rerr="",rbusy=0,DONE={};
try{const o=JSON.parse(localStorage.ringjetReal||"{}");asked=o.asked&&typeof o.asked.k==="string"?o.asked:null;for(const[n,v]of Object.entries(o.done||{})){const c=clean(v);if(c)DONE[+n]=c}}catch(e){}
const keepReal=()=>{const d=Object.entries(DONE).sort((a,b)=>b[0]-a[0]);for(let n=Math.min(d.length,12);n>=0;n-=3)try{localStorage.ringjetReal=JSON.stringify({asked,done:Object.fromEntries(d.slice(0,n))});return}catch(e){}};
/* an answer only counts if it is all plain numbers and a plain picture */
function clean(r){
  if(r&&["shape","mesh","run"].includes(r.error))return{error:r.error};
  if(!r||r.v!==1||!r.p||!Array.isArray(r.r)||r.r.length!==3||!r.r.every(q=>Array.isArray(q)&&q.length===4&&q.every(Number.isFinite)&&Math.abs(q[1])<1e4&&q[2]>0))return null;
  const o={};for(const k of KEYS){if(!ok(k,r.p[k]))return null;o[k]=r.p[k]}if(!fine(r.p))return null;for(const k of[...MORE,...Object.keys(WORDS)])if(r.p[k]!=null)o[k]=r.p[k];o.intake=r.p.intake;
  return{v:1,p:tidy(o),r:r.r.map(q=>q.map(Number)),minutes:Number.isFinite(r.minutes)?r.minutes:0,pic:typeof r.pic==="string"&&/^[A-Za-z0-9+/=]{100,60000}$/.test(r.pic)?r.pic:""};
}
const REQ=p=>{const d=M.dims(p);return`https://github.com/${REPO}/issues/new?title=${encodeURIComponent(`Flow run: ${Math.round(2*d.rt)} mm bore, ${jl(p).length>1?jl(p).length+" jets":+fmt(d.s,1)+" mm slit"}`)}&body=${encodeURIComponent(`Press the green button under this box to start the run. There is nothing to fill in.\n\n${lines(p)}\n`)}`};
const get=async u=>{const r=await fetch(API+u,{headers:{Accept:"application/vnd.github+json"},cache:"no-cache"});if(!r.ok)throw r.status;return r.json()};
async function look(){
  if(rbusy)return;rbusy=1;
  try{
    const L=await get(`/issues?creator=${OWNER}&state=all&per_page=30`);rerr="";
    REAL=L.filter(q=>!q.pull_request&&q.user&&q.user.login===OWNER&&/^Flow run:/.test(q.title)&&Number.isInteger(q.number)).slice(0,12).map(q=>({n:q.number,open:q.state==="open",t:Date.parse(q.created_at),p:unlines(q.body),k:(unlines(q.body)&&lines(unlines(q.body)))||"",c:q.comments}));
    if(asked&&REAL.some(q=>q.k===asked.k&&q.t>asked.t-12e4))asked=null;
    for(const q of REAL)if(!DONE[q.n]&&q.c)for(const m of await get(`/issues/${q.n}/comments?per_page=50`)){const x=m.user&&m.user.login==="github-actions[bot]"&&/<!-- ring-jet-result (\{.*\}) -->/.exec(m.body||"");if(x){try{const c=clean(JSON.parse(x[1]));if(c)DONE[q.n]=c}catch(e){}}}
    keepReal();
  }catch(e){rerr=e===403||e===429?"GitHub only answers so many times an hour. Try again in a few minutes.":"Couldn’t reach GitHub just now, so new results may be missing."}
  rbusy=0;reals();go();
}
const mins=t=>{const m=Math.max(0,Math.round((Date.now()-t)/6e4));return m<1?"just now":m<60?`${m} minute${m>1?"s":""} ago`:m<2880?`${Math.round(m/60)} hour${m>=90?"s":""} ago`:`${Math.round(m/1440)} days ago`};
const about=p=>{const d=M.dims(p);return`${Math.round(2*d.rt)} mm bore, ${jl(p).length>1?"":+fmt(d.s,1)+" mm slit, "}${Math.round(d.Lm)} mm tail${jl(p).length>1?`, ${jl(p).length} jets`:""}${jl(p).some(j=>j[2])?`, aimed ${jl(p).map(j=>`${Math.abs(Math.round(j[2]))}°${j[2]<0?" out":""}`).join(" / ")}`:""}${d.ci||d.co?", drawn curves":""}`};
const realOf=p=>{const k=lines(p),n=Object.keys(DONE).filter(n=>DONE[n].r&&lines(DONE[n].p)===k).sort((a,b)=>b-a)[0];return n?DONE[n]:null};
const real2=(d,U)=>own({p:d.p,r:d.r},U);
function reals(){
  const all=[...REAL,...Object.keys(DONE).filter(n=>!REAL.some(q=>q.n===+n)).map(n=>({n:+n,p:DONE[n].p}))].sort((a,b)=>b.n-a.n),gh=n=>`<a href="https://github.com/${REPO}/issues/${n}" target="_blank" rel="noopener">Open it on GitHub</a>`;
  let h=asked?`<li class="wait"><b>Waiting for you on GitHub</b><p>${esc(about(asked.p))}. Nothing runs until you press the green button there.</p><p class="dim"><small>If GitHub opens with an empty form, hold your finger on the orange button here and pick the option that opens it in a browser tab.</small></p><span class="acts"><a class="btn" href="${esc(REQ(asked.p))}" target="_blank" rel="noopener">Back to GitHub</a><button data-a="drop">Never mind</button></span></li>`:"";
  for(const q of all){const d=DONE[q.n],p=d&&d.p||q.p,old=q.t&&Date.now()-q.t>54e5;
    if(d&&d.r){const f=(U)=>{const v=real2(d,U),e=M.run(d.p,U,S.W,S.basis).T;return`<td>${v==null?"never settled":`<b>${fmt(v)} N</b>`}</td><td>${fmt(e)} N</td>`};
      h+=`<li>${d.pic?`<img alt="Flow picture of this run, standing still" src="data:image/jpeg;base64,${d.pic}">`:""}<b>${esc(about(d.p))}</b><table><tr><th></th><th>Real run</th><th>Sliders say</th></tr><tr><td>Still</td>${f(0)}</tr><tr><td>${fmt(S.U*3.6,1)} km/h</td>${f(S.U)}</tr></table><span class="acts"><button data-a="load" data-n="${q.n}">Put it on the sliders</button></span><small class="dim">Took ${Math.max(1,Math.round(d.minutes))} minutes. ${gh(q.n)}</small></li>`}
    else if(d)h+=`<li class="bad"><b>This run didn’t work</b><p>${p?esc(about(p))+". ":""}${{shape:"The request had no shape in it, or a number was past the end of its slider.",mesh:"This shape couldn’t be drawn cleanly enough to run. Move a slider a little and try again.",run:"The flow run stopped before it finished. Try it once more."}[d.error]}</p><small>${gh(q.n)}</small></li>`;
    else if(q.open&&!old)h+=`<li class="wait"><b>Running on GitHub</b><p>${p?esc(about(p))+". ":""}Asked for ${mins(q.t)}. It usually takes ${USUAL}.</p><progress></progress><small>${gh(q.n)}</small></li>`;
    else h+=`<li class="bad"><b>No answer came back</b><p>${p?esc(about(p))+". ":""}${q.open?"It has been waiting too long, so something stopped it.":"This request was closed without a result."}</p><small>${gh(q.n)}</small></li>`}
  if(h!==lastR)$("real").innerHTML=lastR=h;$("rnone").hidden=!!h;$("rerr").textContent=rerr;const u=REQ(S.p);$("rgo").href=$("rgo2").href=u;
}
for(const id of["rgo","rgo2"])$(id).addEventListener("click",()=>{asked={k:lines(S.p),t:Date.now(),p:full(S.p)};keepReal();setTimeout(reals,300)});
$("real").onclick=e=>{const{a,n}=e.target.dataset;if(a==="drop"){asked=null;keepReal();reals()}if(a==="load"&&DONE[n]){S.p={...DONE[n].p};go();toTop()}};
$("rlook").onclick=async()=>{$("rlook").textContent="Checking";await look();$("rlook").textContent="Check for results"};
const waiting=()=>!!asked||REAL.some(q=>q.open&&!DONE[q.n]&&Date.now()-q.t<54e5);
document.addEventListener("visibilitychange",()=>{if(!document.hidden&&waiting())look()});setInterval(()=>{if(!document.hidden&&waiting())look()},12e4);
