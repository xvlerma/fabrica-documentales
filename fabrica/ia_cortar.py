#!/usr/bin/env python3
"""Corta tramos de un vídeo de Internet Archive. Uso: ia_cortar.py <jobdir> <ident> <mp4> nombre:ini:fin[,nombre:ini:fin...]
Guarda jobdir/archivo/ia/clips/<nombre>.mp4 (H.264 720p, audio AAC)."""
import sys, os, subprocess
job, ident, fn, cortes = sys.argv[1:5]
out = f'{job}/archivo/ia/clips'; os.makedirs(out, exist_ok=True)
url = f'https://archive.org/download/{ident}/' + fn.replace(' ', '%20')
subprocess.run(['curl', '-sL', '--retry', '5', '-o', '/tmp/v.mp4', url], check=True)
for c in cortes.split(','):
    n, a, b = c.split(':')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', a, '-to', b, '-i', '/tmp/v.mp4', '-vf', 'scale=-2:720', '-c:v', 'libx264', '-crf', '24', '-preset', 'veryfast', '-c:a', 'aac', '-b:a', '128k', f'{out}/{n}.mp4'], check=True)
    print(n, os.path.getsize(f'{out}/{n}.mp4'))
