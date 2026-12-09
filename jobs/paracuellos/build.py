# -*- coding: utf-8 -*-
"""Paracuellos: qué dicen los documentos. Construye job.json (voz: 21 unidades ElevenLabs en voz_plan.json; imagen: archivo real con ficha,
retratos aportados con rótulo, recreaciones IA aprobadas y tarjetas). Uso: python3 jobs/paracuellos/build.py [stage]"""
import json, os, re, sys, collections
HERE = os.path.dirname(os.path.abspath(__file__)); JID = 'paracuellos'; ROOT = os.path.join(HERE, '..', '..')
stage = sys.argv[1] if len(sys.argv) > 1 else 'cast'
VT = json.load(open(f'{HERE}/voz_textos.json', encoding='utf-8')); NU = len(VT); assert NU == 21
TXT = [u['texto'].strip() for u in VT]
IMG = f'jobs/{JID}/archivo/img/'
ERR = []
def ai(k): assert os.path.exists(f'{HERE}/ai/{k}.jpg') and 'ia_27' not in k, k; return dict(ai=f'jobs/{JID}/ai/{k}.jpg')
def im(name):
    assert os.path.exists(f'{HERE}/archivo/img/{name}.jpg'), name
    f = json.load(open(f'{HERE}/archivo/img/{name}.json')); assert f.get('revisado'), name
    return dict(image=IMG + name + '.jpg')
def card(**c): return dict(card=c)
def X(k):
    return im(k) if (k.startswith(('modelo_', 'autobus_', 'gaceta_', 'milicianos_', 'paracuellos_', 'ret_')) or k.endswith('_ret')) else ai(k)

RET = {  # nombre en la locución -> (imagen, rótulo, subtítulo, contexto)
 'Largo Caballero': ('largo_caballero_ret', 'Francisco Largo Caballero', 'Presidente del Gobierno de la República', 'Largo Caballero'),
 'Miaja': ('miaja_ret', 'José Miaja', 'Presidente de la Junta de Defensa de Madrid', 'Miaja'),
 'Schlayer': ('schlayer_ret', 'Félix Schlayer', 'Cónsul de Noruega en Madrid', 'Schlayer'),
 'Henny': ('henny_ret', 'Georges Henny', 'Delegado del Comité Internacional de la Cruz Roja', 'Henny'),
 'Serrano Poncela': ('serrano_poncela_ret', 'Segundo Serrano Poncela', 'Delegado de Orden Público', 'Serrano Poncela'),
 'Melchor Rodríguez García nació': ('melchor_ret', 'Melchor Rodríguez García', 'Delegado especial de Prisiones', 'Melchor Rodríguez'),
 'García Oliver': ('garcia_oliver_ret', 'Juan García Oliver', 'Ministro de Justicia', 'García Oliver'),
 'Carrillo no niega': ('carrillo_tardio_ret', 'Santiago Carrillo', 'Consejero de Orden Público en 1936 · foto de décadas después', 'Carrillo')}
PINS = {1: ['Largo Caballero', 'Miaja'], 3: ['Schlayer'], 5: ['Henny'], 6: ['Serrano Poncela'], 12: ['Serrano Poncela', 'Carrillo no niega'], 15: ['Melchor Rodríguez García nació', 'García Oliver']}
POOL = {
 0: ['ia_02', 'modelo_c2', 'ia_07', 'ia_26', 'ia_08', 'ia_25', 'ia_07__l', 'ia_08__r', 'ia_02__r'],
 1: ['ia_01', 'ia_28', 'ia_03', 'ia_24', 'ia_11', 'ia_12', 'ia_22', 'ia_29', 'ia_01__l', 'ia_28__r', 'ia_03__l', 'ia_24__r'],
 2: ['modelo_c1', 'modelo_c5', 'ia_08', 'autobus_tranvias_c0', 'ia_07', 'ia_09', 'ia_10', 'ia_26', 'ia_02__l'],
 3: ['ia_13', 'ia_09', 'paracuellos_cementerio_c0', 'ia_10', 'ia_13__l'],
 4: ['ia_09__r'],
 5: ['ia_10__l', 'paracuellos_cementerio_c4', 'ia_09__l', 'ia_14__l', 'ia_10__r', 'ia_16'],
 6: ['ia_06', 'ia_17', 'ia_30', 'ia_16', 'ia_06__l', 'ia_17__r', 'ia_30__l'],
 7: ['ia_30__r', 'ia_14', 'ia_18', 'ia_16__l', 'ia_05', 'ia_06__r', 'ia_17__l', 'ia_14__l', 'ia_18__l'],
 8: ['ia_15', 'ia_14__r', 'autobus_tranvias_c1', 'gaceta_republica_c1', 'ia_15__l', 'ia_05__l'],
 9: ['ia_05__r', 'ia_16__r', 'ia_06', 'ia_17', 'ia_14', 'ia_15', 'ia_18'],
 10: ['ia_16', 'ia_18__l', 'ia_18__r'],
 11: ['cementerio_c5', 'ia_10__r', 'paracuellos_cementerio_c1', 'paracuellos_cementerio_c2', 'ia_16__l'],
 12: ['ia_05', 'ia_30', 'ia_22__l', 'ia_04', 'ia_03__r', 'ia_05__r', 'ia_04__r', 'ia_30__r', 'ia_22', 'ia_11__r', 'ia_28__r'],
 13: ['ia_22__r'], 14: ['ia_30__r', 'ia_05__l', 'ia_12', 'ia_11', 'ia_29', 'ia_28', 'ia_03'],
 15: ['ia_20', 'ia_16', 'ia_19', 'ia_17', 'ia_30', 'ia_24__l', 'ia_23', 'ia_20__l', 'ia_19__r', 'ia_16__l', 'ia_17__r'],
 16: [], 17: ['ia_19__l', 'ia_20__r', 'ia_20', 'ia_19', 'ia_18__r', 'ia_30'],
 18: ['ia_31__l', 'ia_28__l', 'paracuellos_cementerio_c0', 'ia_29', 'ia_12__l', 'ia_01__l'], 19: [], 20: ['ia_01__r', 'ia_12__r', 'ia_31__r', 'ia_29__r', 'ia_28', 'ia_11', 'ia_03']}
POOL[11][0] = 'paracuellos_cementerio_c5'; POOL[11] += ['ia_09', 'ia_10', 'ia_13']
CARDS = {
 16: [card(type='quote', text='Designar para dicha Delegación especial de la Dirección general de Prisiones a don Melchor Rodríguez García.', attrib='Gaceta de la República · 3-12-1936, p. 859')],
 19: [card(type='list', header='Lo que sabemos con certeza', items=[['1', 'Hubo listas'], ['2', 'Hubo autobuses'], ['3', 'Hubo más de dos mil muertos'], ['4', 'Las sacas terminaron el 4 de diciembre']]),
      card(type='list', header='Lo que seguimos sin saber', items=[['1', 'Quién dio la primera orden'], ['2', 'Quién la conoció'], ['3', 'Quién pudo haberla frenado antes']])]}
FICHAS = {0: card(type='ficha', name='7 de noviembre de 1936', role='Madrid · cárcel Modelo · antes del amanecer'),
          10: card(type='counter', to=2500, label='ejecutados desde el 7 de noviembre · estimación de Preston (2.200–2.500)')}

def frases(t):
    out = [f for f in re.split(r'(?<=[.!?…»])\s+', t) if f.strip()]; fin = []
    def parte(f):
        w = f.split()
        if len(w) <= 19: fin.append(f); return
        mid = len(w) // 2; best = None
        for j in range(5, len(w) - 5):
            if w[j].lower() in ('que', 'y', 'pero', 'porque', 'con', 'cuando', 'donde', 'como', 'mientras', 'si', 'sin', 'para', 'según'):
                if best is None or abs(j - mid) < abs(best - mid): best = j
        j = best if best is not None else mid
        parte(' '.join(w[:j])); parte(' '.join(w[j:]))
    for f in out: parte(f)
    return fin

IAPINS = {15: [('viaja a Valencia', 'ia_23'), ('Ministerio de Justicia dicta', 'ia_23__l')]}
RESP = {6: 'ia_16', 12: 'ia_05', 15: 'ia_21', 18: 'ia_31'}
USOS = collections.Counter(); PLAN = {}; GLAST = [None]
FALLBACK = [f'ia_{n:02d}{s}' for n in (1, 3, 5, 11, 12, 16, 18, 28, 29, 30) for s in ('', '__l', '__r')]
POS = {}; CNT = [0]
def pick(pool, pi):
    c = [k for k in pool if k != GLAST[0]] or list(pool)
    if min(USOS[k] for k in c) >= 3 or all(CNT[0] - POS.get(k, -999) < 8 for k in c):
        c = c + [k for k in FALLBACK if k != GLAST[0] and k not in c]
    c = [k for k in c if USOS[k] < 3] or c
    c.sort(key=lambda k: (CNT[0] - POS.get(k, -999) < 8, USOS[k] >= 3, CNT[0] - POS.get(k, -999) < 50, USOS[k], pool.index(k) if k in pool else 99))
    return c[0], pi + 1
for n in range(NU):
    t = TXT[n]; fr = frases(t)
    if n in RESP: GLAST[0] = RESP[n]; USOS[RESP[n]] += 1
    cum = []; c = 0
    for f in fr: cum.append(c); c += len(f.split())
    WP = {}; anchors = {}   # idx fragmento -> (at, shot)
    for key in PINS.get(n, []):
        k = t.find(key); assert k >= 0, (n, key)
        i = max(j for j in range(len(fr)) if t.find(fr[j]) <= k)
        ret, rot, sub, ctx = RET[key]; sh = im(ret); sh['lt'] = [rot, sub]; sh['lt_at'] = 0.3
        anchors[i] = (t[k:k + 34], sh); WP[i] = len(t[t.find(fr[i]):k].split())
    for key, img in IAPINS.get(n, []):
        k = t.find(key); assert k >= 0, (n, key)
        i = max(j for j in range(len(fr)) if t.find(fr[j]) <= k)
        if i not in anchors:
            anchors[i] = (t[k:k + 34], ai(img)); WP[i] = len(t[t.find(fr[i]):k].split())
    fx = FICHAS.get(n)
    if fx and 0 not in anchors: anchors[0] = (fr[0][:34], dict(fx))
    cardlist = list(CARDS.get(n, []))
    pool = [k for k in POOL[n] if 'ia_27' not in k]
    for k in list(pool):
        if k.startswith('ia_') and '__' not in k:
            for s in ('__l', '__r'):
                if k + s not in pool: pool.append(k + s)
    pi = 0; last = None
    if cardlist:
        step = max(1, len(fr) // len(cardlist))
        for q, cd in enumerate(cardlist): anchors[min(q * step, len(fr) - 1)] = (fr[min(q * step, len(fr) - 1)][:34], dict(cd))
    for i in range(len(fr)):
        if i in anchors: last = cum[i] - (5 if 'card' in anchors[i][1] else 0); continue
        if last is None or cum[i] - last >= 10:
            if (i + 1 in anchors and cum[i + 1] - cum[i] < 6) or (i - 1 in anchors and last is not None and cum[i] - cum[i - 1] < 6 and i != 0): continue
            if not pool: continue
            anchors[i] = (fr[i][:34], None); last = cum[i]
    if 0 not in anchors:
        anchors[0] = (fr[0][:34], None)
    if pool:
        for _ in range(6):
            ks = sorted(anchors); tot = cum[-1] + len(fr[-1].split()); ch = False
            for a, bq in zip(ks, ks[1:] + [len(fr)]):
                wend = (cum[bq] + WP.get(bq, 0)) if bq < len(fr) else tot
                if wend - cum[a] > 20:
                    m = min((j for j in range(a + 1, bq) if j not in anchors), key=lambda j: abs(cum[j] - (cum[a] + wend) / 2), default=None)
                    if m is not None: anchors[m] = (fr[m][:34], None); ch = True; break
            if not ch: break
    if n == 19 and pool:   # las dos listas + imagen final
        pass
    out = []
    for i in sorted(anchors):
        at, sh = anchors[i]
        if sh is None:
            key, pi = pick(pool, pi); sh = X(key); sh['_k'] = key
        else: sh = dict(sh); sh.setdefault('_k', str(sh.get('image') or sh.get('card')))
        GLAST[0] = sh['_k']; POS[sh['_k']] = CNT[0]; CNT[0] += 1
        sh['at'] = at; out.append(sh); USOS[sh['_k']] += 1
    PLAN[n] = out
if ERR: sys.exit('\n'.join(ERR))

def limpia(d): return {k: v for k, v in d.items() if not k.startswith('_')}
cs = json.load(open(f'{HERE}/../calvosotelo/job.json', encoding='utf-8'))
MUS = {0: ('tema', 0.0), 3: ('capitulo', 30.0), 6: ('tension', 60.0), 10: (None, None), 12: ('tension', 120.0), 15: ('capitulo', 100.0), 18: ('tema', 114.0), 20: (None, None)}
TIT = {0: 'Madrid, 7 de noviembre de 1936', 1: 'Madrid en noviembre del 36', 2: 'Las sacas: lo que consta', 3: 'El testimonio de Schlayer', 6: '¿Qué dicen los documentos?', 7: 'La Dirección General de Seguridad',
       8: 'Lo que leía el madrileño', 9: 'El problema del acta', 10: 'La cifra', 12: 'La responsabilidad: Carrillo y la Junta', 15: 'Melchor Rodríguez', 18: 'Lo que sabemos y lo que no'}
units, chapters = [], []
for n in range(NU):
    url = f'jobs/{JID}/voces/v{n:02d}.mp3'
    if n in RESP: units.append(dict(k='M', secs=3.0, shots=[limpia(ai(RESP[n]))]))
    if n in MUS: tr, off = MUS[n]; units.append(dict(k='B', **({'track': tr} if tr else {}), **({'offset': off} if off is not None else {})))
    if n in TIT: chapters.append(dict(unit=len(units), title=TIT[n]))
    units.append(dict(k='N', n=n, text='[serious] ' + TXT[n], url=url, shots=[limpia(s) for s in PLAN[n]], gap=1.1 if len(TXT[n]) > 80 else 0.7))
job = dict(id=JID, title='Paracuellos: qué dicen los documentos', channel='DocuVox', stage=stage, perfil='editorial',
           align=True, align_model='small', no_pad=True, reuse={'max': 3, 'gap': 300}, auto_sfx={}, sfx_max=0, max_shot=9.5, partir_largos=False, min_shot=1.6, anchor_lead=0.1,
           theme={'base': 'guerra_moderna', 'grade': 'neutro', 'dim': [158, 158, 150]}, music={k: v for k, v in cs['music'].items() if k != 'clima'}, audio=cs['audio'],
           tempo=1.0, parts=3, codec='hevc', max_kbps=750, audio_kbps='112k', intro=['assets/intro/docuvox.mp4'], seed=1936, seguro=True, chapters=chapters, units=units,
           directrices_creador=['retrato+rótulo de nombre para personajes famosos', 'más recreaciones', 'no repetir imágenes IA'])
if os.environ.get('RERENDER'): job['permitir_rerender'] = os.environ['RERENDER']
json.dump(job, open(f'{HERE}/job.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
# evidencias de los rótulos
ev = []
for key, (ret, rot, sub, ctx) in RET.items():
    ev.append(dict(recurso=IMG + ret + '.jpg', rotulo=rot, subtitulo=sub, contexto=ctx, estado='descripcion_ficha', ficha=IMG + ret + '.json', fecha='2026-12-09',
                   acredita='Retrato aportado por Joaquín con el nombre indicado por él (sin pie de foto en la imagen); licencia declarada «Creative Commons», variante sin verificar.'))
json.dump(ev, open(f'{HERE}/rotulos_evidencia.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
Ns = [u for u in units if u['k'] == 'N']
print(f'unidades {len(units)} (voz {len(Ns)}) · planos {sum(len(u.get("shots", [])) for u in units)} · capítulos {len(chapters)} · usos máx {collections.Counter(USOS.values())}')
