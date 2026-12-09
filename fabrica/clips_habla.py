#!/usr/bin/env python3
"""Clips de VÍDEO HABLADO de terceros (YouTube), recortados por FRASE y no por segundos, con su audio.
Origen: jobs/<id>/archivo/origen/v_<video_id>.mp4 (los baja el usuario con jobs/<id>/descargar_clips.bat).
Uso: CLIPS='<json>' python3 fabrica/clips_habla.py jobs/<id>
JSON: [{"id": "<video_id>", "nombre": "...", "ini_frase": "primeras palabras", "fin_frase": "últimas palabras", "t0": 10, "t1": 60,
        "cola": 0.5, "medio": "...", "fecha": "AAAA-MM-DD"}]
t0/t1 = ventana aproximada (s) donde buscar. Se transcribe SOLO esa ventana con faster-whisper (palabra a palabra), se localiza
ini_frase y fin_frase y se corta desde el inicio de la primera palabra (-0,35 s) hasta el final de la última (+cola, por defecto 0,5 s):
nunca se corta una palabra ni antes del final de la frase. Sin frases, se corta t0..t1.
Salida: jobs/<id>/archivo/habla/<nombre>.mp4 (1920x1080, 25 fps, con audio), <nombre>.json (ficha), <nombre>.txt (lo que se oye, con tiempos)."""
import os, sys, json, re, subprocess, unicodedata
job = sys.argv[1]; D = f'{job}/archivo/habla'; os.makedirs(D, exist_ok=True)
items = json.loads(os.environ['CLIPS'])
def norm(s):
    s = unicodedata.normalize('NFD', s.lower()); s = ''.join(c for c in s if unicodedata.category(c) != 'Mn')
    return re.sub(r'[^a-z0-9 ]', '', s).strip()
def run(c, **k): return subprocess.run(c, capture_output=True, text=True, **k)
from faster_whisper import WhisperModel
M = WhisperModel('small', device='cpu', compute_type='int8')
cache = {}; mal = []
def seq(words, phrase, start=0):
    p = norm(phrase).split(); ws = [norm(w['w']) for w in words]
    for i in range(start, len(ws) - len(p) + 1):
        if all(ws[i + j] == p[j] for j in range(len(p))): return i, i + len(p) - 1
    # tolerancia: una palabra distinta
    for i in range(start, len(ws) - len(p) + 1):
        if sum(ws[i + j] == p[j] for j in range(len(p))) >= len(p) - 1: return i, i + len(p) - 1
    return None
for it in items:
    vid, name = it['id'], it['nombre']; out = f'{D}/{name}.mp4'
    if name not in cache:
        loc = f'{job}/archivo/origen/{name}.mp4'   # ventana del vídeo original (±30 s), descargado por el usuario con descargar_clips.bat
        if os.path.exists(loc):
            cache[name] = (loc, {}); print('origen local', loc)
        else:
            print('ERR sin origen local', loc, '(YouTube bloquea la descarga desde los servidores de GitHub)'); mal.append(name); continue
    tmp, meta = cache[name]
    t0, t1 = float(it.get('t0', 0)), float(it.get('t1', 0))
    if it.get('ini_frase') and it.get('fin_frase'):
        a, b = max(0, t0 - 25), t1 + 25
        import numpy as np
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(a), '-to', str(b), '-i', tmp, '-vn', '-f', 'f32le', '-ac', '1', '-ar', '16000', '-'], capture_output=True, check=True).stdout
        segs, _ = M.transcribe(np.frombuffer(raw, dtype=np.float32), language='es', vad_filter=False, word_timestamps=True)
        W = [dict(w=w.word.strip(), s=w.start + a, e=w.end + a) for s in segs for w in s.words]
        i0 = seq(W, it['ini_frase'])
        i1 = seq(W, it['fin_frase'], i0[1] if i0 else 0) if i0 else None
        # última aparición de la frase final dentro de la ventana
        if i0 and i1:
            j = i1
            while True:
                n = seq(W, it['fin_frase'], j[1] + 1)
                if not n or W[n[1]]['e'] > t1 + 6: break
                j = n
            i1 = j
        if not (i0 and i1):
            import os; os.makedirs(f'{job}/archivo/habla', exist_ok=True) if 'job' in globals() else None
            open(f'/tmp/{name}_full.txt','w').write('\n'.join(f"{w['s']-a:6.1f} {w['w']}" for w in W))
            print('FULL', name, ' '.join(f"[{w['s']-a:.1f}]{w['w']}" for w in W))
            print('ERR frase no encontrada', name, 'ini' if not i0 else 'fin', '| oído:', ' '.join(w['w'] for w in W)[:400]); mal.append(name); continue
        s = max(0, W[i0[0]]['s'] - 0.35); e = W[i1[1]]['e'] + float(it.get('cola', 0.5))
        oido = ' '.join(w['w'] for w in W[i0[0]:i1[1] + 1])
        tl = '\n'.join(f"{w['s'] - s:6.2f} {w['w']}" for w in W[i0[0]:] if w['s'] < e)
    else:
        s, e, oido, tl = t0, t1, '', ''
    run(['ffmpeg', '-y', '-v', 'error', '-ss', f'{s:.2f}', '-to', f'{e:.2f}', '-i', tmp, '-vf', 'scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2,fps=25,format=yuv420p',
         '-c:v', 'libx264', '-crf', '18', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', out])
    if not os.path.exists(out): mal.append(name); continue
    json.dump(dict(video_id=vid, url=f'https://www.youtube.com/watch?v={vid}', titulo=meta.get('title'), canal=meta.get('channel') or meta.get('uploader'),
                   fecha=it.get('fecha') or meta.get('upload_date'), medio=it.get('medio'), ini_s=round(s, 2), fin_s=round(e, 2), dur_s=round(e - s, 2),
                   oido=oido, licencia_youtube=meta.get('license'), autorizacion='uso autorizado por el creador (Joaquín), 9-12-2026, bajo su responsabilidad'),
              open(f'{D}/{name}.json', 'w'), ensure_ascii=False, indent=1)
    open(f'{D}/{name}.txt', 'w').write(oido + '\n\n' + tl)
    run(['ffmpeg', '-y', '-v', 'error', '-ss', str((e - s) / 2), '-i', out, '-frames:v', '1', '-vf', 'scale=640:-2', f'{D}/{name}.jpg'])
    print('ok', name, f'{s:.1f}-{e:.1f}', '|', oido[:160])
print('fallos', mal); sys.exit(1 if mal else 0)
