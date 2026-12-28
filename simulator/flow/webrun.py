"""One flow run asked for from the web page. GitHub starts it, see .github/workflows/flow-run.yml
usage: webrun.py read EVENT.json JOB.json       take the numbers out of the request and check them
       webrun.py run JOB.json CASEDIR OUT.json  still, 1.0 and 1.5 m/s side by side, plus a picture
       webrun.py report EVENT.json RESULTDIR    write the answer on the request and close it"""
import json,sys,os,re,time
H=os.path.dirname(os.path.abspath(__file__));SITE="https://cdomotor-g.github.io/ring-jet/simulator/ring-jet-simulator.html"
LIM=dict(Rin=(50,105),rt=(50,100),s=(6,30),Lm=(0,400),re=(50,150),kt=(2,6),an=(20,198),xi=(0,200),gap=(18,34),ib=(-10,20),ja=(-15,30))      # the sliders' ends, same as NUM in page/app.js
MORE=dict(th=(-15,60),e=(0,500))                          # an aimed or slid single jet
LISTS=dict(jets=("J",2,4,((0,500),(3,30),(-15,60))),inside=("ci",1,6,((.03,.97),(-25,15))),outside=("co",1,6,((.03,.97),(-20,40))))      # several jets and drawn curves, same as LISTS in page/app.js
SPEEDS=((.1,1000),(1.,700),(1.5,700));MARK="<!-- ring-jet-result "
WHY=dict(shape="The request had no shape in it, or a number was past the end of its slider.",mesh="This shape could not be drawn cleanly enough to run. Move a slider a little and try again.",run="The flow run stopped before it finished.")
def read(text):
    """the request is untrusted text: only 'name = number' lines with known names and numbers inside the sliders' ends get through,
    and the three lists, whose every number is checked the same way"""
    p={};ends={**LIM,**MORE};num=r"-?\d{1,3}(?:\.\d{1,2})?"
    for l in str(text or "")[:4000].splitlines():
        m=re.fullmatch(r"\s*([A-Za-z]{1,3})\s*=\s*(-?\d{1,3}(?:\.\d{1,2})?)\s*",l,re.A)
        if m and m[1] in ends:
            v=float(m[2]);a,b=ends[m[1]]
            if not a<=v<=b:return None
            p[m[1]]=v
        m=re.match(r"\s*(jets|inside|outside)\s*=",l,re.A)
        if m:                                     # a broken list stops the run rather than quietly running a plainer shape
            m=re.fullmatch(r"\s*(jets|inside|outside)\s*=\s*([-\d.:, ]{3,200}?)\s*",l,re.A)
            if not m:return None
            k,lo,hi,rng=LISTS[m[1]];q=[[x for x in r.strip().split(":")] for r in m[2].split(",")]
            if not lo<=len(q)<=hi or any(len(r)!=len(rng) or not all(re.fullmatch(num,x,re.A) for x in r) for r in q):return None
            q=[[float(x) for x in r] for r in q]
            if any(not a<=x<=b for r in q for x,(a,b) in zip(r,rng)):return None
            p[k]=q
        m=re.fullmatch(r"\s*intake\s*=\s*(front|outside|bore)\s*",l)
        if m:p["intake"]=m[1]
    return p if all(k in p for k in(*LIM,"intake")) else None
def body(ev):e=json.load(open(ev));return e["inputs"].get("body") if "inputs" in e and "issue" not in e else e["issue"].get("body")
def run(p,c):
    import subprocess,shutil,base64,io;from concurrent.futures import ThreadPoolExecutor
    t0=time.time()
    def one(a):
        U,it=a;d=f"{c}/u{round(U*100)}";subprocess.run([sys.executable,H+"/solve.py",d,json.dumps(p),str(U),"1.3",str(it)],stdout=subprocess.DEVNULL)
        if not os.path.exists(d+"/res.json"):return None if os.path.exists(d+"/log.s") else "mesh"
        r=json.load(open(d+"/res.json"))
        if max(r["spreadT"],r["spreadP"])>.05 or abs(r["T"]-r["far"])>.12*max(abs(r["T"]),10):      # not settled yet: give it more time, once
            from solve import sh,result;from shape import make
            f=d+"/system/controlDict";s=open(f).read();open(f,"w").write(re.sub(r"endTime \d+",f"endTime {int(r['its'])+500}",s));sh(d,"simpleFoam","log.x");n=result(d,make(p),U);n.update(p=p);json.dump(n,open(d+"/res.json","w"));r=n
        return r
    os.makedirs(c,exist_ok=True)
    with ThreadPoolExecutor(3) as e:R=list(e.map(one,SPEEDS))
    bad=[r for r in R if not isinstance(r,dict)]
    if bad:return dict(error="mesh" if "mesh" in bad else "run")
    from flowpic import panel;im=panel(c+"/u10",W=1000,H=500);q=84
    while True:
        b=io.BytesIO();im.save(b,"JPEG",quality=q,optimize=True);s=base64.b64encode(b.getvalue()).decode();q-=6
        if len(s)<45000 or q<30:break
    m=lambda a:sum(a)/len(a)
    return dict(v=1,p=p,r=[[U,round((r["T"]+r["far"])/2,2),round(r["Pw"],1),int(r["spreadT"]<=.08 and r["spreadP"]<=.08 and abs(r["T"]-r["far"])<=.2*max(abs(r["T"]),10))] for (U,_),r in zip(SPEEDS,R)],minutes=round((time.time()-t0)/60,1),pic=s)
def report(ev,d):
    import urllib.request
    f=lambda n:json.load(open(f"{d}/{n}")) if os.path.exists(f"{d}/{n}") else None
    r=f("result.json") or dict(error="run" if (f("job.json") or {}).get("p") else "shape");e=json.load(open(ev))
    if "error" in r:t=f"**This flow run didn't work.** {WHY[r['error']]}\n\n[Back to the simulator]({SITE}#s-real)"
    else:t=f"**Flow run finished.** The push figures and the flow picture are on the simulator page, under Real flow runs.\n\n[Open the simulator]({SITE}#s-real)\n\nRaw numbers, with the pumps moving 17.7 litres a second:\n\n| Boat speed | Push | Power in the water |\n|---|---|---|\n"+"".join(f"| {'still' if u<.2 else f'{u*3.6:.1f} km/h'} | {T:.0f} N{'' if ok else ' (never settled)'} | {P:.0f} W |\n" for u,T,P,ok in r["r"])
    t+=f"\n\n{MARK}{json.dumps(r,separators=(',',':'))} -->"
    if "issue" not in e:print(t[:900],len(t));return
    repo=os.environ["GITHUB_REPOSITORY"];n=int(e["issue"]["number"])
    def call(m,p,b):urllib.request.urlopen(urllib.request.Request(f"https://api.github.com/repos/{repo}/issues/{n}{p}",json.dumps(b).encode(),{"Authorization":"Bearer "+os.environ["GH_TOKEN"],"Accept":"application/vnd.github+json","Content-Type":"application/json"},method=m),timeout=60).read()
    call("POST","/comments",dict(body=t));call("PATCH","",dict(state="closed",state_reason="not_planned" if "error" in r else "completed"))
if __name__=="__main__":
    k,a=sys.argv[1],sys.argv[2:]
    if k=="read":
        p=read(body(a[0]));json.dump(dict(p=p),open(a[1],"w"))
        if not p:sys.exit(WHY["shape"])
        print(p)
    if k=="run":r=run(json.load(open(a[0]))["p"],a[1]);json.dump(r,open(a[2],"w"));print({k:v for k,v in r.items() if k!="pic"},len(r.get("pic","")))
    if k=="report":report(*a)
