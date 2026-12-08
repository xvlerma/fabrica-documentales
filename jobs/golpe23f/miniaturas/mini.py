import sys, json
sys.path.insert(0, 'fabrica'); import thumb as T
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter
W, H, M = 1280, 720, 64
src = Image.open('jobs/golpe23f/ai/general_en_pie.jpg').convert('RGB')
sc = 1.0; src = src.resize((int(src.width * 0.9), int(src.height * 0.9) * 1), Image.LANCZOS)
base = Image.new('RGB', (W, H), T.NEGRO)
mk = Image.new('L', src.size, 255); _d = ImageDraw.Draw(mk)
for x in range(260): _d.line([(x, 0), (x, src.height)], fill=int(255 * (x / 260) ** 1.4))
base.paste(src, (330, (H - src.height) // 2 + 6), mk)
im = T._grade(base)
g = Image.new('L', (W, H)); gd = ImageDraw.Draw(g)
for x in range(int(W * .66)): gd.line([(x, 0), (x, H)], fill=int(255 * .95 * (1 - x / (W * .66)) ** .55))
im = Image.composite(Image.new('RGB', (W, H), T.NEGRO), im, g)
F = lambda n, s: ImageFont.truetype(f'{T.KIT}/BarlowCondensed-{n}.ttf', s)
d = ImageDraw.Draw(im); maxw = 704 - M
L1 = ['¿QUIÉN', 'SABÍA?']; sg = 190
while max(d.textlength(l, font=F('Black', sg)) for l in L1) > maxw: sg -= 5
fg = F('Black', sg); lh = int(sg * .88)
C = ['156 PAPELES']; sc_ = 112
while max(d.textlength(l, font=F('ExtraBold', sc_)) for l in C) > maxw - 2 * int(sc_ * .145) and sc_ > 107: sc_ -= 1
fc = F('ExtraBold', sc_); pad = int(sc_ * .145); clh = int(sc_ * 1.0)
cw = int(max(d.textlength(l, font=fc) for l in C)) + 2 * pad; ch = clh * len(C) + 2 * pad
cy = H - M - ch; gy = cy - 30 - lh * len(L1)
for i, l in enumerate(L1):
    y = gy + i * lh - fg.getbbox(l)[1] + 6
    d.text((M + 5, y + 5), l, font=fg, fill=(0, 0, 0)); d.text((M, y), l, font=fg, fill=(247, 245, 240))
d.rectangle([M, cy, M + cw, cy + ch], fill=T.Y)
for i, l in enumerate(C):
    bb = fc.getbbox(l); d.text((M + pad - bb[0], cy + pad + i * clh - fc.getbbox('A')[1]), l, font=fc, fill=T.NEGRO)
logo = Image.open(f'{T.KIT}/DocuVox_Logo_Horizontal_Amarillo-Blanco.png').convert('RGBA'); lw = 190
logo = logo.resize((lw, int(logo.height * lw / logo.width)), Image.LANCZOS); im.paste(logo, (M, 48), logo)
im.save('jobs/golpe23f/miniaturas/A.jpg', quality=93)
im.resize((170, 96), Image.LANCZOS).save('jobs/golpe23f/miniaturas/A_170.jpg', quality=92)
gw = int(max(d.textlength(l, font=fg) for l in L1))
json.dump(dict(gancho=(M, gy, M + gw, gy + lh * len(L1), sg), caja=(M, cy, M + cw, cy + ch, sc_), textos=['', '¿QUIÉN SABÍA?', '156 PAPELES']), open('jobs/golpe23f/miniaturas/A_pila.json', 'w'))
print(sg, sc_, gy, cy, ch, gy + lh * 2)
