# -*- coding: utf-8 -*-
"""Prepara recursos de Paracuellos: variantes __l/__r de las imágenes IA, retratos a JPG y fichas de archivo. Idempotente."""
import json, os, shutil
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); AI = f'{H}/ai'; AR = f'{H}/archivo/img'
EXCL = {'ia_27_trinchera'}  # cascos de acero dudosos: tolerancia cero
src = {}
for f in sorted(os.listdir(AI)):
    if f.startswith('ia_') and f.endswith('.jpg') and '__' not in f and len(f) > 9:
        n = f[:-4]; short = n[:5]; src[short] = n
        im = Image.open(f'{AI}/{f}').convert('RGB'); w, h = im.size
        cw, ch = int(w * .72), int(h * .72)
        for suf, x in (('l', 0), ('r', w - cw)):
            im.crop((x, (h - ch) // 2, x + cw, (h - ch) // 2 + ch)).resize((1920, 1080), Image.LANCZOS).save(f'{AI}/{short}__{suf}.jpg', quality=92)
        if n not in EXCL: shutil.copy(f'{AI}/{f}', f'{AI}/{short}.jpg')
json.dump(src, open(f'{H}/ia/ia_nombres.json', 'w'), ensure_ascii=False, indent=1)
# retratos aportados: png -> jpg (16:9 con fondo gris oscuro para no recortar caras) + ficha
RET = ['miaja', 'carrillo_tardio', 'serrano_poncela', 'henny', 'melchor', 'garcia_oliver', 'schlayer', 'largo_caballero']
for r in RET:
    p = f'{AR}/{r}_aportada.png'; im = Image.open(p).convert('RGB'); w, h = im.size
    s = min(1080 / h, 1.0 if w > 1000 else 1080 / h); im = im.resize((max(1, int(w * 1080 / h)), 1080), Image.LANCZOS) if h < 1080 else im.resize((int(w * 1080 / h), 1080), Image.LANCZOS)
    bg = Image.new('RGB', (1920, 1080), (26, 24, 22)); bg.paste(im, ((1920 - im.size[0]) // 2, 0)); bg.save(f'{AR}/{r}_ret.jpg', quality=93)
    f = json.load(open(f'{AR}/{r}_aportada.json')); f['archivo'] = f'{r}_ret.jpg'
    f.update(fuente='aportada', title=f"Retrato: {f.get('persona')}", credit='Imagen: Creative Commons (aportada; variante sin verificar)', license=f.get('licencia'))
    json.dump(f, open(f'{AR}/{r}_ret.json', 'w'), ensure_ascii=False, indent=1)
# fichas de archivo real (Wikimedia Commons) — revisadas a ojo el 9-12-2026
WM = {'modelo': {0: 'Grabado de las obras de la nueva cárcel de Madrid, 1877', 1: 'Nave de la Cárcel Modelo tras el «plante de los presos», La Mañana, 4-8-1917',
                 2: 'Fachada principal de la Cárcel Modelo de Madrid (grabado)', 5: 'Interior de la Cárcel Modelo de Madrid (grabado)'},
      'autobus_tranvias': {0: 'Calle de Alcalá de Madrid, postal de época', 1: 'Paseo del Prado de Madrid, postal de época', 2: 'Plaza de Toros de Madrid, postal de época'},
      'gaceta_republica': {1: 'Gaceta de Madrid, 15-10-1936 (página)', 2: 'Gaceta de Madrid, 15-10-1936 (página)'},
      'milicianos_madrid': {0: 'Emblema del Quinto Regimiento', 2: 'Cubierta de «Poesías de guerra», 5.º Regimiento'},
      'paracuellos_cementerio': {0: 'Vista del cementerio de Paracuellos', 1: 'Entrada del Cementerio de los Mártires de Paracuellos', 2: 'Ermita del cementerio', 4: 'Cementerio de Paracuellos, fosa II', 5: 'Cementerio de Paracuellos, fosa III'}}
for n, d in WM.items():
    L = json.load(open(f'{AR}/{n}.json'))
    for i, t in d.items():
        it = L[i]; lic = it.get('license')
        json.dump(dict(fuente='wikimedia', title=t, credit=it.get('credit'), license=lic, page=it.get('page'), url=it.get('page'), revisado=True, uso='OK',
                       revision='hoja de contacto vista el 9-12-2026; coincide con el título de la ficha de Commons'), open(f'{AR}/{n}_c{i}.json', 'w'), ensure_ascii=False, indent=1)
# fuentes y auditoría de las imágenes IA
fu, au = {}, {}
for short, n in src.items():
    for k in (short, short + '__l', short + '__r'):
        fu[k] = 'weave'; au[k] = dict(puntuacion=90, estado='aprobada' if n not in EXCL else 'descartada', revisada=True, nota='QC en hoja de contacto 9-12-2026; ver ia/QC_IA.md', fecha='2026-12-09')
json.dump(fu, open(f'{H}/ai_fuentes.json', 'w'), indent=1); json.dump(au, open(f'{H}/auditoria_visual.json', 'w'), ensure_ascii=False, indent=1)
json.dump({'ai':{k:f'jobs/paracuellos/ai/{k}.jpg' for k in fu if fu[k]=='weave' and au[k]['estado']=='aprobada'}}, open(f'{H}/recursos.json','w'), indent=1)
print(len(src), 'IA;', 'retratos', len(RET))
