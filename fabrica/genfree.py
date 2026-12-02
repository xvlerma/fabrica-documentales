#!/usr/bin/env python3
"""Genera las ilustraciones que faltan probando proveedores gratuitos por orden.

Uso: python3 fabrica/genfree.py jobs/<id> [--max N] [--solo clave1,clave2]

- Lee jobs/<id>/aprompts.json (clave -> prompt) y jobs/<id>/recursos.json (["ai"]).
- Para cada clave sin imagen prueba, por orden, los proveedores cuyo secreto exista:
    1. Cloudflare Workers AI (FLUX.1 schnell)   CLOUDFLARE_ACCOUNT_ID + CLOUDFLARE_API_TOKEN
    2. Together AI (FLUX.1 schnell)             TOGETHER_API_KEY
    3. Google Gemini (Nano Banana)              GEMINI_API_KEY
- Si un proveedor responde con cuota agotada (429/402/403 de cuota) se salta para el resto
  de la ejecución y se pasa al siguiente.
- Guarda jobs/<id>/ai_free/<clave>.jpg y apunta la ruta relativa en recursos.json["ai"].
- Lo que ningún proveedor consiga queda en jobs/<id>/pendientes_ai.txt (para Weave).
"""
import base64, io, json, os, sys, time
import urllib.request, urllib.error

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import estilo

W, H = estilo.W, estilo.H
PROVIDERS = []  # (nombre, funcion)


class Quota(Exception):
    pass


def _post(url, body, headers, timeout=120):
    req = urllib.request.Request(url, data=json.dumps(body).encode(), headers={'Content-Type': 'application/json', **headers})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        txt = e.read().decode('utf-8', 'replace')[:400]
        if e.code in (402, 429) or 'quota' in txt.lower() or 'neuron' in txt.lower() or 'rate limit' in txt.lower():
            raise Quota(f'{e.code} {txt}')
        raise RuntimeError(f'{e.code} {txt}')


def _find_b64(o):
    """Busca la cadena base64 más larga dentro de una respuesta JSON."""
    best = ''
    if isinstance(o, dict):
        for v in o.values():
            c = _find_b64(v)
            if len(c) > len(best): best = c
    elif isinstance(o, list):
        for v in o:
            c = _find_b64(v)
            if len(c) > len(best): best = c
    elif isinstance(o, str) and len(o) > 5000:
        best = o
    return best


REFUERZO = estilo.SUFIJO


def cloudflare(prompt, seed=None):
    prompt = prompt + REFUERZO
    acc, tok = os.environ['CLOUDFLARE_ACCOUNT_ID'], os.environ['CLOUDFLARE_API_TOKEN']
    r = _post(f'https://api.cloudflare.com/client/v4/accounts/{acc}/ai/run/@cf/black-forest-labs/flux-1-schnell',
              dict(prompt=prompt[:2000], steps=8), {'Authorization': f'Bearer {tok}'})
    if not r.get('success', True): raise RuntimeError(str(r.get('errors'))[:300])
    return base64.b64decode(_find_b64(r))


def zerogpu(prompt):
    """FLUX.1 schnell en un Space de Hugging Face con ZeroGPU (5 min de GPU al día)."""
    from gradio_client import Client
    space = os.environ.get('HF_IMG_SPACE') or 'black-forest-labs/FLUX.1-schnell'
    c = Client(space, token=os.environ["HF_TOKEN"])
    res = c.predict(prompt=prompt + REFUERZO, seed=0, randomize_seed=True,
                    width=W, height=H, num_inference_steps=4, api_name='/infer')
    ruta = res[0] if isinstance(res, (list, tuple)) else res
    if isinstance(ruta, dict): ruta = ruta.get('path') or ruta.get('url')
    if isinstance(ruta, str) and ruta.startswith('http'):
        import urllib.request as u
        return u.urlopen(ruta, timeout=120).read()
    return open(ruta, 'rb').read()


def replicate(prompt):
    """FLUX schnell en Replicate. Prefer: wait devuelve la imagen en la misma llamada."""
    modelo = os.environ.get('REPLICATE_IMG_MODEL') or 'black-forest-labs/flux-schnell'
    r = _post(f'https://api.replicate.com/v1/models/{modelo}/predictions',
              {'input': {'prompt': prompt + REFUERZO, 'aspect_ratio': '16:9',
                         'num_outputs': 1, 'output_format': 'jpg', 'go_fast': True}},
              {'Authorization': 'Bearer ' + os.environ['REPLICATE_API_TOKEN'], 'Prefer': 'wait'})
    o = r.get('output')
    u = (o[0] if isinstance(o, list) and o else o) if o else None
    if not isinstance(u, str) or not u.startswith('http'):
        raise RuntimeError(str(r)[:300])
    import urllib.request as ur
    return ur.urlopen(u, timeout=180).read()


WS_MODELOS = ['wavespeed-ai/flux-schnell', 'wavespeed-ai/flux-dev', 'wavespeed-ai/z-image/turbo']


def wavespeed(prompt):
    """Imagen en WaveSpeed. API asincrona: devuelve un id y se sondea el resultado."""
    tok = os.environ['WAVESPEED_API_KEY']
    forzado = os.environ.get('WAVESPEED_IMG_MODEL')
    ultimo = None
    for modelo in ([forzado] if forzado else WS_MODELOS):
        try:
            r = _post(f'https://api.wavespeed.ai/api/v3/{modelo}',
                      {'prompt': (prompt + REFUERZO)[:1800], 'size': f'{W}*{H}'},
                      {'Authorization': f'Bearer {tok}'})
        except Exception as e:
            ultimo = f'{modelo}: {e}'; continue
        d = r.get('data') or r
        rid = d.get('id')
        if not rid: ultimo = f'{modelo}: sin id {str(r)[:120]}'; continue
        for _ in range(45):
            time.sleep(3)
            req = urllib.request.Request(f'https://api.wavespeed.ai/api/v3/predictions/{rid}/result',
                                         headers={'Authorization': f'Bearer {tok}'})
            with urllib.request.urlopen(req, timeout=60) as resp:
                pr = json.loads(resp.read()); pd = pr.get('data') or pr
            est = pd.get('status')
            if est == 'completed':
                outs = pd.get('outputs') or []
                u = outs[0] if outs and isinstance(outs[0], str) else (outs[0] or {}).get('url') if outs else None
                if not u: break
                return urllib.request.urlopen(u, timeout=180).read()
            if est == 'failed':
                ultimo = f'{modelo}: {str(pd.get("error"))[:120]}'; break
        else:
            ultimo = f'{modelo}: espera agotada'
    raise RuntimeError(ultimo or 'ningun modelo de WaveSpeed respondio')


def together(prompt):
    model = os.environ.get('TOGETHER_MODEL', 'black-forest-labs/FLUX.1-schnell-Free')
    r = _post('https://api.together.xyz/v1/images/generations',
              {'model': model, 'prompt': prompt, 'width': W, 'height': H, 'steps': 4, 'n': 1, 'response_format': 'b64_json'},
              {'Authorization': 'Bearer ' + os.environ['TOGETHER_API_KEY']})
    return base64.b64decode(_find_b64(r))


def gemini(prompt):
    model = os.environ.get('GEMINI_MODEL') or 'gemini-nano-banana-2.1'
    r = _post('https://generativelanguage.googleapis.com/v1beta/interactions',
              {'model': model, 'input': prompt, 'response_format': {'type': 'image', 'aspect_ratio': '16:9'}},
              {'x-goog-api-key': os.environ['GEMINI_API_KEY']})
    return base64.b64decode(_find_b64(r))


if os.environ.get('CLOUDFLARE_ACCOUNT_ID') and os.environ.get('CLOUDFLARE_API_TOKEN'): PROVIDERS.append(('cloudflare', cloudflare))
if os.environ.get('HF_TOKEN'): PROVIDERS.append(('zerogpu', zerogpu))
if os.environ.get('REPLICATE_API_TOKEN'): PROVIDERS.append(('replicate', replicate))
if os.environ.get('WAVESPEED_API_KEY'): PROVIDERS.append(('wavespeed', wavespeed))
if os.environ.get('TOGETHER_API_KEY'): PROVIDERS.append(('together', together))
if os.environ.get('GEMINI_API_KEY'): PROVIDERS.append(('gemini', gemini))


def to_16x9(raw, out):  # conservado por compatibilidad; delega en estilo.normaliza
    return estilo.normaliza(raw, out)


def _viejo_to_16x9(raw, out):
    im = Image.open(io.BytesIO(raw)).convert('RGB')
    w, h = im.size
    # recorte centrado a 16:9 (FLUX schnell en Cloudflare puede devolver cuadrado)
    tw = w; th = int(round(w * 9 / 16))
    if th > h: th = h; tw = int(round(h * 16 / 9))
    x, y = (w - tw) // 2, (h - th) // 2
    im = im.crop((x, y, x + tw, y + th)).resize((W, H), Image.LANCZOS)
    im.save(out, quality=94)
    return (w, h)


def main():
    job = sys.argv[1].rstrip('/')
    global REFUERZO
    if os.path.exists(os.path.join(job, 'estilo.json')): REFUERZO = ''  # el prompt del job ya lleva su propio estilo (aprompts.json)
    mx = int(sys.argv[sys.argv.index('--max') + 1]) if '--max' in sys.argv else 10 ** 6
    solo = sys.argv[sys.argv.index('--solo') + 1].split(',') if '--solo' in sys.argv else None
    prov = sys.argv[sys.argv.index('--prov') + 1] if '--prov' in sys.argv else 'cloudflare'
    nvar = int(sys.argv[sys.argv.index('--variantes') + 1]) if '--variantes' in sys.argv else 0
    rp, pp = os.path.join(job, 'recursos.json'), os.path.join(job, 'aprompts.json')
    R, P = json.load(open(rp)), json.load(open(pp))
    mp = os.path.join(job, 'aprompts_manual.json')
    if os.path.exists(mp): P.update(json.load(open(mp)))  # prompts revisados a mano
    ai = R.setdefault('ai', {})
    fup = os.path.join(job, 'ai_fuentes.json')
    FU = json.load(open(fup)) if os.path.exists(fup) else {}
    os.makedirs(os.path.join(job, 'ai_free'), exist_ok=True)
    if not PROVIDERS:
        sys.exit('No hay ningún secreto de proveedor configurado.')
    print('proveedores:', [n for n, _ in PROVIDERS])
    if nvar:  # candidatas para revisión: no tocan recursos.json
        os.makedirs(os.path.join(job, 'ai_free', 'cand'), exist_ok=True)
        for key in (solo or [k for k in P if k not in ai]):
            for v in range(1, nvar + 1):
                try:
                    raw = {'cloudflare': cloudflare, 'zerogpu': zerogpu, 'replicate': replicate, 'wavespeed': wavespeed, 'together': together, 'gemini': gemini}[prov](P[key])
                    to_16x9(raw, os.path.join(job, 'ai_free', 'cand', f'{key}_{prov[:2]}{v}.jpg')); print('cand', prov, key, v)
                except Exception as e:
                    print('FALLO cand', key, v, e)
        return
    dead = set(); hechas = 0
    for key, prompt in P.items():
        if key in ai or (solo and key not in solo): continue
        if hechas >= mx: break
        ok = False
        for name, fn in PROVIDERS:
            if name in dead: continue
            try:
                raw = fn(prompt)
                out = os.path.join(job, 'ai_free', key + '.jpg')
                dims = to_16x9(raw, out)
                ai[key] = out.replace(os.sep, '/')
                FU[key] = name; json.dump(FU, open(fup, 'w'), ensure_ascii=False, indent=1)
                print(f'OK  {key} <- {name} (origen {dims[0]}x{dims[1]})'); ok = True; hechas += 1
                break
            except Quota as e:
                print(f'CUOTA {name}: {e}'); dead.add(name)
            except Exception as e:
                print(f'FALLO {key} con {name}: {e}')
            time.sleep(1)
        if not ok and len(dead) == len(PROVIDERS):
            print('Todos los proveedores sin cuota; paro.'); break
        json.dump(R, open(rp, 'w'), ensure_ascii=False, indent=1)
    falt = [k for k in P if k not in ai]
    open(os.path.join(job, 'pendientes_ai.txt'), 'w').write('\n'.join(falt) + ('\n' if falt else ''))
    print(f'generadas {hechas}; pendientes {len(falt)}')


if __name__ == '__main__':
    main()
