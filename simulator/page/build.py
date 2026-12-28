"""Put the model, the flow results and the pictures into one page. usage: build.py OUT.html"""
import json,sys,os,base64,glob
H=os.path.dirname(os.path.abspath(__file__));rd=lambda f:open(H+"/"+f).read()
C=json.load(open(H+"/content.json"));F=json.load(open(H+"/../results/fit.json"));s=rd("template.html")
def slim(o):
    if isinstance(o,float):return round(o,5)
    if isinstance(o,dict):return{k:slim(v) for k,v in o.items()}
    return[slim(v) for v in o] if isinstance(o,list) else o
j=lambda o:json.dumps(slim(o),separators=(",",":")).replace("</","<\\/")
pics=[dict(t=p["t"],c=p["c"],src="data:image/jpeg;base64,"+base64.b64encode(open(H+"/../results/pictures/"+p["f"],"rb").read()).decode()) for p in C["pics"]]
trust="".join(f"<div><h3>{t['h']}</h3><ul>"+"".join(f"<li>{x}</li>" for x in t["l"])+"</ul></div>" for t in C["trust"])
GH="https://github.com/cdomotor-g/ring-jet/tree/main/"
size=lambda f:(lambda n:f"{n/1e6:.1f} MB" if n>=1e5 else f"{max(1,n//1000)} KB")(os.path.getsize(H+"/../../"+f))
card=lambda f,t,d:f'<a href="../{f}"'+("" if f.endswith(".pdf") else " download")+f'><b>{t}</b><small>{d}{size(f)}</small></a>'
plates="".join(card(f"print-files/ring_jet_all_parts-plate-{i}.3mf",t,"3MF, ") for i,t in enumerate(["Intake ring","Ring nozzle and tail","Pump ring","Wire channel","Impellers, vanes, mount and two motor cages","The other four motor cages"],1))
files="".join([card("print-files/ring_jet_motor.step","Whole motor, for CAD","STEP, "),card("ring-jet-design-sheets.pdf","Design sheets","PDF, "),card("ring-jet-parts-list.xlsx","Parts list with prices","Excel, "),card("simulator/results/table.csv","Every flow run in a table","CSV, "),
 f'<a href="{GH}print-files/stl"><b>Single parts</b><small>STL files, on GitHub</small></a>',f'<a href="{GH}print-files/stl_thirds_for_small_beds"><b>Rings in thirds</b><small>For smaller printers, on GitHub</small></a>',f'<a href="{GH}test-rig"><b>One-pump test pieces</b><small>These still have the old pump mouth. On GitHub</small></a>'])
bare=lambda f:"\n".join(l for l in rd(f).split("\n") if not l.startswith("if(typeof module"))
# the app script goes in first, because it holds some of the later placeholders. Parts that aren't there yet are left out
for k,v in dict(APP=rd("app.js"),EDIT=rd("edit.js"),REAL=rd("real.js"),USUAL=json.dumps(C.get("usual","5 to 15 minutes")),TITLE=C["title"],INTRO=C["intro"],FLOWH=C["flowh"],TRUST=trust,PLATES=plates,FILES=files,MODEL=bare("model.js"),SEARCH=bare("search.js"),V3D=bare("v3d.js"),WATER=bare("water.js"),FIT=j(F),PICS=j(pics),PRE=j(C["presets"]),R3D=j(C.get("r3d",[])),MOUTHS=j(C["mouths"]),BLADES=j(C["blades"]),D3H=C.get("d3h",""),D3P=C.get("d3p",""),LIM=j(C["lim"]),NAMES=j(C["names"])).items():
    assert "/*%s*/"%k in s,k
    s=s.replace("/*%s*/"%k,v)
open(sys.argv[1],"w").write(s);print(len(s)//1024,"KB")
