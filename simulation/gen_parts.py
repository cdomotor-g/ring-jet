"""Write Partdown parts from the simulated profile, so the CAD and the CFD share one shape."""
import sys,json,numpy as np
from geo import profile
O=sys.argv[1];kw=json.loads(sys.argv[2])
KW=dict(xb1=100.,xb2=185.,xj=245.);KW.update(kw);P=profile(**KW)
xj,xe,Rm,Re,rs=P['xj'],P['xe'],P['Rm'],P['Re'],P['rs'];Rib=76.;Ri=P['Ri'];Rop=117.6;Ro=125.2
pts=lambda a:"["+", ".join(f"[{x:.2f} mm, {r:.2f} mm]" for x,r in a)+"]"
th=lambda a,n:a[np.unique(np.linspace(0,len(a)-1,n).round().astype(int))]
def wr(n,s):open(f"{O}/{n}.part.txt","w").write(s)
SEAT="  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])\n}\n"
wr("inner_pipe",f"""partdown 3
part "Inner pipe" {{
  material "uPVC" (density: 1420 kg/m3)
  color "#e9ecee"
  made by saw then turn
  or made by saw then grind as "Saw and file"
  designation "DN150 DWV pipe SN4, {xj-45:.0f} mm long"

  param x0 = 45 mm in 30..60 mm "Front end"
  param x1 = {xj:.0f} mm in 180..300 mm "Slot end"
  param bore_r = 76 mm in 70..80 mm "Bore radius"
  param out_r = 80.15 mm in 75..85 mm "Outside radius"

  // Standard pipe. The last 30 mm of its outside tapers to a thin lip, so the ring jet joins the flow through the middle cleanly.
  sketch wall on xz {{ outline = polygon([[x0, bore_r], [x1, bore_r], [x1, bore_r + 1.5 mm], [x1 - 30 mm, out_r], [x0, out_r]]) }}
  tube_wall = revolve(wall, axis: x)
"""+SEAT)
xt=P['outer_rear'][-1,0]
wr("outer_pipe",f"""partdown 3
part "Outer pipe" {{
  material "uPVC" (density: 1420 kg/m3)
  color "#dfe4e8"
  made by saw then drill
  designation "DN225 DWV pipe SN8, {xt-62:.0f} mm long"

  param x0 = 62 mm in 50..80 mm "Front end"
  param x1 = {xt:.2f} mm in 180..300 mm "Back end"
  param in_r = 117.6 mm in 110..120 mm "Inside radius"
  param out_r = 125.2 mm in 120..130 mm "Outside radius"

  sketch wall on xz {{ outline = polygon([[x0, in_r], [x1, in_r], [x1, out_r], [x0, out_r]]) }}
  tube_wall = revolve(wall, axis: x)

  // The motor wires leave through this slot, up into the pylon.
  sketch wire_plan on xy(130 mm) {{ wire_way = slot(from: [88 mm, -8 mm], to: [88 mm, 8 mm], width: 20 mm) }}
  wire_slot = cut(wire_plan, depth: 40 mm)

  // Four bolts carry the push from the pump ring into the pylon foot.
  sketch bolt_plan on xy(130 mm) {{ bolts = repeat(circle(d: 6.5 mm), at: [[115 mm, -34 mm], [115 mm, 34 mm], [170 mm, -34 mm], [170 mm, 34 mm]]) }}
  bolt_holes = cut(bolt_plan, depth: 40 mm)
"""+SEAT)
a=P['inner_front'];c=P['outer_front'];x1=a[-2,0]
bell=th(a[:26],8);slit=th(a[25:-1],12);S=a[25:-1];S2=S[S[:,1]>Ri+1.0];S2=S2[4:];xs=float(np.interp(Ri+1.2,a[37:-1,1][::-1],a[37:-1,0][::-1]))
sl=[q for q in slit if q[0]<xs-4]+[[xs,Ri+1.2]]
sl=np.array([q for q in sl])
co=th(c[1:36][::-1],0+10) if False else None
e=c[1:25][::-1];tip=c[24:36];cw=c[35:]   # e: from (14,rout) back to xb1-8
xsp=62.;ein=np.array([[x,r] for x,r in th(e,10) if x<xsp-3]+[[xsp,float(np.interp(xsp,e[:,0],e[:,1]))]])
wr("intake_ring",f"""partdown 3
part "Intake ring" {{
  material "PETG"
  color "#27566b"
  made by print
  or made by print(process: "SLS"), material "PA12"

  param fins: count = 48 in 24..60 "Screen fins"
  param fin_t = 2 mm in 1.6..3 mm "Fin thickness"

  // Rounded inner lip: water turns over it into the middle, and over its other side into the ring intake.
  sketch lip_side on xz {{
    lip_shape = path([45 mm, 76 mm], spline({pts(bell[1:])}), spline({pts(sl[1:])}), line([{xs:.2f} mm, 80.3 mm]), line([45 mm, 80.3 mm]))
  }}
  inner_lip = revolve(lip_side, axis: x)

  // Rounded cowl. Its back edge slides inside the outer pipe.
  sketch cowl_side on xz {{
    cowl_shape = path([14 mm, {P['rout']:.2f} mm], spline({pts(th(tip,5)[1:])}), spline({pts(th(cw,8)[1:].tolist())}), line([{xsp} mm, 125.2 mm]), line([{xsp} mm, 117.4 mm]), line([75 mm, 117.4 mm]), line([75 mm, 114.8 mm]), line([{xsp} mm, 114.6 mm]), line([14 mm, {P['rout']:.2f} mm]))
  }}
  cowl = revolve(cowl_side, axis: x)

  // Fins join the two rings and keep weed and fingers out of the pump intake.
  sketch fin_side on xz {{ fin_shape = polygon([[4 mm, {P['rin']-2.5:.1f} mm], [9 mm, {P['rout']+2.5:.1f} mm], [34 mm, {P['rout']+1.5:.1f} mm], [34 mm, {np.interp(34,slit[:,0],slit[:,1])-1.5 if False else 89.5:.1f} mm]]) }}
  fin = extrude(fin_side, fin_t, both: true)
  more_fins = spin(fin, count: fins, about: x)
"""+SEAT)
d=P['outer_rear'];jz=th(d[1:25],10);tail=th(d[26:],12)
wr("nozzle",f"""partdown 3
part "Ring nozzle and tail" {{
  material "PETG"
  color "#27566b"
  made by print
  or made by print(process: "SLS"), material "PA12"

  // Squeezes the pumped water into the thin ring slot, then holds the mixing tube where it drags the middle water along.
  sketch side on xz {{
    shape = path([{jz[0,0]:.2f} mm, {Rop-3:.2f} mm], spline({pts([[x,min(r,Rop-3)] for x,r in jz[1:]])}), line([{xe:.2f} mm, {Re:.2f} mm]), line([{xe:.2f} mm, {Re+1.6:.2f} mm]), spline({pts(tail[1:-1].tolist()+[[xt,Ro]])}), line([{xt:.2f} mm, 117.4 mm]), line([{jz[0,0]:.2f} mm, 117.4 mm]))
  }}
  body = revolve(side, axis: x)
"""+SEAT)
wr("wire_channel",f"""partdown 3
part "Wire channel" {{
  material "PETG"
  color "#b0563b"
  made by print

  param front = 76 mm in 70..85 mm "Front edge"
  param wide = 18.5 mm in 12..20 mm "Width"
  param in_r = 113.4 mm in 112..115 mm "Inside radius"

  // A shallow trough against the outer pipe. Each motor's three wires run round it to the pylon at the top, clear of the pumped water.
  sketch side on xz {{
    trough = polygon([[front, in_r], [front + wide, in_r], [front + wide, 117.3 mm], [front + wide - 1.2 mm, 117.3 mm], [front + wide - 1.2 mm, in_r + 1.2 mm], [front + 1.2 mm, in_r + 1.2 mm], [front + 1.2 mm, 117.3 mm], [front, 117.3 mm]])
  }}
  trough = revolve(side, axis: x)

  // One slot beside each motor lets its wires in.
  sketch entry on yz(front + wide / 2) {{ way = rect(9 mm, 8 mm, center: [0, 114 mm]) }}
  wire_entry = cut(entry, depth: 7 mm, both: true)
  more_entries = spin(wire_entry, count: 6, about: x)
"""+SEAT)
json.dump({k:(v if not hasattr(v,'shape') else None) for k,v in P.items()},open(O+"/../profile.json","w"))
print({k:round(v,2) for k,v in P.items() if not hasattr(v,'shape')},'xt',xt)
