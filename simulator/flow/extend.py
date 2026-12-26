"""Carry on runs that had not settled. usage: extend.py RUNDIR OUTDIR EXTRA_STEPS name [name...]   (four at a time)"""
import json,sys,os,re,shutil;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ThreadPoolExecutor
from solve import sh,result
from shape import make
R,O,N=sys.argv[1],sys.argv[2],int(sys.argv[3])
def go(n):
    c=f"{R}/{n}";old=json.load(open(c+"/res.json"));f=c+"/system/controlDict";s=open(f).read();end=int(old['its'])+N
    open(f,"w").write(re.sub(r"endTime \d+",f"endTime {end}",s));rc=sh(c,"simpleFoam","log.x");r=result(c,make(old['p']),old['U'])
    r.update({k:old[k] for k in("p","h")},rc=rc);json.dump(r,open(c+"/res.json","w"));shutil.copy(c+"/res.json",f"{O}/{n}.json");print(n,"T %.1f far %.1f P %.1f"%(r['T'],r['far'],r['Pw']),r['its'],flush=True)
with ThreadPoolExecutor(4) as e:list(e.map(go,sys.argv[4:]))
