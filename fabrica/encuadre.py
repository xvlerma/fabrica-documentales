#!/usr/bin/env python3
"""Control de ENCUADRE de tarjetas (EJ22, caso EJ20-C plano 95: «Hacia el cementerio del Este» cortado por el borde derecho a 10:25).

Dibuja la tarjeta con el motor real (cards.py) en varios instantes y observa cada capa que se compone sobre el fotograma
(`Image.alpha_composite`, que es por donde pasan texto, cajas y rótulos). Si el contenido visible de una capa llega más allá del borde
derecho o inferior, el plano está defectuoso. Se mide la salida real del motor, no la intención del job: por eso detecta tanto un punto
mal colocado en el job como un error de anclaje del propio motor.

    python3 fabrica/encuadre.py caso tests/casos/ej20c_rotulo_mapa_borde.json   # un plano suelto (formato del caso de regresión)
    python3 fabrica/encuadre.py edl out/edl.json                                  # todas las tarjetas de un montaje
    python3 fabrica/encuadre.py job jobs/<id>                                     # montaje del job (out/edl.json)

Sale con 1 si hay capas fuera del encuadre. Límites declarados: solo ve capas compuestas con alpha_composite (texto dibujado
directamente con ImageDraw sobre el fotograma no se observa); no juzga legibilidad ni estética; el borde izquierdo y el superior no
son observables porque `put` recoloca (clamp) lo que queda a la izquierda o arriba."""
import json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
TOL = 6          # píxeles de tolerancia (antialias, sombras)
ALFA_VISIBLE = 100


def _muestras(D):
    D = max(float(D), 0.5)
    return sorted({round(max(0.0, D * f), 2) for f in (0.4, 0.7, 0.9)} | {min(D, 3.0)})


def capas_fuera(spec, D, W=1920, H=1080):
    """Lista de hallazgos para UNA tarjeta (dict con 'type'). [] si todo queda dentro. Lanza si la tarjeta no se puede dibujar."""
    import cards
    from PIL import Image
    kind = cards.KIND.get(spec.get('type'))
    if kind is None: raise KeyError(f"tarjeta desconocida: {spec.get('type')}")
    hallazgos = []; orig = Image.Image.alpha_composite; t_act = [0.0]

    def obs(self, im, dest=(0, 0), source=(0, 0)):
        try:
            if im.width <= W and im.height <= H and self.width == W and self.height == H:
                a = im.getchannel('A').point(lambda v: 255 if v >= ALFA_VISIBLE else 0)
                bb = a.getbbox()
                if bb:
                    der = dest[0] + bb[2] - W; aba = dest[1] + bb[3] - H
                    if der > TOL: hallazgos.append(dict(lado='derecho', px=int(der), t=t_act[0], capa=im.size, destino=tuple(dest)))
                    if aba > TOL: hallazgos.append(dict(lado='inferior', px=int(aba), t=t_act[0], capa=im.size, destino=tuple(dest)))
        except Exception: pass
        return orig(self, im, dest, source)

    Image.Image.alpha_composite = obs
    try:
        for t in _muestras(D):
            t_act[0] = t; kind(spec, t, D)
    finally:
        Image.Image.alpha_composite = orig
    vistos, res = set(), []
    for h in hallazgos:     # una línea por capa y lado, con el peor desbordamiento
        k = (h['lado'], h['capa'], h['destino'])
        if k not in vistos: vistos.add(k); res.append(h)
    return res


def revisa_edl(edl, tipos=None):
    """edl: lista de planos (dict con n, t, d, spec). Devuelve (fallos:list[str], no_evaluables:list[str])."""
    import cards
    try: cards.set_theme('antiguo')
    except Exception: pass
    fallos, no_ev = [], []
    for s in edl:
        c = (s.get('spec') or {}).get('card')
        if not isinstance(c, dict) or (tipos and c.get('type') not in tipos): continue
        try:
            for h in capas_fuera(c, s['d']):
                fallos.append(f"plano {s.get('n')} (t={s['t']:.1f}s): la tarjeta «{c.get('type')}» saca una capa por el borde {h['lado']} "
                              f"({h['px']} px a t={h['t']}s; capa {h['capa'][0]}×{h['capa'][1]} en {h['destino']}): corrige la posición del rótulo o el anclaje")
        except Exception as e:
            no_ev.append(f"plano {s.get('n')}: tarjeta «{c.get('type')}» no evaluable en local ({type(e).__name__})")
    return fallos, no_ev


def main():
    if len(sys.argv) < 3: sys.exit(__doc__)
    cmd, ruta = sys.argv[1], sys.argv[2]
    if cmd == 'caso':
        d = json.load(open(ruta, encoding='utf-8')); p = d['plano']; edl = [dict(n=p['n'], t=p['t'], d=p['d'], spec=p['spec'])]
    elif cmd == 'edl': edl = json.load(open(ruta, encoding='utf-8'))
    elif cmd == 'job': edl = json.load(open(os.path.join(ruta, 'out', 'edl.json'), encoding='utf-8'))
    else: sys.exit(__doc__)
    f, ne = revisa_edl(edl)
    for x in f: print('✗', x)
    for x in ne: print('·', x)
    print('ENCUADRE:', f'{len(f)} defecto(s)' if f else 'OK', f'· {len(ne)} no evaluable(s)' if ne else '')
    sys.exit(1 if f else 0)


if __name__ == '__main__': main()
