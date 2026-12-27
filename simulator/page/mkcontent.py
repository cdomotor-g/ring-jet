"""Words, presets and picture list for the page. Writes content.json."""
import json,os
H=os.path.dirname(os.path.abspath(__file__));g=lambda n:{k:v for k,v in json.load(open(H+f"/../results/runs/{n}_u0.json"))['p'].items()}
C=dict(
title="Ring-jet simulator",
intro="Reshape the motor and see what it does to the push. Every figure is set against a plain jet on the same power, and so far the plain jet leads.",
flowh="Every flow picture",
trust=[dict(h="From flow simulation",l=["Push and water power for 48 shapes, standing still and moving, 124 runs","Pump mouths: 12 shapes on one pump in 3D, then the best ones in the full six-pump ring. Finer runs agree the new one wastes about half","Spinning blades: three blade shapes at up to three speeds each. The new blades pass on 60% of what the motor shaft gives them","The plain jet with its own smooth mouth, three nozzle sizes","Between the runs, the page fills the gaps with a fitted curve. The shaded band on the chart shows how sure it is"]),
dict(h="Assumed or filled in",l=["Two of the pump mouths were run on one pump only, so their loss in the full ring is filled in from the ones run both ways","The motor speed shown is filled in between the blade runs","Motors and speed controllers pass on 71% of the battery power, unless you move that slider. With the new blades, that makes 43% overall","Weight: surface area times a set wall thickness, plus half a kilo of motors","The plain jet is one straight tube, always given its best nozzle size. On water power it is scaled up to the ring’s width by calculation"]),
dict(h="Not tested",l=["Nothing has been built or put in water","Intake grilles, the motor holders, the mount and the boat’s own drag are left out","Slits narrower than 6 mm, and more than six pumps","The live water is a rough picture for looking at. No push figure uses it"])],
pics=[dict(t="Pump mouths, old and new",c="The old mouths let the water tear off the walls, the dark blue patches. The new ones fan out like a fishtail and waste half as much.",f="mouth_flow.jpg"),dict(t="First design",c="The slit jet hugs the tail and drags some water through the middle.",f="first.jpg"),dict(t="Best while moving",c="Smaller and narrower, with a short tail. A faster jet and far less drag.",f="best_speed.jpg"),dict(t="Plain jet",c="The one to beat. One tube, one nozzle, half the weight.",f="plain.jpg"),
dict(t="Long flared tail",c="Looks right, works badly. Water stalls in the middle and turns back on itself.",f="mix.jpg"),dict(t="Inlet behind the slit",c="The pumps swallow their own jet. Water goes round in a circle and pushes nothing.",f="recirc.jpg"),dict(t="Inlet in the side wall",c="Works, but the turn into the pumps costs power.",f="out70.jpg"),dict(t="Two slits in a row",c="No better than one, and heavier.",f="twin.jpg"),
dict(t="Pump mouth shapes, old and new",c="The green walls steer each pump’s water. The new ones curve, so it spreads like a fishtail into the slit.",f="mouth_shape.jpg"),dict(t="First design, full 3D",c="Cut through two of the six pumps, standing still, with the old pump mouths. Here darker blue is faster.",f="first_3d.jpg"),dict(t="The very first run",c="A slice of the first design with the paths the water takes. Here darker blue is faster.",f="first_look.jpg")],
presets=[dict(t="First design",p={}),dict(t="Best moving",p=g("best_speed")),dict(t="Best standing still",p=g("best_still")),dict(t="Best for its weight",p=g("best_light")),dict(t="Long flared tail",p=g("mix")),dict(t="Wide slit",p=g("wide1")),dict(t="Inlet in the wall",p=g("out70")),dict(t="Inlet inside the tube",p=g("bore60"))],
lim=dict(Rin=[60,98],rt=[50,96],s=[6,30],Lm=[0,400],fl=[-2,4],an=[40,115],kt=[2.6,6],gap=[18,34]),
names=dict(base="First design",s6="Thin slit, 6 mm",s20="Slit 20 mm",s30="Slit 30 mm",L0="No tail",L60="Short tail",L300="Long tail",in96="Wide front",th60="Narrow throat",vent="Throat, then opens",flare="Flared tail",kt6="Gentle outside taper",an110="Long nose",gap34="Big inlet opening",out70="Inlet in wall, forward",out200="Inlet in wall, back",bore60="Inlet inside tube",t20="No tail, 20 mm slit",t30="No tail, 30 mm slit",t30f="No tail, 30 mm, smooth outside",mix="Long flared tail",s20L="20 mm slit, long flare",combo1="Mixed ideas 1",combo2="Mixed ideas 2",small="Small tube",big="Big tube",pod30="Plain jet, 60 mm",pod38="Plain jet, 77 mm",pod45="Plain jet, 90 mm",pod50="Plain jet, 100 mm",twin="Two slits",recirc="Inlet behind the slit",new1="Refined 1",new2="Refined 2",new3="Refined 3",new4="Refined 4, large",new5="Refined 5",wide1="Wide slit, wide tube",wide2="Wide slit, no tail",best_still="Best standing still",best_speed="Best moving",best_light="Best for its weight",**{f"rnd{i}":f"Random mix {i+1}" for i in range(6)}))
# before and after, on 350 W straight from the 3D runs: push/flow^2 and power/flow^3 taken as straight lines in speed/flow between the two speeds run
C["r3d"]=[];C["d3h"]=C["d3p"]="";R=H+"/../results/pumps/";MOT=.71
def run(k,n):r=json.load(open(R+f"{k}/{n}.json"));return r["U"],(r["T"]+r["far"])/2 if k=="ring" else r["T"],r["Pw"]
def at350(lo,hi,U,eta):
    (a,T0,P0),(b,T1,P1)=lo,hi;q=1.
    for _ in range(60):z=(U/q-a)/(b-a);q=(350*eta/(P0+(P1-P0)*z))**(1/3)
    return(T0+(T1-T0)*z)*q*q
OLD=.51*MOT;NEW=.605*MOT;have=lambda *n:all(os.path.exists(R+"ring/"+x+".json") for x in n)      # blade efficiency: first printed blades, new blades
if have("fish_b0","fish_b1","drawn_b0"):
    b0,b1,d0=run("ring","fish_b0"),run("ring","fish_b1"),run("ring","drawn_b0");d1=(1.,b1[1]*d0[1]/b0[1],b1[2]+d0[2]-b0[2])   # old mouth while moving: not run, same extra loss as standing still
    rows=[("First design, before",d0,d1,OLD,"--first"),("First design, now",b0,b1,NEW,"--you")]
    if have("fish_m0","fish_m1"):rows.append(("Best ring, now",run("ring","fish_m0"),run("ring","fish_m1"),NEW,"--you"))
    tubes=[(run("tube",t),run("tube",t+"m")) for t in("t140","t155","t170")]
    for U,g in((0,"Standing still"),(1,"At 3.6 km/h (1 m/s)")):
        for n,l,h,e,c in rows:C["r3d"].append(dict(g=g,n=n,v=at350(l,h,U,e),c=c))
        C["r3d"].append(dict(g=g,n="Plain jet, now",v=max(at350(l,h,U,NEW) for l,h in tubes),c="--jet"))
    C["d3h"]="What the new mouths and blades did";C["d3p"]="Push on 350 W from the battery, straight from the 3D runs. The first design’s old push while moving is part estimate."
C["d3p"]+=" The live figures at the top come from a fitted curve, which reads about 3 N lower for the best ring while moving."
# pump choices: only what was run. loss = watts lost in the pump passages of the full ring at 17.7 L/s
J=lambda f:json.load(open(R+f));wst=lambda n:J(f"mouths/{n}.json")["waste"];SM={q["n"]:q for q in J("summary.json")}
lo,hi=(wst("r9_fish"),SM["fish_b0"]["loss"]),(wst("drawn"),SM["drawn_b0"]["loss"]);fill=lambda n:round(52+(wst(n)-lo[0])*(hi[1]-lo[1])/(hi[0]-lo[0]))   # one-pump result carried over to the ring
C["mouths"]=[dict(k="fish",t="Fishtail",loss=52,c="The one in the print files. Run in the full ring."),
dict(k="pier",t="Fishtail with dividers",loss=round(sum(SM["pier_"+x]["loss"] for x in("b0","b1","m0","m1"))/4),c="Run in the full ring. Level with the fishtail, and harder to print."),
dict(k="div",t="Dividers, plain outlet",loss=fill("pier"),c="Run on one pump. The loss in the ring is filled in."),
dict(k="lip",t="Rounded lip, plain outlet",loss=fill("r9_blunt"),c="Run on one pump. The loss in the ring is filled in."),
dict(k="old",t="First printed",loss=round(SM["drawn_b0"]["loss"]),c="Run in the full ring, standing still only.")]
b=lambda n,e=None:dict(rpm=int(J(f"blades/{n}.json")["rpm"]),eff=e or round(J(f"blades/{n}.json")["eff"],3),dp=round(J(f"blades/{n}.json")["water"]/J(f"blades/{n}.json")["Q"]))
C["blades"]=[dict(k="new",t="New, thin edges",runs=[b("A57",.605),b("A",.64)]),dict(k="steep",t="New, steeper",runs=[b("B")]),dict(k="old",t="First printed",runs=[b("s6500"),b("s8000")],low=b("s5000",0))]
for q in C["r3d"]:print(q["g"][:9],q["n"],round(q["v"],1))
print([(m["t"],m["loss"]) for m in C["mouths"]],C["blades"])
json.dump(C,open(H+"/content.json","w"),ensure_ascii=False,indent=1)
