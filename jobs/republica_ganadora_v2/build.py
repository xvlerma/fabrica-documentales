# -*- coding: utf-8 -*-
"""Construye job.json de republica_ganadora_v2 a partir de vunits.json + visual.VIS + musica.json + voz_urls.json + recursos.json.
Uso: python3 build.py [stage]     (stage por defecto: cast)
No empuja nada: subir job.json a la rama dispara el flujo."""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from visual import VIS

stage = sys.argv[1] if len(sys.argv) > 1 else 'cast'
J = lambda f: json.load(open(os.path.join(HERE, f)))
V = J('vunits.json'); MUS = J('musica.json'); URLS = J('voz_urls.json'); GENS = J('gens.json')['gens']
R = J('recursos.json'); AI = R.get('ai', {}); VID = R.get('video_ia', {}); ANIM = R.get('anim', {}); EARTH = R.get('earth', {})

RE_ = [196, 150, 84]     # España real: ocre
PO = [88, 128, 176]      # España que pudo ser: azul frío
ROJO = [170, 50, 45]; GRIS = [120, 120, 120]; AMB = [214, 150, 60]

def _c(d): return {k: v for k, v in d.items() if v is not None}

# ---------------- mapas ----------------
EUR = [-12, 34, 32, 58]; IBE = [-10, 35.5, 4.5, 44.5]
ESTE = ['Poland', 'Hungary', 'Romania', 'Bulgaria', 'Czechia', 'Czech Republic', 'Slovakia', 'Russia']
MAPS = {
 'u4_1': dict(bbox=EUR, title='¿Y si…?', zonas=[dict(paises=['Spain'], color=PO, alfa=175, desde=.8, dur=2.0)]),
 'u21_3': dict(bbox=[-6, 38.5, 1, 42], title='Madrid, marzo de 1939',
               points=[dict(name='Madrid', lon=-3.70, lat=40.42)],
               arrows=[dict(path=[(-1.2, 40.0), (-3.4, 40.35)], color=ROJO, label='Unidades comunistas'),
                       dict(path=[(-5.6, 40.9), (-3.9, 40.45)], color=PO, label='Consejo de Casado')]),
 'u23_3': dict(bbox=IBE, title='Verano de 1939 (hipótesis)', zonas=[dict(paises=['Spain'], color=PO, alfa=150, desde=.6, dur=1.8)],
               points=[dict(name='Ebro', lon=0.35, lat=41.1), dict(name='Cataluña', lon=1.5, lat=41.9)]),
 'u29_2': dict(bbox=IBE, title='La cuestión territorial (hipótesis)',
               points=[dict(name='Madrid', lon=-3.70, lat=40.42), dict(name='Cataluña', lon=2.17, lat=41.39), dict(name='País Vasco', lon=-2.93, lat=43.26)],
               arrows=[dict(path=[(2.0, 41.4), (-3.4, 40.5)], color=AMB), dict(path=[(-2.9, 43.2), (-3.5, 40.6)], color=AMB)]),
 'u31_1': dict(bbox=[5, 42, 40, 58], title='Checoslovaquia, 1946-1948', zonas=[dict(paises=ESTE, color=ROJO, alfa=120, desde=.8, dur=2.4)],
               points=[dict(name='Praga', lon=14.42, lat=50.08)]),
 'u37_2': dict(bbox=[-8, 33, 40, 48], title='La ruta del oro',
               points=[dict(name='Cartagena', lon=-0.99, lat=37.6), dict(name='Odesa', lon=30.72, lat=46.48)],
               arrows=[dict(path=[(-0.99, 37.6), (9, 37.4), (20, 35.6), (27, 38.5), (29, 42), (30.4, 46.2)], color=AMB, label='Oro del Banco de España')]),
 'u39_0': dict(bbox=[-12, 34, 45, 60], title='Dos acreedores posibles (hipótesis)',
               zonas=[dict(paises=['France', 'United Kingdom'], color=PO, alfa=110, desde=.6, dur=1.6), dict(paises=['Russia'], color=ROJO, alfa=110, desde=1.0, dur=1.6)],
               arrows=[dict(path=[(1.5, 47.5), (-2.5, 41.5)], color=PO), dict(path=[(32, 52), (14, 46), (-1.5, 40.5)], color=ROJO)]),
 'u42_2': dict(bbox=[-12, 34, 12, 56], title='Febrero de 1939', zonas=[dict(paises=['France', 'United Kingdom'], color=PO, alfa=110, desde=.6, dur=1.6)],
               points=[dict(name='Londres', lon=-0.13, lat=51.5), dict(name='París', lon=2.35, lat=48.86), dict(name='Burgos', lon=-3.70, lat=42.34)],
               arrows=[dict(path=[(2.35, 48.4), (-3.5, 42.6)], color=AMB, label='Reconocen a Franco'), dict(path=[(-0.3, 51.2), (-3.7, 42.7)], color=AMB)]),
 'u45_1': dict(bbox=[-12, 34, 32, 58], title='Europa, septiembre de 1939 (hipótesis)',
               zonas=[dict(paises=['Germany', 'Italy'], color=ROJO, alfa=125, desde=.6, dur=1.6), dict(paises=['France', 'United Kingdom'], color=PO, alfa=125, desde=1.0, dur=1.6),
                      dict(paises=['Spain'], color=AMB, alfa=125, desde=1.6, dur=1.6)]),
 'u46_0': dict(bbox=[-12, 34, 20, 52], title='Los argumentos a favor de entrar (hipótesis)',
               points=[dict(name='Gibraltar', lon=-5.35, lat=36.14)],
               arrows=[dict(path=[(8, 50), (2, 45), (-1.5, 42.8)], color=ROJO, label='Alemania'), dict(path=[(12, 42), (5, 40.4), (1.2, 39.6)], color=ROJO, label='Italia')]),
 'u51_0': dict(bbox=[-6, 38, 14, 52], title='Alemania mira al sur', zonas=[dict(paises=['France'], color=ROJO, alfa=110, desde=.8, dur=2.0)],
               arrows=[dict(path=[(8, 50), (3, 46), (0.5, 43)], color=ROJO, label='Wehrmacht')]),
 'u52_0': dict(bbox=[-8, 34, 18, 46], title='El Mediterráneo (hipótesis)',
               zonas=[dict(paises=['Spain'], color=PO, alfa=125, desde=.6, dur=1.6), dict(paises=['Italy'], color=ROJO, alfa=125, desde=1.0, dur=1.6)],
               points=[dict(name='Baleares', lon=2.9, lat=39.6), dict(name='Cerdeña', lon=9.0, lat=40.0), dict(name='Estrecho', lon=-5.6, lat=36.0)]),
 'u56_2': dict(bbox=[-12, 34, 45, 62], title='Europa, 1945 (hipótesis)',
               zonas=[dict(paises=ESTE, color=ROJO, alfa=115, desde=.6, dur=1.8), dict(paises=['France', 'United Kingdom', 'Germany', 'Italy'], color=PO, alfa=115, desde=1.2, dur=1.8),
                      dict(paises=['Spain'], color=AMB, alfa=125, desde=2.0, dur=1.6)]),
 'u59_2': dict(bbox=[-12, 34, 40, 55], title='Dos influencias (hipótesis)',
               arrows=[dict(path=[(2, 47), (-2, 41.5)], color=PO, label='Occidente'), dict(path=[(26, 46), (10, 42), (1.5, 39.5)], color=ROJO, label='Unión Soviética')]),
}
EARTHFB = {  # fallback mientras no haya vuelo de Earth Studio: viaje de cámara sobre el mapa
 'u23_1': dict(keys=[[-30, 20, 30, 62], IBE, [-1.5, 40.2, 2.5, 42.4]], title='El valle del Ebro', points=[dict(name='Ebro', lon=0.5, lat=41.1)]),
 'u49_1': dict(keys=[[-30, 20, 30, 62], [-10, 35.5, 6, 48], [-2.2, 42.8, -1.2, 43.6]], title='Hendaya', points=[dict(name='Hendaya', lon=-1.77, lat=43.37)]),
 'u51_1': dict(keys=[[-30, 20, 30, 62], [-10, 38, 10, 50], [-3, 42, 3.5, 43.4]], title='Los Pirineos'),
}

# ---------------- tarjetas de datos ----------------
def lst(header, *items): return dict(type='list', header=header, items=[list(i) if isinstance(i, tuple) else i for i in items])
def tl(header, *ev): return dict(type='timeline', header=header, events=[list(e) for e in ev])
def vs(title, l, r, ll=(), rl=(), lc=RE_, rc=PO): return dict(type='versus', title=title, left=dict(name=l, lines=list(ll), color=lc), right=dict(name=r, lines=list(rl), color=rc))
DATA = {
 'u3_0': vs('Dos relatos', 'La dictadura fue solo una lacra', 'La República era la democracia limpia', lc=RE_, rc=PO),
 'u7_1': lst('Libro de 2017 · Álvarez Tardío y Villa García', ('Votación', 'en general limpia'), ('Recuento', 'adulterado, según los autores'), ('Comisión de Actas', 'cambió la mayoría: Cuenca y Granada'), ('Se discute', 'si el fraude cambió el resultado')),
 'u10_0': dict(type='counter', to=484, label='muertos políticos · febrero–julio de 1936 · 3,18 al día'),
 'u14_1': tl('Renta por habitante · % de Europa occidental', ('1935', '67 %'), ('1940', '50 %'), ('1954', 'Recupera la renta de preguerra')),
 'u15_1': lst('Plan de Estabilización · 1959', ('Inflación', 'del 12,6 % al 2,4 %'), ('Inversión extranjera', 'llega al país'), ('Crecimiento', 'el más rápido de su historia')),
 'u16_0': tl('Renta por habitante · % de Europa occidental', ('1940', '50 %'), ('1954', 'Renta de preguerra'), ('1972', '68 %')),
 'u18_0': vs('Víctimas de la represión · Ángeles Egido', 'Bando perdedor', 'Bando ganador', ['más de 72.000'], ['más de 37.000']),
 'u25_0': lst('Quién se reparte el poder', 'Socialistas', 'Republicanos', 'Anarquistas (CNT)', 'Comunistas (PCE)', 'Nacionalistas vascos y catalanes'),
 'u33_1': vs('¿Praga o Madrid?', 'Checoslovaquia 1948', 'España 1939 (hipótesis)', ['hecho histórico'], ['debate abierto, sin prueba']),
 'u36_0': dict(type='counter', to=43, label='% de la renta europea · 1938'),
 'u37_0': dict(type='counter', to=510, label='toneladas de oro enviadas a Moscú · octubre de 1936'),
 'u41_0': vs('Una apuesta, no una cifra', 'Crecer más rápido', 'Crecer más despacio', ['sin aislamiento comercial'], ['por la inestabilidad política']),
 'u44_2': tl('Agosto de 1939 – junio de 1941', ('23 ago 1939', 'Pacto Molotov-Ribbentrop'), ('Sep 1939', 'Los comunistas giran; el PCF es disuelto'), ('22 jun 1941', 'Hitler ataca a la URSS')),
 'u48_1': tl('España de Franco', ('Sep 1939', 'Neutralidad'), ('12 jun 1940', 'No beligerancia')),
 'u54_0': lst('El coste de cada camino', ('Camino 1', 'bombardeos y frente sur'), ('Camino 2', 'hambre y aislamiento'), ('Camino 3', 'invasión y ocupación')),
 'u57_1': tl('España tras 1945', ('1948-51', 'Fuera del Plan Marshall'), ('1955', 'Entra en la ONU')),
 'u60_0': lst('Tres modelos posibles', 'Cuarta República francesa', 'Finlandia de la posguerra', 'Checoslovaquia 1948'),
 'u53_0': lst('Tres caminos (hipótesis)', 'España entra con los aliados', 'España se queda fuera', 'España es invadida'),
}

QUITAR = {'Cortes 1936', 'España Naciones Unidas 1955', 'No Intervención 1936', 'Brigadas Internacionales', 'hambre posguerra España', 'elecciones generales España febrero 1936 Frente Popular', 'Europa 1939', 'Gibraltar', 'Plan Marshall cartel', 'España años 60 turismo', 'Helsinki 1946', 'Moscú 1936', 'Manuel Azaña presidente de la República 1936', 'prisioneros Guerra Civil', 'batalla del Ebro', 'Madrid posguerra', 'Calvo Sotelo', 'elecciones España 1933', 'Guardia de Asalto Madrid 1936', 'Madrid años 60', 'Franco 1941', 'Madrid julio 1936', 'Praga 1948', 'Madrid 1939 guerra civil', 'Madrid marzo 1939', 'Madrid 1936 calle', 'flota italiana 1940', 'SEAT 600 1960', 'CNT milicias 1936', 'exilio republicano Francia', 'Barcelona 1939', 'Cortes Segunda República', 'Oro de Moscú', 'Prisioneros republicanos 1939', 'Bombardeo de Madrid guerra civil', 'Benidorm años 60', 'Pirineos frontera', 'Madrid 1936 República', 'reforma agraria 1936', 'ONU 1955', 'Consejo de Defensa Madrid 1939', 'España 1959', 'urna electoral 1936', 'Ejército Popular República', 'campesinos Andalucía', 'Francia Cuarta República'}  # el casting no dio material coherente
QUITAR_V = {'Franco 1959', 'Prague 1948', 'Europe 1939 newsreel', 'Liberation Paris 1944', 'Madrid julio 1936', 'Molotov Ribbentrop 1939', 'invasión Polonia 1939'}

def shot(n, j, s):
    key = f'u{n}_{j}'; t = s[0]
    if t == 'p' and s[1] in QUITAR: return None
    if t == 'p':
        lt = s[2].split(';') if len(s) > 2 and s[2] else None
        return _c(dict(photo=s[1], src='commons,loc,europeana,smithsonian', lt=lt))
    if t == 'pv':
        if s[1] in QUITAR_V: return None
        return _c(dict(video=s[1], src='commons,archive', old=True, free=True))
    if t == 'a': return {'ai': AI[key]} if key in AI else None
    if t == 'v':
        if VID.get(key): return {'file': VID[key], 'video_ia': key}
        return {'ai': AI[key]} if key in AI else None
    if t == 'm':
        if key in MAPS: return {'card': dict(type='map', **MAPS[key])}
        if key in DATA: return {'card': DATA[key]}
        return None
    if t == 'd': return {'card': DATA[key]} if key in DATA else None
    if t == 'q': return {'card': dict(type='quote', text=s[1], attrib=s[2])}
    if t == 'e':
        if EARTH.get(key): return {'file': EARTH[key], 'earth': key, 'video_ia': key}
        return {'card': dict(type='mapfly', **EARTHFB[key])} if key in EARTHFB else None
    if t == 'x':
        if ANIM.get(key): return {'file': ANIM[key], 'anim': key, 'video_ia': key}
        return None
    return None

# música por capa
CAPAS = [(1, 'tema'), (13, 'tension'), (23, 'clima'), (42, 'guerra'), (56, 'clima'), (63, 'tema')]
bed_at = dict(CAPAS)

U = []; faltan = []
for u in V:
    n = u['n']
    if n in bed_at: U.append(dict(k='B', track=bed_at[n]))
    shots_def = VIS.get(n, [])
    # sin rótulos de marca a mitad de episodio (orden del creador): se retiran los títulos de capítulo
    shots = []
    for j, s in enumerate(shots_def):
        if s[0] == 't': continue
        sp = shot(n, j, s)
        if sp: shots.append(sp)
        elif s[0] in 'avmd': faltan.append(f'u{n}_{j}')
    url = URLS.get(str(n))
    if u['k'] == 'T':
        tt = next((s for s in shots_def if s[0] == 't'), None)
        U.append(_c(dict(k='T', secs=5.5, sting='tema', chapter=False, text=u['prompt'], voice=u['voice'],
                         card=dict(type='title', title=u['text'], sub='La España real frente a la que pudo ser'), url=url, gen=GENS.get(str(n)))))
        continue
    U.append(_c(dict(k=u['k'], text=u['prompt'], voice=u['voice'], shots=shots, url=url, gen=GENS.get(str(n)))))

job = {
    'id': 'republica_ganadora_v2', 'title': '¿Y si la República hubiera ganado la Guerra Civil?', 'channel': 'DocuVox', 'stage': stage, 'perfil': 'contrafactual',
    'align': True, 'align_model': 'small', 'no_pad': True, 'reuse': {'max': 1}, 'auto_sfx': {}, 'sfx_max': 5,
    'max_shot': 6.5, 'partir_largos': 'misma', 'min_shot': 1.6, 'anchor_lead': 0.1,
    'bando': {'real': RE_, 'posible': PO},
    'glossary': [dict(term='autarquía', on='autarquía', **{'def': 'política de aislamiento y autosuficiencia económica'}),
                 dict(term='no beligerancia', on='no beligerancia', **{'def': 'apoyar a un bando en una guerra sin combatir'})],
    'theme': {'base': 'guerra_moderna', 'grade': 'neutro'},
    'music': MUS['music'],
    'audio': {'voice_db': -20, 'bed_db': {'tema': -37, 'tension': -37, 'clima': -38, 'guerra': -36}, 'inter_db': -22,
              'pause_stretch': 0.45, 'pause_cap': 0.6, 'gap_n': 1.5, 'gap_q': 1.0},
    'tempo': 0.9, 'parts': 4, 'codec': 'hevc', 'max_kbps': 750, 'audio_kbps': '112k',
    'intro': ['assets/intro/docuvox.mp4'], 'seed': 41,
    'qpicks': R.get('qpicks', {}), 'picks': R.get('picks', {}), 'rev': R.get('rev', 1),
    'units': U,
}
json.dump(job, open(os.path.join(HERE, 'job.json'), 'w'), ensure_ascii=False, indent=1)
ns = sum(len(u.get('shots', [])) for u in U)
print(f'unidades {len(U)} · planos {ns} · sin material: {faltan or "ninguno"}')
