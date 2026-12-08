# -*- coding: utf-8 -*-
"""Convierte en imágenes (facsímiles) las páginas de documentos desclasificados del 23-F (Moncloa, acuerdo CM 24-2-2026, BOE-A-2026-4351).
Uso (en el runner): python3 fabrica/facsimiles_23f.py <carpeta_destino> <n,n,...>
Escribe <dest>/dNNN_pP.jpg (1600 px de ancho) y <dest>/dNNN_pP.json (ficha: fuente, URL, sha256, licencia/estatus, fecha de descarga)."""
import glob, hashlib, json, os, subprocess, sys, urllib.request, datetime
dest = sys.argv[1]; nums = [int(x) for x in sys.argv[2].split(',')]
os.makedirs(dest, exist_ok=True)
IDX = {}
for f in sorted(glob.glob('jobs/golpe23f/fuentes/moncloa/indice_*.json')):
    for d in json.load(open(f, encoding='utf-8'))['documentos']: IDX[d['n']] = d
UA = {'User-Agent': 'Mozilla/5.0 (DocuVox fabrica; investigacion historica)'}
for n in nums:
    d = IDX[n]; pdf = f'/tmp/d{n:03d}.pdf'
    b = urllib.request.urlopen(urllib.request.Request(d['url'], headers=UA), timeout=90).read(); open(pdf, 'wb').write(b)
    sha = hashlib.sha256(b).hexdigest()
    assert sha == d.get('sha256'), f'huella distinta en D{n}'
    subprocess.run(['pdftoppm', '-r', '150', '-scale-to-x', '1600', '-scale-to-y', '-1', '-jpeg', '-jpegopt', 'quality=82', pdf, f'/tmp/d{n:03d}'], check=True)
    for p in sorted(x for x in os.listdir('/tmp') if x.startswith(f'd{n:03d}-') and x.endswith('.jpg')):
        k = int(p.split('-')[1].split('.')[0]); name = f'd{n:03d}_p{k}'
        os.replace('/tmp/' + p, f'{dest}/{name}.jpg')
        json.dump({'fuente': 'La Moncloa · Documentos desclasificados 23-F', 'documento': n, 'pagina': k, 'titulo': d['titulo'], 'url': d['url'], 'sha256': sha,
                   'acuerdo': 'Consejo de Ministros 24-2-2026; BOE-A-2026-4351', 'licencia': 'Documento oficial desclasificado y publicado por el Gobierno de España (reutilización de información del sector público; sin derechos de terceros conocidos sobre el documento)',
                   'descargado': datetime.date.today().isoformat(), 'revisado': False, 'uso': 'OK'}, open(f'{dest}/{name}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('D', n, 'ok', flush=True)
