#!/usr/bin/env python3
"""Mide el desfase de locución entre dos vídeos (A referencia, B candidato) por correlación de la envolvente (10 ms) en ventanas.
    python3 fabrica/medir_desfase.py A.mp4 B.mp4 [t1 t2 ...]   → «t  correlación  A−B (s)»   (+ = la locución de A llega más tarde)
Mide la locución, no la imagen. Receta del ajuste final de B de Ej15: docs/archivo/pilotos_ej15/RECETA_AJUSTE_B_EJ15.md"""
import subprocess, sys, wave, tempfile, os, numpy as np
def env(p):
    w = tempfile.mktemp(suffix='.wav'); subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', p, '-ac', '1', '-ar', '8000', w], check=True)
    f = wave.open(w); x = np.frombuffer(f.readframes(f.getnframes()), dtype=np.int16).astype(float); os.remove(w)
    n = len(x) // 80; return np.sqrt((x[:n * 80].reshape(n, 80) ** 2).mean(1))
def corr(a, b, tb, win=8, maxlag=3):
    sb = b[int(tb * 100):int((tb + win) * 100)]; sb = sb - sb.mean(); best = None
    for lag in range(-maxlag * 100, maxlag * 100):
        i = int(tb * 100) + lag
        if i < 0 or i + len(sb) > len(a): continue
        sa = a[i:i + len(sb)]; sa = sa - sa.mean(); c = (sa * sb).sum() / np.sqrt((sa ** 2).sum() * (sb ** 2).sum() + 1e-9)
        if best is None or c > best[0]: best = (round(float(c), 3), lag / 100)
    return best
if __name__ == '__main__':
    a, b = env(sys.argv[1]), env(sys.argv[2]); ts = [float(x) for x in sys.argv[3:]] or [0, 60, 100, 176, 250, len(b) / 100 - 25]
    print(f'duración A {len(a)/100:.2f} s · B {len(b)/100:.2f} s')
    for t in ts: print(f'{t:7.1f}  {corr(a, b, t)}')
