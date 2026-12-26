"""momentum balance over the whole water domain, bore flow and exit flow, flow picture data"""
import sys,json,numpy as np
from run2d import Case
def post(c,P):
    C=Case(c);t=C.times()[-1];p,_=C.field(t,"p");u,ub=C.field(t,"U");M=0
    for n in("inlet","outlet"):
        k,st=C.b[n];Sf=C.Sf[st:st+k];o=C.own[st:st+k];pf=p[o] if n=="inlet" else 0*p[o]
        M+=((ub[n]*Sf).sum(1)*ub[n][:,0]+pf*Sf[:,0]).sum()*72000
    out=dict(balance=M)
    rc=np.hypot(C.Cc[:,1],C.Cc[:,2])
    from scipy.interpolate import LinearNDInterpolator as L
    xy=C.Cc[:,0],rc
    f=L(np.c_[xy],np.c_[u[:,0],p])
    for n,x,R in(("bore",.15,P['Rb']/1e3),("exit",P['xe']/1e3-.002,P['Rm']/1e3)):
        r=np.linspace(5e-4,R-3e-4,300);v=f(np.full(300,x),r);d=2*np.pi*r*(r[1]-r[0])
        out[n]=dict(Q=float(np.nansum(v[:,0]*d)),mom=float(np.nansum((v[:,0]**2+v[:,1])*d)*1000),umax=float(np.nanmax(v[:,0])))
    return out,C,u,p
if __name__=="__main__":
    from geo import profile
    for n in sys.argv[1:]:
        c="../c2/"+n;r=json.load(open(c+"/res.json"));P=profile(**r.get('kw',{"s":9}));import run2d;k=r.get("kw",{});r=run2d.result(c,P,r["Q"],r["U"])
        o,*_=post(c,P);print(n,'T %.1f head %.3f P %.0f'%(r['T'],r['head'],r['Phyd']),{k:({a:round(b,4) for a,b in v.items()} if isinstance(v,dict) else round(v,1)) for k,v in o.items()},'ppl',{k:round(v['pav']) for k,v in r['ppl'].items()},'w',{k:round(v,1) for k,v in r['wall'].items()},'visc',round(r['visc'],1))
