#!/usr/bin/env python3
"""EJ21 · trae a disco las imágenes de Commons de archivo/lista.json {nombre: 'File:Título'} (max 2400 px) con su ficha (licencia, autor, página, fecha).
Uso: python3 jobs/ej21/traer_archivo.py   (desde la raíz del repo)"""
import sys, os, json, re, urllib.parse
sys.path.insert(0, 'fabrica')
import sources as S
from PIL import Image
D = 'jobs/ej21/archivo'; IMG = D + '/img'; os.makedirs(IMG, exist_ok=True)
L = json.load(open(D + '/lista.json'))
def clean(x): return re.sub(r'\s+', ' ', re.sub('<[^>]+>', '', x or '')).strip()
ok, mal = 0, []
for nombre, titulo in L.items():
    dst = f'{IMG}/{nombre}.jpg'
    if os.path.exists(dst): continue
    try:
        j = S._json('https://commons.wikimedia.org/w/api.php?format=json&action=query&prop=imageinfo&iiprop=url|size|extmetadata|mime&iiurlwidth=2400&titles=' + urllib.parse.quote(titulo))
        p = list(j['query']['pages'].values())[0]; ii = p['imageinfo'][0]; m = ii.get('extmetadata', {})
        url = ii.get('thumburl') or ii['url']
        raw = S.download(url, '.jpg')
        Image.open(raw).convert('RGB').save(dst, quality=92)
        ficha = {'title': titulo[5:], 'credit': clean(m.get('Credit', {}).get('value')) or clean(m.get('Artist', {}).get('value')),
                 'autor': clean(m.get('Artist', {}).get('value')), 'license': clean(m.get('LicenseShortName', {}).get('value')),
                 'fuente': 'commons', 'page': ii.get('descriptionurl'), 'url_original': ii['url'],
                 'obra': clean(m.get('ImageDescription', {}).get('value'))[:400], 'fecha_obra': clean(m.get('DateTimeOriginal', {}).get('value')),
                 'fecha_consulta': '2026-12-07', 'revisado': False}
        json.dump(ficha, open(f'{IMG}/{nombre}.json', 'w'), ensure_ascii=False, indent=1); ok += 1
    except Exception as e: mal.append(f'{nombre} {e}')
print('descargadas', ok, 'fallos', len(mal)); print('\n'.join(mal))
# hoja de contacto
from PIL import ImageDraw
fs = sorted(f for f in os.listdir(IMG) if f.endswith('.jpg') and not f.startswith('hoja'))
for h in range(0, len(fs), 12):
    sheet = Image.new('RGB', (4 * 400, 3 * 330), 'white'); d = ImageDraw.Draw(sheet)
    for i, f in enumerate(fs[h:h + 12]):
        im = Image.open(f'{IMG}/{f}'); im.thumbnail((390, 300)); x, y = (i % 4) * 400, (i // 4) * 330
        sheet.paste(im, (x + 5, y + 5)); d.text((x + 5, y + 308), f[:55], fill='black')
    sheet.save(f'{D}/hoja_{h // 12 + 1:02d}.jpg', quality=85)
