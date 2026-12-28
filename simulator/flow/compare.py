"""Checks that shape.py and the page's model.js draw the same section. Needs numpy and node. python3 compare.py [how many random shapes]"""
import json,subprocess,sys,os,glob,numpy as np,shape
here=os.path.dirname(os.path.abspath(__file__));r=np.random.default_rng(3);u=lambda a,b:float(r.uniform(a,b));T=[]
for n in range(int(sys.argv[1]) if len(sys.argv)>1 else 300):
    it=["front","outside","bore"][n%3];p=dict(Rin=u(50,105),rt=u(50,100),s=u(6,30),Lm=0. if n%5==0 else u(0,400),an=u(20,115),kt=u(2,6),gap=u(18,34),intake=it,xi=u(70,200) if it=="outside" else 60. if it=="bore" else 0.,ib=u(-10,20) if n%4 else 0.,ja=u(-15,30) if n%7 else 0.)
    p["re"]=p["rt"]+u(-4,60)
    if n%2:                                      # aimed openings, several jets, drawn curves
        m=int(r.integers(1,5));p.pop("ja");c=lambda a,b:[[float(x),u(a,b)] for x in np.sort(r.uniform(.05,.95,int(r.integers(1,6))))]
        if m>1:p["J"]=[[u(0,300),u(3,14),u(-15,60)] for _ in range(m)]
        else:p["e"]=u(0,200);p["th"]=u(-15,60)
        if n%4==1:p["ci"]=c(-20,20)
        if n%3<2:p["co"]=c(-20,40)
    T.append(p)
js="const M=require('%s/../page/model.js');let s='';process.stdin.on('data',d=>s+=d).on('end',()=>console.log(JSON.stringify(JSON.parse(s).map(p=>M.build(p).loops.flat()))))"%here
J=json.loads(subprocess.run(["node","-e",js],input=json.dumps(T),capture_output=True,text=True,check=True).stdout);w=0;bad=0
for p,a in zip(T,J):
    b=[q for L in shape.build(p)["loops"] for q in L];d=9e9
    if [n for n,_ in a]==[n for n,_,_ in b] and all(len(x[1])==len(y[1]) for x,y in zip(a,b)):d=max(np.abs(np.array(x[1])-y[1]).max() for x,y in zip(a,b))
    bad+=d>.01;w=max(w,d)
    if d>.01 and bad<4:print(d,p)
print(len(T),"shapes,",bad,"differ, worst gap %.2g mm"%w);sys.exit(int(bad>0))
