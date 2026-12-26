"""Words, presets and picture list for the page. Writes content.json."""
import json,os
H=os.path.dirname(os.path.abspath(__file__));g=lambda n:{k:v for k,v in json.load(open(H+f"/../results/runs/{n}_u0.json"))['p'].items()}
C=dict(
title="A slimmer ring nearly matches a plain jet, but doesn’t beat it",
intro="Move the sliders to reshape the motor. Every figure is set against a plain jet using the same power.",
flowh="What the water does",
trust=[dict(h="From flow simulation",l=["Push and water power for 48 shapes, standing still and moving, 124 runs","The best three and the first design checked again in 3D, with six separate pumps","Between the runs, the page fills the gaps with a fitted curve. The shaded band on the chart shows how sure it is"]),
dict(h="Assumed",l=["Pumps and motors turn 37% of battery power into moving water, and the pump housings then lose some of it","Weight: surface area times a set wall thickness, plus half a kilo of motors","The plain jet is one straight tube, always given its best nozzle size. On water power it is scaled up to the ring’s width by calculation"]),
dict(h="Not tested",l=["Nothing has been built or put in water","Spinning blades, intake grilles, the mount and the boat’s own drag are left out","Slits narrower than 6 mm, and more than six pumps"])],
pics=[dict(t="First design",c="The slit jet hugs the tail and drags some water through the middle.",f="first.jpg"),dict(t="Best while moving",c="Smaller and narrower, with a short tail. A faster jet and far less drag.",f="best_speed.jpg"),dict(t="Plain jet",c="The one to beat. One tube, one nozzle, half the weight.",f="plain.jpg"),
dict(t="Long flared tail",c="Looks right, works badly. Water stalls in the middle and turns back on itself.",f="mix.jpg"),dict(t="Inlet behind the slit",c="The pumps swallow their own jet. Water goes round in a circle and pushes nothing.",f="recirc.jpg"),dict(t="Inlet in the side wall",c="Works, but the turn into the pumps costs power.",f="out70.jpg"),dict(t="Two slits in a row",c="No better than one, and heavier.",f="twin.jpg")],
presets=[dict(t="First design",p={}),dict(t="Best moving",p=g("best_speed")),dict(t="Best standing still",p=g("best_still")),dict(t="Best for its weight",p=g("best_light")),dict(t="Long flared tail",p=g("mix")),dict(t="Wide slit",p=g("wide1")),dict(t="Inlet in the wall",p=g("out70")),dict(t="Inlet inside the tube",p=g("bore60"))],
lim=dict(Rin=[60,98],rt=[50,96],s=[6,30],Lm=[0,400],fl=[-2,4],an=[40,115],kt=[2.6,6],gap=[18,34]),
names=dict(base="First design",s6="Thin slit, 6 mm",s20="Slit 20 mm",s30="Slit 30 mm",L0="No tail",L60="Short tail",L300="Long tail",in96="Wide front",th60="Narrow throat",vent="Throat, then opens",flare="Flared tail",kt6="Gentle outside taper",an110="Long nose",gap34="Big inlet opening",out70="Inlet in wall, forward",out200="Inlet in wall, back",bore60="Inlet inside tube",t20="No tail, 20 mm slit",t30="No tail, 30 mm slit",t30f="No tail, 30 mm, smooth outside",mix="Long flared tail",s20L="20 mm slit, long flare",combo1="Mixed ideas 1",combo2="Mixed ideas 2",small="Small tube",big="Big tube",pod30="Plain jet, 60 mm",pod38="Plain jet, 77 mm",pod45="Plain jet, 90 mm",pod50="Plain jet, 100 mm",twin="Two slits",recirc="Inlet behind the slit",new1="Refined 1",new2="Refined 2",new3="Refined 3",new4="Refined 4, large",new5="Refined 5",wide1="Wide slit, wide tube",wide2="Wide slit, no tail",best_still="Best standing still",best_speed="Best moving",best_light="Best for its weight",**{f"rnd{i}":f"Random mix {i+1}" for i in range(6)}))
# 3D checks, put on 350 W: the 2D figure from the page's model, corrected by how far push and power moved in 3D (pump housing loss is simulated in 3D, assumed in 2D)
import glob,subprocess
js="const M=require('%s/model.js'),F=require('%s/../results/fit.json');M.setFit(F);const q=JSON.parse(process.argv[1]);console.log(JSON.stringify(q.map(r=>M.run(r[0],r[1],r[2],'battery').T)))"%(H,H)
run=lambda l:json.loads(subprocess.check_output(["node","-e",js,json.dumps(l)]));C["r3d"]=[];C["d3h"]=C["d3p"]="";D={}
for f in glob.glob(H+"/../results/runs3d/*.json"):
    r=json.load(open(f));n,u=os.path.basename(f)[:-5].rsplit("_u",1);kp=r["Pw"]/(r["two_d"]["Pw"]+46.7);D[n,u]=(r["T"]/r["two_d"]["T"],kp,run([[r["p"],r["U"] if u!="0" else 0,350/kp]])[0]*r["T"]/r["two_d"]["T"])
if len(D)==8:
    for u,g in(("0","Standing still"),("100","At 3.6 km/h (1 m/s)")):
        pj=max(run([[dict(kind="pod",rn=r),int(u)/100,350] for r in range(30,51)]))
        for n,t in(("best_still","Best standing still"),("best_speed","Best moving"),("best_light","Best for its weight"),("base","First design")):C["r3d"].append(dict(g=g,n=t,v=D[n,u][2],c="--first" if n=="base" else "--you"))
        C["r3d"].append(dict(g=g,n="Plain jet",v=pj,c="--jet"))
print({k:[round(x,2) for x in v] for k,v in D.items()})
json.dump(C,open(H+"/content.json","w"),ensure_ascii=False,indent=1)
