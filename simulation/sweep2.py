from oned import *
cd=.15
def show(name,H,N,combos,Pel):
  print("==",name,Pel,"W")
  for tag,D,OD in combos:
    Af=np.pi/4*(OD**2-D**2)
    for U in (0,1.0,1.5,2.0):
      b=bestjet(H,N,U)
      best=max((ejector(H,N,D,s,U,ad,kpipe=.5)|dict(s=s,ad=ad) for s in np.arange(.001,.012,.0005) for ad in (.8,.9,1,1.15,1.3)),key=lambda r:r['T'])
      dr=cd*500*U*U*Af
      print(f"{tag:16s} U{U}: ring {best['T']:.1f} N s{best['s']*1e3:.1f} ad{best['ad']} Vj{best['Vj']:.1f} q{best['q']*1e3:.2f} H{best['H']:.2f} | jets {b['T']:.1f} V{b['V']:.1f} | gain {best['T']/b['T']:.2f} | body drag {dr:.1f} | net {best['T']-dr:.1f} {(best['T']-dr)/g*1e3/Pel:.1f} gf/W")
C=[("DN100 in DN225",.104,.250),("DN150 in DN225",.152,.250),("DN80 in DN150",.076,.160),("DN225 in DN300",.238,.315)]
show("6 Rule",rule(),6,C[:1],6*12*3.5)
for P in (50,100): show("6 brushless eta .4",power(P,.4),6,C,6*P)
