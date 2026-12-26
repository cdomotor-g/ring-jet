"""3D checks, four side by side. usage: check3d.py RUNDIR OUTDIR steps case2d [case2d...]"""
import sys,os,subprocess,shutil,json;from concurrent.futures import ThreadPoolExecutor
H=os.path.dirname(os.path.abspath(__file__));R,O,N=sys.argv[1:4];os.makedirs(O,exist_ok=True)
def go(c):
    o=f"{O}/{c}.json"
    if os.path.exists(o):return
    r=subprocess.run([sys.executable,H+"/solve3d.py",f"{R}/{c}",f"{R}/d3_{c}",N,"1"],capture_output=True,text=True)
    if os.path.exists(f"{R}/d3_{c}/res.json"):shutil.copy(f"{R}/d3_{c}/res.json",o);d=json.load(open(o));print("3D",c,"T %.1f far %.1f P %.1f"%(d['T'],d['far'],d['Pw']),"2D",d['two_d'],d['tsolve'],flush=True)
    else:print("3D",c,"FAILED",r.stderr[-200:],flush=True)
with ThreadPoolExecutor(4) as e:list(e.map(go,sys.argv[4:]))
