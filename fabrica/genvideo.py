#!/usr/bin/env python3
"""Clips de vídeo IA para los planos que lo pidan, probando proveedores por orden.

Mismo esqueleto que genfree.py, que es el de imagen. Lo que cambia:

- **Se parte de una ilustración nuestra.** Todo clip es imagen-a-vídeo usando como
  primer fotograma el `ai_free/<clave>.jpg` ya aprobado. El estilo no se le pide al
  modelo por texto: lo hereda del fotograma. Por eso da igual qué proveedor lo
  genere, y por eso no se desmonta el montaje al mezclar plataformas.
- **El prompt solo describe el movimiento** (estilo.prompt_video).
- **Todo clip sale a 1920x1080, 25 fps y 6,5 s como mucho** (estilo.normaliza_video).

Qué planos llevan vídeo: los que el job marque en `video_planos.json`
    {"u12_0": "slow push in on the flag", "u40_1": "fog drifting left to right"}

Uso:
    python3 fabrica/genvideo.py jobs/<id> [--max N] [--solo c1,c2] [--plan]

`--plan` no genera nada ni gasta cuota: escribe `pendientes_video.txt` y la carpeta
`video_pasada/` con el prompt y el fotograma de cada plano, lista para la pasada de
navegador. Lo descargado vuelve con `fabrica/ingesta.py ... --fuente <web>`.
"""
import base64, json, os, sys, time, urllib.request, urllib.error

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import estilo


class Quota(Exception):
    pass


# ---------------------------------------------------------------- proveedores
# Añadir uno = añadir una entrada aquí y su secreto al workflow. Nada más.
#   secreto  : variables de entorno que tienen que existir para activarlo
#   libre    : True si su capa gratuita se renueva sola (diaria/mensual)
#   comercial: si su plan gratuito permite uso comercial
#   envia    : función (prompt, ruta_fotograma, dur) -> bytes del vídeo
#
# A 01-12-2026 no hay ninguna API con capa gratuita recurrente de vídeo:
# Cloudflare responde 402 en todos sus modelos de vídeo (son de terceros y se
# facturan aparte de las neuronas gratis), Together exige saldo para crear la
# clave y Gemini da límite 0. Por eso la cascada nace vacía de proveedores libres
# y lo pendiente cae en la pasada de navegador. El enchufe queda puesto.
CATALOGO = {}


def registra(nombre, secreto, libre, comercial, envia, nota=''):
    CATALOGO[nombre] = dict(secreto=secreto, libre=libre, comercial=comercial, envia=envia, nota=nota)


def _b64(ruta):
    return base64.b64encode(open(ruta, 'rb').read()).decode()


def _post(url, body, headers, timeout=600):
    req = urllib.request.Request(url, data=json.dumps(body).encode(),
                                 headers={'Content-Type': 'application/json', **headers})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        txt = e.read().decode('utf-8', 'replace')[:400]
        if e.code in (402, 429) or 'credit' in txt.lower() or 'quota' in txt.lower():
            raise Quota(f'{e.code} {txt}')
        raise RuntimeError(f'{e.code} {txt}')


def _descarga(url):
    with urllib.request.urlopen(url, timeout=600) as r:
        return r.read()


def _saca_video(o):
    """Encuentra la URL o el base64 del vídeo en una respuesta JSON cualquiera."""
    if isinstance(o, dict):
        for k, v in o.items():
            if k in ('video', 'video_url', 'url', 'output') and isinstance(v, str) and v.startswith('http'):
                return v
            r = _saca_video(v)
            if r: return r
    elif isinstance(o, list):
        for v in o:
            r = _saca_video(v)
            if r: return r
    elif isinstance(o, str) and o.startswith('http') and o.split('?')[0].endswith(('.mp4', '.webm', '.mov')):
        return o
    return None


# --- Cloudflare (de pago hoy: queda listo por si abren capa gratuita o metes saldo)
def _cloudflare(prompt, frame, dur):
    acc, tok = os.environ['CLOUDFLARE_ACCOUNT_ID'], os.environ['CLOUDFLARE_API_TOKEN']
    modelo = os.environ.get('CF_VIDEO_MODEL', 'bytedance/seedance-2.0-mini')
    r = _post(f'https://api.cloudflare.com/client/v4/accounts/{acc}/ai/run',
              {'model': modelo, 'input': {'prompt': prompt, 'duration': int(round(dur)),
                                          'aspect_ratio': '16:9',
                                          'image': 'data:image/jpeg;base64,' + _b64(frame)}},
              {'Authorization': f'Bearer {tok}'})
    u = _saca_video(r)
    if not u: raise RuntimeError(str(r)[:300])
    return _descarga(u)


registra('cloudflare', ('CLOUDFLARE_ACCOUNT_ID', 'CLOUDFLARE_API_TOKEN'), libre=False, comercial=True,
         envia=_cloudflare, nota='modelos de vídeo de terceros: se facturan aparte de las neuronas gratis (402 sin saldo)')


# --- Hugging Face ZeroGPU (cuota diaria de GPU; Space Gradio, no API REST estable)
def _zerogpu(prompt, frame, dur):
    from gradio_client import Client, handle_file
    space = os.environ.get('HF_VIDEO_SPACE', 'zerogpu-aoti/wan2-2-fp8da-aoti-faster')
    c = Client(space, hf_token=os.environ['HF_TOKEN'])
    res = c.predict(input_image=handle_file(frame), prompt=prompt, duration_seconds=min(dur, 5), api_name='/generate_video')
    ruta = res[0] if isinstance(res, (list, tuple)) else res
    if isinstance(ruta, dict): ruta = ruta.get('video') or ruta.get('path')
    return open(ruta, 'rb').read()


registra('zerogpu', ('HF_TOKEN',), libre=True, comercial=True,
         envia=_zerogpu, nota='5 min de GPU al día en cuenta gratuita; el modelo del Space manda la licencia (Wan 2.2 es Apache 2.0)')


def activos():
    out = []
    for n, d in CATALOGO.items():
        if all(os.environ.get(s) for s in d['secreto']): out.append((n, d))
    out.sort(key=lambda x: (not x[1]['libre'],))  # primero lo que se renueva solo
    return out


# ---------------------------------------------------------------- pasada manual
def plan(job, PL, hechos):
    """Prepara la pasada de navegador: prompt y fotograma de cada plano pendiente."""
    d = os.path.join(job, 'video_pasada')
    os.makedirs(d, exist_ok=True)
    falt = [k for k in PL if k not in hechos]
    lineas = []
    for k in falt:
        frame = os.path.join(job, 'ai_free', k + '.jpg')
        if os.path.exists(frame):
            import shutil; shutil.copy(frame, os.path.join(d, k + '_frame.jpg'))
        lineas.append(f'### {k}\nfotograma: video_pasada/{k}_frame.jpg\nprompt: {estilo.prompt_video(PL[k])}\n')
    open(os.path.join(d, 'prompts.md'), 'w').write(
        '# Pasada de navegador · vídeo\n\n'
        'Sube el fotograma como imagen de partida, pega el prompt, descarga el clip y\n'
        'guárdalo con el nombre de la clave (u12_0.mp4). Luego:\n'
        '    python3 fabrica/ingesta.py <job> <carpeta> --fuente <web>\n\n' + '\n'.join(lineas))
    open(os.path.join(job, 'pendientes_video.txt'), 'w').write('\n'.join(falt) + ('\n' if falt else ''))
    print(f'pasada preparada: {len(falt)} plano(s) en {d}/prompts.md')


def main():
    job = sys.argv[1].rstrip('/')
    mx = int(sys.argv[sys.argv.index('--max') + 1]) if '--max' in sys.argv else 10 ** 6
    solo = sys.argv[sys.argv.index('--solo') + 1].split(',') if '--solo' in sys.argv else None
    pp = os.path.join(job, 'video_planos.json')
    if not os.path.exists(pp):
        sys.exit(f'no hay {pp}: marca ahí los planos que llevan vídeo')
    PL = json.load(open(pp))
    if solo: PL = {k: v for k, v in PL.items() if k in solo}
    rp = os.path.join(job, 'recursos.json'); R = json.load(open(rp))
    vid = R.setdefault('video_ia', {})
    fup = os.path.join(job, 'ai_fuentes.json')
    FU = json.load(open(fup)) if os.path.exists(fup) else {}
    os.makedirs(os.path.join(job, 'video_ia'), exist_ok=True)

    if '--plan' in sys.argv:
        return plan(job, PL, vid)

    provs = activos()
    print('proveedores:', [n for n, _ in provs] or 'ninguno con secreto configurado')
    dead, hechas = set(), 0
    for key, mov in PL.items():
        if key in vid or hechas >= mx: continue
        frame = os.path.join(job, 'ai_free', key + '.jpg')
        if not os.path.exists(frame):
            print(f'SALTADO {key}: falta la ilustración de arranque'); continue
        prompt = estilo.prompt_video(mov)
        for nombre, d in provs:
            if nombre in dead: continue
            try:
                raw = d['envia'](prompt, frame, estilo.VDUR_MAX)
                tmp = os.path.join(job, 'video_ia', key + '.raw')
                open(tmp, 'wb').write(raw)
                out = os.path.join(job, 'video_ia', key + '.mp4')
                estilo.normaliza_video(tmp, out); os.remove(tmp)
                vid[key] = out.replace(os.sep, '/'); FU[key] = nombre; hechas += 1
                json.dump(R, open(rp, 'w'), ensure_ascii=False, indent=1)
                json.dump(FU, open(fup, 'w'), ensure_ascii=False, indent=1)
                print(f'OK  {key} <- {nombre}'); break
            except Quota as e:
                print(f'CUOTA {nombre}: {e}'); dead.add(nombre)
            except Exception as e:
                print(f'FALLO {key} con {nombre}: {e}')
            time.sleep(1)
    plan(job, PL, vid)
    print(f'generados {hechas}')


if __name__ == '__main__':
    main()
