#!/usr/bin/env python3
"""Miniaturas DocuVox con el patrón «Paracuellos» (modelo de Joaquín 9-12-2026) en amarillo DocuVox.
Uso: python3 jobs/miniaturas_bajas/mini_bajas.py [id ...]   -> jobs/miniaturas_bajas/out/<id>.jpg (1280x720)
Distribución: logo arriba izq · línea pequeña · PALABRA grande blanca · caja amarilla con el gancho · subtítulo
«DOCUMENTAL COMPLETO · …» · retrato B/N a la derecha fundido con el fondo oscuro."""
import sys, os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter, ImageChops, ImageEnhance
R = os.path.dirname(os.path.abspath(__file__)); A = R + '/archivo/'; ROOT = os.path.dirname(os.path.dirname(R))
KIT = ROOT + '/assets/brand'
W, H, M = 1280, 720, 58
AMARILLO = (242, 255, 0); NEGRO = (11, 11, 12); BLANCO = (255, 255, 255); GRIS = (205, 205, 205)
MONT = '/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf'
def mont(sz, w):
    f = ImageFont.truetype(MONT, sz); f.set_variation_by_axes([w]); return f
def barlow(n, sz): return ImageFont.truetype(f'{KIT}/BarlowCondensed-{n}.ttf', sz)
rng = np.random.default_rng(11)

def cargar(p):
    return Image.open(p if p.startswith('/') else ROOT + '/' + p).convert('RGB')

def bn(im, contraste=1.0, gamma=1.0):
    g = ImageOps.autocontrast(im.convert('L'), cutoff=1)
    if gamma != 1.0: g = g.point(lambda v: int(255 * (v / 255) ** gamma))
    if contraste != 1.0:
        g = g.point(lambda v: int(np.clip((v - 128) * contraste + 128, 0, 255)))
    return g

def foto_panel(cfg, ancho, alto):
    """Devuelve el retrato B/N ya encuadrado en (ancho, alto)."""
    im = cargar(cfg['foto'])
    c = cfg.get('crop')
    if c: im = im.crop((int(c[0] * im.width), int(c[1] * im.height), int(c[2] * im.width), int(c[3] * im.height)))
    sc = max(ancho / im.width, alto / im.height) * cfg.get('zoom', 1.0)
    im = im.resize((max(ancho, int(im.width * sc)), max(alto, int(im.height * sc))), Image.LANCZOS)
    fx, fy = cfg.get('foco', (0.5, 0.35))
    x0 = int(np.clip(fx * im.width - ancho / 2, 0, im.width - ancho)); y0 = int(np.clip(fy * im.height - alto / 2, 0, im.height - alto))
    im = im.crop((x0, y0, x0 + ancho, y0 + alto))
    if sc > 1.6: im = im.filter(ImageFilter.UnsharpMask(2, 90, 2))
    if cfg.get('color'):
        if cfg.get('neutro'):                      # quita el tinte sepia: balance de grises
            a = np.array(im).astype(np.float32); m = a.reshape(-1, 3).mean(0); a = np.clip(a * (m.mean() / m), 0, 255); im = Image.fromarray(a.astype(np.uint8))
        im = ImageOps.autocontrast(im, cutoff=1); im = ImageEnhance.Contrast(im).enhance(cfg.get('contraste', 1.1)); im = ImageEnhance.Color(im).enhance(cfg.get('sat', 1.05))
        return ImageOps.mirror(im) if cfg.get('flip') else im
    g = bn(im, cfg.get('contraste', 1.12), cfg.get('gamma', 1.0))
    if cfg.get('duo'): g = ImageOps.colorize(g, black=(0, 0, 0), mid=(135, 12, 18), white=(255, 232, 226))
    if cfg.get('flip'): g = ImageOps.mirror(g)
    return g

def fondo(cfg):
    """Fondo oscuro con la propia foto muy difuminada y apagada (como el modelo)."""
    if isinstance(cfg['foto'], list): cfg = dict(cfg['cfg1'], foto=cfg['foto'][1])
    g = foto_panel(cfg, W, H) if cfg.get('foco_bg') is None else foto_panel(dict(cfg, foco=cfg['foco_bg']), W, H)
    g = g.filter(ImageFilter.GaussianBlur(26))
    if g.mode == 'RGB': return ImageEnhance.Brightness(g).enhance(.24)
    g = g.point(lambda v: int(v * .22)); return Image.merge('RGB', (g, g, g))

def grano(im, a=7):
    n = rng.normal(0, a, (im.height, im.width, 1)).astype(np.float32)
    return Image.fromarray(np.clip(np.array(im).astype(np.float32) + n, 0, 255).astype(np.uint8))

def rampa(w, h, x0, x1):
    t = np.clip((np.arange(w) - x0) / max(1, x1 - x0), 0, 1); t = t * t * (3 - 2 * t)
    return Image.fromarray(np.repeat((t[None, :] * 255).astype(np.uint8), h, 0))

def ajusta(d, txt, fn, ancho, sz, minimo=40):
    f = fn(sz)
    while d.textlength(txt, font=f) > ancho and sz > minimo:
        sz -= 2; f = fn(sz)
    return f, sz

def componer(cfg):
    AC = cfg.get('acento', AMARILLO); TXC = cfg.get('texto_caja', NEGRO)
    im = fondo(cfg)
    X0 = cfg.get('x_foto', 610)                       # el retrato ocupa X0..1280
    fotos = cfg['foto'] if isinstance(cfg['foto'], list) else None
    if fotos:                                         # dos retratos lado a lado (estafas)
        mitad = (W - X0) // 2; paneles = []
        for k, f in enumerate(fotos):
            c = dict(cfg[f'cfg{k}'], foto=f); paneles.append(foto_panel(c, mitad + 8, H))
        g = Image.new('RGB' if paneles[0].mode == 'RGB' else 'L', (W - X0, H), 0)
        for k, p in enumerate(paneles): g.paste(p, (k * mitad, 0))
    else:
        g = foto_panel(cfg, W - X0, H)
    foto = g if g.mode == 'RGB' else Image.merge('RGB', (g, g, g)); cap = Image.new('RGB', (W, H), NEGRO); cap.paste(foto, (X0, 0))
    mask = rampa(W, H, X0 + 10, X0 + cfg.get('fundido', 230))       # fundido izquierdo hacia el fondo oscuro
    im = Image.composite(cap, im, mask)
    # oscurece el lado del texto y la base
    lado = rampa(W, H, 120, 760).point(lambda v: 255 - v)
    im = Image.composite(Image.new('RGB', (W, H), NEGRO), im, lado.point(lambda v: int(v * .55)))
    base = Image.fromarray(np.repeat((np.clip((np.arange(H) - 470) / 250, 0, 1)[:, None] * 150).astype(np.uint8), W, 1))
    im = Image.composite(Image.new('RGB', (W, H), NEGRO), im, base)
    im = grano(im)
    d = ImageDraw.Draw(im)
    # logo
    logo = Image.open(f'{KIT}/DocuVox_Logo_Horizontal_Amarillo-Blanco.png').convert('RGBA'); lw = 212
    logo = logo.resize((lw, int(logo.height * lw / logo.width)), Image.LANCZOS); im.paste(logo, (M - 2, 52), logo)
    d = ImageDraw.Draw(im)
    AN = 712                                         # ancho útil del bloque de texto (modelo: x 57→769)
    # línea pequeña
    f, _ = ajusta(d, cfg['linea'], lambda s: mont(s, 600), AN, 46, 28)
    d.text((M, 213), cfg['linea'], font=f, fill=BLANCO, anchor='ls')
    # PALABRA grande: ocupa el ancho del bloque (tope de altura como en el modelo)
    sz = 140; f = mont(sz, 900)
    yp = 343
    while (d.textlength(cfg['palabra'], font=f) > AN or -f.getbbox(cfg['palabra'], anchor='ls')[1] > yp - 236) and sz > 60: sz -= 2; f = mont(sz, 900)
    sombra = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ds = ImageDraw.Draw(sombra)
    ds.text((M + 4, yp + 5), cfg['palabra'], font=f, fill=(0, 0, 0, 200), anchor='ls')
    sombra = sombra.filter(ImageFilter.GaussianBlur(4)); im.paste(sombra, (0, 0), sombra); d = ImageDraw.Draw(im)
    d.text((M, yp), cfg['palabra'], font=f, fill=BLANCO, anchor='ls')
    # caja del gancho: proporcional al texto (alto y ancho según el tamaño de letra) y texto centrado en tinta al 100 %
    bx0, by0 = 52, 401
    if cfg.get('sin_caja'):                       # gancho como texto amarillo grande, sin cuadro
        fb = barlow('Black', cfg['sin_caja']); tb = d.textbbox((0, 0), cfg['caja'], font=fb, anchor='ls'); yb = by0 + 141
        sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).text((M - tb[0] + 4, yb + 6), cfg['caja'], font=fb, fill=(0, 0, 0, 210), anchor='ls')
        sh = sh.filter(ImageFilter.GaussianBlur(5)); im.paste(sh, (0, 0), sh); d = ImageDraw.Draw(im)
        d.text((M - tb[0], yb), cfg['caja'], font=fb, fill=AMARILLO, anchor='ls')
    else:
        szb = cfg.get('caja_sz', 116); fb = barlow('Black', szb)
        while d.textlength(cfg['caja'], font=fb) > 730 - 2 * int(.38 * szb) and szb > 56: szb -= 2; fb = barlow('Black', szb)
        tb = d.textbbox((0, 0), cfg['caja'], font=fb, anchor='ls')          # tinta real: x0,y0,x1,y1 respecto a la línea base
        pad = int(.38 * szb); inkw = tb[2] - tb[0]
        cb = d.textbbox((0, 0), 'H', font=fb, anchor='ls'); caph = cb[3] - cb[1]      # centrado óptico sobre la altura de mayúsculas (sin ¿ ni descendentes)
        bw = inkw + 2 * pad; bh = int(caph + .66 * szb)
        d.rectangle([bx0, by0, bx0 + bw, by0 + bh], fill=AC)
        d.text((bx0 + pad - tb[0], by0 + (bh + caph) / 2), cfg['caja'], font=fb, fill=TXC, anchor='ls')
    # subtítulo
    fs, _ = ajusta(d, cfg['sub'], lambda s: barlow('SemiBold', s), AN + 30, 38, 26)
    d.text((M, 639), cfg['sub'], font=fs, fill=GRIS, anchor='ls')
    r = d.textlength(cfg['sub'], font=fs); d.ellipse([M + r + 16, 639 - 22, M + r + 28, 639 - 10], fill=AC)
    return im

E = 'jobs/miniaturas_bajas/archivo/'
CFG = {
 '23f': dict(video='8LNZxIwl9Tg', linea='Tejero, Armada y el Rey', palabra='23-F', caja='¿QUIÉN SABÍA QUÉ?',
             sub='DOCUMENTAL COMPLETO · LOS PAPELES DEL GOLPE', foto='jobs/golpe23f/miniaturas/tejero_recorte.png', foco=(0.5, 0.4), x_foto=640),
 'rumasa': dict(color=True, video='jlrPeikvoIM', linea='La expropiación de', palabra='RUMASA', caja='¿ROBO O RESCATE?',
             sub='DOCUMENTAL COMPLETO · 23 DE FEBRERO DE 1983', foto=E + 'ruiz_superman.png', crop=(0.0, 0.0, 1.0, 0.5), foco=(0.5, 0.5), x_foto=720, fundido=70, contraste=1.05, sat=1.1),
 'cortes': dict(color=True, video='PaxfpwLWxx4', linea='La conquista de México', palabra='CORTÉS', caja='500 CONTRA UN IMPERIO',
             sub='DOCUMENTAL COMPLETO · TENOCHTITLAN 1519', foto='jobs/miniaturas_bajas/ai_free/mb_cortes3.jpg', foco=(0.4, 0.4), x_foto=620, fundido=200, contraste=1.0),
 'sanjurjada': dict(video='zOY084nwlws', linea='El ensayo del 36', palabra='SANJURJADA', caja='CAMINO A LA GUERRA CIVIL',
             sub='DOCUMENTAL COMPLETO · EL PRIMER GOLPE · 1932', foto='jobs/ej21/archivo/img/general_sanjurjo.jpg', foco=(0.5, 0.3), crop=(0, 0, 1, .95), x_foto=790, fundido=60),
 'leyendanegra': dict(color=True, video='V0zHztxS5vY', linea='Imperio español', palabra='LEYENDA NEGRA', caja='¿MITO O PROPAGANDA?',
             sub='DOCUMENTAL COMPLETO · CÓMO NACIÓ', foto='jobs/miniaturas_bajas/ai_free/mb_leyenda2.jpg', foco=(0.5, 0.4), x_foto=600, fundido=200, contraste=1.0, sat=1.05),
 'republica': dict(color=True, video='jfAJul_lcGQ', linea='Guerra Civil · Historia alternativa', palabra='REPÚBLICA', caja='LA ESPAÑA QUE NO FUE',
             sub='DOCUMENTAL COMPLETO · ESPAÑA 1939', foto='jobs/miniaturas_bajas/ai_free/mb_mapa.jpg', foco=(0.5, 0.5), x_foto=760, fundido=80, contraste=1.0, sat=1.1),
 'sanchez': dict(video='PW0rMONMoIs', linea='Pedro', palabra='SÁNCHEZ', caja='AK-47', sin_caja=230,
             sub='DOCUMENTAL COMPLETO · SIN SEGURO PUESTO', foto=E + 'sanchez_usuario.jpg', foco=(0.54, 0.45), x_foto=620, fundido=150, contraste=1.05),
 'espana': dict(color=True, video='5zUvfx2b09c', linea='Cómo funciona realmente', palabra='ESPAÑA', caja='GANAR NO BASTA',
             sub='DOCUMENTAL COMPLETO · LAS REGLAS DEL PODER', foto=E + 'congreso_c0.jpg', foco=(0.45, 0.6), zoom=1.05, x_foto=640, fundido=80),
 'corralito': dict(color=True, video='C4Imj1KO7Kg', linea='Argentina, 2001', palabra='CORRALITO', caja='¿PODRÍA PASAR AQUÍ?',
             sub='DOCUMENTAL COMPLETO · BANCOS CERRADOS', foto=E + 'delarua_c5.jpg', foco=(0.5, 0.3), crop=(0, 0, 1, .7)),
 'bankia': dict(color=True, video='7zUqeZLW1Is', linea='El caso', palabra='BANKIA', caja='EL MAYOR RESCATE',
             sub='DOCUMENTAL COMPLETO · ASÍ SE GESTÓ', foto=E + 'rato_c0.jpg', foco=(0.5, 0.2), crop=(0, 0, 1, .55), flip=True, x_foto=760, fundido=120),
 'estafas': dict(color=True, video='EIbqrUcYsqI', linea='Los mayores fraudes', palabra='ESTAFAS', caja='DE PONZI A MADOFF',
             sub='DOCUMENTAL COMPLETO · LAS MAYORES DE LA HISTORIA', foto=E + 'ponzi2_c3.jpg', crop=(0.14, 0.03, 0.86, 0.66), foco=(0.5, 0.5), contraste=1.2, sat=0, x_foto=760, fundido=110),
 'roma': dict(color=True, video='_3VyGf6Shzk', linea='Imperio Romano', palabra='ROMA', caja='DE ALDEA A DUEÑA DEL MUNDO',
             sub='HISTORIA COMPLETA · ASCENSO Y GLORIA', foto=E + 'augusto_c1.jpg', foco=(0.5, 0.2), crop=(0, 0, 1, .55), contraste=1.2),
 'oromoscu': dict(video='wsY6154EJHQ', linea='Guerra Civil', palabra='ORO DE MOSCÚ', caja='EL TESORO DE LA REPÚBLICA',
             sub='DOCUMENTAL COMPLETO · MADRID – MOSCÚ, 1936', foto=E + 'negrin_c0.jpg', foco=(0.5, 0.35), flip=True, x_foto=790, fundido=70),
 'termopilas': dict(color=True, video='QvtIRelOWvQ', linea='La batalla que inspiró a 300', palabra='TERMÓPILAS', caja='300 CONTRA UN IMPERIO',
             sub='DOCUMENTAL COMPLETO · 480 A. C.', foto=E + 'leonidas_c5.jpg', foco=(0.58, 0.3), crop=(0, 0, 1, .75), flip=True, contraste=1.2),
 'extremos': dict(color=True, video='WYUMTJsk4GA', linea='Lugares extremos', palabra='EXTREMO', caja='A −67,7 °C VIVE GENTE',
             sub='DOCUMENTAL COMPLETO · 9 LUGARES AL LÍMITE', foto='jobs/miniaturas_bajas/ai_free/mb_extremos.jpg', foco=(0.5, 0.45), x_foto=560, fundido=210, contraste=1.0),
}
CFG['23f_color'] = dict(CFG['23f'], color=True, neutro=True, sat=1.25)
CFG['republica_bandera'] = dict(CFG['republica'], foto='jobs/miniaturas_bajas/ai_free/mb_bandera.jpg', foco=(0.62, 0.35))
CFG['23f_bn'] = dict(CFG['23f'], contraste=1.2)

CFG['checas_rojo'] = dict(video='GtIzSJwvbnM', linea='Madrid, 1936 · las', palabra='CHECAS', caja='TERROR ROJO', acento=(213, 16, 28), texto_caja=BLANCO,
    sub='DOCUMENTAL COMPLETO · LA NOCHE DE LAS CHECAS', foto=E + 'checas_retrato_terror.jpg', foco=(0.55, 0.45), x_foto=690, fundido=130, contraste=1.1)

if __name__ == '__main__':
    ids = sys.argv[1:] or list(CFG)
    os.makedirs(R + '/out', exist_ok=True)
    for k in ids:
        try:
            im = componer(CFG[k]); p = f'{R}/out/{k}.jpg'; im.save(p, quality=90); print('ok', k, os.path.getsize(p) // 1024, 'KB')
        except Exception as e:
            print('FALLO', k, repr(e)[:160])
