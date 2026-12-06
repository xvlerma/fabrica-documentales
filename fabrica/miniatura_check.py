#!/usr/bin/env python3
"""Reglas duras de docs/MINIATURAS.md §9 sobre una miniatura hecha con thumb.py --plantilla (lee <img>_pila.json).
Uso: python3 fabrica/miniatura_check.py <img.jpg> <manifiesto.json>   -> sale con 1 si alguna regla dura falla.
manifiesto: {"nivel": 1-4, "fuente": url, "autor":..., "licencia":..., "consulta": fecha} y, si nivel>=3, "puerta": "qué se buscó y por qué no hay nivel 1-2"."""
import sys, os, json, re
from PIL import Image
img, man = sys.argv[1], json.load(open(sys.argv[2]))
P = json.load(open(os.path.splitext(img)[0] + '_pila.json')); im = Image.open(img).convert('RGB')
F, A = [], []
if im.size != (1280, 720): F.append(f'tamaño {im.size}')
if os.path.getsize(img) > 2 * 1024 * 1024: F.append('pesa más de 2 MB')
et, ga, ca = P['textos']
if not et or ' ' in et.strip() or len(et) > 12: F.append(f'etiqueta «{et}» debe ser UNA palabra')
if len((ga + ' ' + ca).split()) > 6: F.append('más de 6 palabras entre titular y caja')
for k in ('etiqueta', 'gancho', 'caja'):
    if k in P and P[k][4] < 107: F.append(f'{k} a {P[k][4]} px (<107)')
top = min(P[k][1] for k in ('etiqueta', 'gancho', 'caja') if k in P); bot = max(P[k][3] for k in ('etiqueta', 'gancho', 'caja') if k in P)
if bot - top > 592: F.append(f'pila de {bot-top} px (>592)')
for k in ('etiqueta', 'gancho', 'caja'):
    if k in P and (P[k][0] < 64 or P[k][2] > 704): F.append(f'{k} fuera de la zona de texto x 64-704 ({P[k][0]}-{P[k][2]})')
    if k in P and P[k][2] > 1120 and P[k][3] > 650: F.append(f'{k} invade la reserva de duración')
BLOQ = r"te minti|no era así|lo que nadie cuenta|nunca volvieron|¿se repite|¿y en españa|\b(cay[óo]|dur[óo]|tard[óo])\s+(en\s+)?\d+\s*(años|meses|días)"
if re.search(BLOQ, (ga + ' ' + ca).lower()): F.append('copy bloqueado')
def L(c): c = [v / 255 for v in c]; c = [v / 12.92 if v <= .03928 else ((v + .055) / 1.055) ** 2.4 for v in c]; return .2126 * c[0] + .7152 * c[1] + .0722 * c[2]
def contraste(box, fg):
    # EJ20: a resolución real; se excluyen el texto y su borde antialias (máscara dilatada 9 px). Reducir a 40×12 mezclaba letra y fondo.
    from PIL import ImageFilter
    x0, y0, x1, y1 = [int(v) for v in box[:4]]; cr = im.crop((x0, y0, x1, y1))
    m = cr.convert('L').point(lambda v: 255 if v > 165 else 0).filter(ImageFilter.MaxFilter(9))
    r = [p for p, k in zip(cr.get_flattened_data(), m.get_flattened_data()) if not k] or list(cr.get_flattened_data())
    bg = sorted(r, key=L)[int(len(r) * .75)]   # fondo del área real (percentil 75: conservador)
    a, b = sorted([L(fg), L(bg)], reverse=True); return (a + .05) / (b + .05)
if 'gancho' in P:
    c = contraste(P['gancho'], (247, 245, 240))
    if c < 4.5: F.append(f'contraste del titular {c:.1f}:1 (<4,5)')
if man.get('nivel', 4) >= 3 and not man.get('puerta'): F.append('imagen IA sin registro de puerta (§7)')
if man.get('nivel', 4) <= 2 and not all(man.get(k) for k in ('fuente', 'autor', 'licencia', 'consulta')): F.append('manifiesto de archivo incompleto')
yel = sum(1 for p in im.resize((128, 72)).get_flattened_data() if p[0] > 200 and p[1] > 200 and p[2] < 90) / (128 * 72)
if yel > .22: A.append(f'amarillo {yel:.0%} del área')
print('REGLAS DURAS:', 'OK' if not F else 'FALLAN'); [print('  ✗', f) for f in F]; [print('  ! alerta:', a) for a in A]
sys.exit(1 if F else 0)
