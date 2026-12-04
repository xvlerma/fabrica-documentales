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
    if t == 'a': return {'ai': AI[key]} if key in AI else None
    if t == 'v':
        vf = f'jobs/cortes/video_ia/{key}.mp4'
        if os.path.exists(os.path.join(HERE, 'video_ia', f'{key}.mp4')): return {'file': vf, 'video_ia': key}
        return {'ai': AI[key]} if key in AI else None
    if t == 'm': return {'card': dict(type='map', **MAPS[key])} if key in MAPS else None
    if t == 'd': return {'card': card_d(s)}
    return None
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
    U.append(_c(dict(k='N', text=u['t'], voice=u['sp'], shots=shots, url=_voz(n), gen=u.get('gen'))))
job = {
 'id': 'cortes', 'title': 'Hernán Cortés y Tenochtitlan: la caída de un imperio en 2 años', 'channel': 'DocuVox', 'stage': stage, 'perfil': 'mixto',
 'align': True, 'align_model': 'small', 'no_pad': True, 'reuse': {'max': 1}, 'auto_sfx': {}, 'sfx_max': 5,
 'max_shot': 7.5, 'partir_largos': True, 'min_shot': 1.6, 'anchor_lead': 0.1,
 'bando': {'real': SEP, 'posible': AZ},
 'glossary': [], 'theme': {'base': 'guerra_moderna', 'grade': 'neutro'},
 'music': MUS['music'],
 'audio': {'voice_db': -20, 'bed_db': {k: -37 for k in MUS['music']}, 'inter_db': -22, 'pause_stretch': 0.45, 'pause_cap': 0.6, 'gap_n': 1.5, 'gap_q': 1.0},
 'tempo': 0.9, 'parts': 4, 'codec': 'hevc', 'max_kbps': 750, 'audio_kbps': '112k',
 'intro': ['assets/intro/docuvox.mp4'], 'seed': 43, 'qpicks': {}, 'picks': R.get('picks', {}), 'rev': R.get('rev', 1), 'units': U,
}
json.dump(job, open(os.path.join(HERE, 'job.json'), 'w'), ensure_ascii=False, indent=1)
print(f'unidades {len(U)} · planos {sum(len(u.get("shots", [])) for u in U)} · sin material: {faltan or "ninguno"}')
