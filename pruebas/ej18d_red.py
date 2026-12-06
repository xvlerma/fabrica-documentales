#!/usr/bin/env python3
"""EJ18-D · investigación de red (se ejecuta en GitHub Actions, que sí tiene salida a Internet).

Ronda 1 (sin argumentos): busca en Wikimedia Commons música clásica española grabada,
efectos y ambientes, y archivo audiovisual de 1934, con licencia, autor y duración;
prueba voces locales Piper (código abierto, coste cero) con una lectura de prueba.
Ronda 2 (pruebas/ej18d_bajar.json existe): descarga los títulos elegidos.
Todo lo producido va a /tmp/pc (lo entrega el workflow en la rama out-pruebas)."""
import json, os, subprocess, sys, urllib.parse, urllib.request

OUT = '/tmp/pc'; os.makedirs(OUT, exist_ok=True)
UA = {'User-Agent': 'DocuVox-fabrica/1.0 (investigacion de licencias)'}
API = 'https://commons.wikimedia.org/w/api.php'


def get(url, timeout=60):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout).read()


import time
def commons(q, n=30):
    time.sleep(2.5)
    p = dict(action='query', generator='search', gsrsearch=q, gsrnamespace=6, gsrlimit=n, prop='imageinfo',
             iiprop='url|size|mime|extmetadata', iiextmetadatafilter='LicenseShortName|Artist|Credit|DateTimeOriginal|ImageDescription', format='json')
    for k in range(4):
        try: d = json.loads(get(API + '?' + urllib.parse.urlencode(p))); break
        except Exception as e:
            if '429' in str(e) and k < 3: time.sleep(20 * (k + 1)); continue
            return [dict(error=str(e))]
    out = []
    for pg in (d.get('query', {}).get('pages', {}) or {}).values():
        ii = (pg.get('imageinfo') or [{}])[0]; m = ii.get('extmetadata', {})
        def v(k): return (m.get(k, {}).get('value') or '')[:160]
        out.append(dict(title=pg['title'], lic=v('LicenseShortName'), artist=v('Artist'), credit=v('Credit'), fecha=v('DateTimeOriginal'),
                        desc=v('ImageDescription'), mime=ii.get('mime'), dur=ii.get('duration'), size=ii.get('size'), url=ii.get('url')))
    return out


def ronda1(solo_faltan=False):
    Q = {
        'musica': [] if solo_faltan else ['Albeniz filetype:audio', 'Granados filetype:audio', 'Tarrega filetype:audio', 'Falla filetype:audio',
                   'Musopen Spanish filetype:audio', 'Sarasate filetype:audio', 'Chapi filetype:audio', 'Albeniz Iberia filetype:audio'],
        'efectos': ([] if solo_faltan else ['church bells filetype:audio', 'campanas filetype:audio']) + ['crowd murmur filetype:audio', 'wind filetype:audio',
                    'distant gunfire filetype:audio', 'machine gun filetype:audio', 'rain filetype:audio', 'footsteps filetype:audio',
                    'typewriter filetype:audio', 'radio static filetype:audio', 'steam locomotive filetype:audio', 'mine explosion filetype:audio',
                    'artillery filetype:audio', 'marching soldiers filetype:audio', 'telegraph filetype:audio', 'city street 1930s filetype:audio'],
        'archivo': ['Asturias 1934 filetype:video', 'revolución de Asturias filetype:video', 'Spain 1934 newsreel filetype:video',
                    'Barcelona 1934 filetype:video', 'Segunda República filetype:video', 'Spanish Civil War newsreel filetype:video',
                    'Oviedo 1934', 'Revolución de Asturias de 1934', 'Fets del sis d\'octubre', 'Companys 1934'],
    }
    R = {k: {q: commons(q) for q in qs} for k, qs in Q.items()}
    json.dump(R, open(f'{OUT}/commons_ej18d' + ('_2' if solo_faltan else '') + '.json', 'w'), ensure_ascii=False, indent=1)
    print({k: sum(len(v) for v in d.values()) for k, d in R.items()})
    # Voces locales Piper (rhasspy/piper-voices): se descarga la tarjeta del modelo con su licencia y se sintetiza una lectura
    frases = {
        'documento': 'Catalanes: el Gobierno que presido asume todas las facultades del poder en Cataluña.',
        'testimonio': 'Llegamos a Oviedo de madrugada. Las calles estaban vacías y se oían disparos hacia la catedral.',
    }
    voces = ['es/es_ES/davefx/medium', 'es/es_ES/sharvard/medium', 'es/es_ES/carlfm/x_low', 'es/es_ES/mls_10246/low', 'es/es_ES/mls_9972/low', 'es/es_MX/ald/medium']
    pv = {}
    try:
        subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', 'piper-tts'], check=True)
        base = 'https://huggingface.co/rhasspy/piper-voices/resolve/main/'
        for v in voces:
            nm = v.split('/')[1] + '-' + v.split('/')[2] + '-' + v.split('/')[3]
            try:
                onnx = f'/tmp/{nm}.onnx'
                open(onnx, 'wb').write(get(base + v + '/' + nm + '.onnx', 300)); open(onnx + '.json', 'wb').write(get(base + v + '/' + nm + '.onnx.json'))
                card = get(base + v + '/MODEL_CARD').decode('utf8', 'ignore')
                pv[nm] = dict(card=card[:1500])
                for k, txt in frases.items():
                    w = f'{OUT}/piper_{nm}_{k}.wav'
                    subprocess.run([sys.executable, '-m', 'piper', '-m', onnx, '-f', w], input=txt.encode(), check=True, capture_output=True)
                pv[nm]['ok'] = True
            except Exception as e: pv[nm] = dict(pv.get(nm, {}), error=str(e)[:300])
    except Exception as e: pv['_instalacion'] = str(e)[:300]
    json.dump(pv, open(f'{OUT}/piper_ej18d.json', 'w'), ensure_ascii=False, indent=1)
    print('piper', {k: v.get('ok', v.get('error', '')[:60]) if isinstance(v, dict) else v for k, v in pv.items()})


def ronda2(lista):
    """lista: {nombre_salida: url_directa_de_upload.wikimedia.org}"""
    res = {}
    for nm, u in lista.items():
        time.sleep(2)
        try: open(f'{OUT}/{nm}', 'wb').write(get(u, 300)); res[nm] = 'ok'
        except Exception as e: res[nm] = str(e)[:200]
    json.dump(res, open(f'{OUT}/descargas_ej18d.json', 'w'), indent=1); print(res)


def piper_frases():
    """Lecturas exactas para la muestra de arquitectura vocal (texto verificado del guion)."""
    pf = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ej18d_piper.json')
    if not os.path.exists(pf): return
    F = json.load(open(pf)); subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', 'piper-tts'], check=True)
    base = 'https://huggingface.co/rhasspy/piper-voices/resolve/main/'
    for v in F['voces']:
        nm = v.split('/')[1] + '-' + v.split('/')[2] + '-' + v.split('/')[3]; onnx = f'/tmp/{nm}.onnx'
        try:
            if not os.path.exists(onnx):
                open(onnx, 'wb').write(get(base + v + '/' + nm + '.onnx', 300)); open(onnx + '.json', 'wb').write(get(base + v + '/' + nm + '.onnx.json'))
            for k, txt in F['frases'].items():
                cmd = [sys.executable, '-m', 'piper', '-m', onnx, '-f', f'{OUT}/lectura_{nm}_{k}.wav'] + (['--length-scale', str(F.get('length_scale', 1.0))])
                subprocess.run(cmd, input=txt.encode(), check=True, capture_output=True)
        except Exception as e: print('piper', nm, e)


def ronda3():
    """Freesound (CC0 / CC BY) para ambientes y efectos: lista con licencia y descarga de la vista previa HQ de los 3 mejores."""
    key = os.environ.get('FREESOUND_API_KEY'); res = {}
    if not key: print('sin FREESOUND_API_KEY'); return
    rq = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'RONDA3'); txt = open(rq).read().strip() if os.path.exists(rq) else ''
    Q = json.loads(txt) if txt.startswith('[') else ['night city ambience crowd distant', 'crowd murmur outdoor square', 'distant gunshots rifle', 'distant explosion rumble',
         'mountain wind', 'old radio static tuning', 'church bell distant single', 'typewriter old', 'printing press old',
         'footsteps cobblestone night', 'room tone old building', 'coal mine ambience', 'cinematic low drone tension', 'whoosh transition soft']
    f = urllib.parse.quote('duration:[3 TO 120] license:("Creative Commons 0" OR "Attribution")')
    for q in Q:
        time.sleep(1.2)
        u = (f'https://freesound.org/apiv2/search/text/?query={urllib.parse.quote(q)}&filter={f}&sort=rating_desc&page_size=8'
             f'&fields=id,name,username,license,duration,avg_rating,num_ratings,previews,url,tags&token={key}')
        try: r = json.loads(get(u))['results']
        except Exception as e: res[q] = str(e)[:200]; continue
        res[q] = [dict(id=x['id'], name=x['name'], user=x['username'], lic=x['license'], dur=round(x['duration'], 1), rating=x.get('avg_rating'),
                       n=x.get('num_ratings'), page=x['url'], preview=x['previews']['preview-hq-mp3'], tags=x.get('tags', [])[:8]) for x in r]
        for x in res[q][:3]:
            try: open(f"{OUT}/fs_{x['id']}.mp3", 'wb').write(get(x['preview'], 120))
            except Exception as e: x['error'] = str(e)[:100]
    json.dump(res, open(f'{OUT}/freesound_ej18d.json', 'w'), ensure_ascii=False, indent=1)
    print('freesound', {k: len(v) if isinstance(v, list) else v for k, v in res.items()})


if __name__ == '__main__':
    if os.environ.get('EJ18D_RONDA') == '3' or os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'RONDA3')):
        piper_frases(); ronda3(); p3 = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ej18d_bajar3.json')
        if os.path.exists(p3): time.sleep(30); ronda2(json.load(open(p3)))
        sys.exit(0)
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ej18d_bajar.json')
    if os.path.exists(p): ronda2(json.load(open(p)))
    ronda1(solo_faltan=os.path.exists(p))
