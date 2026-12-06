#!/usr/bin/env python3
"""EJ20-B · segunda pasada lenta (sin 429): originales/1600 px y autor de las piezas de Commons que faltan."""
import json, os, time, urllib.parse, urllib.request
OUT = '/tmp/pc/commons2'; os.makedirs(OUT, exist_ok=True)
UA = {'User-Agent': 'DocuVox-fabrica/1.0 (https://github.com/xvlerma; revision de archivo historico)'}
API = 'https://commons.wikimedia.org/w/api.php'
N = ['José Calvo Sotelo hablando en un mitin en el frontón Urumea (4 de 5) - Fondo Car-Kutxa Fototeka.jpg', 'Guardia de Asalto from Albacete.jpg',
     'General Emilio Mola.jpg', 'Antonio Goicoechea.png', 'Montaña barracks in Madrid, July 1936.jpg',
     'Mitin de José María Gil Robles, lider de la CEDA (Confederación Española de Derechas Autónomas), en las instalaciones de un frontón (2 de 7) - Fondo Marín-Kutxa Fototeka.jpg',
     'José Díaz.jpg', 'Dragon Rapide, Museo del Aire.jpg', 'Tumba del teniente Castillo, cementerio civil de Madrid.jpg',
     'Madrid - Monumento a José Calvo Sotelo (36069353925).jpg', 'Plano-nuevo-de-Madrid-1930-mapa.jpg', 'D. Santiago Casares Quiroga, Ministro de.jpg',
     'Madrid, February 1936 elections.jpg', 'Dolores Ibárruri 1936.jpg']
meta = {}
for i, n in enumerate(N):
    time.sleep(10)
    try:
        q = urllib.parse.urlencode(dict(action='query', titles='File:' + n, prop='imageinfo', iiprop='url|size|extmetadata', iiurlwidth=2400 if 'Plano' in n else 1600, format='json'))
        d = json.loads(urllib.request.urlopen(urllib.request.Request(API + '?' + q, headers=UA), timeout=60).read())
        p = list(d['query']['pages'].values())[0]; ii = p['imageinfo'][0]; m = ii.get('extmetadata', {})
        g = lambda k: str((m.get(k) or {}).get('value', ''))[:400]
        meta[f'{i:02d}'] = dict(file=n, page=ii.get('descriptionurl'), lic=g('LicenseShortName'), artist=g('Artist'), credit=g('Credit'), date=g('DateTimeOriginal'), desc=g('ImageDescription'))
        time.sleep(10)
        open(f'{OUT}/{i:02d}.jpg', 'wb').write(urllib.request.urlopen(urllib.request.Request(ii.get('thumburl') or ii['url'], headers=UA), timeout=120).read())
    except Exception as e: meta.setdefault(f'{i:02d}', dict(file=n))['error'] = str(e)[:200]
json.dump(meta, open(f'{OUT}/meta.json', 'w'), ensure_ascii=False, indent=1); print(json.dumps(meta, ensure_ascii=False)[:3000])
