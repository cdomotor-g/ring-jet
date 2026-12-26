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
for k,v in dict(TITLE=C["title"],INTRO=C["intro"],FLOWH=C["flowh"],TRUST=trust,MODEL=rd("model.js").replace('if(typeof module!=="undefined")module.exports=M;',''),FIT=j(F),PICS=j(pics),PRE=j(C["presets"]),R3D=j(C.get("r3d",[])),D3H=C.get("d3h",""),D3P=C.get("d3p",""),LIM=j(C["lim"]),NAMES=j(C["names"])).items():s=s.replace("/*%s*/"%k,v)
open(sys.argv[1],"w").write(s);print(len(s)//1024,"KB")
