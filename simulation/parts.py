from openpyxl import Workbook
from openpyxl.styles import Font,PatternFill,Alignment,Border,Side
from openpyxl.utils import get_column_letter as L
Q="Quoted";E="Estimate"
A,B,C="1 Test rig","2 One motor","3 Full motor"
R=[
(A,"Rule 1100 GPH 12 V bilge pump (small boat pump)",1,119.99,"AUD",Q,"BCF","https://www.bcf.com.au/p/rule-bilge-pump-12v-1100gph/552412.html","Outlet fits 28 mm (1 1/8 in) hose. The 500 GPH pump at A$64.99 also works but pushes about half as hard."),
(A,"DN50 PVC drain pipe, 3 m",1,31.28,"AUD",Q,"Bunnings","https://www.bunnings.com.au/holman-50mm-x-3m-pvc-dwv-pipe_p4770351","The ring head slides on its end. Needs about 250 mm; the rest is spare."),
(A,"DN40 PVC drain pipe, 1 m",1,9.50,"AUD",Q,"Bunnings","https://www.bunnings.com.au/holman-40mm-x-1m-pvc-dwv-pipe_p4770086","The swinging test pole."),
(A,"Luggage scale, 50 kg, 10 g steps",1,19.95,"AUD",Q,"Jaycar","https://jaycar.com.au/p/QM7231","Measures the push."),
(A,"PETG filament, 1 kg",1,15.96,"AUD",Q,"Cubic Technology","https://www.cubictech.com.au/products/petg-filament-1-75mm","Sale price (usually A$19.95). The rig uses about 250 g."),
(A,"28 mm hose 0.5 m, 2 clamps, hinge bolt, cable ties",1,20,"AUD",E,"","","Any hardware store."),
(A,"12 V battery lead, 10 A fuse and switch",1,15,"AUD",E,"","","Assumes you can borrow a 12 V battery, such as a car's."),
(B,"2838 350KV waterproof brushless motor",1,16.90,"USD",Q,"ChatRobotic","https://www.chatrobotic.com/product/detail/f2838-350kv-seadrive-waterproof-brushless-motor.html","Measure its shaft and screw holes before you print the cages: the shop does not list them."),
(B,"Waterproof two-way ESC (speed controller), 35 A, 2 to 6 cell",1,26.00,"USD",Q,"APISQUEEN","https://www.underwaterthruster.com/products/apisqueen-2-6s-35a-45a-waterproof-bi-directional-esc-no-bec-for-underwater-thruster-motor-rov","Has no 5 V output, so the 5 V regulator below is needed."),
(B,"Servo tester (the throttle knob)",1,5.14,"AUD",Q,"Maker Store","https://www.makerstore.com.au/product/elec-servo-tester/","One knob can drive all six controllers through split leads."),
(B,"22.2 V 5200 mAh LiPo battery",1,158.04,"AUD",Q,"Hobbies Direct","https://hobbiesdirect.com.au/products/prime-rc-222v-5200mah-50c-lipo-battery-pmqb52006s-31321","About 15 minutes at full power. XT60 or XT90 plug is A$5.50 more."),
(B,"Balance charger, 1 to 6 cell",1,117.95,"AUD",Q,"Hobbies Direct","https://hobbiesdirect.com.au/products/skyrc-b6ac-neo-smart-charger-sk-100200-48361",""),
(B,"5 V regulator, wire, XT60 plugs, heatshrink, small fuse",1,35,"AUD",E,"","",""),
(B,"Postage for the overseas parts",1,30,"AUD",E,"","","Not shown until checkout."),
(C,"2838 350KV motors: 5 more and 1 spare",6,16.90,"USD",Q,"ChatRobotic","https://www.chatrobotic.com/product/detail/f2838-350kv-seadrive-waterproof-brushless-motor.html",""),
(C,"ESCs (speed controllers), 5 more",5,26.00,"USD",Q,"APISQUEEN","https://www.underwaterthruster.com/products/apisqueen-2-6s-35a-45a-waterproof-bi-directional-esc-no-bec-for-underwater-thruster-motor-rov","The shop says free postage over US$100. Not confirmed for Australia."),
(C,"DN150 PVC drain pipe, 1 m (inner tube)",1,51.75,"AUD",Q,"Bunnings","https://www.bunnings.com.au/holman-150mm-x-3m-pvc-dwv-pipe_p0084041","Needs 200 mm. The price is for the 1 m length; the link opens the 3 m length (A$109)."),
(C,"DN225 PVC drain pipe, 200 mm offcut (outer shell)",1,25,"AUD",E,"Pipe yard or plumber","","A new 6 m length is about A$385 at Bunnings, so ask for an offcut or print the shell."),
(C,"PETG filament, 1 kg",3,15.96,"AUD",Q,"Cubic Technology","https://www.cubictech.com.au/products/petg-filament-1-75mm","The printed parts take about 2.6 kg."),
(C,"Brass heat-set inserts, M2 to M6 kit",1,28.40,"AUD",Q,"Core Electronics","https://core-electronics.com.au/heat-set-insert-nut-for-3d-prints-m2-m3-m4-m5-m6-kit-300pcs.html","Needs 18 of M3 and 4 of M6. Count the M3 ones in the kit before you order."),
(C,"Stainless screws, grub screws, washers, silicone, thread glue",1,45,"AUD",E,"","",""),
(C,"In-line fuse holder (MIDI type) with a 40 A fuse",1,20.80,"AUD",Q,"Bunnings","https://www.bunnings.com.au/narva-in-line-midi-fuse-holder-with-cover_p1015883","Fuse itself may be extra. Goes within 200 mm of the battery."),
(C,"Battery master switch",1,19.99,"AUD",Q,"Bunnings","https://www.bunnings.com.au/12v-24v-48v-battery-master-disconnect-switch-boat-marine-caravan-isolator-on-off_p1147406",""),
(C,"Kill switch with wrist lanyard",1,25,"AUD",E,"","","Cuts the throttle signal if you fall in. One shop had it at A$18.95 but sold out."),
(C,"Sealed box, 250 x 200 x 130 mm, IP65 (splash-proof)",1,95.95,"AUD",Q,"Altronics","https://www.altronics.com.au/p/h0364a-ritec-250lx200wx130hmm-ip65-sealed-abs-enclosure/","Holds the controllers, dry and above the water. Stock was low."),
(C,"Tinned marine cable, cable glands, 6-way fuse block with 15 A fuses",1,85,"AUD",E,"","","6 mm2 from the battery, 1.5 mm2 to each motor."),
(C,"Postage for the overseas parts",1,30,"AUD",E,"","",""),
]
F="Arial";thin=Side(style="thin",color="D9D9D9");HF=PatternFill("solid",fgColor="1F4E79");W=Alignment(wrap_text=True,vertical="top")
wb=Workbook();s=wb.active;s.title="Summary";p=wb.create_sheet("Parts");o=wb.create_sheet("Ready-made option");m=wb.create_sheet("Motor types")
def head(ws,r,names):
    for i,n in enumerate(names,1):
        c=ws.cell(r,i,n);c.font=Font(name=F,bold=True,color="FFFFFF");c.fill=HF;c.alignment=Alignment(wrap_text=True,vertical="center")
def put(ws,r,c,v,fmt=None,**k):
    x=ws.cell(r,c,v);x.font=Font(name=F,**k);x.alignment=W
    if fmt:x.number_format=fmt
    return x
def link(ws,r,c,t,u):
    x=put(ws,r,c,t,color="0563C1",underline="single");x.hyperlink=u
D='"A$"#,##0.00'
# parts
head(p,1,["Stage","Item","Qty","Price each","Currency","A$ each","A$ total","Price is","Shop (link)","Notes"])
for i,(st,it,q,pr,cu,qe,sh,u,n) in enumerate(R,2):
    put(p,i,1,st);put(p,i,2,it);put(p,i,3,q,"0",color="0000FF");put(p,i,4,pr,"#,##0.00",color="0000FF");put(p,i,5,cu)
    put(p,i,6,f'=IF(E{i}="USD",D{i}/Summary!$B$12,D{i})',D);put(p,i,7,f"=C{i}*F{i}",D);put(p,i,8,qe)
    if qe==E:p.cell(i,8).fill=PatternFill("solid",fgColor="FFF2CC")
    link(p,i,9,sh,u) if u else put(p,i,9,sh);put(p,i,10,n)
last=len(R)+1
for i,w in enumerate([13,46,6,11,10,12,12,11,20,64],1):p.column_dimensions[L(i)].width=w
p.freeze_panes="C2";p.auto_filter.ref=f"A1:J{last}"
# summary
put(s,1,1,"Ring-jet boat motor: what it costs, in three stages",bold=True,size=14).alignment=Alignment(wrap_text=False)
put(s,2,1,"Buy one stage at a time. Each stage only adds what the one before didn't already cover.")
head(s,4,["Stage","A$ total","Of which my estimates (A$)","What it proves"])
for r,(st,w) in enumerate(((A,"Whether the ring pushes harder than a plain jet, on one cheap pump"),(B,"Real push and power of one motor, impeller and controller"),(C,"The whole motor, ready for a boat test")),5):
    put(s,r,1,st);put(s,r,2,f"=SUMIFS(Parts!$G$2:$G${last},Parts!$A$2:$A${last},A{r})",D);put(s,r,3,f'=SUMIFS(Parts!$G$2:$G${last},Parts!$A$2:$A${last},A{r},Parts!$H$2:$H${last},"Estimate")',D);put(s,r,4,w)
put(s,8,1,"All three",bold=True);put(s,8,2,"=SUM(B5:B7)",D,bold=True);put(s,8,3,"=SUM(C5:C7)",D,bold=True)
put(s,9,1,"Ready-made thrusters instead");put(s,9,2,"='Ready-made option'!E10",D,color="008000");put(s,9,4,"Six bought thrusters round the same open tube. See that tab.")
put(s,11,1,"Change this if the exchange rate moves",bold=True)
put(s,12,1,"US$ for one A$");x=put(s,12,2,0.6517,"0.0000",color="0000FF");x.fill=PatternFill("solid",fgColor="FFFF00");link(s,12,4,"Rate for 24 Dec 2026, ratekite.com","https://ratekite.com/forex/aud-usd/2026-12")
put(s,14,1,"How to read it",bold=True)
for r,t in enumerate(("Quoted = the price shown on the shop's page on 25 or 26 December 2026. Check it again before you order.","Estimate = my guess, no shop price found (yellow on the Parts tab).","Blue numbers are typed in and can be changed. Black ones are worked out.","Overseas shops may add GST and postage at checkout.","Nothing has been ordered."),15):put(s,r,1,t);s.merge_cells(start_row=r,start_column=1,end_row=r,end_column=4)
s.merge_cells("A2:D2")
for i,w in enumerate([34,16,26,62],1):s.column_dimensions[L(i)].width=w
# ready made
put(o,1,1,"Same open-tube look, with bought thrusters in place of printed pumps",bold=True,size=14).alignment=Alignment(wrap_text=False)
head(o,3,["Item","Qty","US$ each","A$ each","A$ total","Price is","Shop (link)","Notes"])
O=[("APISQUEEN U01 thruster (motor, guard and propeller in one)",6,15.50,"Quoted","APISQUEEN","https://www.underwaterthruster.com/products/u01-12v-24v-200w-2kg-thrust-brushless-underwater-subsea-thruster-propeller-propulsion-with-bi-directional-control-esc-for-rov-boat","Seller claims up to 2 kg of push each, at 12 to 16 V and up to 17 A. Not checked by anyone I found."),
("Waterproof two-way ESC, 35 A",6,26.0,"Quoted","APISQUEEN","https://www.underwaterthruster.com/products/apisqueen-2-6s-35a-45a-waterproof-bi-directional-esc-no-bec-for-underwater-thruster-motor-rov","The thruster may be sold with a controller option; check before buying both.")]
for r,(a,q,u,k,sh,l,n) in enumerate(O,4):
    put(o,r,1,a);put(o,r,2,q,"0",color="0000FF");put(o,r,3,u,"#,##0.00",color="0000FF");put(o,r,4,f"=C{r}/Summary!$B$12",D);put(o,r,5,f"=B{r}*D{r}",D);put(o,r,6,k);link(o,r,7,sh,l);put(o,r,8,n)
put(o,6,1,"Battery, charger, throttle, regulator and wire (stage 2)");put(o,6,5,f'=SUMIFS(Parts!$G$2:$G${last},Parts!$A$2:$A${last},"{B}")-Parts!G9-Parts!G10',D)
put(o,6,8,"This battery is 22.2 V and the thruster is rated to 16 V, so swap it for a 14.8 V (4 cell) one of about the same price.")
put(o,7,1,"Fuse, switch, lanyard, box, cable (from stage 3)");fr=[i for i,r in enumerate(R,2) if r[0]==C and any(k in r[1] for k in("fuse holder","master switch","Kill switch","Sealed box","Tinned"))]
put(o,7,5,"="+"+".join(f"Parts!G{i}" for i in fr),D)
put(o,8,1,"Pipe, filament and screws (from stage 3)");pr=[i for i,r in enumerate(R,2) if r[0]==C and any(k in r[1] for k in("DN150","DN225","PETG","inserts","Stainless"))]
put(o,8,5,"="+"+".join(f"Parts!G{i}" for i in pr),D)
put(o,10,1,"Total",bold=True);put(o,10,5,"=SUM(E4:E8)",D,bold=True)
put(o,12,1,"For comparison: Blue Robotics T200, one well-tested thruster");put(o,12,2,1,"0",color="0000FF");put(o,12,3,304,"#,##0.00",color="0000FF");put(o,12,4,"=C12/Summary!$B$12",D);put(o,12,5,"=B12*D12",D);put(o,12,6,"Quoted");link(o,12,7,"Blue Robotics","https://bluerobotics.com/store/thrusters/t200-thruster/");put(o,12,8,"With its basic controller. Maker's figures: 5.25 kg of push at 16 V and 390 W.")
for i,w in enumerate([52,6,10,12,12,11,18,64],1):o.column_dimensions[L(i)].width=w
# motor types
put(m,1,1,"Which kind of motor?",bold=True,size=14).alignment=Alignment(wrap_text=False)
head(m,3,["","Brushed DC (bilge pump)","Brushless (three wires, the \"multiple coils\" one)"])
M=[("What it is","Two wires. Connect 12 V and it runs.","Three wires. Needs an electronic speed controller (ESC) for each motor."),
("Speed control","On and off, or a simple dimmer-style controller","A throttle knob or remote signal to the ESC, smooth from slow to full, and reverse"),
("Push from six","About 2.5 kg at best (worked out from the pump maker's figures)","About 5 kg standing still (3D flow simulation, not measured)"),
("Power for six","About 270 W at 13.6 V and 3.3 A each (maker's open-flow current)","About 350 W (worked out, assuming 37% overall efficiency)"),
("In water","Sealed by the maker, made for this","Waterproof coils, water-cooled. Bearings rust in salt water, so rinse and oil them"),
("Cost for six with control","About A$720 for pumps, plus a switch","About A$395 for motors and controllers at the listed prices, before postage"),
("Use it for","The first one-pump test","The real motor")]
for r,x in enumerate(M,4):
    for c,v in enumerate(x,1):put(m,r,c,v,bold=(c==1))
for i,w in enumerate([24,52,62],1):m.column_dimensions[L(i)].width=w
for ws in wb:
    ws.sheet_view.showGridLines=False;ws.page_setup.orientation="landscape";ws.page_setup.fitToWidth=1;ws.page_setup.fitToHeight=0;ws.sheet_properties.pageSetUpPr.fitToPage=True
wb.save("../xl/ring-jet-parts-list.xlsx");print(last,fr,pr)
