import sys,re;sys.argv=['x'];exec(open('/tmp/mkparts.py').read().split('if __name__')[0])
p=open('/home/user/ring-jet/model/project/nozzle.part.txt').read()
E1,E2=float(W.rin(x1)),float(W.rout(x1))
# the pipe's outside is 80.15 to x=215 and 77.5 at x=245. Keep the channel's roof the simulated height above it.
xs=[184.5,196,208,220,230,236]
roof=lambda x:float(d.outline(W,"r9","fish")[0](x)[0,0])
pipe=lambda x:np.interp(x,[215,245],[80.15,77.5])
flo=lambda x:float(d.outline(W,"r9","fish")[0](x)[-1,0])
0 and print([(x,round(roof(x),2),round(pipe(x),2),round(roof(x)-flo(x),2)) for x in xs+[241]])
hi=round(pipe(236)+ (roof(236)-flo(236)),2)
side=f'''  // Rides on the pipe, with six channels that carry on the pump ring's fishtails and melt together at the ring slot. Behind it, the mixing tube drags the middle water along.
  param pipe_gap = 0.3 mm in 0.1..0.6 mm "Gap round the inner pipe"
  sketch side on xz {{
    shape = path([185.00 mm, 80.15 mm + pipe_gap], line([215.00 mm, 80.15 mm + pipe_gap]), line([231.00 mm, 78.74 mm + pipe_gap]), line([231.00 mm, {hi-.0:.2f} mm + 0.35 mm]), line([245.00 mm, 89.50 mm]), line([365.00 mm, 89.50 mm])'''
k=p.index(', line([365.00 mm, 91.10 mm])')
end=p.index('\n  body = revolve(side, axis: x)')
head=p[:p.index('  // Squeezes')]
mid=p[k:end].replace(', line([185.00 mm, 117.4 mm]))','  , line([185.00 mm, 117.4 mm]))'.replace('  ,',','))
q='  param cells: count = 6 in 6..6 "Channels, one for each pump"\n'
s=head+q+'\n'+side+mid+'\n  body = revolve(side, axis: x)\n\n'
s+='  // why: these carry on from the outlets of the pump ring, so change both together. The pipe is their floor.\n'
ns=[f'c{j}' for j in range(len(xs))]
# floor 1.5 mm below the pipe's surface, so the pipe itself is the floor
E=lambda x:0
def lowhigh(x):
    # solve end-sector radii so that the blend gives roof = pipe+height and floor = pipe-1.5
    s_=sm(x);ri=98.9-17;ro=98.9+17;f=min(flo(x),pipe(x)-.6);r=pipe(x)+roof(x)-flo(x) if x>200 else roof(x)
    return (f-(1-s_)*ri)/s_,(r-(1-s_)*ro)/s_
K=[0,4,8,11,13,15,17,20,24,27]
F=d.outline(W,"r9","fish")[0]
for nm,x in zip(ns,xs):
    o=F(x);up=0 if x<186 else pipe(x)-flo(x) if pipe(x)>flo(x) else 0;j=int(np.argmax(o[:,1]));tm=o[j,1]
    ks=np.linspace(0,j,12).round().astype(int);hf=[(o[k,0]+up,o[k,1]) for k in ks]+[(pipe(x)-1.2,tm*q) for q in(1,.66,.33,0)]
    pts=hf+[(r,-t) for r,t in hf[1:-1][::-1]];A0=np.radians(30)
    s+=f'  sketch {nm} on yz({x:g} mm) {{ o = polygon(['+', '.join(f'[{-r*np.sin(t+A0):.2f} mm, {r*np.cos(t+A0):.2f} mm]' for r,t in pts)+']) }\n'
s+=f'  channel_cut = cut(loft: [{", ".join(ns)}])\n  channels = spin(channel_cut, count: cells, about: x)\n'
s+=p[end+len('\n  body = revolve(side, axis: x)\n'):]
open(R+'nozzle.part.txt','w').write(s)
