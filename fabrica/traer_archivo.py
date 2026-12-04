#!/usr/bin/env python3
"""Trae a disco imágenes de archivo libres (Commons y demás fuentes de sources.py) para miniaturas, portadas o fichas.
Uso: python3 fabrica/traer_archivo.py <destino.jpg> "<búsqueda>" [n_candidatos]  -> guarda el 1.º y una hoja <destino>_cands.jpg y <destino>.json con la ficha (licencia/autor)."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sources as S
from PIL import Image
dest, q = sys.argv[1], sys.argv[2]; n = int(sys.argv[3]) if len(sys.argv) > 3 else 6
cs = [c for c in S.commons_search(q) if c.get('kind', 'image') == 'image'][:n]
if not cs: sys.exit('sin candidatos: ' + q)
paths = []
for i, c in enumerate(cs):
    p = S.download(c['url'], '.jpg'); paths.append(p)
base = os.path.splitext(dest)[0]; os.makedirs(os.path.dirname(dest) or '.', exist_ok=True)
for i, p in enumerate(paths):
    Image.open(p).convert('RGB').save(f'{base}_c{i}.jpg', quality=92)
json.dump(cs, open(base + '.json', 'w'), ensure_ascii=False, indent=1)
print('ok', len(paths), [c.get('license') for c in cs])
