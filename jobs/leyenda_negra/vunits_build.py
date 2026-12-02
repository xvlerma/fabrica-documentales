# -*- coding: utf-8 -*-
"""guion.md -> vunits.json. Une líneas consecutivas (máx. 620 caracteres) y alterna NAR/NEW; los veredictos [V] van con la voz JUEZ."""
import re, json, os
HERE = os.path.dirname(os.path.abspath(__file__))
V = {'NAR': 'EtnizbrIk2nKCZCt0zqW', 'NEW': 'gcDsmGjWArnZhxIfcR7d', 'JUEZ': 'v2UIb6nJm38uahTHNpTv'}
raw = open(os.path.join(HERE, 'guion.md'), encoding='utf-8').read().split('## 0', 1)[1]
lines = []; sec = ''
for l in raw.splitlines():
    if l.startswith('## '): sec = l[3:].strip(); continue
    m = re.match(r'^(NA|NB|T)\.\s*(\[(\w+)\])?\s*(.*)$', l)
    if not m: continue
    lines.append(dict(sec=sec, who=m.group(1), tag=m.group(3) or '', text=m.group(4).strip()))
units = []; cur = None; flip = 0
def push():
    global cur
    if cur: units.append(cur); cur = None
for ln in lines:
    if ln['who'] == 'T':
        push(); units.append(dict(k='T', sec=ln['sec'], text=ln['text'], voice='NAR', tag='T')); continue
    if ln['tag'] == 'V':
        push(); units.append(dict(k='N', sec=ln['sec'], text=ln['text'], voice='JUEZ', tag='V')); continue
    if cur and cur['sec'] == ln['sec'] and len(cur['text']) + len(ln['text']) + 1 <= 620 and cur['_n'] < 2:
        cur['text'] += ' ' + ln['text']; cur['_n'] += 1; cur['tag'] = cur['tag']
    else:
        push()
        flip ^= 1
        cur = dict(k='N', sec=ln['sec'], text=ln['text'], voice='NAR' if flip else 'NEW', tag=ln['tag'], _n=1)
push()
TONO = {'0': 'serious', '1': 'serious', '2': 'softly', '3': 'serious', '4': 'dramatically', '5': 'serious', '6': 'serious', '7': 'softly', '8': 'softly'}
for i, u in enumerate(units, 1):
    u.pop('_n', None); u['n'] = i
    t = TONO.get(u['sec'][:1], 'serious')
    if u['tag'] == 'V': t = 'dramatically'
    u['prompt'] = f"[{t}] " + u['text'] if u['k'] == 'N' else u['text']
words = sum(len(u['text'].split()) for u in units); chars = sum(len(u['text']) for u in units)
by = {}
for u in units: by[u['voice']] = by.get(u['voice'], 0) + len(u['text'].split())
print('unidades', len(units), 'palabras', words, 'chars', chars, by)
json.dump(units, open(os.path.join(HERE, 'vunits.json'), 'w'), ensure_ascii=False, indent=1)
