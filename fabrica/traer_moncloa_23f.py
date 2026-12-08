# -*- coding: utf-8 -*-
"""Descarga los PDF desclasificados del 23-F de la web oficial de La Moncloa (acuerdo CM 24-2-2026, BOE-A-2026-4351).
Uso (en el runner): python3 fabrica/traer_moncloa_23f.py <carpeta_destino> [ocr=true|false]
Escribe: indice.json (título, URL, sha256, bytes, páginas, texto?) y texto/<n>.txt. Los PDF NO se versionan (solo los que se usen, con ficha)."""
import os
os.environ['OMP_THREAD_LIMIT']='1'
import hashlib, html, json, os, re, subprocess, sys, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor

PAGE = 'https://www.lamoncloa.gob.es/consejodeministros/paginas/desclasificacion-documentos-23f.aspx'
dest = sys.argv[1]; ocr = (sys.argv[2] if len(sys.argv) > 2 else 'true') == 'true'
DESDE = int(sys.argv[3]) if len(sys.argv) > 3 else 1; HASTA = int(sys.argv[4]) if len(sys.argv) > 4 else 10**6
os.makedirs(dest + '/texto', exist_ok=True); os.makedirs('/tmp/pdf23f', exist_ok=True)
UA = {'User-Agent': 'Mozilla/5.0 (DocuVox fabrica; investigacion historica)'}
def get(u): return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60).read()

page = get(PAGE).decode('utf-8', 'replace')
items, seen = [], set()
for m in re.finditer(r'<a[^>]+href="([^"]+\.pdf)"[^>]*>(.*?)</a>', page, re.S | re.I):
    u = urllib.parse.urljoin(PAGE, html.unescape(m.group(1)))
    t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', m.group(2)))).strip()
    if u in seen: continue
    seen.add(u); items.append({'n': len(items) + 1, 'titulo': t, 'url': u})
print('PDF en la página:', len(items), flush=True)
items = [i for i in items if DESDE <= i['n'] <= HASTA]

def proc(it):
    n = it['n']; f = f'/tmp/pdf23f/{n:03d}.pdf'
    try:
        b = get(it['url']); open(f, 'wb').write(b)
        it['sha256'] = hashlib.sha256(b).hexdigest(); it['bytes'] = len(b)
        info = subprocess.run(['pdfinfo', f], capture_output=True, text=True).stdout
        mp = re.search(r'Pages:\s+(\d+)', info); it['paginas'] = int(mp.group(1)) if mp else None
        txt = subprocess.run(['pdftotext', '-layout', f, '-'], capture_output=True, text=True).stdout
        it['texto'] = 'nativo'
        if len(re.sub(r'\s', '', txt)) < 80 * max(1, (it['paginas'] or 1)) * 0.3 and ocr:
            subprocess.run(['pdftoppm', '-r', '150', '-png', f, f'/tmp/pdf23f/{n:03d}p'], check=False)
            parts = []
            for p in sorted(x for x in os.listdir('/tmp/pdf23f') if x.startswith(f'{n:03d}p') and x.endswith('.png')):
                r = subprocess.run(['tesseract', '/tmp/pdf23f/' + p, '-', '-l', 'spa', '--psm', '6'], capture_output=True, text=True)
                parts.append(r.stdout); os.remove('/tmp/pdf23f/' + p)
            txt = '\n\f'.join(parts); it['texto'] = 'ocr'
        elif len(re.sub(r'\s', '', txt)) < 40: it['texto'] = 'sin_texto'
        open(f'{dest}/texto/{n:03d}.txt', 'w', encoding='utf-8').write(txt)
        it['caracteres'] = len(txt)
    except Exception as e:
        it['error'] = str(e)[:200]
    finally:
        if os.path.exists(f): os.remove(f)
    print(n, it.get('texto'), it.get('paginas'), it.get('bytes'), it.get('error',''), flush=True)
    return it

with ThreadPoolExecutor(4) as ex: res = list(ex.map(proc, items))
json.dump({'fuente': PAGE, 'acuerdo': 'Consejo de Ministros 24-2-2026; BOE-A-2026-4351', 'documentos': res},
          open(f'{dest}/indice_{DESDE:03d}_{min(HASTA,len(res)+DESDE-1):03d}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('OK', sum(1 for r in res if 'error' not in r), 'errores', sum(1 for r in res if 'error' in r))
