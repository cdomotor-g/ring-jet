"""Set the steep-tail numbers in results/fit.json from the runs on steep tails: how steep a tail can be before it does nothing, and the drag on the wall the water has left.
usage: steep.py [FIT.json] [--hide a,b]    run it after fit.py"""
import json,glob,os,subprocess,sys,numpy as np
from scipy.optimize import minimize
H=os.path.dirname(os.path.abspath(__file__))+"/..";A=[a for a in sys.argv[1:] if a.endswith(".json")];F=os.path.abspath(A[0] if A else H+"/results/fit.json");HIDE=sys.argv[sys.argv.index("--hide")+1].split(",") if "--hide" in sys.argv else []
R=[]
for f in sorted(glob.glob(H+"/results/runs/*.json")):
    r=json.load(open(f));n=os.path.basename(f)[:-5].rsplit("_u",1)[0]
    if n not in HIDE and not r["p"].get("kind"):R.append(dict(n=n,p=r["p"],U=r["U"],T=float(np.mean(r["hist"])),P=float(np.mean(r["histP"]))))
js="""const M=require('%s/page/model.js'),f=require('%s');delete f.steep;M.setFit(f);const R=JSON.parse(require('fs').readFileSync(0)).filter(r=>M.split(r.p)&&!M.fancy(r.p));R.forEach(r=>r.f=M.dims(r.p).flare);
const G=(h,v,a,b)=>{M.HOLD[1]=h;M.HOLD[2]=v;M.RIM[0]=a;M.RIM[1]=b;return R.map(r=>{const q=M.q0(r.p,r.U,M.at0(r.p));return[q.T,q.P,q.sT]})};
let best=null;for(let h=13;h<=30;h+=1)for(let v=13;v<=30;v+=1)for(const a of[.6,.8,1])for(const b of[0,.2,.4,.6,.8,1]){const q=G(h,v,a,b);let e=0;q.forEach(([T,P],i)=>{const k=(T,P)=>T*(130/Math.max(P,1))**(2/3),r=R[i];e+=((k(T,P)-k(r.T,r.P))/3)**2+((P-r.P)/20)**2+((T-r.T)/5)**2});e+=((a-.8)/.4)**2+((b-.2)/.4)**2;if(!best||e<best.e)best={e,h,v,a,b}}
const show=(...z)=>{const q=G(...z);return R.map((r,i)=>[r.n,r.U,r.f,r.T,r.P,...q[i]])};console.log(JSON.stringify({best,was:show(20,20,.8,.2),now:show(best.h,best.v,best.a,best.b)}))"""%(H,F)
o=json.loads(subprocess.run(["node","-e",js],input=json.dumps(R),capture_output=True,text=True,check=True).stdout);b=o["best"];k=lambda T,P:T*(130/max(P,1))**(2/3)
print("a tail does nothing from %.1f degrees for push and %.1f for power, rim drag %.1f, bare wall drag %.1f   (score %.2f)"%(b["h"],b["v"],b["a"],b["b"],b["e"]))
for x,y in zip(o["was"],o["now"]):print("%-9s %.1f m/s %4.0f deg  on 130 W: ran %5.1f N, before %5.1f, now %5.1f   power: ran %4.0f, now %4.0f"%(*x[:3],k(*x[3:5]),k(*x[5:7]),k(*y[5:7]),x[4],y[6]))
d=json.load(open(F));d["steep"]=dict(hold=[b["h"],b["v"]],rim=[b["a"],b["b"]]);json.dump(d,open(F,"w"))
