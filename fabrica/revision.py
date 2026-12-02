#!/usr/bin/env python3
"""Puerta de revisión ANTES de renderizar. Si no pasa, no se renderiza.

Nace de un desastre real: el episodio «¿Y si la República hubiera ganado?» se
renderizó entero con el 51,6 % del metraje en tarjetas de texto, el 5,6 % de
archivo, cero vídeo IA, cero animación de datos y un rótulo de marca cada minuto
con el título cortado por el borde. Treinta minutos de render tirados, y tres
tandas repetidas antes por fallos que esta puerta habría cazado en diez segundos.

La regla: esto se ejecuta sobre el EDL después del casting y antes del render.
Si devuelve código 1, el workflow para.

    python3 fabrica/revision.py jobs/<id> out/edl.json
"""
import json, os, sys

# Reparto de pantalla de un documental que no aburre. Son mínimos, no adornos.
# El reparto depende del tipo de episodio. Un documental de archivo puede y debe
# apoyarse en metraje real; un contrafactual no, porque de lo que NO ocurrió no existe
# archivo por definición: nadie filmó una España que no pasó. Aplicarle el reparto de
# archivo es lo que empuja al motor a tapar el hueco con tarjetas de texto.
PERFILES = {
    'archivo': dict(tarjetas_max=0.30, citas_max=0.10, archivo_min=0.55,
                    movimiento_min=0.50, metraje_min=0.15, grafismo_min=0.05, marca_max_por_min=0.15),
    'contrafactual': dict(tarjetas_max=0.30, citas_max=0.10, archivo_min=0.12,
                          movimiento_min=0.50, metraje_min=0.05, grafismo_min=0.10, marca_max_por_min=0.15),
    'mixto': dict(tarjetas_max=0.30, citas_max=0.10, archivo_min=0.30,
                  movimiento_min=0.50, metraje_min=0.10, grafismo_min=0.08, marca_max_por_min=0.15),
}
LIMITES = PERFILES['archivo']

# Un plano fijo con parallax 2.5D SÍ es movimiento, pero no equivale a metraje real:
# cuenta a mitad de precio. Así un episodio todo-parallax no pasa la puerta por
# acumulación, y a la vez un contrafactual con el vídeo IA congelado no queda sin salida.
PESO_PARALLAX = 0.5
TEXTO = ('quote', 'title', 'recap', 'list')
GRAFISMO = ('map', 'counter', 'timeline', 'versus', 'chart', 'bars')


def analiza(edl):
    E = json.load(open(edl)) if isinstance(edl, str) else edl
    tot = sum(s['d'] for s in E) or 1
    acc = dict(tarjetas=0.0, citas=0.0, archivo=0.0, ilustracion=0.0,
               movimiento=0.0, metraje=0.0, grafismo=0.0, parallax=0.0, marca=0, titulo=0)
    for s in E:
        sp = s['spec']; d = s['d']; c = sp.get('card') or {}
        t = c.get('type')
        if t:
            if t in GRAFISMO:
                acc['grafismo'] += d   # mapa, contador, cronología: son datos, no «texto sobre fondo»
                acc['movimiento'] += d # y se animan
            else:
                acc['tarjetas'] += d
            if t == 'quote': acc['citas'] += d
            if t == 'title': acc['titulo'] += 1; acc['marca'] += 1
        elif 'video' in sp or 'video_ia' in sp:
            acc['movimiento'] += d; acc['metraje'] += d
            acc['archivo' if 'video' in sp else 'ilustracion'] += d
        elif 'commons' in sp or 'photo' in sp:
            acc['archivo'] += d
            if sp.get('move') != 'flat':   # el motor da parallax/cámara a toda foto no «flat»
                acc['parallax'] += d; acc['movimiento'] += d * PESO_PARALLAX
        else:
            acc['ilustracion'] += d
            if sp.get('move') != 'flat':
                acc['parallax'] += d; acc['movimiento'] += d * PESO_PARALLAX
    return acc, tot


VENTANA_REPETICION = 3   # el mismo material no puede volver a verse en los 3 planos siguientes


def clave_material(sp):
    """Identidad del material de un plano: dos planos con la misma clave enseñan lo mismo."""
    c = sp.get('card') or {}
    if c:
        return ('card', json.dumps(c, sort_keys=True, ensure_ascii=False))
    for k in ('video', 'video_ia', 'anim', 'file', 'ai', 'photo'):
        if sp.get(k):
            v = sp[k]
            return (k, v if isinstance(v, str) else json.dumps(v, sort_keys=True))
    return None


def repeticiones(edl):
    """Planos que repiten material ya visto hace menos de VENTANA_REPETICION planos.
    Regla del creador (2-12-2026): nunca el mismo clip o imagen dos veces seguidas.
    Incluye las 'continuaciones' de un plano partido: para el espectador es repetición."""
    E = json.load(open(edl)) if isinstance(edl, str) else edl
    vistos, out = [], []
    for i, s in enumerate(E):
        k = clave_material(s['spec'])
        if k is not None:
            for j in range(max(0, i - VENTANA_REPETICION), i):
                if vistos[j] == k:
                    out.append((j, i, s.get('t', 0), k[1][:60]))
                    break
        vistos.append(k)
    return out


def auditoria(edl, root='.'):
    """Revisión total previa al render (orden del creador, 2-12-2026): además del reparto de pantalla
    y las repeticiones, falla por huecos/solapes en la línea de tiempo, planos absurdamente cortos o
    largos, archivos que no existen, el mismo recurso demasiado reutilizado y rótulos de título de más."""
    E = json.load(open(edl)) if isinstance(edl, str) else edl
    f = []
    huecos = []
    for a, b in zip(E, E[1:]):
        gap = b['t'] - (a['t'] + a['d'])
        if abs(gap) > 0.15: huecos.append((a.get('n'), round(gap, 2)))
    if huecos: f.append(f"{len(huecos)} huecos/solapes en la línea de tiempo (plano, segundos): {huecos[:6]}")
    cortos = [s.get('n') for s in E if s['d'] < 0.6]
    largos = [(s.get('n'), round(s['d'])) for s in E if s['d'] > 14 and not (s['spec'].get('card') or {}).get('type')]
    if cortos: f.append(f"planos de menos de 0,6 s (parpadeo): {cortos[:8]}")
    if largos: f.append(f"planos de más de 14 s sobre un mismo recurso (se hacen pesados): {largos[:8]}")
    falt = []
    usos = {}
    for s in E:
        sp = s['spec']
        for k in ('file', 'video', 'video_ia'):
            v = sp.get(k)
            if isinstance(v, str) and ('/' in v or v.endswith(('.mp4', '.jpg', '.png'))):
                if not os.path.exists(os.path.join(root, v)): falt.append(v)
        k = clave_material(sp)
        if k and k[0] != 'card': usos[k] = usos.get(k, 0) + 1
    if falt: f.append(f"{len(set(falt))} archivos referenciados que no existen: {sorted(set(falt))[:5]}")
    abuso = [(k[1][:50], n) for k, n in usos.items() if n > 3]
    if abuso: f.append(f"recursos usados más de 3 veces en todo el episodio: {abuso[:5]}")
    marcas = sum(1 for s in E if (s['spec'].get('card') or {}).get('type') in ('title', 'brand'))
    if marcas > 1: f.append(f"{marcas} tarjetas de título/marca (el creador no quiere tarjetas de título DocuVox en mitad del episodio; máximo 1)")
    return f


def perfil_de(job_dir):
    p = os.path.join(job_dir, 'job.json')
    if os.path.exists(p):
        try: return json.load(open(p)).get('perfil', 'archivo')
        except Exception: pass
    return 'archivo'


def revisa(job_dir, edl, perfil=None):
    global LIMITES
    LIMITES = PERFILES.get(perfil or perfil_de(job_dir), PERFILES['archivo'])
    acc, tot = analiza(edl)
    mins = tot / 60
    r = {
        'tarjetas':   acc['tarjetas'] / tot,
        'citas':      acc['citas'] / tot,
        'archivo':    acc['archivo'] / tot,
        'movimiento': acc['movimiento'] / tot,
        'metraje':    acc['metraje'] / tot,
        'grafismo':   acc['grafismo'] / tot,
        'marca_min':  acc['marca'] / mins,
    }
    fallos = []
    if r['tarjetas'] > LIMITES['tarjetas_max']:
        fallos.append(f"texto sobre fondo {r['tarjetas']*100:.0f} % (máximo {LIMITES['tarjetas_max']*100:.0f} %): el montaje parece barato")
    if r['citas'] > LIMITES['citas_max']:
        fallos.append(f"tarjetas de cita {r['citas']*100:.0f} % (máximo {LIMITES['citas_max']*100:.0f} %): se están usando como relleno")
    if r['archivo'] < LIMITES['archivo_min']:
        fallos.append(f"archivo real {r['archivo']*100:.0f} % (mínimo {LIMITES['archivo_min']*100:.0f} %): sin metraje real no hay autoridad documental")
    if r['movimiento'] < LIMITES['movimiento_min']:
        fallos.append(f"material en movimiento {r['movimiento']*100:.0f} % (mínimo {LIMITES['movimiento_min']*100:.0f} %): todo quieto cansa")
    if r['metraje'] < LIMITES['metraje_min']:
        fallos.append(f"metraje de verdad {r['metraje']*100:.0f} % (mínimo {LIMITES['metraje_min']*100:.0f} %): "
                      f"parallax sobre foto fija no es movimiento real; hace falta vídeo de archivo o clip")
    if r['grafismo'] < LIMITES['grafismo_min']:
        fallos.append(f"grafismo de datos {r['grafismo']*100:.0f} % (mínimo {LIMITES['grafismo_min']*100:.0f} %): las cifras habladas se pierden")
    if r['marca_min'] > LIMITES['marca_max_por_min']:
        fallos.append(f"{acc['marca']} rótulos de marca en {mins:.0f} min: uno cada {mins/max(acc['marca'],1):.1f} min, cansa")
    rep = repeticiones(edl)
    if rep:
        ej = '; '.join(f"plano {i} repite el {j} (t={t:.0f}s, {m})" for j, i, t, m in rep[:5])
        fallos.append(f"{len(rep)} planos repiten material de hace menos de {VENTANA_REPETICION} planos: {ej}. "
                      f"Nunca el mismo clip o imagen dos veces seguidas: cambia de plano o de encuadre")
    fallos += auditoria(edl)
    return r, fallos, acc


def _marca(job, on):
    try:
        import puertas; puertas.marca(job, 'revision_ok', on)
    except Exception as e: print('aviso puertas:', e)


def main():
    job, edl = sys.argv[1].rstrip('/'), sys.argv[2]
    perfil = sys.argv[3] if len(sys.argv) > 3 else None
    r, fallos, acc = revisa(job, edl, perfil)
    print(f'REPARTO DE PANTALLA · perfil: {perfil or perfil_de(job)}')
    for k in ('archivo', 'ilustracion', 'movimiento', 'metraje', 'grafismo', 'tarjetas', 'citas'):
        v = r.get(k, acc.get(k, 0) / 1)
        if k in r: print(f'  {k:12} {r[k]*100:5.1f} %')
    print(f"  rótulos de marca: {acc['marca']}")
    if fallos:
        print('\nNO RENDERIZAR. Lo que falla:')
        for f in fallos: print('  ✗', f)
        print('\nCorrige el guion visual y vuelve a lanzar el casting.')
        _marca(job, False); sys.exit(1)
    _marca(job, True); print('\nREVISIÓN: OK, se puede renderizar.')


if __name__ == '__main__':
    main()
