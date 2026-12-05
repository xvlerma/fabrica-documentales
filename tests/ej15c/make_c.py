#!/usr/bin/env python3
"""Ej15 · prueba visual 2:35–3:15 (155–195 s del tramo). Renderiza SOLO esos 40 s.
 B = recorte de B_tramo.mp4.  C = B con tres tramos sustituidos (entrada de letras de A, avales, cronología Fadesa–Lehman); el audio de C es la pista de B copiada sin recodificar.
   python3 tests/ej15c/make_c.py B_tramo.mp4 salida_dir"""
import sys, os, subprocess, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'fabrica'))
import cards as C
from PIL import ImageDraw
BT, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True); T0, DUR = 155.0, 40.0
def sh(c): subprocess.run(c, check=True)

def f_espana(spec, t, D):
    """Encabezado pequeño + cifra grande (tipografía de B). h_in/w_in/s_in: instantes de entrada (A: título 157,85, cifra 158,8 → en el tramo). Tiempos de B_tramo/A: los del EDL +0,18 s."""
    fr = C.bg(97); h_in, w_in, s_in = spec['h_in'], spec['w_in'], spec['s_in']
    put, tl, fit, font = C.put, C.text_layer, C.fit, C.font
    put(fr, tl(C.CASE(spec['head']), fit('cinzel600', 64, C.CASE(spec['head']), C.W - 300, C.TR(0.1)), C.GOLD, C.TR(0.1)), C.W / 2, 230, C.ease((t - h_in) / .6))
    w = C.CASE(spec['word']); k = C.ease((t - w_in) / .45)
    put(fr, tl(w, fit('cinzel600', 190, w, C.W - 200, C.TR(0.04)), C.GOLD, C.TR(0.04)), C.W / 2, C.H / 2 - 10, k, dy=int(30 * (1 - k)))
    put(fr, C.rule_layer(360), C.W / 2, C.H / 2 + 120, C.ease((t - w_in - .3) / .6))
    put(fr, tl(spec['sub'], font('corm500i', 56), C.CREAM), C.W / 2, C.H / 2 + 195, C.ease((t - s_in) / .7))
    return fr

def f_cron(spec, t, D):
    """Cronología de dos hechos, de un vistazo: punto, fecha, nombre, país; entre ambos «dos meses»."""
    fr = C.bg(61); d = ImageDraw.Draw(fr); put, tl, fit, font = C.put, C.text_layer, C.fit, C.font
    y = C.H / 2 - 40; xs = (520, 1400)
    k_line = C.ease((t - .9) / .8); x1 = xs[0] + (xs[1] - xs[0]) * k_line
    if k_line > .01: d.line([(xs[0], y), (x1, y)], fill=C.DIM + (255,), width=5)
    for i, (x, ev) in enumerate(zip(xs, spec['ev'])):
        a = C.ease((t - .15 - i * 1.6) / .6); col = C.GOLD if i == 0 else C.RED
        r = int(10 + 8 * a)
        if a > .02: d.ellipse([x - r, y - r, x + r, y + r], fill=tuple(int(c * a + 22 * (1 - a)) for c in col))
        put(fr, tl(C.CASE(ev['fecha']), fit('cinzel600', 84, C.CASE(ev['fecha']), 760, C.TR(0.05)), C.GOLD, C.TR(0.05)), x, y - 120, a)
        put(fr, tl(C.CASE(ev['nombre']), fit('cinzel600', 58, C.CASE(ev['nombre']), 760, C.TR(0.05)), C.CREAM, C.TR(0.05)), x, y + 100, a)
        put(fr, tl(ev['sub'], font('corm500i', 52), C.CREAM), x, y + 175, a)
    put(fr, tl(spec['entre'], font('corm500i', 64), C.GOLD), (xs[0] + xs[1]) / 2, y - 62, C.ease((t - 2.4) / .7))
    return fr
C.KIND.update(espana=f_espana, cron=f_cron)

# 1) B recortado (audio copiado de B tal cual)
Bc = f'{OUT}/B_155-195.mp4'
sh(['ffmpeg', '-loglevel', 'error', '-y', '-ss', str(T0), '-i', BT, '-t', str(DUR), '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', '-r', '25', '-c:a', 'copy', Bc])
sh(['ffmpeg', '-loglevel', 'error', '-y', '-i', Bc, '-vn', '-c:a', 'copy', f'{OUT}/audio_B.m4a'])

# 2) tarjetas nuevas (tiempos relativos al recorte: t = tramo − 155)
S = [  # (inicio, fin, spec, fade_in)
 (157.90, 165.92, dict(type='espana', head='España · octubre de 2008', word='50.000 M€', sub='fondo para comprar activos a los bancos', h_in=0.0, w_in=0.95, s_in=2.5), 0.0),
 (165.92, 172.06, dict(type='espana', head='España · octubre de 2008', word='100.000 M€', sub='avales del Estado a la banca', h_in=-1.0, w_in=0.1, s_in=0.6), 0.0),
 (178.12, 185.24, dict(type='cron', ev=[dict(fecha='14 jul 2008', nombre='Martinsa-Fadesa', sub='concurso de acreedores · España'),
                                         dict(fecha='15 sep 2008', nombre='Lehman Brothers', sub='quiebra · Estados Unidos')], entre='dos meses'), 0.25)]
parts = []; cur = 0.0
FR = lambda x: int(round(x * 25))   # límites por fotograma: C tiene exactamente 1000 fotogramas, como B
def cut(a, b, name):
    p = f'{OUT}/_{name}.mp4'; sh(['ffmpeg', '-loglevel', 'error', '-y', '-i', Bc, '-ss', f'{FR(a) / 25:.3f}', '-frames:v', str(FR(b) - FR(a)), '-an', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', '-r', '25', p]); return p
for n, (a, b, spec, fi) in enumerate(S):
    a0, b0 = a - T0, b - T0
    if FR(a0) > FR(cur): parts.append(cut(cur, a0, f'b{n}'))
    p = f'{OUT}/_c{n}.mp4'; C.render_card(spec, (FR(b0) - FR(a0)) / 25, p, fade_in=fi, fade_out=0)
    if os.path.exists(p + '.tmp.mp4'): os.replace(p + '.tmp.mp4', p)
    parts.append(p); cur = b0
parts.append(cut(cur, DUR, 'bfin'))
open(f'{OUT}/_lista.txt', 'w').write(''.join(f"file '{p}'\n" for p in parts))
sh(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{OUT}/_lista.txt', '-i', f'{OUT}/audio_B.m4a', '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', '-r', '25', '-c:a', 'copy', f'{OUT}/C_155-195.mp4'])
print('listo')
