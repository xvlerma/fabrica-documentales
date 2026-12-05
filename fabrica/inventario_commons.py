#!/usr/bin/env python3
"""Inventario (solo metadatos, sin descargar imágenes) de Wikimedia Commons por categorías y búsquedas, con licencia y autor.
Uso: python3 fabrica/inventario_commons.py <salida.json> <consultas.json>   ({"cats": [...], "busquedas": [...]})
Las licencias se clasifican en seguro/revisar según SEGURO (docs/RECURSOS.md): PD, CC0, CC BY y CC BY-SA en imagen valen; NC/ND no."""
import sys, os, json, re, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sources as S
BASE = 'https://commons.wikimedia.org/w/api.php?format=json&'
def api(**p): return S._json(BASE + urllib.parse.urlencode(p))
def clean(x): return re.sub(r'\s+', ' ', re.sub('<[^>]+>', '', x or '')).strip()
def cat_files(cat, depth=2, seen=None):
    seen = seen if seen is not None else set(); out = []
    if cat in seen: return out
    seen.add(cat); cont = {}
    while True:
        j = api(action='query', list='categorymembers', cmtitle=cat, cmlimit=500, cmtype='file|subcat', **cont)
        for m in j['query']['categorymembers']:
            if m['title'].startswith('File:'): out.append(m['title'])
            elif depth > 0: out += cat_files(m['title'], depth - 1, seen)
        if 'continue' in j: cont = {'cmcontinue': j['continue']['cmcontinue']}
        else: break
    return out
def search(q, n=30):
    j = api(action='query', list='search', srsearch=q, srnamespace=6, srlimit=n)
    return [m['title'] for m in j['query']['search']]
def info(titles):
    res = []
    for i in range(0, len(titles), 20):
        j = api(action='query', prop='imageinfo|categories', iiprop='url|size|extmetadata|mime', cllimit=30, titles='|'.join(titles[i:i + 20]))
        for p in j['query']['pages'].values():
            ii = (p.get('imageinfo') or [{}])[0]; m = ii.get('extmetadata', {})
            g = lambda k: clean((m.get(k, {}) or {}).get('value', ''))
            lic = g('LicenseShortName'); low = lic.lower()
            ok = ('public domain' in low or low.startswith('pd') or 'cc0' in low or low.startswith('cc by') and ' nc' not in low and ' nd' not in low)
            res.append(dict(title=p['title'], mime=ii.get('mime'), w=ii.get('width'), h=ii.get('height'), licencia=lic, seguro=bool(ok),
                            autor=g('Artist')[:120], credito=g('Credit')[:160], fecha=g('DateTimeOriginal')[:60], descripcion=g('ImageDescription')[:240],
                            categorias=[c['title'][9:] for c in p.get('categories', [])][:8], pagina=ii.get('descriptionurl'), url=ii.get('url')))
    return res
q = json.load(open(sys.argv[2], encoding='utf-8')); titles = {}
for c in q.get('cats', []):
    try:
        for t in cat_files(c): titles.setdefault(t, 'cat:' + c)
    except Exception as e: print('cat falla', c, e)
for s in q.get('busquedas', []):
    try:
        for t in search(s): titles.setdefault(t, 'q:' + s)
    except Exception as e: print('busq falla', s, e)
rows = [r for r in info(list(titles)) if (r.get('mime') or '').startswith('image')]
for r in rows: r['origen'] = titles.get(r['title'])
os.makedirs(os.path.dirname(sys.argv[1]) or '.', exist_ok=True)
json.dump(rows, open(sys.argv[1], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(rows), 'imágenes;', sum(r['seguro'] for r in rows), 'con licencia segura')
