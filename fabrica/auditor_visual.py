#!/usr/bin/env python3
"""Auditor visual 0-100 (Fabrica V3). Puntuacion = rigor historico 25 + fidelidad a la escena 20 + consistencia de personajes 20
+ calidad cinematografica 15 + anatomia/realismo fisico 10 + continuidad estetica 10.
  >=90 aprobada | 80-89 revisable (exige 'revisada' tras segunda mirada individual) | <80 rechazada -> cuarentena automatica.
Cualquier anacronismo grave, personaje equivocado, error narrativo mayor o defecto anatomico evidente = rechazo automatico (<=50).
La puntuacion de la IA/revisor NO es verificacion historica objetiva: dudas -> contrastar con referencias fiables (biblia visual).
  auditor_visual.py registrar jobs/<id> --claves a,b --puntuacion N [--nota t] [--revisada]
  auditor_visual.py verificar jobs/<id>      (exit 1 si hay imagen IA sin auditar, rechazada o revisable sin revisar)"""
import argparse, json, os, subprocess, sys, time
ap = argparse.ArgumentParser(); ap.add_argument('cmd'); ap.add_argument('job'); ap.add_argument('--claves', default='')
ap.add_argument('--puntuacion', type=int); ap.add_argument('--nota', default=''); ap.add_argument('--revisada', action='store_true')
a = ap.parse_args(); J = a.job.rstrip('/'); P = f'{J}/auditoria_visual.json'
reg = json.load(open(P)) if os.path.exists(P) else {}
def estado(n): return 'aprobada' if n >= 90 else ('revisable' if n >= 80 else 'rechazada')
if a.cmd == 'registrar':
    rech = []
    for k in [c.strip() for c in a.claves.split(',') if c.strip()]:
        e = estado(a.puntuacion); reg[k] = {'puntuacion': a.puntuacion, 'estado': e, 'revisada': a.revisada, 'nota': a.nota, 'fecha': time.strftime('%Y-%m-%d %H:%M')}
        if e == 'rechazada': rech.append(k)
    json.dump(reg, open(P, 'w'), ensure_ascii=False, indent=1)
    if rech: subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cuarentena.py'), J, '--claves', ','.join(rech), '--motivo', a.nota or 'auditor<80', '--puntuacion', str(a.puntuacion)], check=True)
    print('registradas', len(a.claves.split(',')), '| a cuarentena', len(rech))
elif a.cmd == 'verificar':
    rec = json.load(open(f'{J}/recursos.json')).get('ai', {}); mal = []
    for k in rec:
        r = reg.get(k)
        if not r: mal.append(f'{k}: sin auditar')
        elif r['estado'] == 'rechazada': mal.append(f'{k}: RECHAZADA ({r["puntuacion"]})')
        elif r['estado'] == 'revisable' and not r.get('revisada'): mal.append(f'{k}: revisable sin segunda revision ({r["puntuacion"]})')
    for m in mal[:40]: print(m)
    print('AUDITORIA VISUAL:', 'OK' if not mal else f'{len(mal)} imagenes bloquean el montaje'); sys.exit(1 if mal else 0)
