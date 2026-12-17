# -*- coding: utf-8 -*-
"""Recordatorio de suscripción (decisión 11-12-2026): lógica de COLOCACIÓN. El diseño visual lo define Joaquín aparte y se enchufa por ruta.

Qué hace
  · Decide, según la duración de cada documental y su plan de tiempo, DÓNDE entra el recordatorio:
      primera aparición  ventana 15-25 % del metraje (mín. 90 s, máx. 10 min) en el giro/cierre de bucle más cercano al centro de la ventana;
      cierre             a 20-30 s del final si dura > 6 min (versión corta);
      mitad              hacia el 50 % solo si dura > 30 min;
      separación mínima  4 min entre apariciones.
  · Inserta en el guion un bloque de voz propio (unidad N con "recordatorio": "larga"|"corta") en un hueco natural y deja la IMAGEN SIN CORTAR:
    el plano que estaba en pantalla continúa durante el recordatorio y el clip se superpone como capa (spec["recordatorio"] en ese plano).
  · Comprueba posición, solapes (rótulos, mapas, tarjetas, cambios de escena), separación y presencia de la locución: pre-vuelo, ensayo y revisión.

Configuración (job.json), todo opcional:
  "recordatorio_suscripcion": {"activar": true, "primera": true, "mitad": "auto", "cierre": true,
      "version_primera": "larga", "version_mitad": "larga", "version_cierre": "corta",
      "tiempos": {"primera": 270, "mitad": 1050, "cierre": 600},          # segundos del documental: se usa la frontera válida más cercana
      "clip_larga": "ruta.mov", "clip_corta": "ruta.mov", "croma": "00FF00",   # diseño final; sin él, marcador provisional
      "audio_larga": "ruta.mp3", "audio_corta": "ruta.mp3", "texto_larga": "...", "texto_corta": "...",   # texto distinto del estándar si el audio ya generado lo dice
      "permitir_marcador": false}
  Un job sin esa clave no cambia. `true` activa con los valores por defecto.
Marcas del guion (en cualquier unidad): "giro": true / "cierre_bucle": true (frontera preferida DESPUÉS de esa unidad), "recordatorio": "no"
(prohibido justo después), "clave": true (frase clave: nunca justo después), "tension": true (dos unidades tensas seguidas no se separan)."""
import json, os, re, subprocess, sys

TEXTOS = {'larga': 'Si le está gustando, suscríbase y active la campanita: somos un canal pequeño y nos ayuda mucho.',
          'corta': 'Si le ha gustado, suscríbase: nos ayuda mucho.'}
NOMINAL = {'larga': 6.0, 'corta': 4.0}            # duración esperada de la locución si todavía no existe el audio
CLIP_DEF = {'larga': 'assets/recordatorio/larga.mov', 'corta': 'assets/recordatorio/corta.mov'}
AUDIO_DEF = {'larga': 'assets/recordatorio/larga.mp3', 'corta': 'assets/recordatorio/corta.mp3'}
PROVISIONAL = 'assets/recordatorio/marcador_provisional.mov'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TIPOS_VETADOS_BAJO_CAPA = ('lt', 'gloss', 'kw', 'card')   # el plano que queda debajo no puede llevar rótulo, glosario, palabra clave ni tarjeta (mapas, datos, título)
CPS = 14.5                                                # caracteres/s para estimar una voz que aún no existe (igual que el motor)


def conf(job):
    c = job.get('recordatorio_suscripcion')
    if c is True: c = {}
    if not isinstance(c, dict) or c.get('activar') is False: return None
    d = dict(primera=True, mitad='auto', cierre=True, version_primera='larga', version_mitad='larga', version_cierre='corta', tiempos={},
             min_separacion=240.0, max_plano=16.0, gap=0.6, croma=None, permitir_marcador=False)
    d.update(c); return d


def _p(r): return r if os.path.isabs(r) else os.path.join(ROOT, r)


def _dur_archivo(p, _c={}):
    if p not in _c:
        try: _c[p] = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout.strip())
        except Exception: _c[p] = None
    return _c[p]


def _existe(r, job_dir=None):
    for b in ([job_dir] if job_dir else []) + [None]:
        q = os.path.join(b, r) if b and not os.path.isabs(r) else _p(r)
        if os.path.exists(q): return q
    return None


def audio_de(c, job, job_dir, v):
    """Audio ya generado de la versión v: job.json > jobs/<id>/voces/recordatorio_<v>.mp3 (la voz del narrador de ESE documental) > assets/recordatorio/<v>.mp3."""
    for r in (c.get(f'audio_{v}'), f'{job_dir}/voces/recordatorio_{v}.mp3' if job_dir else None, AUDIO_DEF[v]):
        if r and _existe(r): return r
    return None


def clip_de(c, v, job_dir=None):
    """(ruta, provisional?). El diseño final se enchufa dejando el archivo en la ruta (job.json o assets/recordatorio/) sin tocar código."""
    for r in (c.get(f'clip_{v}'), CLIP_DEF[v]):
        if r and _existe(r, job_dir): return r, False
    return PROVISIONAL, True


def dur_voz(c, job, job_dir, v):
    a = audio_de(c, job, job_dir, v)
    d = _dur_archivo(_p(a)) if a else None
    return (d / job.get('tempo', 0.96)) if d else NOMINAL[v]


# ------------------------------------------------------------------ línea de tiempo estimada (las mismas reglas que engine.build_audio)
def _dur_unidad(u, job, job_dir):
    if u.get('clip') and len(u['clip']) == 2:   # unidad que usa solo un tramo del MP3 (párrafos partidos con cortes.py)
        return float(u['clip'][1]) / u.get('tempo', job.get('tempo', 0.96))
    url = u.get('url') or ''
    if url and not url.startswith('http'):
        q = _existe(url, job_dir) or _existe(url)
        d = _dur_archivo(q) if q else None
        if d: return d if u['k'] == 'R' else d / u.get('tempo', job.get('tempo', 0.96))
    return max(2.0, len(re.sub(r'\[[^\]]*\]', '', u.get('text', ''))) / CPS)


def linea(job, U, job_dir=None):
    A = job.get('audio', {}); gn, gq = A.get('gap_n', 1.6), A.get('gap_q', 1.1); t = 0.0; L = []
    for i, u in enumerate(U):
        k = u['k']; t0 = t
        if k in ('N', 'P', 'R'):
            d = _dur_unidad(u, job, job_dir) + float(u.get('lead', 0)); nxt = U[i + 1]['k'] if i + 1 < len(U) else None
            gap = u.get('gap', gn if k == 'N' else gq)
            if nxt in ('R', 'P'): gap = 0.9
            t += d + gap
        elif k == 'M': t += u['secs']
        elif k == 'T':
            secs = u.get('secs', 4.5)
            if u.get('url') or u.get('text'): secs = max(secs, u.get('voice_at', 0.7) + _dur_unidad(u, job, job_dir) + 1.0)
            t += secs
        elif k == 'S': t += 1.2
        L.append(dict(i=i, k=k, t=t0, fin=t))
    return L, t + 3.0


# ------------------------------------------------------------------ fronteras válidas
def _ultimo_plano(u):
    sh = u.get('shots') or []
    return sh[-1] if sh else None


def _frontera(U, b):
    """None si insertar ANTES de U[b] no es válido; si lo es, 1 (giro/cierre de bucle) o 2 (frontera ordinaria entre locuciones)."""
    if b <= 0 or b >= len(U): return None
    ant, sig = U[b - 1], U[b]
    if ant['k'] not in ('N', 'M', 'T') or sig['k'] not in ('N', 'M', 'T', 'B'): return None
    if ant.get('recordatorio') or sig.get('recordatorio'): return None
    if ant.get('recordatorio') == 'no' or ant.get('clave') or (ant.get('tension') and sig.get('tension')): return None
    j = b
    while j < len(U) and U[j]['k'] in ('B', 'S'): j += 1                    # el contenido que sigue a una cama/efecto no puede ser un clip hablado ni testimonio
    if j < len(U) and U[j]['k'] in ('R', 'P'): return None
    ul = _ultimo_plano(ant)
    if ul is None or any(ul.get(x) for x in TIPOS_VETADOS_BAJO_CAPA): return None   # rótulo de nombre, mapa, tarjeta de datos o título debajo
    return 1 if (ant.get('giro') or ant.get('cierre_bucle') or sig['k'] in ('M', 'T', 'B')) else 2


def _plano_largo(U, L, b, d_ins, c):
    """Estimación del plano que se alarga: duración estimada del último plano de la unidad anterior + el recordatorio."""
    ant = U[b - 1]; n = max(1, len(ant.get('shots') or [])); return (L[b - 1]['fin'] - L[b - 1]['t']) / n + d_ins <= c['max_plano']


def planifica(job, U, job_dir=None):
    """Devuelve (apariciones, avisos). Cada aparición: dict(id, pos, version, t, d, ventana, nivel, manual). `t` = segundo del documental ya con los recordatorios."""
    c = conf(job)
    if not c: return [], []
    L, D0 = linea(job, U, job_dir); av = []
    veces = [('primera', c['primera'] is not False), ('mitad', c['mitad'] is not False), ('cierre', c['cierre'] is not False)]
    dur = {k: dur_voz(c, job, job_dir, c[f'version_{k}']) + c['gap'] for k, _ in veces}
    Dt = D0 + sum(dur[k] for k, on in veces if on)                         # duración total aproximada con todos los recordatorios
    quieren = {'primera': c['primera'] is not False and Dt > 150,
               'mitad': c['mitad'] is not False and (Dt > 1800 or c['mitad'] is True or 'mitad' in c['tiempos']),
               'cierre': c['cierre'] is not False and Dt > 360}
    if c['primera'] is not False and not quieren['primera']: av.append(f'documental de {Dt/60:.1f} min: demasiado corto para el recordatorio de la primera ventana')
    elegidas = []                                                          # dicts con pos, t (final), d

    def desfase(b): return sum(x['d'] for x in elegidas if x['pos'] <= b)
    def tf(b): return L[b]['t'] + desfase(b)
    def libre(b, d):
        t0 = tf(b)
        return all(t0 - (x['t'] + x['d']) >= c['min_separacion'] or (x['t'] - (t0 + d)) >= c['min_separacion'] for x in elegidas)
    def elegir(idv, lo, hi, objetivo, ampliar=None):
        d = dur[idv]; man = c['tiempos'].get(idv)
        cand = [(b, _frontera(U, b)) for b in range(1, len(U))]; cand = [(b, n) for b, n in cand if n and libre(b, d)]
        pen = lambda b: 0 if _plano_largo(U, L, b, d, c) else 60      # el plano que se alarga no debería pasar de max_plano: se prefiere el que cabe
        if man is not None:
            if not cand: return None
            b, n = min(cand, key=lambda x: abs(tf(x[0]) - man) - (15 if x[1] == 1 else 0) + pen(x[0])); return dict(id=idv, pos=b, t=tf(b), d=d, nivel=n, ventana=None, manual=man)
        for amp, (a, z) in enumerate([(lo, hi)] + ([ampliar] if ampliar else [])):
            en = [(b, n) for b, n in cand if a <= tf(b) <= z]
            for nivel in (1, 2):
                q = [x for x in en if x[1] == nivel]
                if q:
                    b, n = min(q, key=lambda x: abs(tf(x[0]) - objetivo) + pen(x[0])); return dict(id=idv, pos=b, t=tf(b), d=d, nivel=n, ventana=[round(lo, 1), round(hi, 1)], ampliada=bool(amp))
        return None

    if quieren['primera']:
        lo, hi = max(.15 * Dt, 90.0), min(.25 * Dt, 600.0)
        if hi < lo:
            if lo <= 600: hi = lo + 30
            else: hi = 600.0; lo = 540.0
        x = elegir('primera', lo, hi, (lo + hi) / 2, None)
        if x: elegidas.append(dict(x, version=c['version_primera']))
        else: av.append(f'primera aparición: no hay frontera válida en la ventana {lo:.0f}-{hi:.0f} s (marca "giro": true en una unidad o usa "tiempos")')
    if quieren['mitad']:
        x = elegir('mitad', .45 * Dt, .55 * Dt, .5 * Dt, (.38 * Dt, .62 * Dt))
        if x: elegidas.append(dict(x, version=c['version_mitad']))
        else: av.append('aparición de la mitad: sin frontera válida con 4 min de separación; se omite')
    if quieren['cierre']:
        x = elegir('cierre', Dt - 30, Dt - 20, Dt - 25, (Dt - 45, Dt - 12))
        if x: elegidas.append(dict(x, version=c['version_cierre']))
        else: av.append('cierre: sin frontera válida a 20-30 s del final (marca "giro": true cerca del final o usa "tiempos")')
    elegidas.sort(key=lambda x: x['pos'])
    for x in elegidas: x['t'] = round(L[x['pos']]['t'] + sum(y['d'] for y in elegidas if y['pos'] < x['pos']), 2)
    return elegidas, av


def reindexa(job, ap):
    """Desplaza los índices de unidad del job (capítulos, inserciones) por los bloques insertados antes. Una sola vez, desde engine.run (insertar NO muta el job)."""
    mp = lambda k: k + sum(1 for y in ap if y['pos'] <= k)
    for ch in job.get('chapters') or []:
        if isinstance(ch.get('unit'), int): ch['unit'] = mp(ch['unit'])
    for ins in job.get('inserts') or []:
        if isinstance(ins.get('after_unit'), int): ins['after_unit'] = mp(ins['after_unit'])


def insertar(job, U, job_dir=None):
    """Devuelve (U2, apariciones, avisos). U2 lleva los bloques de voz del recordatorio en su sitio. Si no está activado, devuelve U igual."""
    U = [u for u in U if not u.get('recordatorio')]
    c = conf(job)
    if not c: return U, [], []
    ap, av = planifica(job, U, job_dir); U2 = list(U)
    for x in sorted(ap, key=lambda y: -y['pos']):
        a = audio_de(c, job, job_dir, x['version'])
        u = dict(k='N', text=c.get(f'texto_{x["version"]}') or TEXTOS[x['version']], recordatorio=x['version'], rec_id=x['id'], gap=c['gap'])
        if a: u['url'] = a
        U2.insert(x['pos'], u)
    for x in ap: x['unidad'] = x['pos'] + sum(1 for y in ap if y['pos'] < x['pos'])
    return U2, ap, av


# ------------------------------------------------------------------ capa en el montaje (engine.build_edl_sync)
def capas(job, U, A, shots, job_dir=None):
    """Tras montar los planos: pega a cada recordatorio su capa en el plano que continúa por debajo y mide lo que revisa el pre-vuelo.
    Devuelve la lista de apariciones medidas (también en A['recordatorios'])."""
    c = conf(job); res = []
    if not c: A['recordatorios'] = res; return res
    for e in A['tl']:
        u = U[e['i']]
        if not u.get('recordatorio'): continue
        v = u['recordatorio']; t0, d = e['t'], e['d']; prob = []
        k = next((n for n, s in enumerate(shots) if s['t'] <= t0 + 0.01 < s['t'] + s['d']), None)
        clip, prov = clip_de(c, v, job_dir)
        r = dict(id=u.get('rec_id'), version=v, unidad=e['i'], t=round(t0, 2), d=round(d, 2), plano=k, clip=clip, provisional=prov,
                 locucion=bool(u.get('url') and (_existe(u['url'], job_dir) or u['url'].startswith('http'))), problemas=prob)
        if k is None: prob.append('no hay plano de imagen bajo el recordatorio')
        else:
            s = shots[k]; fin = s['t'] + s['d']; cd = _dur_archivo(_p(clip)) or d
            capa_d = min(cd, d + 0.3)
            if t0 + d > fin + 0.05: prob.append(f'hay un cambio de escena dentro del recordatorio (el plano {k} acaba a {fin:.1f} s y la locución a {t0 + d:.1f} s)')
            if s['d'] > c['max_plano']: prob.append(f'el plano {k} queda de {s["d"]:.1f} s (> {c["max_plano"]:.0f} s)')
            sp = s['spec']
            for x in TIPOS_VETADOS_BAJO_CAPA:
                if sp.get(x): prob.append(f'el plano {k} lleva «{x}» (rótulo, glosario, palabra clave o tarjeta/mapa/dato) bajo el recordatorio')
            for o in shots:                                                  # rótulos que arrancan dentro de la capa
                if o is not s and t0 <= o['t'] < t0 + d and any(o['spec'].get(x) for x in TIPOS_VETADOS_BAJO_CAPA): prob.append(f'el plano {o["t"]:.1f} s trae rótulo/tarjeta dentro del recordatorio')
            s['spec'] = dict(sp, recordatorio=dict(at=round(max(0.0, t0 - s['t']), 3), d=round(min(capa_d, fin - t0), 3), clip=clip, croma=c['croma'], version=v,
                                                    sha=_sha(_p(clip))))
        res.append(r)
    A['recordatorios'] = res; return res


def _sha(p):
    import hashlib
    try: return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:20]
    except OSError: return 'sin_archivo'


def filtro(rec, k, W, H, FPS, ultimo):
    """Fragmento de filter_complex para superponer la capa sobre `ultimo` (etiqueta). El clip entra en rec['at'] s y se corta en rec['d'] s.
    Devuelve (cadena, nueva_etiqueta, argumentos_de_entrada)."""
    ent = ['-itsoffset', f'{rec["at"]:.3f}', '-i', _p(rec['clip'])]
    key = f'colorkey=0x{rec["croma"]}:0.18:0.08,' if rec.get('croma') else ''
    ch = (f';[{k}:v]scale={W}:{H}:force_original_aspect_ratio=decrease,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2:color=black@0,fps={FPS},{key}format=rgba,'
          f'trim=end={rec["at"] + rec["d"]:.3f}[o{k}];[{ultimo}][o{k}]overlay=0:0:eof_action=pass:format=auto[b{k}]')
    return ch, f'b{k}', ent


# ------------------------------------------------------------------ comprobaciones
def comprueba(c, aps, D, estricto=False):
    """aps: apariciones medidas (t, d, id, problemas, locucion, provisional, manual). D: duración del documental en s. Devuelve (bloqueos, avisos)."""
    b, a = [], []
    if not c: return b, a
    aps = sorted(aps, key=lambda x: x['t'])
    esperadas = {'primera': c['primera'] is not False and D > 150, 'cierre': c['cierre'] is not False and D > 360, 'mitad': c['mitad'] is not False and (D > 1800 or c['mitad'] is True)}
    ids = {x['id'] for x in aps}
    for k, ok in esperadas.items():
        if ok and k not in ids and k not in c['tiempos']: a.append(f'falta la aparición «{k}» (documental de {D/60:.1f} min)') if k != 'primera' else b.append('falta la primera aparición')
    for x in aps:
        t = x['t']; r = f'recordatorio «{x["id"]}» en {t:.0f} s'
        if x['id'] == 'primera' and 'primera' not in c['tiempos']:
            lo, hi = max(.15 * D, 90.0), min(.25 * D, 600.0)
            if hi < lo: hi = lo + 30
            if not (lo - 5 <= t <= hi + 5): b.append(f'{r}: fuera de la ventana de la primera aparición ({lo:.0f}-{hi:.0f} s)')
        if x['id'] == 'cierre' and 'cierre' not in c['tiempos']:
            falta = D - t
            if not (12 <= falta <= 45): b.append(f'{r}: queda a {falta:.0f} s del final (debe ser 20-30 s)')
            elif not (20 <= falta <= 30): a.append(f'{r}: queda a {falta:.0f} s del final (ideal 20-30 s)')
        if x['id'] == 'mitad' and 'mitad' not in c['tiempos'] and not (.35 * D <= t <= .65 * D): b.append(f'{r}: no cae hacia la mitad')
        for p in x.get('problemas', []): b.append(f'{r}: {p}')
        if not x.get('locucion'):
            (b if estricto else a).append(f'{r}: sin locución (falta el audio ya generado; ver docs/PRODUCCION.md, recordatorio de suscripción)')
        if x.get('provisional') and not c.get('permitir_marcador'):
            (b if estricto else a).append(f'{r}: usa el marcador provisional; enchufa el diseño final (assets/recordatorio/ o job.json) o declara "permitir_marcador"')
    for p, q in zip(aps, aps[1:]):
        sep = q['t'] - (p['t'] + p['d'])
        if sep < c['min_separacion'] - 0.5: b.append(f'recordatorios «{p["id"]}» y «{q["id"]}» separados {sep:.0f} s (mínimo {c["min_separacion"]:.0f} s)')
    return b, a


def estimado(job, U0, job_dir=None, estricto=False):
    """Pre-vuelo sin audio: planifica y comprueba. Devuelve (apariciones, bloqueos, avisos, D)."""
    c = conf(job)
    if not c: return [], [], [], 0
    U2, ap, av = insertar(job, U0, job_dir); L, D = linea(job, U2, job_dir)
    med = []
    for x in ap:
        u = U2[x['unidad']]; sig = L[x['unidad']]; sh_prev = _ultimo_plano(U2[x['unidad'] - 1]) or {}
        med.append(dict(id=x['id'], t=sig['t'], d=sig['fin'] - sig['t'] - c['gap'], locucion=bool(u.get('url')), provisional=clip_de(c, x['version'], job_dir)[1],
                        problemas=[f'el plano que queda debajo lleva «{k}»' for k in TIPOS_VETADOS_BAJO_CAPA if sh_prev.get(k)]))
    b, a = comprueba(c, med, D, estricto); return med, b, a + av, D


def escribe(out_dir, A, job, D):
    c = conf(job)
    if not c: return
    b, a = comprueba(c, A.get('recordatorios', []), D, estricto=job.get('stage') != 'cast')
    json.dump(dict(duracion=round(D, 1), apariciones=A.get('recordatorios', []), bloqueos=b, avisos=a), open(os.path.join(out_dir, 'recordatorio.json'), 'w'), ensure_ascii=False, indent=1)
    return b, a


def revision(job_dir):
    """Para revision.evalua_global: lee out/recordatorio.json (lo escribe el motor con los tiempos reales del montaje) y devuelve los fallos."""
    jp = os.path.join(job_dir, 'job.json')
    if not os.path.exists(jp): return []
    job = json.load(open(jp)); c = conf(job)
    if not c: return []
    p = os.path.join(job_dir, 'out', 'recordatorio.json')
    if not os.path.exists(p): return ['recordatorio de suscripción activado pero falta out/recordatorio.json (lo escribe el motor al montar)']
    R = json.load(open(p)); b, _ = comprueba(c, R.get('apariciones', []), R.get('duracion', 0), estricto=job.get('stage') != 'cast')
    return [f'recordatorio de suscripción: {x}' for x in b]


def marcador_provisional(destino=None):
    """Genera el marcador provisional (NO es el diseño): banda translúcida con la leyenda «RECORDATORIO · MARCADOR PROVISIONAL», 6 s con alfa."""
    d = destino or _p(PROVISIONAL); os.makedirs(os.path.dirname(d), exist_ok=True)
    f = os.path.join(ROOT, 'fabrica/fonts/cinzel600.ttf')
    vf = (f"drawbox=x=iw*0.30:y=ih*0.80:w=iw*0.40:h=ih*0.08:color=black@0.6:t=fill:replace=1,"
          f"drawtext=fontfile={f}:text='RECORDATORIO · MARCADOR PROVISIONAL':fontcolor=white:fontsize=34:x=(w-text_w)/2:y=h*0.80+(h*0.08-text_h)/2,format=argb")
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'lavfi', '-i', 'color=c=black@0.0:s=1920x1080:r=25:d=6,format=argb', '-vf', vf, '-c:v', 'qtrle', '-pix_fmt', 'argb', d], check=True)
    return d


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'textos':
        for k, v in TEXTOS.items(): print(f'{k}: {v}')
    elif len(sys.argv) > 1 and sys.argv[1] == 'marcador': print(marcador_provisional())
