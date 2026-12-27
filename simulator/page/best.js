/* Let the page's model search for the best shapes. usage: node best.js [watts=350] [basis=battery]   The search itself is in search.js, which the page uses too. */
const M=require("./model.js"),F=require("../results/fit.json"),SEARCH=require("./search.js");M.setFit(F);
const W=+process.argv[2]||350,B=process.argv[3]||"battery";
const show=(g,p,x="")=>{const a=M.run(p,0,W,B),b=M.run(p,1,W,B),m=M.mass(p);console.log(g.padEnd(6),x,`still ${a.T.toFixed(1)}±${(2*a.sT).toFixed(1)}  1 m/s ${b.T.toFixed(1)}±${(2*b.sT).toFixed(1)}  per kg ${(a.T/m).toFixed(1)} (${m.toFixed(1)} kg)`)};
for(const goal of["still","speed","kilo","all"]){const{p}=SEARCH(M,{W,basis:B,goal});show(goal,p,JSON.stringify(Object.fromEntries(Object.entries(p).map(([k,x])=>[k,+x.toFixed(1)]))))}
for(const[n,p]of[["first",{}],["pod38",{kind:"pod",rn:38.5}],["pod34",{kind:"pod",rn:34}],["pod42",{kind:"pod",rn:42}]])show(n,p);
