# -*- coding: utf-8 -*-
"""Rótulo animado «SUSCRÍBETE» de DocuVox (6 s, 1920x1080, 25 fps). Dibujo exacto por código (sin IA de vídeo, sin coste).
Uso: python3 fabrica/cta_rotulo.py <salida_dir>  -> frames RGBA (rotulo_%03d.png) y rotulo_croma.mp4 (fondo #00FF00)."""
import os, sys, math, subprocess
from PIL import Image, ImageDraw, ImageFont
W, H, FPS, DUR = 1920, 1080, 25, 6.0   # DUR se sobrescribe desde la línea de órdenes
HERE = os.path.dirname(os.path.abspath(__file__)); FONT = os.path.join(HERE, '..', 'assets', 'brand', 'BarlowCondensed-SemiBold.ttf')
AM = (245, 200, 0, 255); BL = (255, 255, 255, 255)
CENTRO = os.environ.get('CTA_LAYOUT', 'centro') == 'centro'
BW, BH = (int(W * 0.30), 96) if CENTRO else (int(W * 0.22), 104)
X0, Y0 = ((W - BW) // 2, H - 150 - BH) if CENTRO else (96, H - 96 - BH)   # centro inferior o esquina
S = 3  # supermuestreo del rótulo (se dibuja a 3x y se reduce: bordes limpios)
def ease(x): x = max(0, min(1, x)); return x * x * (3 - 2 * x)
def campana(sz, ang, punto):
    im = Image.new('RGBA', (sz * 2, sz * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = sz
    d.pieslice([c - sz * .42, c - sz * .62, c + sz * .42, c + sz * .22], 180, 360, fill=AM)            # cúpula
    d.polygon([(c - sz * .42, c - sz * .20), (c + sz * .42, c - sz * .20), (c + sz * .56, c + sz * .24), (c - sz * .56, c + sz * .24)], fill=AM)
    d.rounded_rectangle([c - sz * .62, c + sz * .20, c + sz * .62, c + sz * .32], radius=sz * .06, fill=AM)  # borde
    d.ellipse([c - sz * .10, c + sz * .34, c + sz * .10, c + sz * .54], fill=AM)                       # badajo
    d.ellipse([c - sz * .06, c - sz * .72, c + sz * .06, c - sz * .60], fill=AM)                       # asa
    im = im.rotate(ang, center=(c, c - sz * .66), resample=Image.BICUBIC)
    if punto > 0:                                                                                       # punto «encendido»
        d = ImageDraw.Draw(im); a = int(255 * punto); r = sz * .17; px, py = c + sz * .52, c - sz * .50
        d.ellipse([px - r, py - r, px + r, py + r], fill=(255, 70, 50, a), outline=(16, 16, 16, a), width=int(sz * .05))
    return im
def fotograma(t):
    k_in = ease(t / .6); k_out = 1 - ease((t - (DUR - .8)) / .8); op = min(k_in, k_out)
    dx = -int(60 * (1 - k_in)) * S                                       # desliza desde la izquierda
    L = Image.new('RGBA', (BW * S, BH * S), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    if CENTRO:
        d.rounded_rectangle([0, 0, BW * S - 1, BH * S - 1], radius=6 * S, fill=(8, 8, 8, 150))
        d.rectangle([0, 0, BW * S - 1, 3 * S], fill=AM); d.rectangle([0, BH * S - 1 - 3 * S, BW * S - 1, BH * S - 1], fill=AM)   # filetes amarillos arriba y abajo
        f = ImageFont.truetype(FONT, 54 * S); txt = 'SUSCRÍBETE'; tw = d.textlength(txt, font=f)
        d.text((BW * S / 2 - 28 * S, BH * S / 2 + 3 * S), txt, font=f, fill=BL, anchor='mm')
    else:
        d.rounded_rectangle([0, 0, BW * S - 1, BH * S - 1], radius=14 * S, fill=(8, 8, 8, 175))
        d.rounded_rectangle([0, 0, 9 * S, BH * S - 1], radius=4 * S, fill=AM)                                  # línea amarilla izquierda
        f = ImageFont.truetype(FONT, 56 * S); txt = 'SUSCRÍBETE'; tw = d.textlength(txt, font=f)
        d.text((40 * S, BH * S / 2 + 3 * S), txt, font=f, fill=BL, anchor='lm', spacing=0)
    ang = 0.0; punto = 0.0
    if .6 <= t <= 1.2:                                                    # un solo vaivén suave
        u = (t - .6) / .6; ang = 22 * math.sin(u * math.pi * 2) * (1 - u); punto = ease((t - .75) / .2)
    elif t > 1.2: punto = 1.0
    b = campana(int(38 * S), ang, punto); L.alpha_composite(b, (BW * S - 66 * S - b.width // 2 + 0, BH * S // 2 - b.height // 2 + 4 * S))
    L = L.resize((BW, BH), Image.LANCZOS)
    a = L.getchannel('A').point(lambda v: int(v * op)); L.putalpha(a)
    fr = Image.new('RGBA', (W, H), (0, 0, 0, 0)); fr.alpha_composite(L, (X0 + dx // S, Y0)); return fr
def mov(dest, dur):
    """Capa con alfa (qtrle/argb) para fabrica/recordatorio.py: el fondo es la propia imagen del documental (transparencia)."""
    global DUR; DUR = float(dur); import tempfile, shutil
    tmp = tempfile.mkdtemp()
    try:
        for n in range(int(DUR * FPS)): fotograma(n / FPS).save(f'{tmp}/r_{n:03d}.png')
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-framerate', str(FPS), '-i', f'{tmp}/r_%03d.png', '-c:v', 'qtrle', '-pix_fmt', 'argb', dest], check=True)
    finally: shutil.rmtree(tmp, ignore_errors=True)
def main(out):
    os.makedirs(out, exist_ok=True); N = int(DUR * FPS)
    for n in range(N): fotograma(n / FPS).save(f'{out}/rotulo_{n:03d}.png')
    # versión sobre croma (#00FF00), tal como se pidió
    cmd = ['ffmpeg', '-y', '-v', 'error', '-framerate', str(FPS), '-i', f'{out}/rotulo_%03d.png', '-f', 'lavfi', '-i', f'color=c=0x00FF00:s={W}x{H}:r={FPS}:d={DUR}',
           '-filter_complex', '[1:v][0:v]overlay=0:0:shortest=1,format=yuv420p', '-c:v', 'libx264', '-crf', '14', f'{out}/rotulo_croma.mp4']
    subprocess.run(cmd, check=True)
if __name__ == '__main__':
    if sys.argv[1].endswith('.mov'): mov(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else DUR)
    else: main(sys.argv[1])
