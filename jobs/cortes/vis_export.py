# -*- coding: utf-8 -*-
"""Exporta visual_a/visual_b a aprompts.json, video_planos.json, video_motivos.json, mapas_planos.json."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', '..', 'fabrica'))
import estilo
from visual_a import VIS_A
from visual_b import VIS_B
VIS = {**VIS_A, **VIS_B}
ST = {'E': 'Epic cinematic Spanish Golden Age oil painting, dramatic chiaroscuro, steel, gold and crimson palette, painterly rich textures. ',
      'M': 'Gritty cinematic jungle-epic realism, saturated earth tones, torch and firelight, mist and dust, rich feathers, jade and stone, textured. ',
      'N': 'Epic cinematic landscape painting, dramatic natural light, rich atmosphere. '}
ap, vp, mp = {}, {}, {}
for n, lst in sorted(VIS.items()):
    for j, s in enumerate(lst):
        k = f'u{n}_{j}'; t = s[0]
        if t == 'a': ap[k] = estilo.prompt(ST[s[1]] + s[2], HERE)
        elif t == 'v':
            ap[k] = estilo.prompt(ST[s[1]] + s[2], HERE); vp[k] = dict(movimiento=s[3], motivo=s[4])
        elif t == 'm': mp[k] = dict(clave=s[1])
json.dump(ap, open('aprompts.json', 'w'), ensure_ascii=False, indent=1)
json.dump({k: v['movimiento'] for k, v in vp.items()}, open('video_planos.json', 'w'), ensure_ascii=False, indent=1)
json.dump(vp, open('video_motivos.json', 'w'), ensure_ascii=False, indent=1)
json.dump(mp, open('mapas_planos.json', 'w'), ensure_ascii=False, indent=1)
print(len(ap), 'imágenes', len(vp), 'clips', len(mp), 'mapas')
