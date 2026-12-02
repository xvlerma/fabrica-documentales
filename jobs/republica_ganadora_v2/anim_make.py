# -*- coding: utf-8 -*-
"""Animaciones propias (código propio, sin licencias de terceros): apertura, título y cierre. 1280x720 @24."""
import json, math, subprocess, sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, FPS = 1280, 720, 24
ROOT = '/home/claude/fabrica-documentales'
FONT = ROOT + '/assets/brand/BarlowCondensed-ExtraBold.ttf'
rng = np.random.default_rng(7)

def writer(path):
    return subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                             '-an', '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', path], stdin=subprocess.PIPE)

def vignette(strength=0.75):
    y, x = np.mgrid[0:H, 0:W]; r = np.sqrt(((x - W / 2) / (W / 2)) ** 2 + ((y - H / 2) / (H / 2)) ** 2)
    return np.clip(1 - strength * r ** 2.2, 0.08, 1)[..., None]
VIG = vignette()

def grain(a, amt=9):
    return np.clip(a + rng.normal(0, amt, a.shape[:2])[..., None], 0, 255)

class Dust:
    def __init__(s, n=140, up=False):
        s.p = rng.random((n, 2)) * [W, H]; s.v = rng.normal(0, 6, (n, 2)); s.v[:, 1] += (-22 if up else 5); s.r = rng.random(n) * 1.8 + 0.6; s.a = rng.random(n) * 0.6 + 0.25; s.up = up
    def step(s, dt):
        s.p += s.v * dt; s.p[:, 0] += np.sin(s.p[:, 1] / 60.0) * 0.4
        s.p[:, 0] %= W; s.p[:, 1] %= H
    def draw(s, col=(255, 214, 150)):
        L = Image.new('RGB', (W, H), (0, 0, 0)); d = ImageDraw.Draw(L)
        for (x, y), r, a in zip(s.p, s.r, s.a): d.ellipse([x - r, y - r, x + r, y + r], fill=tuple(int(c * a) for c in col))
        return np.asarray(L.filter(ImageFilter.GaussianBlur(0.8)), dtype=np.float32)

def ease(t): return t * t * (3 - 2 * t)

# ---------------- u1_0: mapa de España en sepia sobre mesa oscura, una luz de ámbar, polvo ----------------
def apertura(path, secs=6.5):
    geo = json.load(open('/tmp/ne/ne_50m_admin_0_countries.geojson'))
    lon0, lon1, lat0, lat1 = -11.5, 4.6, 35.4, 44.4; k = math.cos(math.radians(40))
    S = 2  # supersampling del mapa
    Wm, Hm = int(W * 1.35), int(H * 1.35)
    def P(lon, lat):
        sx = Wm / ((lon1 - lon0) * k); sy = Hm / (lat1 - lat0); s = min(sx, sy) * 0.66
        return ((lon - (lon0 + lon1) / 2) * k * s + Wm / 2, ((lat0 + lat1) / 2 - lat) * s + Hm / 2)
    m = Image.new('RGB', (Wm, Hm), (38, 28, 20)); d = ImageDraw.Draw(m)
    for f in geo['features']:
        iso = f['properties'].get('ADM0_A3') or f['properties'].get('ISO_A3')
        g = f['geometry']; polys = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
        main = iso == 'ESP'
        for poly in polys:
            pts = [P(x, y) for x, y in poly[0]]
            if len(pts) > 2: d.polygon(pts, fill=(190, 150, 96) if main else (96, 74, 50), outline=(235, 205, 150) if main else (120, 94, 64), width=3 if main else 1)
    for i in range(5):  # pliegues de papel
        y = 80 + i * Hm / 5; d.line([(0, y), (Wm, y + rng.integers(-6, 6))], fill=(60, 44, 30), width=1)
    m = m.filter(ImageFilter.GaussianBlur(0.6)); marr = np.asarray(m, dtype=np.float32)
    dust = Dust(); out = writer(path); n = int(secs * FPS)
    yy, xx = np.mgrid[0:H, 0:W]
    for i in range(n):
        t = i / (n - 1); z = 1 + 0.10 * ease(t)
        cw, ch = W / z, H / z; x0 = (Wm - cw) / 2 + 20 * t; y0 = (Hm - ch) / 2
        fr = np.asarray(m.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W, H), Image.BILINEAR), dtype=np.float32)
        # luz ámbar: foco que deriva despacio
        lx = W * (0.38 + 0.14 * math.sin(t * 2.2)); ly = H * 0.42
        r = np.sqrt(((xx - lx) / (W * 0.42)) ** 2 + ((yy - ly) / (H * 0.55)) ** 2)
        light = np.clip(1.15 - r, 0, 1)[..., None] ** 1.3
        flick = 1 + 0.04 * math.sin(i * 1.9) + 0.03 * rng.standard_normal()
        fr = fr * (0.42 + 0.9 * light * flick) * np.array([1.0, 0.9, 0.7]) * VIG
        dust.step(1 / FPS); fr = fr + dust.draw() * (0.5 + 0.6 * light)
        fade = min(1, t * 6) * min(1, (1 - t) * 8)
        fr = grain(fr * fade); out.stdin.write(np.clip(fr, 0, 255).astype(np.uint8).tobytes())
    out.stdin.close(); out.wait()

# ---------------- u5_0: título entre ceniza y luz de ámbar ----------------
def wrap(txt, font, maxw):
    words = txt.split(); lines = []; cur = ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if font.getlength(t) <= maxw: cur = t
        else: lines.append(cur); cur = w
    lines.append(cur); return lines

def titulo(path, secs=6.5, txt='¿Y SI LA REPÚBLICA HUBIERA GANADO LA GUERRA CIVIL?'):
    font = ImageFont.truetype(FONT, 112); lines = wrap(txt, font, W * 0.80)
    L = Image.new('L', (W, H), 0); d = ImageDraw.Draw(L); lh = 118; y = H / 2 - lh * len(lines) / 2
    for ln in lines:
        d.text((W / 2, y), ln, font=font, fill=255, anchor='mt'); y += lh
    mask = np.asarray(L, dtype=np.float32) / 255
    glow = np.asarray(L.filter(ImageFilter.GaussianBlur(14)), dtype=np.float32) / 255
    ash = Dust(220, up=True); out = writer(path); n = int(secs * FPS); yy, xx = np.mgrid[0:H, 0:W]
    for i in range(n):
        t = i / (n - 1); reveal = ease(min(1, max(0, (t - 0.12) / 0.5)))
        base = np.zeros((H, W, 3), np.float32) + np.array([14, 11, 9])
        r = np.sqrt(((xx - W / 2) / (W * 0.6)) ** 2 + ((yy - H * 0.6) / (H * 0.7)) ** 2)
        base += (np.clip(1 - r, 0, 1)[..., None] ** 2) * np.array([70, 38, 12]) * (1 + 0.05 * math.sin(i * 1.3))
        # texto: aparece con un barrido horizontal suave y ligero zoom
        sweep = np.clip((xx / W - (1 - reveal * 1.4) + 0.4) / 0.4, 0, 1)
        txtlayer = mask * sweep
        z = 1.0 + 0.03 * t
        fr = base + glow[..., None] * np.array([120, 70, 20]) * reveal * 0.6 + txtlayer[..., None] * np.array([248, 234, 205]) * (0.92 + 0.08 * math.sin(i * 2.1))
        ash.step(1 / FPS); fr = fr * VIG + ash.draw((255, 190, 120)) * 0.8
        fade = min(1, t * 8) * min(1, (1 - t) * 8)
        fr = grain(fr * fade, 7)
        im = Image.fromarray(np.clip(fr, 0, 255).astype(np.uint8))
        if z > 1.001:
            cw, ch = W / z, H / z; im = im.crop((int((W - cw) / 2), int((H - ch) / 2), int((W + cw) / 2), int((H + ch) / 2))).resize((W, H), Image.BILINEAR)
        out.stdin.write(im.tobytes())
    out.stdin.close(); out.wait()

# ---------------- u63_1: cierre sobrio ----------------
def cierre(path, secs=6.0):
    logo = Image.open(ROOT + '/assets/brand/DocuVox_Logo_Horizontal_Amarillo-Blanco.png').convert('RGBA')
    lw = 640; logo = logo.resize((lw, int(logo.height * lw / logo.width)), Image.LANCZOS)
    font = ImageFont.truetype(FONT, 54); sub = 'SUSCRÍBETE PARA MÁS DOCUMENTALES'
    out = writer(path); n = int(secs * FPS); dust = Dust(90)
    for i in range(n):
        t = i / (n - 1); a = ease(min(1, t / 0.3)) * min(1, (1 - t) / 0.12)
        base = Image.new('RGB', (W, H), (12, 12, 12)); arr = np.asarray(base, dtype=np.float32) * VIG
        arr += dust.draw((200, 200, 200)) * 0.35; dust.step(1 / FPS)
        im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert('RGBA')
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); lay.paste(logo, ((W - logo.width) // 2, 230), logo)
        d = ImageDraw.Draw(lay); d.text((W / 2, 230 + logo.height + 50), sub, font=font, fill=(242, 255, 0, 255), anchor='mt')
        al = np.asarray(lay.split()[3], dtype=np.float32) * a; lay.putalpha(Image.fromarray(al.astype(np.uint8)))
        im.alpha_composite(lay); fr = grain(np.asarray(im.convert('RGB'), dtype=np.float32), 4)
        out.stdin.write(np.clip(fr, 0, 255).astype(np.uint8).tobytes())
    out.stdin.close(); out.wait()

if __name__ == '__main__':
    d = os.path.dirname(os.path.abspath(__file__)) + '/anim/'
    which = sys.argv[1:] or ['u1_0', 'u5_0', 'u63_1']
    if 'u1_0' in which: apertura(d + 'u1_0.mp4')
    if 'u5_0' in which: titulo(d + 'u5_0.mp4')
    if 'u63_1' in which: cierre(d + 'u63_1.mp4')
    print('ok', which)
