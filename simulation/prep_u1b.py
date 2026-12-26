# 1 m/s case: start from the at-rest flow but with the 1 m/s boundary conditions (mapFields had copied the at-rest inlet over them)
import re,numpy as np,sys
s,d="../c4/m3/","../c4/m5/"
def block(f):
    L=open(f).read().split("\n");i=next(k for k,l in enumerate(L) if l.startswith("internalField"));n=int(L[i+1]);return L,i,n,L[i+3:i+3+n]
import pyvista as pv
open(s+"x.foam","w").close();R=pv.OpenFOAMReader(s+"x.foam");R.set_active_time_value(0.);G=R.read()["internalMesh"];C=G.cell_centers().points;n=G.n_cells
u=np.array([l[1:-1].split() for l in block(s+"0/U")[3]],float);assert np.abs(u-G.cell_data["U"]).max()<1e-3
r=np.hypot(C[:,1],C[:,2]);out=(r>.16)|(C[:,0]<-.05)
for f in "U p k omega nut".split():
    L,i,m,v=block(s+"0/"+f);assert m==n
    if f=="U":
        A=np.array([l[1:-1].split() for l in v],float);A[out,0]+=.9;v=["(%.6g %.6g %.6g)"%tuple(a) for a in A]
    o=open(s+"0.org/"+f).read();b=o[o.index("boundaryField"):]
    h=o[:o.index("internalField")]
    open(d+"0/"+f,"w").write(h+"internalField nonuniform List<%s>\n%d\n(\n"%("vector" if f=="U" else "scalar",n)+"\n".join(v)+"\n);\n"+b)
print(n,out.mean())
