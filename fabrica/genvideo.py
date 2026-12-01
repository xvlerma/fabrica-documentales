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


def registra(nombre, libre, comercial, via='api', secreto=(), envia=None,
             url='', cuota='', reset='', orden=50, nota=''):
    """Da de alta un generador.

    via='api'       -> se llama sola; necesita `secreto` y `envia`.
    via='navegador' -> no tiene API utilizable: entra en la hoja de la pasada manual
                       con su cuota y su hora de recarga, en el orden indicado.
    orden: menor = se usa antes. La cascada gasta primero lo que se renueva solo.
    """
    CATALOGO[nombre] = dict(secreto=tuple(secreto), libre=libre, comercial=comercial, via=via,
                            envia=envia, url=url, cuota=cuota, reset=reset, orden=orden, nota=nota)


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
    modelo = os.environ.get('CF_VIDEO_MODEL') or 'bytedance/seedance-2.0-mini'
    r = _post(f'https://api.cloudflare.com/client/v4/accounts/{acc}/ai/run',
              {'model': modelo, 'input': {'prompt': prompt, 'duration': int(round(dur)),
                                          'aspect_ratio': '16:9',
                                          'image': 'data:image/jpeg;base64,' + _b64(frame)}},
              {'Authorization': f'Bearer {tok}'})
    u = _saca_video(r)
    if not u: raise RuntimeError(str(r)[:300])
    return _descarga(u)


registra('cloudflare', libre=False, comercial=True, secreto=('CLOUDFLARE_ACCOUNT_ID', 'CLOUDFLARE_API_TOKEN'),
         envia=_cloudflare, orden=80,
         nota='modelos de vídeo de terceros: se facturan aparte de las neuronas gratis (402 sin saldo)')


# --- Hugging Face ZeroGPU (cuota diaria de GPU; Space Gradio, no API REST estable)
def _zerogpu(prompt, frame, dur):
    from gradio_client import Client, handle_file
    space = os.environ.get('HF_VIDEO_SPACE') or 'zerogpu-aoti/wan2-2-fp8da-aoti-faster'
    c = Client(space, hf_token=os.environ['HF_TOKEN'])
    res = c.predict(input_image=handle_file(frame), prompt=prompt, duration_seconds=min(dur, 5), api_name='/generate_video')
    ruta = res[0] if isinstance(res, (list, tuple)) else res
    if isinstance(ruta, dict): ruta = ruta.get('video') or ruta.get('path')
    return open(ruta, 'rb').read()


registra('zerogpu', libre=True, comercial=True, secreto=('HF_TOKEN',), envia=_zerogpu, orden=10,
         url='https://huggingface.co/spaces/zerogpu-aoti/wan2-2-fp8da-aoti-faster',
         cuota='5 min de GPU/día (2 sin autenticar, 40 en PRO); hay además un tope por nº de ejecuciones',
         reset='24 h después del primer uso',
         nota='Wan 2.2, Apache 2.0. La licencia la marca el modelo del Space')


# --- LTX 2.3 en ZeroGPU: mismo mecanismo Gradio, comparte la cuota de la cuenta
def _ltx(prompt, frame, dur):
    from gradio_client import Client, handle_file
    space = os.environ.get('HF_LTX_SPACE') or 'Lightricks/LTX-2-3'
    c = Client(space, hf_token=os.environ['HF_TOKEN'])
    res = c.predict(handle_file(frame), prompt, api_name='/generate')
    ruta = res[0] if isinstance(res, (list, tuple)) else res
    if isinstance(ruta, dict): ruta = ruta.get('video') or ruta.get('path')
    return open(ruta, 'rb').read()


registra('ltx', libre=True, comercial=True, secreto=('HF_TOKEN',), envia=_ltx, orden=20,
         url='https://huggingface.co/spaces/Lightricks/LTX-2-3',
         cuota='comparte los 5 min diarios de la cuenta de Hugging Face', reset='24 h después del primer uso',
         nota='LTX-2.x: gratis por debajo de 10 M$ de facturación anual')


# --- WaveSpeedAI: API asíncrona; la imagen va por URL pública, no en base64.
# Como el repo es público, el fotograma se le pasa por raw.githubusercontent.
def _url_frame(frame):
    repo = os.environ.get('GITHUB_REPOSITORY')
    if not repo:
        import subprocess
        r = subprocess.run(['git', 'remote', 'get-url', 'origin'], capture_output=True, text=True).stdout.strip()
        repo = r.split('github.com')[-1].lstrip(':/').removesuffix('.git')
    ref = os.environ.get('GITHUB_SHA') or 'main'
    rel = os.path.relpath(frame, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))).replace(os.sep, '/')
    return f'https://raw.githubusercontent.com/{repo}/{ref}/{rel}'


def _wavespeed(prompt, frame, dur):
    tok = os.environ['WAVESPEED_API_KEY']
    res = os.environ.get('WAVESPEED_RES') or '480p'          # 480p ≈ 0,15 $ / 5 s · 720p ≈ 0,30 $
    modelo = os.environ.get('WAVESPEED_MODEL') or 'wavespeed-ai/wan-2.2/image-to-video'
    r = _post(f'https://api.wavespeed.ai/api/v3/{modelo}',
              {'prompt': prompt, 'image': _url_frame(frame), 'resolution': res,
               'duration': 5 if dur <= 5 else 8,   # Wan 2.2 en WaveSpeed solo admite 5 u 8
               'seed': -1},
              {'Authorization': f'Bearer {tok}'})
    d = r.get('data') or r
    rid = d.get('id')
    if not rid: raise RuntimeError('sin id de predicción: ' + str(r)[:300])
    for _ in range(90):                                     # sondeo cada 4 s, hasta 6 min
        time.sleep(4)
        req = urllib.request.Request(f'https://api.wavespeed.ai/api/v3/predictions/{rid}/result',
                                     headers={'Authorization': f'Bearer {tok}'})
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                p = json.loads(resp.read()); pd = p.get('data') or p
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503): continue
            raise
        est = pd.get('status')
        if est == 'completed':
            outs = pd.get('outputs') or []
            if not outs: raise RuntimeError('completado sin salida')
            return _descarga(outs[0] if isinstance(outs[0], str) else outs[0].get('url'))
        if est == 'failed':
            raise RuntimeError('fallo en el proveedor: ' + str(pd.get('error'))[:200])
    raise RuntimeError('se agotó la espera')


registra('wavespeed', libre=False, comercial=True, secreto=('WAVESPEED_API_KEY',), envia=_wavespeed, orden=60,
         url='https://wavespeed.ai/pricing',
         cuota='1 $ inicial para cuentas elegibles, de un solo uso: ~6 clips a 480p o ~3 a 720p',
         nota='Wan 2.2 i2v. 5 s a 480p ≈ 0,15 $, a 720p ≈ 0,30 $. La imagen se le pasa por URL del repo público')


# --- Replicate: pruebas gratuitas de modelos concretos, luego prepago
def _replicate(prompt, frame, dur):
    tok = os.environ['REPLICATE_API_TOKEN']
    modelo = os.environ.get('REPLICATE_MODEL') or 'wan-video/wan-2.2-i2v-fast'
    r = _post(f'https://api.replicate.com/v1/models/{modelo}/predictions',
              {'input': {'prompt': prompt, 'image': 'data:image/jpeg;base64,' + _b64(frame)}},
              {'Authorization': f'Bearer {tok}', 'Prefer': 'wait'})
    u = _saca_video(r)
    if not u: raise RuntimeError(str(r)[:300])
    return _descarga(u)


registra('replicate', libre=False, comercial=True, secreto=('REPLICATE_API_TOKEN',), envia=_replicate, orden=65,
         url='https://replicate.com/collections/try-for-free', cuota='pruebas gratuitas de modelos concretos, luego prepago')


# ---------------------------------------------------------------- navegador
# Sin API utilizable. Entran igual en el registro: la hoja de la pasada manual las
# ordena por cuota y dice a cuál saltar cuando la anterior se agota.
registra('flow', libre=True, comercial=False, via='navegador', orden=11,
         url='https://labs.google/fx/es/tools/flow',
         cuota='50 créditos/día en España, no acumulables: hasta 5 clips de 4, 6 u 8 s a 720p con Veo 3.1 Lite',
         reset='diario',
         nota=('AJUSTE DE CUENTA, se hace una vez: menú bajo la foto de perfil -> "Marca de agua visible" -> apagar. '
               'Solo afecta a lo generado después; lo ya generado conserva la marca. SynthID (invisible) no se quita y '
               'no identifica al autor. Comprobar que sigue apagado si se cambia de cuenta.'))
registra('firefly', libre=True, comercial=True, via='navegador', orden=12,
         url='https://www.adobe.com/es/products/firefly.html',
         cuota='generaciones diarias limitadas de clips de 5 s; Adobe no publica cuántas',
         reset='diario', nota='uso comercial permitido en sus modelos propios; el vídeo es función premium')
registra('leonardo', libre=True, comercial=False, via='navegador', orden=13,
         url='https://app.leonardo.ai/', cuota='150 tokens/día; el coste varía por modelo',
         reset='diario', nota='las creaciones del plan gratuito son públicas')
registra('dreamina', libre=True, comercial=False, via='navegador', orden=14,
         url='https://dreamina.capcut.com/',
         cuota='216 créditos de saldo comprobados en España el 01-12-2026 (anuncian 120/día en EE. UU.)',
         reset='diario, cantidad por confirmar',
         nota='comprobar en la segunda sesión cuánto recarga de verdad al día en España')
registra('kling', libre=True, comercial=False, via='navegador', orden=15,
         url='https://app.klingai.com/', cuota='créditos diarios que se renuevan cada 24 h', reset='24 h')
registra('pixverse', libre=True, comercial=False, via='navegador', orden=16,
         url='https://app.pixverse.ai/', cuota='30 créditos/día al entrar; hasta 540p',
         reset='00:00 UTC', nota='marca de agua y uso no comercial')
registra('loremotion', libre=True, comercial=False, via='navegador', orden=17,
         url='https://loremotion.com/pricing/',
         cuota='generación gratuita sin límite publicado y sin marca de agua, financiada con anuncios',
         reset='—', nota='anunciado por el proveedor, pendiente de probar')
registra('magichour', libre=True, comercial=False, via='navegador', orden=18,
         url='https://magichour.ai/products/text-to-video',
         cuota='3 solicitudes/día sin registro, compartidas por red; clips de 3 s a 480p',
         reset='diario', nota='marca de agua; la cuota va por IP, así que no es fiable como fuente')
registra('grok', libre=True, comercial=False, via='navegador', orden=40,
         url='https://grok.com/imagine',
         cuota='SOLO IMAGEN. Comprobado el 01-12-2026 con cuenta española: genera imágenes, el vídeo no deja',
         nota='sirve como generador de ilustración, no de clip. Revisar condiciones antes de monetizar')
registra('canva', libre=True, comercial=True, via='navegador', orden=41,
         url='https://www.canva.com/',
         cuota='Canva Pro (cuenta personal, no la educativa): imagen IA, vídeo IA y biblioteca de archivo',
         nota=('AI Product Terms: la salida es tuya y vale para uso comercial, pero prohíben quitar sus etiquetas '
               'de procedencia C2PA, y el render de un vídeo las destruye por fuerza. El original se guarda intacto '
               'en ai_src/. Su estilo es pictórico con profundidad y NO casa con el plano del resto del episodio: '
               'usar para miniatura, recurso suelto o archivo, no para planos del montaje. '
               'Su biblioteca de archivo no permite uso «suelto»: un plano a pantalla completa durante 6 s roza ese límite.'))
registra('higgsfield', libre=False, comercial=True, via='navegador', orden=69,
         url='https://higgsfield.ai/',
         cuota='el plan gratuito NO tiene créditos (ni diarios ni mensuales) desde nov-2026: solo sirve el saldo comprado',
         nota='saldo propio de pago en la cuenta de Joaquín; los créditos comprados siguen disponibles en el plan '
              'gratuito hasta que caduquen. Gastar solo en un plano que lo merezca de verdad')
registra('ltxstudio', libre=False, comercial=False, via='navegador', orden=70,
         url='https://ltx.studio/', cuota='800 créditos web, una sola vez')
registra('runway', libre=False, comercial=False, via='navegador', orden=71,
         url='https://runwayml.com/', cuota='125 créditos web, una sola vez', nota='marca de agua en el nivel gratuito')


def activos():
    """Proveedores de API con su secreto puesto, en orden de uso."""
    out = [(n, d) for n, d in CATALOGO.items()
           if d['via'] == 'api' and d['secreto'] and all((os.environ.get(s) or '').strip() for s in d['secreto'])]
    out.sort(key=lambda x: (not x[1]['libre'], x[1]['orden']))
    return out


def navegador():
    """Plataformas sin API, en el orden en que conviene gastarlas."""
    out = [(n, d) for n, d in CATALOGO.items() if d['via'] == 'navegador']
    out.sort(key=lambda x: (not x[1]['libre'], x[1]['orden']))
    return out


# ---------------------------------------------------------------- pasada manual
def plan(job, PL, hechos):
    """Prepara la pasada de navegador: reparte los planos pendientes entre las
    plataformas por orden de cuota y deja el prompt y el fotograma de cada uno.

    Lleva cuenta en video_pasada/gastado.json de qué se generó en cada plataforma
    y cuándo, para no volver a mandarte a una que ya agotaste hoy.
    """
    import datetime, shutil
    d = os.path.join(job, 'video_pasada')
    os.makedirs(d, exist_ok=True)
    falt = [k for k in PL if k not in hechos]
    gp = os.path.join(d, 'gastado.json')
    G = json.load(open(gp)) if os.path.exists(gp) else {}
    hoy = datetime.date.today().isoformat()
    usados_hoy = {}
    for k, v in G.items():
        if v.get('fecha') == hoy: usados_hoy[v['plataforma']] = usados_hoy.get(v['plataforma'], 0) + 1

    for k in falt:
        frame = os.path.join(job, 'ai_free', k + '.jpg')
        if os.path.exists(frame): shutil.copy(frame, os.path.join(d, k + '_frame.jpg'))

    L = ['# Pasada de navegador · vídeo', '',
         f'{len(falt)} plano(s) pendientes · {hoy}', '',
         'Cada clip arranca del fotograma que tienes al lado: súbelo como imagen de partida,',
         'pega el prompt, descarga el clip y guárdalo con el nombre de la clave (u12_0.mp4).',
         'Al terminar con una plataforma:', '',
         '    python3 fabrica/ingesta.py <job> <carpeta> --fuente <plataforma>', '',
         '## Orden de plataformas', '',
         'Gasta de arriba abajo. Cuando una se quede sin créditos, pasa a la siguiente.', '']
    for n, pr in navegador():
        marca = '' if pr['libre'] else '  (bono de un solo uso)'
        hecho = f"  · hoy ya has sacado {usados_hoy[n]} aquí" if n in usados_hoy else ''
        L.append(f"- **{n}**{marca} — {pr['cuota']}")
        L.append(f"  {pr['url']}" + (f" · recarga: {pr['reset']}" if pr['reset'] else ''))
        if pr['nota']: L.append(f"  _{pr['nota']}_")
        if not pr['comercial']: L.append('  ⚠ uso no comercial en el plan gratuito: se marcará para rehacer al monetizar')
        if hecho: L.append(hecho)
        L.append('')
    L += ['## Planos', '']
    for k in falt:
        L += [f'### {k}', f'fotograma: `{k}_frame.jpg`', '', '```', estilo.prompt_video(PL[k]), '```', '']
    open(os.path.join(d, 'prompts.md'), 'w').write('\n'.join(L))
    open(os.path.join(job, 'pendientes_video.txt'), 'w').write('\n'.join(falt) + ('\n' if falt else ''))
    print(f'pasada preparada: {len(falt)} plano(s) en {d}/prompts.md')
    print('orden de plataformas:', ' > '.join(n for n, _ in navegador()))


def main():
    job = sys.argv[1].rstrip('/')
    mx = int(sys.argv[sys.argv.index('--max') + 1]) if '--max' in sys.argv else 10 ** 6
    solo = sys.argv[sys.argv.index('--solo') + 1].split(',') if '--solo' in sys.argv else None
    forzar = sys.argv[sys.argv.index('--prov') + 1] if '--prov' in sys.argv else None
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
    if forzar:  # probar un proveedor concreto sin gastar la cuota de los demás
        provs = [(n, d) for n, d in provs if n == forzar] or sys.exit(f'{forzar} no está activo (¿falta su secreto?)')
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
