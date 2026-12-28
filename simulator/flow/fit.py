"""Learn what the quick sums miss. Reads results/runs/*.json, writes results/fit.json (used by the page) and results/table.csv.
Gaussian-process fits at boat speeds 0.1, 1.5 and 1.0 m/s, for push and for water power. At rest the correction is learned in units of the jet's own push and power, the change with speed in plain newtons and watts (MOVE in model.js).
Prints a leave-one-out test: each shape predicted from all the others.
usage: fit.py [--out FILE] [--hide a,b,c]    hidden shapes stay out of the fit and are predicted at the end, as an honest test
Tails steeper than HOLD[0] in model.js stay out of the fit too: the page treats those as part tail, part no tail, and steep.py sets how much."""
import json,glob,os,subprocess,csv,sys,numpy as np
from scipy.optimize import minimize
H=os.path.dirname(os.path.abspath(__file__))+"/..";R={};arg=lambda k,d:sys.argv[sys.argv.index(k)+1] if k in sys.argv else d;OUT=arg("--out",H+"/results/fit.json");HIDE=[n for n in arg("--hide","").split(",") if n]
for f in sorted(glob.glob(H+"/results/runs/*.json")):
    r=json.load(open(f));n,u=os.path.basename(f)[:-5].rsplit("_u",1);R.setdefault(n,{})[{"0":0,"100":1,"150":2}[u]]=r
js="const M=require('%s/page/model.js');const S=JSON.parse(process.argv[1]);const o={};for(const k in S){const p=S[k];o[k]={i:[.1,1,1.5].map(u=>{const r=M.ideal(p,u);return[r.T,r.P]}),n:M.scale(p),f:p.kind==='pod'?0:M.feat(p),m:M.mass(p),z:p.kind?0:M.feat2(p),st:p.kind?0:+!!M.split(p)}};console.log(JSON.stringify(o))"%H
def settled(r):                                              # wobble under 12% (or 2.5 N, 6 W) and the two ways of measuring push agree within 12% (or 3.5 N)
    return abs(r['spreadT']*r['T'])<max(2.5,.12*abs(r['T'])) and abs(r['spreadP']*r['Pw'])<max(6,.12*abs(r['Pw'])) and abs(np.mean(r['hist'])-np.mean(r['histfar'][-5:]))<max(3.5,.12*abs(r['T']))
def loose(r):return abs(r['spreadT']*r['T'])<max(9,.4*abs(r['T'])) and abs(np.mean(r['hist'])-np.mean(r['histfar'][-5:]))<max(12,.4*abs(r['T']))      # steep jets meet in the middle and never settle: they count, but only as much as they are steady
doubt=lambda r,k:abs(r['spreadP']*r['Pw'])/2 if k else np.hypot(max(0,abs(np.mean(r['hist'])-np.mean(r['histfar'][-5:]))-2)/2,r['spreadT']*r['T']/2)
mean=lambda r:(np.mean(r['hist']),np.mean(r['histP']))
rows=[]
for n,d in R.items():
    for u,r in sorted(d.items()):
        T,P=mean(r);rows.append([n,json.dumps(r['p']),r['U'],r['Q'],round(T,2),round(r['far'],2),round(P,1),round(r['spreadT'],3),round(r['spreadP'],3),r['cells'],int(r['its']),"yes" if settled(r) else "no"])
w=csv.writer(open(H+"/results/table.csv","w"));w.writerow("shape,settings,boat speed m/s,pump flow m3/s,push N,push from far-field check N,water power W,push wobble,power wobble,cells,steps,settled".split(","));w.writerows(rows)
S={n:d[min(d)]['p'] for n,d in R.items()};I=json.loads(subprocess.check_output(["node","-e",js,json.dumps(S)]))
SP=[n for n in S if S[n].get("kind") in("twin","recirc")]
miss=lambda n,k,u:(mean(R[n][u])[k]-I[n]['i'][u][k])/I[n]['n'][k]          # what the quick sum missed, in units of the jet's own push or power
MOVE=[30.,60.]                                          # the same as in model.js
gap=lambda n,k,u:mean(R[n][u])[k]-I[n]['i'][u][k]       # the same miss in newtons or watts
T1=.9/1.4;more=lambda n,k:(gap(n,k,2)-gap(n,k,0))/MOVE[k];mid=lambda n,k:(gap(n,k,1)-gap(n,k,0)*(1-T1)-gap(n,k,2)*T1)/MOVE[k]      # what going to 1.5 m/s adds; at 1.0 m/s: distance off the straight line between 0.1 and 1.5
def data(k,u,fancy=False):
    X,y=[],[];N=[];ok=loose if fancy else settled
    for n,d in R.items():
        if n in SP or S[n].get("kind")=="pod" or n in HIDE or I[n]["st"] or bool(I[n]["z"])!=fancy or u not in d or not ok(d[u]):continue
        if u and not all(v in d and ok(d[v]) for v in(0,2)):continue
        X.append(I[n]['f']);y.append(miss(n,k,0) if u==0 else mid(n,k) if u==1 else more(n,k));N.append(n)
    return np.array(X),np.array(y),N
def K(A,B,w):return np.exp(-.5*(((A[:,None]-B[None])/w)**2).sum(2))
def fit(X,y,zero=False,own=0.):                              # zero: the average miss is taken as nothing, so shapes far from every run fall back on the plain-shape fit
    d=X.shape[1]
    def nll(t):
        w=np.exp(t[:d]);sd,no=np.exp(t[d]),np.exp(t[d+1]);C=sd**2*K(X,X,w)+(no**2+1e-8)*np.eye(len(y))+np.diag(own**2+np.zeros(len(y)));m=0. if zero else y.mean();L=np.linalg.cholesky(C);a=np.linalg.solve(L,y-m)
        return .5*a@a+np.log(np.diag(L)).sum()+.5*(((t[:d]-np.log(2.5))/.7)**2).sum()+.5*((t[d+1]-np.log(.015))/.5)**2+.5*((t[d]-np.log(.12))/1)**2
    b=min((minimize(nll,np.r_[np.full(d,np.log(w0)),np.log(.1),np.log(.015)],method="L-BFGS-B",bounds=[(np.log(.6),np.log(12))]*d+[(-5,0),(-6,-2)]) for w0 in(1.5,3)),key=lambda r:r.fun).x
    w,sd,no=np.exp(b[:d]),np.exp(b[d]),np.exp(b[d+1]);Kn=K(X,X,w)+(no/sd)**2*np.eye(len(y))+np.diag(own**2/sd**2+np.zeros(len(y)));Ki=np.linalg.inv(Kn);m=0. if zero else float(y.mean());a=Ki@(y-m)
    loo=a/np.diag(Ki)
    return dict(w=w.round(4).tolist(),m=m,sd=float(sd),no=float(no),X=X.round(5).tolist(),a=a.tolist(),Ki=Ki.round(6).tolist()),loo
F=dict(T=[],P=[]);out={}
for k,nm in((0,"T"),(1,"P")):
    for u in(0,2,1):
        X,y,N=data(k,u);G,loo=fit(X,y);F[nm].append(G);sc=np.array([MOVE[k] if u else I[n]['n'][k] for n in N]);v=np.array([mean(R[n][u])[k] for n in N])
        e=loo*sc;print(nm,["rest","1.0 m/s bend","what 1.5 m/s adds"][u],"shapes",len(N),"typical error %.2f"%np.sqrt(np.mean(e**2)),"middle error %.2f"%np.median(abs(e)),"noise %.3f sd %.3f"%(G['no'],G['sd']));out[nm+str(u)]=dict(rms=float(np.sqrt(np.mean(e**2))),med=float(np.median(abs(e))),n=len(N))
        for i in np.argsort(-abs(e))[:3]:print("    ",N[i],"ran %.1f missed by %.1f"%(v[i],e[i]))
# aimed openings, several jets and drawn curves: a second fit on what the first one still misses
def gp(G,x):X=np.array(G["X"]);k=np.exp(-.5*(((X-np.array(x)[None])/np.array(G["w"]))**2).sum(1));return G["m"]+float(k@np.array(G["a"]))
if any(I[n]["z"] for n in S):
    F["T2"],F["P2"]=[],[]
    for k,nm in((0,"T"),(1,"P")):
        for j,u in enumerate((0,2,1)):
            X,y,N=data(k,u,True)
            y=np.array([v-gp(F[nm][j],x) for v,x in zip(y,X)]);Z=np.array([I[n]["z"]+[I[n]["f"][2],I[n]["f"][3]] for n in N])
            A=np.array([[0.]*10+[a,b] for a in np.quantile(Z[:,10],[0,1]) for b in np.quantile(Z[:,11],[0,1])])      # a plain shape needs no second correction
            own=np.array([np.hypot(doubt(R[n][0],k)/I[n]['n'][k] if u==0 else doubt(R[n][0],k)/MOVE[k],0 if u==0 else np.hypot(doubt(R[n][2],k),0 if u==2 else doubt(R[n][1],k))/MOVE[k]) for n in N])
            G,loo=fit(np.r_[Z,A],np.r_[y,np.zeros(len(A))],True,np.r_[own,np.zeros(len(A))]);F[nm+"2"].append(G);loo=loo[:len(N)];sc=np.array([MOVE[k] if u else I[n]['n'][k] for n in N]);v=np.array([mean(R[n][u])[k] for n in N])
            e=loo*sc;print(nm+"2",["rest","1.0 m/s bend","what 1.5 m/s adds"][u],"shapes",len(N),"typical error %.2f"%np.sqrt(np.mean(e**2)),"middle error %.2f"%np.median(abs(e)),"without it %.2f"%np.sqrt(np.mean((y*sc)**2)),"noise %.3f sd %.3f"%(G['no'],G['sd']));out[nm+"2"+str(u)]=dict(rms=float(np.sqrt(np.mean(e**2))),med=float(np.median(abs(e))),n=len(N))
            for i in np.argsort(-abs(e))[:4]:print("    ",N[i],"ran %.1f missed by %.1f"%(v[i],e[i]))
pn=sorted([n for n in S if S[n].get("kind")=="pod" and {0,1,2}<=set(R[n])],key=lambda n:S[n]['rn'])
F['pod']=dict(rn=[S[n]['rn'] for n in pn],**{q:[[f(n,k) for n in pn] for f in(lambda n,k:miss(n,k,0),more,mid)] for k,q in((0,'T'),(1,'P'))})
F['runs']=[dict(n=n,p=S[n],m=I[n]['m'],r=[[d[u]['U']]+[round(float(x),2) for x in mean(d[u])]+[int(settled(d[u]))] for u in sorted(d)]) for n,d in R.items()];F['test']=out
json.dump(F,open(OUT,"w"));print("unsettled:",[r[0]+" "+str(r[2]) for r in rows if r[-1]=="no"])

if HIDE:                                                # water power is held, so the push is judged the way the page shows it: on 130 W in the water
    t="const M=require('%s/page/model.js');M.setFit(require(process.argv[1]));const S=JSON.parse(process.argv[2]);console.log(JSON.stringify(Object.fromEntries(Object.entries(S).map(([k,p])=>{const c=M.at0(p);return[k,[.1,1,1.5].map(u=>{const r=M.q0(p,u,c);return[r.T,r.P,r.sT]})]}))))"%H
    G=json.loads(subprocess.check_output(["node","-e",t,os.path.abspath(OUT),json.dumps({n:S[n] for n in HIDE})]))
    for n in HIDE:
        for u in sorted(R[n]):
            T,P=mean(R[n][u]);a=G[n][u];k=lambda T,P:T*(130/max(P,1))**(2/3);print("  hidden %-8s %.1f m/s  ran %5.1f N %5.0f W   page said %5.1f N (give or take %.1f) %5.0f W   on 130 W: %5.1f, page %5.1f, off by %+.0f%%"%(n,R[n][u]["U"],T,P,a[0],2*a[2],a[1],k(T,P),k(a[0],a[1]),100*(k(a[0],a[1])/k(T,P)-1)),"" if settled(R[n][u]) else "UNSETTLED")
