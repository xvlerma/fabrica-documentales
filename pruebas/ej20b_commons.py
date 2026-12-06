#!/usr/bin/env python3
"""EJ20-B · baja miniaturas (1600 px) de los candidatos de Commons para revisión visual e identidad, y busca dos piezas más."""
import json, os, time, urllib.parse, urllib.request
OUT = '/tmp/pc/commons'; os.makedirs(OUT, exist_ok=True)
UA = {'User-Agent': 'DocuVox-fabrica/1.0 (revision de archivo)'}
API = 'https://commons.wikimedia.org/w/api.php'
def api(p):
    for k in range(5):
        time.sleep(2)
        try: return json.loads(urllib.request.urlopen(urllib.request.Request(API + '?' + urllib.parse.urlencode(dict(p, format='json')), headers=UA), timeout=60).read())
        except Exception as e:
            if '429' in str(e): time.sleep(20 * (k + 1)); continue
            return {}
    return {}
C = [o['archivo'] for o in json.load(open('jobs/calvosotelo/archivo_candidatos.json'))]
extra = []
for q in ('José Díaz Ramos', 'Jose Diaz PCE 1936', 'Dragon Rapide Museo del Aire', 'G-ACVR', 'Calvo Sotelo entierro 1936', 'Calvo Sotelo Cortes 1936'):
    d = api(dict(action='query', list='search', srsearch=q, srnamespace=6, srlimit=8))
    extra += [x['title'][5:] for x in d.get('query', {}).get('search', [])]
json.dump(extra, open(f'{OUT}/extra.json', 'w'), ensure_ascii=False, indent=1)
meta = {}
for i, n in enumerate(C + extra[:24]):
    d = api(dict(action='query', titles='File:' + n, prop='imageinfo', iiprop='url|size|extmetadata', iiurlwidth=1600))
    for p in d.get('query', {}).get('pages', {}).values():
        ii = (p.get('imageinfo') or [{}])[0]; u = ii.get('thumburl') or ii.get('url')
        if not u: continue
        m = ii.get('extmetadata') or {}
        meta[f'{i:02d}'] = dict(file=n, w=ii.get('width'), h=ii.get('height'), lic=(m.get('LicenseShortName') or {}).get('value'), desc=str((m.get('ImageDescription') or {}).get('value'))[:300], date=str((m.get('DateTimeOriginal') or {}).get('value'))[:60])
        try:
            time.sleep(2); open(f'{OUT}/{i:02d}.jpg', 'wb').write(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=90).read())
        except Exception as e: meta[f'{i:02d}']['error'] = str(e)
json.dump(meta, open(f'{OUT}/meta.json', 'w'), ensure_ascii=False, indent=1)
print(len(meta), 'piezas')
