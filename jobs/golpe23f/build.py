# -*- coding: utf-8 -*-
"""23-F: ¿quién sabía qué? Construye job.json. Uso: python3 jobs/golpe23f/build.py [stage]
Voz: 82 unidades ElevenLabs (voz_plan.json), partidas por párrafo con fabrica/cortes.py (sin regenerar).
Imagen: facsímiles oficiales de La Moncloa (recortes 16:9 con ficha), imágenes IA aprobadas (auditoria_visual.json) y tarjetas.
Asignación: anclas por frase; tarjetas fijadas a mano en la frase que las motiva; el resto lo reparte un asignador por etiquetas
(sin repetir el mismo plano seguido, con hueco mínimo entre usos)."""
import json, os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'fabrica'))
import cortes
HERE = os.path.dirname(os.path.abspath(__file__)); JID = 'golpe23f'
stage = sys.argv[1] if len(sys.argv) > 1 else 'cast'
J = lambda f: json.load(open(os.path.join(HERE, f), encoding='utf-8'))
AI = J('recursos.json')['ai']; AUD = J('auditoria_visual.json')
VT = J('voz_textos.json'); NU = len(VT); assert NU == 82
PS = [[p.strip() for p in x['t'].split('\n') if p.strip()] for x in VT]

def A(k, **kw):
    assert k in AI and AUD.get(k, {}).get('estado') in ('aprobada', 'revisable'), f'imagen IA no aprobada: {k}'
    return dict(ai=AI[k], **kw)
IMG = f'jobs/{JID}/archivo/img/'
def L(name, **kw):
    assert os.path.exists(os.path.join(HERE, 'archivo', 'img', name + '.jpg')), name
    f = json.load(open(os.path.join(HERE, 'archivo', 'img', name + '.json')))
    assert f.get('revisado') and f.get('uso') in ('OK', 'RETRATO'), f'ficha no revisada: {name}'
    return dict(image=IMG + name + '.jpg', **kw)
def C(card): return dict(card=card)
def ficha(name, role): return C(dict(type='ficha', name=name, role=role))
def lista(header, items): return C(dict(type='list', header=header, items=items))
def versus(title, l, r, ll=(), lr=()): return C(dict(type='versus', title=title, left=dict(name=l, lines=list(ll), color=ROJO), right=dict(name=r, lines=list(lr), color=AZUL)))
def counter(to, label): return C(dict(type='counter', to=to, label=label))
def tline(header, ev): return C(dict(type='timeline', header=header, events=ev, anim='rapida'))
def quote(text, attrib): return C(dict(type='quote', text=text, attrib=attrib))
def mapa(title, bbox, pts): return C(dict(type='map', title=title, bbox=bbox, pulse=True, anim='rapida', points=[dict(name=n, lon=x, lat=y) for n, x, y in pts], arrows=[], links=[]))
ROJO = [170, 60, 50]; AZUL = [88, 128, 176]
ESP = [-10.5, 35.3, 5.0, 44.3]; MAD = ('Madrid', -3.70, 40.42); VAL = ('Valencia', -0.38, 39.47)

# ---- etiquetas de las imágenes IA (qué enseña cada una) ----
TAGS = dict(
 archivo_cajas='archivo papeles desclasificado', armada_escalinata='armada congreso noche entrada', autobuses_cortes='guardias congreso noche autobuses',
 avion_pista='avion armada noche', bar_tv='pueblo radio tv noticia', brunete_cuartel='tanques brunete madrid militares noche',
 carpetas_sellos='papeles informe archivo desclasificado cesid', cesid_sala='cesid inteligencia informe', convoy_carretera='tanques convoy militares noche madrid',
 cuartel_1980='militares ejercito clima mandos', despacho_telefono='zarzuela rey llamada despacho', diputados_suelo='congreso guardias diputados golpe',
 equipo_tve='tve mensaje rey grabacion equipo', general_en_pie='congreso diputados golpe guardias', hemiciclo_vacio='congreso vacio hipotesis ausencia final',
 juicio_militar='juicio sentencia', manos_marcando='llamada telefono militares', mesa_papeles='papeles investigacion hipotesis ausencia',
 nota_interior='papeles nota informe cesid rumor', prado_del_rey='tve tanques prado', prensa_quiosco='prensa clima rumor', prision_puerta='prision sentencia indulto',
 puerta_entreabierta='ausencia misterio hipotesis', radio_salon='radio noticia pueblo clima', radios_jeep='radio militares madrid noche', reunion_mandos='mandos reunion rey ejercito junta',
 salida_diputados='congreso final diputados', sastreria='sastreria', telex_vacio='telex zarzuela valencia', tipex_manos='encubrimiento informe cesid papeles',
 tv_mensaje='mensaje rey pueblo tv', uniforme_espaldas='rey zarzuela despacho', v_amanecer='amanecer final', v_congreso='congreso exterior',
 valencia_plaza='valencia tanques milans', valencia_tanques='valencia tanques milans', votacion_hemiciclo='congreso votacion apertura',
 washington_1981='washington haig', zarzuela_noche='zarzuela rey noche',
 milans_despacho='valencia milans despacho noche', tanques_madrid='tanques madrid noche brunete convoy', guardia_pasillo='guardias congreso noche golpe',
 sabino_telefono='zarzuela llamada despacho rey', radio_estudio='radio noticia pueblo', funeral_clima='clima ejercito prensa', junta_mandos='junta mandos reunion rey ejercito',
 congreso_galeria='congreso diputados golpe guardias', tve_estudio='tve mensaje grabacion prado', cabina_noche='llamada telefono noche misterio', firma_documento='papeles informe nota rey')
for _k in list(AI):
    if '__' in _k: TAGS[_k] = TAGS[_k.split('__')[0]]
assert set(TAGS) == set(AI), (set(AI) ^ set(TAGS))
BASE = lambda k: k.split('__')[0]

# ---- recortes de facsímiles por documento (orden de páginas) ----
def crops(doc, pages=None):
    d = os.path.join(HERE, 'archivo', 'img')
    fs = sorted((f[:-4] for f in os.listdir(d) if f.startswith(doc + '_p') and re.search(r'_c\d\.jpg$', f)),
                key=lambda s: (int(re.search(r'_p(\d+)_', s).group(1)), s))
    if pages: fs = [f for f in fs if int(re.search(r'_p(\d+)_', f).group(1)) in pages]
    from PIL import Image as _I; import numpy as _np
    fs = [f for f in fs if (_np.array(_I.open(os.path.join(d, f + '.jpg')).convert('L')) < 140).mean() >= 0.012]  # fuera recortes en blanco
    return fs
DOC = {'d008': crops('d008'), 'd034': crops('d034', [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13]), 'd035': crops('d035', [1, 2, 3, 4]),
       'd112': crops('d112'), 'd138': crops('d138'), 'd018': crops('d018'),
       'd030a': crops('d030', [1]), 'd030s': crops('d030', [7]), 'd030g': crops('d030', [2, 3, 4, 5, 6])}
PTR = {k: 0 for k in DOC}

# ---- plan por unidad: etiquetas temáticas, documento (doc, fracción de planos que son recortes) y tarjetas fijadas ----
T = {
 0: 'congreso votacion golpe guardias rey', 1: 'papeles desclasificado archivo informe', 2: 'papeles noche congreso', 3: 'clima ejercito prensa',
 4: 'ejercito clima mandos radio', 5: 'prensa mandos reunion', 6: 'congreso nota', 7: 'papeles hipotesis', 8: 'congreso votacion guardias autobuses',
 9: 'congreso diputados golpe radio noticia', 10: 'misterio hipotesis ausencia', 11: 'zarzuela papeles rey', 12: 'zarzuela rey llamada despacho',
 13: 'llamada brunete tanques madrid', 14: 'tanques brunete convoy madrid', 15: 'zarzuela rey mandos junta llamada', 16: 'zarzuela rey llamada mandos',
 17: 'valencia milans tanques', 18: 'valencia milans tanques noche', 19: 'armada congreso noche entrada', 20: 'llamada telefono zarzuela',
 21: 'llamada telefono guardias congreso', 22: 'papeles guardias informe', 23: 'autobuses guardias congreso convoy', 24: 'valencia radio guardias tanques',
 25: 'radio prado tanques tve', 26: 'llamada tve prado tanques', 27: 'tve prado tanques', 28: 'telex zarzuela', 29: 'telex zarzuela mandos rey llamada',
 30: 'ausencia llamada misterio', 31: 'armada mandos junta reunion', 32: 'armada congreso', 33: 'armada entrada congreso noche', 34: 'avion armada noche',
 35: 'armada hipotesis', 36: 'tve mensaje equipo grabacion rey', 37: 'mensaje rey tv pueblo', 38: 'rey llamada telefono despacho telex', 39: 'rey llamada telefono despacho telex',
 40: 'rey valencia telex', 41: 'telex ausencia', 42: 'madrid brunete tanques llamada', 43: 'militares llamada congreso', 44: 'valencia telex amanecer', 45: 'amanecer final',
 46: 'cesid inteligencia', 47: 'cesid inteligencia informe', 48: 'cesid inteligencia informe', 49: 'cesid informe', 50: 'cesid informe papeles', 51: 'cesid informe',
 52: 'cesid informe papeles', 53: 'encubrimiento informe cesid papeles', 54: 'cesid informe papeles', 55: 'cesid papeles', 56: 'nota cesid papeles rumor',
 57: 'nota cesid rumor', 58: 'nota rumor papeles', 59: 'ausencia rumor', 60: 'zarzuela papeles rey', 61: 'sastreria papeles', 62: 'papeles reunion mandos',
 63: 'mandos ejercito reunion', 64: 'mandos ejercito reunion', 65: 'mandos rey reunion', 66: 'juicio', 67: 'juicio sentencia', 68: 'prision sentencia indulto juicio',
 69: 'juicio ausencia sentencia', 70: 'hipotesis papeles', 71: 'hipotesis papeles zarzuela', 72: 'hipotesis armada avion', 73: 'hipotesis cesid papeles', 74: 'hipotesis misterio',
 75: 'washington haig exterior', 76: 'ausencia archivo papeles', 77: 'archivo papeles ausencia', 78: 'ausencia misterio', 79: 'rey hipotesis final', 80: 'hipotesis final ausencia', 81: 'final hemiciclo amanecer'}
DOCS = {22: ('d008', .5), 23: ('d008', .5), 24: ('d008', .5), 25: ('d008', .4), 26: ('d008', .3), 6: ('d018', .4), 46: ('d034', .4), 47: ('d034', .55), 48: ('d034', .5),
        49: ('d035', .5), 50: ('d035', .6), 51: ('d035', .5), 52: ('d035', .5), 53: ('d035', .5), 54: ('d035', .4), 55: ('d035', .3), 56: ('d112', .35), 57: ('d112', .35),
        58: ('d112', .35), 60: ('d030a', .6), 61: ('d030s', .8), 62: ('d030g', .5), 63: ('d030g', .5), 64: ('d030g', .5), 65: ('d030g', .3), 75: ('d138', .6)}
# tarjetas y planos fijados: (unidad) -> [(ancla, plano)]; ancla = (párrafo, frase) | texto literal presente en la unidad
PIN = {
 80: [('Que Armada, su antiguo preceptor', 'juicio_militar__t')],
 61: [('Una tarjeta de una sastrería', 'sastreria')],
 34: [((0, 0), 'avion_pista')],
 0: [((0, 0), ficha('23 de febrero de 1981', '18:22 · Congreso de los Diputados · votación de investidura'))],
 1: [('En febrero de dos mil veintiséis', counter(156, 'documentos oficiales desclasificados · febrero de 2026'))],
 6: [('El veintinueve de enero', ficha('29 de enero de 1981', 'Suárez dimite · Calvo-Sotelo, candidato a la investidura'))],
 8: [('El hombre que los manda', ficha('Antonio Tejero Molina', 'Teniente coronel de la Guardia Civil · 48 años'))],
 11: [((0, 0), ficha('«Sucinto relato de los sucesos…»', '34 páginas · versión de la Zarzuela, sin firma ni fecha'))],
 12: [('Armada es entonces', ficha('Alfonso Armada', 'Segundo jefe del Estado Mayor del Ejército · exsecretario general de la Casa del Rey'))],
 13: [('Hacia las siete', ficha('General Juste', 'Jefe de la División Acorazada Brunete'))],
 14: [((0, 0), quote('Esto cambia totalmente la situación', 'General Juste · según el relato de la Zarzuela')),
      ('Una: Juste esperaba', versus('Dos lecturas', 'Juste esperaba a Armada', 'Juste no sabía nada', ['creía que Armada actuaba con el respaldo del Rey'], ['solo reaccionaba a un rumor']))],
 15: [('para que los secretarios', 'sabino_telefono__l'), ('Y el Rey, según este relato', lista('Las cuatro decisiones del Rey (según el relato)', [['1', 'No autorizar a Armada a ir a la Zarzuela'], ['2', 'La Junta de Jefes de Estado Mayor dirige lo militar'], ['3', 'Hablar con todas las capitanías generales'], ['4', 'Secretarios de Estado asumen las funciones del Gobierno']]))],
 17: [((0, 0), mapa('Madrid · Valencia', ESP, [MAD, VAL])), ('El capitán general', ficha('Jaime Milans del Bosch', 'Capitán general de la Tercera Región Militar · Valencia · 65 años'))],
 19: [((0, 0), ficha('20:10 · «la contraseña»', 'Según el relato, Armada conoce la contraseña para entrar en el Congreso'))],
 21: [('Dice «solo obedezco', quote('solo obedezco a Milans', 'Tejero · según el relato de la Zarzuela'))],
 23: [((0, 0), tline('Registro de la Guardia Civil · 23-F', [['18:20', 'Noticias por radio sobre las Cortes'], ['19:10', 'Rumor: la fuerza que rodea el Congreso se retira'], ['19:20', 'Siete autobuses del Parque'], ['20:00', 'Convoy militar por la carretera de Irún']]))],
 24: [((0, 0), tline('Registro de la Guardia Civil · 23-F', [['20:10', '«Radio Valencia»: estado de sitio'], ['20:15', '«No obedecen al director general»'], ['20:35', 'Radio Nacional «ocupada»']]))],
 25: [('Veinte cuarenta', ficha('20:40 · CESID', 'La Junta ordena proteger Radio Nacional y Televisión'))],
 27: [('Y, a las nueve y media', ficha('21:30 · Prado del Rey', 'Los militares se retiran del centro de Televisión Española'))],
 28: [((0, 0), ficha('22:30 · Télex de la Zarzuela', '«Orden constitucional dentro de la legalidad vigente»'))],
 29: [('Es la mayor crítica', versus('¿Tardó?', 'Los críticos', 'Los defensores', ['cuatro horas con el Congreso en manos de Tejero'], ['llamó a todos los capitanes generales']))],
 36: [('A las doce de la noche', ficha('00:00 · El Rey graba el mensaje', 'Uniforme de capitán general · Palacio de la Zarzuela'))],
 37: [((0, 0), ficha('01:12 · El mensaje sale al aire', 'Televisión Española'))],
 38: [('«Cualquier golpe', quote('Cualquier golpe de Estado no podrá escudarse en el Rey, es contra el Rey', 'Las seis frases · según el relato de la Zarzuela'))],
 39: [('«Juro que ni', quote('Juro que ni abdicaré la Corona ni abandonaré España', 'Quinto punto · según el relato de la Zarzuela'))],
 44: [('A las seis y diez', ficha('06:10 · Télex desde Valencia', 'Bando de anulación firmado por Milans del Bosch'))],
 49: [((0, 0), ficha('Informe sobre la participación de miembros de la AOME (CESID)', '8 páginas · Moncloa, documentos desclasificados'))],
 51: [('El informe da nombres', lista('Según el informe de la AOME', [['Capitán García Almenta', 'conocía los hechos'], ['Capitán Gómez Iglesias', 'conocía los hechos'], ['Sargento Miguel Sales', 'conocía los hechos'], ['Cabo Monge Segura', 'conocía los hechos'], ['Comandante Cortina', '«no está comprobado»']]))],
 52: [((0, 0), counter(4, 'hombres del CESID que sabían de antemano lo que iba a ocurrir'))],
 53: [('Y luego, lo del encubrimiento', 'tipex_manos'), ('Una operación que existía', ficha('Operación Míster', 'Se corrigieron fechas para justificar los movimientos del 23-F'))],
 55: [('Los papeles no lo dicen', ficha('Los papeles no lo dicen', '¿Sabía el director del CESID? ¿El Gobierno? ¿El Rey?'))],
 56: [('Es de mil novecientos', ficha('5 de febrero de 1982', 'Nota interior · 14 días antes del juicio'))],
 60: [((0, 0), ficha('14 de diciembre de 1981', 'Carta de Sabino Fernández Campo al director del CESID'))],
 66: [('el presidente ordena', 'juicio_militar__c'), ((0, 0), ficha('19 de febrero de 1982', 'Comienza el juicio · 33 procesados · Consejo Supremo de Justicia Militar'))],
 67: [((0, 0), lista('Sentencia · 3 de junio de 1982', [['Milans del Bosch', '30 años'], ['Tejero', '30 años'], ['Armada', '6 años (según la prensa de la época)']]))],
 68: [('Armada, Milans y Tejero', 'prision_puerta__c'), ((0, 0), lista('Tribunal Supremo · 1983', [['Armada', '30 años'], ['Milans del Bosch', '30 años'], ['Tejero', '30 años']]))],
 69: [((0, 0), counter(33, 'procesados · tres cabecillas y un puñado de ejecutores'))],
 70: [('Primera hipótesis', ficha('Primera hipótesis', 'El Rey fue el instigador, o lo supo y lo consintió'))],
 71: [('El veredicto de los papeles', ficha('Veredicto de los papeles', 'Ninguna prueba documental de que el Rey instigase el golpe'))],
 72: [((0, 0), ficha('Segunda hipótesis', 'Armada era el cerebro'))],
 73: [((0, 0), ficha('Tercera hipótesis', 'El CESID participó en el golpe'))],
 74: [((0, 0), ficha('Cuarta hipótesis', 'Un doble plan: golpe «duro» y golpe «blando»'))],
 75: [((0, 0), ficha('Quinta hipótesis', 'Influencias exteriores')), ('Dice, como mucho', 'washington_1981')],
 76: [('En lo publicado', lista('Lo que falta', [['Llamadas del Rey', 'sin grabaciones'], ['Zarzuela · Moncloa · mandos', 'sin conversaciones completas'], ['Sumario judicial', 'no publicado completo'], ['Los «otros»', 'ningún documento los identifica']]))],
 78: [((0, 0), lista('Tres preguntas abiertas', [['1', 'Quiénes eran esos «otros»'], ['2', 'Qué le dijo Armada al Rey esa tarde'], ['3', 'Qué sabía la dirección del CESID']]))],
 81: [('Los puedes leer', ficha('Léelos tú mismo', 'lamoncloa.gob.es · documentos desclasificados del 23-F'))],
}
TIT = {0: 'El 23-F: ¿quién sabía qué?', 3: 'El clima', 8: 'El asalto', 11: 'El relato de la Zarzuela', 17: 'Valencia', 22: 'Hora a hora', 28: 'El télex de las 22:30',
       31: 'La solución Armada', 36: 'El mensaje del Rey', 38: 'Los seis puntos', 42: 'La madrugada', 46: 'El CESID', 49: 'El informe de la AOME', 56: 'La nota de 1982',
       60: 'La carta de la Zarzuela', 66: 'El juicio', 70: 'Las hipótesis', 76: 'Lo que falta', 79: 'Lo que dicen los papeles'}
RESP = {8: dict(secs=3.0, shots=[A('hemiciclo_vacio__l')]), 28: dict(secs=3.0, shots=[A('telex_vacio')]), 66: dict(secs=3.2, shots=[A('juicio_militar__r')]), 79: dict(secs=3.4, shots=[A('v_amanecer__r')])}
MUS = {0: ('tema', 0.0), 3: ('capitulo', 30.0), 8: ('tension', 120.0), 11: (None, None), 17: ('tension', 200.0), 21: ('capitulo', 120.0), 28: ('tema', 114.0),
       31: ('tension', 60.0), 36: ('capitulo', 100.0), 38: (None, None), 42: ('tension', 120.0), 46: ('tema', 114.0), 49: ('tension', 200.0), 56: ('capitulo', 30.0),
       60: ('tema', 0.0), 66: ('capitulo', 120.0), 70: ('tema', 114.0), 76: (None, None), 79: ('capitulo', 100.0)}

# ---- asignador ----
ERR = []
def frases(n):
    """Fragmentos de ancla: frases; las de más de 22 palabras se parten en comas/dos puntos para no dejar planos largos."""
    out = []
    for p, par in enumerate(PS[n]):
        for s_, f in enumerate([f for f in re.split(r'(?<=[.!?…»])\s+', par) if f.strip()]):
            if len(f.split()) <= 22: out.append((p, s_, f)); continue
            partes = re.split(r'(?<=[,;:])\s+', f); acc = ''
            for q in partes:
                acc = (acc + ' ' + q).strip() if acc else q
                if len(acc.split()) >= 7: out.append((p, s_, acc)); acc = ''
            if acc:
                if out and out[-1][1] == s_ and out[-1][0] == p and len(acc.split()) < 6: out[-1] = (p, s_, out[-1][2] + ' ' + acc)
                else: out.append((p, s_, acc))
    fin = []
    def parte(p, s_, f):
        w = f.split()
        if len(w) <= 19: fin.append((p, s_, f)); return
        mid = len(w) // 2; best = None
        for j in range(5, len(w) - 5):
            if w[j].lower() in ('que', 'y', 'pero', 'porque', 'con', 'cuando', 'donde', 'como', 'mientras', 'si', 'sin', 'para'):
                if best is None or abs(j - mid) < abs(best - mid): best = j
        j = best if best is not None else mid
        parte(p, s_, ' '.join(w[:j])); parte(p, s_, ' '.join(w[j:]))
    for p, s_, f in out: parte(p, s_, f)
    return fin
def posicion(n, fr, a):
    if isinstance(a, tuple):
        for i, (p, s_, f) in enumerate(fr):
            if (p, s_) == a: return (i, 0), f[:34]
        ERR.append(f'U{n}: ancla {a}'); return (0, 0), fr[0][2][:34]
    for i, (p, s_, f) in enumerate(fr):
        k = f.find(a)
        if k >= 0: return (i, k), f[k:k + 34]
    for i in range(len(fr) - 1):                     # la ancla cruza dos fragmentos
        j = (fr[i][2] + ' ' + fr[i + 1][2]).find(a)
        if j >= 0: return (i, j), a[:34]
    ERR.append(f'U{n}: «{a}» no está'); return (0, 0), fr[0][2][:34]

USOS = {}                       # recurso -> [t...]
RECI = []                      # últimos recursos IA (base) usados
def elegir_ai(tags, t, prev):
    cand = []
    for k, tg in TAGS.items():
        b = BASE(k)
        if b in RECI[-2:]: continue
        sc = sum(len(tags) - tags.index(x) for x in set(tg.split()) & set(tags))
        if b in ('sastreria', 'washington_1981') and sc == 0: continue  # solo donde su tema sale en la locución
        u = USOS.get(k, []); ub = sum(len(USOS.get(x, [])) for x in (b, b + '__l', b + '__r', b + '__c', b + '__t'))
        pen = (300 if u and t - u[-1] < 430 else 0) + (50000 if len(u) >= 3 else 0) + len(u) * 6 + ub * 2 - sc + (5000 if sc == 0 else 0)
        cand.append((pen, k))
    cand.sort(); return cand[0][1]

tcur = 0.0; prev_ai = None
PLAN = {}
for n in range(NU):
    for _sh in RESP.get(n, {}).get('shots', []):
        _k = next((k for k in AI if AI[k] == _sh.get('ai')), None); USOS.setdefault(_k, []).append(tcur); RECI.append(BASE(_k))
    fr = frases(n); words = sum(len(f.split()) for _, _, f in fr); tags = T[n].split()
    cum = []; c = 0
    for _, _, f in fr: cum.append(c); c += len(f.split())
    pins = [(posicion(n, fr, a), s_) for a, s_ in PIN.get(n, [])]
    ocup = {p[0][0][0] for p in pins}
    objetivo = max(1, round(words / 20))
    anchors = {i: s_ for (pos, at), s_ in [((pp[0], pp[1]), x) for pp, x in pins] for i in [pos[0]]}
    anchors = {}
    for (pos, at), s_ in pins: anchors[pos[0]] = ((pos, at), s_)
    # autos: huecos por palabras acumuladas; se coloca un ancla cuando la distancia a la anterior supera ~20 palabras
    last = None
    for i in range(len(fr)):
        if i in anchors: last = cum[i]; continue
        if last is None or cum[i] - last >= 13:
            # no pegado a un ancla fijada
            if i + 1 in anchors and cum[i + 1] - cum[i] < 6: continue
            if i - 1 in anchors and cum[i] - cum[i - 1] < 6 and last is not None: continue
            anchors[i] = (((i, 0), fr[i][2][:34]), None); last = cum[i]
    if 0 not in anchors: anchors[0] = (((0, 0), fr[0][2][:34]), None)
    out = []
    for i in sorted(anchors):
        (pos, at), s_ = anchors[i]
        if isinstance(s_, str): s_ = A(s_)
        tt = tcur + cum[i] / 2.7
        if s_ is None:
            docn = DOCS.get(n)
            if docn and DOC[docn[0]] and PTR[docn[0]] < len(DOC[docn[0]]) and (len(out) % max(1, round(1 / docn[1])) == 0 or docn[1] >= .6):
                nm = DOC[docn[0]][PTR[docn[0]]]; PTR[docn[0]] += 1; s_ = L(nm)
            else:
                s_ = A(elegir_ai(tags, tt, prev_ai))
        sh = dict(s_); sh['at'] = at; out.append(sh)
        key = next((k for k in AI if AI[k] == s_.get('ai')), None) if s_.get('ai') else (s_.get('image') or str(s_.get('card')))
        USOS.setdefault(key, []).append(tt)
        if s_.get('ai'): prev_ai = key; RECI.append(BASE(key))
    PLAN[n] = out
    tcur += words / 2.7 + 1.5

# ---- construcción ----
def limpia(d): return {k: v for k, v in d.items() if v is not None}
units, chapters = [], []
for n in range(NU):
    ps = PS[n]; url = f'jobs/{JID}/voces/v{n:02d}.mp3'
    tramos, grupos = cortes.cortes(os.path.join(HERE, '..', '..', url), ps)
    assert sum(len(g) for g in grupos) == len(ps)
    texts = ['\n\n'.join(ps[k] for k in g) for g in grupos]
    asign = [[] for _ in grupos]; gi = 0
    for sh in PLAN[n]:
        at = sh['at']
        while gi < len(grupos) and at not in texts[gi]: gi += 1
        assert gi < len(grupos), f'ancla «{at}» no está en la unidad {n} o está fuera de orden'
        asign[gi].append(limpia(sh))
    k = 0
    while k < len(grupos):
        if not asign[k] and len(grupos) > 1:
            j = k - 1 if k > 0 else k + 1; lo, hi = min(j, k), max(j, k)
            grupos[lo:hi + 1] = [grupos[lo] + grupos[hi]]; asign[lo:hi + 1] = [asign[lo] + asign[hi]]
            tramos[lo:hi + 1] = [[tramos[lo][0], round(tramos[hi][0] + tramos[hi][1] - tramos[lo][0], 3)]]
            texts[lo:hi + 1] = ['\n\n'.join(ps[x] for x in grupos[lo])]; k = 0; continue
        k += 1
    if n in RESP: units.append(dict(k='M', **RESP[n]))
    if n in MUS: tr, off = MUS[n]; units.append(dict(k='B', **({'track': tr} if tr else {}), **({'offset': off} if off is not None else {})))
    if n in TIT: chapters.append(dict(unit=len(units), title=TIT[n]))
    for g, (ta, td), txt, sh in zip(grupos, tramos, texts, asign):
        u = dict(k='N', n=n, text='[serious] ' + txt, url=url, shots=sh, gap=1.1 if g[-1] == len(ps) - 1 else 0.7)
        if len(grupos) > 1: u['clip'] = [ta, td]
        units.append(u)

assert not ERR, ERR
cs = json.load(open(os.path.join(HERE, '..', 'calvosotelo', 'job.json'), encoding='utf-8'))
job = dict(id=JID, title='23-F: ¿quién sabía qué? El golpe de 1981 minuto a minuto, con las hipótesis en disputa', channel='DocuVox', stage=stage, perfil='editorial',
           align=True, align_model='small', no_pad=True, reuse={'max': 3, 'gap': 420}, auto_sfx={}, sfx_max=0,
           max_shot=9.5, partir_largos=False, min_shot=1.6, anchor_lead=0.1,
           theme={'base': 'guerra_moderna', 'grade': 'neutro', 'dim': [158, 158, 150]},
           music={k: v for k, v in cs['music'].items() if k != 'clima'}, audio=cs['audio'], tempo=1.0, parts=3, codec='hevc', max_kbps=750, audio_kbps='112k',
           intro=['assets/intro/docuvox.mp4'], seed=1981, seguro=True, chapters=chapters, units=units)
if os.environ.get('RERENDER'): job['permitir_rerender'] = os.environ['RERENDER']
json.dump(job, open(os.path.join(HERE, 'job.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
Ns = [u for u in units if u['k'] == 'N']
import collections
print(f'unidades {len(units)} (voz {len(Ns)}, música {sum(u["k"] == "B" for u in units)}) · planos {sum(len(u.get("shots", [])) for u in units)} · capítulos {len(chapters)}')
print('usos máx:', collections.Counter(len(v) for v in USOS.values()))
print('IA sin usar:', [k for k in AI if k not in USOS])
