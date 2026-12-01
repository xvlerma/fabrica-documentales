#!/usr/bin/env python3
"""Prueba si los modelos de vídeo de Cloudflare entran en la cuota gratuita.

No genera nada para un job: pide un clip corto a cada modelo y enseña la respuesta
tal cual. Lo que interesa es si contesta, si pide método de pago o si gasta neuronas.

Uso: python3 fabrica/pruebavideo.py [modelo1,modelo2]
"""
import json, os, sys, urllib.request, urllib.error

MODELOS = ['bytedance/seedance-2.0-mini', 'pixverse/v6', 'xai/grok-imagine-video',
           'google/veo-3-fast', 'pruna/p-video']
PROMPT = 'a calm empty harbour at dawn, muted blue palette, slow drifting fog'


def run(model, acc, tok):
    body = json.dumps({'model': model, 'input': {'prompt': PROMPT, 'duration': 5, 'aspect_ratio': '16:9'}}).encode()
    req = urllib.request.Request(f'https://api.cloudflare.com/client/v4/accounts/{acc}/ai/run',
                                 data=body, headers={'Content-Type': 'application/json', 'Authorization': f'Bearer {tok}'})
    try:
        with urllib.request.urlopen(req, timeout=180) as r:
            return r.status, r.read().decode('utf-8', 'replace')[:800]
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode('utf-8', 'replace')[:800]
    except Exception as e:
        return 0, repr(e)[:400]


def main():
    acc, tok = os.environ.get('CLOUDFLARE_ACCOUNT_ID'), os.environ.get('CLOUDFLARE_API_TOKEN')
    if not (acc and tok): sys.exit('faltan los secretos de Cloudflare')
    modelos = sys.argv[1].split(',') if len(sys.argv) > 1 and sys.argv[1] else MODELOS
    for m in modelos:
        code, txt = run(m, acc, tok)
        print(f'\n===== {m} -> HTTP {code}\n{txt}')


if __name__ == '__main__':
    main()
