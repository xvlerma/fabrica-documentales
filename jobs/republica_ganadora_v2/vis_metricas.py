# -*- coding: utf-8 -*-
"""Calcula el reparto de pantalla estimado del guion visual (por tiempo de voz)."""
import json, re, collections
from visual import VIS
V = json.load(open('vunits.json'))
dur = {u['n']: len(re.sub(r'\[[^\]]*\]', ' ', u['text']).split()) / 116 * 60 for u in V}
cat = collections.Counter(); shots = collections.Counter(); tot = 0
for n, lst in VIS.items():
    d = dur[n]; k = len(lst)
    for s in lst:
        t = s[0]; w = d / k
        cat[t] += w; shots[t] += 1; tot += w
mov = cat['v'] + cat['e'] + cat['x'] + cat['m'] + cat['d'] + cat['a'] + cat['p']  # fotos/ilustraciones con parallax cuentan como movimiento
print('unidades', len(VIS), 'planos', sum(shots.values()), 'duración estimada min', round(tot / 60, 1))
for t, nm in [('p', 'archivo real'), ('a', 'ilustración'), ('v', 'ilustración+clip'), ('m', 'mapa'), ('d', 'datos'), ('e', 'Earth Studio'), ('x', 'animación'), ('q', 'cita'), ('t', 'título')]:
    print(f'{nm:18s} {shots[t]:3d} planos  {100*cat[t]/tot:5.1f} %')
print('grafismo de datos (d+m):', round(100 * (cat['d'] + cat['m']) / tot, 1), '%')
print('texto sobre fondo (q+t):', round(100 * (cat['q'] + cat['t']) / tot, 1), '%')
print('clips IA:', shots['v'])
missing = [n for n in dur if n not in VIS]; print('unidades sin plano:', missing)
