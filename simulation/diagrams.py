import matplotlib;matplotlib.use("Agg");import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch,Circle,Rectangle,Polygon,Arc
BG="#fcfcfb";INK="#22303c";MUT="#5b6875";BL="#257de0";OR="#f47230";AQ="#00b894";LB="#e8f1fc";LO="#fdeee6";LA="#e2f7f1";G="#eef0f2"
plt.rcParams.update({"font.family":"DejaVu Sans","figure.facecolor":BG,"savefig.facecolor":BG})
def box(a,x,y,w,h,t,sub="",fc=G,ec=MUT,fs=11):
    a.add_patch(FancyBboxPatch((x,y),w,h,boxstyle="round,pad=0,rounding_size=.12",fc=fc,ec=ec,lw=1.4))
    a.text(x+w/2,y+h/2+(.17 if sub else 0),t,ha="center",va="center",fontsize=fs,color=INK,weight="bold");
    if sub:a.text(x+w/2,y+h/2-.24,sub,ha="center",va="center",fontsize=8.8,color=MUT)
def ln(a,p,c,lw=2.4,arr=False,ls="-"):
    a.plot(*zip(*p),color=c,lw=lw,solid_capstyle="round",ls=ls,zorder=1)
    if arr:a.annotate("",p[-1],p[-2],arrowprops=dict(arrowstyle="-|>",color=c,lw=lw))
f,a=plt.subplots(figsize=(13,8.6));a.set_xlim(0,13);a.set_ylim(0,8.6);a.axis("off")
a.text(.3,8.2,"How it is wired",fontsize=17,weight="bold",color=INK)
a.text(.3,7.82,"Orange carries the power. Blue carries the throttle signal. Green is three wires to each motor.",fontsize=10.5,color=MUT)
a.add_patch(Rectangle((3.55,1.0),6.2,6.45,fc="#f6f8fa",ec=MUT,ls="--",lw=1.3));a.text(3.7,7.15,"Sealed box: dry, above the water",fontsize=10,color=MUT)
a.add_patch(Rectangle((10.55,1.0),2.2,6.45,fc="#e6f4fb",ec="#9cc9e6",lw=1.3));a.text(11.65,7.15,"In the motor, underwater",ha="center",fontsize=9.5,color=MUT)
box(a,.3,5.1,2.1,.95,"Battery","22.2 V, 5200 mAh",LO,OR);box(a,.3,3.55,2.1,.95,"40 A fuse","within 200 mm of it",LO,OR);box(a,.3,2.0,2.1,.95,"Master switch","off = all dead",LO,OR)
ln(a,[(1.35,5.1),(1.35,4.5)],OR);ln(a,[(1.35,3.55),(1.35,2.95)],OR);ln(a,[(2.4,2.47),(3.95,2.47)],OR,3)
box(a,3.95,1.35,1.35,5.05,"Fuse\nblock","",LO,OR);a.text(4.62,3.35,"six 15 A\nfuses, one\nper motor",ha="center",va="center",fontsize=8.8,color=MUT)
for i in range(6):
    y=5.75-i*.86
    box(a,7.35,y,1.75,.62,f"ESC {i+1}","",G);ln(a,[(5.3,y+.44),(7.35,y+.44)],OR,2)
    ln(a,[(9.1,y+.31),(10.9,y+.31)],AQ,3.4);a.add_patch(Circle((11.65,y+.31),.33,fc=LA,ec=AQ,lw=1.6));a.text(11.65,y+.31,f"M{i+1}",ha="center",va="center",fontsize=9.5,weight="bold",color=INK);ln(a,[(10.9,y+.31),(11.32,y+.31)],AQ,3.4)
    ln(a,[(6.75,y+.16),(7.35,y+.16)],BL,1.8)
ln(a,[(6.75,1.05+.41),(6.75,5.91)],BL,1.8)
box(a,3.95,.12,1.75,.72,"5 V regulator","",LB,BL,9.5);box(a,6.35,.12,1.5,.72,"Throttle knob","",LB,BL,9.5);box(a,8.5,.12,2.1,.72,"Lanyard kill switch","",LB,BL,9.5)
ln(a,[(4.62,1.35),(4.62,.84)],OR,1.6);ln(a,[(5.7,.48),(6.35,.48)],BL,1.8);ln(a,[(7.85,.48),(8.5,.48)],BL,1.8);ln(a,[(9.45,.84),(9.45,1.22),(6.75,1.22),(6.75,1.5)],BL,1.8)
a.text(10.75,.62,"Pull the lanyard and the signal stops.\nCheck on the bench that every ESC\nthen stops its motor.",fontsize=8.6,color=INK,va="center")
a.text(.3,1.35,"ESC = electronic speed\ncontroller. It feeds the\nmotor's coils in turn.",fontsize=9,color=MUT,va="top")
f.savefig("../out/wiring.png",dpi=120,bbox_inches="tight");plt.close(f)

f,a=plt.subplots(figsize=(13,8.6));a.set_xlim(0,13);a.set_ylim(0,8.6);a.axis("off");a.set_aspect("equal")
a.text(.3,8.2,"The one-pump test: does the ring push harder than a plain jet?",fontsize=17,weight="bold",color=INK)
a.add_patch(Rectangle((.5,.55),7.2,2.75,fc="#d9eefb",ec="none"));a.plot([.5,.5,7.7,7.7],[3.7,.55,.55,3.7],color=INK,lw=2.5)
a.text(.7,.75,"Tub or wheelie bin, water at least 300 mm deep",fontsize=9.5,color=MUT)
a.plot([4.4,4.4],[1.55,7.2],color="#b9c2ca",lw=11,solid_capstyle="butt",zorder=3);a.text(4.65,5.6,"DN40 pipe, 1 m",fontsize=10,color=INK)
a.plot([.2,8.0],[4.35,4.35],color="#a77f55",lw=9,zorder=2);a.add_patch(Circle((4.4,4.35),.15,fc="white",ec=INK,lw=2,zorder=5));a.text(4.7,4.6,"Hinge bolt, halfway up the pipe",fontsize=10,color=INK)
a.text(.25,4.62,"Plank across the top",fontsize=9.5,color=MUT)
# ring head horizontal jet to the right -> thrust left
a.add_patch(Rectangle((2.9,1.45),1.35,.56,fc="#e8e8e8",ec=MUT,zorder=3));a.add_patch(Polygon([(3.85,1.25),(4.95,1.25),(5.25,1.43),(6.2,1.43),(6.2,2.03),(5.25,2.03),(4.95,2.2),(3.85,2.2)],fc=BL,ec="none",zorder=4))
a.annotate("",(7.5,1.73),(6.3,1.73),arrowprops=dict(arrowstyle="-|>",color=AQ,lw=3));a.text(6.35,2.05,"Jet",fontsize=10,color=INK)
a.annotate("",(1.9,1.73),(2.8,1.73),arrowprops=dict(arrowstyle="-|>",color=OR,lw=4));a.text(.75,2.0,"Push at the bottom",fontsize=10,color=INK,weight="bold")
a.add_patch(FancyBboxPatch((3.95,2.62),.9,.62,boxstyle="round,pad=0,rounding_size=.08",fc=OR,ec="none",zorder=4));a.text(4.4,2.93,"Pump",ha="center",va="center",fontsize=9.5,color="white",weight="bold",zorder=5)
a.plot([3.95,3.55,3.55,4.0],[2.93,2.93,2.35,2.2],color=INK,lw=5,zorder=3);a.text(5.0,2.93,"Strap the pump to the pipe,\nso it all swings together",fontsize=8.8,color=INK,va="center")
a.plot([4.4,1.75],[7.0,7.0],color=INK,lw=1.6);a.add_patch(FancyBboxPatch((.8,6.72),.95,.56,boxstyle="round,pad=0,rounding_size=.1",fc=LB,ec=BL,lw=1.6));a.text(1.27,7.0,"Scale",ha="center",va="center",fontsize=10,weight="bold",color=INK)
a.plot([.45,.8],[7,7],color=INK,lw=1.6);a.text(.8,6.35,"Luggage scale tied to a fixed point.\nThe top moves right and pulls on it.",fontsize=9.3,color=MUT,va="top")
a.annotate("",(5.4,7.0),(4.6,7.0),arrowprops=dict(arrowstyle="-|>",color=OR,lw=3))
x=8.35
a.text(x,7.35,"What to do",fontsize=13,weight="bold",color=INK)
S=["Fit the ring head. Zero the scale with the pump off.","Run the pump, read the scale after 20 seconds.\nDo it five times.","Swap to the plain nozzle. Same again.","Block the open end of the ring's pipe for a third\nreading: the same jet with no centre flow.","Write down the battery volts each time."]
y=6.95
for i,t in enumerate(S,1):
    a.text(x,y,f"{i}.",fontsize=10.3,color=BL,weight="bold",va="top");a.text(x+.3,y,t,fontsize=10.3,color=INK,va="top");y-=.36+.27*t.count("\n")+.1
y-=.15;a.text(x,y,"What I expect (worked out by hand)",fontsize=13,weight="bold",color=INK,va="top");y-=.45
for n,v,c in(("Plain nozzle","340 to 370 g",OR),("Ring","360 to 470 g",BL)):
    a.add_patch(Rectangle((x,y-.24),.2,.2,fc=c));a.text(x+.32,y-.14,n,fontsize=11,color=INK,va="center");a.text(x+2.0,y-.14,v,fontsize=11,weight="bold",color=INK,va="center");y-=.38
a.text(x,y-.05,"Equal arms, so the scale reads the push directly.",fontsize=9,color=MUT,va="top");y-=.45
a.text(x,y,"How to read the result",fontsize=13,weight="bold",color=INK,va="top");y-=.42
a.text(x,y,"Ring up to 25% ahead: as expected for a thin, fast jet.\nThat gain fades with the big, slow jet a boat needs.\nMore than 25% ahead: better than my sums, so send\nme the numbers and I'll rework the full motor.\nBehind: check the slit is even and nothing leaks.",fontsize=10.3,color=INK,va="top",linespacing=1.35)
f.savefig("../out/thrust-test.png",dpi=120,bbox_inches="tight")
