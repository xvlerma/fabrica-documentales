#!/usr/bin/env python3
"""Ej13: descarga de Commons los archivos ELEGIDOS con su ficha (licencia, autor, fecha, descripción, hash).
Uso: ej13_bajar.py <dir_salida> < titulos (File:..., uno por línea; opcional '|ancho')."""
import sys, os, json, hashlib, html, re, time, subprocess, urllib.parse, urllib.request
API = 'https://commons.wikimedia.org/w/api.php'
UA = {'User-Agent': 'DocuVoxFabrica/1.0 (descarga de recursos elegidos; repo xvlerma/fabrica-documentales)'}
def get(url):
    for i in range(8):
        try: return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120).read()
        except urllib.error.HTTPError as e:
            if e.code != 429 or i == 7: raise
            time.sleep(15 * (i + 1))
def limpia(s): return html.unescape(re.sub(r'<[^>]+>', '', s or '')).strip()
out = sys.argv[1]; os.makedirs(out + '/media', exist_ok=True)
fichas = []
for n, line in enumerate([l.strip() for l in sys.stdin if l.strip()]):
    titulo, _, ancho = line.partition('|'); ancho = int(ancho or 1920)
    time.sleep(6)
    p = {'action': 'query', 'format': 'json', 'titles': titulo, 'prop': 'imageinfo', 'iiprop': 'url|size|mime|sha1|extmetadata', 'iiurlwidth': ancho}
    pg = list(json.loads(get(API + '?' + urllib.parse.urlencode(p)))['query']['pages'].values())[0]
    if 'imageinfo' not in pg: print('NO EXISTE', titulo); fichas.append({'n': n, 'titulo': titulo, 'error': 'no existe en Commons'}); continue
    ii = pg['imageinfo'][0]; em = ii.get('extmetadata', {}); g = lambda k: limpia((em.get(k) or {}).get('value'))
    es_video = ii['mime'].startswith(('video', 'application/ogg'))
    base = re.sub(r'[^A-Za-z0-9]+', '_', titulo[5:])[:40]
    if es_video:
        src = f'{out}/media/{n:02d}_{base}.ogv'; open(src, 'wb').write(get(ii['url']))
        dst = f'{out}/media/{n:02d}_{base}.mp4'
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', src, '-c:v', 'libx264', '-crf', '20', '-preset', 'fast', '-pix_fmt', 'yuv420p', '-c:a', 'aac', dst], check=True)
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', dst, '-vf', 'fps=1/10,scale=256:-1,tile=6x5', '-frames:v', '1', f'{out}/media/{n:02d}_{base}_hoja.jpg'])
        arch = dst
    else:
        arch = f'{out}/media/{n:02d}_{base}.jpg'; open(arch, 'wb').write(get(ii['thumburl']))
    fichas.append({'n': n, 'titulo': titulo, 'archivo': arch, 'sha256': hashlib.sha256(open(arch, 'rb').read()).hexdigest(), 'bytes': os.path.getsize(arch),
                   'pagina': ii['descriptionurl'], 'original': ii['url'], 'sha1_commons': ii.get('sha1'), 'ancho_original': ii['width'], 'alto_original': ii['height'],
                   'licencia': g('LicenseShortName'), 'autor': g('Artist'), 'fecha': g('DateTimeOriginal'), 'descripcion': g('ImageDescription'),
                   'credito': g('Credit'), 'categorias': g('Categories'), 'clase': 'vídeo' if es_video else 'fotografía'})
json.dump(fichas, open(out + '/fichas.json', 'w'), ensure_ascii=False, indent=1)
print('archivos', len(fichas))
