#!/usr/bin/env python3
"""Aviso de ritmo ANTES de renderizar: que el documental no sea un coñazo.

Complementa a revision.py (que vigila el REPARTO de pantalla) vigilando la
SECUENCIA: cuánto dura un tramo sin cambiar de tipo de imagen, cuántas
animaciones complejas seguidas hay y si un solo tipo se come el episodio.
Son los límites de la sección 11.5 y 3.x del documento maestro. Solo avisa
(código 0); con --estricto devuelve 1 si hay avisos graves.

    python3 fabrica/ritmo.py out/edl.json [--estricto]
"""
import json, sys

MAX_SIN_CAMBIO = 45.0   # ningún tramo de más de 45 s con el mismo tipo de imagen
MAX_COMPLEJAS_SEGUIDAS = 2
MAX_PLANO_FIJO = 6.5    # un plano sin vídeo no pasa de 6,5 s
MAX_TIPO_DOMINANTE = 0.60


def tipo(spec):
    c = spec.get('card') or {}
    t = c.get('type')
    if t:
        return 'grafismo' if t in ('map', 'counter', 'timeline', 'versus', 'chart', 'bars') else 'texto'
    if 'video_ia' in spec:
        return 'ia_video'
    if 'video' in spec:
        return 'archivo_video'
    if 'commons' in spec or 'photo' in spec:
        return 'archivo_foto'
    return 'ia_imagen'


COMPLEJAS = ('grafismo', 'ia_video')


def analiza(edl):
    E = json.load(open(edl)) if isinstance(edl, str) else edl
    avisos, graves = [], 0
    if not E:
        return ['EDL vacío'], 1
    t0 = 0.0
    tramo_tipo, tramo_ini, seguidas = None, 0.0, 0
    por_tipo = {}
    total = sum(s['d'] for s in E) or 1
    for i, s in enumerate(E):
        sp, d = s['spec'], s['d']
        k = tipo(sp)
        por_tipo[k] = por_tipo.get(k, 0.0) + d
        if k != tramo_tipo:
            if tramo_tipo and t0 - tramo_ini > MAX_SIN_CAMBIO:
                avisos.append(f'GRAVE: {t0 - tramo_ini:.0f} s seguidos de «{tramo_tipo}» desde {tramo_ini:.0f} s')
                graves += 1
            tramo_tipo, tramo_ini = k, t0
        seguidas = seguidas + 1 if k in COMPLEJAS else 0
        if seguidas > MAX_COMPLEJAS_SEGUIDAS:
            avisos.append(f'aviso: {seguidas} animaciones complejas seguidas en {t0:.0f} s (máx. {MAX_COMPLEJAS_SEGUIDAS})')
        if k != 'archivo_video' and k != 'ia_video' and d > MAX_PLANO_FIJO and sp.get('move') == 'flat':
            avisos.append(f'aviso: plano fijo de {d:.1f} s en {t0:.0f} s (máx. {MAX_PLANO_FIJO})')
        t0 += d
    if tramo_tipo and t0 - tramo_ini > MAX_SIN_CAMBIO:
        avisos.append(f'GRAVE: {t0 - tramo_ini:.0f} s seguidos de «{tramo_tipo}» al final')
        graves += 1
    for k, v in por_tipo.items():
        if v / total > MAX_TIPO_DOMINANTE:
            avisos.append(f'GRAVE: «{k}» ocupa el {100 * v / total:.0f} % del episodio (máx. {int(MAX_TIPO_DOMINANTE * 100)} %)')
            graves += 1
    return avisos, graves


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    if not args:
        sys.exit(__doc__)
    avisos, graves = analiza(args[0])
    print('\n'.join(avisos) if avisos else 'Ritmo: sin avisos')
    sys.exit(1 if graves and '--estricto' in sys.argv else 0)
