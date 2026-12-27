"""Flow pictures for the page. usage: gallery.py RUNDIR OUTDIR name=file [name=file...]"""
import sys,os
from flowpic import panel
R,O=sys.argv[1:3];os.makedirs(O,exist_ok=True)
for a in sys.argv[3:]:n,f=a.split("=");panel(f"{R}/{n}").save(f"{O}/{f}.jpg",quality=82,optimize=True)
