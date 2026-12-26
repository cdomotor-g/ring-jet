import shutil,os
from run3d_v3 import setup
from geo import profile
setup("../c4/m3",profile(s=12,xb1=100,xb2=180,xj=245),.0177,1.0,300)
shutil.copytree("../c4/m4/constant/polyMesh","../c4/m3/constant/polyMesh")
