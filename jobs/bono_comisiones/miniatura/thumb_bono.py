# Miniatura «Bono, el honrado» — patrón Paracuellos en rojo (decisión de Joaquín 10-12-2026)
import os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageOps
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..', '..')
KIT = os.path.join(ROOT, 'assets', 'brand'); W, H = 1280, 720; ROJO = (196, 22, 28)
B = lambda n, s: ImageFont.truetype(f'{KIT}/BarlowCondensed-{n}.ttf', s)
bg = Image.new('RGB', (W, H), (14, 14, 15))
p = Image.open(os.path.join(HERE, '..', 'archivo', 'img', 'bono_retrato_prensa.jpg')).convert('L')
p = ImageEnhance.Contrast(ImageOps.autocontrast(p, cutoff=1)).enhance(1.2)
ph = 740; p = p.resize((int(p.width * ph / p.height), ph), Image.LANCZOS)
ox = 330; oy = -10
p = ImageEnhance.Brightness(p).enhance(0.78)
m = Image.new('L', p.size, 255); md = ImageDraw.Draw(m)
for x in range(380): md.line([(x, 0), (x, p.height)], fill=int(255 * (x / 380) ** 1.6))
mv = Image.new('L', p.size, 255); mvd = ImageDraw.Draw(mv)
for y in range(140): mvd.line([(0, p.height - 1 - y), (p.width, p.height - 1 - y)], fill=int(255 * (y / 140)))
from PIL import ImageChops
m = ImageChops.multiply(m, mv)
bg.paste(Image.merge('RGB', [p] * 3), (ox, oy), m)
v = Image.new('L', (W, H), 0); ImageDraw.Draw(v).ellipse([-250, -200, W + 250, H + 200], fill=255)
bg = Image.composite(bg, Image.new('RGB', (W, H), (8, 8, 9)), v.filter(ImageFilter.GaussianBlur(150)))
g = Image.new('L', (W, H)); gd = ImageDraw.Draw(g)
for x in range(W): gd.line([(x, 0), (x, H)], fill=max(0, int(245 - x * 0.27)))
im = Image.composite(Image.new('RGB', (W, H), (8, 8, 9)), bg, g); d = ImageDraw.Draw(im)
x0 = 58
logo = Image.open(f'{KIT}/DocuVox_Logo_Horizontal_Amarillo-Blanco.png').convert('RGBA'); lw = 210
logo = logo.resize((lw, int(logo.height * lw / logo.width)), Image.LANCZOS); im.paste(logo, (x0, 52), logo)
# línea pequeña
f0 = B('SemiBold', 54); d.text((x0 + 2, 122), 'JOSÉ BONO', font=f0, fill=(215, 215, 215))
# palabra grande
big = '“EL HONRADO”'; size = 190
while d.textlength(big, font=B('Black', size)) > 690 and size > 90: size -= 4
f1 = B('Black', size); bb1 = d.textbbox((0, 0), big, font=f1)
y1 = 218 - bb1[1]
d.text((x0 + 5, y1 + 5), big, font=f1, fill=(0, 0, 0)); d.text((x0, y1), big, font=f1, fill=(255, 255, 255))
yb = 218 - bb1[1] + bb1[3] + 28
# caja roja proporcional, texto centrado
lines = ['HASTA QUE SE DEMUESTRE', 'LO CONTRARIO']; s2 = 78
f2 = B('Black', s2)
while max(d.textlength(t, font=f2) for t in lines) > 640 and s2 > 40: s2 -= 2; f2 = B('Black', s2)
lh = [d.textbbox((0, 0), t, font=f2) for t in lines]; gap = 6
tw = max(b[2] - b[0] for b in lh); th = sum(b[3] - b[1] for b in lh) + gap
padx, pady = 28, 22; bw, bh = tw + 2 * padx, th + 2 * pady
d.rectangle([x0 - 4, yb, x0 - 4 + bw, yb + bh], fill=ROJO)
cy = yb + pady
for t, b in zip(lines, lh):
    tx = x0 - 4 + (bw - (b[2] - b[0])) / 2 - b[0]; d.text((tx, cy - b[1]), t, font=f2, fill=(255, 255, 255)); cy += b[3] - b[1] + gap
# subtítulo
sub = 'DOCUMENTAL COMPLETO · COMISIONES Y FACTURAS DE «ESCANEAR»'; s3 = 34; f3 = B('SemiBold', s3)
while d.textlength(sub, font=f3) > 690 and s3 > 24: s3 -= 1; f3 = B('SemiBold', s3)
ys = min(yb + bh + 26, 620); d.text((x0 + 2, ys), sub, font=f3, fill=(205, 205, 205))
tb = d.textbbox((x0 + 2, ys), sub, font=f3)
d.ellipse([tb[2] + 14, (tb[1] + tb[3]) // 2 - 7, tb[2] + 28, (tb[1] + tb[3]) // 2 + 7], fill=ROJO)
out = os.path.join(HERE, 'miniatura_honrado.jpg'); im.save(out, quality=92)
im.resize((320, 180), Image.LANCZOS).save(os.path.join(HERE, 'miniatura_honrado_mini.jpg'), quality=90)
print(out, os.path.getsize(out), (bw, bh), size, 'sub_right', tb[2])
