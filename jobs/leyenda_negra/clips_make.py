# -*- coding: utf-8 -*-
"""Clips de movimiento propios (código propio) a partir de nuestras ilustraciones: cámara lenta + niebla/llama/polvo/agua.
Escribe video_ia/<clave>.mp4 (1920x1080, 25 fps, 6,4 s) y los registra en recursos.json['video_ia']."""
import json, os, re, subprocess, sys
import numpy as np
from PIL import Image, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
W, H, FPS, SECS = 1280, 720, 25, 6.4
R = json.load(open(os.path.join(HERE, 'recursos.json'))); MOT = json.load(open(os.path.join(HERE, 'video_planos.json')))
solo = sys.argv[1].split(',') if len(sys.argv) > 1 else list(MOT)
os.makedirs(os.path.join(HERE, 'video_ia'), exist_ok=True)

def noise(h, w, seed, blur):
    r = np.random.default_rng(seed).random((h, w)).astype(np.float32)
    im = Image.fromarray((r * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(blur))
    a = np.asarray(im, dtype=np.float32); a = (a - a.min()) / (a.max() - a.min() + 1e-6); return a

def make(key):
    src = os.path.join('..', '..', R['ai'][key]) if not os.path.isabs(R['ai'][key]) else R['ai'][key]
    img = Image.open(os.path.join(HERE, '..', '..', R['ai'][key])).convert('RGB')
    img = img.resize((int(W * 1.18), int(H * 1.18)), Image.LANCZOS)
    mv = MOT[key].lower(); seed = abs(hash(key)) % 9999
    fire = bool(re.search(r'flame|pyre|torch|fire|burning|candle', mv)); mist = bool(re.search(r'smoke|mist|fog|ash|cloud|dust', mv)) or not fire
    water = bool(re.search(r'wave|sea|water|bay|ship|harbour|rocking', mv))
    rr = np.random.default_rng(seed)
    N = int(FPS * SECS)
    base = np.asarray(img, dtype=np.float32)
    BW, BH = img.size
    m1 = noise(BH // 4, BW // 2, seed, 18); m2 = noise(BH // 5, BW // 2, seed + 1, 12)
    flick = noise(1, 400, seed + 2, 2)[0]
    spark = rr.random((70, 3)) * [W, H, 1]
    out = os.path.join(HERE, 'video_ia', key + '.mp4')
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-an',
                          '-vf', 'scale=1920:1080:flags=lanczos', '-c:v', 'libx264', '-crf', '27', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    dirx = 1 if seed % 2 else -1
    for f in range(N):
        t = f / (N - 1); e = t * t * (3 - 2 * t)
        z = 1.0 + 0.0 * t; cw, ch = W * (1.16 - 0.10 * e), H * (1.16 - 0.10 * e)
        cx = (BW - cw) * (0.5 + dirx * 0.30 * (e - 0.5)); cy = (BH - ch) * (0.5 - 0.20 * (e - 0.5))
        fr = np.asarray(img.crop((int(cx), int(cy), int(cx + cw), int(cy + ch))).resize((W, H), Image.BILINEAR), dtype=np.float32)
        if water:
            yy = np.arange(H)[:, None]; sh = (np.sin(yy / 11.0 + f * 0.25) * 3.0 * (yy / H)).astype(int)
            idx = (np.arange(W)[None, :] + sh) % W; fr = fr[np.arange(H)[:, None], idx]
        if fire:
            lum = fr[..., 0] - fr[..., 2]; mask = np.clip((lum - 40) / 120, 0, 1)[..., None]
            k = 1.0 + 0.30 * (flick[(f * 3) % 400] - 0.5) * 2 + 0.06 * np.sin(f * 0.9)
            fr = fr * (1 + mask * (k - 1)) + mask * 14 * (k - 1)
            L = np.zeros((H, W), np.float32)
            for i, (x, y, s) in enumerate(spark):
                yy2 = (y - f * (2.5 + 3 * s)) % H; xx = (x + np.sin(f / 14 + i) * 14) % W
                L[int(yy2) - 1:int(yy2) + 2, int(xx) - 1:int(xx) + 2] = 1
            fr += L[..., None] * np.array([255, 170, 60], np.float32) * 0.9
        if mist:
            ox = int((f * 1.2 * dirx) % (BW // 2)); a = np.roll(m1, ox, 1)[: BH // 4, : W // 2]
            a = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR), dtype=np.float32) / 255
            b = np.roll(m2, -int(f * 0.7), 1)[: BH // 5, : W // 2]
            b = np.asarray(Image.fromarray((b * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR), dtype=np.float32) / 255
            fog = ((a + b) / 2 - 0.35).clip(0, 1)[..., None] * 0.55
            fr = fr * (1 - fog * 0.5) + np.array([210, 190, 150], np.float32) * fog * 0.35
        fr = fr * (0.93 + 0.07 * np.sin(f / 3.0)) if fire else fr
        fr += np.random.default_rng(f + seed).normal(0, 1.6, (H, W, 1))
        p.stdin.write(np.clip(fr, 0, 255).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait()
    R.setdefault('video_ia', {})[key] = f'jobs/leyenda_negra/video_ia/{key}.mp4'
    print('OK', key, 'fire' if fire else '', 'mist' if mist else '', 'water' if water else '')

for k in solo:
    if k in R['ai']: make(k)
json.dump(R, open(os.path.join(HERE, 'recursos.json'), 'w'), ensure_ascii=False, indent=1)
