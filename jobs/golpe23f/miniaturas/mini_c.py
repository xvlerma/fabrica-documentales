import sys, json, numpy as np
sys.path.insert(0, 'fabrica'); import thumb as T
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter, ImageChops
D = 'jobs/golpe23f/miniaturas/'; W, H, M = 1280, 720, 60
F = lambda n, s: ImageFont.truetype(f'{T.KIT}/BarlowCondensed-{n}.ttf', s)
rey = Image.open(D + 'fuentes_usuario/rey.png').convert('L'); tc0 = Image.open(D + 'tejero_recorte.png')
rng = np.random.default_rng(7)

def grano(im, a=14):
    n = rng.normal(0, a, (im.height, im.width, 1)).astype(np.float32)
    return Image.fromarray(np.clip(np.array(im).astype(np.float32) + n, 0, 255).astype(np.uint8))

def cine(g, sombra=(7, 8, 14), luz=(255, 236, 205), medio=(120, 70, 55), gamma=1.15):
    g = ImageOps.autocontrast(g, cutoff=1).point(lambda v: int(255 * (v / 255) ** gamma))
    return ImageOps.colorize(g, sombra, luz, mid=medio)

def lado(img, w, h, rojo=(190, 25, 20), desde='r', fuerza=.55):
    """luz roja lateral (screen) para dar atmósfera"""
    g = np.linspace(1, 0, w)[None, :] if desde == 'r' else np.linspace(0, 1, w)[None, :]
    g = (g ** 1.8 * 255 * fuerza).astype(np.uint8); g = np.repeat(g, h, 0)
    col = Image.new('RGB', (w, h), rojo); m = Image.fromarray(g)
    return ImageChops.screen(img, Image.composite(col, Image.new('RGB', (w, h), (0, 0, 0)), m))

def rey_fit(w, h, centro=(0.5, 0.28), crop=(0, 0, 1, .82), blur=0, **k):
    r = rey.crop((int(crop[0] * rey.width), int(crop[1] * rey.height), int(crop[2] * rey.width), int(crop[3] * rey.height)))
    r = ImageOps.fit(r, (w, h), Image.LANCZOS, centering=centro)
    c = cine(r, **k)
    return c.filter(ImageFilter.GaussianBlur(blur)) if blur else c

def degradado(w, h, x0, x1, dir_='l'):
    t = np.clip((np.arange(w) - x0) / max(1, x1 - x0), 0, 1) ** 1.25
    t = t if dir_ == 'l' else 1 - t
    return Image.fromarray(np.repeat((t[None, :] * 255).astype(np.uint8), h, 0))

def tej(h, ton=True):
    t = tc0.copy(); t = t.resize((int(t.width * h / t.height), h), Image.LANCZOS)
    rgb = ImageOps.autocontrast(t.convert('RGB'), cutoff=1)
    # recorta el halo del borde (1px) y ablanda
    a = t.split()[3].filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.2))
    o = rgb.convert('RGBA'); o.putalpha(a); return o

def pega(im, t, x, y, luz=True):
    sh = Image.new('RGBA', t.size, (0, 0, 0, 255)); sh.putalpha(t.split()[3].filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(v * .85)))
    im.paste(sh, (x - 6, y + 10), sh)
    if luz:   # luz de contorno cálida por la derecha
        al = t.split()[3]; ed = ImageChops.subtract(al, al.filter(ImageFilter.MinFilter(9)).filter(ImageFilter.GaussianBlur(2)))
        rim = Image.new('RGBA', t.size, (255, 205, 120, 255)); rim.putalpha(ed.point(lambda v: int(v * .75)))
        t = t.copy(); t.alpha_composite(rim)
    im.paste(t, (x, y), t)

def vineta(im, k=.7):
    g = Image.new('L', (W, H), 0); ImageDraw.Draw(g).ellipse([-W * .2, -H * .3, W * 1.2, H * 1.3], fill=255); g = g.filter(ImageFilter.GaussianBlur(140))
    return Image.composite(im, Image.new('RGB', (W, H), (4, 4, 6)), g.point(lambda v: int(255 * (1 - k) + v * k)))

GAP = 20; GAP2 = 0
def textos(im, x, ancho, tam23=270, tam_q=112, sub='LOS DOCUMENTOS DESCLASIFICADOS', tam_s=46, y_base=None):
    d = ImageDraw.Draw(im); y_base = y_base or H - M
    f23 = F('Black', tam23); fq = F('Black', tam_q); fs = F('ExtraBold', tam_s)
    while d.textlength('¿QUIÉN SABÍA QUÉ?', font=fq) > ancho: tam_q -= 3; fq = F('Black', tam_q)
    while d.textlength(sub, font=fs) + 28 > ancho and tam_s > 30: tam_s -= 2; fs = F('ExtraBold', tam_s)
    ph = tam_s + 22; sy = y_base - ph; qy = sy - GAP - int(tam_q * .86); ty = qy - int(tam23 * .80) - GAP2
    def sombra(p, t, f, col, o=6):
        for dx, dy in ((o, o), (o // 2, o // 2)): d.text((p[0] + dx, p[1] + dy), t, font=f, fill=(0, 0, 0))
        d.text(p, t, font=f, fill=col)
    sombra((x - 4, ty - f23.getbbox('23-F')[1]), '23-F', f23, T.Y)
    sombra((x, qy - fq.getbbox('¿QUIÉN')[1]), '¿QUIÉN SABÍA QUÉ?', fq, (250, 248, 243), 5)
    sw = int(d.textlength(sub, font=fs)) + 28
    d.rectangle([x, sy, x + sw, sy + ph], fill=T.Y)
    d.text((x + 14, sy + 10 - fs.getbbox('A')[1]), sub, font=fs, fill=T.NEGRO)
    return dict(gancho=(x, ty, x + int(d.textlength('¿QUIÉN SABÍA QUÉ?', font=fq)), qy + int(tam_q * .86), tam_q), caja=(x, sy, x + sw, sy + ph, tam_s))

def logo(im):
    lg = Image.open(f'{T.KIT}/DocuVox_Logo_Horizontal_Amarillo-Blanco.png').convert('RGBA'); lw = 160
    lg = lg.resize((lw, int(lg.height * lw / lg.width)), Image.LANCZOS); im.paste(lg, (M, 38), lg)

def final(im, nombre, p):
    im = grano(im, 11); im.save(f'{D}{nombre}.jpg', quality=93); im.resize((170, 96), Image.LANCZOS).save(f'{D}{nombre}_170.jpg', quality=92)
    json.dump(dict(gancho=p['gancho'], caja=p['caja'], textos=['', '¿QUIÉN SABÍA QUÉ?', 'LOS DOCUMENTOS DESCLASIFICADOS']), open(f'{D}{nombre}_pila.json', 'w'))

def base(): return Image.new('RGB', (W, H), (5, 5, 8))

GAP = 40; GAP2 = 14
b = base(); r = rey_fit(840, H, (0.5, 0.26), crop=(0, 0, 1, .74), gamma=1.35); r = lado(r, 840, H, (200, 25, 20), 'r', .5)
b.paste(r, (W - 840 + 150, 0), degradado(840, H, 0, 380, 'l')); im = vineta(b, .75)
p = textos(im, M, 650, y_base=H - M - 50); logo(im); final(im, 'C1c', p)
print('ok')
