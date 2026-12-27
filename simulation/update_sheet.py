"""One landscape page on the December 27 changes, put in front of the design sheets. usage: update_sheet.py OLD.pdf OUT.pdf (reads ../simulator/page/content.json and results/pictures)"""
import json,os,sys;from PIL import Image,ImageDraw,ImageFont;import pypdfium2 as P
H=os.path.dirname(os.path.abspath(__file__))+"/../simulator/";W,T=2340,1655;o=Image.new("RGB",(W,T),"#fcfcfb");d=ImageDraw.Draw(o);INK,DIM="#0c2129","#4b626b"
F=lambda s,b=1:ImageFont.truetype("DejaVuSans%s.ttf"%("-Bold" if b else ""),s)
C=json.load(open(H+"page/content.json"));R=C["r3d"]
d.text((90,60),"December 27 update: new pump mouths and blades",INK,F(52));d.text((90,136),"Simulated, not tested in water. The pages after this one show the first version.",DIM,F(30,0))
a=Image.open(H+"results/pictures/mouth_shape.jpg");a=a.resize((1270,int(a.height*1270/a.width)),3);o.paste(a,(70,210))
b=Image.open(H+"results/pictures/mouth_flow.jpg");b=b.resize((880,int(b.height*880/b.width)),3);o.paste(b,(1390,210))
x,y=90,850;m=max(q["v"] for q in R);g=""
for q in R:
    if q["g"]!=g:g=q["g"];y+=24;d.text((x,y),"Push on 350 W, "+g[0].lower()+g[1:],INK,F(32));y+=54
    d.text((x,y),q["n"],INK,F(28,0));w=int(560*q["v"]/m);d.rounded_rectangle((x+400,y,x+400+w,y+34),5,{"--first":"#00b894","--you":"#f47230"}.get(q["c"],"#257de0"));d.text((x+416+w,y),f"{q['v']:.0f} N",INK,F(28));y+=50
y0=y+30;y=850
for t,l in(("What changed",["Pump ring: rounded lips where water goes in","Nozzle: outlets fan out like a fishtail","Blades and vanes: thin, rounded edges","Blade speed: about 5,700 rpm, not 5,000"]),("Print again if you had the old ones",["pump_ring, nozzle_and_tail, impeller_x6, stator_x6","The intake ring, motor cages and mount stay the same"])):
    y+=24;d.text((1250,y),t,INK,F(32));y+=54
    for s in l:d.text((1250,y),"•  "+s,INK,F(28,0));y+=46
d.text((90,y0),"The 19 N is part estimate. Read the gain as a third or more: finer runs are kinder to the old mouth.",DIM,F(26,0))
D=P.PdfDocument(sys.argv[1]);s=D[0].get_size();N=P.PdfDocument.new();j=P.PdfImage.new(N);import io;f=io.BytesIO();o.save(f,"JPEG",quality=88);f.seek(0);j.load_jpeg(f,inline=True)
p=N.new_page(*s);j.set_matrix(P.PdfMatrix().scale(*s));p.insert_obj(j);p.gen_content();N.import_pages(D,range(1 if len(D)>8 else 0,len(D)));N.save(sys.argv[2]);o.resize((1170,828)).save("/tmp/up.png")
