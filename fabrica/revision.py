#!/usr/bin/env python3
"""Puerta de revisión ANTES de renderizar. Si no pasa, no se renderiza.

Nace de un desastre real: el episodio «¿Y si la República hubiera ganado?» se
renderizó entero con el 51,6 % del metraje en tarjetas de texto, el 5,6 % de
archivo, cero vídeo IA, cero animación de datos y un rótulo de marca cada minuto
con el título cortado por el borde. Treinta minutos de render tirados, y tres
tandas repetidas antes por fallos que esta puerta habría cazado en diez segundos.

La regla: esto se ejecuta sobre el EDL después del casting y antes del render.
Si devuelve código 1, el workflow para.

    python3 fabrica/revision.py jobs/<id> out/edl.json
"""
import json, os, sys

# Reparto de pantalla de un documental que no aburre. Son mínimos, no adornos.
LIMITES = {
    'tarjetas_max':      0.30,   # texto sobre fondo: pasa de aquí y parece barato
    'citas_max':         0.10,   # tarjeta de cita: condimento, no plato
    'archivo_min':       0.12,   # metraje y foto reales: es lo que da autoridad
    'movimiento_min':    0.25,   # vídeo IA + archivo en movimiento + animación
    'grafismo_min':      0.05,   # mapas, contadores, líneas de tiempo, barras
    'marca_max_por_min': 0.15,   # rótulos de marca: uno cada 7 min, no cada minuto
}
TEXTO = ('quote', 'title', 'recap', 'list')
GRAFISMO = ('map', 'counter', 'timeline', 'versus', 'chart', 'bars')


def analiza(edl):
    E = json.load(open(edl)) if isinstance(edl, str) else edl
    tot = sum(s['d'] for s in E) or 1
    acc = dict(tarjetas=0.0, citas=0.0, archivo=0.0, ilustracion=0.0,
               movimiento=0.0, grafismo=0.0, marca=0, titulo=0)
    for s in E:
        sp = s['spec']; d = s['d']; c = sp.get('card') or {}
        t = c.get('type')
        if t:
            if t in GRAFISMO:
                acc['grafismo'] += d   # mapa, contador, cronología: son datos, no «texto sobre fondo»
                acc['movimiento'] += d # y se animan
            else:
                acc['tarjetas'] += d
            if t == 'quote': acc['citas'] += d
            if t == 'title': acc['titulo'] += 1; acc['marca'] += 1
        elif 'video' in sp or 'video_ia' in sp:
            acc['movimiento'] += d; acc['archivo' if 'video' in sp else 'ilustracion'] += d
        elif 'commons' in sp or 'photo' in sp:
            acc['archivo'] += d
            if sp.get('move') != 'flat': acc['movimiento'] += d   # el motor da parallax/cámara a toda foto no «flat»
        else:
            acc['ilustracion'] += d
            if sp.get('move') != 'flat': acc['movimiento'] += d
    return acc, tot


def revisa(job_dir, edl):
    acc, tot = analiza(edl)
    mins = tot / 60
    r = {
        'tarjetas':   acc['tarjetas'] / tot,
        'citas':      acc['citas'] / tot,
        'archivo':    acc['archivo'] / tot,
        'movimiento': acc['movimiento'] / tot,
        'grafismo':   acc['grafismo'] / tot,
        'marca_min':  acc['marca'] / mins,
    }
    fallos = []
    if r['tarjetas'] > LIMITES['tarjetas_max']:
        fallos.append(f"texto sobre fondo {r['tarjetas']*100:.0f} % (máximo {LIMITES['tarjetas_max']*100:.0f} %): el montaje parece barato")
    if r['citas'] > LIMITES['citas_max']:
        fallos.append(f"tarjetas de cita {r['citas']*100:.0f} % (máximo {LIMITES['citas_max']*100:.0f} %): se están usando como relleno")
    if r['archivo'] < LIMITES['archivo_min']:
        fallos.append(f"archivo real {r['archivo']*100:.0f} % (mínimo {LIMITES['archivo_min']*100:.0f} %): sin metraje real no hay autoridad documental")
    if r['movimiento'] < LIMITES['movimiento_min']:
        fallos.append(f"material en movimiento {r['movimiento']*100:.0f} % (mínimo {LIMITES['movimiento_min']*100:.0f} %): todo quieto cansa")
    if r['grafismo'] < LIMITES['grafismo_min']:
        fallos.append(f"grafismo de datos {r['grafismo']*100:.0f} % (mínimo {LIMITES['grafismo_min']*100:.0f} %): las cifras habladas se pierden")
    if r['marca_min'] > LIMITES['marca_max_por_min']:
        fallos.append(f"{acc['marca']} rótulos de marca en {mins:.0f} min: uno cada {mins/max(acc['marca'],1):.1f} min, cansa")
    return r, fallos, acc


def main():
    job, edl = sys.argv[1].rstrip('/'), sys.argv[2]
    r, fallos, acc = revisa(job, edl)
    print('REPARTO DE PANTALLA')
    for k in ('archivo', 'ilustracion', 'movimiento', 'grafismo', 'tarjetas', 'citas'):
        v = r.get(k, acc.get(k, 0) / 1)
        if k in r: print(f'  {k:12} {r[k]*100:5.1f} %')
    print(f"  rótulos de marca: {acc['marca']}")
    if fallos:
        print('\nNO RENDERIZAR. Lo que falla:')
        for f in fallos: print('  ✗', f)
        print('\nCorrige el guion visual y vuelve a lanzar el casting.')
        sys.exit(1)
    print('\nREVISIÓN: OK, se puede renderizar.')


if __name__ == '__main__':
    main()
