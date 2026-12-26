from PIL import Image
import sys
o="../out/";P=["model.png","cutaway.png","flow3d.png","push-vs-speed.png","rig.png","thrust-test.png","wiring.png","watch-outs.png"]
pg=[]
for n in P:
    im=Image.open(o+n).convert("RGB");W,H=2200,1556;k=min((W-120)/im.width,(H-120)/im.height)
    im=im.resize((round(im.width*k),round(im.height*k)),Image.LANCZOS);c=Image.new("RGB",(W,H),"#fcfcfb");c.paste(im,((W-im.width)//2,(H-im.height)//2));pg.append(c)
pg[0].save(o+"ring-jet-design-sheets.pdf",save_all=True,append_images=pg[1:],resolution=188,quality=88)
