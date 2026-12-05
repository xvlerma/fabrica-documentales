"""Muestra de Design System de «Octubre de 1934»: componentes reales de la fábrica sobre la piel guerra_moderna con secundario corregido."""
import sys, os, json
sys.path.insert(0, 'fabrica')
import cards
from PIL import Image
OUT = 'jobs/octubre1934/muestra'
cards.set_theme({'base': 'guerra_moderna', 'dim': [158, 158, 150]})
S = [
 ('ficha', {'type': 'ficha', 'name': 'Lluís Companys', 'role': 'Presidente de la Generalitat · 6 de octubre de 1934'}, 3.0),
 ('quote', {'type': 'quote', 'text': 'Asume todas las facultades del poder en Cataluña y proclama el Estado Catalán de la República Federal Española', 'attrib': 'Lluís Companys · balcón de la Generalitat · 6-10-1934'}, 7.0),
 ('timeline', {'type': 'timeline', 'header': 'Octubre de 1934', 'scale': 1.3, 'x0': 330, 'x1': 1590, 'events': [['4 oct', 'Entran tres ministros de la CEDA'], ['5 oct', 'Huelga general revolucionaria'], ['6 oct', 'Estado Catalán'], ['19 oct', 'Fin de la insurrección']]}, 8.0),
 ('counter', {'type': 'counter', 'to': 1137, 'label': 'muertos según las cifras oficiales de Gobernación'}, 4.0),
 ('list', {'type': 'list', 'header': 'Qué se sostiene con documentos', 'items': ['Fecha y hora de la huelga', 'Quién mandó las tropas', 'Cifras oficiales de víctimas']}, 6.0),
 ('map', {'type': 'map', 'bbox': [-9.5, 35.8, 3.6, 43.9], 'points': [{'lon': -5.85, 'lat': 43.36, 'name': 'Oviedo'}, {'lon': 2.17, 'lat': 41.39, 'name': 'Barcelona'}, {'lon': -3.70, 'lat': 40.42, 'name': 'Madrid'}], 'arrows': [{'path': [[-5.32, 35.89], [-5.8, 39.5], [-5.66, 43.54]], 'label': 'Tropas de África'}]}, 6.0),
]
ok = []
for name, spec, D in S:
    try:
        t = D * .85
        im = cards.KIND[spec['type']](spec, t, D).convert('RGB')
        im.save(f'{OUT}/{name}.png'); ok.append(name)
    except Exception as e:
        print('FALLA', name, type(e).__name__, str(e)[:160])
# hoja de contacto 3x2 y versión móvil (390 px de ancho por tarjeta)
ims = [Image.open(f'{OUT}/{n}.png') for n in ok]
w, h = 640, 360; sheet = Image.new('RGB', (w * 3, h * 2), (0, 0, 0))
for i, im in enumerate(ims): sheet.paste(im.resize((w, h)), ((i % 3) * w, (i // 3) * h))
sheet.save(f'{OUT}/hoja_tv.png')
mob = Image.new('RGB', (390 * 3, 220 * 2), (0, 0, 0))
for i, im in enumerate(ims): mob.paste(im.resize((390, 220)), ((i % 3) * 390, (i // 3) * 220))
mob.save(f'{OUT}/hoja_movil.png')
print('OK', ok)
