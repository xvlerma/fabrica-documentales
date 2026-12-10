"""Grafismo animado del canal: título, cita, ficha, lista, cronología y mapa con flechas.
Cada tarjeta se dibuja fotograma a fotograma (PIL) y se codifica con ffmpeg."""
import os, json, math, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
W, H, FPS = 1920, 1080, 25
HERE = os.path.dirname(os.path.abspath(__file__))
GOLD = (214, 178, 112); CREAM = (236, 224, 200); DIM = (170, 150, 120); RED = (178, 60, 40)
BG0 = (18, 14, 10); BG1 = (58, 44, 28); SEA = (14, 20, 26); LAND = (58, 46, 32); COAST = (150, 120, 80); RIVER = (70, 110, 130)
PAPER = (222, 208, 178); INK = (40, 28, 18); STRING = (170, 30, 25)
BRAND_DOT = (242, 255, 0)  # amarillo DocuVox: solo como punto mínimo en los rótulos
THEME = {}
_bgcache = {}
_fcache = {}
ROLE = {'cinzel600': 'display', 'cinzel400': 'display_light', 'corm500': 'body', 'corm500i': 'italic', 'corm600': 'body_bold'}

def set_theme(spec):
    """Aplica la piel del episodio: preset de themes.json o dict con 'base' + cambios."""
    global GOLD, CREAM, DIM, RED, BG0, BG1, SEA, LAND, COAST, RIVER, PAPER, INK, STRING
    presets = json.load(open(f'{HERE}/themes.json', encoding='utf-8'))
    if isinstance(spec, str): spec = {'base': spec}
    spec = spec or {}
    t = dict(presets.get(spec.get('base', 'antiguo'), presets['antiguo']))
    for k, v in spec.items():
        if k == 'fonts': t['fonts'] = {**t['fonts'], **v}
        elif k != 'base': t[k] = v
    THEME.clear(); THEME.update(t); _bgcache.clear(); _fcache.clear()
    c = lambda k: tuple(int(x) for x in t[k])
    GOLD, CREAM, DIM, RED = c('accent'), c('text'), c('dim'), c('alert')
    BG0, BG1, SEA, LAND, COAST, RIVER = c('bg0'), c('bg1'), c('sea'), c('land'), c('coast'), c('river')
    PAPER, INK, STRING = c('paper'), c('ink'), c('string')
    return THEME

def _font_file(ref):
    if not ref.startswith('gf:'): return f'{HERE}/fonts/{ref}.ttf', None
    path, _, w = ref[3:].partition('@')
    from sources import download
    import urllib.parse
    f = download('https://raw.githubusercontent.com/google/fonts/main/' + urllib.parse.quote(path), '.ttf')
    return f, (int(w) if w else None)

def font(name, size):
    ref = (THEME.get('fonts') or {}).get(ROLE.get(name, name), name)
    key = (ref, size)
    if key in _fcache: return _fcache[key]
    try:
        path, wght = _font_file(ref); f = ImageFont.truetype(path, size)
        try:
            axes = f.get_variation_axes(); vals = []
            for a in axes:
                nm = (a.get('name') or b'')
                nm = nm.decode() if isinstance(nm, bytes) else str(nm)
                if 'eight' in nm and wght: vals.append(max(a['minimum'], min(a['maximum'], wght)))
                elif 'ptical' in nm: vals.append(max(a['minimum'], min(a['maximum'], size * 0.5)))
                else: vals.append(a.get('default', a['minimum']))
            if vals: f.set_variation_by_axes(vals)
        except Exception: pass
    except Exception as e:
        print('aviso fuente', ref, e, flush=True); f = ImageFont.truetype(f'{HERE}/fonts/{name if name in ROLE else "corm500"}.ttf', size)
    _fcache[key] = f; return f

def CASE(s):
    m = THEME.get('case', 'upper'); return s.upper() if m == 'upper' else s

def TR(x): return x * THEME.get('tracking', 1.0)

def bg(seed=1):
    if seed in _bgcache: return _bgcache[seed].copy()
    rng = np.random.default_rng(seed)
    n = rng.normal(0, 1, (H // 8, W // 8))
    img = Image.fromarray(((n - n.min()) / (n.max() - n.min()) * 255).astype('uint8')).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(18))
    a = np.asarray(img, dtype=np.float32) / 255
    base = np.array(BG0, np.float32); hi = np.array(BG1, np.float32)
    rgb = base + (hi - base) * a[..., None] ** 1.6
    rgb += rng.normal(0, 3.2, (H, W, 1)).astype(np.float32)  # grano fino de película
    yy, xx = np.mgrid[0:H, 0:W]
    v = 1 - 0.55 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
    rgb = np.clip(rgb * np.clip(v, 0.25, 1)[..., None], 0, 255)
    _bgcache[seed] = Image.fromarray(rgb.astype('uint8')).convert('RGBA')
    return _bgcache[seed].copy()

def ease(x): x = max(0., min(1., x)); return 0.5 - 0.5 * math.cos(math.pi * x)

def text_layer(text, f, fill, spacing=0.0):
    d0 = ImageDraw.Draw(Image.new('RGBA', (1, 1)))
    if spacing:
        ws = [d0.textlength(c, font=f) for c in text]; tw = int(sum(ws) + f.size * spacing * (len(text) - 1)) + 4
    else:
        tw = int(d0.textlength(text, font=f)) + 4
    th = int(f.size * 1.45)
    im = Image.new('RGBA', (max(tw, 1), th), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if spacing:
        x = 2
        for c, w in zip(text, ws): d.text((x, th / 2), c, font=f, fill=fill, anchor='lm'); x += w + f.size * spacing
    else: d.text((2, th / 2), text, font=f, fill=fill, anchor='lm')
    return im

def fit(name, size, text, maxw, spacing=0.0):
    """Reduce el cuerpo hasta que el texto quepa en maxw (títulos largos)."""
    while size > 24:
        f = font(name, size); d0 = ImageDraw.Draw(Image.new('RGBA', (1, 1)))
        w = d0.textlength(text, font=f) + f.size * spacing * max(0, len(text) - 1)
        if w <= maxw: return f
        size = int(size * 0.94)
    return font(name, size)

def put(frame, layer, cx, cy, a, anchor='mm', dy=0):
    if a <= 0: return
    x = int(cx - layer.width / 2) if anchor == 'mm' else int(cx); y = int(cy - layer.height / 2 + dy)
    if a < 1:
        r, g, b, al = layer.split(); al = al.point(lambda v: int(v * a)); layer = Image.merge('RGBA', (r, g, b, al))
    frame.alpha_composite(layer, (max(0, x), max(0, y)))

def wrap(text, f, maxw):
    d = ImageDraw.Draw(Image.new('RGB', (1, 1))); words, lines, cur = text.split(), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=f) <= maxw: cur = t
        else: lines.append(cur); cur = w
    lines.append(cur); return lines

def rule_layer(w=320):
    im = Image.new('RGBA', (w + 20, 20), (0, 0, 0, 0)); d = ImageDraw.Draw(im); st = THEME.get('rule', 'diamond')
    if st == 'bar': d.rectangle([10, 8, w + 10, 12], fill=GOLD); return im
    d.line([(10, 10), (w + 10, 10)], fill=GOLD, width=2); c = w / 2 + 10
    if st == 'diamond': d.polygon([(c, 3), (c + 7, 10), (c, 17), (c - 7, 10)], fill=GOLD)
    return im

# ---------- tipos ----------
def f_title(spec, t, D):
    fr = bg(spec.get('seed', 11))
    a = ease(t / 1.2); s = 1 + 0.03 * (t / D)
    _t = CASE(spec['title']); L = text_layer(_t, fit('cinzel600', int(116 * s), _t, 1680 * s, TR(0.10)), GOLD, TR(0.10))
    put(fr, L, W / 2, H / 2 - 40, a)
    if spec.get('sub'):
        put(fr, rule_layer(400), W / 2, H / 2 + 45, ease((t - .6) / 1))
        put(fr, text_layer(spec['sub'], font('corm500i', 56), CREAM), W / 2, H / 2 + 110, ease((t - .9) / 1))
    return fr

def f_ficha(spec, t, D):
    fr = bg(spec.get('seed', 13))
    put(fr, text_layer(CASE(spec['name']), fit('cinzel600', 110, CASE(spec['name']), 1680, TR(0.1)), GOLD, TR(0.1)), W / 2, H / 2 - 30, ease(t / .8), dy=int(30 * (1 - ease(t / .8))))
    put(fr, rule_layer(360), W / 2, H / 2 + 50, ease((t - .5) / .8))
    f_ = font('corm500i', 54); rl = wrap(spec.get('role', ''), f_, 1500)[:3]   # EJ20: el cargo largo se parte en líneas, no se sale del cuadro
    for k_, ln in enumerate(rl): put(fr, text_layer(ln, f_, CREAM), W / 2, H / 2 + 115 + k_ * 68, ease((t - .8) / .8))
    return fr

def f_quote(spec, t, D):
    fr = bg(spec.get('seed', 21)); f = font('corm500i', 62)
    lines = wrap('«' + spec['text'] + '»', f, 1400); lh = 84; y0 = H / 2 - len(lines) * lh / 2 - 40
    step = min(1.2, (D * 0.5) / max(1, len(lines)))
    for i, l in enumerate(lines):
        put(fr, text_layer(l, f, CREAM), W / 2, y0 + i * lh, ease((t - .3 - i * step) / .9))
    yb = y0 + len(lines) * lh + 30; ta = .3 + len(lines) * step
    put(fr, rule_layer(300), W / 2, yb, ease((t - ta) / .8))
    put(fr, text_layer(CASE(spec.get('attrib', '')), font('cinzel400', 30), GOLD, TR(0.15)), W / 2, yb + 55, ease((t - ta - .3) / .8))
    return fr

def f_list(spec, t, D):
    fr = bg(spec.get('seed', 41)); items = spec['items']; n = len(items)
    put(fr, text_layer(CASE(spec['header']), font('cinzel600', 58), GOLD, TR(0.12)), W / 2, 190, ease(t / .8))
    put(fr, rule_layer(360), W / 2, 250, ease((t - .3) / .8))
    step = min(1.4, (D * 0.65) / max(1, n)); gap = min(120, 640 / n)
    for i, it in enumerate(items):
        a, b = (it if isinstance(it, (list, tuple)) else (it, None))
        k = ease((t - .8 - i * step) / .7)
        put(fr, text_layer(a, font('corm500', 52), CREAM), W / 2, 330 + i * gap, k, dy=int(18 * (1 - k)))
        if b: put(fr, text_layer(b, font('corm500i', 40), DIM), W / 2, 374 + i * gap, k)
    return fr

def _timeline_plano(spec, t, D):
    """layout 'plano' de timeline: los hechos en horizontal, fechas a la misma altura, cada hecho bajo su fecha
    (nombre y, tras « · », detalle) y el rótulo 'between' centrado sobre la línea con holgura. Pensada para 2 hechos a leer de un vistazo."""
    fr = bg(spec.get('seed', 61)); d = ImageDraw.Draw(fr); ev = spec['events']; n = len(ev)
    x0, x1 = spec.get('x0', 520), spec.get('x1', 1400); y = H / 2 - 40
    k_line = ease((t - .9) / .8); xe = x0 + (x1 - x0) * k_line
    if k_line > .01: d.line([(x0, y), (xe, y)], fill=DIM + (255,), width=5)
    for i, (fecha, txt) in enumerate(ev):
        x = x0 + (x1 - x0) * (i / (n - 1) if n > 1 else .5); a = ease((t - .15 - i * 1.6) / .6)
        col = GOLD if i == 0 else RED; r = int(10 + 8 * a)
        if a > .02: d.ellipse([x - r, y - r, x + r, y + r], fill=tuple(int(c * a + 22 * (1 - a)) for c in col))
        nom, _, det = txt.partition(' · '); f_ = CASE(fecha); nm = CASE(nom)
        put(fr, text_layer(f_, fit('cinzel600', 84, f_, 760, TR(0.05)), GOLD, TR(0.05)), x, y - 150, a)
        put(fr, text_layer(nm, fit('cinzel600', 58, nm, 760, TR(0.05)), CREAM, TR(0.05)), x, y + 100, a)
        if det: put(fr, text_layer(det, font('corm500i', 52), CREAM), x, y + 175, a)
    if spec.get('between'): put(fr, text_layer(spec['between'], font('corm500i', 64), GOLD), (x0 + x1) / 2, y - 50, ease((t - 2.4) / .7))
    return fr

def f_timeline(spec, t, D):
    """Cronología. Opciones (todas opcionales, sin ellas la salida es idéntica a la anterior): scale (tamaño de fechas y textos),
    draw (segundos que tarda en trazarse la línea), x0/x1 (extremos de la línea), between (rótulo sobre la línea entre el primer y el último hecho),
    layout 'plano' (ver _timeline_plano)."""
    if spec.get('layout') == 'plano': return _timeline_plano(spec, t, D)
    fr = bg(spec.get('seed', 51)); ev = spec['events']; n = len(ev); sc = spec.get('scale', 1.0)
    y = H / 2 + 20; x0, x1 = spec.get('x0', 220), spec.get('x1', W - 220)
    if spec.get('header'): put(fr, text_layer(CASE(spec['header']), font('cinzel600', 50), GOLD, TR(0.12)), W / 2, 150, ease(t / .8))
    p = ease((t - .3) / spec.get('draw', D * 0.6)); d = ImageDraw.Draw(fr)
    d.line([(x0, y), (x0 + (x1 - x0) * p, y)], fill=GOLD, width=3)
    for i, (yr, txt) in enumerate(ev):
        fx = (i / (n - 1)) if n > 1 else .5; x = x0 + (x1 - x0) * fx
        k = ease((p - fx) * 6 + 1) if p >= fx else 0
        if k <= 0: continue
        r = 11 * k; d.ellipse([x - r, y - r, x + r, y + r], fill=GOLD)
        up = i % 2 == 0
        put(fr, text_layer(yr, font('cinzel600', int(44 * sc)), GOLD), x, y - 70 * sc if up else y + 70 * sc, k)
        ls_ = wrap(txt, font('corm500', int(38 * sc)), int(380 * sc))
        for j, l in enumerate(ls_[::-1] if up else ls_):
            put(fr, text_layer(l, font('corm500', int(38 * sc)), CREAM), x, (y - 135 * sc - j * 46 * sc) if up else (y + 130 * sc + j * 46 * sc), k)
    if spec.get('between'): put(fr, text_layer(spec['between'], font('corm500i', int(44 * sc)), GOLD), (x0 + x1) / 2, y - 40 * sc, ease((t - .3 - spec.get('draw', D * 0.6)) / .7))
    return fr

_land = {}
def fit_bbox(bbox):
    """Amplía el encuadre a 16:9 sin deformar (corrección por latitud) y deja aire arriba para el título."""
    lon0, lat0, lon1, lat1 = bbox; lat1 += (lat1 - lat0) * 0.16
    k = math.cos(math.radians((lat0 + lat1) / 2)); cx, cy = (lon0 + lon1) / 2, (lat0 + lat1) / 2
    L, A = lon1 - lon0, lat1 - lat0; need = W * A / (k * H)
    if need > L: L = need
    else: A = L * k * H / W
    return [cx - L / 2, cy - A / 2, cx + L / 2, cy + A / 2]
def _geo(name):
    if name in _land: return _land[name]
    from sources import download
    p = download(f'https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/{name}.geojson', '.geojson')
    _land[name] = json.load(open(p)); return _land[name]

def _map_base(bbox, seed):
    key = ('map', tuple(bbox))
    if key in _bgcache: return _bgcache[key].copy()
    lon0, lat0, lon1, lat1 = bbox = fit_bbox(bbox)
    # ajusta el encuadre a 16:9 en proyección equirectangular corregida por latitud
    k = math.cos(math.radians((lat0 + lat1) / 2))
    def P(lon, lat): return ((lon - lon0) / (lon1 - lon0) * W, (lat1 - lat) / (lat1 - lat0) * H)
    im = Image.new('RGBA', (W, H), SEA + (255,)); d = ImageDraw.Draw(im)
    for f in _geo('ne_50m_land')['features']:
        g = f['geometry']; polys = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
        for poly in polys:
            pts = [P(x, y) for x, y in poly[0]]
            if len(pts) > 2: d.polygon(pts, fill=LAND + (255,), outline=COAST + (255,))
    try:
        for f in _geo('ne_50m_rivers_lake_centerlines')['features']:
            g = f['geometry']; ls = g['coordinates'] if g['type'] == 'MultiLineString' else [g['coordinates']]
            for l in ls: d.line([P(x, y) for x, y in l], fill=RIVER + (255,), width=3)
    except Exception: pass
    im = im.filter(ImageFilter.GaussianBlur(0.6))
    vg = bg(seed); arr = np.asarray(im).astype(np.float32); v = np.asarray(vg).astype(np.float32)
    arr[..., :3] = arr[..., :3] * 0.75 + v[..., :3] * 0.35
    out = Image.fromarray(np.clip(arr, 0, 255).astype('uint8'), 'RGBA'); _bgcache[key] = out
    return out.copy()

def f_map(spec, t, D):
    bbox = spec['bbox']; lon0, lat0, lon1, lat1 = fit_bbox(bbox)
    def P(lon, lat): return ((lon - lon0) / (lon1 - lon0) * W, (lat1 - lat) / (lat1 - lat0) * H)
    fr = _map_base(bbox, spec.get('seed', 61)); d = ImageDraw.Draw(fr)
    # zonas: países que se tiñen de un color a otro. [{'paises': ['Spain'], 'color': [r,g,b], 'desde': s, 'dur': s, 'alfa': 0-255}]
    for z in spec.get('zonas', []):
        k = ease((t - z.get('desde', .5)) / z.get('dur', 1.6))
        if k <= 0: continue
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay); col = tuple(z['color'])[:3] + (int(z.get('alfa', 150) * k),)
        want = set(z['paises'])
        for f in _geo('ne_50m_admin_0_countries')['features']:
            pr = f['properties']
            if not (want & {pr.get('ADMIN'), pr.get('NAME'), pr.get('NAME_EN')}): continue
            g = f['geometry']; polys = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
            for poly in polys:
                pts = [P(x, y) for x, y in poly[0]]
                if len(pts) > 2: ld.polygon(pts, fill=col, outline=col[:3] + (min(255, col[3] + 60),))
        fr.alpha_composite(lay)
    if spec.get('title'):
        band = Image.new('RGBA', (W, 170), (0, 0, 0, 0)); bd = ImageDraw.Draw(band)
        for yy in range(170): bd.line([(0, yy), (W, yy)], fill=(8, 8, 10, int(200 * (1 - yy / 170) ** 1.2)))
        fr.alpha_composite(band, (0, 0))
        put(fr, text_layer(CASE(spec['title']), font('cinzel600', 46), GOLD, TR(0.12)), W / 2, 72, ease(t / .8))
    pts = spec.get('points', []); arrows = spec.get('arrows', [])
    for i, p in enumerate(pts):
        k = ease((t - .5 - i * .35) / .6)
        if k <= 0: continue
        x, y = P(p['lon'], p['lat']); r = 9 * k
        d.ellipse([x - r, y - r, x + r, y + r], fill=GOLD, outline=(20, 15, 10))
        put(fr, text_layer(p['name'], font('corm600', 40), CREAM), x + 16, y, k, anchor='lm')
    for i, p in enumerate(pts):  # EJ18-D: anillos de pulso = acontecimientos simultáneos
        if not (spec.get('pulse') or p.get('pulse')): continue
        x, y = P(p['lon'], p['lat'])
        for q in (0, .5):
            ph = ((t - .5 - i * .35) * .8 + q) % 1
            if t < .9 + i * .35: break
            R_ = 12 + 70 * ph; d.ellipse([x - R_, y - R_, x + R_, y + R_], outline=tuple(p.get('color', RED))[:3] + (int(230 * (1 - ph)),), width=4)
    for a_, b_, lab in spec.get('links', []):  # EJ18-D: distancia o relación entre dos puntos (línea discontinua que se traza)
        k = ease((t - .9 - len(pts) * .35) / 1.2)
        if k <= 0: continue
        (x0, y0), (x1, y1) = P(pts[a_]['lon'], pts[a_]['lat']), P(pts[b_]['lon'], pts[b_]['lat'])
        n = 40
        for j in range(n):
            if j % 2 or j / n > k: continue
            d.line([(x0 + (x1 - x0) * j / n, y0 + (y1 - y0) * j / n), (x0 + (x1 - x0) * (j + 1) / n, y0 + (y1 - y0) * (j + 1) / n)], fill=CREAM + (220,), width=4)
        if lab and k > .7: put(fr, text_layer(lab, font('cinzel600', 44), CREAM, TR(0.08)), (x0 + x1) / 2, (y0 + y1) / 2 - 46, ease((k - .7) / .3))
    t0 = .6 + len(pts) * .35
    for i, a in enumerate(arrows):
        path = [P(lon, lat) for lon, lat in a['path']]
        k = ease((t - t0 - i * 1.0) / 1.6)
        if k <= 0 or len(path) < 2: continue
        L = [math.dist(path[j], path[j + 1]) for j in range(len(path) - 1)]; tot = sum(L); goal = tot * k; acc = 0; seg = [path[0]]
        for j, l in enumerate(L):
            if acc + l >= goal:
                r = (goal - acc) / l; seg.append((path[j][0] + (path[j + 1][0] - path[j][0]) * r, path[j][1] + (path[j + 1][1] - path[j][1]) * r)); break
            seg.append(path[j + 1]); acc += l
        col = tuple(a.get('color', RED))
        d.line(seg, fill=col, width=7, joint='curve')
        (xa, ya), (xb, yb) = seg[-2], seg[-1]; ang = math.atan2(yb - ya, xb - xa)
        d.polygon([(xb + 22 * math.cos(ang), yb + 22 * math.sin(ang)), (xb + 14 * math.cos(ang + 2.4), yb + 14 * math.sin(ang + 2.4)),
                   (xb + 14 * math.cos(ang - 2.4), yb + 14 * math.sin(ang - 2.4))], fill=col)
        if a.get('label') and k > .6:
            mx, my = path[len(path) // 2]; put(fr, text_layer(a['label'], font('corm500i', 38), CREAM), mx, my - 36, ease((k - .6) / .4))
    return fr

KIND = dict(title=f_title, ficha=f_ficha, quote=f_quote, list=f_list, timeline=f_timeline, map=f_map)

# ================= GRAFISMO v3 =================
CYAN = (120, 220, 235)
def _lerp(a, b, k): return a + (b - a) * k
def _img(spec, key='_path'):
    c = _bgcache.get(('img', spec[key]))
    if c is None: c = Image.open(spec[key]).convert('RGB'); _bgcache[('img', spec[key])] = c
    return c

def _draw_land(d, P, view, scale):
    lon0, lat0, lon1, lat1 = view
    for f in _geo('ne_50m_land')['features']:
        g = f['geometry']; polys = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
        for poly in polys:
            ring = poly[0]; xs = [q[0] for q in ring]; ys = [q[1] for q in ring]
            if max(xs) < lon0 or min(xs) > lon1 or max(ys) < lat0 or min(ys) > lat1: continue
            step = max(1, int(len(ring) / 4000)) if scale > 40 else 1
            pts = [P(x, y) for x, y in ring[::step]]
            if len(pts) > 2: d.polygon(pts, fill=LAND + (255,), outline=COAST + (255,))
    try:
        for f in _geo('ne_50m_rivers_lake_centerlines')['features']:
            g = f['geometry']; ls = g['coordinates'] if g['type'] == 'MultiLineString' else [g['coordinates']]
            for l in ls:
                if all(not (lon0 <= x <= lon1 and lat0 <= y <= lat1) for x, y in l[::5] + [l[-1]]): continue
                d.line([P(x, y) for x, y in l], fill=RIVER + (255,), width=3 if scale < 60 else 2)
    except Exception: pass

def f_mapfly(spec, t, D):
    """Viaje de cámara sobre el mapa entre varios encuadres (zoom logarítmico), con lugares y rutas."""
    keys = [fit_bbox(b) for b in spec['keys']]; n = len(keys) - 1
    T = D * spec.get('travel', 0.65); u = min(n, max(0., t / T * n)) if n else 0
    i = min(n - 1, int(u)) if n else 0; k = ease(u - i) if n else 0
    a, b = keys[i], keys[min(n, i + 1)]
    sa, sb = a[2] - a[0], b[2] - b[0]; span = sa * (sb / sa) ** k
    cx = _lerp((a[0] + a[2]) / 2, (b[0] + b[2]) / 2, ease(k)); cy = _lerp((a[1] + a[3]) / 2, (b[1] + b[3]) / 2, ease(k))
    ratio = (a[3] - a[1]) / sa; vs = span * ratio
    view = [cx - span / 2, cy - vs / 2, cx + span / 2, cy + vs / 2]
    def P(lon, lat): return ((lon - view[0]) / span * W, (view[3] - lat) / vs * H)
    im = Image.new('RGBA', (W, H), SEA + (255,)); d = ImageDraw.Draw(im)
    _draw_land(d, P, view, span)
    v = np.asarray(bg(spec.get('seed', 61))).astype(np.float32); arr = np.asarray(im).astype(np.float32)
    arr[..., :3] = arr[..., :3] * 0.75 + v[..., :3] * 0.35
    fr = Image.fromarray(np.clip(arr, 0, 255).astype('uint8'), 'RGBA'); d = ImageDraw.Draw(fr)
    # cuadrícula de coordenadas tenue
    gstep = 10 ** math.floor(math.log10(span / 3))
    for g_ in np.arange(math.floor(view[0] / gstep) * gstep, view[2], gstep): x = P(g_, 0)[0]; d.line([(x, 0), (x, H)], fill=(255, 255, 255, 14))
    for g_ in np.arange(math.floor(view[1] / gstep) * gstep, view[3], gstep): y = P(0, g_)[1]; d.line([(0, y), (W, y)], fill=(255, 255, 255, 14))
    for p_ in spec.get('points', []):
        at = p_.get('at', 0) * D; kk = ease((t - at) / .6)
        if kk <= 0: continue
        x, y = P(p_['lon'], p_['lat'])
        if not (-50 < x < W + 50 and -50 < y < H + 50): continue
        r = (8 + 6 * p_.get('big', 0)) * kk
        if p_.get('pulse'):
            rr = r + 18 * ((t * 1.2) % 1); d.ellipse([x - rr, y - rr, x + rr, y + rr], outline=GOLD + (int(200 * (1 - (t * 1.2) % 1)),), width=2)
        d.ellipse([x - r, y - r, x + r, y + r], fill=GOLD, outline=(20, 15, 10))
        put(fr, text_layer(p_['name'], font('corm600', 40 + 8 * p_.get('big', 0)), CREAM), x + 18, y, kk, anchor='lm')
    for j, a_ in enumerate(spec.get('arrows', [])):
        at = a_.get('at', .7) * D; kk = ease((t - at) / a_.get('dur', 1.6))
        if kk <= 0: continue
        path = [P(lon, lat) for lon, lat in a_['path']]
        L = [math.dist(path[q], path[q + 1]) for q in range(len(path) - 1)]; tot = sum(L); goal = tot * kk; acc = 0; seg = [path[0]]
        for q, l in enumerate(L):
            if acc + l >= goal: r_ = (goal - acc) / max(l, 1e-6); seg.append((path[q][0] + (path[q + 1][0] - path[q][0]) * r_, path[q][1] + (path[q + 1][1] - path[q][1]) * r_)); break
            seg.append(path[q + 1]); acc += l
        col = tuple(a_.get('color', RED)); d.line(seg, fill=col, width=7, joint='curve')
        if len(seg) > 1:
            (xa, ya), (xb, yb) = seg[-2], seg[-1]; ang = math.atan2(yb - ya, xb - xa)
            d.polygon([(xb + 22 * math.cos(ang), yb + 22 * math.sin(ang)), (xb + 14 * math.cos(ang + 2.4), yb + 14 * math.sin(ang + 2.4)), (xb + 14 * math.cos(ang - 2.4), yb + 14 * math.sin(ang - 2.4))], fill=col)
        if a_.get('label') and kk > .6:
            mx, my = path[len(path) // 2]; put(fr, text_layer(a_['label'], font('corm500i', 38), CREAM), mx + 20, my, ease((kk - .6) / .4), anchor='lm')
    if spec.get('title'):
        band = Image.new('RGBA', (W, 170), (0, 0, 0, 0)); bd = ImageDraw.Draw(band)
        for yy in range(170): bd.line([(0, yy), (W, yy)], fill=(8, 8, 10, int(200 * (1 - yy / 170) ** 1.2)))
        fr.alpha_composite(band, (0, 0)); put(fr, text_layer(CASE(spec['title']), font('cinzel600', 46), GOLD, TR(0.12)), W / 2, 72, ease(t / .8))
    return fr

def _fit(img, bw, bh):
    w, h = img.size; s = min(bw / w, bh / h); return img.resize((int(w * s), int(h * s)), Image.LANCZOS)

def f_scan(spec, t, D):
    """Escáner forense sobre una imagen real: barrido de TAC, rejilla, marca de hallazgo y datos."""
    src = _img(spec); fr = Image.new('RGBA', (W, H), (4, 8, 12, 255))
    im = _fit(src, 1000, 940); g = np.asarray(im.convert('L')).astype(np.float32) / 255
    xr = 1 - g if spec.get('invert', True) else g
    xr = np.clip((xr - .15) * 1.5, 0, 1) ** 1.2
    tint = np.stack([xr * 120, xr * 225, xr * 240], -1); orig = np.stack([g * 210, g * 200, g * 185], -1)
    p = ease(t / (D * .45)); hh = im.height; cut = int(hh * p)
    out = orig.copy(); out[:cut] = tint[:cut]
    if 0 < cut < hh: out[max(0, cut - 4):cut + 2] = [200, 255, 255]
    ox, oy = 180 + (1000 - im.width) // 2, (H - im.height) // 2
    fr.alpha_composite(Image.fromarray(out.astype('uint8')).convert('RGBA'), (ox, oy)); d = ImageDraw.Draw(fr)
    for gx in range(ox, ox + im.width, 64): d.line([(gx, oy), (gx, oy + hh)], fill=CYAN + (22,))
    for gy in range(oy, oy + hh, 64): d.line([(ox, gy), (ox + im.width, gy)], fill=CYAN + (22,))
    d.rectangle([ox, oy, ox + im.width, oy + hh], outline=CYAN + (90,), width=2)
    for i, txt in enumerate(spec.get('hud', ['TC · CORTE AXIAL', 'MOMIA C1 · MUSEO EGIPCIO DEL CAIRO'])):
        put(fr, text_layer(txt, font('cinzel400', 24), CYAN, TR(0.15)), 1290, 90 + i * 36, ease((t - .3) / .6), anchor='lm')
    if spec.get('mark'):
        mx, my, mr = spec['mark']; X, Y, R = ox + mx * im.width, oy + my * hh, mr * im.width
        k = ease((t - D * .5) / .8)
        if k > 0:
            ang = 360 * k; d.arc([X - R, Y - R, X + R, Y + R], -90, -90 + ang, fill=(235, 70, 50, 255), width=5)
            if k >= 1:
                pulse = R + 14 * ((t * 1.5) % 1); d.ellipse([X - pulse, Y - pulse, X + pulse, Y + pulse], outline=(235, 70, 50, int(160 * (1 - (t * 1.5) % 1))), width=2)
            lab = text_layer(CASE(spec.get('label', '')), font('cinzel600', 36), (245, 120, 90), TR(0.1))
            right = ox + im.width + 40 + lab.width + 20 < W; lx = ox + im.width + 40 if right else ox - 40; ka = ease((t - D * .5 - .6) / .6)
            if ka > 0:
                d.line([(X + R * (1 if lx > X else -1), Y), (_lerp(X, lx, ka), Y)], fill=(235, 70, 50, 255), width=3)
                put(fr, lab, lx + (10 if lx > X else -lab.width - 10), Y, ka, anchor='lm')
                if spec.get('sublabel'):
                    sl = text_layer(spec['sublabel'], font('corm500i', 36), CREAM); put(fr, sl, lx + (10 if lx > X else -sl.width - 10), Y + 50, ka, anchor='lm')
    return fr

def f_doc_txt(spec, t, D):
    """Documento sin imagen: título, texto y fuente en tarjeta tipográfica."""
    fr = bg(spec.get('seed', 71)); f = font('corm500i', 60); lh = 80
    put(fr, text_layer(CASE(spec.get('title', '')), fit('cinzel600', 58, CASE(spec.get('title', '')), 1500, TR(0.12)), GOLD, TR(0.12)), W / 2, 230, ease(t / .8))
    put(fr, rule_layer(360), W / 2, 295, ease((t - .3) / .8))
    lines = [l for x in spec.get('lines', []) for l in wrap(x, f, 1400)]
    y0 = H / 2 - len(lines) * lh / 2 + 20; step = min(1.0, (D * 0.45) / max(1, len(lines)))
    for i, l in enumerate(lines):
        put(fr, text_layer(l, f, CREAM), W / 2, y0 + i * lh, ease((t - .6 - i * step) / .9))
    if spec.get('source'):
        put(fr, text_layer(spec['source'], font('corm500', 34), GOLD), W / 2, H - 170, ease((t - 1.2 - len(lines) * step) / .8))
    return fr

def f_doc(spec, t, D):
    """Documento real (papiro, inscripción) con acercamiento al detalle y traducción línea a línea."""
    if not spec.get('_path'): return f_doc_txt(spec, t, D)
    src = _img(spec); fr = bg(spec.get('seed', 71))
    fx, fy, fw, fh = spec.get('focus', [0, 0, 1, 1]); k = ease(t / (D * .5))
    w0, h0 = src.size; vw = _lerp(1, fw, k) * w0; vh = _lerp(1, fh, k) * h0
    cx = _lerp(w0 / 2, (fx + fw / 2) * w0, k); cy = _lerp(h0 / 2, (fy + fh / 2) * h0, k)
    box = [cx - vw / 2, cy - vh / 2, cx + vw / 2, cy + vh / 2]
    pleno = spec.get('layout') == 'pleno' or not spec.get('lines')
    if pleno and spec.get('lines') and not spec.get('_pie'): spec = dict(spec, _pie=spec['lines'][0])  # EJ18-D: el documento es el protagonista
    view = src.crop(tuple(int(v) for v in box)); view = _fit(view, 1760, 960) if pleno else _fit(view, 1240, 960)
    ox = (W - view.width) // 2 if pleno else max(70, 1220 - view.width); oy = (H - view.height) // 2 - (40 if pleno else 0)
    sh_ = Image.new('RGBA', (view.width + 60, view.height + 60), (0, 0, 0, 0)); ImageDraw.Draw(sh_).rectangle([30, 30, view.width + 30, view.height + 30], fill=(0, 0, 0, 170))
    fr.alpha_composite(sh_.filter(ImageFilter.GaussianBlur(18)), (ox - 22, oy - 18)); fr.alpha_composite(view.convert('RGBA'), (ox, oy)); d = ImageDraw.Draw(fr)
    if pleno:
        d.rectangle([ox - 2, oy - 2, ox + view.width + 2, oy + view.height + 2], outline=GOLD + (120,), width=2)
        g = Image.new('RGBA', (W, 200), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
        for yy in range(200): gd.line([(0, yy), (W, yy)], fill=(6, 6, 8, int(225 * (yy / 200) ** 1.2)))
        fr.alpha_composite(g, (0, H - 200))
        put(fr, text_layer(CASE(spec.get('title', '')), fit('cinzel600', 44, CASE(spec.get('title', '')), W - 300, TR(0.08)), GOLD, TR(0.08)), 150, H - 112, ease((t - .3) / .8), anchor='lm')
        pie = ' · '.join(x for x in (spec.get('_pie'), spec.get('source')) if x)
        if pie: put(fr, text_layer(pie, fit('corm500i', 32, pie, W - 320), CREAM), 152, H - 62, ease((t - .8) / .8), anchor='lm')
        return fr
    d.rectangle([ox - 2, oy - 2, ox + view.width + 2, oy + view.height + 2], outline=GOLD + (120,), width=2)
    if spec.get('hl'):
        hx, hy, hw, hh = spec['hl']; kk = ease((t - D * .5) / .6)
        if kk > 0:
            X0, Y0 = ox + hx * view.width, oy + hy * view.height; d.rectangle([X0, Y0, X0 + hw * view.width * kk, Y0 + hh * view.height], outline=GOLD + (255,), width=4)
    ty = 170
    for tl_ in wrap(CASE(spec.get('title', '')), font('cinzel600', 38), 560):
        put(fr, text_layer(tl_, font('cinzel600', 38), GOLD, TR(0.06)), 1290, ty, ease(t / .8), anchor='lm'); ty += 52
    put(fr, rule_layer(260), 1290 + 140, ty + 5, ease((t - .3) / .8))
    lines = spec.get('lines', []); step = (D * .7) / max(1, len(lines)); y = ty + 70
    for i, l in enumerate(lines):
        for j, ww in enumerate(wrap(l, font('corm500i', 42), 520)):
            put(fr, text_layer(ww, font('corm500i', 42), CREAM), 1290, y, ease((t - .8 - i * step) / .7), anchor='lm'); y += 54
        y += 26
    if spec.get('source'): put(fr, text_layer(spec['source'], font('corm500', 28), DIM), 1290, H - 120, ease((t - 1) / .8), anchor='lm')
    return fr

def f_board(spec, t, D):
    """Tablero de investigación: fichas de papel unidas por hilo rojo."""
    fr = bg(spec.get('seed', 81)); d = ImageDraw.Draw(fr); nodes = spec['nodes']; n = len(nodes)
    pos = spec.get('pos') or [(W / 2 + 620 * math.cos(2 * math.pi * i / n - math.pi / 2) * (0 if (i == 0 and spec.get('center')) else 1),
                               H / 2 + 50 + 330 * math.sin(2 * math.pi * i / n - math.pi / 2) * (0 if (i == 0 and spec.get('center')) else 1)) for i in range(n)]
    step = (D * .45) / max(1, n)
    for i, j in spec.get('links', []):
        kk = ease((t - .4 - max(i, j) * step - .3) / .7)
        if kk <= 0: continue
        (x0, y0), (x1, y1) = pos[i], pos[j]; d.line([(x0, y0), (_lerp(x0, x1, kk), _lerp(y0, y1, kk))], fill=STRING + (255,), width=4)
    for i, (name, role) in enumerate(nodes):
        kk = ease((t - .4 - i * step) / .5)
        if kk <= 0: continue
        x, y = pos[i]; cw, ch = 300, 150
        card = Image.new('RGBA', (cw + 40, ch + 40), (0, 0, 0, 0)); cd = ImageDraw.Draw(card)
        cd.rectangle([24, 24, cw + 24, ch + 24], fill=(0, 0, 0, 90)); card = card.filter(ImageFilter.GaussianBlur(6)); cd = ImageDraw.Draw(card)
        cd.rectangle([16, 16, cw + 16, ch + 16], fill=PAPER + (255,))
        cd.text((cw / 2 + 16, 70), name.upper(), font=font('cinzel600', 34 if len(name) < 14 else 26), fill=INK, anchor='mm')
        cd.text((cw / 2 + 16, 120), role, font=font('corm500i', 28), fill=tuple(int(a * .55 + b * .45) for a, b in zip(INK, PAPER)), anchor='mm')
        cd.ellipse([cw / 2 + 6, 10, cw / 2 + 26, 30], fill=STRING + (255,))
        card = card.rotate(((i * 37) % 9 - 4) * .8, resample=Image.BICUBIC, expand=True)
        put(fr, card, x, y - 25 * (1 - kk), kk)
    if spec.get('title'): put(fr, text_layer(CASE(spec['title']), font('cinzel600', 46), GOLD, TR(0.12)), W / 2, 70, ease(t / .8))
    return fr

def f_counter(spec, t, D):
    fr = bg(spec.get('seed', 91)); k = ease(t / (D * .55)); v = _lerp(spec.get('from', 0), spec['to'], k)
    txt = f"{int(round(v)):,}".replace(',', '.')
    put(fr, text_layer(spec.get('prefix', '') + txt, font('cinzel600', 200), GOLD, TR(0.04)), W / 2, H / 2 - 50, ease(t / .5))
    put(fr, rule_layer(420), W / 2, H / 2 + 80, ease((t - .4) / .8))
    put(fr, text_layer(spec.get('label', ''), font('corm500i', 60), CREAM), W / 2, H / 2 + 150, ease((t - .6) / .8))
    return fr

def f_split(spec, t, D):
    fr = bg(spec.get('seed', 95)); d = ImageDraw.Draw(fr); k = ease((t - .2) / .8)
    d.line([(W / 2, H / 2 - 380 * k), (W / 2, H / 2 + 380 * k)], fill=GOLD, width=2)
    for side, cx, col in (('left', W / 4, DIM), ('right', 3 * W / 4, GOLD)):
        s_ = spec[side]; at = .4 if side == 'left' else D * .4
        put(fr, text_layer(CASE(s_['title']), font('cinzel600', 44), col, TR(0.12)), cx, 260, ease((t - at) / .7))
        y = 360
        for i, l in enumerate(s_.get('lines', [])):
            for ww in wrap(l, font('corm500', 44), 700):
                put(fr, text_layer(ww, font('corm500', 44), CREAM if side == 'right' else DIM), cx, y, ease((t - at - .4 - i * .5) / .6)); y += 58
            y += 24
        if side == 'left' and spec.get('strike', True) and t > D * .4:
            kk = ease((t - D * .4) / .4)
            if kk > 0: d.line([(cx - 330, 330), (cx - 330 + 660 * kk, 330 + (y - 360) * kk)], fill=RED + (200,), width=5)
    return fr

KIND.update(mapfly=f_mapfly, scan=f_scan, doc=f_doc, board=f_board, counter=f_counter, split=f_split)


def f_flow(spec, t, D):
    """Esquema de flujo de crédito (Ej15): A presta a B, B presta a C; en la segunda mitad A deja de prestar y se ve qué se rompe.
    spec: {a,b,c, ab, bc, corte: {ab, b, c}}. Sin cifras: es un mecanismo, no un dato."""
    fr = bg(spec.get('seed', 47)); d = ImageDraw.Draw(fr)
    ys = H / 2 + 20; xs = (W * .17, W * .5, W * .83); bw, bh = 400, 150
    cut = ease((t - D * .52) / .5); on = ease((t - .3) / .7)
    names = (spec['a'], spec['b'], spec['c'])
    for i, (x, nm) in enumerate(zip(xs, names)):
        col = RED if (cut > .5 and i >= 1) else GOLD
        if i == 1 and cut > .5: col = RED
        a = ease((t - .15 - i * .25) / .6)
        d.rounded_rectangle([x - bw / 2, ys - bh / 2, x + bw / 2, ys + bh / 2], radius=18, outline=tuple(col) + (int(255 * a),), width=4)
        put(fr, text_layer(CASE(nm), fit('cinzel600', 40, CASE(nm), bw - 30, TR(0.06)), CREAM if a > .3 else DIM, TR(0.06)), x, ys, a)
    def arrow(x0, x1, k, col, lab, dash=False):
        if k <= 0: return
        x1k = x0 + (x1 - x0) * k; yy = ys
        if dash:
            xx = x0
            while xx < x1k: d.line([(xx, yy), (min(xx + 26, x1k), yy)], fill=tuple(col), width=6); xx += 46
        else: d.line([(x0, yy), (x1k, yy)], fill=tuple(col), width=7)
        if k > .95 and not dash: d.polygon([(x1, yy), (x1 - 30, yy - 18), (x1 - 30, yy + 18)], fill=tuple(col))
        if lab: put(fr, text_layer(lab, font('corm500i', 40), CREAM), (x0 + x1) / 2, yy - 62, min(1, k))
    g1, g2 = xs[0] + bw / 2 + 10, xs[1] - bw / 2 - 10; h1, h2 = xs[1] + bw / 2 + 10, xs[2] - bw / 2 - 10
    corte = spec.get('corte', {})
    arrow(g1, g2, on, RED if cut > .5 else GOLD, corte.get('ab') if cut > .5 else spec.get('ab'), dash=cut > .5)
    arrow(h1, h2, ease((t - .8) / .7), DIM if cut > .5 else GOLD, corte.get('bc') if cut > .5 else spec.get('bc'), dash=cut > .5)
    if cut > .5:
        xm = (g1 + g2) / 2
        d.line([(xm - 34, ys - 34), (xm + 34, ys + 34)], fill=RED + (255,), width=9); d.line([(xm - 34, ys + 34), (xm + 34, ys - 34)], fill=RED + (255,), width=9)
        put(fr, text_layer(corte.get('b', ''), font('corm500i', 40), CREAM), xs[1], ys + bh / 2 + 70, cut)
        put(fr, text_layer(corte.get('c', ''), font('corm500i', 40), CREAM), xs[2], ys + bh / 2 + 70, cut)
    if spec.get('title'): put(fr, text_layer(CASE(spec['title']), font('cinzel600', 44), GOLD, TR(0.12)), W / 2, 150, ease(t / .8))
    return fr

KIND.update(flow=f_flow)

def f_kw(spec, t, D):
    """Palabra clave a pantalla completa: palabra grande dorada, filete y subtítulo.
    Opciones nuevas (Ej15, opcionales; sin ellas la salida es idéntica): head (encabezado pequeño arriba), h_in (instante de entrada del
    encabezado; <0 = ya visible), w_in (retraso de la palabra), s_in (instante del subtítulo)."""
    fr = bg(spec.get('seed', 97)); w = CASE(spec['word'].replace('«', '').replace('»', '')); wi = spec.get('w_in', 0.0); k = ease((t - wi) / .6)
    if spec.get('head'):
        hd = CASE(spec['head']); put(fr, text_layer(hd, fit('cinzel600', 64, hd, W - 300, TR(0.1)), GOLD, TR(0.1)), W / 2, 230, ease((t - spec.get('h_in', 0.0)) / .6))
    put(fr, text_layer(w, fit('cinzel600', 170, w, W - 200, TR(0.04)), GOLD, TR(0.04)), W / 2, H / 2 - 20, k, dy=int(30 * (1 - k)))
    put(fr, rule_layer(360), W / 2, H / 2 + 110, ease((t - wi - .4) / .8))
    if spec.get('sub'): put(fr, text_layer(spec['sub'], font('corm500i', 54), CREAM), W / 2, H / 2 + 180, ease((t - spec.get('s_in', wi + .6)) / .8))
    return fr

KIND.update(kw=f_kw)


# ---------- v3: accesibilidad y grafismo explicativo ----------
def _photo(spec, w, h, bw=True):
    """Foto real recortada a w×h (en B/N por defecto), con marco fino; None si no hay."""
    from PIL import ImageOps
    p = spec.get('_path')
    if not p or not os.path.exists(p): return None
    im = ImageOps.fit(Image.open(p).convert('L' if bw else 'RGB'), (w, h), centering=(0.5, 0.3))
    im = im.convert('RGBA'); d = ImageDraw.Draw(im); d.rectangle([0, 0, w - 1, h - 1], outline=GOLD + (160,), width=2)
    return im

def _col(c, default=None): return tuple(int(x) for x in c) if c else (default or GOLD)

def f_ficha_v3(spec, t, D):
    """Ficha con foto real: retrato a la izquierda, nombre, cargo y grupo a la derecha."""
    if not spec.get('_path'): return f_ficha(spec, t, D)
    fr = bg(spec.get('seed', 13)); ph = _photo(spec, 560, 700); k = ease(t / .9)
    put(fr, ph, 540, H / 2 + int(20 * (1 - k)), k)
    col = _col(spec.get('color')); d = ImageDraw.Draw(fr)
    if spec.get('color') and k > .2: d.rectangle([900, H / 2 - 140, 908, H / 2 + 160], fill=col)
    nm = CASE(spec['name']); MAXW = W - 940 - 90
    put(fr, text_layer(nm, fit('cinzel600', 92, nm, MAXW, TR(0.08)), GOLD, TR(0.08)), 940, H / 2 - 80, ease((t - .3) / .8), anchor='lt')
    fr_ = font('corm500i', 50); rl = wrap(spec.get('role', ''), fr_, MAXW)
    if len(rl) > 2: fr_ = font('corm500i', 42); rl = wrap(spec.get('role', ''), fr_, MAXW)[:3]
    y = H / 2 + 30
    for ln in rl: put(fr, text_layer(ln, fit('corm500i', fr_.size, ln, MAXW), CREAM), 942, y, ease((t - .7) / .8), anchor='lt'); y += int(fr_.size * 1.25)
    if spec.get('group'):
        g = CASE(spec['group']); put(fr, text_layer(g, fit('cinzel400', 34, g, MAXW, TR(0.14)), col, TR(0.14)), 942, y + 18, ease((t - 1.0) / .8), anchor='lt')
    return fr

def f_cast(spec, t, D):
    """Tablero de protagonistas agrupados por bando: foto, nombre y papel. Entran escalonados."""
    fr = bg(spec.get('seed', 17)); groups = spec['groups']
    if spec.get('title'): put(fr, text_layer(CASE(spec['title']), font('cinzel600', 54), GOLD, TR(0.12)), W / 2, 92, ease(t / .8))
    tot = sum(len(g['people']) for g in groups); step = min(.55, (D * .55) / max(1, tot)); idx = 0
    gw = (W - 160) / len(groups); d = ImageDraw.Draw(fr)
    def layout(n):
        cols = n if (gw - 40) / max(1, n) - 24 >= 150 else max(1, int((gw - 40) // 174)); return cols, math.ceil(n / cols)
    maxrows = max(layout(len(g['people']))[1] for g in groups)
    for gi, g in enumerate(groups):
        x0 = 80 + gi * gw; col = _col(g.get('color')); kg = ease((t - .2 - gi * .25) / .7)
        if kg > 0:
            d.rectangle([x0 + 20, 170, x0 + 20 + (gw - 40) * kg, 176], fill=col)
            put(fr, text_layer(CASE(g['name']), font('cinzel600', 40), col, TR(0.12)), x0 + gw / 2, 215, kg)
        ppl = g['people']; n = len(ppl); cols, rows = layout(n)
        pw = min(220, (gw - 40) / cols - 24, (H - 420) / maxrows / 1.2 - 100 / 1.2); phh = int(pw * 1.2); rh = phh + 120
        for j, pe in enumerate(ppl):
            r, c = divmod(j, cols); cx = x0 + gw / 2 + (c - (min(cols, n - r * cols) - 1) / 2) * (pw + 34)
            cy = 270 + r * rh + max(0, (H - 300 - maxrows * rh) / 2)
            k = ease((t - .6 - idx * step) / .6); idx += 1
            if k <= 0: continue
            ph = _photo(pe, int(pw), phh)
            if ph is None:
                ph = Image.new('RGBA', (int(pw), phh), (40, 40, 40, 255)); ImageDraw.Draw(ph).rectangle([0, 0, int(pw) - 1, phh - 1], outline=col + (200,), width=2)
            put(fr, ph, cx, cy + phh / 2 + int(16 * (1 - k)), k)
            dd = ImageDraw.Draw(fr); dd.rectangle([cx - pw / 2, cy + phh + 2, cx + pw / 2, cy + phh + 7], fill=col)
            fn = font('cinzel600', 28); nl = wrap(pe['name'], fn, pw + 22)[:3]
            for li, ln in enumerate(nl): put(fr, text_layer(ln, fit('cinzel600', 28, ln, pw + 26), CREAM), cx, cy + phh + 32 + li * 32, k)
            if pe.get('role'):
                for li, ln in enumerate(wrap(pe['role'], font('corm500i', 24), pw + 22)[:2]):
                    put(fr, text_layer(ln, font('corm500i', 24), DIM), cx, cy + phh + 36 + len(nl) * 32 + li * 28, k)
    return fr

def f_seats(spec, t, D):
    """Hemiciclo: los escaños se colorean por grupo, con la cifra que se cuenta y la línea de mayoría."""
    fr = bg(spec.get('seed', 19)); d = ImageDraw.Draw(fr); total = spec['total']; parties = spec['parties']
    if spec.get('title'): put(fr, text_layer(CASE(spec['title']), font('cinzel600', 54), GOLD, TR(0.12)), W / 2, 80, ease(t / .8))
    rows = max(6, int(math.sqrt(total / 3.2))); cx, cy = W / 2, H - 250; R0, R1 = 260, 640
    radii = [R0 + (R1 - R0) * r / (rows - 1) for r in range(rows)]; tot_len = sum(radii)
    per = [max(1, round(total * rr / tot_len)) for rr in radii]; per[-1] += total - sum(per)
    pts = []
    for rr, n in zip(radii, per):
        for j in range(n): a = math.pi * (1 - j / max(1, n - 1)); pts.append((a, cx + rr * math.cos(a), cy - rr * math.sin(a)))
    pts.sort(key=lambda p: -p[0])
    colors = []
    for pa in parties: colors += [_col(pa.get('color'))] * pa['seats']
    colors += [(70, 70, 70)] * (total - len(colors))
    p = ease((t - .5) / (D * .5)); shown = int(total * p); rad = max(4, int((R1 - R0) / (rows - 1) * 0.40))
    for i, (_, x, y) in enumerate(pts):
        c = colors[i] if i < shown else (55, 52, 48)
        d.ellipse([x - rad, y - rad, x + rad, y + rad], fill=c)
    if spec.get('majority'):
        k = ease((t - D * .55) / .6)
        if k > 0:
            d.line([(cx, cy - R1 - 20), (cx, cy - R0 + 20)], fill=CREAM + (int(255 * k),), width=3)
            put(fr, text_layer(f"MAYORÍA: {spec['majority']}", font('cinzel400', 30), CREAM, TR(0.14)), cx, cy - 110, k)
    x = 140
    for i, pa in enumerate(parties):
        k = ease((t - .8 - i * .35) / .6)
        if k <= 0: continue
        v = int(round(pa['seats'] * min(1, p * 1.05)))
        put(fr, text_layer(str(v), font('cinzel600', 96), _col(pa.get('color')), TR(0.04)), x, H - 170, k, anchor='lt')
        put(fr, text_layer(pa['name'], font('corm500i', 40), CREAM), x, H - 70, k, anchor='lt')
        x += 520
    return fr

def f_versus(spec, t, D):
    """Dos bandos o posiciones frente a frente (EJ18-D: paneles a pantalla completa con el color de cada lado,
    nombre grande, rasgos con marcador y, opcional, foto con licencia del líder o del bloque)."""
    fr = bg(spec.get('seed', 23)); k0 = ease((t - .1) / .7)
    for side, x0 in (('left', 0), ('right', W // 2)):
        col = _col(spec[side].get('color')); at = .2 if side == 'left' else .6; k = ease((t - at) / .7)
        pan = Image.new('RGBA', (W // 2, H), (0, 0, 0, 0)); pd = ImageDraw.Draw(pan)
        for yy in range(0, H, 4): pd.rectangle([0, yy, W // 2, yy + 4], fill=col + (int((30 + 40 * (yy / H)) * k),))
        fr.alpha_composite(pan, (x0, 0)); s_ = spec[side]; cx = x0 + W // 4
        ph = _photo(s_, 300, 360); y = 440
        if ph is not None: put(fr, ph, cx, 360, k); y = 620
        nm = CASE(s_['name']); put(fr, text_layer(nm, fit('cinzel600', 96, nm, W // 2 - 160, TR(0.06)), col, TR(0.06)), cx, y, k)
        d = ImageDraw.Draw(fr)
        if k > 0: d.rectangle([cx - 220 * k, y + 72, cx + 220 * k, y + 78], fill=col)
        yy = y + 150
        for i, l in enumerate(s_.get('lines', [])):
            kk = ease((t - at - .5 - i * .4) / .6)
            for j, ww in enumerate(wrap(l, font('corm500', 50), W // 2 - 240)):
                lay = text_layer(ww, font('corm500', 50), CREAM); put(fr, lay, cx, yy, kk)
                if j == 0 and kk > 0: d.ellipse([cx - lay.width / 2 - 34, yy - 7, cx - lay.width / 2 - 20, yy + 7], fill=col + (int(255 * kk),))
                yy += 64
            yy += 22
    # EJ20-C: la divisoria crece desde el centro hasta los bordes superior e inferior (antes se quedaba a 110 px del borde de abajo)
    d = ImageDraw.Draw(fr); d.line([(W / 2, H / 2 - (H / 2 + 2) * k0), (W / 2, H / 2 + (H / 2 + 2) * k0)], fill=GOLD, width=3)
    if spec.get('title'):
        tt = CASE(spec['title']); lay = text_layer(tt, fit('cinzel600', 60, tt, W - 200, TR(0.12)), GOLD, TR(0.12))
        bx = Image.new('RGBA', (lay.width + 80, lay.height + 36), BG0 + (235,)); put(fr, bx, W / 2, 110, ease(t / .8)); put(fr, lay, W / 2, 110, ease(t / .8))
    return fr

def f_recap(spec, t, D):
    """Recapitulación: puntos numerados que entran uno a uno (quién es quién y dónde estamos)."""
    fr = bg(spec.get('seed', 29)); items = spec['items']; n = len(items)
    put(fr, text_layer(CASE(spec.get('title', 'Hasta aquí')), font('cinzel600', 56), GOLD, TR(0.12)), W / 2, 150, ease(t / .8))
    put(fr, rule_layer(320), W / 2, 210, ease((t - .3) / .8))
    step = min(1.2, (D * .65) / max(1, n)); gap = min(150, 700 / n); y0 = 300
    for i, it in enumerate(items):
        a, b = (it if isinstance(it, (list, tuple)) else (it, None)); k = ease((t - .7 - i * step) / .6)
        y = y0 + i * gap
        put(fr, text_layer(f'{i + 1}', font('cinzel600', 70), GOLD), 360, y, k)
        put(fr, text_layer(a, fit('cinzel600', 48, a, W - 560), CREAM), 450, y - (14 if b else 0), k, anchor='lm')
        if b: put(fr, text_layer(b, fit('corm500i', 36, b, W - 560), DIM), 452, y + 34, k, anchor='lm')
    return fr

KIND.update(ficha=f_ficha_v3, cast=f_cast, seats=f_seats, versus=f_versus, recap=f_recap)

def gloss(term, meaning, out, color=None):
    """Chip de glosario arriba a la izquierda: sigla o término y su traducción a lenguaje de hoy."""
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); MAXW = 1000; f1 = fit('cinzel600', 44, CASE(term), MAXW, TR(0.08)); f2 = font('corm500i', 36)
    ml = wrap(meaning, f2, MAXW)[:2]; d0 = ImageDraw.Draw(im); w1 = d0.textlength(CASE(term), font=f1)
    w2 = max([d0.textlength(l, font=f2) for l in ml] or [0]); bw = int(max(w1, w2) + 90); bh = 150 + 46 * (len(ml) - 1)
    g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
    gd.rectangle([60, 60, 60 + bw, 60 + bh], fill=(0, 0, 0, 170)); im.alpha_composite(g.filter(ImageFilter.GaussianBlur(6)))
    d = ImageDraw.Draw(im); d.rectangle([60, 60, 68, 60 + bh], fill=tuple(color) if color else GOLD)
    im.alpha_composite(text_layer(CASE(term), f1, GOLD, TR(0.08)), (96, 74))
    for i, l in enumerate(ml): im.alpha_composite(text_layer(l, f2, CREAM), (98, 140 + i * 46))
    im.save(out)

def keyword(word, out):
    """Palabra clave a pantalla completa (capa transparente) para superponer sobre un plano."""
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(g); gd.rectangle([0, H / 2 - 160, W, H / 2 + 160], fill=(0, 0, 0, 120))
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(60)))
    L = text_layer(CASE(word), fit('cinzel600', 150, CASE(word), 1700, TR(0.18)), GOLD, TR(0.18)); im.alpha_composite(L, ((W - L.width) // 2, (H - L.height) // 2))
    im.save(out)

# --- Animación de tarjeta corregible (Ejecución 07) -------------------------------------------------------
# spec['anim']: 'estatica' = la tarjeta sale ya completa desde el primer fotograma (sin conteo ni fundidos);
#               'rapida'   = la misma animación al doble de velocidad. Sin 'anim' no cambia nada.
def _t_anim(spec, t, D):
    a = spec.get('anim')
    if a == 'estatica': return D * 10.0
    if a == 'rapida': return t * 2.0
    return t

def completo_a(spec, D, paso=0.2, w=240, h=135, tol_px=12):
    """Instante (s desde el inicio del plano) a partir del cual la tarjeta ya no cambia: busca hacia atrás el último
    fotograma que difiere del final. Genérico (sirve para cualquier tipo): renderiza fotogramas reales, no fórmulas."""
    fn = KIND[spec['type']]
    def g(t):
        im = fn(spec, _t_anim(spec, t, D), D).convert('L').resize((w, h), Image.BILINEAR)
        return np.asarray(im).astype(np.int16)
    fin = g(max(0.0, D - 1.0 / FPS)); t = D - 1.0 / FPS
    while t > 0:
        tt = max(0.0, t - paso)
        if (np.abs(g(tt) - fin) > 25).sum() > tol_px:
            # afina entre tt y t a 1 fotograma
            lo, hi = tt, t
            while hi - lo > 1.0 / FPS:
                m = (lo + hi) / 2
                if (np.abs(g(m) - fin) > 25).sum() > tol_px: lo = m
                else: hi = m
            return round(hi, 2)
        t = tt
    return 0.0

def lectura_min(spec):
    """Tiempo mínimo de lectura de la tarjeta YA COMPLETA (s). Mínimos de la casa (heurística declarada):
    contador / cifra 1,0 s (regla del creador, 5-12-2026); cronología 1,0 s + 0,4 s por hito; mapa 1,5 s + 0,25 s por punto;
    cita 0,35 s por palabra (mín. 2 s); lista 0,8 s por elemento; resto 1,0 s."""
    t = spec.get('type'); n = lambda k: len(spec.get(k, []) or [])
    if t == 'counter': return 1.0
    if t == 'timeline': return 1.0 + 0.4 * n('events')
    if t == 'map': return 1.5 + 0.25 * n('points')
    if t == 'quote': return max(2.0, 0.35 * len(str(spec.get('text', '')).split()))
    if t == 'list': return 0.8 * n('items')
    if t == 'cadena': return 2.0 + 0.5 * n('nodes')
    if t == 'barras': return 2.5
    if t == 'tres': return 1.5 + 1.2 * n('cols')
    if t == 'flow': return 2.5   # esquema: el estado final (corte) debe poder leerse
    if t == 'ficha':   # EJ20-C: la ficha no la lee la voz: 0,2 s por palabra de nombre y cargo (mín. 1 s), provisional
        return max(1.0, 0.2 * len((str(spec.get('name', '')) + ' ' + str(spec.get('role', ''))).split()))
    return 1.0

def render_card(spec, dur, out, fade_in=.25, fade_out=.0):
    N = max(1, round(dur * FPS)); fn = KIND[spec['type']]
    vf = []
    if fade_in: vf.append(f'fade=t=in:st=0:d={fade_in}')
    if fade_out: vf.append(f'fade=t=out:st={N / FPS - fade_out:.3f}:d={fade_out}')
    cmd = ['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
           *(['-vf', ','.join(vf)] if vf else []), '-frames:v', str(N), '-c:v', 'libx264', '-preset', 'medium', '-crf', '24', '-maxrate', '1.6M',
           '-bufsize', '3.2M', '-g', '50', '-pix_fmt', 'yuv420p', out + '.tmp.mp4']
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    last = None
    for i in range(N):
        t = i / FPS
        # fotogramas estáticos al final: reutiliza para ir más rápido
        frame = fn(spec, _t_anim(spec, t, dur), dur).convert('RGB').tobytes() if (t < dur * 0.8 + 2 or last is None) else last
        last = frame; p.stdin.write(frame)
    p.stdin.close(); p.wait()
    if p.returncode: raise RuntimeError('card render failed')
    os.rename(out + '.tmp.mp4', out)

def lower_third(a, b, out, color=None):
    """Rótulo inferior. `color`: color del bando o grupo (barra vertical), para reconocerlo en todo el episodio."""
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
    gd.rectangle([0, H - 260, 1100, H - 90], fill=(0, 0, 0, 150)); im.alpha_composite(g.filter(ImageFilter.GaussianBlur(40)))
    d = ImageDraw.Draw(im); d.line([(144, H - 205), (214, H - 205)], fill=GOLD, width=3)
    if color: d.rectangle([104, H - 212, 112, H - 100], fill=tuple(color))
    if THEME.get('brand_dot', True): d.ellipse([122, H - 211, 134, H - 199], fill=BRAND_DOT)  # firma DocuVox: el punto
    im.alpha_composite(text_layer(CASE(a), fit('cinzel600', 52, CASE(a), W - 300, TR(0.10)), GOLD, TR(0.10)), (142, H - 200))
    if b: im.alpha_composite(text_layer(b, fit('corm500i', 40, b, W - 300), CREAM), (144, H - 138))
    im.save(out)

def rec_tag(text, out):
    """Etiqueta fija de recreación (abajo a la derecha): la imagen no es archivo, es una escena reconstruida."""
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); lab = text_layer(text, font('corm500', 34), CREAM)
    bx = Image.new('RGBA', (lab.width + 44, lab.height + 24), (0, 0, 0, 170)); im.alpha_composite(bx, (W - 96 - bx.width, H - 96 - bx.height // 2))
    im.alpha_composite(lab, (W - 118 - lab.width, H - 96 - lab.height // 2 + 2)); im.save(out)

def end_screen(out, bg_path=None, kit=None):
    """Pantalla final DocuVox (fondo para los elementos de YouTube): imagen del propio episodio en B/N, marca y huecos."""
    kit = kit or os.path.join(os.path.dirname(HERE), 'assets', 'brand')
    fr = Image.new('RGB', (W, H), (16, 16, 16))
    if bg_path and os.path.exists(bg_path):
        from PIL import ImageOps, ImageEnhance
        b = ImageOps.fit(Image.open(bg_path).convert('L'), (W, H)).filter(ImageFilter.GaussianBlur(6))
        fr = ImageEnhance.Brightness(b.convert('RGB')).enhance(0.32)
    fr = fr.convert('RGBA'); d = ImageDraw.Draw(fr)
    yy, xx = np.mgrid[0:H, 0:W]; v = np.clip(1 - 0.6 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2), 0.3, 1)
    arr = np.asarray(fr).astype(np.float32); arr[..., :3] *= v[..., None]; fr = Image.fromarray(arr.clip(0, 255).astype('uint8'), 'RGBA'); d = ImageDraw.Draw(fr)
    logo = Image.open(f'{kit}/DocuVox_Logo_Horizontal_Amarillo-Blanco.png').convert('RGBA'); logo = logo.resize((300, int(300 * logo.height / logo.width)), Image.LANCZOS)
    fr.alpha_composite(logo, (96, 64))
    bf = lambda n, s: ImageFont.truetype(f'{kit}/{n}.ttf', s)
    d.line([(96 + 320, 72), (96 + 320, 64 + logo.height - 8)], fill=(139, 139, 133), width=2)
    d.text((96 + 340, 64 + logo.height / 2), 'DOCUMENTALES SONOROS', font=bf('BarlowCondensed-SemiBold', 26), fill=(244, 243, 238), anchor='lm')
    for x, lab in ((96, 'SIGUE ESCUCHANDO'), (1000, 'RECOMENDADO')):
        d.text((x, 262), lab, font=bf('BarlowCondensed-ExtraBold', 30), fill=BRAND_DOT, anchor='ls')
        d.rectangle([x, 280, x + 824, 280 + 463], outline=(139, 139, 133, 140), width=2)
    d.ellipse([760, 850, 900, 990], outline=(139, 139, 133, 160), width=2)
    d.text((930, 905), 'SUSCRÍBETE', font=bf('BarlowCondensed-Black', 54), fill=(244, 243, 238), anchor='lm')
    f2 = bf('BarlowCondensed-Black', 54); x = 930
    for w_, c_ in (('Y ', (244, 243, 238)), ('ESCUCHA', BRAND_DOT), (' MÁS.', (244, 243, 238))):
        d.text((x, 962), w_, font=f2, fill=c_, anchor='lm'); x += d.textlength(w_, font=f2)
    fr.convert('RGB').save(out, quality=95)

# ================= EJ18-D: apertura de capítulo sobre imagen =================
def f_capitulo(spec, t, D):
    """Transición gráfica de capítulo: imagen a sangre con acercamiento lento, viñeta, antetítulo pequeño,
    fecha o lugar en grande con apertura de tracking y una regla que se dibuja. No es tarjeta de marca:
    lleva el dato que sitúa al espectador (época, lugar o acontecimiento). `ai`/`image`/`commons` → `_path`."""
    fr = Image.new('RGBA', (W, H), (0, 0, 0, 255))
    if spec.get('_path'):
        src = _img(spec); k = t / max(D, .1); z = 1.0 + 0.06 * k
        im = src.resize((int(W * z), int(H * z)), Image.LANCZOS) if src.size != (W, H) or z != 1 else src
        ox, oy = (im.width - W) // 2, int((im.height - H) * (0.5 - 0.15 * k))
        im = im.crop((ox, max(0, oy), ox + W, max(0, oy) + H)).convert('RGBA')
        dim = ease(t / 1.2) * spec.get('dim', 0.55)
        fr.alpha_composite(im); fr.alpha_composite(Image.new('RGBA', (W, H), (0, 0, 0, int(255 * dim))))
        vg = Image.new('L', (W, H), 0); ImageDraw.Draw(vg).ellipse([-300, -200, W + 300, H + 200], fill=255)
        vg = vg.filter(ImageFilter.GaussianBlur(160)); black = Image.new('RGBA', (W, H), (0, 0, 0, 255))
        fr = Image.composite(fr, black, vg)
    y = spec.get('y', H * 0.58)
    if spec.get('kicker'):
        kk = CASE(spec['kicker']); put(fr, text_layer(kk, font('cinzel400', 34), GOLD, TR(0.35)), W / 2, y - 120, ease((t - .3) / .8))
    big = CASE(spec.get('title', '')); sp = TR(0.02 + 0.10 * ease((t - .4) / 2.2))
    put(fr, text_layer(big, fit('cinzel600', 118, big, W - 260, sp), CREAM, sp), W / 2, y, ease((t - .5) / 1.0))
    kr = ease((t - 1.0) / 1.2)
    if kr > 0:
        d = ImageDraw.Draw(fr); L = 520 * kr; d.line([(W / 2 - L, y + 92), (W / 2 + L, y + 92)], fill=GOLD + (220,), width=3)
    if spec.get('sub'): put(fr, text_layer(spec['sub'], fit('corm500i', 48, spec['sub'], W - 400), CREAM), W / 2, y + 160, ease((t - 1.4) / .9))
    return fr  # el fundido de salida lo hace el plano (unidad M), no la tarjeta: así la legibilidad se mide bien
KIND.update(capitulo=f_capitulo)


# ================= EJ18-D: presentación de personaje sobre contexto =================
def f_ficha_ctx(spec, t, D):
    """Ficha de personaje integrada en una imagen de contexto (lugar, acto, documento) en lugar del fondo oscuro.
    La imagen NO se presenta como retrato: lleva su propia etiqueta de procedencia (`ctx`, p. ej. «Recreación · Cortes, 1934»).
    Con retrato documentado (`_path` de `retrato`) se usa ese retrato en el panel."""
    if not spec.get('_path') and spec.get('image') and os.path.exists(str(spec['image'])): spec = dict(spec, _path=spec['image'])   # EJ20: revisión sin motor
    if not spec.get('_path'): return f_ficha(dict(spec, name=spec.get('title', '')), t, D)
    src = _img(spec); k = t / max(D, .1); z = 1.04 + 0.05 * k
    im = src.resize((int(W * z), int(H * z)), Image.LANCZOS)
    ox, oy = int((im.width - W) * (0.3 + 0.4 * k)), (im.height - H) // 2
    fr = im.crop((ox, oy, ox + W, oy + H)).convert('RGBA')
    g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
    for x in range(0, 1300, 6): gd.rectangle([x, 0, x + 6, H], fill=(6, 6, 8, int(235 * min(1, 1.35 * (1 - x / 1300)) ** 1.1)))
    fr.alpha_composite(g)
    col = _col(spec.get('color')); a = ease((t - .2) / .7); d = ImageDraw.Draw(fr)
    if a > 0: d.rectangle([140, H / 2 - 120, 148, H / 2 - 120 + 250 * a], fill=col)
    if THEME.get('brand_dot', True) and a > .5: d.ellipse([166, H / 2 - 122, 178, H / 2 - 110], fill=BRAND_DOT)
    nm = CASE(spec['name']); MAXW = 900
    put(fr, text_layer(nm, fit('cinzel600', 86, nm, MAXW, TR(0.06)), GOLD, TR(0.06)), 196, H / 2 - 92, ease((t - .3) / .8), anchor='lt')
    f_ = font('corm500i', 48); y = H / 2 + 10
    for ln in wrap(spec.get('role', ''), f_, MAXW)[:3]:
        put(fr, text_layer(ln, f_, CREAM), 198, y, ease((t - .7) / .8), anchor='lt'); y += 60
    if spec.get('group'): put(fr, text_layer(CASE(spec['group']), font('cinzel400', 32), col, TR(0.14)), 198, y + 14, ease((t - 1.0) / .8), anchor='lt')
    spec.setdefault('ctx', 'Imagen de contexto')  # EJ18-D: nunca sin etiqueta; no se confunde con un retrato
    if spec.get('ctx'):
        lab = text_layer(spec['ctx'], font('corm500', 30), CREAM); bx = Image.new('RGBA', (lab.width + 36, lab.height + 20), (0, 0, 0, 150))
        put(fr, bx, W - 60 - bx.width / 2, H - 60, ease((t - .5) / .8)); put(fr, lab, W - 78 - lab.width, H - 60, ease((t - .5) / .8), anchor='lm')
    return fr
KIND.update(ficha_ctx=f_ficha_ctx)


# ================= EJ20: plano histórico de ciudad =================
def f_plano(spec, t, D):
    """EJ20 · recorrido sobre un plano histórico real (imagen del repositorio o de Commons, recortada a 16:9).
    spec: image|commons (→ _path), title, source, points [{name, x, y, pulse?, color?}] en coordenadas 0-1 del encuadre,
    route [[x, y], ...] que se traza poco a poco; 'dashed_from': índice del tramo desde el que el trazado es incierto
    (línea discontinua = «según testimonios»), 'route_at': segundos a los que empieza. Cada punto aparece en 'at' (s) o en orden."""
    if not spec.get('_path') and spec.get('image') and os.path.exists(str(spec['image'])): spec = dict(spec, _path=spec['image'])   # EJ20: revisión sin motor
    if not spec.get('_path'): return f_ficha(dict(spec, name=spec.get('title', '')), t, D)
    base = ImageOps.fit(_img(spec), (W, H), Image.LANCZOS)
    z = 1 + 0.04 * min(1, t / max(D, 1))  # acercamiento lento
    if z > 1.001:
        w2, h2 = int(W / z), int(H / z); fx, fy = spec.get('focus', (0.5, 0.5))
        x0 = int(min(max(fx * W - w2 / 2, 0), W - w2)); y0 = int(min(max(fy * H - h2 / 2, 0), H - h2))
        base = base.crop((x0, y0, x0 + w2, y0 + h2)).resize((W, H), Image.LANCZOS)
    arr = np.asarray(base).astype(np.float32)
    g = arr.mean(axis=2, keepdims=True); arr = g * 0.55 + arr * 0.45; arr = arr * np.array([1.0, 0.93, 0.80]) * 0.78
    fr = Image.fromarray(np.clip(arr, 0, 255).astype('uint8')).convert('RGBA'); d = ImageDraw.Draw(fr)
    if spec.get('title'):
        band = Image.new('RGBA', (W, 170), (0, 0, 0, 0)); bd = ImageDraw.Draw(band)
        for yy in range(170): bd.line([(0, yy), (W, yy)], fill=(8, 8, 10, int(210 * (1 - yy / 170) ** 1.2)))
        fr.alpha_composite(band, (0, 0))
        put(fr, text_layer(CASE(spec['title']), font('cinzel600', 46), GOLD, TR(0.12)), W / 2, 72, ease(t / .8))
    P = lambda x, y: (x * W, y * H)
    route = [P(*q) for q in spec.get('route', [])]
    if len(route) > 1:
        k = ease((t - spec.get('route_at', 1.2)) / spec.get('route_dur', 3.0)); dash0 = spec.get('dashed_from', 10 ** 6)
        L = [math.dist(route[j], route[j + 1]) for j in range(len(route) - 1)]; goal = sum(L) * k; acc = 0
        for j, l in enumerate(L):
            if goal <= acc: break
            r = min(1, (goal - acc) / l); a_, b_ = route[j], route[j + 1]; e = (a_[0] + (b_[0] - a_[0]) * r, a_[1] + (b_[1] - a_[1]) * r)
            if j >= dash0:
                n = max(2, int(l * r / 18))
                for q in range(n):
                    if q % 2: continue
                    p0 = (a_[0] + (e[0] - a_[0]) * q / n, a_[1] + (e[1] - a_[1]) * q / n); p1 = (a_[0] + (e[0] - a_[0]) * (q + 1) / n, a_[1] + (e[1] - a_[1]) * (q + 1) / n)
                    d.line([p0, p1], fill=RED + (235,), width=7)
            else: d.line([a_, e], fill=RED + (235,), width=7)
            acc += l
    for i, p in enumerate(spec.get('points', [])):
        t0 = p.get('at', .5 + i * .45); k = ease((t - t0) / .6)
        if k <= 0: continue
        x, y = P(p['x'], p['y']); r = 11 * k; col = tuple(p.get('color', GOLD))
        d.ellipse([x - r, y - r, x + r, y + r], fill=col, outline=(20, 15, 10), width=3)
        if p.get('pulse', spec.get('pulse')):
            ph = ((t - t0) * .8) % 1; R_ = 14 + 60 * ph
            d.ellipse([x - R_, y - R_, x + R_, y + R_], outline=RED[:3] + (int(230 * (1 - ph)),), width=4)
        lab = text_layer(p['name'], font('corm600', 40), CREAM); sh = Image.new('RGBA', (lab.width + 24, lab.height + 12), (10, 8, 6, 170))
        dx = p.get('dx', 18); anc = 'rm' if dx < 0 else 'lm'
        put(fr, sh, x + dx + (-(sh.width / 2) if dx < 0 else sh.width / 2), y, k * .9); put(fr, lab, x + dx + (-12 if dx < 0 else 12), y, k, anchor=anc)
    if spec.get('source'): put(fr, text_layer(spec['source'], font('corm500i', 28), DIM), W - 40, H - 34, ease(t / 1.2), anchor='rm')
    return fr

KIND.update(plano=f_plano)

# ---- EJ23 (Bono): cadena de flechas, barras comparadas y tabla de tres columnas ----
GREY = (120, 112, 100)
def f_cadena(spec, t, D):
    """Esquema de flechas: nodos [{n, sub?}] y enlaces [{lab?, estilo: 'solido'|'punteado'}] entre cada par; pie opcional.
    Cada flecha aparece en orden; las punteadas van en gris (hipótesis, «no probado»)."""
    fr = bg(spec.get('seed', 61)); d = ImageDraw.Draw(fr); nodes = spec['nodes']; n = len(nodes); links = spec.get('links', [])
    cols = spec.get('cols', n); rows = (n + cols - 1) // cols
    bw = int(min(300, (W - 160 - (cols - 1) * 150) / cols)); bh = 170; gap = (W - 160 - cols * bw) / max(1, cols - 1) if cols > 1 else 0
    ys0 = 330 if rows == 1 else 380; pos = []
    for i in range(n):
        r, c = divmod(i, cols); pos.append((80 + bw / 2 + c * (bw + gap), ys0 + r * 300))
    step = (D * .6) / max(1, n)
    for i, (nm) in enumerate(nodes):
        a = ease((t - .15 - i * step) / .5); x, y = pos[i]; nd = nm if isinstance(nm, dict) else dict(n=nm)
        col = GOLD if not nd.get('gris') else GREY
        d.rounded_rectangle([x - bw / 2, y - bh / 2, x + bw / 2, y + bh / 2], radius=16, outline=tuple(col) + (int(255 * a),), width=4, fill=(20, 16, 12, int(200 * a)))
        lines = wrap(CASE(nd['n']), fit('cinzel600', 34, CASE(nd['n']), bw - 24), bw - 24) if False else wrap(CASE(nd['n']), font('cinzel600', 30), bw - 28)
        yy = y - (len(lines) - 1) * 20 - (14 if nd.get('sub') else 0)
        for ln in lines[:3]:
            put(fr, text_layer(ln, font('cinzel600', 30), CREAM if a > .3 else DIM, TR(0.04)), x, yy, a); yy += 40
        if nd.get('sub'): put(fr, text_layer(nd['sub'], font('corm500i', 30), col), x, y + bh / 2 - 28, a)
    for i, lk in enumerate(links):
        if i + 1 >= n: break
        k = ease((t - .3 - i * step - .25) / .6)
        if k <= 0: continue
        (x0, y0), (x1, y1) = pos[i], pos[i + 1]; grey = lk.get('estilo') == 'punteado'; col = GREY if grey else GOLD
        if y0 == y1: a0 = (x0 + bw / 2 + 10, y0); a1 = (x1 - bw / 2 - 10, y1)
        else: a0 = (x0, y0 + bh / 2 + 10); a1 = (x1, y1 - bh / 2 - 10)
        xe, ye = a0[0] + (a1[0] - a0[0]) * k, a0[1] + (a1[1] - a0[1]) * k
        if grey:
            steps = 14
            for j in range(steps):
                if j % 2 == 0:
                    u0, u1 = j / steps, (j + 1) / steps
                    if u0 < k: d.line([(a0[0] + (a1[0] - a0[0]) * u0, a0[1] + (a1[1] - a0[1]) * u0), (a0[0] + (a1[0] - a0[0]) * min(u1, k), a0[1] + (a1[1] - a0[1]) * min(u1, k))], fill=col, width=6)
        else: d.line([a0, (xe, ye)], fill=col, width=7)
        if k > .95 and y0 == y1:
            d.polygon([(a1[0], a1[1]), (a1[0] - 28, a1[1] - 17), (a1[0] - 28, a1[1] + 17)], fill=col)
        elif k > .95:
            d.polygon([(a1[0], a1[1]), (a1[0] - 17, a1[1] - 28), (a1[0] + 17, a1[1] - 28)], fill=col)
        if lk.get('lab'): put(fr, text_layer(lk['lab'], font('corm500i', 30), CREAM if not grey else DIM), (a0[0] + a1[0]) / 2, min(a0[1], a1[1]) - bh / 2 - 34, min(1, k))
    if spec.get('title'): put(fr, text_layer(CASE(spec['title']), font('cinzel600', 44), GOLD, TR(0.12)), W / 2, 150, ease(t / .8))
    if spec.get('pie'):
        for j, ln in enumerate(wrap(spec['pie'], font('corm500i', 38), W - 300)):
            put(fr, text_layer(ln, font('corm500i', 38), CREAM), W / 2, H - 150 + j * 48, ease((t - D * .55) / .6))
    return fr

def f_barras(spec, t, D):
    """Dos o más barras comparadas: bars [{lab, v, txt}]; la última crece al final. Fuente al pie."""
    fr = bg(spec.get('seed', 71)); d = ImageDraw.Draw(fr); bars = spec['bars']; m = max(b['v'] for b in bars); n = len(bars)
    base = H - 260; top = 330; bw = 300; gap = 160; x0 = W / 2 - (n * bw + (n - 1) * gap) / 2
    for i, b in enumerate(bars):
        k = ease((t - .3 - i * .7) / .9); hh = (base - top) * b['v'] / m * k; x = x0 + i * (bw + gap); col = GOLD if i == n - 1 else GREY
        d.rectangle([x, base - hh, x + bw, base], fill=col)
        put(fr, text_layer(b['lab'], font('cinzel600', 44), CREAM), x + bw / 2, base + 50, k)
        put(fr, text_layer(b.get('txt', ''), font('cinzel600', 56), CREAM), x + bw / 2, base - hh - 44, k)
    d.line([(x0 - 40, base), (x0 + n * bw + (n - 1) * gap + 40, base)], fill=DIM, width=3)
    if spec.get('title'): put(fr, text_layer(CASE(spec['title']), font('cinzel600', 44), GOLD, TR(0.1)), W / 2, 130, ease(t / .8))
    if spec.get('source'): put(fr, text_layer(spec['source'], font('corm500i', 34), DIM), W / 2, H - 90, ease((t - 1) / .6))
    return fr

def f_tres(spec, t, D):
    """Tres columnas (p. ej. DOCUMENTADO / NEGADO / SIN PROBAR): cols [{h, color, items[]}]."""
    fr = bg(spec.get('seed', 83)); d = ImageDraw.Draw(fr); cols = spec['cols']; n = len(cols); cw = (W - 160 - (n - 1) * 40) / n
    for i, c in enumerate(cols):
        k = ease((t - .2 - i * .6) / .7); x = 80 + i * (cw + 40); col = _col(c.get('color'))
        d.rounded_rectangle([x, 190, x + cw, H - 80], radius=14, outline=col + (int(255 * k),), width=4, fill=(18, 14, 10, int(180 * k)))
        put(fr, text_layer(CASE(c['h']), font('cinzel600', 46), col, TR(0.08)), x + cw / 2, 250, k)
        d.rectangle([x + 40, 292, x + cw - 40, 297], fill=col + (int(255 * k),))
        yy = 350
        for j, it in enumerate(c['items']):
            kk = ease((t - .5 - i * .6 - j * .3) / .6)
            for q, ln in enumerate(wrap(it, font('corm500', 33), cw - 90)):
                lay = text_layer(ln, font('corm500', 33), CREAM)
                put(fr, lay, x + 60 + lay.width / 2, yy, kk, 'mm')
                if q == 0 and kk > 0: d.ellipse([x + 30, yy - 6, x + 42, yy + 6], fill=col + (int(255 * kk),))
                yy += 42
            yy += 18
    if spec.get('title'): put(fr, text_layer(CASE(spec['title']), font('cinzel600', 44), GOLD, TR(0.1)), W / 2, 110, ease(t / .8))
    return fr
KIND.update(cadena=f_cadena, barras=f_barras, tres=f_tres)
