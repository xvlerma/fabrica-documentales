#!/usr/bin/env python3
"""Baja un vídeo de Internet Archive y lo transcribe con segmentos con tiempo (faster-whisper) para localizar un tema.
Uso: ia_transcribe.py <jobdir> <identifier> <archivo.mp4> -> jobdir/archivo/ia/<identifier>/transcript.json + hits.txt"""
import sys, os, json, subprocess, re
job, ident, fn = sys.argv[1:4]
out = f'{job}/archivo/ia/{ident}'; os.makedirs(out, exist_ok=True)
url = f'https://archive.org/download/{ident}/' + fn.replace(' ', '%20')
subprocess.run(['curl', '-sL', '--retry', '5', '-o', '/tmp/v.mp4', url], check=True)
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', '/tmp/v.mp4', '-vn', '-ac', '1', '-ar', '16000', '/tmp/a.wav'], check=True)
from faster_whisper import WhisperModel
m = WhisperModel('small', device='cpu', compute_type='int8')
import numpy as np
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', '/tmp/a.wav', '-f', 'f32le', '-ac', '1', '-ar', '16000', '-'], capture_output=True, check=True).stdout
audio = np.frombuffer(raw, dtype=np.float32)
segs, _ = m.transcribe(audio, language='es', vad_filter=True)
T = [dict(s=round(x.start, 1), e=round(x.end, 1), t=x.text.strip()) for x in segs]
json.dump(T, open(f'{out}/transcript.json', 'w'), ensure_ascii=False, indent=0)
rx = re.compile(r'rumasa|ruiz.?mateos|mateos|expropia|boyer', re.I)
open(f'{out}/hits.txt', 'w').write('\n'.join(f"{x['s']:7.1f} {x['t']}" for x in T if rx.search(x['t'])))
print(len(T), 'segmentos;', sum(1 for x in T if rx.search(x['t'])), 'coincidencias')
