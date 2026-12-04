#!/usr/bin/env python3
"""Motor de prompts 6C v2 (Fabrica V3): descripciones POSITIVAS y concretas por categoria historica.
Uso: motor_prompts.py jobs/<id> [--claves k1,k2 | --pendientes] [--salida prompts_v2.json]
Entrada: jobs/<id>/kit_epoca.json (catalogo de epoca: personajes invariables, categorias, estilo) + escenas de visual_a/visual_b.
Cada prompt = camara + escena + personajes (bloque literal) + kit de categoria (positivo) + luz/estilo + composicion + negativos breves.
Los negativos son COMPLEMENTO, nunca el recurso principal. Salida: {clave: prompt} y registra la categoria detectada."""
import argparse, json, os, re, sys, importlib.util
ap = argparse.ArgumentParser(); ap.add_argument('job'); ap.add_argument('--claves'); ap.add_argument('--pendientes', action='store_true')
ap.add_argument('--salida', default='prompts_v2.json'); a = ap.parse_args(); J = a.job.rstrip('/')
kit = json.load(open(f'{J}/kit_epoca.json'))
sys.path.insert(0, J); VIS = {}
for m in ('visual_a', 'visual_b'):
    sp = importlib.util.spec_from_file_location(m, f'{J}/{m}.py'); mod = importlib.util.module_from_spec(sp); sp.loader.exec_module(mod)
    VIS.update(getattr(mod, 'VIS_A' if m == 'visual_a' else 'VIS_B'))
esc = {f'u{n}_{j}': s for n, lst in VIS.items() for j, s in enumerate(lst) if s[0] in 'av'}
if a.claves: keys = [k.strip() for k in a.claves.split(',')]
elif a.pendientes: keys = [l.strip() for l in open(f'{J}/pendientes_ai.txt') if l.strip()]
else: keys = list(esc)
out = {}; cats = {}; cuerpo = {}
for i, k in enumerate(keys):
    if k not in esc: continue
    sty, base = esc[k][1], esc[k][2].replace('plumed ', '').replace('feathered plume', 'crest-less'); low = base.lower()
    fich = [p['txt'] for p in kit['personajes'].values() if re.search(p['rx'], low)][:2]
    cs = [c for c in kit['categorias'] if re.search(c['rx'], low) and not (c.get('no_si') and re.search(c['no_si'], low))][:2]
    cam = kit['camaras'][5] if re.search(r'detail|close-up|hand', low) else kit['camaras'][i % 4]
    p = f"{cam}. Scene ({kit['periodo']}): {base.rstrip('.')}. "
    if fich: p += 'Characters, identical face and clothes in every image: ' + '; '.join(fich) + '. '
    if cs: p += 'Period details: ' + ' '.join(c['txt'] + '.' for c in cs) + ' '
    suf = f" Style: {kit['estilo'].get(sty, kit['estilo']['N'])}, 16:9 widescreen, rule of thirds. {kit['negativos']}."
    out[k] = p + suf; cuerpo[k] = {'p': p.strip(), 's': sty}; cats[k] = [c['id'] for c in cs]
json.dump(out, open(f'{J}/{a.salida}', 'w'), ensure_ascii=False, indent=1)
json.dump(cats, open(f'{J}/categorias_detectadas.json', 'w'), indent=1)
json.dump({'cuerpos': cuerpo, 'sufijos': {x: f" Style: {kit['estilo'][x]}, 16:9 widescreen, rule of thirds. {kit['negativos']}." for x in kit['estilo']}}, open(f'{J}/prompts_v2_cuerpo.json', 'w'), ensure_ascii=False, indent=1)
sin = [k for k in out if not cats[k] and not re.search(r'landscape|mountain|sea|sky|river|fire|forest', out[k].lower())]
print(len(out), 'prompts;', 'sin categoria (revisar):', len(sin))
from collections import Counter; print(Counter(c for v in cats.values() for c in v))
