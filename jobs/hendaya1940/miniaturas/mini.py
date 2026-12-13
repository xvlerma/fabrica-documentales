import sys, json, random
sys.path.insert(0, 'fabrica'); import thumb as T
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter
W, H, M = 1280, 720, 64
def make(out, box_color, box_text):
    p = Image.open('jobs/hendaya1940/archivo/img/franco_1940.jpg').convert('L')
    p = ImageOps.autocontrast(p, cutoff=1)
    ph = H; pw = int(p.width * ph / p.height); p = p.resize((pw, ph), Image.LANCZOS).filter(ImageFilter.GaussianBlur(.8))
    canvas = Image.new('L', (W, H), 11)
    x0 = W - pw - 20; canvas.paste(p, (x0, 0))
    # relleno lateral derecho (fundido) si sobra
    im = Image.merge('RGB', [canvas.point(lambda v: int(v * .97)), canvas.point(lambda v: int(v * .95)), canvas.point(lambda v: int(v * .92))])
    g = Image.new('L', (W, H)); gd = ImageDraw.Draw(g); FADE = x0 + 230
    for x in range(FADE): gd.line([(x, 0), (x, H)], fill=255 if x < x0 else int(255 * (1 - (x - x0) / (FADE - x0)) ** .8))
    gr = Image.new('L', (W, H)); gd = ImageDraw.Draw(gr)
    for x in range(W - 60, W): gd.line([(x, 0), (x, H)], fill=int(255 * (x - (W - 60)) / 60))
    im = Image.composite(Image.new('RGB', (W, H), T.NEGRO), im, g)
    im = Image.composite(Image.new('RGB', (W, H), T.NEGRO), im, gr)
    F = lambda n, s: ImageFont.truetype(f'{T.KIT}/BarlowCondensed-{n}.ttf', s)
    d = ImageDraw.Draw(im); maxw = 636
    big = 'HENDAYA'; sg = 175
    while d.textlength(big, font=F('Black', sg)) > maxw: sg -= 5
    fg = F('Black', sg)
    C = ['¿POR QUÉ', 'NO ENTRÓ', 'ESPAÑA?']; sc = 108
    while max(d.textlength(l, font=F('ExtraBold', sc)) for l in C) > maxw - 2 * int(sc * .145) and sc > 107: sc -= 1
    fc = F('ExtraBold', sc); pad = int(sc * .1); clh = int(sc * 1.0)
    cw = int(max(d.textlength(l, font=fc) for l in C)) + 2 * pad; ch = clh * len(C) + 2 * pad
    sub = F('SemiBold', 40); small = F('SemiBold', 50)
    cy = H - 24 - 46 - ch; gy = cy - 22 - int(sg * .78)
    d.text((M + 3, gy - 56), 'FRANCO Y HITLER', font=small, fill=(170, 170, 170))
    d.ellipse([M - 2, gy - 56 + 20, M + 8, gy - 56 + 30], fill=T.Y) if False else None
    y = gy - fg.getbbox(big)[1] + 4
    d.text((M + 5, y + 5), big, font=fg, fill=(0, 0, 0)); d.text((M, y), big, font=fg, fill=(247, 245, 240))
    d.rectangle([M, cy, M + cw, cy + ch], fill=box_color)
    tc = T.NEGRO if box_color == T.Y else (255, 255, 255)
    for i, l in enumerate(C):
        d.text((M + (cw - d.textlength(l, font=fc)) / 2, cy + pad + i * clh - fc.getbbox('A')[1]), l, font=fc, fill=tc)
    d.text((M, cy + ch + 14), 'DOCUMENTAL COMPLETO · 23 DE OCTUBRE DE 1940', font=sub, fill=(247, 245, 240))
    logo = Image.open(f'{T.KIT}/DocuVox_Logo_Horizontal_Amarillo-Blanco.png').convert('RGBA'); lw = 190
    logo = logo.resize((lw, int(logo.height * lw / logo.width)), Image.LANCZOS); im.paste(logo, (M, 48), logo)
    im.save(out + '.jpg', quality=93); im.resize((170, 96), Image.LANCZOS).save(out + '_170.jpg', quality=92)
    gw = int(d.textlength(big, font=fg))
    json.dump(dict(gancho=(M, gy, M + gw, gy + int(sg * .78), sg), caja=(M, cy, M + cw, cy + ch, sc), textos=['DOCUMENTAL COMPLETO', 'HENDAYA', '¿POR QUÉ NO ENTRÓ ESPAÑA?']), open(out + '_pila.json', 'w'))
    print(out, sg, sc, cw)
make('jobs/hendaya1940/miniaturas/A', T.Y, 0)
make('jobs/hendaya1940/miniaturas/B', (200, 25, 25), 0)
