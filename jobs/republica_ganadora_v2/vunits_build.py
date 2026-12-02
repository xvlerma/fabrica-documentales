# -*- coding: utf-8 -*-
"""Convierte guion.md (v3) en vunits.json: una unidad por linea hablada. Uso: python3 vunits_build.py"""
import re, json, os
HERE = os.path.dirname(os.path.abspath(__file__))
V = {'NAR': 'EtnizbrIk2nKCZCt0zqW', 'NEW': 'gcDsmGjWArnZhxIfcR7d', 'DOC': 'BXtvkfRgOYGPQKVRgufE'}
t = open(os.path.join(HERE, 'guion.md'), encoding='utf-8').read().split('## 0', 1)[1]
units = []; sec = ''
for l in t.splitlines():
    if l.startswith('## '): sec = l[3:].strip(); continue
    m = re.match(r'^(NA|NB|T)\.\s*(\[(\w+)\])?\s*(.*)$', l)
    if not m: continue
    who, tag, txt = m.group(1), m.group(3), m.group(4).strip()
    if who == 'T': units.append(dict(k='T', sec=sec, text=txt, voice='NAR', tag='T')); continue
    voice = 'NAR' if who == 'NA' else 'NEW'
    if tag in ('H', 'A'): voice = 'DOC'          # datos y atribuciones: voz de documento (sin identidad inventada)
    units.append(dict(k='N', sec=sec, text=txt, voice=voice, tag=tag))
w = lambda s: len(s.split())
tot = sum(w(u['text']) for u in units)
by = {}
for u in units: by[u['voice']] = by.get(u['voice'], 0) + w(u['text'])
print('unidades', len(units), 'palabras', tot, {k: f'{100*v/tot:.1f}%' for k, v in by.items()})
print('chars', sum(len(u['text']) for u in units))
json.dump(units, open(os.path.join(HERE, 'vunits_base.json'), 'w'), ensure_ascii=False, indent=1)
