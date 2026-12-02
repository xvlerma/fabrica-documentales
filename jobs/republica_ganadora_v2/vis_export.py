# -*- coding: utf-8 -*-
"""Exporta visual.py a los ficheros que leen las herramientas de la fábrica."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', '..', 'fabrica'))
import estilo
from visual import VIS
job = HERE
ap, vp, ep, xp, mp = {}, {}, {}, {}, {}
for n, lst in sorted(VIS.items()):
    for j, s in enumerate(lst):
        k = f'u{n}_{j}'; t = s[0]
        if t == 'a': ap[k] = estilo.prompt(s[1], job)
        elif t == 'v': ap[k] = estilo.prompt(s[1], job); vp[k] = dict(movimiento=s[2], motivo=s[3])
        elif t == 'e': ep[k] = dict(lugar=s[1], descripcion=s[2])
        elif t == 'x': xp[k] = dict(descripcion=s[1])
        elif t == 'm': mp[k] = dict(titulo=s[1], descripcion=s[2])
json.dump(ap, open('aprompts.json', 'w'), ensure_ascii=False, indent=1)
json.dump({k: v['movimiento'] for k, v in vp.items()}, open('video_planos.json', 'w'), ensure_ascii=False, indent=1)
json.dump(vp, open('video_motivos.json', 'w'), ensure_ascii=False, indent=1)
json.dump(ep, open('earth_planos.json', 'w'), ensure_ascii=False, indent=1)
json.dump(xp, open('anim_planos.json', 'w'), ensure_ascii=False, indent=1)
json.dump(mp, open('mapas_planos.json', 'w'), ensure_ascii=False, indent=1)
print(f'ilustraciones {len(ap)} · clips IA {len(vp)} · Earth Studio {len(ep)} · animaciones {len(xp)} · mapas {len(mp)}')
