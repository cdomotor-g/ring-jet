from oned import *
for name,H,N in (("6x Rule 27D 12V",rule(),6),("6x 60W@.45 slim",power(60,.40),6)):
  print(name)
  for D in (.104,.152):
    for U in (0,.75,1.5):
      b=bestjet(H,N,U)
      out=[]
      for s in (.002,.003,.004,.006):
        for ad in (1,1.3):
          r=ejector(H,N,D,s,U,ad,kpipe=.5);out.append(f"s{s*1e3:.0f}/ad{ad}:{r['T']:.1f}N(Vj{r['Vj']:.1f})")
      print(D,U,"JET %.1f V%.1f"%(b['T'],b['V'])," ".join(out))
