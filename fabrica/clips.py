#!/usr/bin/env python3
"""Descarga clips IA (salidas de Weave/Figma, URLs firmadas) a jobs/<id>/clips_ia/<nombre>.mp4, normalizados a 1920x1080 25 fps,
con un fotograma de control en clips_ia/_frames/<nombre>.jpg. Las URLs llegan por la entrada del workflow `clips`, nunca al repo.
Idempotente, con reintentos y validación (ffprobe: vídeo, duración > 2 s). Uso: CLIPS="<nombre> <url>\n..." python3 fabrica/clips.py jobs/<id>"""
import os, sys, subprocess, time, urllib.request
job = sys.argv[1]; d = f'{job}/clips_ia'; os.makedirs(f'{d}/_frames', exist_ok=True)
def dur(p):
    o = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'format=duration', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout.strip()
    try: return float(o)
    except Exception: return 0
mal = []
for l in os.environ.get('CLIPS', '').splitlines():
    if not l.strip(): continue
    n, u = l.split(None, 1); out = f'{d}/{n}.mp4'
    if os.path.exists(out) and dur(out) > 2: print('ya', n); continue
    for i in range(5):
        try:
            raw = urllib.request.urlopen(urllib.request.Request(u.strip(), headers={'User-Agent': 'Mozilla/5.0'}), timeout=120).read()
            open('/tmp/c.mp4', 'wb').write(raw)
            subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', '/tmp/c.mp4', '-an', '-vf', 'scale=1920:1080:flags=lanczos,fps=25,format=yuv420p',
                            '-c:v', 'libx264', '-crf', '19', '-preset', 'medium', out], check=True)
            if dur(out) > 2: break
        except Exception as e: err = str(e); time.sleep(2 ** i)
    if not (os.path.exists(out) and dur(out) > 2): mal.append(n); continue
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', str(dur(out) * .6), '-i', out, '-frames:v', '1', '-vf', 'scale=960:-2', f'{d}/_frames/{n}.jpg'])
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', out, '-frames:v', '1', '-vf', 'scale=320:-2', f'{d}/_frames/{n}_f0.jpg'])  # para emparejar con su imagen de origen
    print('ok', n, round(dur(out), 1))
print('fallos', mal); sys.exit(1 if mal else 0)
