import numpy as np,sys
from run2d import *
C=Case("../c2/B_s6_L120");t=C.times()[-1];p,pb=C.field(t,"p");u,ub=C.field(t,"U");nt,nb=C.field(t,"nut");k_,kb=C.field(t,"k")
k,st=C.b["suction"];o=C.own[st:st+k]
for i in range(k):print('%.4f d%.4f u %.2f %.2f ub %.2f p %.2f nut %.5f nb %.5f A %.5f'%(np.hypot(*C.Cf[st+i,1:]),abs(C.Cf[st+i,0]-C.Cc[o[i],0]),u[o[i],0],np.hypot(*u[o[i],1:]),ub["suction"][i,0],p[o[i]],nt[o[i]],nb["suction"][i],C.Sf[st+i,0]*72))
