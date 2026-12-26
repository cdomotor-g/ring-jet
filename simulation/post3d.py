"""post3d.py CASE U : thrust, balance, head. x4 for the quarter model."""
import sys,json,re,numpy as np
from run2d import result
from geo import profile
c,U=sys.argv[1],float(sys.argv[2]);P=profile(s=12,xb1=100,xb2=180,xj=245)
r=result(c,P,.0177,U,mult=4,walls=["body"]);print({k:(v.tolist() if hasattr(v,'tolist') else v) for k,v in r.items()} if isinstance(r,dict) else r)
