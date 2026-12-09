import os, random, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageOps, ImageChops
random.seed(36)
W,H=1280,720; KIT='assets/brand'
SRC='/mnt/user-data/uploads/0a326bd0-image.jpg'
OUT='jobs/paracuellos/miniaturas/B_terror.jpg'
B=lambda n,s: ImageFont.truetype(f'{KIT}/BarlowCondensed-{n}.ttf',s)

def blood_mask(size, blobs, drips=(), spread=1.0):
    m=Image.new('L',size,0); d=ImageDraw.Draw(m)
    for (cx,cy,r) in blobs:
        d.ellipse([cx-r,cy-r,cx+r,cy+r],fill=255)
        for _ in range(int(r*0.9)):               # salpicaduras satélite
            a=random.uniform(0,6.28); dist=r*random.uniform(1.0,2.6)*spread
            rr=max(1,int(r*random.uniform(0.04,0.20)*(2.6*r/(dist+1))))
            x=cx+math.cos(a)*dist; y=cy+math.sin(a)*dist
            d.ellipse([x-rr,y-rr,x+rr,y+rr],fill=255)
    for (x,y0,ln,wd) in drips:                     # goteos
        d.rounded_rectangle([x-wd/2,y0,x+wd/2,y0+ln],radius=wd/2,fill=255)
        d.ellipse([x-wd*0.9,y0+ln-wd*0.9,x+wd*0.9,y0+ln+wd*0.9],fill=255)
    m=m.filter(ImageFilter.GaussianBlur(3)).point(lambda v:255 if v>128 else 0).filter(ImageFilter.GaussianBlur(0.8))
    return m

def paint_blood(im, mask, dark=(110,0,6), light=(205,12,18)):
    # volumen: luz arriba-izquierda mediante desplazamiento del propio mask
    base=Image.new('RGB',im.size,dark)
    hi=ImageChops.subtract(mask.filter(ImageFilter.GaussianBlur(5)),ImageChops.offset(mask,5,6).filter(ImageFilter.GaussianBlur(5)))
    hi=hi.point(lambda v:min(255,v*3))
    lit=Image.composite(Image.new('RGB',im.size,light),base,hi)
    spec=ImageChops.subtract(mask.filter(ImageFilter.GaussianBlur(2)),ImageChops.offset(mask,3,4).filter(ImageFilter.GaussianBlur(2))).point(lambda v:min(255,v*4))
    lit=Image.composite(Image.new('RGB',im.size,(255,150,140)),lit,spec.point(lambda v:v//2))
    sh=Image.new('L',im.size,0); sh.paste(mask,(0,0)); sh=ImageChops.offset(sh,6,9).filter(ImageFilter.GaussianBlur(7)).point(lambda v:v//2)
    im=Image.composite(Image.new('RGB',im.size,(0,0,0)),im,sh)
    return Image.composite(lit,im,mask)

# ---------- fondo: negro vino con humo rojo ----------
bg=Image.new('RGB',(W,H),(14,4,5))
smoke=Image.new('RGB',(W,H),(0,0,0)); sd=ImageDraw.Draw(smoke)
for _ in range(26):
    x=random.randint(300,W+100); y=random.randint(-80,H+80); r=random.randint(120,320)
    sd.ellipse([x-r,y-r,x+r,y+r],fill=(random.randint(70,140),0,random.randint(4,14)))
smoke=smoke.filter(ImageFilter.GaussianBlur(110))
bg=ImageChops.add(bg,smoke)

# ---------- foto: volteada, dúo-tono rojo-sangre ----------
p=Image.open(SRC).convert('L')
p=ImageOps.mirror(p)                                  # inversión horizontal pedida
p=ImageOps.autocontrast(p,cutoff=1); p=ImageEnhance.Contrast(p).enhance(1.35)
p=ImageOps.colorize(p,black=(8,0,2),mid=(150,8,14),white=(255,226,214),midpoint=105)
ph=800; p=p.resize((int(p.width*ph/p.height),ph),Image.LANCZOS)
m=Image.new('L',p.size,255); md=ImageDraw.Draw(m)
for x in range(340): md.line([(x,0),(x,p.height)],fill=int(255*(x/340)**1.4))
vm=Image.new('L',p.size,255); vd=ImageDraw.Draw(vm)
for y in range(120): vd.line([(0,p.height-1-y),(p.width,p.height-1-y)],fill=int(255*(y/120)))
m=ImageChops.multiply(m,vm)
im=bg.copy(); im.paste(p,(W-p.width+130,-40),m)

# ---------- viñeta + sombra izquierda para el texto ----------
v=Image.new('L',(W,H),0); ImageDraw.Draw(v).ellipse([-250,-200,W+250,H+200],fill=255)
im=Image.composite(im,Image.new('RGB',(W,H)),v.filter(ImageFilter.GaussianBlur(150)))
g=Image.new('L',(W,H)); gd=ImageDraw.Draw(g)
for x in range(W): gd.line([(x,0),(x,H)],fill=max(0,int(215-x*0.28)))
im=Image.composite(Image.new('RGB',(W,H)),im,g)

# ---------- salpicadura grande sobre la foto (arte) ----------
sp=blood_mask((W,H),[(1090,150,62),(1190,470,40),(980,610,34)],[(1090,200,150,16),(1020,170,90,10),(1190,490,110,11)],1.0)
im=paint_blood(im,sp)

d=ImageDraw.Draw(im)
# ---------- texto ----------
x0=58
f1=B('Black',215)
d.text((x0+7,92+8),'TERROR',font=f1,fill=(0,0,0)); d.text((x0,92),'TERROR',font=f1,fill=(255,255,255))
f2=B('Black',205); bb=d.textbbox((0,0),'ROJO',font=f2); tw,th=bb[2]-bb[0],bb[3]-bb[1]
bx0,by0,bx1,by1=x0-6,355,x0+tw+44,355+th+52
box=Image.new('L',(W,H),0); ImageDraw.Draw(box).rectangle([bx0,by0,bx1,by1],fill=255)
drips=[(bx0+40,by1-4,70,20),(bx0+150,by1-4,95,26),(bx0+250,by1-4,60,16),(bx1-190,by1-4,85,22),(bx1-90,by1-4,105,28),(bx1-30,by1-4,70,14)]
dm=Image.new('L',(W,H),0); dd=ImageDraw.Draw(dm)
for (x,y0,ln,wd) in drips:
    dd.rounded_rectangle([x-wd/2,y0,x+wd/2,y0+ln],radius=wd/2,fill=255); dd.ellipse([x-wd*0.85,y0+ln-wd*0.85,x+wd*0.85,y0+ln+wd*0.85],fill=255)
for _ in range(40):   # bordes irregulares de la caja
    x=random.randint(bx0,bx1); y=random.choice([by0,by1]); r=random.randint(3,9)
    dd.ellipse([x-r,y-r,x+r,y+r],fill=255)
bm=ImageChops.lighter(box,dm).filter(ImageFilter.GaussianBlur(2.2)).point(lambda v:255 if v>128 else 0).filter(ImageFilter.GaussianBlur(0.7))
im=paint_blood(im,bm,dark=(120,0,8),light=(214,14,20)); d=ImageDraw.Draw(im)
d.text((x0+14+5,355+26-bb[1]+5),'ROJO',font=f2,fill=(40,0,0)); d.text((x0+14,355+26-bb[1]),'ROJO',font=f2,fill=(255,244,236))
f3=B('SemiBold',42); sub='DOCUMENTAL COMPLETO · LO QUE DICEN LOS PAPELES'
d.text((x0+2,635),sub,font=f3,fill=(232,214,208))
# ---------- logo en rojo/blanco ----------
logo=Image.open(f'{KIT}/DocuVox_Logo_Horizontal_Amarillo-Blanco.png').convert('RGBA'); lw=210
logo=logo.resize((lw,int(logo.height*lw/logo.width)),Image.LANCZOS)
px=logo.load()
for yy in range(logo.height):
    for xx in range(logo.width):
        r,g_,b,a=px[xx,yy]
        if a and r>150 and g_>150 and b<120: px[xx,yy]=(205,12,20,a)   # amarillo -> rojo
im.paste(logo,(x0,40),logo)
# ---------- grano y acabado ----------
noise=Image.effect_noise((W,H),38).convert('L'); noise=ImageOps.autocontrast(noise)
im=Image.blend(im,ImageChops.multiply(im,Image.merge('RGB',[noise]*3)),0.10)
im=ImageEnhance.Contrast(im).enhance(1.08)
im.save(OUT,quality=93); im.resize((320,180),Image.LANCZOS).save(OUT.replace('.jpg','_mini.jpg'),quality=90)
print('ok')
