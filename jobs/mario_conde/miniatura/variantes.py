# Variantes de estructura (18-12-2026): mismo logo arriba-izq, colores, foto y caja; distribución distinta
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageOps, ImageChops
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..', '..'); KIT = os.path.join(ROOT, 'assets', 'brand')
W, H = 1280, 720; Y = (242, 255, 0); NEG = (11, 11, 12); FONDO = (8, 8, 9)
B = lambda n, s: ImageFont.truetype(f'{KIT}/BarlowCondensed-{n}.ttf', s)
cap = lambda f: -f.getbbox('H', anchor='ls')[1]
def foto(crop, h):
    p = Image.open(os.path.join(HERE, '..', 'archivo', 'img', 'conde_moncloa_1988.jpg')).convert('L').crop(crop)
    p = ImageEnhance.Contrast(ImageOps.autocontrast(p, cutoff=1)).enhance(1.15).convert('RGB')
    return ImageEnhance.Brightness(p.resize((int(p.width * h / p.height), h), Image.LANCZOS)).enhance(0.8)
def fundido(p, izq=0, der=0, abajo=0):
    m = Image.new('L', p.size, 255); d = ImageDraw.Draw(m)
    for x in range(izq): d.line([(x, 0), (x, p.height)], fill=int(255 * (x / izq) ** 1.6))
    for x in range(der): d.line([(p.width - 1 - x, 0), (p.width - 1 - x, p.height)], fill=int(255 * (x / der) ** 1.6))
    m2 = Image.new('L', p.size, 255); d2 = ImageDraw.Draw(m2)
    for y in range(abajo): d2.line([(0, p.height - 1 - y), (p.width, p.height - 1 - y)], fill=int(255 * (y / abajo)))
    return ImageChops.multiply(m, m2)
def logo(im):
    l = Image.open(f'{KIT}/DocuVox_Logo_Horizontal_Amarillo-Blanco.png').convert('RGBA'); lw = 210
    l = l.resize((lw, int(l.height * lw / l.width)), Image.LANCZOS); im.paste(l, (58, 52), l)
def caja(d, x, y, txt, size, pad=(26, 20), fg=NEG, bg=Y):
    f = B('Black', size); tw = d.textlength(txt, font=f); c = cap(f)
    d.rectangle([x, y, x + tw + 2 * pad[0], y + c + 2 * pad[1]], fill=bg)
    d.text((x + pad[0], y + pad[1] + c), txt, font=f, fill=fg, anchor='ls'); return x + tw + 2 * pad[0], y + c + 2 * pad[1]
def sombra(d, xy, t, f, fill=(255, 255, 255), anchor='ls', off=5):
    d.text((xy[0] + off, xy[1] + off), t, font=f, fill=(0, 0, 0), anchor=anchor); d.text(xy, t, font=f, fill=fill, anchor=anchor)

# A · ESPEJO: foto a la izquierda, texto alineado a la derecha
im = Image.new('RGB', (W, H), FONDO); p = foto((0, 0, 380, 430), 740)
im.paste(p, (40, 0), fundido(p, izq=120, der=330, abajo=140)); d = ImageDraw.Draw(im); logo(im); R = 1222
d.text((R, 170), 'El banquero que asustó al poder', font=B('SemiBold', 50), fill=(235, 235, 235), anchor='rm')
f1 = B('Black', 150); sombra(d, (R, 330), 'MARIO CONDE', f1, anchor='rs')
f2 = B('Black', 92); tw = d.textlength('¿FUERON A POR ÉL?', font=f2); caja(d, R - tw - 52, 372, '¿FUERON A POR ÉL?', 92)
d.text((R, 640), 'DOCUMENTAL COMPLETO · DE BANQUERO DE ORO A LA CÁRCEL', font=B('SemiBold', 34), fill=(225, 225, 225), anchor='rm')
im.save(os.path.join(HERE, 'var_A_espejo.jpg'), quality=92)

# B · CARTEL: foto centrada grande, nombre enorme abajo a lo ancho, caja como sello inclinado junto a la cara
im = Image.new('RGB', (W, H), FONDO); p = foto((0, 0, 380, 330), 600)
im.paste(p, ((W - p.width) // 2 + 170, 0), fundido(p, izq=220, der=220, abajo=220)); d = ImageDraw.Draw(im)
g = Image.new('L', (W, H)); gd = ImageDraw.Draw(g)
for y in range(H): gd.line([(0, y), (W, y)], fill=max(0, min(255, int((y - 380) * 1.4))))
im = Image.composite(Image.new('RGB', (W, H), FONDO), im, g); d = ImageDraw.Draw(im); logo(im)
f1 = B('Black', 230); sombra(d, (W // 2, 668), 'MARIO CONDE', f1, anchor='ms', off=7)
d.text((W // 2, 452), 'DE BANQUERO DE ORO A LA CÁRCEL', font=B('SemiBold', 44), fill=Y, anchor='ms')
st = Image.new('RGBA', (760, 180), (0, 0, 0, 0)); sd = ImageDraw.Draw(st); caja(sd, 10, 10, '¿FUERON A POR ÉL?', 84)
st = st.rotate(6, resample=Image.BICUBIC, expand=True); im.paste(st, (40, 170), st)
d = ImageDraw.Draw(im); d.text((58, 150), 'DOCUMENTAL COMPLETO', font=B('SemiBold', 34), fill=(225, 225, 225), anchor='ls')
im.save(os.path.join(HERE, 'var_B_cartel.jpg'), quality=92)

# C · BANDA: foto a sangre en la mitad derecha, banda amarilla a todo el ancho con la pregunta, nombre arriba
im = Image.new('RGB', (W, H), FONDO); p = foto((0, 0, 380, 400), 720)
im.paste(p, (W - p.width + 20, 0), fundido(p, izq=260)); d = ImageDraw.Draw(im); logo(im)
d.text((58, 190), 'Banesto · intervenido el 28 de diciembre de 1993', font=B('SemiBold', 44), fill=(230, 230, 230), anchor='ls')
f1 = B('Black', 160); sombra(d, (54, 352), 'MARIO', f1); sombra(d, (54, 352 + 10), '', f1)
sombra(d, (54 + d.textlength('MARIO ', font=f1), 352), 'CONDE', f1, fill=Y)
d.rectangle([0, 430, W, 560], fill=Y); f2 = B('Black', 100)
d.text((58, 430 + 65 + cap(f2) // 2), '¿CAYÓ POR SUS CUENTAS O FUERON A POR ÉL?'[:0] + '¿FUERON A POR ÉL?', font=f2, fill=NEG, anchor='ls')
d.text((58, 640), 'DOCUMENTAL COMPLETO · DE BANQUERO DE ORO A LA CÁRCEL', font=B('SemiBold', 34), fill=(225, 225, 225), anchor='lm')
im.save(os.path.join(HERE, 'var_C_banda.jpg'), quality=92)
for n in ('A_espejo', 'B_cartel', 'C_banda'): Image.open(os.path.join(HERE, f'var_{n}.jpg')).resize((640, 360)).save(f'/tmp/v_{n}.jpg')
