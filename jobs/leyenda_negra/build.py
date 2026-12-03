# -*- coding: utf-8 -*-
"""Construye job.json de leyenda_negra. Uso: python3 build.py [stage]  (por defecto cast)."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from visual import VIS
stage = sys.argv[1] if len(sys.argv) > 1 else 'cast'
J = lambda f: json.load(open(os.path.join(HERE, f)))
V = J('vunits.json'); MUS = J('musica.json'); URLS = J('voz_urls.json'); GENS = J('gens.json')['gens']
R = J('recursos.json'); AI = R.get('ai', {}); VID = R.get('video_ia', {}); ANIM = R.get('anim', {})
SEP = [200, 160, 100]; ROJO = [170, 50, 45]; AMB = [214, 150, 60]; AZ = [88, 128, 176]
IBE = [-10, 35.5, 4.5, 44.5]; EUR = [-12, 34, 32, 58]
def pt(n, lo, la): return dict(name=n, lon=lo, lat=la)
MAPS = {
 'u6_1': dict(bbox=IBE, title='Sevilla, 1552', points=[pt('Sevilla', -5.98, 37.39)], zonas=[dict(paises=['Spain'], color=SEP, alfa=120, desde=.6, dur=1.6)]),
 'u7_1': dict(bbox=[-12, 36, 12, 56], title='La acusación viaja', points=[pt('Sevilla', -5.98, 37.39), pt('Londres', -0.13, 51.5), pt('Ámsterdam', 4.9, 52.37), pt('Fráncfort', 8.68, 50.11)],
              arrows=[dict(path=[(-5.9, 37.5), (-1, 45), (4.7, 52.2)], color=AMB, label='Traducciones'), dict(path=[(-5.9, 37.5), (-0.3, 50.8)], color=AMB), dict(path=[(4.9, 52.2), (8.5, 50.3)], color=AMB)]),
 'u9_0': dict(bbox=[-90, 8, 16, 56], title='De Bry no cruzó el Atlántico', points=[pt('Fráncfort', 8.68, 50.11), pt('Caribe', -70, 19)],
              arrows=[dict(path=[(8.4, 49.8), (-30, 38), (-68, 20)], color=ROJO, label='Nunca viajó')]),
 'u14_1': dict(bbox=[-86, 15, -60, 24], title='Las Antillas', points=[pt('La Española', -70.2, 19.0), pt('Cuba', -79.5, 22.0), pt('Puerto Rico', -66.5, 18.2)]),
 'u19_3': dict(bbox=IBE, title='Burgos, 1512', points=[pt('Burgos', -3.70, 42.34), pt('Sevilla', -5.98, 37.39)], arrows=[dict(path=[(-3.7, 42.0), (-5.9, 37.6)], color=AMB, label='Hacia las Indias')]),
 'u28_1': dict(bbox=[-4.5, 41.8, 0.5, 44], title='País Vasco, 1611-1612', points=[pt('Logroño', -2.45, 42.47), pt('Zugarramurdi', -1.57, 43.27)]),
 'u30_0': dict(bbox=[-12, 40, 20, 60], title='Caza de brujas en Europa', zonas=[dict(paises=['Germany', 'United Kingdom', 'France'], color=ROJO, alfa=115, desde=.6, dur=1.8)]),
 'u35_1': dict(bbox=[1, 49, 8, 54], title='Países Bajos, 1567', points=[pt('Bruselas', 4.35, 50.85), pt('Amberes', 4.40, 51.22)]),
 'u39_0': dict(bbox=[2.5, 50.4, 6.5, 52.4], title='Amberes, 1576', points=[pt('Amberes', 4.40, 51.22)]),
 'u43_2': dict(bbox=IBE, title='Granada, 31 de marzo de 1492', points=[pt('Granada', -3.60, 37.18)], zonas=[dict(paises=['Spain'], color=SEP, alfa=110, desde=.6, dur=1.6)]),
 'u45_2': dict(bbox=[-3, 36.5, 3, 40.5], title='Los puertos de la expulsión, 1609', points=[pt('Valencia', -0.38, 39.47), pt('Dénia', 0.11, 38.84), pt('Cartagena', -0.99, 37.6)]),
 'u49_1': dict(bbox=[-105, -16, -60, 24], title='Universidades de América', points=[pt('Santo Domingo', -69.9, 18.5), pt('Lima', -77.04, -12.05), pt('México', -99.13, 19.43)]),
}
def card_d(s):
    t, ti, d = s[1], s[2], s[3]
    if t == 'counter': return dict(type='counter', to=d['valor'], label=f"{ti} · {d['unidad']}")
    if t == 'timeline': return dict(type='timeline', header=ti, events=[list(e) for e in d['eventos']])
    if t == 'versus': return dict(type='versus', title=ti, left=dict(name=d['izq'], lines=[], color=SEP), right=dict(name=d['der'], lines=[d['pie']] if d.get('pie') else [], color=AZ))
    if t == 'bars':  # sin tipo propio: se resuelve como contraste, que sí cuenta como grafismo
        a = d['etiqueta'].split(' · ')
        return dict(type='versus', title=ti, left=dict(name=a[0], lines=a[1:2], color=SEP), right=dict(name=d['nota'], lines=[], color=AZ))
def _c(d): return {k: v for k, v in d.items() if v is not None}
def shot(n, j, s):
    key = f'u{n}_{j}'; t = s[0]
    if t == 'p':
        lt = s[2].split(';') if len(s) > 2 and s[2] else None
        return _c(dict(photo=s[1], src='commons,loc,europeana,smithsonian', lt=lt))
    if t == 'a': return {'ai': AI[key]} if key in AI else None
    if t == 'v':
        if VID.get(key): return {'file': VID[key], 'video_ia': key}
        return {'ai': AI[key]} if key in AI else None
    if t == 'm': return {'card': dict(type='map', **MAPS[key])} if key in MAPS else None
    if t == 'd': return {'card': card_d(s)}
    if t == 'q': return {'card': dict(type='quote', text=s[1], attrib=s[2])}
    return None
CAPAS = [(1, 'tema'), (5, 'clima'), (12, 'tension'), (25, 'tema'), (35, 'tension'), (43, 'clima'), (48, 'cierre'), (54, 'clima'), (58, 'cierre')]
bed_at = dict(CAPAS)
U = []; faltan = []
for u in V:
    n = u['n']
    if n in bed_at: U.append(dict(k='B', track=bed_at[n]))
    sd = VIS.get(n, [])
    if u['k'] == 'T':
        U.append(_c(dict(k='T', secs=5.5, sting='tema', chapter=False, text=u['prompt'], voice=u['voice'],
                         card=dict(type='title', title=u['text'], sub='Cinco acusaciones. Cinco veredictos.'), url=URLS.get(str(n)), gen=GENS.get(str(n)))))
        continue
    shots = []
    for j, s in enumerate(sd):
        sp = shot(n, j, s)
        if sp: shots.append(sp)
        elif s[0] in 'avmd': faltan.append(f'u{n}_{j}')
    U.append(_c(dict(k=u['k'], text=u['prompt'], voice=u['voice'], shots=shots, url=URLS.get(str(n)), gen=GENS.get(str(n)))))
job = {
 'id': 'leyenda_negra', 'title': 'La Leyenda Negra: la mentira más grande contra España… y lo que sí fue verdad', 'channel': 'DocuVox', 'stage': stage, 'perfil': 'mixto',
 'align': True, 'align_model': 'small', 'no_pad': True, 'reuse': {'max': 1}, 'auto_sfx': {}, 'sfx_max': 5,
 'max_shot': 6.5, 'partir_largos': 'misma', 'min_shot': 1.6, 'anchor_lead': 0.1,
 'bando': {'real': SEP, 'posible': AZ},
 'glossary': [dict(term='relajado', on='relajados', **{'def': 'condenado entregado al brazo secular para ser ejecutado'}),
              dict(term='encomienda', on='encomienda', **{'def': 'derecho a recibir trabajo o tributo de un grupo de indígenas'})],
 'theme': {'base': 'guerra_moderna', 'grade': 'neutro'},
 'music': MUS['music'],
 'audio': {'voice_db': -20, 'bed_db': {'tema': -37, 'tension': -37, 'clima': -38, 'cierre': -38}, 'inter_db': -22, 'pause_stretch': 0.45, 'pause_cap': 0.6, 'gap_n': 1.5, 'gap_q': 1.0},
 'tempo': 0.9, 'parts': 4, 'codec': 'hevc', 'max_kbps': 750, 'audio_kbps': '112k',
 'intro': ['assets/intro/docuvox.mp4'], 'seed': 43,
 'qpicks': R.get('qpicks', {}), 'picks': R.get('picks', {}), 'rev': R.get('rev', 1), 'units': U,
}
json.dump(job, open(os.path.join(HERE, 'job.json'), 'w'), ensure_ascii=False, indent=1)
print(f'unidades {len(U)} · planos {sum(len(u.get("shots", [])) for u in U)} · sin material: {faltan or "ninguno"}')
