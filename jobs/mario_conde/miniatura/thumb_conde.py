# Miniatura «Mario Conde · ¿Fueron a por él?» — patrón Paracuellos en amarillo DocuVox (18-12-2026)
import os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageOps
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..', '..')
KIT = os.path.join(ROOT, 'assets', 'brand'); W, H = 1280, 720; ROJO = None
B = lambda n, s: ImageFont.truetype(f'{KIT}/BarlowCondensed-{n}.ttf', s)
bg = Image.new('RGB', (W, H), (14, 14, 15))
p = Image.open(os.path.join(HERE, '..', 'archivo', 'img', 'conde_moncloa_1988.jpg')).convert('L').convert('RGB').crop((0, 0, 380, 430))
p = ImageEnhance.Contrast(ImageOps.autocontrast(p, cutoff=1)).enhance(1.15)
ph = 760; p = p.resize((int(p.width * ph / p.height), ph), Image.LANCZOS)
ox = 1280 - int(380 * 760 / 430) + 40; oy = -20
p = ImageEnhance.Brightness(p).enhance(0.78)
m = Image.new('L', p.size, 255); md = ImageDraw.Draw(m)
for x in range(380): md.line([(x, 0), (x, p.height)], fill=int(255 * (x / 380) ** 1.6))
mv = Image.new('L', p.size, 255); mvd = ImageDraw.Draw(mv)
for y in range(140): mvd.line([(0, p.height - 1 - y), (p.width, p.height - 1 - y)], fill=int(255 * (y / 140)))
from PIL import ImageChops
m = ImageChops.multiply(m, mv)
bg.paste(p, (ox, oy), m)
v = Image.new('L', (W, H), 0); ImageDraw.Draw(v).ellipse([-250, -200, W + 250, H + 200], fill=255)
bg = Image.composite(bg, Image.new('RGB', (W, H), (8, 8, 9)), v.filter(ImageFilter.GaussianBlur(150)))
g = Image.new('L', (W, H)); gd = ImageDraw.Draw(g)
for x in range(W): gd.line([(x, 0), (x, H)], fill=max(0, int(245 - x * 0.27)))
im = Image.composite(Image.new('RGB', (W, H), (8, 8, 9)), bg, g); d = ImageDraw.Draw(im)
x0 = 58
logo = Image.open(f'{KIT}/DocuVox_Logo_Horizontal_Amarillo-Blanco.png').convert('RGBA'); lw = 210
logo = logo.resize((lw, int(logo.height * lw / logo.width)), Image.LANCZOS); import numpy as np
la = np.array(logo); yel = (la[...,0] > 200) & (la[...,1] > 180) & (la[...,2] < 120) & (la[...,3] > 200)
ROJO = tuple(int(v) for v in np.median(la[yel][:, :3], axis=0)); im.paste(logo, (x0, 52), logo)
# --- geometría medida sobre la miniatura modelo de Paracuellos (escala 1280x720) ---
cap = lambda f: -f.getbbox('H', anchor='ls')[1]
# línea pequeña (minúsculas, blanca): centro y≈200

# palabra grande: cap-top y=252, alto de mayúscula ≈100
f0 = B('SemiBold', 56); d.text((x0, 176), 'El banquero que asustó al poder', font=f0, fill=(255, 255, 255), anchor='lm')
big = 'MARIO CONDE'; size = 150
while d.textlength(big, font=B('Black', size)) > 690 and size > 70: size -= 2
f1 = B('Black', size); base = 252 + cap(f1)
d.text((x0 + 5, base + 5), big, font=f1, fill=(0, 0, 0), anchor='ls'); d.text((x0, base), big, font=f1, fill=(255, 255, 255), anchor='ls')
bigw = d.textlength(big, font=f1)
# caja roja: arriba y=402, alto ≈145, ancho ≈ ancho de la palabra grande
lines = ['¿FUERON A POR ÉL?']; s2 = 140; f2 = B('Black', s2)
bw = int(bigw) + 6
while max(d.textlength(t, font=f2) for t in lines) > bw - 36 and s2 > 40: s2 -= 2; f2 = B('Black', s2)
capH = cap(f2); gap = 16; bh = 145; bx = x0 + 4; yb = 402
d.rectangle([bx, yb, bx + bw, yb + bh], fill=ROJO)
tot = len(lines) * capH + (len(lines) - 1) * gap; ty = yb + (bh - tot) / 2 + capH
for i, t in enumerate(lines):
    tw = d.textlength(t, font=f2); d.text((bx + (bw - tw) / 2, ty + i * (capH + gap)), t, font=f2, fill=(11, 11, 12), anchor='ls')
# subtítulo: centro y≈626
sub = 'DOCUMENTAL COMPLETO · DE BANQUERO DE ORO A LA CÁRCEL'; s3 = 38; f3 = B('SemiBold', s3)
while d.textlength(sub, font=f3) > 700 and s3 > 24: s3 -= 1; f3 = B('SemiBold', s3)
d.text((x0 + 2, 626), sub, font=f3, fill=(225, 225, 225), anchor='lm')
tb = d.textbbox((x0 + 2, 626), sub, font=f3, anchor='lm')
d.ellipse([tb[2] + 14, 626 - 7, tb[2] + 28, 626 + 7], fill=ROJO)
out = os.path.join(HERE, 'miniatura.jpg'); im.save(out, quality=92)
im.resize((320, 180), Image.LANCZOS).save(os.path.join(HERE, 'miniatura_mini.jpg'), quality=90)
import json; json.dump({'gancho': [x0, base - cap(f1), int(x0 + bigw), base, cap(f1)], 'caja': [bx, yb, bx + bw, yb + bh, cap(f2)], 'textos': ['', big, lines[0]]}, open(out[:-4] + '_pila.json', 'w'))
print(ROJO, out, os.path.getsize(out), (bw, bh), size, s2, 'sub_right', tb[2])
