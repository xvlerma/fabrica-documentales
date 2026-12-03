#!/usr/bin/env python3
"""Descarga imágenes desde jobs/<id>/weave_urls.json {clave: url} a ai_free/<clave>.jpg (normalizadas) y las apunta en recursos.json."""
import json, os, sys, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import estilo
job = sys.argv[1]
urls = json.load(open(f'{job}/weave_urls.json'))
rp = f'{job}/recursos.json'; R = json.load(open(rp)) if os.path.exists(rp) else {}
R.setdefault('ai', {}); os.makedirs(f'{job}/ai_free', exist_ok=True); ok = 0; mal = []
for k, u in urls.items():
    dst = f'{job}/ai_free/{k}.jpg'
    if os.path.exists(dst) and k in R['ai']: continue
    try:
        u = u if u.startswith('http') else 'https://s3-alpha-sig.figma.com/img/' + u
        raw = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=60).read()
        estilo.normaliza(raw, dst); R['ai'][k] = dst; ok += 1
    except Exception as e: mal.append(f'{k} {e}')
json.dump(R, open(rp, 'w'), ensure_ascii=False, indent=1)
pp = f'{job}/pendientes_ai.txt'
if os.path.exists(pp):
    keep = [l for l in open(pp).read().split() if l not in R['ai']]
    open(pp, 'w').write('\n'.join(keep) + ('\n' if keep else ''))
print('descargadas', ok, 'fallos', len(mal)); print('\n'.join(mal[:20]))
