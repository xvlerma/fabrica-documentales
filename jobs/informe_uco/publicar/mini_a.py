import sys, json
sys.path.insert(0, 'fabrica'); import thumb as T
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter, ImageEnhance
W, H, M = 1280, 720, 64
OUT = 'jobs/informe_uco/publicar/mini_A'
# fondo: folio 137 real, muy oscurecido
bg = Image.open('jobs/informe_uco/archivo/folios/ep18_folio137.jpg').convert('L')
bg = ImageOps.fit(bg, (W, H), centering=(0.5, 0.35)); bg = ImageEnhance.Brightness(bg).enhance(0.28).filter(ImageFilter.GaussianBlur(2.2))
im = Image.merge('RGB', [bg] * 3)
# retrato B/N a la derecha (Estrasburgo, Pool Moncloa): recorte de Sánchez
p = Image.open('jobs/informe_uco/ai/sanchez_oficial2026.jpg').convert('RGB').crop((560, 0, 1420, 1080))
p = ImageOps.grayscale(p); p = ImageOps.autocontrast(p, cutoff=1); p = ImageEnhance.Contrast(p).enhance(1.45)
p = p.point(lambda v: int(255 * (v / 255) ** 1.7 * 0.92)); ph = 740; p = p.resize((int(p.width * ph / p.height), ph), Image.LANCZOS)
m = Image.new('L', p.size, 255); md = ImageDraw.Draw(m)
for x in range(200): md.line([(x, 0), (x, p.height)], fill=int(255 * x / 200))
im.paste(Image.merge('RGB', [p] * 3), (W - p.width + 20, 0), m)
# oscurece el fondo claro del retrato salvo la cara
fm = Image.new('L', (W, H), 0); ImageDraw.Draw(fm).ellipse([830, -10, 1170, 520], fill=255); fm = fm.filter(ImageFilter.GaussianBlur(70))
im = Image.composite(im, Image.eval(im, lambda v: int(v * 0.30)), fm)
# viñeta + degradado izquierdo para el texto
g = Image.new('L', (W, H)); gd = ImageDraw.Draw(g)
for x in range(int(W * .66)): gd.line([(x, 0), (x, H)], fill=int(255 * .93 * (1 - x / (W * .66)) ** .55))
im = Image.composite(Image.new('RGB', (W, H), T.NEGRO), im, g); d = ImageDraw.Draw(im)
F = lambda n, s: ImageFont.truetype(f'{T.KIT}/BarlowCondensed-{n}.ttf', s)
maxw = 690
L1 = ['SÁNCHEZ', 'THE ONE']; sg = 142
while max(d.textlength(l, font=F('Black', sg)) for l in L1) > maxw: sg -= 4
fg = F('Black', sg); lh = int(sg * .88)
C = ['EL INFORME', 'DE LA UCO']; sc = 112
while max(d.textlength(l, font=F('ExtraBold', sc)) for l in C) > maxw - 2 * int(sc * .145) and sc > 107: sc -= 1
fc = F('ExtraBold', sc); pad = int(sc * .145); clh = int(sc * 1.0)
cw = int(max(d.textlength(l, font=fc) for l in C)) + 2 * pad; ch = clh * len(C) + 2 * pad
cy = H - 44 - ch; gy = cy - 22 - lh * len(L1)
for i, l in enumerate(L1):
    y = gy + i * lh - fg.getbbox(l)[1] + 6
    d.text((M + 5, y + 5), l, font=fg, fill=(0, 0, 0)); d.text((M, y), l, font=fg, fill=(247, 245, 240))
d.rectangle([M, cy, M + cw, cy + ch], fill=T.Y)
for i, l in enumerate(C):
    bb = fc.getbbox(l); d.text((M + pad - bb[0] + (cw - 2 * pad - d.textlength(l, font=fc)) / 2, cy + pad + i * clh - fc.getbbox('A')[1]), l, font=fc, fill=T.NEGRO)
# línea pequeña bajo el logo
logo = Image.open(f'{T.KIT}/DocuVox_Logo_Horizontal_Amarillo-Blanco.png').convert('RGBA'); lw = 190
logo = logo.resize((lw, int(logo.height * lw / logo.width)), Image.LANCZOS); im.paste(logo, (M, 40), logo)
sub = 'LOS 22 EPISODIOS QUE PODRÍAN INCRIMINARLE'; fs = F('SemiBold', 38)
while d.textlength(sub, font=fs) > maxw: fs = F('SemiBold', fs.size - 1)
sy = 40 + logo.height + 22
d.ellipse([M, sy + 12, M + 14, sy + 26], fill=T.Y); d.text((M + 28, sy), sub, font=fs, fill=(225, 225, 225))
im.save(OUT + '.jpg', quality=93); im.resize((170, 96), Image.LANCZOS).save(OUT + '_170.jpg', quality=92)
gw = int(max(d.textlength(l, font=fg) for l in L1))
json.dump(dict(gancho=(M, gy, M + gw, gy + lh * len(L1), sg), caja=(M, cy, M + cw, cy + ch, sc), textos=['', 'SÁNCHEZ THE ONE', 'EL INFORME DE LA UCO']), open(OUT + '_pila.json', 'w'))
print(sg, sc, gy, cy, ch, 'sub', sy, fs.size)
