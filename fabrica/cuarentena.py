#!/usr/bin/env python3
"""Cuarentena de imagenes IA. Uso:
  cuarentena.py jobs/<id> --claves u1_2,u5_3 --motivo "pagoda" [--puntuacion 40] [--modelo "Flux Fast"]
Mueve ai_free/<k>.jpg -> ai_free_cuarentena/, la quita de recursos.json, la devuelve a pendientes_ai.txt
y anota la incidencia en jobs/<id>/registro_incidencias.jsonl (acumulativo). Idempotente."""
import argparse, json, os, shutil, time
ap = argparse.ArgumentParser(); ap.add_argument('job'); ap.add_argument('--claves', required=True)
ap.add_argument('--motivo', required=True); ap.add_argument('--puntuacion', type=int, default=0)
ap.add_argument('--modelo', default='Flux Fast'); ap.add_argument('--coste', type=float, default=0.4)
a = ap.parse_args(); J = a.job.rstrip('/')
rp = f'{J}/recursos.json'; rec = json.load(open(rp)); pend_p = f'{J}/pendientes_ai.txt'
pend = [l.strip() for l in open(pend_p) if l.strip()] if os.path.exists(pend_p) else []
os.makedirs(f'{J}/ai_free_cuarentena', exist_ok=True); n = 0
for k in [c.strip() for c in a.claves.split(',') if c.strip()]:
    for ext in ('jpg', 'png'):
        s = f'{J}/ai_free/{k}.{ext}'
        if os.path.exists(s): shutil.move(s, f'{J}/ai_free_cuarentena/{k}.{ext}')
    if rec.get('ai', {}).pop(k, None) is not None or True:
        if k not in pend: pend.append(k)
    with open(f'{J}/registro_incidencias.jsonl', 'a') as f:
        f.write(json.dumps({'fecha': time.strftime('%Y-%m-%d %H:%M'), 'clave': k, 'modelo': a.modelo, 'error': a.motivo,
                            'puntuacion': a.puntuacion, 'accion': 'cuarentena', 'coste_creditos': a.coste}, ensure_ascii=False) + '\n')
    n += 1
json.dump(rec, open(rp, 'w'), ensure_ascii=False, indent=1)
open(pend_p, 'w').write('\n'.join(pend) + '\n'); print(f'{n} en cuarentena; pendientes: {len(pend)}; aprobadas en recursos: {len(rec.get("ai", {}))}')
