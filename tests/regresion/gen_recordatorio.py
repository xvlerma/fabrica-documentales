#!/usr/bin/env python3
"""Genera los jobs sintéticos del recordatorio de suscripción (8, 18 y 35 min) para el ensayo y la regresión. Sin red, sin audio, sin imágenes.
    python3 tests/regresion/gen_recordatorio.py [carpeta_destino]     (por defecto tests/regresion/fixtures)
Cada job: unidades de voz de ~28 s (la voz se estima por longitud de texto), un capítulo (T) cada 4 unidades, un respiro (M) por capítulo, 4 planos IA por unidad."""
import json, os, sys

PAL = 'alba bruma cauce dintel esquina faro granja hoguera isla jardin kiosko lomas muelle noria olivar puente quinta ribera sendero torre umbral valle'.split()


def texto(i, n=420):
    w = []; k = i * 7
    while sum(len(x) + 1 for x in w) < n: w.append(PAL[k % len(PAL)]); k += 3
    return (' '.join(w).capitalize() + '.')[:n]


def job(minutos, destino):
    n = round(minutos * 60 / 30); U = []
    for i in range(n):
        if i and i % 4 == 0:
            U.append(dict(k='T', secs=4.5, chapter=True, card=dict(type='capitulo', title=f'Capítulo {i // 4}', n=i // 4)))
            U.append(dict(k='M', secs=3.0, shots=[dict(ai=f'syn_m{i:03d}')]))
        U.append(dict(k='N', text=texto(i), gap=1.6, shots=[dict(ai=f'syn_{i:03d}_{j}') for j in range(4)], **({'giro': True} if i % 5 == 4 else {})))
    d = f'{destino}/rec_{minutos}min'; os.makedirs(d, exist_ok=True)
    J = dict(id=f'rec_{minutos}min', title='Prueba recordatorio', channel='DocuVox', music={}, units=U, recordatorio_suscripcion=dict(activar=True, permitir_marcador=True))
    json.dump(J, open(f'{d}/job.json', 'w'), ensure_ascii=False, indent=1); return d


if __name__ == '__main__':
    dst = sys.argv[1] if len(sys.argv) > 1 else 'tests/regresion/fixtures'
    for m in (8, 18, 35): print(job(m, dst))
