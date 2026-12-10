"""Trae la resolución del BOE (Tagus 2, Khons Sun Power) y la rasteriza en páginas JPG + bbox de palabras (a /tmp/pc)."""
import os, subprocess, urllib.request
os.makedirs('/tmp/pc/boe', exist_ok=True)
for ident, f in [('2024/10/05', 'BOE-A-2024-20150')]:
    u = f'https://www.boe.es/boe/dias/{ident}/pdfs/{f}.pdf'
    raw = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=60).read()
    p = f'/tmp/pc/boe/{f}.pdf'; open(p, 'wb').write(raw)
    subprocess.run(['pdftoppm', '-r', '150', '-jpeg', '-f', '1', '-l', '2', p, f'/tmp/pc/boe/{f}'], check=True)
    subprocess.run(['pdftotext', '-bbox-layout', '-f', '1', '-l', '1', p, f'/tmp/pc/boe/{f}_p1.html'], check=True)
    print('ok', f, len(raw))
