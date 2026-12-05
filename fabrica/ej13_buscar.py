#!/usr/bin/env python3
"""Ej13: busca en Wikimedia Commons con ficha verificable (licencia, autor, fecha, descripción) y guarda miniaturas.
Uso: ej13_buscar.py <dir_salida> < consultas (una por línea). Solo lectura de Commons; no baja originales."""
import time, sys, os, json, urllib.parse, urllib.request, re, html
API = 'https://commons.wikimedia.org/w/api.php'
UA = {'User-Agent': 'DocuVoxFabrica/1.0 (investigacion de recursos; contacto: repo xvlerma/fabrica-documentales)'}
def get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40).read()
def limpia(s):
    return html.unescape(re.sub(r'<[^>]+>', '', s or '')).strip()
out = sys.argv[1]; os.makedirs(out + '/thumbs', exist_ok=True)
res = {}
for qi, q in enumerate([l.strip() for l in sys.stdin if l.strip()]):
    vid = q.startswith('video:'); qq = q[6:] if vid else q
    p = {'action': 'query', 'format': 'json', 'generator': 'search', 'gsrsearch': qq + (' filetype:video' if vid else ' filetype:bitmap'), 'gsrnamespace': 6,
         'gsrlimit': 14, 'prop': 'imageinfo', 'iiprop': 'url|size|mime|extmetadata', 'iiurlwidth': 480,
         'iiextmetadatafilter': 'LicenseShortName|Artist|DateTimeOriginal|ImageDescription|Credit|Categories|UsageTerms|Copyrighted'}
    time.sleep(2.5)
    try:
        j = json.loads(get(API + '?' + urllib.parse.urlencode(p)))
    except Exception as e:
        res[q] = {'error': str(e)}; continue
    items = []
    for pg in sorted(j.get('query', {}).get('pages', {}).values(), key=lambda x: x.get('index', 0)):
        ii = (pg.get('imageinfo') or [{}])[0]; em = ii.get('extmetadata', {})
        g = lambda k: limpia((em.get(k) or {}).get('value'))
        n = len(items); fn = f'{out}/thumbs/q{qi:02d}_{n:02d}.jpg'
        try:
            open(fn, 'wb').write(get(ii['thumburl']))
        except Exception as e:
            fn = None
        items.append({'idx': n, 'titulo': pg['title'], 'pagina': ii.get('descriptionurl'), 'original': ii.get('url'),
                      'duracion': ii.get('duration'), 'w': ii.get('width'), 'h': ii.get('height'), 'licencia': g('LicenseShortName'), 'autor': g('Artist')[:120],
                      'fecha': g('DateTimeOriginal')[:40], 'descripcion': g('ImageDescription')[:300], 'credito': g('Credit')[:120],
                      'categorias': g('Categories')[:240], 'miniatura': fn})
    res[q] = items
json.dump(res, open(out + '/busqueda.json', 'w'), ensure_ascii=False, indent=1)
try:
    from PIL import Image, ImageDraw
    for qi, (q, items) in enumerate(res.items()):
        if not isinstance(items, list): continue
        W, H = 300, 200; cols = 5; rows = max(1, (len(items) + cols - 1) // cols)
        im = Image.new('RGB', (W * cols, H * rows), 'black')
        for it in items:
            if not it['miniatura']: continue
            try:
                a = Image.open(it['miniatura']).convert('RGB'); a.thumbnail((W, H - 16))
                x, y = (it['idx'] % cols) * W, (it['idx'] // cols) * H
                im.paste(a, (x, y)); d = ImageDraw.Draw(im)
                d.rectangle([x, y + H - 18, x + W, y + H], fill='black'); d.text((x + 3, y + H - 16), f"{qi:02d}.{it['idx']:02d} {it['licencia'][:26]}", fill='yellow')
            except Exception: pass
        im.save(f'{out}/hoja_q{qi:02d}.jpg', quality=70)
except Exception as e:
    print('sin hojas:', e)
print('consultas', len(res))
