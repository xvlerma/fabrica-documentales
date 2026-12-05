#!/usr/bin/env python3
"""Descarga imágenes de Commons por título exacto y guarda <slug>.jpg + <slug>.json (ficha: licencia, autor, página, fecha, descripción).
Uso: python3 fabrica/traer_titulos.py <carpeta> <titulos.json>   (lista de títulos 'File:...'). Solo licencias seguras; el resto se rechaza."""
import sys, os, re, json, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sources as S
from PIL import Image
out, titles = sys.argv[1], json.load(open(sys.argv[2], encoding='utf-8')); os.makedirs(out, exist_ok=True)
inv = {x['title']: x for x in json.load(open(os.path.join(os.path.dirname(sys.argv[2]), 'inventario.json'), encoding='utf-8'))}
for t in titles:
    if not t.startswith('File:'): t = 'File:' + t
    c = S.commons_file(t); m = inv.get(t, {})
    if not c or not c.get('url'): print('SIN DATOS', t); continue
    if not m.get('seguro'): print('LICENCIA NO SEGURA', t, c.get('license')); continue
    slug = re.sub(r'[^A-Za-z0-9]+', '_', t[5:].rsplit('.', 1)[0])[:60].strip('_')
    p = S.download(c['url'], '.jpg'); im = Image.open(p).convert('RGB'); im.save(f'{out}/{slug}.jpg', quality=92)
    json.dump(dict(titulo=t, licencia=m.get('licencia') or c.get('license'), autor=m.get('autor'), credito=m.get('credito'), fecha=m.get('fecha'),
                   descripcion=m.get('descripcion'), pagina=m.get('pagina'), original=m.get('url'), ancho=im.size[0], alto=im.size[1], revisado=False,
                   fuente='commons'), open(f'{out}/{slug}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('ok', slug, im.size)
