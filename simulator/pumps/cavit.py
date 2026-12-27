"""Lowest pressure in a blade run against the pressure at which water boils (bubbles form). usage: cavit.py CASE..."""
import sys,numpy as np;from foam import Case
for c in sys.argv[1:]:
    C=Case(c);V=C.vol();p,_=C.field(C.times()[-1],"p");u,_=C.field(C.times()[-1],"U");x=C.Cc[:,0];i=x<np.percentile(x,3)
    pin=(p[i]*V[i]).sum()/V[i].sum();vin=np.sqrt(((u[i]**2).sum(1)*V[i]).sum()/V[i].sum());pt=pin+.5*vin**2          # total pressure at the inlet = still water round the boat
    abs_=lambda d:101.3+9.81*d+1.0*(p-pt)                                                                             # kPa (density 1000: p in m2/s2 = kPa)
    for d in(.1,.3):
        a=abs_(d);print(c.split('/')[-1],"depth",d,"m: lowest",round(a.min(),1),"kPa, 0.01% of water below",round(np.percentile(a,.01),1),"| boils at 2.3 kPa | volume below it, mm3:",round(V[a<2.3].sum()*1e9,2))
