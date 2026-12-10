#!/usr/bin/env python3
"""Baja imágenes IA (URLs firmadas de Weave, que llegan por la entrada del workflow, nunca al repo) a jobs/<id>/ai/<nombre>.jpg (1920x1080).
Uso: IMGS="<nombre> <url>\n..." python3 fabrica/imagenes_url.py jobs/<id>"""
import os, sys, io, urllib.request
from PIL import Image
PFX = 'https://blobs.figma.com/blobs/us/download/figma-alpha/img/'; FECHA = os.environ.get('FECHA', '20261210')
d = sys.argv[1] + '/ai'; os.makedirs(d, exist_ok=True); mal = []
for l in os.environ.get('IMGS', '').splitlines():
    if not l.strip(): continue
    n, u = l.split(None, 1)
    if not u.startswith('http'):  # formato compacto: <nombre> <ruta/sin/extension> <firma>
        ru, sg = u.split(); u = PFX + ru + '.png?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Credential=AKIAQ4GOSFWC64CZRK2R%2F' + FECHA + '%2Fus-west-2%2Fs3%2Faws4_request&X-Amz-Date=' + FECHA + 'T000000Z&X-Amz-Expires=604800&X-Amz-SignedHeaders=host&X-Amz-Signature=' + sg
    try:
        im = Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(u.strip(), headers={'User-Agent': 'Mozilla/5.0'}), timeout=60).read())).convert('RGB')
        w, h = im.size; t = 16 / 9
        if w / h > t: nw = int(h * t); im = im.crop(((w - nw) // 2, 0, (w - nw) // 2 + nw, h))
        else: nh = int(w / t); im = im.crop((0, (h - nh) // 2, w, (h - nh) // 2 + nh))
        im.resize((1920, 1080), Image.LANCZOS).save(f'{d}/{n}.jpg', quality=93); print('ok', n)
    except Exception as e: mal.append(n); print('FALLO', n, str(e)[:80])
sys.exit(1 if mal else 0)
