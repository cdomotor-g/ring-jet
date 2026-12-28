/* Best-shape search, shared by best.js (command line) and the page (in a background worker).
   Differential evolution over the settings the flow runs covered. Scores are marked down by two standard errors so it doesn't chase shapes it knows nothing about. */
/* With o.jets it runs once for each number of jets, 1 up to o.jets, and hands back the best of each, so the page can say whether more jets help. */
const SEARCH=(M,o={})=>{
  const W=o.W||350,B=o.basis||"battery",U=o.U??1,most=o.jets||1;let z=o.seed||7,n=0;const rnd=()=>(z=(z*16807)%2147483647)/2147483647;
  const low=(p,u)=>{const a=M.run(p,u,W,B);return a.T-2*a.sT};
  const goal={still:p=>low(p,0),speed:p=>low(p,U),kilo:p=>low(p,0)/M.mass(p),all:p=>low(p,0)/50+low(p,U)/28}[o.goal||"all"];
  const hunt=J=>{
    const L={Rin:[60,96],rt:[60,96],Lm:[0,J>1?150:300],fl:[-3,8],an:[40,110],kt:[2.4,6],gap:[18,34]};if(M.knows())L.ib=[-6,12];
    if(o.keep){L.Rin=[o.keep.Rin,o.keep.Rin];L.rt=[o.keep.rt,o.keep.rt]}
    if(J<2){L.s=[6,24];if(M.knows(13))L.ja=[-12,28];if(most>1){L.th=[-12,45];L.e=[0,150]}}
    else for(let k=0;k<J;k++){L["s"+k]=[3,14/Math.sqrt(J-1)];L["a"+k]=[-12,45];if(k)L["g"+k]=[25,150]}
    const K=Object.keys(L),N=J>1?30:36,G=o.gens||(J>1?70:90),flare=v=>Math.tan(v.fl*Math.PI/180)*v.Lm;
    const shape=v=>{const p={Rin:v.Rin,rt:v.rt,s:v.s||6,Lm:v.Lm,an:v.an,kt:v.kt,gap:v.gap,ib:v.ib||0,ja:v.ja||0};
      if(J<2){p.re=v.rt+1.5+M.lift(p.ja)+v.s+flare(v);if(Math.abs(v.th||0)>1)p.th=v.th;if((v.e||0)>4)p.e=v.e;if(p.th||p.e){p.re=null;p.re=M.dims(p).Rm+flare(v)}return p}
      let e=0;p.J=[];for(let k=0;k<J;k++){if(k)e+=v["g"+k];p.J.push([e,v["s"+k],v["a"+k]])}p.re=null;p.re=M.dims(p).Rm+flare(v);return p};
    const score=v=>{n++;return goal(shape(v))};
    const P=Array.from({length:N},()=>Object.fromEntries(K.map(k=>[k,L[k][0]+rnd()*(L[k][1]-L[k][0])])));for(const k of K)if(/^(th|e|a\d)$/.test(k))P[0][k]=0;const S=P.map(score);      // one of the first shapes always starts plain
    for(let t=0;t<G;t++){
      for(let i=0;i<N;i++){const[a,b]=[P[Math.floor(rnd()*N)],P[Math.floor(rnd()*N)]],c=P[S.indexOf(Math.max(...S))],v={};
        for(const k of K){let x=P[i][k];if(rnd()<.8)x+=.6*(c[k]-x)+.6*(a[k]-b[k]);v[k]=Math.min(L[k][1],Math.max(L[k][0],x))}
        const s=score(v);if(s>S[i]){S[i]=s;P[i]=v}}
      if(o.tick&&t%5===4)o.tick((J-1+(t+1)/G)/most);
    }
    const g=Math.max(...S);return{J,g,p:shape(P[S.indexOf(g)])};
  };
  const by=[];for(let J=1;J<=most;J++)by.push(hunt(J));const r=by.reduce((a,b)=>b.g>a.g?b:a);
  return{p:r.p,n,by};
};
if(typeof module!=="undefined")module.exports=SEARCH;
