from geo import profile
import numpy as np
P=profile(s=12,xb1=100,xb2=185,xj=245)
for k in("inner_front","outer_front"):
    a=np.array(P[k]);print(k,len(a));print(np.round(a,1).tolist())
