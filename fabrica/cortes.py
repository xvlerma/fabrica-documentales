#!/usr/bin/env python3
"""EJ19 · Partir una locución ya generada por párrafos, sin regenerarla.

Para reeditar un documental (o diseñar pausas entre párrafos) sin gastar voz: busca, para cada frontera de párrafo, el
silencio real de la grabación más próximo a la posición que le corresponde por número de caracteres, y devuelve los
tramos `[inicio, duración]` para `"clip"` en job.json. Si una frontera no tiene un silencio claro cerca (≥0,28 s a menos
de 2 s de lo esperado), no se corta ahí y los dos párrafos quedan juntos: nunca se parte una palabra.

    python3 fabrica/cortes.py <voz.mp3> <texto con párrafos separados por línea en blanco>

Comprobación: el casting realinea cada tramo con whisper y las hojas de sincronía muestran lo que se oye en cada plano."""
import re, sys
import numpy as np, librosa

SR = 22050


def silencios(path):
    y, _ = librosa.load(path, sr=SR, mono=True)
    iv = librosa.effects.split(y, top_db=35, frame_length=1024, hop_length=128)
    gaps = [((iv[k - 1][1] + iv[k][0]) / 2 / SR, (iv[k][0] - iv[k - 1][1]) / SR) for k in range(1, len(iv))]
    return iv[0][0] / SR, iv[-1][1] / SR, len(y) / SR, gaps


def cortes(path, parrafos, min_gap=0.28, ventana=2.0):
    """Devuelve (tramos, grupos): tramos [[a, d], ...] y para cada tramo la lista de índices de párrafo que contiene."""
    s0, e0, L, gaps = silencios(path)
    lens = [len(re.sub(r'\[[^\]]*\]', '', p)) for p in parrafos]; tot = sum(lens); acc = 0; puntos = []; ult = s0
    for k in range(len(parrafos) - 1):
        acc += lens[k]; est = s0 + (e0 - s0) * acc / tot
        cand = [(g - 0.35 * abs(m - est), m) for m, g in gaps if g >= min_gap and abs(m - est) <= ventana and m > ult + 0.8]
        if cand: m = max(cand)[1]; puntos.append((k, m)); ult = m
    bordes = [0.0] + [m for _, m in puntos] + [L]
    tramos = [[round(bordes[i], 3), round(bordes[i + 1] - bordes[i], 3)] for i in range(len(bordes) - 1)]
    corte_tras = [k for k, _ in puntos]; grupos = []; cur = []
    for k in range(len(parrafos)):
        cur.append(k)
        if k in corte_tras: grupos.append(cur); cur = []
    grupos.append(cur)
    return tramos, grupos


if __name__ == '__main__':
    ps = [p.strip() for p in open(sys.argv[2]).read().split('\n\n') if p.strip()]
    t, g = cortes(sys.argv[1], ps)
    for a, b in zip(t, g): print(a, b, ps[b[0]][:50])
