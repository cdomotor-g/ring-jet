import re,numpy as np
S='/home/user/ring-jet/model/project/';R='/home/user/cadwork/0af1/project/'
p=open(S+'impeller.part.txt').read()
a=p.index('  let third =');b=p.index('  param nose')
p=p[:a]+'''  let span = long - 1 mm
  let wrap_at = formula(x, is: 360 deg * x * (1 / lead_in + (1 / lead_out - 1 / lead_in) * x / (2 * span)))

'''+p[b:]
a=p.index('  // Three screw-shaped');b=p.index('  blades = spin(')
xs=[0,.3,.9,1.8,3,4.6667,7,9.3333,11,12.2,13.1,13.7,14]
e=lambda x:min(1,.35+.65*np.sqrt(min(x,14-x)/3)) if min(x,14-x)<3 else 1
q='''  // Three screw-shaped blades, thick at the root, with thin rounded front and back edges.
  // why: in the flow simulation the thin edges raise the share of shaft power that becomes moving water from about half to about 64%.
  param root_t = 4.2 mm in 3..5 mm "Blade thickness at the root"
  param tip_t = 2.6 mm in 2..4 mm "Blade thickness at the tip"
  let slab = formula(thin, tip, is: polygon([[-root_t / 2 * thin, hub_d / 2 - 2 mm], [root_t / 2 * thin, hub_d / 2 - 2 mm], [tip_t / 2 * thin, tip], [-tip_t / 2 * thin, tip]]))
'''
n=[]
for k,x in enumerate(xs):
    n.append(f'b{k}');sw=max(0,1-3*x/14)
    q+=f'  sketch b{k} on yz(0.5 mm + span * {x/14:.4f}) {{ blade = turn(slab({e(x):.3f}, tip_d / 2'+(f' - sweep * {sw:.3f}' if sw>1e-3 else '')+f'), wrap_at(span * {x/14:.4f})) }}\n'
q+=f'  blade = loft([{", ".join(n)}])\n'
open(R+'impeller.part.txt','w').write(p[:a]+q+p[b:])
s=open(S+'stator.part.txt').read()
from scipy.interpolate import PchipInterpolator as I
f=I([0,5,10,15],[0,-11,-17,-19]);ev=lambda x:min(1,.5+.5*np.sqrt(min(x,15-x)/4)) if min(x,15-x)<4 else 1
a=s.index('  // Five curved');b=s.index('  vanes = spin(')
q='''  // Five curved vanes take the spin out of the water, so its energy becomes pressure. Their edges are thin and rounded.
  param vane_t = 1.6 mm in 1.2..2.4 mm "Vane thickness"
  let foil = formula(thin, is: polygon([[-vane_t / 2 * thin, hub_d / 2 - 2 mm], [vane_t / 2 * thin, hub_d / 2 - 2 mm], [vane_t / 2 * thin, bore_d / 2 + 0.4 mm], [-vane_t / 2 * thin, bore_d / 2 + 0.4 mm]]))
'''
n=[]
for k,x in enumerate([0,.4,1.2,2.4,4,6.5,8.75,11,12.6,13.8,14.6,15]):
    n.append(f'v{k}');q+=f'  sketch v{k} on yz(long * {x/15:.4f}) {{ vane = turn(foil({ev(x):.3f}), {float(f(x)):.2f} deg) }}\n'
q+=f'  vane = loft([{", ".join(n)}])\n'
open(R+'stator.part.txt','w').write(s[:a]+q+s[b:])
