"""post3v2.py CASE U : like post3d.py but head uses total pressure, since the pump mouth (22.4 mm2... see suction area) is smaller than the outlet"""
import sys
from run2d import result
from geo import profile
c,U=sys.argv[1],float(sys.argv[2]);P=profile(s=12,xb1=100,xb2=180,xj=245);Q=.0177
r=result(c,P,Q,U,mult=4,walls=["body"])
Vs=Q/6/775.2e-6;Vj=Q/6/1696e-6;h=r['head']+(Vj**2-Vs**2)/2/9.81
print(dict(T=round(r['T'],2),hist=r['hist'],bal=r['balh'],static=round(r['head'],3),total=round(h,3),W=round(h*9810*Q,1),jet=r['ppl']['jet'],suc=r['ppl']['suction'],pmin=r['pmin'],cells=r['cells'],its=r['its']))
