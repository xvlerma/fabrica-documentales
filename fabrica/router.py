#!/usr/bin/env python3
"""Decide de qué fuente sale cada plano, leyendo la frase que se locuta.

El problema que resuelve: con 18 generadores dados de alta, alguien tiene que
decidir plano a plano si va archivo real, tarjeta de datos, mapa, ilustración IA
o clip. Hacerlo conversando son 280 decisiones y una fortuna en tokens. Aquí se
hace con reglas sobre el texto, sin una sola llamada a un modelo, y solo quedan
para revisión humana los planos que el router no ve claros.

Uso:
    python3 fabrica/router.py jobs/<id>            # informe por pantalla
    python3 fabrica/router.py jobs/<id> --escribe  # guarda plan_fuentes.json

Clases, por orden de prioridad:
  datos   cifras habladas -> tarjeta o gráfico animado. Es la prioridad más alta
          porque un número dicho sin imagen es la ocasión perdida más cara.
  mapa    movimiento geográfico -> mapa animado.
  ia      contrafactual: lo que NO pasó no tiene archivo posible, por definición.
  archivo hecho real datable -> metraje o foto de archivo.
"""
import json, os, re, sys, unicodedata

def _n(t):
    t = unicodedata.normalize('NFD', t.lower())
    return ''.join(c for c in t if unicodedata.category(c) != 'Mn')

# El guion es para locución, así que los números van ESCRITOS CON LETRA.
# Buscar dígitos no serviría de nada: hay que buscar las palabras.
NUMERO = r'(cero|uno|dos|tres|cuatro|cinco|seis|siete|ocho|nueve|diez|once|doce|trece|catorce|quince|veinte|treinta|cuarenta|cincuenta|sesenta|setenta|ochenta|noventa|cien|ciento|mil|millon|millones)'
DATOS = [
    (r'por ciento', 3), (r'\bcifras?\b', 2), (r'\bcoma\b', 2),
    (r'(calculan|cifra el total|estiman|estimaciones|se puede medir|coste medido|medible)', 2),
    (r'\brenta por habitante\b|\bproducto por habitante\b|\bcrecimiento\b', 2),
    (r'\bvictimas?\b|\bejecuciones\b|\bmuertos\b', 1),
    (NUMERO + r'\s+mil\b', 2), (r'\bmil\s+' + NUMERO, 1),
]
MAPA = [
    (r'(cruzo|cruzaron) el (rio|ebro)', 3), (r'llegaron al mediterraneo', 3),
    (r'partieron en dos|quedo aislada|dividio el territorio', 3),
    (r'\bfrente\b|\bfrentes\b|\bofensiva\b|\bterritorio\b', 1),
    (r'\b(cataluna|valencia|madrid|barcelona|checoslovaquia|grecia|polonia|moscu|europa occidental)\b', 1),
]
# El contrafactual viene marcado por la propia gramática: condicional y subjuntivo.
IA = [
    (r'\bhabria\b|\bhabrian\b|\bhubiera\b|\bhubieran\b', 3),
    (r'\bpudo ser\b|\bque pudo ser\b|\bpodria\b|\bimagina\b', 3),
    (r'\by si\b|\bcontrafactual\b|\bhipotesis\b|\bno lo sabemos\b|\bno hay datos\b', 2),
    (r'\bespana posible\b|\bhistoria virtual\b', 2),
]
ARCHIVO = [
    (r'mil novecientos', 2), (r'\bpaso de verdad\b|\besto paso\b|\bocurrio de verdad\b', 3),
    (r'\bfranco\b|\bnegrin\b|\bcasado\b|\bbesteiro\b|\bprieto\b|\bbenes\b|\bgottwald\b|\bmasaryk\b|\bstalin\b', 2),
    (r'\bfirma\b|\bse sublevo\b|\bgolpe de estado\b|\belecciones\b|\bacuerdo de munich\b|\bplan marshall\b', 2),
]
CLASES = [('datos', DATOS), ('mapa', MAPA), ('ia', IA), ('archivo', ARCHIVO)]
PESO = {'datos': 1.15, 'mapa': 1.05, 'ia': 1.0, 'archivo': 0.95}  # desempate por valor en pantalla


def clasifica(frase):
    t = _n(re.sub(r'\[[^\]]*\]', ' ', frase))          # fuera las marcas de locución
    p = {c: sum(w for rx, w in reglas if re.search(rx, t)) * PESO[c] for c, reglas in CLASES}
    orden = sorted(p.items(), key=lambda x: -x[1])
    mejor, seg = orden[0], orden[1]
    if mejor[1] == 0:
        return 'archivo', 0.0, p                        # sin señal: archivo por defecto
    conf = (mejor[1] - seg[1]) / mejor[1]               # 0 = empate, 1 = sin discusión
    return mejor[0], round(conf, 2), p


def main():
    job = sys.argv[1].rstrip('/')
    U = json.load(open(os.path.join(job, 'vunits.json')))
    plan, dudas = {}, []
    for u in U:
        n, frase = u[0], u[2]
        cls, conf, _ = clasifica(frase)
        plan[str(n)] = {'clase': cls, 'confianza': conf, 'frase': frase[:110]}
        if conf < 0.25: dudas.append((n, cls, conf, frase[:90]))
    cuenta = {}
    for v in plan.values(): cuenta[v['clase']] = cuenta.get(v['clase'], 0) + 1
    print(f'{len(plan)} unidades\n')
    for c, n in sorted(cuenta.items(), key=lambda x: -x[1]):
        print(f'  {c:8} {n:3}  ({n * 100 // len(plan)} %)')
    print(f'\n{len(dudas)} para revisar a mano (confianza < 0,25):')
    for n, c, cf, f in dudas: print(f'  u{n:<3} -> {c:8} {cf}  {f}')
    if '--escribe' in sys.argv:
        json.dump(plan, open(os.path.join(job, 'plan_fuentes.json'), 'w'), ensure_ascii=False, indent=1)
        print('\nescrito', os.path.join(job, 'plan_fuentes.json'))


if __name__ == '__main__':
    main()
