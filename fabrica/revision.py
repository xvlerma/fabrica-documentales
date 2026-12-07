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
# Perfil «editorial» (Ejecución 15, política EJ14): los mismos números del perfil archivo, pero como INDICADORES que se miden y se
# registran, no como bloqueo. Siguen bloqueando repeticiones, huecos, planos fuera de rango, archivos inexistentes, recursos
# sobreusados, tarjetas de marca de más y toda la comprobación de rótulos y legibilidad. Se activa con "perfil": "editorial" o con
# un "formato" explícito en job.json; sin ninguno de los dos todo funciona como antes (perfil archivo).
PERFILES['editorial'] = dict(PERFILES['archivo'], indicadores=True)
# EJ16: «editorial» es el perfil POR DEFECTO. «estricto» (alias de archivo/contrafactual/mixto) queda para quien quiera cuotas bloqueantes.
# Suelo anti-tostón del perfil editorial (EJ17 revisó la evidencia): el único fracaso conocido (1-12-2026) fue 51,6 % de texto y 0 % de movimiento.
# El texto NO tiene suelo bloqueante (ese episodio no lo habría rebasado, y un montaje de texto casi siempre tiene movimiento ~0, que sí bloquea):
# el 60 % queda como indicador de severidad alta. BLOQUEA solo el movimiento <10 %, con excepción motivada por género en job.json:
#   "suelo_movimiento": {"min": 0.03, "motivo": "documental de fotografía fija deliberada"}   (sin motivo no vale; queda registrado)
PERFILES['estricto'] = PERFILES['archivo']
SUELO_TEXTO_ALTO = 0.60; SUELO_MOVIMIENTO_MIN = 0.10
LIMITES = PERFILES['editorial']

# Un plano fijo con parallax 2.5D SÍ es movimiento, pero no equivale a metraje real:
# cuenta a mitad de precio. Así un episodio todo-parallax no pasa la puerta por
# acumulación, y a la vez un contrafactual con el vídeo IA congelado no queda sin salida.
PESO_PARALLAX = 0.5
TEXTO = ('quote', 'title', 'recap', 'list')
GRAFISMO = ('map', 'counter', 'timeline', 'versus', 'chart', 'bars', 'flow')


REVISION_DETALLE = {}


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
        elif 'commons' in sp or 'photo' in sp or '/archivo/' in str(sp.get('image', '')):   # EJ20: archivo local con ficha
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
    for k in ('video', 'video_ia', 'anim', 'file', 'ai', 'photo', 'commons', 'image'):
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
        # EJ18-D: el mismo texto destacado (kw) o rótulo (lt) en dos planos seguidos es redundancia visual (la pregunta repetida del prólogo)
        if i > 0:
            for campo in ('kw', 'lt'):
                a_, b_ = E[i - 1]['spec'].get(campo), s['spec'].get(campo)
                if a_ and b_ and json.dumps(a_, ensure_ascii=False) == json.dumps(b_, ensure_ascii=False):
                    out.append((i - 1, i, s.get('t', 0), f'{campo} repetido: {str(a_)[:50]}'))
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


# --- Comprobaciones de tarjetas y rótulos (Ejecución 07) ------------------------------------------------------
import re

import hashlib

RECURSOS_ARCHIVO = ('video', 'video_ia', 'anim', 'file', 'ai', 'photo')


def _sha_archivo(ruta, cache={}):
    try: st = os.stat(ruta)
    except OSError: return None
    k = (ruta, st.st_size, int(st.st_mtime))
    if k not in cache:
        h = hashlib.sha256()
        with open(ruta, 'rb') as f:
            for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
        cache[k] = h.hexdigest()
    return cache[k]


def _norm_plano(s):
    """Lo que identifica un plano del montaje: cuándo, cuánto, de qué unidad y qué enseña (incluidos rótulo y subtítulo)."""
    return [round(float(s.get('t', 0)), 2), round(float(s.get('d', 0)), 2), s.get('unit'), s.get('spec')]


def huella_sync(shots):
    """Huella del reparto de tiempos y rótulos (no de los recursos): liga el registro de sincronía a su montaje."""
    base = [[round(float(s.get('t', 0)), 2), round(float(s.get('d', 0)), 2), s.get('unit'), (s.get('spec') or {}).get('lt')] for s in shots]
    return hashlib.sha256(json.dumps(base, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:16]


def huella_montaje(job_dir, edl, root=None, desde=None, hasta=None):
    """Huella del montaje y de los recursos que se revisan: EDL normalizado + contenido de los archivos de recurso que existen
    (nombres de recurso externos cuentan por nombre) + evidencias de rótulos + registro de sincronía. Con desde/hasta, solo ese tramo."""
    E = json.load(open(edl)) if isinstance(edl, str) else edl
    E = _ventana(E, desde, hasta)
    root = root or os.getcwd(); h = hashlib.sha256(); con = sin = 0
    for s in E:
        h.update(json.dumps(_norm_plano(s), ensure_ascii=False, sort_keys=True).encode())
        sp = s.get('spec') or {}
        for k in RECURSOS_ARCHIVO:
            v = sp.get(k)
            if isinstance(v, str) and ('/' in v or '.' in os.path.basename(v)):
                sh_ = _sha_archivo(v if os.path.isabs(v) else os.path.join(root, v))
                if sh_: h.update(sh_.encode()); con += 1
                else: sin += 1
    extra = {}
    for nombre in ('rotulos_evidencia.json',):
        p = os.path.join(job_dir, nombre)
        extra[nombre] = _sha_archivo(p) or ''
    sp_ = os.path.join(os.path.dirname(os.path.abspath(edl)) if isinstance(edl, str) else os.path.join(job_dir, 'out'), 'sincronia.txt')
    extra['sincronia.txt'] = _sha_archivo(sp_) or '' if isinstance(edl, str) else ''
    if not isinstance(edl, str):  # el motor entrega los planos en memoria: el registro está en job/out
        extra['sincronia.txt'] = _sha_archivo(os.path.join(job_dir, 'out', 'sincronia.txt')) or ''
    h.update(json.dumps(extra, sort_keys=True).encode())
    return dict(huella=h.hexdigest(), planos=len(E), recursos_con_archivo=con, recursos_sin_archivo_local=sin, evidencias=extra)


def _ventana(E, desde, hasta):
    return [s for s in E if (desde is None or s.get('t', 0) >= desde) and (hasta is None or s.get('t', 0) < hasta)]


MEDIO_BLOQUEA = ('quote', 'ficha')   # EJ20-C: ver tarjetas()
MINIMOS_PROBADOS = ('counter',)   # tiempo de lectura probado en vídeo (Ejecuciones 06-07); el resto de mínimos es provisional


def tarjetas(edl, theme='antiguo', desde=None, hasta=None, cache={}):
    """Para cada tarjeta: duración disponible frente a (momento en que el dato está completo) + (tiempo de lectura previsto).
    Los fotogramas se renderizan de verdad con cards.py (no son fórmulas), así que sirve para cualquier tipo de tarjeta
    y respeta spec['anim'] ('estatica' | 'rapida'), que es la forma de corregir la animación sin tocar el guion.
    Solo los mínimos PROBADOS bloquean (hoy: contador, 1,0 s de lectura, medido en vídeo exportado); los demás son provisionales:
    se listan como AVISO y quedan en el registro, pero no bloquean hasta contrastarlos con más ejemplos.
    Devuelve (filas, fallos, avisos)."""
    import cards as CARDS
    CARDS.set_theme(theme)
    E = json.load(open(edl)) if isinstance(edl, str) else edl
    filas, fallos, avisos = [], [], []
    for s in _ventana(E, desde, hasta):
        c = (s['spec'] or {}).get('card')
        if not c or c.get('type') not in CARDS.KIND or c.get('type') in ('title', 'brand'): continue
        k = (json.dumps(c, sort_keys=True, ensure_ascii=False), round(s['d'], 2))
        if k not in cache: cache[k] = CARDS.completo_a(c, s['d'])
        comp = cache[k]; leg = s['d'] - comp; need = CARDS.lectura_min(c)
        f = dict(n=s.get('n'), t=round(s['t'], 2), tipo=c['type'], etiqueta=str(c.get('label') or c.get('title') or c.get('header') or c.get('name') or c.get('text') or '')[:30],
                 d=round(s['d'], 2), completa_a=comp, legible=round(leg, 2), minimo=round(need, 2), ok=leg >= need,
                 probado=c['type'] in MINIMOS_PROBADOS)
        filas.append(f)
        # EJ20-C: en citas y fichas, quedarse por debajo de la MITAD del mínimo provisional sí bloquea. Contrastado con el máster EJ20-B:
        # las tres tarjetas que Joaquín marcó (0,92 s de 6,3; 0,19 s de 8,1; ficha 1,09 s de 3,2) caen ahí y ninguna de las que funcionaron.
        if not f['ok'] and c['type'] in MEDIO_BLOQUEA and leg < need / 2:
            fallos.append(f"tarjeta {c['type']} «{f['etiqueta']}» (plano {f['n']}, t={f['t']:.1f}s): solo {f['legible']:.2f} s con el texto completo "
                          f"(el mínimo provisional es {f['minimo']:.1f} s y por debajo de la mitad no da tiempo a leerla). Alarga el plano, adelanta su entrada o acorta el texto")
        elif not f['ok'] and not f['probado']:
            avisos.append(f"AVISO (mínimo provisional, no bloquea): tarjeta {c['type']} «{f['etiqueta']}» (plano {f['n']}, t={f['t']:.1f}s): queda {f['legible']:.2f} s legible "
                          f"y el mínimo provisional es {f['minimo']:.1f} s. Se registra para contrastarlo con más ejemplos")
        elif not f['ok']:
            fallos.append(f"tarjeta {c['type']} «{f['etiqueta']}» (plano {f['n']}, t={f['t']:.1f}s): dura {f['d']:.2f} s, el dato está completo a los "
                          f"{comp:.2f} s y queda {f['legible']:.2f} s legible (mínimo {f['minimo']:.1f} s). Corrige la animación de esa tarjeta "
                          f"(\"anim\": \"rapida\" o \"estatica\") o alarga/mueve el plano, y vuelve a revisar")
    return filas, fallos, avisos


def lecturas(edl, desde=None, hasta=None):
    """EJ20-C. Citas que la voz lee en voz alta: el final del texto de la tarjeta tiene que oírse MIENTRAS la tarjeta está en pantalla.
    Bloquea si las últimas palabras de la cita se oyen en un plano posterior (la tarjeta se fue antes de que acabara la lectura:
    6:10 y 13:52 de EJ20-B). Avisa si la tarjeta entra mucho antes que sus palabras (6:24 de EJ20-B). Usa 'heard' del EDL."""
    E = json.load(open(edl)) if isinstance(edl, str) else edl
    filas, fallos, avisos = [], [], []
    W_ = [s_ for s_ in _ventana(E, desde, hasta)]
    for k, s in enumerate(W_):
        c = (s.get('spec') or {}).get('card') or {}
        if c.get('type') != 'quote': continue
        ct = _toks(re.sub(r'\[…\]|\[\.\.\.\]', ' ', str(c.get('text', '')))); hd = _toks(s.get('heard', ''))
        if len(ct) < 4: continue
        ini, fin = ct[:3], ct[-4:]
        def pos(seq, a):
            return next((i for i in range(len(a) - len(seq) + 1) if a[i:i + len(seq)] == seq), None)
        p_ini = pos(ini, hd)
        nxt = ' '.join(x.get('heard', '') for x in W_[k + 1:k + 3])
        leida = p_ini is not None or pos(ini, _toks(nxt)) is not None
        if not leida: continue
        f = dict(n=s.get('n'), t=round(s['t'], 2), d=round(s['d'], 2), texto=' '.join(ct[:6]))
        if pos(fin, hd) is None and pos(fin, _toks(nxt)) is not None:
            f['fallo'] = 'sigue oyéndose después'; fallos.append(
                f"cita «{f['texto']}…» (plano {f['n']}, t={f['t']:.1f}s): sus últimas palabras («{' '.join(fin)}») se oyen cuando la tarjeta ya no está. "
                "Alarga la tarjeta hasta el final de la lectura o retira el plano que la corta")
        elif p_ini and hd:
            adel = s['d'] * p_ini / max(1, len(hd))
            f['adelanto_s'] = round(adel, 2)
            if adel > 3.0: avisos.append(f"AVISO: cita «{f['texto']}…» (plano {f['n']}, t={f['t']:.1f}s) entra {adel:.1f} s antes de que se oigan sus palabras")
        filas.append(f)
    return filas, fallos, avisos


def _evidencias(job_dir):
    p = os.path.join(job_dir, 'rotulos_evidencia.json')
    if os.path.exists(p):
        try: return json.load(open(p))
        except Exception as e: print('aviso rotulos_evidencia.json ilegible:', e)
    return []


def _norm_r(x): return re.sub(r'\s+', ' ', str(x or '').strip().lower())


def _toks(x): return re.findall(r'\w+', _norm_r(x))


def _contiene(heard, frase):
    a, b = _toks(heard), _toks(frase)
    return bool(b) and any(a[i:i + len(b)] == b for i in range(len(a) - len(b) + 1))


def _sync_registro(edl, E):
    """Lee out/sincronia.txt (junto al EDL). Devuelve (retirados, motivo_no_evaluable). Sin registro, o con registro de otro
    montaje, NO se sabe qué rótulos retiró el motor: no es 'cero retiradas', es no evaluable."""
    sp = os.path.join(os.path.dirname(os.path.abspath(edl)) if isinstance(edl, str) else '.', 'sincronia.txt')
    if not os.path.exists(sp): return None, 'falta out/sincronia.txt (el motor no dejó registro de qué rótulos retiró)'
    lns = [l.strip() for l in open(sp, encoding='utf-8') if l.strip()]
    cab = next((l for l in lns if l.startswith('# SINCRONIA EVALUADA')), None)
    if not cab: return None, 'out/sincronia.txt no trae la cabecera «# SINCRONIA EVALUADA» (registro antiguo o incompleto)'
    m = re.search(r'huella_sync=(\w+)', cab)
    if not m or m.group(1) != huella_sync(E): return None, 'el registro de sincronía pertenece a otro montaje (tiempos o rótulos distintos del EDL)'
    ret = []
    for ln in lns:
        m = re.match(r'plano (\d+) t=([\d.]+)s: rótulo "(.+?)" sin mención: retirado(?: \[sub="(.*)"\])?$', ln)
        if m: ret.append(dict(n=int(m.group(1)), t=float(m.group(2)), rotulo=m.group(3), sub=m.group(4) or ''))
    return ret, None


def rotulos(job_dir, edl, desde=None, hasta=None):
    """Anticipa qué rótulos (lower thirds) mostrará y cuáles retirará el motor, y exige evidencia LIGADA a cada uso.
    Una evidencia solo vale para un rótulo si coinciden, de forma EXACTA (tras normalizar mayúsculas y espacios):
      · el recurso (no vale vacío, ni que un nombre contenga al otro),
      · el texto principal y el subtítulo del rótulo,
      · el contexto: la frase del registro debe oírse en ese plano (campo «heard» del EDL).
    Estados: 'verificada' (identidad contrastada con la ficha), 'descripcion_ficha' (texto que la ficha sostiene; NO es identidad)
    y 'retirado_editorial' (con motivo; ligada a recurso, rótulo y subtítulo). Si falta el registro de sincronía el resultado
    es NO EVALUABLE (clave 'no_evaluable'), nunca «sin retiradas».
    Devuelve (resumen, fallos)."""
    E = json.load(open(edl)) if isinstance(edl, str) else edl
    ev = _evidencias(job_dir); fallos = []
    def reg(rot, sub, rec, heard, retirado=False):
        """(entrada, por_qué_no). Entrada solo si todo coincide exacto."""
        cerca = []
        for e in ev:
            if _norm_r(e.get('rotulo')) != _norm_r(rot): continue
            if not _norm_r(e.get('recurso')) or not _norm_r(rec) or _norm_r(e['recurso']) != _norm_r(rec):
                cerca.append(f"recurso del registro «{e.get('recurso') or ''}» ≠ «{rec or ''}»"); continue
            if _norm_r(e.get('subtitulo')) != _norm_r(sub):
                cerca.append(f"subtítulo del registro «{e.get('subtitulo') or ''}» ≠ «{sub or ''}»"); continue
            if not retirado:
                if not _norm_r(e.get('contexto')): cerca.append('el registro no declara contexto (frase oída)'); continue
                if not _contiene(heard, e['contexto']): cerca.append(f"el contexto «{e['contexto']}» no se oye en el plano"); continue
            return e, None
        return None, ('; '.join(cerca) if cerca else 'sin registro')
    por_n = {s.get('n'): s for s in E}
    win = {s.get('n') for s in _ventana(E, desde, hasta)}
    mostrados, retirados = [], []
    for s in _ventana(E, desde, hasta):
        lt = s['spec'].get('lt')
        if lt:
            k = clave_material(s['spec']); rec = k[1] if k else ''
            e_, why = reg(lt[0], lt[1] if len(lt) > 1 else '', rec, s.get('heard', ''))
            mostrados.append(dict(n=s.get('n'), t=round(s['t'], 2), rotulo=lt[0], sub=(lt[1] if len(lt) > 1 else ''), recurso=str(rec)[:50], reg=e_, motivo_sin_vinculo=why))
    ret, no_eval = _sync_registro(edl, E)
    if ret is not None:
        for r in ret:
            if r['n'] not in win: continue
            k = clave_material(por_n[r['n']]['spec']) if r['n'] in por_n else None; rec = k[1] if k else ''
            e_, why = reg(r['rotulo'], r['sub'], rec, '', retirado=True)
            retirados.append(dict(n=r['n'], t=r['t'], rotulo=r['rotulo'], sub=r['sub'], recurso=str(rec)[:50], reg=e_, motivo_sin_vinculo=why))
    for r in retirados:
        if not (r['reg'] and r['reg'].get('estado') == 'retirado_editorial' and r['reg'].get('motivo')):
            fallos.append(f"rótulo «{r['rotulo']}» RETIRADO por el motor en el plano {r['n']} (t={r['t']:.1f}s, {r['recurso'] or 'recurso sin identificar'}): no hay mención en ±2 s. "
                          f"Retirada inesperada ({r['motivo_sin_vinculo']}): mueve el plano junto a la mención, o quítalo del guion y regístralo como retirado_editorial, con recurso y subtítulo exactos y motivo")
    ver = desc = 0
    for r in mostrados:
        e = r['reg']; est = (e or {}).get('estado')
        if est == 'verificada' and e.get('ficha') and e.get('fecha'): ver += 1
        elif est == 'descripcion_ficha' and e.get('ficha') and e.get('fecha'): desc += 1
        else:
            fallos.append(f"rótulo «{r['rotulo']}»{' · «'+r['sub']+'»' if r['sub'] else ''} sobre «{r['recurso']}» (plano {r['n']}, t={r['t']:.1f}s): evidencia PENDIENTE ({r['motivo_sin_vinculo']}). "
                          f"Que el nombre coincida con el del archivo no basta: contrasta la ficha con lo que muestra el recurso y regístralo en rotulos_evidencia.json "
                          f"(recurso, rotulo, subtitulo, contexto exactos)")
    resumen = dict(mostrados=len(mostrados), verificados=ver, descripciones_de_ficha=desc, retirados_por_motor=len(retirados),
                   detalle_mostrados=mostrados, detalle_retirados=retirados, no_evaluable=no_eval)
    return resumen, fallos


def perfil_de(job_dir):
    p = os.path.join(job_dir, 'job.json')
    if os.path.exists(p):
        try:
            j = json.load(open(p))
            return j.get('perfil') or 'editorial'
        except Exception: pass
    return 'editorial'


def revisa(job_dir, edl, perfil=None, desde=None, hasta=None, theme=None):
    global LIMITES
    LIMITES = PERFILES.get(perfil or perfil_de(job_dir), PERFILES['editorial'])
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
    fallos = []; indic = []
    ind_mode = bool(LIMITES.get('indicadores'))
    cuota = indic if ind_mode else fallos   # en el perfil editorial las cuotas se miden, no bloquean
    marca_min = r['marca_min']; marca_ctx = None
    try:
        ctx = json.load(open(os.path.join(job_dir, 'job.json'))).get('contexto_episodio') if os.path.exists(os.path.join(job_dir, 'job.json')) else None
    except Exception: ctx = None
    if ind_mode and ctx and ctx.get('minutos'):
        marca_min = ctx['marcas'] / ctx['minutos']; marca_ctx = ctx
    r['marca_min'] = marca_min
    parcial = desde is not None or hasta is not None
    REVISION_DETALLE.clear(); REVISION_DETALLE['indicadores'] = indic
    if not parcial:
        if ind_mode and r['tarjetas'] > SUELO_TEXTO_ALTO:
            indic.append(f"SEVERIDAD ALTA: texto sobre fondo {r['tarjetas']*100:.0f} % (por encima de {SUELO_TEXTO_ALTO*100:.0f} %); no bloquea, pero justifica el género en el historial")
        if ind_mode:
            minimo, motivo = SUELO_MOVIMIENTO_MIN, None
            try:
                sm = json.load(open(os.path.join(job_dir, 'job.json'))).get('suelo_movimiento') if os.path.exists(os.path.join(job_dir, 'job.json')) else None
                if isinstance(sm, dict) and str(sm.get('motivo', '')).strip() and isinstance(sm.get('min'), (int, float)): minimo, motivo = float(sm['min']), sm['motivo']
            except Exception: pass
            if motivo: indic.append(f"suelo de movimiento ajustado a {minimo*100:.0f} % por motivo declarado: {motivo}")
            if r['movimiento'] < minimo:
                fallos.append(f"suelo anti-tostón: material en movimiento {r['movimiento']*100:.0f} % (por debajo de {minimo*100:.0f} % no se renderiza; si el género lo justifica, declara \"suelo_movimiento\" con motivo en job.json)")
        if r['tarjetas'] > LIMITES['tarjetas_max']:
            cuota.append(f"texto sobre fondo {r['tarjetas']*100:.0f} % (máximo {LIMITES['tarjetas_max']*100:.0f} %): el montaje parece barato")
        if r['citas'] > LIMITES['citas_max']:
            cuota.append(f"tarjetas de cita {r['citas']*100:.0f} % (máximo {LIMITES['citas_max']*100:.0f} %): se están usando como relleno")
        if r['archivo'] < LIMITES['archivo_min']:
            cuota.append(f"archivo real {r['archivo']*100:.0f} % (mínimo {LIMITES['archivo_min']*100:.0f} %): sin metraje real no hay autoridad documental")
        if r['movimiento'] < LIMITES['movimiento_min']:
            cuota.append(f"material en movimiento {r['movimiento']*100:.0f} % (mínimo {LIMITES['movimiento_min']*100:.0f} %): todo quieto cansa")
        if r['metraje'] < LIMITES['metraje_min']:
            cuota.append(f"metraje de verdad {r['metraje']*100:.0f} % (mínimo {LIMITES['metraje_min']*100:.0f} %): "
                          f"parallax sobre foto fija no es movimiento real; hace falta vídeo de archivo o clip")
        if r['grafismo'] < LIMITES['grafismo_min']:
            cuota.append(f"grafismo de datos {r['grafismo']*100:.0f} % (mínimo {LIMITES['grafismo_min']*100:.0f} %): las cifras habladas se pierden")
        if r['marca_min'] > LIMITES['marca_max_por_min']:
            if marca_ctx: cuota.append(f"marca medida sobre el episodio completo: {marca_ctx['marcas']} en {marca_ctx['minutos']:.1f} min = {r['marca_min']:.2f}/min (máx. {LIMITES['marca_max_por_min']}/min)")
            else: cuota.append(f"{acc['marca']} rótulos de marca en {mins:.0f} min: uno cada {mins/max(acc['marca'],1):.1f} min, cansa")
        elif marca_ctx: indic.append(f"marca medida sobre el episodio completo: {marca_ctx['marcas']} en {marca_ctx['minutos']:.1f} min = {r['marca_min']:.2f}/min (dentro de {LIMITES['marca_max_por_min']}/min)")
        rep = repeticiones(edl)
        if rep:
            ej = '; '.join(f"plano {i} repite el {j} (t={t:.0f}s, {m})" for j, i, t, m in rep[:5])
            fallos.append(f"{len(rep)} planos repiten material de hace menos de {VENTANA_REPETICION} planos: {ej}. "
                          f"Nunca el mismo clip o imagen dos veces seguidas: cambia de plano o de encuadre")
        fallos += auditoria(edl)
    else:
        # REVISIÓN PARCIAL: solo lo que cae dentro del tramo. El reparto de pantalla y la auditoría de recursos son del episodio
        # entero y NO se evalúan aquí (quedan declarados como no evaluados): un tramo limpio no dice nada del resto.
        Ev = json.load(open(edl)) if isinstance(edl, str) else edl
        win = [s_ for s_ in _ventana(Ev, desde, hasta)]
        ts = {round(s_['t'], 2) for s_ in win}
        rep = [x for x in repeticiones(edl) if round(x[2], 2) in ts]
        if rep:
            ej = '; '.join(f"plano {i} repite el {j} (t={t:.0f}s, {m})" for j, i, t, m in rep[:5])
            fallos.append(f"{len(rep)} planos del tramo repiten material reciente: {ej}")
    # Ejecución 07: tarjetas legibles y rótulos con evidencia (se pueden acotar a un tramo con desde/hasta)
    try:
        th = theme or (json.load(open(os.path.join(job_dir, 'job.json'))).get('theme', 'antiguo') if os.path.exists(os.path.join(job_dir, 'job.json')) else 'antiguo')
        filas, f_t, av_t = tarjetas(edl, th, desde, hasta); fallos += f_t
        fl, f_l, av_l = lecturas(edl, desde, hasta); fallos += f_l; av_t = av_t + av_l; REVISION_DETALLE['lecturas'] = fl
        resumen, f_r = rotulos(job_dir, edl, desde, hasta); fallos += f_r
        REVISION_DETALLE.update(tarjetas=filas, rotulos=resumen, avisos=av_t)
    except Exception as ex:
        fallos.append(f"no se pudo ejecutar la comprobación de tarjetas/rótulos: {ex}")
    # EJ22: encuadre medido sobre la salida real del motor (fabrica/encuadre.py): ninguna capa visible sale por el borde derecho o inferior.
    try:
        import encuadre as ENC
        E_enc = json.load(open(edl)) if isinstance(edl, str) else edl
        if parcial: E_enc = list(_ventana(E_enc, desde, hasta))
        f_enc, ne_enc = ENC.revisa_edl(E_enc); fallos += f_enc
        REVISION_DETALLE['encuadre'] = dict(defectos=len(f_enc), no_evaluables=ne_enc)
    except Exception as ex:
        fallos.append(f"no se pudo ejecutar la comprobación de encuadre: {type(ex).__name__}: {ex}")
    REVISION_DETALLE['alcance'] = dict(tipo='parcial' if parcial else 'global', desde=desde, hasta=hasta,
        no_evaluado=(['reparto de pantalla', 'auditoría de recursos', 'planos fuera del tramo'] if parcial else []))
    return r, fallos, acc


def _marca(job, on, datos=None):
    try:
        import puertas; puertas.marca(job, 'revision_ok', on, datos)
    except Exception as e: print('aviso puertas:', e)


def requisitos(job_dir, job, edl, root='.'):
    """Evidencia necesaria para poder revisar de forma global. Devuelve la lista de lo que FALTA, cada punto con el archivo exacto y para qué sirve."""
    E = json.load(open(edl)) if isinstance(edl, str) else edl; faltan = []
    out = os.path.join(job_dir, 'out')
    if not job.get('align'):
        faltan.append("job.json sin \"align\": true: no hay alineación por palabra, así que el motor no puede decidir qué rótulos se muestran ni retirar los que no se mencionan (la sincronía no es evaluable)")
    if not os.path.exists(os.path.join(out, 'sincronia.txt')):
        faltan.append(f"{out}/sincronia.txt: lo escribe engine.escribe_sincronia tras montar; sin él no se sabe qué rótulos retiró el motor")
    con_lt = [s for s in E if (s.get('spec') or {}).get('lt')]
    if con_lt and not os.path.exists(os.path.join(job_dir, 'rotulos_evidencia.json')):
        faltan.append(f"{job_dir}/rotulos_evidencia.json: {len(con_lt)} rótulos se van a mostrar y cada uno necesita su evidencia (recurso, rotulo, subtitulo, contexto, ficha, fecha)")
    vistos = set()
    for s in E:
        sp = s.get('spec') or {}
        for k in ('file', 'ai', 'anim'):
            v = sp.get(k)
            if isinstance(v, str) and '/' in v and v not in vistos:
                vistos.add(v)
                if not os.path.exists(os.path.join(root, v)): faltan.append(f"{v}: recurso local ({k}) que usa el plano {s.get('n')} y no existe")
    return faltan


def evalua_global(job, edl, perfil=None, theme=None, quiet=False):
    """Revisión GLOBAL completa sobre el montaje `edl` (ruta). Escribe out/revision_global.json y concede o retira .revision_ok.
    Devuelve (código, líneas_de_fallo): 0 aprobada, 1 falla, 2 no evaluable."""
    from datetime import datetime
    job = job.rstrip('/')
    r, fallos, acc = revisa(job, edl, perfil, None, None, theme)
    D = REVISION_DETALLE; no_eval = (D.get('rotulos') or {}).get('no_evaluable')
    h = huella_montaje(job, edl)
    base = dict(alcance='global', desde=None, hasta=None, huella=h['huella'], planos_revisados=h['planos'], recursos_con_archivo=h['recursos_con_archivo'],
                recursos_sin_archivo_local=h['recursos_sin_archivo_local'], evidencias=h['evidencias'], fecha=datetime.now().isoformat(timespec='seconds'),
                resultado='FALLA' if fallos else ('NO EVALUABLE' if no_eval else 'OK'), fallos=len(fallos), avisos_provisionales=len(D.get('avisos', [])),
                no_evaluable=no_eval, no_evaluado=[], indicadores=list(D.get('indicadores') or []))
    os.makedirs(os.path.join(job, 'out'), exist_ok=True)
    json.dump(base, open(os.path.join(job, 'out', 'revision_global.json'), 'w'), ensure_ascii=False, indent=1)
    if not quiet:
        print(f"REVISIÓN GLOBAL · perfil: {perfil or perfil_de(job)}")
        print('REPARTO DE PANTALLA')
        for k in ('archivo', 'ilustracion', 'movimiento', 'metraje', 'grafismo', 'tarjetas', 'citas'):
            if k in r: print(f'  {k:12} {r[k]*100:5.1f} %')
        print(f"  rótulos de marca: {acc['marca']}")
        if D.get('indicadores'):
            print('INDICADORES EDITORIALES (se miden y se registran; no bloquean en este perfil):')
            for x in D['indicadores']: print('  ~', x)
        if D.get('tarjetas') is not None:
            ts = D['tarjetas']; rs = D['rotulos']
            print(f"\nTARJETAS revisadas: {len(ts)} · insuficientes (mínimo probado): {sum(1 for x in ts if not x['ok'] and x.get('probado'))} · avisos provisionales: {sum(1 for x in ts if not x['ok'] and not x.get('probado'))}")
            for x in ts: print(f"  plano {x['n']} {x['tipo']:8} {x['etiqueta']:28} dura {x['d']:.2f} completa a {x['completa_a']:.2f} legible {x['legible']:.2f} (mín {x['minimo']:.1f}) {'OK' if x['ok'] else ('INSUFICIENTE' if x.get('probado') else 'AVISO provisional')}")
            for a_ in D.get('avisos', []): print('  ·', a_)
            print(f"RÓTULOS: mostrados {rs['mostrados']} (identidad verificada {rs['verificados']}, descripción sostenida por ficha {rs['descripciones_de_ficha']}) · retirados por el motor {rs['retirados_por_motor']}")
            if no_eval: print(f"RÓTULOS RETIRADOS: NO EVALUABLE — {no_eval}")
    if fallos:
        if not quiet:
            print('\nNO RENDERIZAR. Lo que falla:')
            for f in fallos: print('  ✗', f)
        _marca(job, False); return 1, fallos
    if no_eval:
        if not quiet: print('\nREVISIÓN GLOBAL: NO EVALUABLE. No se concede la aprobación (no se sabe qué rótulos retiró el motor). Regenera el montaje con el motor y repite.')
        _marca(job, False); return 2, [f'no evaluable: {no_eval}']
    _marca(job, True, base)
    if not quiet: print(f"\nREVISIÓN GLOBAL: OK, se puede renderizar. Aprobación ligada a {h['planos']} planos, huella {h['huella'][:12]}…")
    return 0, []


def puerta_global(job_dir, job, shots, out_dir):
    """Punto de conexión con engine.run (python3 fabrica/engine.py jobs/<id>, el que lanza fabrica.yml): se ejecuta cuando ya existen
    el montaje (shots), el registro de sincronía (out/sincronia.txt) y los recursos locales, y ANTES de buscar material, renderizar o exportar.
    Escribe out/edl.json, comprueba la evidencia necesaria y hace la revisión global. Si algo falta o falla, para el motor explicando qué."""
    os.makedirs(out_dir, exist_ok=True); edl = os.path.join(out_dir, 'edl.json')
    json.dump([dict(n=i, t=round(s['t'], 2), d=round(s['d'], 2), unit=s['unit'], heard=s.get('heard', ''), spec=s['spec']) for i, s in enumerate(shots)],
              open(edl, 'w'), ensure_ascii=False, indent=0)
    faltan = requisitos(job_dir, job, edl)
    if faltan:
        json.dump(dict(alcance='global', resultado='FALTA EVIDENCIA', faltan=faltan), open(os.path.join(out_dir, 'revision_global.json'), 'w'), ensure_ascii=False, indent=1)
        _marca(job_dir, False)
        raise SystemExit('REVISIÓN GLOBAL NO REALIZADA: falta evidencia necesaria:\n  - ' + '\n  - '.join(faltan) + '\nNo se renderiza ni se exporta.')
    th = job.get('theme', 'antiguo')
    code, fallos = evalua_global(job_dir, edl, job.get('perfil'), th)
    if code:
        raise SystemExit(f"REVISIÓN GLOBAL {'NO EVALUABLE' if code == 2 else 'FALLA'} ({len(fallos)} puntos; detalle en out/revision_global.json y en el registro). No se renderiza ni se exporta:\n  ✗ " + '\n  ✗ '.join(fallos[:25]) + (f'\n  … y {len(fallos) - 25} más' if len(fallos) > 25 else ''))


def main():
    from datetime import datetime
    args = [a for a in sys.argv[1:]]
    def flag(nombre, conv=float):
        if nombre in args:
            i = args.index(nombre); v = conv(args[i + 1]); del args[i:i + 2]; return v
        return None
    desde, hasta = flag('--desde'), flag('--hasta')   # acota la revisión a un tramo: el resultado es PARCIAL
    job, edl = args[0].rstrip('/'), args[1]
    perfil = args[2] if len(args) > 2 else None
    parcial = desde is not None or hasta is not None
    if not parcial: sys.exit(evalua_global(job, edl, perfil)[0])
    r, fallos, acc = revisa(job, edl, perfil, desde, hasta)
    etiqueta = f'PARCIAL (t={desde if desde is not None else 0:.1f}–{"fin" if hasta is None else f"{hasta:.1f}"} s)' if parcial else 'GLOBAL'
    print(f'REVISIÓN {etiqueta} · perfil: {perfil or perfil_de(job)}')
    if not parcial:
        print('REPARTO DE PANTALLA')
        for k in ('archivo', 'ilustracion', 'movimiento', 'metraje', 'grafismo', 'tarjetas', 'citas'):
            if k in r: print(f'  {k:12} {r[k]*100:5.1f} %')
        print(f"  rótulos de marca: {acc['marca']}")
    D = REVISION_DETALLE
    no_eval = None
    if D.get('tarjetas') is not None:
        ts = D['tarjetas']; rs = D['rotulos']; no_eval = rs.get('no_evaluable')
        print(f"\nTARJETAS revisadas: {len(ts)} · insuficientes (mínimo probado): {sum(1 for x in ts if not x['ok'] and x.get('probado'))} · avisos provisionales: {sum(1 for x in ts if not x['ok'] and not x.get('probado'))}")
        for x in ts: print(f"  plano {x['n']} {x['tipo']:8} {x['etiqueta']:28} dura {x['d']:.2f} completa a {x['completa_a']:.2f} legible {x['legible']:.2f} (mín {x['minimo']:.1f}) {'OK' if x['ok'] else ('INSUFICIENTE' if x.get('probado') else 'AVISO provisional')}")
        for a_ in D.get('avisos', []): print('  ·', a_)
        print(f"RÓTULOS: mostrados {rs['mostrados']} (identidad verificada {rs['verificados']}, descripción sostenida por ficha {rs['descripciones_de_ficha']}) · retirados por el motor {rs['retirados_por_motor']}")
        if no_eval: print(f"RÓTULOS RETIRADOS: NO EVALUABLE — {no_eval}")
    h = huella_montaje(job, edl, desde=desde, hasta=hasta)
    base = dict(alcance='parcial' if parcial else 'global', desde=desde, hasta=hasta, huella=h['huella'], planos_revisados=h['planos'],
                recursos_con_archivo=h['recursos_con_archivo'], recursos_sin_archivo_local=h['recursos_sin_archivo_local'], evidencias=h['evidencias'],
                fecha=datetime.now().isoformat(timespec='seconds'), resultado='FALLA' if fallos else ('NO EVALUABLE' if no_eval else 'OK'),
                fallos=len(fallos), avisos_provisionales=len(D.get('avisos', [])), no_evaluable=no_eval, no_evaluado=D.get('alcance', {}).get('no_evaluado', []))
    os.makedirs(os.path.join(job, 'out'), exist_ok=True)
    if parcial:
        # un resultado parcial se guarda aparte y JAMÁS toca la marca de aprobación global (ni la crea, ni la renueva, ni la quita)
        nom = f"revision_parcial_{'' if desde is None else int(desde)}_{'' if hasta is None else int(hasta)}.json"
        json.dump(base, open(os.path.join(job, 'out', nom), 'w'), ensure_ascii=False, indent=1)
        if fallos:
            print('\nRESULTADO PARCIAL: FALLA. Lo que falla en el tramo:')
            for f in fallos: print('  ✗', f)
            print('(La aprobación global no se ha tocado.)'); sys.exit(1)
        print(f"\nRESULTADO PARCIAL: OK para el tramo revisado ({h['planos']} planos). NO habilita el render ni sustituye a la revisión global."
              f"\nNo evaluado: {', '.join(base['no_evaluado'])}. Registro: out/{nom}. La aprobación global no se ha tocado.")
        return


if __name__ == '__main__':
    main()
