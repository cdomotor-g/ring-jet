from PIL import Image,ImageDraw,ImageFont
b=Image.open("../build3d/cut2.png").convert("RGB");W=Image.new("RGB",(1280,1030),"#fafafa");W.paste(b,(0,70));d=ImageDraw.Draw(W)
f=lambda s,b="":ImageFont.truetype(f"/usr/share/fonts/truetype/dejavu/DejaVuSans{b}.ttf",s)
d.text((30,24),"The motor cut in half: PVC pipe in white, printed parts in colour",font=f(26),fill="#0b0b0b")
for t,(tx,ty),(px,py) in [("Slit intake with screen fins",(30,540),(82,222)),("Motor",(290,350),(305,240)),("Smoothing cone",(352,400),(390,240)),("Pump blades",(420,350),(440,262)),("Fixed vanes",(590,350),(490,240)),("150 mm pipe",(760,440),(640,305)),("Ring slit, 12 mm",(880,360),(839,287)),("225 mm pipe",(600,90),(560,166))]:
    x0,y0,x1,y1=d.textbbox((tx,ty),t,font=f(20));cx=min(max(px,x0),x1);cy=y0 if py<y0 else y1
    d.line([(cx,cy),(px,py)],fill="#0b0b0b",width=2);d.rectangle([x0-5,y0-5,x1+5,y1+5],fill="#fff",outline="#888");d.text((tx,ty),t,font=f(20),fill="#0b0b0b")
W.save("../out/cutaway.png")
