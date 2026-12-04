#!/usr/bin/env python3
"""Hojas de contacto densas (5x4, 20 por hoja) para auditar imagenes IA de un job. Uso: auditoria_hojas.py jobs/<id> [--carpeta ai_free] [--salida auditoria]
Solo genera hojas (clave bajo cada imagen); la clasificacion (aprobada/revisable/rechazada) se registra con cuarentena.py."""
import sys,os,argparse
from PIL import Image,ImageDraw
ap=argparse.ArgumentParser();ap.add_argument('job');ap.add_argument('--carpeta',default='ai_free');ap.add_argument('--salida',default='auditoria');a=ap.parse_args()
d=f'{a.job}/{a.carpeta}';fs=sorted(f for f in os.listdir(d) if f.lower().endswith('.jpg'))
key=lambda f:[int(x) if x.isdigit() else x for x in __import__('re').split(r'(\d+)',f)]
fs.sort(key=key);os.makedirs(f'{a.job}/{a.salida}',exist_ok=True)
W,H=384,216
for s in range(0,len(fs),20):
    h=Image.new('RGB',(5*W,4*(H+16)),'black');dr=ImageDraw.Draw(h)
    for i,f in enumerate(fs[s:s+20]):
        x,y=(i%5)*W,(i//5)*(H+16);h.paste(Image.open(f'{d}/{f}').convert('RGB').resize((W,H)),(x,y));dr.text((x+3,y+H+2),f[:-4],fill='white')
    h.save(f'{a.job}/{a.salida}/hoja_{s//20+1:02d}.jpg',quality=78)
print(len(fs),'imagenes',(len(fs)+19)//20,'hojas')
