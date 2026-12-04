# -*- coding: utf-8 -*-
"""Construye job.json de cortes (Hernán Cortés). Uso: python3 build.py [stage] (por defecto cast)."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from visual_a import VIS_A
from visual_b import VIS_B
VIS = {**VIS_A, **VIS_B}
stage = sys.argv[1] if len(sys.argv) > 1 else 'cast'
J = lambda f: json.load(open(os.path.join(HERE, f)))
VP = J('voz_plan.json'); MUS = J('musica.json')
def _voz(n):  # voz versionada en el repo si ya se descargó; si no, marcador que rellena fabrica/voces.py (nunca URLs firmadas)
    rel = f'jobs/cortes/voces/v{int(n):02d}.mp3'
    return rel if os.path.exists(os.path.join(HERE, 'voces', f'v{int(n):02d}.mp3')) else f'voz:{int(n):02d}'
R = J('recursos.json'); AI = R.get('ai', {})
SEP = [200, 160, 100]; ROJO = [170, 50, 45]; AMB = [214, 150, 60]; AZ = [88, 128, 176]
def pt(n, lo, la): return dict(name=n, lon=lo, lat=la)
MAPS = {
 'u9_6': dict(bbox=[-92, 17, -80, 25], title='Cozumel, marzo de 1519', points=[pt('Cuba', -80.5, 22.2), pt('Cozumel', -86.9, 20.4)], arrows=[dict(path=[(-81.5, 22.8), (-86.5, 20.8)], color=AMB, label='La flota')]),
 'u13_2': dict(bbox=[-95.5, 17, -90, 21], title='Centla, Tabasco', points=[pt('Centla', -92.65, 18.4)]),
 'u19_1': dict(bbox=[-98.5, 18, -95, 20.5], title='San Juan de Ulúa, 1519', points=[pt('San Juan de Ulúa', -96.12, 19.2)]),
 'u27_2': dict(bbox=[-98, 18.5, -95.5, 20.5], title='Villa Rica de la Vera Cruz', points=[pt('Veracruz', -96.13, 19.2), pt('Cempoala', -96.4, 19.45)]),
 'u28_0': dict(bbox=[-100.5, 18, -95.5, 20.5], title='Hacia Tenochtitlan', points=[pt('Veracruz', -96.13, 19.2), pt('Tlaxcala', -98.2, 19.3), pt('Tenochtitlan', -99.13, 19.43)],
               arrows=[dict(path=[(-96.1, 19.3), (-98.1, 19.35), (-99.0, 19.42)], color=AMB, label='La marcha')]),
 'u62_9': dict(bbox=[-99.5, 19.0, -98.6, 19.8], title='El lago de Texcoco', points=[pt('Tenochtitlan', -99.13, 19.43), pt('Texcoco', -98.88, 19.51), pt('Tlacopan', -99.21, 19.46)]),
 'u73_5': dict(bbox=[-104, 16, -94, 23], title='Ciudad de México, 1522', points=[pt('Ciudad de México', -99.13, 19.43)]),
}
def card_d(s):
    t, ti, d = s[1], s[2], s[3]
    if t == 'counter': return dict(type='counter', to=d['valor'], label=f"{ti} · {d['unidad']}")
    if t == 'timeline': return dict(type='timeline', header=ti, events=[list(e) for e in d['eventos']])
def _c(d): return {k: v for k, v in d.items() if v is not None}
def shot(n, j, s):
    key = f'u{n}_{j}'; t = s[0]
    if t == 'p':
        lt = s[2].split(';') if len(s) > 2 and s[2] else None
        return _c(dict(photo=s[1], src='commons,loc,europeana,smithsonian', lt=lt))
    if t in 'av' and os.path.exists(os.path.join(HERE, 'clips_ia', f'{key}.mp4')): return {'file': f'jobs/cortes/clips_ia/{key}.mp4', 'video_ia': key}
    if t == 'a': return {'ai': AI[key]} if key in AI else None
    if t == 'v':
        vf = f'jobs/cortes/video_ia/{key}.mp4'
        if os.path.exists(os.path.join(HERE, 'video_ia', f'{key}.mp4')): return {'file': vf, 'kenburns': key}  # zoom sobre fija: NO es metraje
        return {'ai': AI[key]} if key in AI else None
    if t == 'm': return {'card': dict(type='map', **MAPS[key])} if key in MAPS else None
    if t == 'd': return {'card': card_d(s)}
    return None
import re, math
# ---- capa de archivo real (Commons/LOC/Europeana): obras de época, códices, retratos, mapas ----
ARCH = [
 (r'Cort[ée]s', 'Hernán Cortés portrait', 'Hernán Cortés;conquistador'),
 (r'Moctezuma', 'Moctezuma II', 'Moctezuma II;huey tlatoani mexica'),
 (r'Malin|Marina\b', 'Malinche Lienzo de Tlaxcala', None),
 (r'Tlaxcal', 'Lienzo de Tlaxcala', None),
 (r'Cholula', 'Cholula Lienzo de Tlaxcala', None),
 (r'Tenochtit|calzada|lago', 'Tenochtitlan map 1524 Nuremberg', None),
 (r'templo|sacrifici|Huitzilopochtli|dioses', 'Codex Magliabechiano', None),
 (r'Alvarado|Tóxcatl|fiesta', 'Pedro de Alvarado', None),
 (r'Noche|huida|retirada', 'Noche Triste conquista de México pintura', None),
 (r'Otumba', 'Batalla de Otumba', None),
 (r'bergant|barcos|naves', 'Conquista de México enconchados Miguel González', None),
 (r'Cuauht', 'Cuauhtémoc', 'Cuauhtémoc;último huey tlatoani'),
 (r'viruela|epidemia|enfermedad', 'Florentine Codex smallpox', None),
 (r'emperador|Carlos|rey de España', 'Charles V Titian', None),
 (r'Narváez', 'Pánfilo de Narváez', None),
 (r'Bernal', 'Bernal Díaz del Castillo', None),
 (r'Quetzalc', 'Quetzalcoatl Codex Borbonicus', None),
 (r'Cempoal', 'Cempoala zona arqueológica', None),
 (r'Texcoco', 'Lago de Texcoco mapa', None),
 (r'guerrer|batalla|combate|lucha', 'Florentine Codex conquest battle', None),
 (r'españoles|soldados|hombres', 'Biombo de la conquista de México', None),
]
EVT = [('feb 1519', 'Sale de Cuba'), ('mar 1519', 'Centla'), ('abr 1519', 'San Juan de Ulúa'), ('jun 1519', 'Villa Rica'),
       ('sep 1519', 'Tlaxcala'), ('oct 1519', 'Cholula'), ('8 nov 1519', 'Tenochtitlan'), ('may 1520', 'Tóxcatl'),
       ('30 jun 1520', 'Noche Triste'), ('7 jul 1520', 'Otumba'), ('abr 1521', 'Bergantines'), ('13 ago 1521', 'Cae Tenochtitlan')]
HITO = [(1, 0), (9, 1), (19, 2), (27, 3), (30, 4), (33, 5), (38, 6), (51, 7), (55, 8), (61, 9), (64, 10), (72, 11)]
FECHA = re.compile(r'mil quinientos|enero|febrero|marzo|abril|mayo|junio|julio|agosto|septiembre|octubre|noviembre|diciembre', re.I)
TL_HECHOS = set()
# La cronología solo sale cuando la frase habla de ESE hito (su lugar o su mes).
TL_CLAVE = ['febrero de mil quinientos diecinueve|zarpa', 'Centla', 'Ulúa|abril de mil quinientos diecinueve', 'Villa Rica', 'Tlaxcala', 'Cholula',
            'ocho de noviembre', 'Tóxcatl|veintisiete de mayo', 'treinta de junio|Noche Triste', 'Otumba', 'bergantines', 'trece de agosto']
def hito(n): return max(i for u, i in HITO if u <= n) if n >= 1 else 0
def timeline(n):
    i = hito(n); a = max(0, i - 3)
    return {'card': dict(type='timeline', header='La conquista, paso a paso', events=[list(e) for e in EVT[a:i + 1]])}
MAPS2 = {
 'medel': dict(bbox=[-10, 35.5, 4, 44], title='Medellín, Extremadura', points=[pt('Medellín', -5.96, 38.96), pt('Sevilla', -5.98, 37.39), pt('Salamanca', -5.66, 40.97)]),
 'antillas': dict(bbox=[-86, 16, -66, 24], title='Las Antillas, 1504-1518', points=[pt('La Española', -70.5, 19.0), pt('Cuba', -79.0, 21.7)]),
 'lago': dict(bbox=[-99.4, 19.2, -98.8, 19.6], title='Tenochtitlan, noviembre de 1519', points=[pt('Tenochtitlan', -99.13, 19.43), pt('Iztapalapa', -99.06, 19.36), pt('Texcoco', -98.88, 19.51)]),
 'tlax': dict(bbox=[-99.5, 18.6, -97.4, 19.9], title='Tlaxcala y Cholula', points=[pt('Tlaxcala', -98.24, 19.31), pt('Cholula', -98.3, 19.06), pt('Tenochtitlan', -99.13, 19.43)]),
 'otum': dict(bbox=[-99.4, 19.3, -98.3, 19.9], title='De la Noche Triste a Otumba', points=[pt('Tenochtitlan', -99.13, 19.43), pt('Otumba', -98.76, 19.7), pt('Tlaxcala', -98.24, 19.31)],
              arrows=[dict(path=[(-99.1, 19.45), (-98.9, 19.62), (-98.76, 19.69), (-98.3, 19.33)], color=ROJO, label='La retirada')]),
 'sitio': dict(bbox=[-99.35, 19.3, -98.8, 19.6], title='El cerco de 1521', points=[pt('Tenochtitlan', -99.13, 19.43), pt('Texcoco', -98.88, 19.51), pt('Coyoacán', -99.16, 19.35), pt('Tlacopan', -99.21, 19.46)],
               arrows=[dict(path=[(-98.9, 19.5), (-99.1, 19.44)], color=AMB, label='Bergantines')]),
}
def mapa_extra(n, t):
    if re.search(r'Medell|Extremadura', t) and 4 <= n <= 5: return 'medel'
    if re.search(r'Española|Cuba', t) and 5 <= n <= 8: return 'antillas'
    if re.search(r'Iztapalapa|calzada|Tenochtitlan', t) and 44 <= n <= 53: return 'lago'
    if re.search(r'Tlaxcal|Cholula', t) and 30 <= n <= 43: return 'tlax'
    if re.search(r'Otumba|retirada|Noche', t) and 55 <= n <= 62: return 'otum'
    if re.search(r'bergant|cerco|asedio|calzada', t) and n >= 64: return 'sitio'
VAR = {
 'Hernán Cortés portrait': ['Hernán Cortés portrait', 'Hernán Cortés engraving', 'Hernán Cortés painting', 'Cortés conquistador 16th century', 'Hernando Cortés grabado', 'Hernán Cortés retrato óleo'],
 'Moctezuma II': ['Moctezuma II Codex', 'Moctezuma Xocoyotzin', 'Moctezuma II'],
 'Tenochtitlan map 1524 Nuremberg': ['Tenochtitlan map 1524 Nuremberg', 'Tenochtitlan Codex Mendoza', 'Templo Mayor Tenochtitlan reconstruction', 'Map of Mexico-Tenochtitlan 16th century', 'Tenochtitlan painting'],
 'Codex Magliabechiano': ['Codex Magliabechiano', 'Codex Borbonicus', 'Aztec human sacrifice codex', 'Florentine Codex gods'],
 'Noche Triste conquista de México pintura': ['Noche Triste conquista de México pintura', 'Noche Triste Lienzo de Tlaxcala', 'La Noche Triste painting'],
 'Lienzo de Tlaxcala': ['Lienzo de Tlaxcala', 'Lienzo de Tlaxcala Cortés', 'Tlaxcala allies conquest codex'],
 'Florentine Codex conquest battle': ['Florentine Codex conquest battle', 'Florentine Codex book 12', 'Aztec warriors codex', 'Codex Durán battle'],
 'Biombo de la conquista de México': ['Biombo de la conquista de México', 'Conquest of Mexico painting 17th century', 'Conquista de México enconchados'],
}
FALLBACK = ['Florentine Codex conquest', 'Conquest of Mexico painting 17th century', 'Codex Durán', 'Codex Azcatitlan', 'Codex Tlatelolco', 'Lienzo de Tlaxcala', 'Codex Aubin', 'Codex Ramírez', 'Codex Telleriano-Remensis', 'Codex Mendoza', 'Aztec Calendar Stone', 'Tizoc stone', 'Spanish armour 16th century', 'carrack 16th century engraving', 'Codex Vaticanus B', 'Aztec codex warriors', 'Coatlicue statue', 'Aztec obsidian macuahuitl', 'Tlatelolco Codex']
CUENTA = {}; ULT = {}
def toma(q, n):
    for v in VAR.get(q, [q]):
        if CUENTA.get(v, 0) < 3 and n - ULT.get(v, -9) >= 2:
            CUENTA[v] = CUENTA.get(v, 0) + 1; ULT[v] = n; return v
LUGARES = [
 (r'volc|Popocat|Iztac|sierra|montañ', ['Popocatepetl volcano', 'Popocatepetl eruption smoke', 'Iztaccihuatl mountain'], 'Popocatépetl;hoy'),
 (r'Cholula', ['Cholula pyramid', 'Cholula church volcano'], 'Cholula;hoy'),
 (r'Veracruz|costa|playa|naves|barcos|flota|mar\b', ['sea waves ocean', 'ocean waves rocks', 'caribbean sea coast', 'stormy sea waves'], None),
 (r'Cozumel', ['Cozumel beach'], 'Cozumel;hoy'),
 (r'selva|Tabasco|Centla|río', ['tropical river jungle', 'jungle river aerial', 'rainforest mist'], None),
 (r'Tlaxcal|marcha|camino', ['Mexico mountains landscape', 'Mexican highlands clouds'], None),
 (r'Cuba', ['Cuba coast'], 'Cuba;hoy'),
 (r'noche|fuego|antorch|incendi', ['fire flames night', 'bonfire night embers'], None),
]
VCUENTA = {}
CONT = {8: [(11, 'Barcos de la flota'), (500, 'Soldados españoles')], 27: [(400, 'Soldados hacia el interior'), (1300, 'Guerreros totonacas')],
        28: [(300, 'Kilómetros hasta Tenochtitlan')], 35: [(10000, 'Hombres de Tlaxcala')], 41: [(200000, 'Habitantes de Tenochtitlan')],
        49: [(900, 'Hombres de Narváez')], 51: [(1300, 'Españoles con Cortés')], 62: [(13, 'Bergantines')], 36: [(20, 'Días en Cholula')],
        10: [(8, 'Años de náufrago')], 4: [(781, 'Años de Reconquista (711-1492)')], 22: [(8, 'Presagios')], 47: [(650, 'Cráneos hallados en el Huei Tzompantli')],
        50: [(400, 'Españoles en la ciudad')], 52: [(80, 'Hombres con Alvarado'), (260, 'Con Cortés contra Narváez')], 76: [(75, 'Días de asedio')]}
def capa(n, t, base):
    extra = []; usados = set()
    for b in base:
        if 'photo' in b: CUENTA[b['photo']] = CUENTA.get(b['photo'], 0) + 1; ULT[b['photo']] = n
    for rx, q, lt in ARCH:
        if re.search(rx, t, re.I) and q not in usados:
            v = toma(q, n); usados.add(q)
            if v: extra.append(_c(dict(photo=v, src='commons,loc,europeana,smithsonian', lt=lt.split(';') if lt and CUENTA[v] == 1 else None)))
    k = max(2, min(5, math.ceil(len(base) * 0.75)))
    i = 0
    while len(extra) < k and i < 16:
        v = toma(FALLBACK[(n + i) % len(FALLBACK)], n); i += 1
        if v: extra.append(dict(photo=v, src='commons,loc,europeana,smithsonian'))
    nv = 0
    for rx, qs, lt in LUGARES:
        if nv >= (2 if len(base) >= 5 else 1): break
        if re.search(rx, t, re.I):
            q = next((x for x in qs if VCUENTA.get(x, 0) < 3), None)
            if q:
                VCUENTA[q] = VCUENTA.get(q, 0) + 1; nv += 1
                extra.insert(0, _c(dict(video=q, src='pixabay', free=True, lt=lt.split(';') if lt and VCUENTA[q] == 1 else None)))
    extra = extra[:k + 1]
    out = []; ia = iter(extra)
    for i, s in enumerate(base):
        out.append(s)
        if i % 2 == 1: out.append(next(ia, None))
    out += list(ia); out = [x for x in out if x]
    g = []
    # Cronología solo UNA vez por hito, en la primera unidad del hito que dice la fecha; nunca en el prólogo (unidades 1-3).
    if n >= 4 and hito(n) not in TL_HECHOS and re.search(TL_CLAVE[hito(n)], t, re.I): TL_HECHOS.add(hito(n)); g.append(timeline(n))
    for v, lab in CONT.get(n, []): g.append({'card': dict(type='counter', to=v, label=lab)})
    m = mapa_extra(n, t)
    if m: g.append({'card': dict(type='map', **MAPS2[m])})
    for j, c in enumerate(g): out.insert(min(len(out), 1 + j * 3), c)
    return out
MALAS = ['Velázquez de Cuéllar', 'Medellín', 'Hernández de Córdoba', 'Grijalva', 'Montezuma painting', 'Upsala', 'morion', 'feather headdress', 'Santiago de Cuba']
bed_at = dict([(1, 'tema'), (9, 'clima'), (19, 'tension'), (36, 'azteca'), (51, 'combate'), (62, 'tension'), (70, 'clima'), (74, 'tema')])
U = []; faltan = []
for u in VP['units']:
    n = u['n']
    if n in bed_at: U.append(dict(k='B', track=bed_at[n]))
    shots = []
    for j, s in enumerate(VIS.get(n, [])):
        sp = shot(n, j, s)
        if sp: shots.append(sp)
        elif s[0] in 'avmd': faltan.append(f'u{n}_{j}')
    shots = capa(n, u['t'], shots)
    shots = [x for x in shots if not any(b in str(x.get('photo', '')) for b in MALAS)]
    U.append(_c(dict(k='N', text=u['t'], voice=u['sp'], shots=shots, url=_voz(n), gen=u.get('gen'))))
    if n == 3:  # título del documental tras el prólogo (petición del creador, 4-12-2026)
        U.append(dict(k='T', secs=5.5, sting='tema', chapter=False, card=dict(type='title', title='Hernán Cortés', sub='La conquista de México · La historia completa')))
job = {
 'id': 'cortes', 'title': 'Hernán Cortés y Tenochtitlan: la caída de un imperio en 2 años', 'channel': 'DocuVox', 'stage': stage, 'perfil': 'mixto',
 'align': True, 'align_model': 'small', 'no_pad': True, 'reuse': {'max': 1}, 'auto_sfx': {}, 'sfx_max': 5,
 'max_shot': 7.5, 'partir_largos': True, 'min_shot': 1.6, 'anchor_lead': 0.1,
 'bando': {'real': SEP, 'posible': AZ},
 'glossary': [], 'theme': {'base': 'guerra_moderna', 'grade': 'neutro'},
 'music': MUS['music'],
 'audio': {'voice_db': -20, 'bed_db': {k: -37 for k in MUS['music']}, 'inter_db': -22, 'pause_stretch': 0.45, 'pause_cap': 0.6, 'gap_n': 1.5, 'gap_q': 1.0},
 'tempo': 0.9, 'parts': 4, 'codec': 'hevc', 'max_kbps': 750, 'audio_kbps': '112k',
 'intro': ['assets/intro/docuvox.mp4'], 'permitir_rerender': 'Render 1 (4-12-2026): ~20 tarjetas DOCUVOX de relleno por búsquedas sin candidatos e imágenes equivocadas (Meninas por Diego Velázquez, golondrina por Moctezuma, mapa moderno, gráfico por mapa de Upsala). Motor corregido (sin relleno de marca) y búsquedas malas retiradas; casting 2 revisado a mano; cronologías limitadas a una por hito (render 2 metía «Sale de Cuba» 4 veces en el prólogo): qpicks.json descarta candidatos equivocados. Render 2: rótulo CUAUHTÉMOC sobre mujer del Códice Azcatitlan, João V por Carlos V, Fernández Varela por Cortés, grabado inglés de Portsmouth por Cozumel: corregidos en qpicks; render 3.', 'seed': 43, 'qpicks': json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'qpicks.json'))) if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)),'qpicks.json')) else {}, 'picks': R.get('picks', {}), 'rev': R.get('rev', 1), 'units': U,
}
json.dump(job, open(os.path.join(HERE, 'job.json'), 'w'), ensure_ascii=False, indent=1)
print(f'unidades {len(U)} · planos {sum(len(u.get("shots", [])) for u in U)} · sin material: {faltan or "ninguno"}')
