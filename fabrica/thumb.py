"""Miniatura de YouTube con el Design System DocuVox (1280×720).

Uso:
  python fabrica/thumb.py salida.jpg --foto retrato.png --fondo documento.png \
      --grande "PUCHERAZO" --caja "DEL 36" --sub "LAS ELECCIONES DE FEBRERO" [--recorte x0,y0,x1,y1]

Reglas: foto real de archivo en B/N a la derecha; palabra grande blanca (Barlow Condensed Black) y segunda
parte en la caja amarilla #F2FF00 con letra negra; línea secundaria gris con el punto amarillo; logo arriba a la
izquierda; esquina inferior derecha libre (duración de YouTube). Comprueba la lectura a 320×180 (se guarda _mini)."""
import os, sys, argparse
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.join(os.path.dirname(HERE), 'assets', 'brand')
W, H, Y = 1280, 720, (242, 255, 0)
TXT_CAJA = (10, 10, 10)   # letra de la caja (blanca si el acento es rojo)

def make(out, foto, grande, caja, sub='', fondo=None, recorte=None, fondo_recorte=None, color=True, voltear=False, dx=0, pre=''):
    if fondo:
        bg = Image.open(fondo).convert('RGB' if color else 'L')
        if fondo_recorte: bg = bg.crop(fondo_recorte)
        bg = ImageOps.fit(bg, (W, H)); bg = ImageEnhance.Brightness(bg).enhance(0.38).filter(ImageFilter.GaussianBlur(1.2))
    else: bg = Image.new('RGB' if color else 'L', (W, H), (18, 18, 18) if color else 18)
    im = bg if color else Image.merge('RGB', [bg] * 3)
    p = Image.open(foto).convert('RGB' if color else 'L')
    if recorte: p = p.crop(recorte)
    if voltear: p = ImageOps.mirror(p)
    p = ImageEnhance.Contrast(ImageOps.autocontrast(p, cutoff=1)).enhance(1.25)
    if color: p = ImageEnhance.Color(p).enhance(1.18)
    ph = 760; p = p.resize((int(p.width * ph / p.height), ph), Image.LANCZOS)
    m = Image.new('L', p.size, 255); md = ImageDraw.Draw(m)
    for x in range(260): md.line([(x, 0), (x, p.height)], fill=int(255 * x / 260))
    im.paste(p if color else Image.merge('RGB', [p] * 3), (W - p.width + 60 + dx, -10), m)
    v = Image.new('L', (W, H), 0); ImageDraw.Draw(v).ellipse([-300, -250, W + 300, H + 250], fill=255)
    im = Image.composite(im, Image.new('RGB', (W, H)), v.filter(ImageFilter.GaussianBlur(160)))
    g = Image.new('L', (W, H)); gd = ImageDraw.Draw(g)
    for x in range(W): gd.line([(x, 0), (x, H)], fill=max(0, int(225 - x * 0.30)))
    im = Image.composite(Image.new('RGB', (W, H)), im, g); d = ImageDraw.Draw(im)
    B = lambda n, s: ImageFont.truetype(f'{KIT}/BarlowCondensed-{n}.ttf', s)
    x0 = 58; size = 178
    while d.textlength(grande, font=B('Black', size)) > 720 and size > 90: size -= 6
    f1 = B('Black', size)
    gy0 = 180 + (28 if pre else 0)   # con texto previo, el gancho baja un poco
    if pre:
        fp = B('SemiBold', 56)   # el kit solo trae SemiBold como peso más ligero
        d.text((x0 + 3, 160 + 3), pre, font=fp, fill=(0, 0, 0)); d.text((x0, 160), pre, font=fp, fill=(235, 235, 235))
    d.text((x0 + 5, gy0 + 5), grande, font=f1, fill=(0, 0, 0)); d.text((x0, gy0), grande, font=f1, fill=(255, 255, 255))
    size2 = 150
    while d.textlength(caja, font=B('Black', size2)) > 700 and size2 > 70: size2 -= 6
    f2 = B('Black', size2); bb = d.textbbox((0, 0), caja, font=f2); tw, th = bb[2] - bb[0], bb[3] - bb[1]
    d.rectangle([x0 - 6, 400, x0 + tw + 30, 400 + th + 46], fill=Y); d.text((x0 + 12, 400 + 23 - bb[1]), caja, font=f2, fill=TXT_CAJA)
    if sub:
        f3 = B('SemiBold', 40); d.text((x0 + 2, 600), sub.upper(), font=f3, fill=(205, 205, 205))
        tb = d.textbbox((x0 + 2, 600), sub.upper(), font=f3); d.ellipse([tb[2] + 14, 615, tb[2] + 28, 629], fill=Y)
    logo = Image.open(f'{KIT}/DocuVox_Logo_Horizontal_Amarillo-Blanco.png').convert('RGBA'); lw = 210
    if Y != (242, 255, 0): logo = _recolor_logo(logo)
    logo = logo.resize((lw, int(logo.height * lw / logo.width)), Image.LANCZOS); im.paste(logo, (x0, 52), logo)
    im.save(out, quality=93); im.resize((320, 180), Image.LANCZOS).save(os.path.splitext(out)[0] + '_mini.jpg', quality=90)
    return out

# ===================== Design System DocuVox v2 (docs/MINIATURAS.md, 4-12-2026) =====================
def _recolor_logo(logo):
    """Sustituye el amarillo del logo por el acento elegido (conserva el blanco)."""
    px = logo.load()
    for x in range(logo.width):
        for y in range(logo.height):
            r, g, b, a = px[x, y]
            if a and r > 150 and g > 150 and b < 140 and abs(r - g) < 60: px[x, y] = (*Y, a)
    return logo
NEGRO = (11, 11, 12)
PILA = {}   # cajas reales de etiqueta, gancho y caja (las lee miniatura_check.py)
def _grade(p):
    """Grading común: contraste +12 %, saturación al 85 %, temperatura +4 cálida, negro mínimo #0B0B0C, grano monocromo 3 %."""
    import random
    p = ImageEnhance.Contrast(p.convert('RGB')).enhance(1.12)
    p = ImageEnhance.Color(p).enhance(0.85)
    r, g, b = p.split(); r = r.point(lambda v: min(255, v + 4)); b = b.point(lambda v: max(0, v - 4))
    p = Image.merge('RGB', (r, g, b)).point(lambda v: max(11, v))
    n = Image.effect_noise(p.size, 18).convert('L')
    return Image.blend(p, Image.merge('RGB', (n, n, n)), 0.03)

def make2(out, foto, gancho, caja, plantilla='B', etiqueta=None, recorte=None, centrado=(0.5, 0.5)):
    """Plantillas: A sujeto a la derecha, B escena a sangre con texto abajo a la izquierda,
    C dato (gancho = número de 260 px), D serie (etiqueta negra con texto amarillo sobre el gancho)."""
    M = 64
    p = Image.open(foto).convert('RGB')
    if recorte: p = p.crop(recorte)
    im = _grade(ImageOps.fit(p, (W, H), centering=centrado))
    if plantilla == 'C': im = ImageEnhance.Brightness(im).enhance(0.55)
    g = Image.new('L', (W, H)); gd = ImageDraw.Draw(g)
    if plantilla == 'A':
        for x in range(int(W * .55)): gd.line([(x, 0), (x, H)], fill=int(255 * .88 * (1 - x / (W * .55))))
    else:   # degradado izquierdo + inferior para el texto abajo a la izquierda
        for x in range(int(W * .55)): gd.line([(x, 0), (x, H)], fill=int(255 * .88 * (1 - x / (W * .55)) ** .7))
        g2 = Image.new('L', (W, H)); g2d = ImageDraw.Draw(g2)
        for y in range(int(H * .45), H): g2d.line([(0, y), (W, y)], fill=int(255 * .88 * (y - H * .45) / (H * .55)))
        from PIL import ImageChops; g = ImageChops.lighter(g, g2)
    im = Image.composite(Image.new('RGB', (W, H), NEGRO), im, g); d = ImageDraw.Draw(im)
    F = lambda n, s: ImageFont.truetype(f'{KIT}/BarlowCondensed-{n}.ttf', s)
    maxw = (704 if W == 1280 else int(W * .55)) - M   # zona de texto x 64-704 (docs/MINIATURAS.md §2)
    # caja (2.ª línea, 120 px, relleno 0,18 em)
    sc = 120
    if not caja: caja = None   # dirección creativa 7-12-2026: la caja es opcional
    while caja and d.textlength(caja, font=F('ExtraBold', sc)) > maxw - 2 * int(sc * .18) and sc > 107: sc -= 5
    fc = F('ExtraBold', sc); bb = d.textbbox((0, 0), caja or 'X', font=fc); pad = int(sc * .18)
    cw, ch = (bb[2] - bb[0] + 2 * pad, bb[3] - bb[1] + 2 * pad) if caja else (0, 0)
    cy = H - M - ch if plantilla != 'A' else 380
    if not caja and plantilla == 'A': cy = 380 + 120
    # gancho (170 px, o número de 260 px en C), blanco, máx. 2 líneas, interlineado 0,9
    sg = 260 if plantilla == 'C' else 170
    # Dirección creativa 7-12-2026: titulares de más de 6 palabras admitidos. Se prueba con 1-4 líneas (cortes por el sentido, equilibrados)
    # y se elige la que permite el cuerpo mayor (≥107 px) con la pila total dentro de 592 px; a igualdad, menos líneas.
    import itertools
    w = gancho.split(); mejor = None
    for n in range(1, min(4, len(w)) + 1):
        for cuts in itertools.combinations(range(1, len(w)), n - 1):
            ls = [' '.join(w[a:b]) for a, b in zip((0,) + cuts, cuts + (len(w),))]
            s_ = sg
            while max(d.textlength(l, font=F('Black', s_)) for l in ls) > maxw and s_ > 107: s_ = max(107, s_ - 5)
            if max(d.textlength(l, font=F('Black', s_)) for l in ls) > maxw: continue
            if int(s_ * .9) * n + (18 + ch if caja else 0) + (130 if etiqueta else 0) > 592: continue
            ancho = max(d.textlength(l, font=F('Black', s_)) for l in ls)
            if mejor is None or (s_, -n, -ancho) > mejor[0]: mejor = ((s_, -n, -ancho), s_, ls)
    if mejor: sg, lineas = mejor[1], mejor[2]
    else:   # nada cabe: comportamiento anterior (partir en 2 y reducir); el comprobador lo marcará como defecto técnico
        lineas = [gancho]
        if ' ' in gancho:
            k = min(range(1, len(w)), key=lambda k: max(d.textlength(' '.join(w[:k]), font=F('Black', sg)), d.textlength(' '.join(w[k:]), font=F('Black', sg))))
            lineas = [' '.join(w[:k]), ' '.join(w[k:])]
        while max(d.textlength(l, font=F('Black', sg)) for l in lineas) > maxw and sg > 107: sg = max(107, sg - 5)
    fg = F('Black', sg); lh = int(sg * .9); PILA.clear()
    gy = cy - (18 if caja else 0) - lh * len(lineas)
    sc_ = Image.new('L', (W, H), 0); ImageDraw.Draw(sc_).rectangle([0, gy - 170, 790, H], fill=228)   # velo local tras la pila de texto (contraste ≥4,5:1)
    im = Image.composite(Image.new('RGB', (W, H), NEGRO), im, sc_.filter(ImageFilter.GaussianBlur(70))); d = ImageDraw.Draw(im)
    if etiqueta:   # pestaña negra con texto amarillo, UNA palabra, >=107 px, pegada al borde superior izquierdo del gancho
        fe = F('Bold', 107) if os.path.exists(f'{KIT}/BarlowCondensed-Bold.ttf') else F('ExtraBold', 107)
        eb = d.textbbox((0, 0), etiqueta, font=fe); ew, eh = eb[2] - eb[0] + 36, eb[3] - eb[1] + 28
        d.rectangle([M, gy - eh + 6, M + ew, gy + 6], fill=NEGRO)
        d.text((M + 18 - eb[0], gy - eh + 6 + 14 - eb[1]), etiqueta, font=fe, fill=Y)
        PILA['etiqueta'] = (M, gy - eh + 6, M + ew, gy + 6, fe.size)
    for i, l in enumerate(lineas):
        y = gy + i * lh - fg.getbbox(l)[1] + 8
        d.text((M + 4, y + 4), l, font=fg, fill=(0, 0, 0)); d.text((M, y), l, font=fg, fill=(247, 245, 240))
    if caja: d.rectangle([M, cy, M + cw, cy + ch], fill=Y); d.text((M + pad - bb[0], cy + pad - bb[1]), caja, font=fc, fill=NEGRO)
    PILA.update(gancho=(M, gy, M + int(max(d.textlength(l, font=fg) for l in lineas)), gy + lh * len(lineas), sg))
    if caja: PILA.update(caja=(M, cy, M + cw, cy + ch, sc))
    logo = Image.open(f'{KIT}/DocuVox_Logo_Horizontal_Amarillo-Blanco.png').convert('RGBA'); lw = 190
    logo = logo.resize((lw, int(logo.height * lw / logo.width)), Image.LANCZOS); im.paste(logo, (M, 48), logo)
    import json; json.dump(dict(PILA, textos=[etiqueta or '', gancho, caja or '']), open(os.path.splitext(out)[0] + '_pila.json', 'w'))
    im.save(out, quality=93)
    im.resize((170, 96), Image.LANCZOS).save(os.path.splitext(out)[0] + '_170.jpg', quality=92)
    return out

if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('out'); a.add_argument('--foto', required=True); a.add_argument('--grande', required=True)
    a.add_argument('--caja', default=''); a.add_argument('--sub', default=''); a.add_argument('--fondo'); a.add_argument('--recorte'); a.add_argument('--fondo_recorte')
    a.add_argument('--plantilla'); a.add_argument('--etiqueta'); a.add_argument('--centrado'); a.add_argument('--acento'); a.add_argument('--voltear', action='store_true'); a.add_argument('--dx', type=int, default=0); a.add_argument('--pre', default='')
    r = a.parse_args()
    if r.acento: Y = tuple(int(v) for v in r.acento.split(',')); TXT_CAJA = (255, 255, 255)
    tup = lambda s: tuple(int(v) for v in s.split(',')) if s else None
    if r.plantilla:
        c = tuple(float(v) for v in r.centrado.split(',')) if r.centrado else (0.5, 0.5)
        print(make2(r.out, r.foto, r.grande, r.caja, r.plantilla, r.etiqueta, tup(r.recorte), c))
    else:
        print(make(r.out, r.foto, r.grande, r.caja, r.sub, r.fondo, tup(r.recorte), tup(r.fondo_recorte), True, r.voltear, r.dx, r.pre))
