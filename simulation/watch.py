import matplotlib;matplotlib.use("Agg");import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
BG="#fcfcfb";INK="#22303c";MUT="#5b6875";plt.rcParams.update({"font.family":"DejaVu Sans","figure.facecolor":BG,"savefig.facecolor":BG})
f,a=plt.subplots(figsize=(13,8.6));a.set_xlim(0,13);a.set_ylim(0,8.6);a.axis("off")
a.text(.3,8.2,"What could go wrong in the water, and what the design does about it",fontsize=16.5,weight="bold",color=INK)
R=[("Sealing","The motors are the waterproof kind and run wet, so there is no\nshaft seal to leak. The controllers stay dry in the box."),
("Heat","Water flows past every motor and cools it. Never run them\nin air for more than a few seconds."),
("Weed and sticks","48 slats, about 10 mm apart, guard the slit. Fine weed can still\nblock it. Reverse for a second to spit it out."),
("Fingers and hair","No open propeller, but the slats don't stop small fingers or hair.\nKeep clear whenever the battery is connected."),
("Bubbles on the blades","Tip speed is about 9 m/s. By my sums that is under the limit at\n300 mm deep. Too shallow, and it sucks air and loses push."),
("Salt water","Rinse in fresh water after each use and oil the bearings.\nUse stainless screws and tinned wire. Bearings are a wear part."),
("Fire","Fuse close to the battery. Charge the LiPo battery outside the\nboat, on something that won't burn, and never unattended."),
("Losing it, or falling in","Tie a safety line to the mount, and clip the kill switch lanyard\nto your wrist. Wear a life jacket.")]
for i,(h,t) in enumerate(R):
    x=.3+6.35*(i%2);y=6.15-1.95*(i//2)
    a.add_patch(FancyBboxPatch((x,y),6.05,1.65,boxstyle="round,pad=0,rounding_size=.12",fc="#eef4fb",ec="#c9dcf2",lw=1.2))
    a.text(x+.25,y+1.27,h,fontsize=13,weight="bold",color=INK,va="center");a.text(x+.25,y+.92,t,fontsize=9.6,color=INK,va="top",linespacing=1.4)
f.savefig("../out/watch-outs.png",dpi=120,bbox_inches="tight")
