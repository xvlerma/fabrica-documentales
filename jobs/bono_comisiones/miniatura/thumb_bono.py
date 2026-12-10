# Miniatura «Bono, el honrado» — patrón Paracuellos en rojo (decisión de Joaquín 10-12-2026)
import os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageOps
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..', '..')
KIT = os.path.join(ROOT, 'assets', 'brand'); W, H = 1280, 720; ROJO = (196, 22, 28)
B = lambda n, s: ImageFont.truetype(f'{KIT}/BarlowCondensed-{n}.ttf', s)
bg = Image.new('RGB', (W, H), (14, 14, 15))
p = Image.open(os.path.join(HERE, '..', 'archivo', 'img', 'bono_retrato_prensa.jpg')).convert('RGB')
p = ImageEnhance.Contrast(ImageOps.autocontrast(p, cutoff=1)).enhance(1.15)
ph = 740; p = p.resize((int(p.width * ph / p.height), ph), Image.LANCZOS)
ox = 235; oy = -10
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
la = np.array(logo); yel = (la[...,0] > 200) & (la[...,1] > 180) & (la[...,2] < 120) & (la[...,3] > 0)
la[yel, 0], la[yel, 1], la[yel, 2] = ROJO; logo = Image.fromarray(la); im.paste(logo, (x0, 52), logo)
# --- geometría medida sobre la miniatura modelo de Paracuellos (escala 1280x720) ---
cap = lambda f: -f.getbbox('H', anchor='ls')[1]
# línea pequeña (minúsculas, blanca): centro y≈200
f0 = B('SemiBold', 64); d.text((x0, 200), 'Las comisiones de', font=f0, fill=(255, 255, 255), anchor='lm')
# palabra grande: cap-top y=252, alto de mayúscula ≈100
big = 'JOSÉ BONO'; size = 150
while d.textlength(big, font=B('Black', size)) > 735 and size > 90: size -= 2
f1 = B('Black', size); base = 252 + cap(f1)
d.text((x0 + 5, base + 5), big, font=f1, fill=(0, 0, 0), anchor='ls'); d.text((x0, base), big, font=f1, fill=(255, 255, 255), anchor='ls')
bigw = d.textlength(big, font=f1)
# caja roja: arriba y=402, alto ≈145, ancho ≈ ancho de la palabra grande
lines = ['DOCUMENTAL COMPLETO']; s2 = 110; f2 = B('Black', s2)
bw = int(bigw) + 6
while max(d.textlength(t, font=f2) for t in lines) > bw - 36 and s2 > 40: s2 -= 2; f2 = B('Black', s2)
capH = cap(f2); gap = 16; bh = 145; bx = x0 + 4; yb = 402
d.rectangle([bx, yb, bx + bw, yb + bh], fill=ROJO)
tot = len(lines) * capH + (len(lines) - 1) * gap; ty = yb + (bh - tot) / 2 + capH
for i, t in enumerate(lines):
    tw = d.textlength(t, font=f2); d.text((bx + (bw - tw) / 2, ty + i * (capH + gap)), t, font=f2, fill=(255, 255, 255), anchor='ls')
# subtítulo: centro y≈626
sub = 'LAS FACTURAS DE «ESCANEAR» Y LO QUE DICEN LAS FUENTES'; s3 = 38; f3 = B('SemiBold', s3)
while d.textlength(sub, font=f3) > 700 and s3 > 24: s3 -= 1; f3 = B('SemiBold', s3)
d.text((x0 + 2, 626), sub, font=f3, fill=(225, 225, 225), anchor='lm')
tb = d.textbbox((x0 + 2, 626), sub, font=f3, anchor='lm')
d.ellipse([tb[2] + 14, 626 - 7, tb[2] + 28, 626 + 7], fill=ROJO)
out = os.path.join(HERE, 'miniatura_honrado.jpg'); im.save(out, quality=92)
im.resize((320, 180), Image.LANCZOS).save(os.path.join(HERE, 'miniatura_honrado_mini.jpg'), quality=90)
print(out, os.path.getsize(out), (bw, bh), size, s2, 'sub_right', tb[2])
