import sys, json
sys.path.insert(0, 'fabrica'); import thumb as T
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter
W, H, M = 1280, 720, 64
p = Image.open('jobs/lorca/archivo/img/lorca_huerta_1932.jpg').convert('L')
p = ImageOps.autocontrast(p, cutoff=1)
ph = H; pw = int(p.width * ph / p.height); p = p.resize((pw, ph), Image.LANCZOS)
canvas = Image.new('L', (W, H), 11)
x0 = W - pw + 40; canvas.paste(p, (x0, 0))
im = Image.merge('RGB', [canvas.point(lambda v: int(v * .97)), canvas.point(lambda v: int(v * .95)), canvas.point(lambda v: int(v * .92))])
g = Image.new('L', (W, H)); gd = ImageDraw.Draw(g)
FADE = x0 + 280
for x in range(FADE): gd.line([(x, 0), (x, H)], fill=255 if x < x0 else int(255 * (1 - (x - x0) / (FADE - x0)) ** .8))
im = Image.composite(Image.new('RGB', (W, H), T.NEGRO), im, g)
F = lambda n, s: ImageFont.truetype(f'{T.KIT}/BarlowCondensed-{n}.ttf', s)
d = ImageDraw.Draw(im); maxw = 640 - M
L1 = ['LORCA']; sg = 230
while max(d.textlength(l, font=F('Black', sg)) for l in L1) > maxw: sg -= 5
fg = F('Black', sg)
C = ['¿QUIÉN LO', 'ORDENÓ?']; sc = 122
while max(d.textlength(l, font=F('ExtraBold', sc)) for l in C) > maxw - 2 * int(sc * .145) and sc > 107: sc -= 1
fc = F('ExtraBold', sc); pad = int(sc * .145); clh = int(sc * 1.0)
cw = int(max(d.textlength(l, font=fc) for l in C)) + 2 * pad; ch = clh * len(C) + 2 * pad
sub = F('SemiBold', 40); subtxt = 'DOCUMENTAL COMPLETO · GRANADA, 1936'
cy = H - M - 46 - ch; gy = cy - 22 - int(sg * .78)
for i, l in enumerate(L1):
    y = gy - fg.getbbox(l)[1] + 4
    d.text((M + 5, y + 5), l, font=fg, fill=(0, 0, 0)); d.text((M, y), l, font=fg, fill=(247, 245, 240))
d.rectangle([M, cy, M + cw, cy + ch], fill=T.Y)
for i, l in enumerate(C):
    bb = fc.getbbox(l); d.text((M + (cw - d.textlength(l, font=fc)) / 2 - bb[0] * 0, cy + pad + i * clh - fc.getbbox('A')[1]), l, font=fc, fill=T.NEGRO)
d.text((M, cy + ch + 14), subtxt, font=sub, fill=(247, 245, 240))
logo = Image.open(f'{T.KIT}/DocuVox_Logo_Horizontal_Amarillo-Blanco.png').convert('RGBA'); lw = 190
logo = logo.resize((lw, int(logo.height * lw / logo.width)), Image.LANCZOS); im.paste(logo, (M, 48), logo)
im.save('jobs/lorca/miniaturas/A.jpg', quality=93); im.resize((170, 96), Image.LANCZOS).save('jobs/lorca/miniaturas/A_170.jpg', quality=92)
gw = int(max(d.textlength(l, font=fg) for l in L1))
json.dump(dict(gancho=(M, gy, M + gw, gy + int(sg * .78), sg), caja=(M, cy, M + cw, cy + ch, sc), textos=['DOCUMENTAL COMPLETO', 'LORCA', '¿QUIÉN LO ORDENÓ?']), open('jobs/lorca/miniaturas/A_pila.json', 'w'))
print(sg, sc, gy, cy, ch)
