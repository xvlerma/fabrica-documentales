#!/usr/bin/env python3
"""EJ18-D · Escucha técnica de música y efectos (lo que la máquina SÍ puede medir).

Claude no oye: mide. Este módulo saca de cada pista lo medible y prepara una muestra breve
para la escucha humana, que es la que decide lo artístico.

    python3 fabrica/escucha.py <audio>... [--salida out/escucha] [--muestra 30]

Por pista: duración, sonoridad (LUFS integrados), rango dinámico (LRA), curva de energía por
segundos, densidad de ataques (pulso/tensión), tempo estimado, brillo (centroide espectral),
tramos de subida (crescendos útiles para revelaciones) y tramos tranquilos (útiles bajo voz).
Genera <nombre>.png (curva de energía con tramos marcados), <nombre>_muestra.mp3 (el tramo
de mayor interés, para escucha humana) y escucha.json con todo.

Uso en el plan musical: elegir `offset` de las pistas (inicio en un tramo tranquilo bajo voz,
subida coincidiendo con un respiro o revelación) y comprobar que la cama no compite con la voz
(brillo alto + densidad alta = compite; se baja o se cambia)."""
import json, os, subprocess, sys
import numpy as np, librosa
from PIL import Image, ImageDraw


def lufs(path):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', path, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    def last(tag):
        v = [l.split(tag)[1].split()[0] for l in r.splitlines() if tag in l]
        return float(v[-1]) if v else None
    return last('I:'), last('LRA:')


def analiza(path, salida, muestra=30.0):
    y, sr = librosa.load(path, sr=22050, mono=True); d = len(y) / sr
    hop = sr  # 1 s
    rms = librosa.feature.rms(y=y, frame_length=sr, hop_length=hop)[0]; db = 20 * np.log10(rms + 1e-9)
    onset = librosa.onset.onset_strength(y=y, sr=sr); ons = librosa.onset.onset_detect(onset_envelope=onset, sr=sr, units='time')
    dens = np.histogram(ons, bins=max(1, int(d)), range=(0, int(d)))[0] if len(ons) else np.zeros(max(1, int(d)))
    tempo = float(np.atleast_1d(librosa.beat.beat_track(onset_envelope=onset, sr=sr)[0])[0])
    cent = librosa.feature.spectral_centroid(y=y, sr=sr, hop_length=hop)[0]
    sm = np.convolve(db, np.ones(5) / 5, mode='same')
    sub = [int(i) for i in range(6, len(sm)) if sm[i] - sm[i - 6] > 6 and (i == 6 or not (sm[i - 1] - sm[i - 7] > 6))]  # +6 dB en 6 s
    calma = []; k = 0
    thr = np.percentile(sm, 35)
    while k < len(sm):
        if sm[k] <= thr:
            j = k
            while j < len(sm) and sm[j] <= thr: j += 1
            if j - k >= 8: calma.append([k, j])
            k = j
        else: k += 1
    I, LRA = lufs(path)
    # tramo de interés para la escucha humana: la ventana con mayor variación de energía (donde «pasa algo»)
    w = int(min(muestra, d)); best = 0; bv = -1
    for a in range(0, max(1, int(d) - w), 2):
        v = np.ptp(sm[a:a + w]) + 0.5 * dens[a:a + w].mean()
        if v > bv: best, bv = a, v
    nm = os.path.splitext(os.path.basename(path))[0]; os.makedirs(salida, exist_ok=True)
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-ss', str(best), '-t', str(w), '-i', path, '-af', f'afade=t=in:d=1,afade=t=out:st={w - 2}:d=2',
                    '-ac', '2', '-b:a', '128k', f'{salida}/{nm}_muestra.mp3'])
    # gráfico de energía
    Wd, Hd = 1200, 260; im = Image.new('RGB', (Wd, Hd), (16, 16, 18)); g = ImageDraw.Draw(im)
    lo, hi = float(np.min(sm)), float(np.max(sm)) + 1e-6
    X = lambda s: int(s / max(1, len(sm)) * Wd); Y = lambda v: int(Hd - 20 - (v - lo) / (hi - lo) * (Hd - 50))
    for a, b in calma: g.rectangle([X(a), 0, X(b), Hd], fill=(28, 40, 34))
    for s in sub: g.line([(X(s), 0), (X(s), Hd)], fill=(170, 60, 50), width=2)
    g.rectangle([X(best), Hd - 12, X(best + w), Hd - 4], fill=(214, 178, 112))
    g.line([(X(i), Y(v)) for i, v in enumerate(sm)], fill=(236, 224, 200), width=2)
    g.text((8, 6), f'{nm} · {d/60:.1f} min · {I} LUFS · LRA {LRA} · tempo {tempo:.0f} · verde=calma (bajo voz) · rojo=subida · oro=muestra', fill=(200, 200, 200))
    im.save(f'{salida}/{nm}.png')
    return dict(pista=os.path.basename(path), duracion_s=round(d, 1), lufs=I, lra=LRA, tempo=round(tempo), ataques_por_s=round(float(dens.mean()), 2),
                brillo_hz=int(np.median(cent)), subidas_s=sub[:12], calmas_s=calma[:12], muestra_s=[best, best + w],
                compite_con_voz=bool(np.median(cent) > 2600 and dens.mean() > 2.5))


if __name__ == '__main__':
    a = sys.argv[1:]; sal = 'out/escucha'; mu = 30.0
    if '--salida' in a: i = a.index('--salida'); sal = a[i + 1]; del a[i:i + 2]
    if '--muestra' in a: i = a.index('--muestra'); mu = float(a[i + 1]); del a[i:i + 2]
    R = [analiza(p, sal, mu) for p in a]
    json.dump(R, open(f'{sal}/escucha.json', 'w'), ensure_ascii=False, indent=1)
    for r in R: print(r)
