"""Run many shapes side by side. usage: batch.py JOBS.json RUNDIR OUTDIR [workers]
JOBS.json: list of [name, params, speed, h, iterations]. Finished runs are skipped, so it can be stopped and restarted."""
import json,sys,os,subprocess,shutil
from concurrent.futures import ThreadPoolExecutor
H=os.path.dirname(os.path.abspath(__file__));J=json.load(open(sys.argv[1]));R,O=sys.argv[2:4];W=int(sys.argv[4]) if len(sys.argv)>4 else 4
os.makedirs(R,exist_ok=True);os.makedirs(O,exist_ok=True)
def go(j):
    n,p,U,h,it=j;o=f"{O}/{n}.json"
    if os.path.exists(o):return
    r=subprocess.run([sys.executable,H+"/solve.py",f"{R}/{n}",json.dumps(p),str(U),str(h),str(it)],capture_output=True,text=True)
    if os.path.exists(f"{R}/{n}/res.json"):shutil.copy(f"{R}/{n}/res.json",o);d=json.load(open(o));print(n,"T %.1f P %.1f spread %.3f %.3f"%(d['T'],d['Pw'],d['spreadT'],d['spreadP']),d['its'],d['tsolve'],flush=True)
    else:open(f"{O}/{n}.err","w").write(r.stderr[-3000:]);print(n,"FAILED",r.stderr.strip().split("\n")[-1][:150],flush=True)
with ThreadPoolExecutor(W) as e:list(e.map(go,J))
