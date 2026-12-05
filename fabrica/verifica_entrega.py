#!/usr/bin/env python3
"""Comprueba que el MP4 que se va a entregar es EXACTAMENTE el que declara el manifiesto de ESTA ejecución.
uso: verifica_entrega.py <carpeta> <id> --run <identificador de la ejecución actual>
Exige: entrega.json legible, estado OK, mismo id, mismo identificador de ejecución, nombre exacto <id>.mp4, tamaño y SHA-256 iguales.
Salida 0 = entrega válida; 1 = no se entrega el MP4 (solo diagnóstico)."""
import sys, os, json, hashlib, argparse
def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return h.hexdigest()
def sha_mdat(p):
    tam = os.path.getsize(p); pos = 0
    with open(p, 'rb') as f:
        while pos < tam:
            f.seek(pos); h = f.read(16)
            if len(h) < 8: break
            sz = int.from_bytes(h[:4], 'big'); t = h[4:8]; hd = 8
            if sz == 1: sz = int.from_bytes(h[8:16], 'big'); hd = 16
            if sz == 0: sz = tam - pos
            if t == b'mdat':
                f.seek(pos + hd); d = hashlib.sha256(); rest = sz - hd
                while rest > 0:
                    b = f.read(min(1 << 20, rest)); d.update(b); rest -= len(b)
                return d.hexdigest()
            pos += sz
    return None
def verifica(carpeta, jid, run):
    mot = []; man_p = os.path.join(carpeta, 'entrega.json')
    if not os.path.exists(man_p): return ['falta entrega.json: no hay manifiesto de entrega']
    try: man = json.load(open(man_p, encoding='utf-8'))
    except Exception as e: return [f'entrega.json ilegible: {e}']
    if man.get('estado') != 'OK': mot.append(f"entrega.json estado={man.get('estado')!r}, no 'OK'" + (f" ({str(man.get('motivo'))[:120]})" if man.get('motivo') else ''))
    if man.get('id') != jid: mot.append(f"el manifiesto es del documental {man.get('id')!r}, no de {jid!r}")
    if man.get('run') != run: mot.append(f"el manifiesto es de la ejecución {man.get('run')!r}, no de la actual {run!r} (manifiesto de una ejecución anterior)")
    nombre = f'{jid}.mp4'
    if man.get('mp4') != nombre: mot.append(f"el manifiesto declara el archivo {man.get('mp4')!r}, se esperaba {nombre!r}")
    mp4 = os.path.join(carpeta, nombre)
    if not os.path.exists(mp4): mot.append(f'no existe {nombre} en la carpeta de entrega'); return mot
    tam = os.path.getsize(mp4)
    if man.get('bytes') != tam: mot.append(f"tamaño distinto: manifiesto {man.get('bytes')} bytes, archivo {tam} bytes")
    h = sha(mp4)
    if man.get('sha256') != h:
        txt = f"SHA-256 distinto: manifiesto {str(man.get('sha256'))[:16]}…, archivo {h[:16]}…"
        if man.get('sha256_carga_mdat') and sha_mdat(mp4) == man['sha256_carga_mdat']: txt += ' (la carga de audio/vídeo mdat es idéntica: se reescribió el contenedor, no el contenido; igualmente NO es el archivo declarado)'
        mot.append(txt)
    return mot
if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('carpeta'); ap.add_argument('id'); ap.add_argument('--run', required=True); a = ap.parse_args()
    mot = verifica(a.carpeta, a.id, a.run)
    if mot:
        print('ENTREGA RECHAZADA: no se entrega el MP4 (solo diagnóstico); el último máster válido se conserva.'); [print('  ✗', m) for m in mot]; sys.exit(1)
    man = json.load(open(os.path.join(a.carpeta, 'entrega.json'), encoding='utf-8'))
    print(f"ENTREGA VÁLIDA: {a.id}.mp4 · {man['bytes']} bytes · sha256 {man['sha256']} · ejecución {man['run']}")
