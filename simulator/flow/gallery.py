"""Flow pictures for the page. usage: gallery.py RUNDIR OUTDIR name=file [name=file...]"""
import sys,os;import matplotlib;matplotlib.use("Agg");import matplotlib.pyplot as plt
from flowpic import panel
R,O=sys.argv[1:3];os.makedirs(O,exist_ok=True)
for a in sys.argv[3:]:
    n,f=a.split("=");g,ax=plt.subplots(figsize=(9,4.5));g.subplots_adjust(0,0,1,1);panel(ax,f"{R}/{n}",-110,790,4.6,225)
    g.savefig(f"{O}/{f}.png",dpi=130,facecolor="#071a2b");plt.close(g)
    from PIL import Image
    Image.open(f"{O}/{f}.png").convert("RGB").save(f"{O}/{f}.jpg",quality=82,optimize=True);os.remove(f"{O}/{f}.png")
