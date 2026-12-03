# -*- coding: utf-8 -*-
"""Prompts del método 6C para Weave (Flux Fast) con personajes consistentes.
6C: Cámara · Carácter · Contexto · Composición · Color/luz · Cine (estilo).  Salida: prompts6c.json {clave: prompt}"""
import json, re, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from visual_a import VIS_A
from visual_b import VIS_B
VIS = {**VIS_A, **VIS_B}
# Fichas fijas de personaje (misma cara y ropa SIEMPRE)
CH = {
 'cortes': (r'cortés|cortes|captain|commander|conquistador|bearded', 'Hernán Cortés: a 34-year-old Spaniard, lean strong build, short dark brown hair, neat pointed dark beard, deep-set dark eyes, olive skin, wearing a dented steel breastplate over a dark red velvet doublet and a black felt cap'),
 'malintzin': (r'malintzin|noblewoman|young woman|noble bearing', 'Malintzin: a 20-year-old Nahua woman, long black hair in a single braid, calm intelligent dark eyes, wearing a long white embroidered huipil with a red border and a jade necklace'),
 'moctezuma': (r'moctezuma|lord in a feathered|feathered cloak', 'Moctezuma II: a 50-year-old Mexica ruler, thin black beard, gold lip plug, turquoise diadem, green quetzal-feather cloak, gold sandals'),
 'cuauhtemoc': (r'cuauht', 'Cuauhtémoc: a 25-year-old Mexica warrior-prince, strong jaw, long black hair, white cotton cloak with a red border, jade ear plugs'),
 'alvarado': (r'alvarado', 'Pedro de Alvarado: a tall Spaniard with long golden-red hair and beard, bright steel armour, crimson cloak'),
 'aguilar': (r'aguilar|friar|priest-interpreter', 'Gerónimo de Aguilar: a thin sun-tanned Spaniard in a rough brown cloth tunic, short cropped hair, wooden rosary'),
 'xicoh': (r'xicoh|young tlaxcalan commander', 'Xicohténcatl the Younger: a young Tlaxcalan commander, red and white body paint, heron-feather headdress, white cloak'),
 'sol': (r'spanish soldier|soldiers', 'Spanish foot soldiers in dented steel morion helmets, quilted gambesons and leather, grimy and exhausted'),
}
CAM = ['wide establishing shot, 24mm lens', 'medium shot, 35mm lens', 'low-angle hero shot, 28mm lens', 'over-the-shoulder shot, 50mm lens', 'close-up, 85mm lens, shallow depth of field']
LUZ = {'E': 'warm amber candlelight and torchlight against deep umber shadows, crimson and steel accents',
       'M': 'firelight and mist, saturated jade, turquoise, ochre and blood-red palette, golden rim light',
       'N': 'dramatic natural light, golden hour or cold dawn'}
CINE = {'E': 'epic historical film still, Spanish Golden Age oil-painting texture, 2.39 cinematic grade, film grain',
        'M': 'gritty epic historical film still, photoreal jungle-epic realism, 2.39 cinematic grade, film grain',
        'N': 'epic historical film still, painterly landscape, cinematic grade, film grain'}
def prompt6c(sty, base, i):
    low = base.lower(); fichas = []
    for k, (rx, txt) in CH.items():
        if re.search(rx, low): fichas.append(txt)
        if len(fichas) == 2: break
    cam = CAM[i % len(CAM)] if 'close' not in low else CAM[4]
    return (f'{cam}. Subject: {base.rstrip(".")}. ' + (('Characters (keep identical face and clothes in every image): ' + '; '.join(fichas) + '. ') if fichas else '') +
            f'Composition: rule of thirds, strong foreground depth, 16:9 widescreen. Light and colour: {LUZ[sty]}. Style: {CINE[sty]}, 16th century Mesoamerica and Spain, 1519, no modern objects. No text, letters, numbers, logos or writing anywhere.')
out = {}; idx = 0
for n, lst in sorted(VIS.items()):
    for j, s in enumerate(lst):
        if s[0] in 'av': out[f'u{n}_{j}'] = prompt6c(s[1], s[2], idx); idx += 1
json.dump(out, open('prompts6c.json', 'w'), ensure_ascii=False, indent=1)
print(len(out)); print(out['u25_3'])
