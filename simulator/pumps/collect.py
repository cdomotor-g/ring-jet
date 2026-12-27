"""Copy finished runs into ../results/pumps and boil them down to what the page needs. usage: collect.py RUNDIR"""
import json,glob,os,sys,shutil,numpy as np
H=os.path.dirname(os.path.abspath(__file__));O=H+"/../results/pumps";R=sys.argv[1]
def cp(a,b):os.makedirs(os.path.dirname(b),exist_ok=True);shutil.copy(a,b)
for k,g in dict(ring="ring",tube="tube",blades="bl",mouths_check="m12").items():
    for f in glob.glob(f"{R}/{g}/*/res.json"):
        n=f.split("/")[-2]
        if n!="a":cp(f,f"{O}/{k}/{n}.json")
for f in glob.glob(f"{R}/d2/*/res.json"):cp(f,f"{O}/ring_2d/{f.split('/')[-2]}.json")
L=lambda k:{os.path.basename(f)[:-5]:json.load(open(f)) for f in sorted(glob.glob(f"{O}/{k}/*.json"))}
if __name__=="__main__":
    import subprocess
    ring,tube,bl=L("ring"),L("tube"),L("blades")
    js="const M=require('%s/../page/model.js');M.setFit(require('%s/../results/fit.json'));console.log(JSON.stringify(JSON.parse(process.argv[1]).map(q=>{const r=M.q0(q[0],q[1],M.at0(q[0]));return[r.T,r.P]})))"%(H,H)
    q=[[r['p'],r['U']] for r in ring.values()]+[[dict(kind="pod",rn=r['p']['rn']*6**.5),r['U']] for r in tube.values()]
    P=json.loads(subprocess.check_output(["node","-e",js,json.dumps(q)]));S=[]
    for (n,r),(T,W) in zip([*ring.items(),*tube.items()],P):
        S.append(dict(n=n,U=r['U'],push=r['T'],page_push=T,ratio=r['T']/T,power=r['Pw'],loss=r['Pw']-W,sT=r['spreadT'],sP=r['spreadP']));print("%-9s U %.1f push %5.1f (page %5.1f, %.2f)  power %6.1f  extra loss %5.1f  spread %.3f %.3f  push/power^2/3 %.3f"%(n,r['U'],r['T'],T,r['T']/T,r['Pw'],r['Pw']-W,r['spreadT'],r['spreadP'],r['T']/r['Pw']**(2/3)))
    for n,r in bl.items():print("%-6s rpm %s flow %s water %.1f eff %.3f"%(n,r.get('rpm'),r.get('Q',r.get('q')),r.get('hyd',r.get('water',0)) or 0,r['eff']),{k:v for k,v in r.items() if k in('shaft','over','p')})
    json.dump(S,open(O+"/summary.json","w"),indent=1)
