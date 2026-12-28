/* Best-shape search, shared by best.js (command line) and the page (in a background worker).
   Differential evolution over the settings the flow runs covered. Scores are marked down by two standard errors so it doesn't chase shapes it knows nothing about. */
const SEARCH=(M,o={})=>{
  const W=o.W||350,B=o.basis||"battery",U=o.U??1,L={Rin:[60,96],rt:[60,96],s:[6,24],Lm:[0,300],fl:[-3,8],an:[40,110],kt:[2.4,6],gap:[18,34]};if(M.knows())L.ib=[-6,12];if(M.knows(13))L.ja=[-12,28];
  if(o.keep){L.Rin=[o.keep.Rin,o.keep.Rin];L.rt=[o.keep.rt,o.keep.rt]}
  const K=Object.keys(L),N=36,G=o.gens||90;let z=o.seed||7,n=0;const rnd=()=>(z=(z*16807)%2147483647)/2147483647;
  const shape=v=>{const p={Rin:v.Rin,rt:v.rt,s:v.s,Lm:v.Lm,an:v.an,kt:v.kt,gap:v.gap,ib:v.ib||0,ja:v.ja||0};p.re=v.rt+1.5+M.lift(p.ja)+v.s+Math.tan(v.fl*Math.PI/180)*v.Lm;return p};
  const low=(p,u)=>{const a=M.run(p,u,W,B);return a.T-2*a.sT};
  const goal={still:p=>low(p,0),speed:p=>low(p,U),kilo:p=>low(p,0)/M.mass(p),all:p=>low(p,0)/50+low(p,U)/28}[o.goal||"all"];
  const score=v=>{n++;return goal(shape(v))};
  const P=Array.from({length:N},()=>Object.fromEntries(K.map(k=>[k,L[k][0]+rnd()*(L[k][1]-L[k][0])]))),S=P.map(score);
  for(let t=0;t<G;t++){
    for(let i=0;i<N;i++){const[a,b]=[P[Math.floor(rnd()*N)],P[Math.floor(rnd()*N)]],c=P[S.indexOf(Math.max(...S))],v={};
      for(const k of K){let x=P[i][k];if(rnd()<.8)x+=.6*(c[k]-x)+.6*(a[k]-b[k]);v[k]=Math.min(L[k][1],Math.max(L[k][0],x))}
      const s=score(v);if(s>S[i]){S[i]=s;P[i]=v}}
    if(o.tick&&t%5===4)o.tick((t+1)/G);
  }
  return{p:shape(P[S.indexOf(Math.max(...S))]),n};
};
if(typeof module!=="undefined")module.exports=SEARCH;
