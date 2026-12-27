"""Where along the passage is the pump power lost? usage: profile.py CASE [CASE...]  prints watts lost (all six pumps) up to each x"""
import sys;from foam import *;import duct
def prof(c,xs):
    C=Case(c);V=C.vol();x=C.Cc[:,0]*1e3;E=[];ts=C.times()[-4:]
    for t in ts:
        p,_=C.field(t,"p");u,_=C.field(t,"U");g=grad(c,t);z=(x>duct.XP1)&(x<duct.XP2);h=p+.5*(u**2).sum(1)
        P=lambda a:g*(u[:,0]*V)[z&(x<a)].sum()*12000
        E.append([P(a)-(u[:,0]*V*h)[abs(x-a)<1.6].sum()/3.2e-3*12000 for a in xs])
    return np.mean(E,0)
if __name__=="__main__":
    xs=[20,46,60,75,85,93,98,102,107.5,115,125,139,150,160,175,187,200,215,230,238];print("x     "," ".join("%5.0f"%a for a in xs))
    for c in sys.argv[1:]:print("%-13s"%os.path.basename(c)," ".join("%5.0f"%v for v in prof(c,xs)))
