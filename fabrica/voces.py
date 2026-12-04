#!/usr/bin/env python3
"""Descarga UNA vez las voces de ElevenLabs al repo (jobs/<id>/voces/vNN.mp3) y apunta job.json a esas rutas.

Uso (lo lanza .github/workflows/voces.yml): VOCES="<n> <url>\n..." python3 fabrica/voces.py jobs/<id>
- Las URLs firmadas llegan por la entrada del workflow: NUNCA se guardan en el repo.
- Idempotente: una voz ya descargada y válida no se vuelve a pedir (sin créditos ni descargas duplicadas).
- Reintentos con espera creciente; validación MP3 (cabecera, tamaño, duración con ffprobe).
- Sale con código 1 si falta alguna voz (el workflow no toca job.json en ese caso).
"""
import os, sys, json, time, subprocess, urllib.request

def valida(p):
    try:
        if os.path.getsize(p) < 2000: return False
        h = open(p, 'rb').read(3)
        if not (h == b'ID3' or (h[0] == 0xFF and h[1] & 0xE0 == 0xE0)): return False
        d = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p],
                           capture_output=True, text=True).stdout.strip()
        return float(d or 0) > 0.3
    except Exception:
        return False

def baja(url, out, intentos=6):
    err = None
    for i in range(intentos):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'curl/8'}), timeout=60) as r:
                open(out + '.part', 'wb').write(r.read())
            os.replace(out + '.part', out)
            if valida(out): return None
            err = 'archivo no válido'
        except Exception as e:
            err = str(e)
            if getattr(e, 'code', 0) in (401, 403, 404, 410): return err  # firma caducada o mala: reintentar no sirve
        time.sleep(min(2 ** i, 30))
    return err

def main(jobdir):
    vd = os.path.join(jobdir, 'voces'); os.makedirs(vd, exist_ok=True)
    pares = [l.split(None, 1) for l in os.environ.get('VOCES', '').splitlines() if l.strip()]
    mapa, fallos = {}, []
    for n, url in pares:
        url = url.strip(); rel = f"{jobdir.rstrip('/')}/voces/v{int(n):02d}.mp3"
        if not valida(rel):
            e = baja(url, rel)
            if e: fallos.append((n, e)); print('FALLO', n, e); continue
        mapa[url] = rel; mapa[f'voz:{int(n):02d}'] = rel; print('ok', n, os.path.getsize(rel))
    jp = os.path.join(jobdir, 'job.json'); j = json.load(open(jp))
    cambios = 0
    def recorre(o):
        nonlocal cambios
        if isinstance(o, dict):
            for k, v in o.items():
                if isinstance(v, str) and v in mapa: o[k] = mapa[v]; cambios += 1
                else: recorre(v)
        elif isinstance(o, list):
            for x in o: recorre(x)
    recorre(j)
    restantes = json.dumps(j).count('elevenlabsusercontent.com') + json.dumps(j).count('"voz:')
    print(f'voces: {len(mapa)} ok, {len(fallos)} fallos, {cambios} rutas en job.json, URLs firmadas restantes: {restantes}')
    if fallos or restantes: sys.exit(1)
    j['rev'] = j.get('rev', 0) + 1 if isinstance(j.get('rev', 0), int) else 1
    json.dump(j, open(jp, 'w'), ensure_ascii=False, indent=1)

if __name__ == '__main__':
    main(sys.argv[1])
