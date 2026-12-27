import sys,re,numpy as np
sys.path.insert(0,'/home/user/ring-jet/simulator/pumps');import duct as d
W=d.Path({});x0,x1=139.,241.
R='/home/user/cadwork/0af1/project/'
# points round the outline: angle on the bore, and the matching place on the slit sector (radius 0=pipe side 1=outer side, sideways 0..1)
i=np.arange(0,55.);a=np.degrees(d.ang());e=d.sector(0.,1.,1.)
pick=np.r_[0,4,8,11,13,15,17,20,24,27,30,34,37,39,41,43,46,50,54]
A=a[pick];Er=e[pick,0];Et=e[pick,1]
A=np.r_[A,-A[1:-1][::-1]];Er=np.r_[Er,Er[1:-1][::-1]];Et=np.r_[Et,-Et[1:-1][::-1]];n=len(A)
fl=lambda v,u='':'['+', '.join(f'{q:.4g}{u}' for q in v)+']'
sm=lambda x:float(d.sm((x-x0)/(x1-x0)))
common=f'''  // {n} points round each channel's outline. Every outline is a blend between the round bore (blend 0) and one sixth of the ring slot (blend 1).
  let turn_at = {fl(A,' deg')}
  let slot_up = {fl(Er)}
  let slot_side = {fl(Et)}
'''
def secs(names,xs,rin,rout,half):
    s=''
    for nm,x in zip(names,xs):s+=f'  sketch {nm} on yz({x:g} mm) {{ o = polygon(channel({sm(x):.4f}, {rin(x):.2f} mm, {rout(x):.2f} mm)) }}\n'
    return s
formula='''  let channel = formula(s, low, high, is: plot(i, from: 0, to: %d, count: %d, at: [
    -((1 - s) * sqrt((bore_d / 2 * sin(turn_at[i])) * (bore_d / 2 * sin(turn_at[i])) + (pump_r + bore_d / 2 * cos(turn_at[i])) * (pump_r + bore_d / 2 * cos(turn_at[i]))) + s * (low + (high - low) * slot_up[i])) * sin(ang + (1 - s) * atan2(bore_d / 2 * sin(turn_at[i]), pump_r + bore_d / 2 * cos(turn_at[i])) + s * slot_side[i] * ang),
    ((1 - s) * sqrt((bore_d / 2 * sin(turn_at[i])) * (bore_d / 2 * sin(turn_at[i])) + (pump_r + bore_d / 2 * cos(turn_at[i])) * (pump_r + bore_d / 2 * cos(turn_at[i]))) + s * (low + (high - low) * slot_up[i])) * cos(ang + (1 - s) * atan2(bore_d / 2 * sin(turn_at[i]), pump_r + bore_d / 2 * cos(turn_at[i])) + s * slot_side[i] * ang)
  ]))
'''%(n-1,n)
if __name__=="__main__":
    p=open('/home/user/ring-jet/model/project/pump_ring.part.txt').read()
    E1,E2=float(W.rin(x1)),float(W.rout(x1))
    p=re.sub(r'  param out_w.*\n','  param lip = 9 mm in 4..12 mm "How far the rounded mouth spreads"\n',p)
    a0=p.index('  // A water channel for each pump');b0=p.index('  // A step that the straightening')
    lipx=[0,.5,1.4,2.8,4.4,6.];q='  // A water channel for each pump: a rounded mouth like a trumpet, a round bore for the impeller, then a tail that fans out toward the ring slot.\n  // why: in the flow simulation this shape wastes about half the pump power of the plain oval mouth and outlet it replaces.\n  let ang = 360 deg / cells / 2\n  let mid = [-pump_r * sin(ang), pump_r * cos(ang)]\n'
    nm=[]
    for k,lx in enumerate(lipx):
        g=1-np.sqrt(max(0,1-(1-lx/6)**2));nm.append(f'm{k}')
        off=-.0 if k else 0
        q+=f'  sketch m{k} on yz(front + {lx:g} mm) {{ o = move(turn(ellipse(bore_d + {2*g:.4f} * lip, bore_d + {2*g:.4f} * lip_up), ang), by: mid) }}\n'
    q=q.replace('  sketch m0','  let lip_up = 0.75 mm\n  sketch m0',1)
    q+=f'  mouth = cut(loft: [{", ".join(nm)}])\n'
    q+='  sketch b on yz(front + 40 mm) { o = circle(d: bore_d, center: mid) }\n  bore = cut(b, depth: 36 mm)\n'
    q+=common+formula
    xs=[139.5,149,158,167,176,185.5];ns=[f'c{k}' for k in range(len(xs))]
    q+=secs(ns,xs,lambda x:E1 if sm(x)<=.03 else (81.25-(1-sm(x))*(98.9-17))/sm(x),lambda x:E2,0)+f'  outlet = cut(loft: [{", ".join(ns)}])\n\n'
    q=q.replace('polygon(channel(0.0001','scaled_first(channel(0.0001')
    import re as _r
    q=_r.sub(r'(sketch c0 on yz\(139\.5 mm\) \{ o = ).*','\\1move(turn(circle(d: bore_d - 0.3 mm), ang), by: mid) }',q)
    p=p[:a0]+q+p[b0:]
    open(R+'pump_ring.part.txt','w').write(p)
