# -*- coding: utf-8 -*-
"""Cortés · REEDICIÓN (job cortes_reed). Misma locución y mismo guion que A (jobs/cortes, voces v01..v74 sin tocar), realización nueva.
Parte del job final de A (jobs/cortes/job.json) y lo transforma con reglas explícitas, para que cada cambio quede registrado:
  1. anclas a la palabra (anclas.py + `at` manuales) en lugar de reparto en intervalos iguales;
  2. sin partir planos largos con tarjetas «cita» que eran texto del narrador (partir_largos=False);
  3. se retiran los vídeos de stock genéricos y los rótulos sin evidencia; contadores y mapas con anclas; flota en una sola tarjeta;
  4. aperturas de capítulo, respiros, música con ducking, pausas naturales.
Uso: python3 jobs/cortes_reed/build.py [stage]  (por defecto cast). No toca jobs/cortes."""
import json, os, re, sys, copy
HERE = os.path.dirname(os.path.abspath(__file__))
stage = sys.argv[1] if len(sys.argv) > 1 else 'cast'
A = json.load(open(os.path.join(HERE, '..', 'cortes', 'job.json'), encoding='utf-8'))
LOG = []
def log(m): LOG.append(m)

KEEP_VIDEO = set()   # casting 2: los candidatos «Popocatepetl»/«Cholula pyramid» eran Teide, Tikal, Teotihuacan, lava de Islandia, un neón: ninguno sirve   # paisaje actual con el nombre que suena; se rotulan «hoy»
DROP_PHOTO = {'Bernal Díaz del Castillo', 'Bernal Díaz del Castillo Historia verdadera de la conquista'}  # busto moderno bajo frases de armas y artillería (H5)

def num(n): return n

units_in = A['units']
U = []                       # unidades de A con índice original
for i, u in enumerate(units_in): U.append((i, copy.deepcopy(u)))

def limpia(shots, i):
    out = []
    for s in shots:
        if 'video' in s and s['video'] not in KEEP_VIDEO: log(f'u{i}: fuera vídeo de stock genérico «{s["video"]}»'); continue
        if 'photo' in s and s['photo'] in DROP_PHOTO: log(f'u{i}: fuera «{s["photo"]}»'); continue
        s = {k: v for k, v in s.items() if k != 'lt'}      # los rótulos se reponen con evidencia (rotulos_evidencia.json) tras el casting
        out.append(s)
    return out

def find(shots, pred): return next((k for k, s in enumerate(shots) if pred(s)), None)
def card(shots, typ, **kw):
    return next((k for k, s in enumerate(shots) if s.get('card', {}).get('type') == typ and all(s['card'].get(a) == b for a, b in kw.items())), None)

# ---------------- cambios por unidad (índice de A) ----------------
for i, u in U:
    if u['k'] != 'N': continue
    u['shots'] = limpia(u.get('shots', []), i)
    sh = u['shots']
    if i == 9:       # salida de Cuba y flota (H1, H8)
        for k in sorted([card(sh, 'counter', to=11), card(sh, 'counter', to=500, label='Soldados españoles'), card(sh, 'counter', to=500, label='Los que zarpan · soldados')], reverse=True):
            if k is not None: del sh[k]
        k = card(sh, 'timeline')
        sh[k] = dict(card=dict(type='timeline', header='La conquista, paso a paso', events=[['nov 1518', 'Zarpa de Santiago sin permiso']]), at='dieciocho de noviembre')
        flota = dict(card=dict(type='list', header='10 de febrero de 1519', items=[['11', 'barcos'], ['≈ 500', 'soldados'], ['≈ 100', 'marineros'], ['16', 'caballos'], ['14', 'piezas de artillería']]), at='una flota de once')
        k2 = find(sh, lambda s: s.get('ai', '').endswith('u8_5.jpg'))   # imagen que A tenía bajo «El diez de febrero»
        sh.insert((k2 + 1) if k2 is not None else len(sh), flota)
        log('u9: tarjeta única de flota (11 barcos, ≈500 soldados, ≈100 marineros, 16 caballos, 14 piezas) anclada a «una flota de once»; fuera los dos contadores de 500 y el de 11')
    if i == 11:      # Cozumel (H3, H4)
        k = card(sh, 'map', title='Cozumel, marzo de 1519')
        if k is not None: sh[k]['at'] = 'la isla de Cozumel'
        sh[:] = [s for s in sh if not (s.get('photo') == 'Cozumel Yucatán isla mapa')]
        sh[:] = [s for s in sh if s.get('photo') not in ('Florentine Codex conquest battle', 'Conquest of Mexico painting 17th century', 'Codex Mendoza')]
        sh.append(dict(photo='Florentine Codex conquest battle', src='commons,loc,europeana,smithsonian', at='Los indios le hablan'))
        sh.append(dict(photo='carrack 16th century engraving', src='commons,loc,europeana,smithsonian', at='Un barco había naufragado'))
        sh.append(dict(ai='jobs/cortes/ai_free/u12_0.jpg', at='Gonzalo Guerrero'))      # u12_0 = hombre barbudo tatuado, maya: es Guerrero
        sh.append(dict(ai='jobs/cortes/ai_free/u10_0.jpg', at='convertido en esclavo'))  # u10_0 = español rezando con rosario entre mayas: es Aguilar
        log('u11: tres fotos genéricas sin ancla (11,5 s cada una) sustituidas por dos planos anclados («Los indios le hablan», «dos hombres barbudos» → imagen IA aprobada u10_0 sin usar en A)')
        log('u11: mapa de Cozumel anclado a la palabra; fuera el grabado de galeón con consulta «Cozumel Yucatán isla mapa»; fuera el dron moderno (sin evidencia de lugar)')
    if i == 31:      # «Hacia Tenochtitlan»: cinco planos de 2,4 s dejaban el mapa 0,07 s legible; fuera dos fotos genéricas (armadura, piedra de Tízoc)
        sh[:] = [x for x in sh if x.get('photo') not in ('Tizoc stone', 'Spanish armour 16th century')]
        log('u31: fuera «Tizoc stone» y «Spanish armour 16th century» (relleno genérico bajo «la ciudad más poderosa»); el mapa sube de 2,4 s a ≈4 s')
    if i == 53:      # mapa «noviembre de 1519» con 1,7 s (0,19 s legible): no se lee
        k = card(sh, 'map', title='Tenochtitlan, noviembre de 1519')
        if k is not None: del sh[k]; log('u53: fuera el mapa «Tenochtitlan, noviembre de 1519» (1,7 s en pantalla, 0,19 s legible)')
    if i == 40:      # H13: el contador decía Cholula, la voz dice Tlaxcala
        k = card(sh, 'counter', to=20)
        if k is not None: sh[k]['card']['label'] = 'Días en Tlaxcala'
    if i in (56, 58):   # mapa «Tenochtitlan, noviembre de 1519» reutilizado en mayo de 1520
        k = card(sh, 'map', title='Tenochtitlan, noviembre de 1519')
        if k is not None and i == 58 or (k is not None and i == 56 and card(sh, 'map', title='Tenochtitlan, noviembre de 1519') is not None):
            del sh[k]; log(f'u{i}: fuera el mapa «Tenochtitlan, noviembre de 1519» (la escena es de mayo de 1520)')
    if i == 82:      # cierre: cada plano anclado a lo que dice la frase (archivo resuelto en Actions; se revisa en el casting)
        SRC = 'commons,loc,europeana,smithsonian'
        ai = lambda n: dict(ai=f'jobs/cortes/ai_free/u74_{n}.jpg')
        sh[:] = [dict(**ai(0)),
                 dict(photo='Catedral Metropolitana Ciudad de México', src=SRC, at='ciudades virreinales'),
                 dict(**ai(6), at='una lengua que hablan'),
                 dict(photo='Codex Mendoza Tenochtitlan', src=SRC, at='la pérdida de un mundo'),
                 dict(**ai(3), at='a Cortés no se le puede'),
                 dict(**ai(2), at='Volvamos a aquella noche'),
                 dict(**ai(4), at='trece meses después'),
                 dict(photo='Malintzin Lienzo de Tlaxcala', src=SRC, at='la de Malintzin'),
                 dict(**ai(3), at='Con trece barcos'),
                 dict(**ai(6), at='Esa es la hazaña'),
                 dict(**ai(4), at='cuéntanos en los comentarios'),
                 dict(**ai(0), at='Y si quieres seguir viajando'),
                 dict(**ai(3), at='suscríbete')]
        for x in sh: x.pop('ai_', None)
        log('u82: cierre rehecho con 9 planos anclados (sin racimos de anclas a <3 s) a la frase; fuera la imagen de niños en un aula (u74_5, ajena a 1519) y la consulta «Universidad de México siglo XVI»')
    if i == 82:      # cierre: el mapa del cerco no explica «ciudades virreinales, catedrales, universidades»
        k = card(sh, 'map', title='El cerco de 1521')
        if k is not None: del sh[k]; log('u82: fuera el mapa del cerco de 1521 bajo el balance histórico')
    for s in sh:     # «Sale de Cuba»: el texto que dice la voz es «parte de Cuba» (La Habana, febrero de 1519)
        c = s.get('card')
        if c and c.get('type') == 'timeline':
            c['events'] = [[a, 'Parte de Cuba' if b == 'Sale de Cuba' else b] for a, b in c['events']]
            if c['events'][0][1] == 'Parte de Cuba' and len(c['events']) >= 1 and i != 9: c['events'][0][0] = 'nov 1518'; c['events'][0][1] = 'Zarpa de Santiago'; c['events'].insert(1, ['feb 1519', 'Parte de Cuba'])

# ---------------- aperturas de capítulo (acto → índice de unidad de A) ----------------
ACTOS = {5: ('Medellín', 'Extremadura, 1485 · Cuba, 1518'), 11: ('Las dos lenguas', 'Cozumel y Tabasco · marzo de 1519'),
         22: ('La apuesta', 'Veracruz · 1519'), 32: ('Tlaxcala', 'Septiembre-octubre de 1519'), 45: ('Tenochtitlan', '8 de noviembre de 1519'),
         57: ('La Noche Triste', 'Junio-julio de 1520'), 68: ('Los trece bergantines', '1520-1521'), 80: ('El México que nació', '1521-1547')}
NUM = {k: n for n, k in enumerate(sorted(ACTOS), 1)}
# respiros: (después de la unidad de A, segundos, imagen) — imágenes aprobadas que A solo usó como origen de un clip
RESP = {3: (3.0, 'u1_1'), 44: (2.6, 'u42_0'), 66: (2.4, 'u62_1'), 77: (3.2, 'u70_7')}
GAP = {1: 1.4, 3: 2.2, 8: 1.4, 15: 2.0, 31: 2.0, 44: 2.0, 51: 1.8, 54: 1.6, 64: 1.8, 66: 2.0, 77: 2.0, 78: 2.4, 79: 2.2}
CAPLEAD = 3.2
units, chapters = [], []
NEWIDX = {}
import glob, collections
USED = collections.Counter(os.path.basename(s_['ai']) for _, u_ in U for s_ in u_.get('shots', []) if 'ai' in s_)
FREE = [os.path.basename(p) for p in sorted(glob.glob(os.path.join(HERE, '..', 'cortes', 'ai_free', '*.jpg')))]
FREE = [f for f in FREE if f not in USED]
def srcunit(f): return int(re.match(r'u(\d+)_', f).group(1))
# duración de voz por unidad (align de A)
AL = json.load(open(os.path.join(HERE, '..', 'cortes', 'align.json')))
def dur(i):
    ws = AL.get(str(i), {}).get('words') or []
    return (ws[-1]['t'] + 0.5) if ws else 0
for i, u in U:
    if u['k'] == 'T':        # la tarjeta de título de A (5,5 s) se mantiene: es petición expresa del creador en el render 3 de A
        units.append(u); continue
    if u['k'] != 'N': units.append(u); continue
    u = {k: v for k, v in u.items() if k not in ('voice',)}
    if i in ACTOS:
        t, sub = ACTOS[i]
        u['shots'].insert(0, dict(card=dict(type='capitulo', kicker=f'Capítulo {NUM[i]}', title=t, sub=sub)))
        u['lead'] = CAPLEAD; chapters.append(dict(unit=len(units), title=t))
    u['gap'] = GAP.get(i, 0.9)
    need = 0   # relleno automático desactivado: imágenes sin usar elegidas por proximidad de unidad metían planos ajenos (p. ej. niños en un aula); la cobertura se ancla a mano
    # need = int(dur(i) / 9.0) + 1 - len(u['shots'])
    if need > 0:
        cand = sorted((f for f in FREE if abs(srcunit(f) - i) <= 14), key=lambda f: abs(srcunit(f) - i))[:need]
        for f in cand:
            FREE.remove(f); u['shots'].append(dict(ai=f'jobs/cortes/ai_free/{f}'))
        log(f'u{i}: voz {dur(i):.0f} s con {len(u["shots"])-len(cand)} planos → +{len(cand)} imágenes aprobadas sin usar de unidades próximas ({", ".join(cand)})')
    NEWIDX[i] = len(units)
    units.append(u)
    if i in RESP:
        secs, img = RESP[i]; units.append(dict(k='M', secs=secs, shots=[dict(ai=f'jobs/cortes/ai_free/{img}.jpg')]))
# (el motor antepone «0:00 Introducción»; mi entrada unit=0 hacía fallar el montaje final: StopIteration en engine.py:1101, render 1 → incidencia propia)

job = {k: v for k, v in A.items() if k not in ('units', 'permitir_rerender', 'qpicks', 'rev', 'picks')}
job.update(id='cortes_reed', stage=stage, perfil='editorial', partir_largos=False, max_shot=11.0, min_shot=1.6, anchor_lead=0.1,
           anclas=dict(reordenar=True), reuse={'max': 1}, seguro=True, seed=1519,
           title='Hernán Cortés: la caída de Tenochtitlan (reedición)', chapters=chapters, qpicks=A.get('qpicks', {}), picks={})
job['audio'] = dict(voice_db=-20, bed_db={}, inter_db=-22, pause_stretch=1.0, pause_cap=1.0, gap_n=1.4, gap_q=1.0,
                    duck=dict(up=-21, down=-29.5, attack=0.3, release=1.1, hold=0.5, nivelar_k=1.0, max_boost=15))
job['units'] = units
job['permitir_rerender'] = ''
job['qpicks'].update({'photo:Catedral Metropolitana Ciudad de México': [2, 0], 'photo:Codex Mendoza Tenochtitlan': [2],
    # casting 3: candidatos curados por A que no son lo que dice la frase
    'photo:Map of Mexico-Tenochtitlan 16th century': [2, 4],   # fuera migración de Aztlán 1704, Lienzo de Quauhquechollan, Culhuacán, mapa Sigüenza
    'photo:Salamanca universidad siglo XVI': [0, 4, 5, 6]})     # fuera hornacina de Tordesillas y libro de literatura
# align.json con los índices nuevos (las palabras son las mismas: misma locución)
al2 = {}
for old, new in NEWIDX.items():
    if str(old) in AL:
        v = AL[str(old)]; url = job['units'][new].get('url', '')
        al2[str(new)] = dict(key=f"{new}:{url[-40:]}", words=v['words'])
json.dump(al2, open(os.path.join(HERE, 'align.json'), 'w', encoding='utf-8'), ensure_ascii=False)
json.dump(job, open(os.path.join(HERE, 'job.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
open(os.path.join(HERE, 'reedicion', 'CAMBIOS_build.log'), 'w', encoding='utf-8').write('\n'.join(LOG) + '\n')
Ns = [u for u in units if u['k'] == 'N']
print(f'unidades {len(units)} (voz {len(Ns)}, M {sum(u["k"]=="M" for u in units)}, B {sum(u["k"]=="B" for u in units)}) · planos {sum(len(u.get("shots", [])) for u in units)} · capítulos {len(chapters)}')
