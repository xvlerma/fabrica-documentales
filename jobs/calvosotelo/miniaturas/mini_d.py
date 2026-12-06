import sys, json, os
sys.path.insert(0, 'fabrica'); import thumb as T
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter
W, H, M = 1280, 720, 64
p = Image.open('jobs/calvosotelo/ai_free/cs_v1_camioneta_velazquez.jpg').convert('RGB')
im = T._grade(ImageOps.fit(p, (W, H), centering=(0.7, 0.5)))
g = Image.new('L', (W, H)); gd = ImageDraw.Draw(g)
for x in range(int(W * .62)): gd.line([(x, 0), (x, H)], fill=int(255 * .92 * (1 - x / (W * .62)) ** .6))
im = Image.composite(Image.new('RGB', (W, H), T.NEGRO), im, g)
F = lambda n, s: ImageFont.truetype(f'{T.KIT}/BarlowCondensed-{n}.ttf', s)
d = ImageDraw.Draw(im); maxw = 704 - M
# titular grande en dos líneas: CALVO / SOTELO
L1 = ['CALVO', 'SOTELO']; sg = 160
while max(d.textlength(l, font=F('Black', sg)) for l in L1) > maxw: sg -= 5
fg = F('Black', sg); lh = int(sg * .88)
# caja amarilla en dos líneas: ASESINADO / POR UN SOCIALISTA
C = ['ASESINADO POR', 'UN SOCIALISTA']; sc = 112
while max(d.textlength(l, font=F('ExtraBold', sc)) for l in C) > maxw - 2 * int(sc * .145) and sc > 107: sc -= 1
fc = F('ExtraBold', sc); pad = int(sc * .145); clh = int(sc * 1.0)
cw = int(max(d.textlength(l, font=fc) for l in C)) + 2 * pad; ch = clh * len(C) + 2 * pad
cy = H - M - ch; gy = cy - 26 - lh * len(L1)
sc_ = Image.new('L', (W, H), 0); ImageDraw.Draw(sc_).rectangle([0, gy - 60, 790, H], fill=228)
im = Image.composite(Image.new('RGB', (W, H), T.NEGRO), im, sc_.filter(ImageFilter.GaussianBlur(70))); d = ImageDraw.Draw(im)
for i, l in enumerate(L1):
    y = gy + i * lh - fg.getbbox(l)[1] + 6
    d.text((M + 5, y + 5), l, font=fg, fill=(0, 0, 0)); d.text((M, y), l, font=fg, fill=(247, 245, 240))
d.rectangle([M, cy, M + cw, cy + ch], fill=T.Y)
for i, l in enumerate(C):
    bb = fc.getbbox(l); d.text((M + pad - bb[0], cy + pad + i * clh - fc.getbbox('A')[1]), l, font=fc, fill=T.NEGRO)
logo = Image.open(f'{T.KIT}/DocuVox_Logo_Horizontal_Amarillo-Blanco.png').convert('RGBA'); lw = 190
logo = logo.resize((lw, int(logo.height * lw / logo.width)), Image.LANCZOS); im.paste(logo, (M, 48), logo)
out = 'jobs/calvosotelo/miniaturas/D.jpg'; im.save(out, quality=93)
im.resize((170, 96), Image.LANCZOS).save('jobs/calvosotelo/miniaturas/D_170.jpg', quality=92)
gw = int(max(d.textlength(l, font=fg) for l in L1))
json.dump(dict(gancho=(M, gy, M + gw, gy + lh * len(L1), sg), caja=(M, cy, M + cw, cy + ch, sc), textos=['', 'CALVO SOTELO', 'ASESINADO POR UN SOCIALISTA']), open('jobs/calvosotelo/miniaturas/D_pila.json', 'w'))
print(sg, sc, gy, cy, ch)
