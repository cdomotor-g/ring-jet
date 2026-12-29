"""Run a list of nozzle shapes, four at a time. usage: batch.py jobs.json RUNDIR OUTDIR 2D_STILL 2D_MOVING [workers=4]
Each job: {"n":name,"p":{...},"U":[0.1,1.0],"it":360,"fine":1}. {"n":name,"cmd":[...]} is a blade run instead. Runs that already have a result are skipped, and new jobs may be added to the file while it runs."""
import sys,json,os,subprocess,shutil,time
from concurrent.futures import ThreadPoolExecutor
H=os.path.dirname(os.path.abspath(__file__));J,R,O,A,B=sys.argv[1:6];K=int(sys.argv[6]) if len(sys.argv)>6 else 4;os.makedirs(R,exist_ok=True);os.makedirs(O,exist_ok=True);seen=set()
def one(j,U):
    n=j['n'] if 'cmd' in j else f"{j['n']}_u{round(U*100)}";t=time.time()
    busy=lambda:subprocess.run(["pgrep","-f",f"py {R}/{n} "],stdout=subprocess.DEVNULL).returncode==0
    if busy():                                                                     # still going from an earlier batch: wait for it and take its result
        while busy():time.sleep(5)
    elif 'cmd' in j:subprocess.run([sys.executable,H+"/../pumps/pump.py",f"{R}/{n}",*map(str,j['cmd'])],stdout=open(f"{R}/{n}.out","w"),stderr=subprocess.STDOUT)      # a blade run
    else:subprocess.run([sys.executable,H+"/nozzle.py",f"{R}/{n}",json.dumps(j['p']),str(U),A if U<.5 else B,str(j.get('it',360)),str(j.get('fine',1))],stdout=open(f"{R}/{n}.out","w"),stderr=subprocess.STDOUT)
    ok=os.path.exists(f"{R}/{n}/res.json")
    if ok and 'cmd' in j:shutil.copy(f"{R}/{n}/res.json",f"{O}/{n}.json");print(n,"passes on",json.load(open(f"{O}/{n}.json"))['eff'],flush=True)
    elif ok:shutil.copy(f"{R}/{n}/res.json",f"{O}/{n}.json");q=json.load(open(f"{O}/{n}.json"));print(f"{n:14s} push {q['T']:.1f} far {q['far']:.1f} power {q['Pw']:.1f} spread {q['spreadT']:.3f} {q['spreadP']:.3f} cells {q['cells']} {time.time()-t:.0f}s",flush=True)
    else:print(n,"FAILED",flush=True)
with ThreadPoolExecutor(K) as ex:
    f=[]
    while True:
        for j in json.load(open(J)):
            for U in ([0] if 'cmd' in j else j.get('U',[.1,1.])):
                n=j['n'] if 'cmd' in j else f"{j['n']}_u{round(U*100)}"
                if n not in seen and not os.path.exists(f"{O}/{n}.json"):seen.add(n);f.append(ex.submit(one,j,U))
        if all(x.done() for x in f):break
        time.sleep(5)
