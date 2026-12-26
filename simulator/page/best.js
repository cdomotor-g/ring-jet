/* Let the page's model search for the best shapes. usage: node best.js [watts=350] [basis=battery]
   Scores are marked down by one standard error so it doesn't chase shapes it knows nothing about. */
const M=require("./model.js"),F=require("../results/fit.json");M.setFit(F);
const W=+process.argv[2]||350,B=process.argv[3]||"battery";
const L={Rin:[60,96],rt:[60,96],s:[6,24],Lm:[0,300],fl:[-3,4],an:[40,110],kt:[2.4,6],gap:[18,34]},K=Object.keys(L);
let z=7;const rnd=()=>(z=(z*16807)%2147483647)/2147483647;
const shape=v=>{const p={Rin:v.Rin,rt:v.rt,s:v.s,Lm:v.Lm,an:v.an,kt:v.kt,gap:v.gap};p.re=v.rt+1.5+v.s+Math.tan(v.fl*Math.PI/180)*v.Lm;return p};
const goal={still:p=>{const a=M.run(p,0,W,B);return a.T-a.sT},speed:p=>{const a=M.run(p,1,W,B);return a.T-a.sT},kilo:p=>{const a=M.run(p,0,W,B);return(a.T-a.sT)/M.mass(p)},
all:p=>{const a=M.run(p,0,W,B),b=M.run(p,1,W,B);return(a.T-a.sT)/50+(b.T-b.sT)/28}};
for(const g in goal){let P=Array.from({length:36},()=>Object.fromEntries(K.map(k=>[k,L[k][0]+rnd()*(L[k][1]-L[k][0])]))),S=P.map(v=>goal[g](shape(v)));
  for(let t=0;t<90;t++)for(let i=0;i<P.length;i++){const[a,b]=[P[Math.floor(rnd()*36)],P[Math.floor(rnd()*36)]],c=P[S.indexOf(Math.max(...S))],v={};for(const k of K){let x=P[i][k];if(rnd()<.8)x+=.6*(c[k]-x)+.6*(a[k]-b[k]);v[k]=Math.min(L[k][1],Math.max(L[k][0],x))}const s=goal[g](shape(v));if(s>S[i]){S[i]=s;P[i]=v}}
  const v=P[S.indexOf(Math.max(...S))],p=shape(v),a=M.run(p,0,W,B),b=M.run(p,1,W,B),m=M.mass(p);
  console.log(g.padEnd(6),JSON.stringify(Object.fromEntries(Object.entries(p).map(([k,x])=>[k,+x.toFixed(1)]))),`still ${a.T.toFixed(1)}±${(2*a.sT).toFixed(1)}  1 m/s ${b.T.toFixed(1)}±${(2*b.sT).toFixed(1)}  per kg ${(a.T/m).toFixed(1)} (${m.toFixed(1)} kg)`)}
for(const[n,p]of[["first",{}],["pod38",{kind:"pod",rn:38.5}],["pod34",{kind:"pod",rn:34}],["pod42",{kind:"pod",rn:42}]]){const a=M.run(p,0,W,B),b=M.run(p,1,W,B),m=M.mass(p);console.log(n.padEnd(6),`still ${a.T.toFixed(1)}  1 m/s ${b.T.toFixed(1)}  per kg ${(a.T/m).toFixed(1)} (${m.toFixed(1)} kg)`)}
