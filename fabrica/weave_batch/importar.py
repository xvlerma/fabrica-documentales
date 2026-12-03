#!/usr/bin/env python3
"""Importa a un job las imagenes generadas en lote por el workflow Text Iterator -> Flux Fast de Weave.

Uso: python3 fabrica/weave_batch/importar.py jobs/cortes <zip|carpeta> [--csv fabrica/weave_batch/pendientes_cortes.csv]
                                              [--orden nombre|fecha] [--parcial N] [--seco]
Regla de correspondencia (de mas a menos fiable):
  1) si el nombre del archivo contiene una clave del CSV (p. ej. u40_0), se usa esa clave;
  2) si no, por orden (--orden nombre: numeros del nombre; --orden fecha: mtime), SOLO si el numero de imagenes
     coincide con el del CSV (o con --parcial N: las N primeras filas). Si no coincide, aborta sin escribir nada.
Nunca asume que el orden de descarga es el del CSV sin comprobarlo: genera hojas de verificacion con la clave
y el inicio del prompt para revisarlas antes de dar el lote por bueno. No maneja URLs ni red."""
import argparse, csv, io, json, os, re, sys, zipfile
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import estilo
from PIL import Image, ImageDraw
EXT = ('.jpg', '.jpeg', '.png', '.webp')
ap = argparse.ArgumentParser()
ap.add_argument('job'); ap.add_argument('origen')
ap.add_argument('--csv', default=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pendientes_cortes.csv'))
ap.add_argument('--orden', choices=['nombre', 'fecha'], default='nombre')
ap.add_argument('--parcial', type=int); ap.add_argument('--saltar', type=int, default=0)  # ignora las N primeras por orden (p. ej. imagenes de prueba)
ap.add_argument('--seco', action='store_true')
a = ap.parse_args()
filas = list(csv.DictReader(open(a.csv, encoding='utf-8')))
claves = [f['clave'] for f in filas]; prompt = {f['clave']: f['prompt'] for f in filas}
# --- leer archivos (bytes en memoria) ---
arch = []   # (nombre, mtime, bytes)
if os.path.isdir(a.origen):
    for r, _, fs in os.walk(a.origen):
        for n in fs:
            if n.lower().endswith(EXT):
                p = os.path.join(r, n); arch.append((n, os.path.getmtime(p), open(p, 'rb').read()))
else:
    with zipfile.ZipFile(a.origen) as z:
        for i in z.infolist():
            if i.filename.lower().endswith(EXT) and not i.is_dir():
                arch.append((os.path.basename(i.filename), i.date_time, z.read(i)))
if not arch: sys.exit('No hay imagenes en el origen.')
# --- correspondencia ---
asign, modo = {}, ''
por_clave = {}
for n, m, b in arch:
    hit = [k for k in claves if re.search(r'(?<![0-9a-z])' + re.escape(k) + r'(?![0-9])', n)]
    if len(hit) == 1: por_clave[hit[0]] = (n, b)
if len(por_clave) == len(arch):
    asign = por_clave; modo = 'por nombre (clave en el archivo)'
else:
    objetivo = claves[:a.parcial] if a.parcial else claves
    if len(arch) - a.saltar != len(objetivo):
        sys.exit(f'ABORTO: {len(arch)} imagenes y {len(objetivo)} escenas esperadas. No escribo nada. '
                 f'Usa --parcial N si es un lote parcial, o renombra con la clave.')
    nums = lambda s: [int(x) for x in re.findall(r'\d+', s)]
    orden = sorted(arch, key=(lambda t: nums(t[0]) + [0]) if a.orden == 'nombre' else (lambda t: t[1]))[a.saltar:]
    asign = {k: (n, b) for k, (n, m, b) in zip(objetivo, orden)}; modo = f'por orden ({a.orden}), conteo verificado'
print('Correspondencia:', modo, '|', len(asign), 'imagenes')
if a.seco: [print(k, '<-', asign[k][0]) for k in asign]; sys.exit(0)
# --- escribir ---
rp = f'{a.job}/recursos.json'; R = json.load(open(rp)) if os.path.exists(rp) else {}
R.setdefault('ai', {}); os.makedirs(f'{a.job}/ai_free', exist_ok=True); malas = []
for k, (n, b) in asign.items():
    dst = f'{a.job}/ai_free/{k}.jpg'
    if os.path.exists(dst) and k in R['ai']: malas.append(f'{k}: ya existia, no se sobrescribe'); continue
    try:
        estilo.normaliza(b, dst)
        Image.open(dst).verify(); R['ai'][k] = dst
    except Exception as e: malas.append(f'{k}: {e}')
json.dump(R, open(rp, 'w'), ensure_ascii=False, indent=1)
pp = f'{a.job}/pendientes_ai.txt'
if os.path.exists(pp):
    keep = [l for l in open(pp).read().split() if l not in R['ai']]
    open(pp, 'w').write('\n'.join(keep) + ('\n' if keep else ''))
# --- hojas de verificacion (clave + inicio del prompt) ---
ks = list(asign); os.makedirs(f'{a.job}/verificacion_weave', exist_ok=True)
for s in range(0, len(ks), 12):
    lote = ks[s:s + 12]; hoja = Image.new('RGB', (4 * 480, 3 * 300), 'black'); d = ImageDraw.Draw(hoja)
    for i, k in enumerate(lote):
        try: im = Image.open(f'{a.job}/ai_free/{k}.jpg').resize((480, 270))
        except Exception: continue
        x, y = (i % 4) * 480, (i // 4) * 300; hoja.paste(im, (x, y))
        d.text((x + 4, y + 272), f'{k} {prompt[k][:62]}', fill='white')
    hoja.save(f'{a.job}/verificacion_weave/hoja_{s // 12 + 1:02d}.jpg', quality=80)
print('Importadas:', len(asign) - len([m for m in malas if 'ya existia' in m]), '| avisos:', len(malas))
print('\n'.join(malas[:20])); print('Revisa jobs/.../verificacion_weave/hoja_NN.jpg antes de dar el lote por bueno.')
