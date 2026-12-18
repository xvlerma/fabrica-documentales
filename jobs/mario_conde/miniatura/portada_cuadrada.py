import os
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageOps, ImageChops
HERE=os.path.dirname(os.path.abspath(__file__)); KIT=os.path.join(HERE,'..','..','..','assets','brand')
S=1400; Y=(242,255,0); B=lambda n,s: ImageFont.truetype(f'{KIT}/BarlowCondensed-{n}.ttf',s)
im=Image.new('RGB',(S,S),(8,8,9))
p=Image.open(os.path.join(HERE,'..','archivo','img','conde_moncloa_1988.jpg')).convert('L').crop((0,0,380,430))
p=ImageEnhance.Contrast(ImageOps.autocontrast(p,cutoff=1)).enhance(1.15).convert('RGB')
p=ImageEnhance.Brightness(p.resize((int(380*1000/430),1000),Image.LANCZOS)).enhance(0.85)
m=Image.new('L',p.size,255); d=ImageDraw.Draw(m)
for y in range(420): d.line([(0,p.height-1-y),(p.width,p.height-1-y)],fill=int(255*(y/420)**1.4))
m2=Image.new('L',p.size,255); d2=ImageDraw.Draw(m2)
for x in range(170):
    v=int(255*(x/170)**1.5); d2.line([(x,0),(x,p.height)],fill=v); d2.line([(p.width-1-x,0),(p.width-1-x,p.height)],fill=v)
m=ImageChops.multiply(m,m2)
im.paste(p,((S-p.width)//2+60,0),m); d=ImageDraw.Draw(im)
l=Image.open(f'{KIT}/DocuVox_Logo_Horizontal_Amarillo-Blanco.png').convert('RGBA'); l=l.resize((300,int(l.height*300/l.width)),Image.LANCZOS); im.paste(l,(70,70),l)
f=B('Black',230); t='MARIO CONDE'; w=d.textlength(t,font=f); d.text(((S-w)/2+7,1030+7),t,font=f,fill=(0,0,0),anchor='ls'); d.text(((S-w)/2,1030),t,font=f,fill=(255,255,255),anchor='ls')
f2=B('Black',120); t2='¿FUERON A POR ÉL?'; w2=d.textlength(t2,font=f2); c=-f2.getbbox('H',anchor='ls')[1]
x=(S-w2)/2-34; d.rectangle([x,1080,x+w2+68,1080+c+56],fill=Y); d.text((x+34,1080+28+c),t2,font=f2,fill=(11,11,12),anchor='ls')
f3=B('SemiBold',50); t3='DOCUMENTAL COMPLETO · DE BANQUERO DE ORO A LA CÁRCEL'; w3=d.textlength(t3,font=f3); d.text(((S-w3)/2,1330),t3,font=f3,fill=(225,225,225),anchor='ls')
im.save(os.path.join(HERE,'portada_1400.jpg'),quality=92)
