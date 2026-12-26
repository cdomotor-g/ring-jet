import numpy as np,matplotlib;matplotlib.use("Agg");import matplotlib.pyplot as plt
from compare import at,R,J
S="#fcfcfb";INK="#0b0b0b";SEC="#52514e";GR="#e4e3df";BL="#257de0";OR="#f47230"
plt.rcParams["font.family"]="DejaVu Sans"
f=plt.figure(figsize=(11,6.4),facecolor=S);a=f.add_axes([.08,.13,.76,.66]);a.set_facecolor(S)
V=np.linspace(.1,1.25,24);r=np.array([at(R,86.3,v)[0] for v in V]);j=np.array([at(J,86.3,v)[0] for v in V])
a.plot(V*3.6,j/9.81,color=OR,lw=2.4);a.plot(V*3.6,r/9.81,color=BL,lw=2.4)
for v in(.1,1.0):
    for d,c in((J,OR),(R,BL)):a.plot(v*3.6,at(d,86.3,v)[0]/9.81,"o",ms=8,mfc=c,mec=S,mew=2)
a.text(4.62,j[-1]/9.81,"Plain jets\n(no centre flow)",va="center",fontsize=11.5,color=INK);a.text(4.62,r[-1]/9.81,"Ring jet",va="center",fontsize=11.5,color=INK)
a.set_ylim(0,5.5);a.set_xlim(0,4.55);a.set_xlabel("Boat speed, km/h",color=SEC,fontsize=11);a.set_ylabel("Push, kg",color=SEC,fontsize=11);a.grid(axis="y",color=GR,lw=.8);a.set_axisbelow(True)
for s in("top","right","left"):a.spines[s].set_visible(False)
a.spines["bottom"].set_color("#b8b7b2");a.tick_params(colors=SEC,length=0)
for v,(d1,d2) in((.1,(R,J)),(1.0,(R,J))):
    x,y=at(d1,86.3,v)[0]/9.81,at(d2,86.3,v)[0]/9.81;print(v,x,y)
    if v==1:a.annotate(f"{y:.1f}",(3.6,y),(0,9),textcoords="offset points",ha="center",fontsize=11,color=INK);a.annotate(f"{x:.1f}",(3.6,x),(0,-18),textcoords="offset points",ha="center",fontsize=11,color=INK)
    else:a.annotate("4.8 and 4.7",(.36,x),(0,10),textcoords="offset points",ha="center",fontsize=11,color=INK)
f.text(.03,.93,"Same power, same push at rest. Moving, the ring falls behind",fontsize=16,weight="bold",color=INK)
f.text(.03,.875,"Push from the same water power (86 W), ring jet against plain backward jets. Flow simulation of a slice, not measured.",fontsize=10.8,color=SEC)
f.text(.03,.02,"Dots: speeds 0.1 and 1 m/s. Lines: fitted through runs at 0.1, 1 and 1.5 m/s.",fontsize=9.5,color=SEC)
f.savefig("../out/push-vs-speed.png",dpi=120,facecolor=S)
