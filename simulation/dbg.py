import numpy as np,sys
from run2d import *
C=Case("../c2/B_s6_L120");t=C.times()[-1];p,pb=C.field(t,"p");u,ub=C.field(t,"U")
tot=0
for n,(k,st) in C.b.items():
    Sf=C.Sf[st:st+k];o=C.own[st:st+k];phi=(ub[n]*Sf).sum(1)
    print(n,k,'A',np.linalg.norm(Sf,axis=1).sum()*72,'q',phi.sum()*72,'mom',(phi*ub[n][:,0]).sum()*72e3,'pown',(p[o]*Sf[:,0]).sum()*72e3,'pb',(pb[n]*Sf[:,0]).sum()*72e3, 'Ax',Sf[:,0].sum()*72)
print('---cell residual')
ni=len(C.nb);Sf=C.Sf;own=C.own;nb=C.nb
_,nutb=C.field(t,"nut");nut,_=C.field(t,"nut")
R=np.zeros(C.nc)
o=own[:ni];d1=np.abs(((C.Cf[:ni]-C.Cc[o])*Sf[:ni]).sum(1));d2=np.abs(((C.Cc[nb]-C.Cf[:ni])*Sf[:ni]).sum(1));w=d2/(d1+d2)
uf=u[o]*w[:,None]+u[nb]*(1-w[:,None]);pf=p[o]*w+p[nb]*(1-w)
try:
    phi,phb=C.field(t,"phi")
except Exception as e: phi=(uf*Sf[:ni]).sum(1);print('phi',e)
phi=phi[:ni]
A2=(Sf[:ni]**2).sum(1);nu=1e-6+nut[o]*w+nut[nb]*(1-w)
fl=phi*uf[:,0]+pf*Sf[:ni,0]-nu*(u[nb]-u[o])[:,0]*A2/(d1+d2)
np.add.at(R,o,fl);np.add.at(R,nb,-fl)
for n,(k,st) in C.b.items():
    if n in('front','back'):continue
    oo=own[st:st+k];S=Sf[st:st+k];A=np.linalg.norm(S,axis=1);nn=S/A[:,None];f=p[oo]*S[:,0]+(ub[n]*S).sum(1)*ub[n][:,0]
    if n in WALLS:
        f=p[oo]*S[:,0]; d=np.abs(((C.Cf[st:st+k]-C.Cc[oo])*nn).sum(1));ut=u[oo]-(u[oo]*nn).sum(1)[:,None]*nn;f=f+(1e-6+nutb[n])/d*ut[:,0]*A
        x=C.Cf[st:st+k,0]
        for a,b in((-1,.14),(.14,1)):
            q=(x>a)&(x<b);print(n,a,b,'p',(p[oo]*S[:,0])[q].sum()*72e3,'v',((1e-6+nutb[n])/d*ut[:,0]*A)[q].sum()*72e3)
    np.add.at(R,oo,f)
R*=72e3;print('sum',R.sum(),'abs',np.abs(R).sum())
x=C.Cc[:,0];r=np.hypot(C.Cc[:,1],C.Cc[:,2])
i=np.argsort(-np.abs(R))[:15]
for j in i:print('%.4f %.4f %.3f'%(x[j],r[j],R[j]))
H,xe,re_=np.histogram2d(x,r,bins=[[-2,-.05,0,.03,.07,.14,.18,.2,.21,.25,.33,.6,4],[0,.06,.077,.0801,.0865,.1175,.13,2]],weights=R)
print(xe,re_);print(np.round(H,1))
