import sys; sys.path.insert(0,'fabrica'); import thumb as T
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageOps, ImageFilter
import os
RED=os.environ.get('ROJO')=='1'
W,H,Y=1280,720,((214,20,28) if RED else T.Y); KIT=T.KIT
F=lambda n,s: ImageFont.truetype(f'{KIT}/BarlowCondensed-{n}.ttf',s)
p=Image.open('jobs/largo_caballero/archivo/img/caballero_retrato.jpg').convert('L')
p=ImageEnhance.Contrast(ImageOps.autocontrast(p,cutoff=1)).enhance(1.2)
ph=780; p=p.resize((int(p.width*ph/p.height),ph),Image.LANCZOS)
im=Image.new('RGB',(W,H),(14,14,15))
m=Image.new('L',p.size,255); md=ImageDraw.Draw(m)
for x in range(300): md.line([(x,0),(x,p.height)],fill=int(255*x/300))
im.paste(Image.merge('RGB',[p]*3),(W-p.width+80,-30),m)
g=Image.new('L',(W,H)); gd=ImageDraw.Draw(g)
for x in range(W): gd.line([(x,0),(x,H)],fill=max(0,int(235-x*0.28)))
im=Image.composite(Image.new('RGB',(W,H),(11,11,12)),im,g); d=ImageDraw.Draw(im)
x0=58; maxw=700
logo=Image.open(f'{KIT}/DocuVox_Logo_Horizontal_Amarillo-Blanco.png').convert('RGBA'); lw=200
if RED:
    import numpy as np
    a=np.array(logo); m=(a[:,:,0]>180)&(a[:,:,1]>180)&(a[:,:,2]<120)&(a[:,:,3]>0); a[m,0]=214;a[m,1]=20;a[m,2]=28; logo=Image.fromarray(a)
logo=logo.resize((lw,int(logo.height*lw/logo.width)),Image.LANCZOS); im.paste(logo,(x0,44),logo)
# --- layout por tinta: huecos iguales ---
G=62
def ink(txt,font): 
    b=font.getbbox(txt); return b  # (x0,y0,x1,y1) respecto al punto de dibujo
t1='DE ALBAÑIL A PROMETER LA GUERRA CIVIL'; f1=F('SemiBold',44)
sz=128
while d.textlength('LARGO CABALLERO',font=F('Black',sz))>maxw: sz-=4
fb=F('Black',sz)
C=['EL LENIN ESPAÑOL']; sc=96; fc=F('ExtraBold',sc); pad=18
cap1=f1.getbbox('E'); capb=fb.getbbox('E'); capc=fc.getbbox('E')
h1=cap1[3]-cap1[1]; hb=capb[3]-capb[1]; hc=capc[3]-capc[1]
bh=hc+2*28+1
s2='¿QUÉ TUVO QUE VER CON PARACUELLOS?'; fs=F('SemiBold',38)
cap2=fs.getbbox('E'); h2=cap2[3]-cap2[1]
total=h1+hb+bh+h2+3*G
top=int((H-total)/2)+34
# 1 línea (altura de mayúsculas)
d.text((x0,top-cap1[1]),t1,font=f1,fill=(190,190,190))

y=top+h1+G
d.text((x0+5,y-capb[1]+5),'LARGO CABALLERO',font=fb,fill=(0,0,0)); d.text((x0,y-capb[1]),'LARGO CABALLERO',font=fb,fill=(255,255,255))
y+=hb+G
cw=int(d.textlength(C[0],font=fc))+2*(pad+4); cy=y; ch=bh
d.rectangle([x0-6,cy,x0-6+cw,cy+ch],fill=Y)
b_=fc.getbbox(C[0]); d.text((x0-6+(cw-(b_[2]-b_[0]))/2-b_[0],cy+(ch-hc)/2-capc[1]-0),C[0],font=fc,fill=((255,255,255) if RED else (10,10,10)))
y=cy+ch+G
d.text((x0,y-cap2[1]),s2,font=fs,fill=(225,225,225))
tb=d.textbbox((x0,y-cap2[1]),s2,font=fs); d.ellipse([tb[2]+14,y+h2//2-7,tb[2]+28,y+h2//2+7],fill=Y)
im.save(('jobs/largo_caballero/miniaturas/C_rojo.jpg' if RED else 'jobs/largo_caballero/miniaturas/C.jpg'),quality=93); im.resize((320,180),Image.LANCZOS).save('jobs/largo_caballero/miniaturas/C_mini.jpg' if not RED else 'jobs/largo_caballero/miniaturas/C_rojo_mini.jpg')
print(top,total)
