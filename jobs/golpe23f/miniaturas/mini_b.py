import sys, cv2, numpy as np
sys.path.insert(0, 'fabrica'); import thumb as T
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter
D = 'jobs/golpe23f/miniaturas/'; W, H, M = 1280, 720, 56
F = lambda n, s: ImageFont.truetype(f'{T.KIT}/BarlowCondensed-{n}.ttf', s)
rey = Image.open(D + 'fuentes_usuario/rey.png').convert('L')
tej = Image.open(D + 'fuentes_usuario/tejero.png').convert('RGB')

# recorte de Tejero (poligono manual sobre la foto del usuario)
pts = [(313,325),(400,150),(560,128),(740,150),(790,215),(895,332),(760,345),(752,390),(735,460),(722,560),(745,590),(835,655),(960,720),(1035,765),(1060,900),(1060,1200),(190,1200),(205,950),(235,790),(330,705),(470,630),(430,540),(405,480),(385,380),(380,330)]
mm = Image.new('L', tej.size, 0); ImageDraw.Draw(mm).polygon(pts, fill=255)
m = np.array(mm.filter(ImageFilter.GaussianBlur(2.5)))
tg = ImageOps.colorize(ImageOps.autocontrast(tej.convert('L'), cutoff=1), (8, 6, 6), (255, 240, 205), mid=(150, 95, 60))
tc = tg.convert('RGBA'); tc.putalpha(Image.fromarray(m)); tc = tc.crop(tc.getbbox())
tc.save(D + 'tejero_recorte.png')

def rey_img(w, h, tinte=(150, 40, 30), blur=0, crop=(0, 0.02, 1, 0.80)):
    r = rey.crop((int(crop[0] * rey.width), int(crop[1] * rey.height), int(crop[2] * rey.width), int(crop[3] * rey.height)))
    r = ImageOps.fit(r, (w, h), Image.LANCZOS, centering=(0.5, 0.25))
    r = ImageOps.autocontrast(r, cutoff=1)
    c = ImageOps.colorize(r, (6, 5, 6), (255, 238, 205), mid=tinte)
    return c.filter(ImageFilter.GaussianBlur(blur)) if blur else c

def fade(img, x0, x1, side='l'):
    mk = Image.new('L', img.size, 255); d = ImageDraw.Draw(mk)
    for x in range(img.width):
        t = (x - x0) / max(1, x1 - x0); t = min(1, max(0, t)); v = int(255 * (t if side == 'l' else 1 - t) ** 1.3)
        d.line([(x, 0), (x, img.height)], fill=v)
    return mk

def vineta(im, k=.55):
    g = Image.new('L', (W, H), 0); d = ImageDraw.Draw(g)
    d.ellipse([-W * .15, -H * .25, W * 1.15, H * 1.25], fill=255); g = g.filter(ImageFilter.GaussianBlur(120))
    return Image.composite(im, Image.new('RGB', (W, H), T.NEGRO), g.point(lambda v: int(255 * (1 - k) + v * k)))

def textos(im, x, ancho, y_top=None, tam23=250, tam_q=118, sub='LOS DOCUMENTOS DESCLASIFICADOS', tam_s=50, alinea_abajo=True):
    d = ImageDraw.Draw(im)
    f23 = F('Black', tam23); fq = F('Black', tam_q); fs = F('ExtraBold', tam_s)
    while d.textlength('¿QUIÉN SABÍA QUÉ?', font=fq) > ancho: tam_q -= 4; fq = F('Black', tam_q)
    while d.textlength(sub, font=fs) + 2 * 16 > ancho and tam_s > 30: tam_s -= 2; fs = F('ExtraBold', tam_s)
    ph = int(tam_s * 1.0) + 24; sy = H - M - ph; qy = sy - 24 - int(tam_q * .9); ty = qy - int(tam23 * .82) - 4
    def sombra(p, t, f, col):
        d.text((p[0] + 5, p[1] + 5), t, font=f, fill=(0, 0, 0)); d.text(p, t, font=f, fill=col)
    sombra((x, ty - f23.getbbox('23-F')[1]), '23-F', f23, T.Y)
    sombra((x, qy - fq.getbbox('¿QUIÉN')[1]), '¿QUIÉN SABÍA QUÉ?', fq, (247, 245, 240))
    sw = int(d.textlength(sub, font=fs)) + 32
    d.rectangle([x, sy, x + sw, sy + ph], fill=T.Y)
    d.text((x + 16, sy + 12 - fs.getbbox('A')[1]), sub, font=fs, fill=T.NEGRO)
    return dict(gancho=(x, ty, x + int(d.textlength('¿QUIÉN SABÍA QUÉ?', font=fq)), qy + int(tam_q * .9), tam_q), caja=(x, sy, x + sw, sy + ph, tam_s))

def logo(im):
    lg = Image.open(f'{T.KIT}/DocuVox_Logo_Horizontal_Amarillo-Blanco.png').convert('RGBA'); lw = 170
    lg = lg.resize((lw, int(lg.height * lw / lg.width)), Image.LANCZOS); im.paste(lg, (M, 40), lg)

def pega_tej(im, h, x, y, sombra=True, borde=True):
    t = tc.resize((int(tc.width * h / tc.height), h), Image.LANCZOS)
    if borde:
        al = t.split()[3].filter(ImageFilter.MaxFilter(11)); bd = Image.new('RGBA', t.size, (*T.Y, 255)); bd.putalpha(al)
        im.paste(bd, (x - 0, y - 0), bd)
    if sombra:
        sh = Image.new('RGBA', t.size, (0, 0, 0, 200)); sh.putalpha(t.split()[3].point(lambda v: v * 0.8)); im.paste(sh, (x + 8, y + 8), sh)
    im.paste(t, (x, y), t)

out = {}
# V1: Rey grande a la derecha (culpable, mirada), Tejero recortado pequeño en la esquina inferior derecha
b = Image.new('RGB', (W, H), T.NEGRO); r = rey_img(760, H, (160, 35, 28)); b.paste(r, (W - 760, 0), fade(r, 0, 300, 'l'))
im = vineta(b); pega_tej(im, 270, W - 330, H - 270 - 20, borde=True); out['V1'] = (im, textos(im, M, 640)); logo(im)
# V2: Rey a la izquierda-centro difuminado oscuro de fondo, Tejero grande a la derecha recortado, texto abajo-izquierda
b = Image.new('RGB', (W, H), T.NEGRO); r = rey_img(820, H, (150, 45, 30), blur=3); b.paste(r, (0, 0), fade(r, 520, 820, 'r'))
im = vineta(b); pega_tej(im, 560, W - 520, H - 560 + 10, borde=False); out['V2'] = (im, textos(im, M, 640)); logo(im)
# V3: Rey centrado a la derecha con tinte rojo fuerte + Tejero pequeño arriba a la derecha como 'recuadro' de ficha
b = Image.new('RGB', (W, H), (60, 12, 12)); r = rey_img(720, H, (190, 30, 20)); b.paste(r, (W - 720, 0), fade(r, 0, 260, 'l'))
im = vineta(b, .5); pega_tej(im, 230, W - 270, 36, borde=True); out['V3'] = (im, textos(im, M, 650)); logo(im)
# V4: Rey muy grande recortado cara (primer plano), Tejero pequeño sin borde abajo-izquierda sobre el texto no; esquina inferior derecha
b = Image.new('RGB', (W, H), T.NEGRO); r = rey_img(860, H, (120, 70, 35), crop=(0.12, 0.05, 0.92, 0.62)); b.paste(r, (W - 860, 0), fade(r, 0, 340, 'l'))
im = vineta(b, .6); pega_tej(im, 200, W - 245, H - 215, sombra=True, borde=True); out['V4'] = (im, textos(im, M, 620, tam23=270)); logo(im)
for k, (im, p) in out.items():
    im.save(f'{D}B_{k}.jpg', quality=93); im.resize((170, 96), Image.LANCZOS).save(f'{D}B_{k}_170.jpg', quality=92)
    json.dump(dict(gancho=p['gancho'], caja=p['caja'], textos=['', '¿QUIÉN SABÍA QUÉ?', 'LOS DOCUMENTOS DESCLASIFICADOS']), open(f'{D}B_{k}_pila.json', 'w')) if (json := __import__('json')) else 0
print('ok')
