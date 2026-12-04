"""Puerta de identidad: los candidatos de búsquedas con nombre de persona deben llevar ese nombre en el título/página del archivo.
Uso: python3 fabrica/identidad.py jobs/<id>   (lee castq.json + qpicks.json; sale 1 si hay dudosos)."""
import json, re, sys, unicodedata
n = lambda s: unicodedata.normalize('NFD', s.lower()).encode('ascii', 'ignore').decode()
PER = {'cort': 'cort', 'moctezuma': 'moct|motec', 'alvarado': 'alvarado', 'carlos v': 'carlos|charles|karl', 'charles v': 'carlos|charles|karl',
       'narvaez': 'narv', 'bernal': 'bernal|diaz', 'malinche': 'malin|marina', 'malintzin': 'malin|marina', 'cuauhtemoc': 'cuauht'}
j = sys.argv[1].rstrip('/'); q = json.load(open(f'{j}/castq.json')); qp = json.load(open(f'{j}/qpicks.json'))
dud = 0
for k, v in qp.items():
    p = next((p for p in PER if p in n(k)), None)
    if not p: continue
    for c in v:
        c = q[k][c] if isinstance(c, int) else c
        t = n((c.get('title') or '') + ' ' + (c.get('page') or ''))
        if not re.search(PER[p], t): dud += 1; print('REVISAR A MANO', k, '|', (c.get('title') or c.get('page') or '')[-90:])
print('identidad:', 'OK' if not dud else f'{dud} candidatos sin el nombre: mirar uno a uno antes de renderizar')
sys.exit(1 if dud else 0)
