#!/usr/bin/env python3
"""Batería de regresión única de la fábrica (EJ16). Sin red, sin créditos, sin render de imagen. Desde la raíz del repo:

    python3 tests/regresion.py [--informe tests/regresion/INFORME.txt]

Cada comprobación imprime PASA / FALLA con su gravedad. Sale con 1 si falla alguna BLOQUEANTE (impide usar la fábrica en un documental
real) y con 0 si solo fallan las de aviso. Las protecciones se prueban en las DOS direcciones: lo correcto pasa y lo defectuoso se detecta."""
import hashlib, json, os, shutil, subprocess, sys, tempfile, py_compile, glob, time

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(R); sys.path.insert(0, f'{R}/fabrica')
PY = sys.executable
FX = 'tests/regresion/fixtures'
RES = []   # (id, gravedad, titulo, ok, detalle)


def run(*a, **k): return subprocess.run([PY, *a], capture_output=True, text=True, **k)


def check(cid, grav, titulo):
    def deco(fn):
        t0 = time.time()
        try: ok, det = fn()
        except SystemExit as e: ok, det = False, f'SystemExit {e}'
        except Exception as e: ok, det = False, f'{type(e).__name__}: {e}'
        RES.append((cid, grav, titulo, bool(ok), f'{det} ({time.time()-t0:.1f}s)')); return fn
    return deco


class Guarda:
    """Guarda y restaura archivos que una comprobación puede reescribir (marcas .revision_ok y revision_global.json de un job)."""
    def __init__(s, *rutas): s.r = rutas; s.d = {}
    def __enter__(s):
        for p in s.r: s.d[p] = open(p, 'rb').read() if os.path.exists(p) else None
        return s
    def __exit__(s, *a):
        for p, b in s.d.items():
            if b is None:
                if os.path.exists(p): os.remove(p)
            else: open(p, 'wb').write(b)


JOB = 'jobs/ej15c'; EDL = f'{FX}/ej15c_edl.json'
MARCAS = [f'{JOB}/out/{n}' for n in ('.revision_ok', 'revision_global.json', '.recursos_ok', '.casting_ok', '.render_hecho')]


@check('R01', 'BLOQUEANTE', 'Todos los módulos compilan')
def _():
    mal = []
    for f in glob.glob('fabrica/*.py') + glob.glob('tests/*.py'):
        try: py_compile.compile(f, doraise=True, cfile=tempfile.mktemp(suffix='.pyc'))
        except Exception as e: mal.append(f'{f}: {str(e)[:80]}')
    return not mal, 'ok' if not mal else '; '.join(mal)


@check('R02', 'BLOQUEANTE', 'Pre-vuelo de tarjetas: los jobs de referencia solo piden tarjetas que existen')
def _():
    o = [run('fabrica/prevuelo.py', 'tarjetas', f'jobs/{j}') for j in ('ej15b', 'ej15c')]
    return all(p.returncode == 0 for p in o), ' | '.join(p.stdout.strip().splitlines()[-1] for p in o)


@check('R03', 'BLOQUEANTE', 'Pre-vuelo de tarjetas: con un motor sin `kw` falla pronto indicando tarjeta y plano')
def _():
    T = tempfile.mkdtemp(); shutil.copytree('fabrica', f'{T}/motor_viejo', ignore=shutil.ignore_patterns('__pycache__', 'weave_batch', 'weave_hook'))
    shutil.copy('tests/ej15/cards_sin_kw.py', f'{T}/motor_viejo/cards.py')
    p = run(f'{T}/motor_viejo/prevuelo.py', 'tarjetas', 'jobs/ej15b'); shutil.rmtree(T, True)
    return p.returncode == 1 and 'kw' in p.stdout and ('unidad' in p.stdout or 'toma' in p.stdout), p.stdout.strip().splitlines()[1][:150] if p.stdout.strip() else p.stderr[-150:]


@check('R04', 'BLOQUEANTE', 'Pre-vuelo de audio: la locución de ej15c cae en los mismos puntos que la referencia')
def _():
    p = run('fabrica/prevuelo.py', 'audio', JOB); return p.returncode == 0, p.stdout.strip().splitlines()[-1]


@check('R05', 'BLOQUEANTE', 'Pre-vuelo de audio: reproduce el silencio mal colocado de Fuld y da el primer punto de desfase')
def _():
    T = tempfile.mkdtemp(); os.makedirs(f'{T}/v1')
    j = json.load(open('tests/ej15/job_ej15b_v1_silencio_mal_colocado.json')); j['locucion_fija'] = {'ref': 'jobs/ej15b/ref_crisis2008_job.json', 'tol': 0.15}
    json.dump(j, open(f'{T}/v1/job.json', 'w')); p = run('fabrica/prevuelo.py', 'audio', f'{T}/v1'); shutil.rmtree(T, True)
    return p.returncode == 1 and ('primer' in p.stdout.lower() or 'unidad' in p.stdout.lower()), p.stdout.strip().splitlines()[-2][:160] if p.stdout.strip() else p.stderr[-150:]


@check('R06', 'BLOQUEANTE', 'Tarjetas: kw/timeline (incluido layout plano) siguen dibujando lo mismo (miniaturas de referencia)')
def _():
    import cards, numpy as np
    from PIL import Image
    G = json.load(open(f'{FX}/cards_golden.json')); peor = (0, '')
    for k, (s, t, D) in G['casos'].items():
        a = np.asarray(cards.KIND[s['type']](s, t, D).convert('L').resize((96, 54), Image.BILINEAR), dtype=float)
        d = abs(a - np.array(G['miniaturas'][k], dtype=float)).mean(); peor = max(peor, (d, k))
    return peor[0] < 3.0, f'diferencia media máxima {peor[0]:.2f}/255 en {peor[1]} (umbral 3)'


@check('R07', 'BLOQUEANTE', 'kw sin opciones nuevas es idéntico a kw con las opciones explícitas por defecto (retrocompatibilidad)')
def _():
    import cards, numpy as np
    base = {'type': 'kw', 'word': 'A SALVO', 'sub': 'lo que decía España'}; exp = dict(base, w_in=0.0, h_in=0.0)
    return all((np.array(cards.KIND['kw'](base, t, 7).convert('RGB')) == np.array(cards.KIND['kw'](exp, t, 7).convert('RGB'))).all() for t in (0.3, 1.2, 3.0, 6.0)), '4 instantes idénticos'


@check('R08', 'BLOQUEANTE', 'Revisión global (perfil editorial por defecto): el montaje de referencia ej15c se aprueba')
def _():
    with Guarda(*MARCAS):
        p = run('fabrica/revision.py', JOB, EDL)
    return p.returncode == 0 and 'perfil: editorial' in p.stdout, p.stdout.strip().splitlines()[-1][:150]


@check('R09', 'BLOQUEANTE', 'Revisión global: un montaje casi todo texto y sin movimiento (el «tostón» del 1-12) NO se renderiza (bloquea el suelo de movimiento)')
def _():
    E = json.load(open(EDL))
    for s in E:
        s['spec'] = {'card': {'type': 'quote', 'text': 'x'}}
    T = tempfile.mkdtemp(); p_ = f'{T}/edl.json'; json.dump(E, open(p_, 'w')); shutil.copy(f'{FX}/sincronia.txt', T)
    with Guarda(*MARCAS):
        p = run('fabrica/revision.py', JOB, p_)
    shutil.rmtree(T, True); return p.returncode == 1 and 'anti-tostón' in p.stdout, [l for l in p.stdout.splitlines() if 'tostón' in l][:1] or p.stdout[-120:]


@check('R10', 'BLOQUEANTE', 'Revisión global: el perfil estricto sigue bloqueando por cuotas (el editorial solo las mide)')
def _():
    with Guarda(*MARCAS):
        p = run('fabrica/revision.py', JOB, EDL, 'estricto')
    return p.returncode == 1 and 'texto sobre fondo' in p.stdout and 'NO EVALUABLE' not in p.stdout, 'estricto bloquea por cuotas' if p.returncode == 1 else 'estricto NO bloqueó'


@check('R11', 'BLOQUEANTE', 'Revisión global: una repetición consecutiva de material bloquea')
def _():
    E = json.load(open(EDL)); k = next(i for i in range(1, len(E)) if (E[i]['spec'].get('card') is None and E[i - 1]['spec'].get('card') is None))
    E[k]['spec'] = json.loads(json.dumps(E[k - 1]['spec']))
    T = tempfile.mkdtemp(); p_ = f'{T}/edl.json'; json.dump(E, open(p_, 'w')); shutil.copy(f'{FX}/sincronia.txt', T)
    with Guarda(*MARCAS): p = run('fabrica/revision.py', JOB, p_)
    shutil.rmtree(T, True); return p.returncode == 1 and 'repiten material' in p.stdout, 'repetición detectada' if 'repiten material' in p.stdout else 'no bloqueó por repetición: ' + p.stdout[-150:]


@check('R12', 'BLOQUEANTE', 'Puertas de orden: sin recursos no hay casting; sin revisión no hay render; un segundo render exige motivo')
def _():
    import puertas as PU
    T = tempfile.mkdtemp(); d = f'{T}/j'; os.makedirs(f'{d}/out'); r = []
    json.dump({'jobs': {'j': {'tipo': 'historico', 'motivo': 'prueba del orden'}}}, open(f'{T}/_historicos.json', 'w'))   # EJ22: sin fase0.json solo pasa si está declarado
    def falla(fase, job=None):
        try: PU.exige(d, job or {}, fase); return False
        except SystemExit: return True
    r.append(falla('casting'));
    PU.marca(d, 'recursos_ok'); r.append(not falla('casting'))
    r.append(falla('render'))
    PU.marca(d, 'casting_ok'); PU.marca(d, 'revision_ok'); r.append(not falla('render'))
    PU.marca(d, 'render_hecho'); r.append(falla('render')); r.append(not falla('render', {'permitir_rerender': 'motivo'}))
    shutil.rmtree(T, True); return all(r), f'{sum(r)}/6 casos'


@check('R13', 'BLOQUEANTE', 'Aprobaciones ligadas al contenido: tocar el montaje invalida la aprobación de revisión')
def _():
    import puertas as PU, revision as REV
    T = tempfile.mkdtemp(); h = REV.huella_montaje(JOB, EDL)['huella']
    E = json.load(open(EDL)); E[3]['d'] = E[3]['d'] + 0.5; p_ = f'{T}/edl2.json'; json.dump(E, open(p_, 'w'))
    with Guarda(*MARCAS):
        PU.marca(JOB, 'revision_ok', True, {'alcance': 'global', 'huella': h})
        ok1 = PU.revision_vigente(JOB, EDL)[0]; ok2 = PU.revision_vigente(JOB, p_)[0]
        PU.marca(JOB, 'revision_ok', True, {'alcance': 'parcial', 'huella': h}); ok3 = PU.revision_vigente(JOB, EDL)[0]
    shutil.rmtree(T, True); return ok1 and not ok2 and not ok3, f'mismo montaje={ok1}, montaje cambiado={ok2}, aprobación parcial={ok3}'


@check('R14', 'BLOQUEANTE', 'Entrega: manifiesto + SHA-256 válidos entregan; falta de manifiesto, ejecución ajena o archivo alterado se rechazan')
def _():
    import verifica_entrega as VE
    T = tempfile.mkdtemp(); mp4 = f'{T}/x.mp4'
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'lavfi', '-i', 'testsrc=size=160x90:rate=10:duration=1', '-pix_fmt', 'yuv420p', mp4], check=True)
    sin = VE.verifica(T, 'x', 'r1')
    json.dump(dict(id='x', estado='OK', mp4='x.mp4', run='r1', bytes=os.path.getsize(mp4), sha256=VE.sha(mp4)), open(f'{T}/entrega.json', 'w'))
    ok = VE.verifica(T, 'x', 'r1'); ajena = VE.verifica(T, 'x', 'r2')
    open(mp4, 'ab').write(b'0'); alt = VE.verifica(T, 'x', 'r1'); shutil.rmtree(T, True)
    return bool(sin) and not ok and bool(ajena) and bool(alt), f'sin manifiesto={bool(sin)}, válida={not ok}, ejecución ajena={bool(ajena)}, alterada={bool(alt)}'


@check('R15', 'BLOQUEANTE', 'Licencias: el modo seguro bloquea fuentes vetadas y licencias NC; una fuente permitida con crédito pasa')
def _():
    import licencias as L
    mal = [('foto', {'id': 'a', 'url': 'https://www.pexels.com/photo/1/', 'title': 't', 'credit': 'x', 'license': 'Pexels License'}),
           ('foto', {'id': 'b', 'url': 'https://commons.wikimedia.org/wiki/File:X.jpg', 'title': 't', 'credit': 'x', 'license': 'CC BY-NC 4.0'})]
    _, bloq, _ = L.revisa(mal, {'seguro': True})
    bien = [('foto', {'id': 'c', 'url': 'https://commons.wikimedia.org/wiki/File:Y.jpg', 'page': 'https://commons.wikimedia.org/wiki/File:Y.jpg', 'title': 'Y', 'credit': 'Autor', 'license': 'Public domain'})]
    _, b2, _ = L.revisa(bien, {'seguro': True})
    return len(bloq) >= 2 and not b2, f'bloqueos en lo malo={len(bloq)}, bloqueos en lo bueno={len(b2)} {b2[:1]}'


@check('R16', 'BLOQUEANTE', 'Recursos permanentes: la puerta de recursos rechaza URLs temporales en job.json y los jobs de referencia no tienen ninguna')
def _():
    import puertas as PU
    sucio = {'units': [{'url': 'https://elevenlabsusercontent.com/x/y.mp3?X-Amz-Signature=abc'}, {'ai': 'https://s3-alpha-sig.figma.com/img/a.png?Expires=1'}]}
    limpios = all(not PU.urls_temporales(json.load(open(f'jobs/{j}/job.json'))) for j in ('ej15b', 'ej15c'))
    return len(PU.urls_temporales(sucio)) == 2 and limpios, 'detecta 2/2 y ej15b/ej15c limpios'


@check('R17', 'AVISO', 'Inventario de jobs antiguos con URLs temporales (no reproducibles desde job.json)')
def _():
    import puertas as PU
    sucios = [os.path.basename(os.path.dirname(f)) for f in sorted(glob.glob('jobs/*/job.json')) if PU.urls_temporales(json.load(open(f)))]
    return not sucios, f'{len(sucios)} jobs: {", ".join(sucios)}' if sucios else 'ninguno'


@check('R18', 'AVISO', 'Antigüedad de referencias: la caché de planos y el último máster tienen su lógica en engine.py')
def _():
    t = open('fabrica/engine.py').read()
    return all(x in t for x in ('master_valido', 'cache_planos', 'escribe_entrega', 'puertas')), 'símbolos presentes (se prueban en integración con el cast de Actions)'


@check('R19', 'BLOQUEANTE', 'Suelo de movimiento: bloquea sin motivo; con «suelo_movimiento» motivado queda registrado y no bloquea por ese concepto')
def _():
    E = json.load(open(EDL))
    for s_ in E: s_['spec'] = {'card': {'type': 'quote', 'text': 'x'}}
    T = tempfile.mkdtemp(); p_ = f'{T}/edl.json'; json.dump(E, open(p_, 'w')); shutil.copy(f'{FX}/sincronia.txt', T)
    jp = f'{JOB}/job.json'; orig = open(jp, 'rb').read(); res = []
    try:
        with Guarda(*MARCAS):
            res.append(run('fabrica/revision.py', JOB, p_).stdout)
            j = json.loads(orig); j['suelo_movimiento'] = {'min': 0.0, 'motivo': 'documental de fotografía fija deliberada'}; json.dump(j, open(jp, 'w'))
            res.append(run('fabrica/revision.py', JOB, p_).stdout)
            j['suelo_movimiento'] = {'min': 0.0, 'motivo': ''}; json.dump(j, open(jp, 'w')); res.append(run('fabrica/revision.py', JOB, p_).stdout)
    finally: open(jp, 'wb').write(orig); shutil.rmtree(T, True)
    sin, con, vacio = res
    ok = 'material en movimiento' in sin and 'material en movimiento' not in con.split('Lo que falla')[-1] and 'suelo de movimiento ajustado' in con and 'material en movimiento' in vacio.split('Lo que falla')[-1]
    return ok, f'sin excepción bloquea={"material en movimiento" in sin}, con motivo registrado={"ajustado" in con}, motivo vacío no vale={"material en movimiento" in vacio.split("Lo que falla")[-1]}'


@check('R20', 'BLOQUEANTE', 'Catálogo de tecnologías: coherente, sin duplicados, las fuentes vetadas figuran como vetadas y la prueba exige evidencia')
def _():
    import catalogo as C, licencias as L
    E = C.entradas(); ids = [e['id'] for e in E]; mal = []
    if len(ids) != len(set(ids)): mal.append('ids duplicados')
    for e in E:
        if any(k not in e for k in C.CAMPOS): mal.append(f"{e['id']}: faltan campos")
        if e['estado'] not in C.ESTADOS: mal.append(f"{e['id']}: estado {e['estado']}")
    for k in L.VETADAS_SEGURO:
        if next(e for e in E if e['id'] == f'fuente:{k}')['estado'] != 'vetada_modo_seguro': mal.append(f'{k} no figura vetada')
    p = run('fabrica/catalogo.py', 'prueba', 'elevenlabs_v4', '--resultado', 'adopta')
    return not mal and p.returncode != 0 and len(E) >= 40, f'{len(E)} entradas; ' + ('; '.join(mal[:3]) or 'ok; «prueba» sin evidencia rechazada')


@check('R21', 'BLOQUEANTE', 'Design System: cada piel tiene sus campos, sus fuentes y contraste legible (texto ≥4,5, acento ≥3, secundario ≥4)')
def _():
    T = json.load(open('fabrica/themes.json')); mal = []
    def lum(c):
        f = lambda v: v / 255 / 12.92 if v / 255 <= .03928 else ((v / 255 + .055) / 1.055) ** 2.4
        return .2126 * f(c[0]) + .7152 * f(c[1]) + .0722 * f(c[2])
    def cr(a, b): x, y = sorted((lum(a), lum(b)), reverse=True); return (x + .05) / (y + .05)
    for k, v in T.items():
        if k == '_doc': continue
        for c in ('accent', 'text', 'dim', 'alert', 'bg0', 'bg1', 'fonts'):
            if c not in v: mal.append(f'{k}: falta {c}')
        if mal and mal[-1].startswith(k): continue
        for role, f in v['fonts'].items():
            if not f.startswith('gf:') and not os.path.exists(f'fabrica/fonts/{f}.ttf'): mal.append(f'{k}: falta la fuente {f}')
        if cr(v['text'], v['bg1']) < 4.5: mal.append(f'{k}: texto/fondo {cr(v["text"], v["bg1"]):.1f}')
        if cr(v['accent'], v['bg1']) < 3.0: mal.append(f'{k}: acento/fondo {cr(v["accent"], v["bg1"]):.1f}')
        if cr(v['dim'], v['bg1']) < 4.0: mal.append(f'{k}: secundario/fondo {cr(v["dim"], v["bg1"]):.1f}')
    return not mal, f'{len(T) - 1} pieles' + (': ' + '; '.join(mal[:4]) if mal else ' ok')


@check('R22', 'BLOQUEANTE', 'Anti-saturación: CLAUDE.md corto, todas las rutas que cita existen, pocos workflows activos')
def _():
    import re
    c = open('CLAUDE.md', encoding='utf-8').read(); mal = []
    n = c.count('\n') + 1
    if n > 60: mal.append(f'CLAUDE.md tiene {n} líneas (máx. 60)')
    if len(c.encode()) > 14000: mal.append(f'CLAUDE.md pesa {len(c.encode())} bytes (máx. 14000)')
    for f in ('CLAUDE.md', 'docs/PRODUCCION.md'):
        for ruta in set(re.findall(r'`((?:docs|fabrica|tests|\.github)/[A-Za-z0-9_./\-]+\.(?:md|py|json|yml|jsonl))`', open(f, encoding='utf-8').read())):
            if '<' in ruta or '*' in ruta: continue
            if not os.path.exists(ruta): mal.append(f'{f} cita {ruta} y no existe')
    wf = glob.glob('.github/workflows/*.yml')
    if len(wf) > 12: mal.append(f'{len(wf)} workflows activos (máx. 12)')
    return not mal, f'CLAUDE.md {n} líneas, {len(wf)} workflows' + (': ' + '; '.join(mal[:4]) if mal else ', rutas válidas')


@check('R23', 'BLOQUEANTE', 'Métricas: se registra un episodio con sus datos reales y el control técnico de audio distingue lo correcto de lo incorrecto')
def _():
    import metricas as M
    T = tempfile.mkdtemp(); shutil.copy(EDL, f'{T}/edl.json'); old = M.SALIDA; M.SALIDA = f'{T}/h.jsonl'
    try: r = M.registra(JOB, T, None, 0, 1000, 'casting=3', 'prueba')
    finally: M.SALIDA = old
    sub = lambda vol: (subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'lavfi', '-i', 'sine=f=440:d=4', '-af', f'volume={vol}', f'{T}/t.wav'], check=True), M.audio(f'{T}/t.wav'))[1]
    bien, mal = sub('5.5dB'), sub('-12dB'); shutil.rmtree(T, True)
    return r['planos'] == 54 and r['costes']['tokens_estimado'] and bien['tecnico'] == 'OK' and mal['tecnico'] == 'REVISAR', f'planos={r["planos"]}, audio correcto={bien["lufs"]} LUFS {bien["tecnico"]}, bajo={mal["lufs"]} LUFS {mal["tecnico"]}'


@check('R24', 'BLOQUEANTE', 'EJ20-C: la ficha muestra nombre y cargo completos; la línea central del versus llega al borde inferior')
def _():
    import numpy as np, cards as C
    fr = C.KIND['ficha']({'type': 'ficha', 'name': 'Ursicino Gómez Carbajo', 'role': 'Juez de guardia · apartado del caso por la Dirección General de Seguridad y el Gobierno'}, 3.0, 4.0)
    a = np.asarray(fr.convert('RGB')).astype(int)
    filas = np.where((np.abs(a - a[5, 5]).sum(axis=2) > 90).any(axis=1))[0]
    nombre = ((filas > C.H / 2 - 110) & (filas < C.H / 2 + 20)).any(); cargo = ((filas > C.H / 2 + 80) & (filas < C.H - 40)).any()
    dentro = filas.max() < C.H - 4
    v = C.KIND['versus']({'type': 'versus', 'left': {'name': 'A', 'color': [176, 48, 48], 'lines': ['x']}, 'right': {'name': 'B', 'color': [48, 80, 176], 'lines': ['y']}}, 2.0, 4.0)
    b = np.asarray(v.convert('RGB')).astype(int); x = C.W // 2
    oro = lambda y: (abs(b[y, x - 1:x + 2] - np.array(C.GOLD[:3])).sum(axis=1) < 60).any()
    llega = oro(C.H - 1) and oro(0); medio = oro(C.H // 2)
    # dirección negativa: una línea recortada (como en EJ20-B) no pasa la misma comprobación
    b2 = b.copy(); b2[C.H - 60:, x - 3:x + 4] = b2[C.H - 60:, x - 30:x - 23]
    recortada = (abs(b2[C.H - 1, x - 1:x + 2] - np.array(C.GOLD[:3])).sum(axis=1) < 60).any()
    ok = nombre and cargo and dentro and llega and medio and not recortada
    return ok, f'ficha nombre={nombre} cargo={cargo} dentro={dentro}; versus línea arriba/medio/abajo={oro(0)}/{medio}/{oro(C.H - 1)}; recortada detectada={not recortada}'


@check('R25', 'BLOQUEANTE', 'EJ20-C: control de lectura de citas (lecturas) bloquea una cita que se va antes de oírse y deja pasar la correcta')
def _():
    import revision as RV
    q = {'type': 'card', 'card': {'type': 'quote', 'text': 'Condenamos todo atentado contra la vida de las personas.'}}
    mal = [dict(t=0.0, d=1.0, spec=q, heard='el gobierno publica una nota', n=0, unit=1),
           dict(t=1.0, d=4.0, spec={'type': 'archive'}, heard='condenamos todo atentado contra la vida de las personas', n=1, unit=1)]
    bien = [dict(t=0.0, d=5.0, spec=q, heard='el gobierno publica una nota condenamos todo atentado contra la vida de las personas', n=0, unit=1),
            dict(t=5.0, d=3.0, spec={'type': 'archive'}, heard='y sigue', n=1, unit=1)]
    fm = RV.lecturas(mal)[1]; fb = RV.lecturas(bien)[1]
    tm = RV.tarjetas(mal, 'guerra_moderna')[1]; tb = RV.tarjetas(bien, 'guerra_moderna')[1]
    return bool(fm) and not fb and bool(tm) and not tb, f'defectuosa: lecturas {len(fm)} fallo(s), tarjetas {len(tm)}; correcta: lecturas {len(fb)}, tarjetas {len(tb)}'


def _f0():
    import fase0 as F0
    d = F0.plantilla(); du = d['duracion']
    du.update(objetivo_min=[9, 11], fundamento='La historia sostiene 9-11 min con el archivo verificado', material='23 imágenes de archivo', formato='documental corto',
              comparables='Octubre 1934 20 min', voz_estimada_min=8.1, final_estimado_min=9.5, fecha='2026-12-07')
    du['monetizacion'] = {'disponible': False, 'nota': 'sin Monetización en Studio'}
    d['autorizacion']['proveedores'] = {'weave': {'tope': 150, 'unidad': 'creditos'}}
    d['revision_cruzada'] = {'atribucion': 'misma_instancia', 'detalle': 'una instancia, tres perspectivas'}
    d['audio'] = {'escucha': 'solo_medido', 'alcance': 'LUFS y pico'}
    d['titulo_definitivo'] = {'titulo': 'T', 'miniatura': 'A', 'evidencia': {'fuente': 'vidiq', 'fecha': '2026-12-07', 'resumen': 'volumen', 'titulo_validado': 'T'}, 'vigencia': '7 días'}
    return F0, d


@check('R26', 'BLOQUEANTE', 'Fase 0: un guion sin criterio de duración queda incompleto ANTES de la voz; el correcto sigue sin bloqueos')
def _():
    F0, d = _f0(); bien = F0.faltan_voz(d)
    mal = F0.plantilla(); mal['autorizacion']['proveedores'] = d['autorizacion']['proveedores']; fm = F0.faltan_voz(mal)
    inc = json.loads(json.dumps(d)); inc['duracion']['final_estimado_min'] = 14; fi = F0.faltan_voz(inc)
    return not bien and bool(fm) and any('incoherencia' in x for x in fi), f'correcto {len(bien)} faltas; sin criterio {len(fm)}; incoherente {len(fi)}'


@check('R27', 'BLOQUEANTE', 'Fase 0: el presupuesto vigente cubre una operación autorizada y detiene la que supera el tope; sin autorización se pide')
def _():
    F0, d = _f0(); j = tempfile.mkdtemp(); json.dump({'gasto_creditos': 38}, open(f'{j}/PRESUPUESTO.json', 'w'))
    a = F0.gasto(j, d, 'weave', 2)[0]; b = F0.gasto(j, d, 'weave', 120)[0]; c = F0.gasto(j, d, 'kling', 5)[0]
    shutil.rmtree(j); return (a, b, c) == ('CUBIERTA', 'EXCEDE', 'SIN_AUTORIZACION'), f'{a}/{b}/{c}'


@check('R28', 'BLOQUEANTE', 'Fase 0: un diagnóstico antiguo («token inválido») no sustituye la comprobación efectiva de la sesión actual')
def _():
    F0, d = _f0(); d['estado']['ultima_accion'] = 'resumen previo: token inválido'
    ok = lambda sim: (os.environ.update(FASE0_GH_SIMULADO=sim), F0.accesos())[1]
    try: bien = ok('xvlerma:push'); sin = ok(':')
    finally: os.environ.pop('FASE0_GH_SIMULADO', None)
    return bien[0] and bien[2] and not sin[0], f'sesión válida → acceso {bien[0]}; sin sesión → {sin[0]} (el resumen antiguo no influye)'


@check('R29', 'BLOQUEANTE', 'Fase 0: un título final sin evidencia específica de vidIQ/Studio queda pendiente antes de publicar')
def _():
    F0, d = _f0(); bien = F0.faltan_publicar(d); d['titulo_definitivo']['evidencia'] = {'fuente': '', 'fecha': '', 'resumen': ''}
    return not bien and len(F0.faltan_publicar(d)) >= 3, f'con evidencia {len(bien)} faltas; sin evidencia {len(F0.faltan_publicar(d))}'


@check('R30', 'BLOQUEANTE', 'Fase 0: la revisión de una sola instancia conserva esa atribución y exige declarar la escucha (medir ≠ escuchar)')
def _():
    import revision_cruzada as RC
    F0, d = _f0(); f = lambda **k: {'ronda': 1, **{r: {'estado': 'APROBADO', 'cambios': []} for r in RC.ROLES}, **k}
    p = tempfile.mktemp(suffix='.json'); lic = tempfile.mktemp(suffix='.txt'); open(lic, 'w').write('PUBLICAR: SÍ')
    json.dump(f(), open(p, 'w')); sin = RC.decide(p, lic)
    json.dump(f(atribucion='misma_instancia'), open(p, 'w')); con = RC.decide(p, lic)
    d['audio']['escucha'] = ''; sinesc = F0.faltan_render(d)
    return sin[0] == 'INCOMPLETO' and 'UNA sola instancia' in con[1] and bool(sinesc), f'sin atribución {sin[0]}; misma_instancia → «{con[1][-60:]}»; sin escucha {len(sinesc)} falta(s)'


@check('R31', 'BLOQUEANTE', 'Fase 0: un episodio correcto sigue avanzando (sin faltas de render, publicación ni cobertura completa)')
def _():
    F0, d = _f0()
    for k in F0.SUBFASES: d['subfases'][k].update(responsable='R', decision='D', evidencia='E', estado='ejecutada_en_el_episodio', siguiente='-')
    for k in F0.DIRECCIONES: d['direcciones'][k].update(decision='D', evidencia='E', fecha='2026-12-07', revisor_real='Claude (misma instancia)')
    t = F0.faltan_voz(d) + F0.faltan_render(d) + F0.faltan_publicar(d) + F0.faltan_cobertura(d)
    return not t, 'sin faltas' if not t else '; '.join(t[:3])


@check('R32', 'BLOQUEANTE', 'Fase 0: una conversación nueva recupera el siguiente paso de un job interrumpido y el job histórico declarado sin fase0.json solo recibe aviso')
def _():
    F0, d = _f0(); j = tempfile.mkdtemp(); d['estado'] = {'ultima_accion': 'casting 4 hecho', 'siguiente': 'revision.py', 'procesos': [{'id': 'run 1', 'recoger': 'gh run view 1'}], 'situacion': 'proceso_ejecutandose'}
    json.dump(d, open(f'{j}/fase0.json', 'w')); a = run('fabrica/fase0.py', 'siguiente', j); T_ = tempfile.mkdtemp(); os.makedirs(f'{T_}/h'); json.dump({'jobs': {'h': {'tipo': 'historico', 'motivo': 'prueba'}}}, open(f'{T_}/_historicos.json', 'w'))
    b = run('fabrica/fase0.py', 'render', f'{T_}/h'); shutil.rmtree(T_, True)
    shutil.rmtree(j); return a.returncode == 0 and 'revision.py' in a.stdout and b.returncode == 0 and 'AVISO' in b.stdout, f'siguiente→{a.stdout.splitlines()[1] if a.returncode == 0 else a.stderr[:60]}; sin fase0.json → aviso'


def _mini(grande, caja='', etiqueta=None, **man):
    """Genera una miniatura de prueba con thumb.py (sin red ni créditos) y devuelve (resultado del comprobador, salida)."""
    d = tempfile.mkdtemp(); out = f'{d}/t.jpg'; foto = 'jobs/ej21/miniaturas/A.jpg'
    a = ['fabrica/thumb.py', out, '--foto', foto, '--grande', grande, '--caja', caja, '--plantilla', 'A'] + (['--etiqueta', etiqueta] if etiqueta else [])
    g = run(*a); m = dict(nivel=1, fuente='x', autor='y', licencia='PD', consulta='2026-12-07', **man); json.dump(m, open(f'{d}/m.json', 'w'))
    r = run('fabrica/miniatura_check.py', out, f'{d}/m.json'); return g, r, d


@check('R33', 'BLOQUEANTE', 'Miniaturas (dirección creativa 7-12-2026): sin etiqueta, sin caja, >6 palabras y copy débil solo AVISAN; el archivo existente de EJ21 sigue pasando')
def _():
    g, r, d = _mini('TE MINTIERON SOBRE FRANCO Y OCTUBRE'); shutil.rmtree(d)
    e = run('fabrica/miniatura_check.py', 'jobs/ej21/miniaturas/A.jpg', 'jobs/ej21/miniaturas/A_manifiesto.json')
    ok = g.returncode == 0 and r.returncode == 0 and 'alerta' in r.stdout and 'copy desaconsejado' in r.stdout and e.returncode == 0
    return ok, f'nueva→exit {r.returncode}, alertas: {r.stdout.count("alerta")}; EJ21→exit {e.returncode}'


@check('R34', 'BLOQUEANTE', 'Miniaturas: un archivo realmente defectuoso (tamaño erróneo) y un problema factual marcado siguen BLOQUEANDO')
def _():
    from PIL import Image
    g, r, d = _mini('FRANCO NO EMPEZÓ LA GUERRA', 'OCTUBRE 1934'); ok_base = r.returncode == 0
    _, rf, d2 = _mini('FRANCO NO EMPEZÓ LA GUERRA', 'OCTUBRE 1934', revision_factual='PENDIENTE')
    Image.open(f'{d}/t.jpg').resize((1000, 562)).save(f'{d}/t.jpg'); rt = run('fabrica/miniatura_check.py', f'{d}/t.jpg', f'{d}/m.json')
    shutil.rmtree(d); shutil.rmtree(d2)
    return ok_base and rf.returncode == 1 and 'factual' in rf.stdout and rt.returncode == 1 and 'tamaño' in rt.stdout, f'correcta→{r.returncode}, factual→{rf.returncode}, tamaño→{rt.returncode}'


@check('R35', 'BLOQUEANTE', 'Miniaturas: la directriz canónica se descubre desde CLAUDE.md y el roadmap la sitúa en 0.7 (sede), 0.9, 0.11, 1.4 y 1.6')
def _():
    rm = open('docs/ROADMAP_MAESTRO.md', encoding='utf-8').read(); mi = open('docs/MINIATURAS.md', encoding='utf-8').read()
    def sec(a, b): return rm[rm.index(a):rm.index(b)]
    tr = [('## 0.7', '## 0.8'), ('## 0.9', '## 0.10'), ('## 0.11', '### Último tramo'), ('## 1.4', '## 1.5'), ('## 1.6', '## 1.7')]
    falta = [a for a, b in tr if 'MINIATURAS.md' not in sec(a, b)]
    ok = not falta and 'MINIATURAS.md' in open('CLAUDE.md', encoding='utf-8').read() and 'DIRECCIÓN CREATIVA DE PORTADAS' in mi and 'sede principal' in sec('## 0.7', '## 0.8')
    return ok, 'enlazada desde CLAUDE.md y 0.7/0.9/0.11/1.4/1.6' if ok else f'faltan: {falta}'


# ─────────────── EJ22: operativa autónoma (7 pruebas de aceptación; ver docs/PRODUCCION.md «Pruebas de aceptación») ───────────────
def _job22(T, completo=True):
    """Episodio de prueba con todo el expediente de publicación (sin tocar ninguna plataforma)."""
    F0, d = _f0(); j = f'{T}/ep'; os.makedirs(f'{j}/out'); os.makedirs(f'{j}/publicacion'); os.makedirs(f'{j}/miniaturas'); os.makedirs(f'{j}/out_render/revision_cruzada')
    d['autorizacion']['ordenes'] = [{'accion': 'publicar', 'fecha': '2026-12-08', 'texto': 'orden de Joaquín de prueba'}]
    d['version_aprobada'] = {'master_sha256': 'a' * 64, 'ref': 'prueba'}; d['titulo_definitivo']['evidencia']['titulo_validado'] = 'T'
    json.dump(d, open(f'{j}/fase0.json', 'w'))
    open(f'{j}/out/licencias_estado.txt', 'w').write('PUBLICAR: SÍ\n'); open(f'{j}/out/creditos_publicos.txt', 'w').write('créditos\n')
    open(f'{j}/publicacion/descripcion_youtube.txt', 'w').write('d\n'); open(f'{j}/publicacion/ep.srt', 'w').write('1\n')
    open(f'{j}/miniaturas/A.jpg', 'w').write('x'); open(f'{j}/out/.render_hecho', 'w').write('ok\n')
    json.dump({'ronda': 1, **{r: {'estado': 'APROBADO', 'cambios': []} for r in ('rol1', 'rol2', 'rol3')}, 'atribucion': 'misma_instancia'}, open(f'{j}/out_render/revision_cruzada/firmas.json', 'w'))
    json.dump({'video_id': 'VID123', 'titulo': 'T', 'visibilidad': 'PRIVADO'}, open(f'{j}/publicacion/youtube.json', 'w'))
    return F0, j, d


@check('R36', 'BLOQUEANTE', 'EJ22 prueba 1: un episodio nuevo sin inicializar se detiene ANTES de gastar; `arranque` lo inicializa; un trabajo histórico declarado conserva su comportamiento')
def _():
    import puertas as PU, fase0 as F0
    R_ = tempfile.mkdtemp(); os.makedirs(f'{R_}/nuevo/out'); os.makedirs(f'{R_}/viejo/out')
    json.dump({'jobs': {'viejo': {'tipo': 'historico', 'motivo': 'prueba'}}}, open(f'{R_}/_historicos.json', 'w'))
    def para(j):
        try: PU.exige(f'{R_}/{j}', {}, 'casting'); return False
        except SystemExit as e: return 'FASE 0' in str(e)
    nuevo_para = para('nuevo'); viejo_pasa = not any(F0.chequea(f'{R_}/viejo', f) for f in ('voz', 'render'))
    vz = run('fabrica/fase0.py', 'voz', f'{R_}/nuevo'); est, job = F0.arranque('Mi título de prueba', raiz=R_); est2, _ = F0.arranque('Mi título de prueba', raiz=R_)
    reed = run('fabrica/fase0.py', 'iniciar', f'{R_}/reed', '--reedicion', 'segunda edición del 1934'); ok_reed = not F0.chequea(f'{R_}/reed', 'voz')
    ref = [j for j in json.load(open('jobs/_historicos.json'))['jobs'] if F0.chequea(f'jobs/{j}', 'voz')]
    shutil.rmtree(R_); return nuevo_para and viejo_pasa and vz.returncode == 1 and (est, est2) == ('NUEVO', 'EN_CURSO') and ok_reed and not ref, f'nuevo se detiene={nuevo_para}, histórico pasa={viejo_pasa}, voz→{vz.returncode}, arranque {est}/{est2}, reedición={ok_reed}, jobs históricos reales con faltas={ref}'


@check('R37', 'BLOQUEANTE', 'EJ22 prueba 2: un presupuesto delegado permite seguir dentro del tope, detecta el exceso ANTES del gasto y no repite una operación; un tema de Joaquín tiene prioridad')
def _():
    F0, d = _f0(); T = tempfile.mkdtemp(); j = f'{T}/ep'; os.makedirs(j); json.dump(d, open(f'{j}/fase0.json', 'w')); json.dump({'gasto_creditos': 100}, open(f'{j}/PRESUPUESTO.json', 'w'))
    a = F0.operacion(j, 'img-1', 'weave', 20)[0]; b = F0.operacion(j, 'img-1', 'weave', 20)[0]; c = F0.operacion(j, 'img-2', 'weave', 60)[0]; e = F0.operacion(j, 'x', 'kling', 5)[0]
    gasto_reg = list((json.load(open(f'{j}/fase0.json')).get('operaciones') or {}))
    d['tema'] = {'origen': 'delegado', 'comparacion': 'SELECCION.md', 'alternativa_otro_genero': ''}; json.dump(d, open(f'{j}/fase0.json', 'w')); t1 = F0.hitos(j)[0]['estado']
    d['tema']['origen'] = 'Joaquín: título dado'; json.dump(d, open(f'{j}/fase0.json', 'w')); t2 = F0.hitos(j)[0]['estado']
    shutil.rmtree(T); return (a, b, c, e) == ('CUBIERTA', 'YA_HECHA', 'EXCEDE', 'SIN_AUTORIZACION') and gasto_reg == ['img-1'] and (t1, t2) == ('pendiente', 'comprobado'), f'{a}/{b}/{c}/{e}; operaciones registradas={gasto_reg}; tema delegado sin alternativa={t1}, tema de Joaquín={t2}'


@check('R38', 'BLOQUEANTE', 'EJ22 prueba 3: falta de justificación de duración antes de la voz y título cambiado tras su validación se detectan (el cambio de título no toca la voz)')
def _():
    F0, d = _f0(); sin = json.loads(json.dumps(d)); sin['duracion']['fundamento'] = ''; sin['duracion']['comparables'] = ''
    cam = json.loads(json.dumps(d)); cam['titulo_definitivo']['titulo'] = 'T2'; ok_ = F0.faltan_publicar(d)
    return not F0.faltan_voz(d) and len(F0.faltan_voz(sin)) >= 2 and not ok_ and any('título cambiado' in x for x in F0.faltan_publicar(cam)) and not F0.faltan_voz(cam), f'sin justificar={len(F0.faltan_voz(sin))} faltas; título cambiado→{[x[:40] for x in F0.faltan_publicar(cam)]}; voz sigue válida con el título cambiado'


@check('R39', 'BLOQUEANTE', 'EJ22 prueba 4: el rótulo de mapa cortado por el borde (caso EJ20-C plano 95) se detecta en la salida real y la versión corregida pasa; sin falsos positivos en montajes de referencia')
def _():
    import cards, encuadre as ENC
    caso = json.load(open('tests/casos/ej20c_rotulo_mapa_borde.json'))['plano']; edl = [dict(n=caso['n'], t=caso['t'], d=caso['d'], spec=caso['spec'])]
    bien, _ne = ENC.revisa_edl(edl); put0 = cards.put
    def put_viejo(*a, **k):
        if k.get('anchor') in ('rm', 'rt'): k['anchor'] = 'lm'   # semántica anterior al arreglo: el texto anclado a la derecha se dibujaba a la derecha del punto
        return put0(*a, **k)
    cards.put = put_viejo
    try: mal, _ne2 = ENC.revisa_edl(edl)
    finally: cards.put = put0
    falsos = ENC.revisa_edl(json.load(open(f'{FX}/ej15c_edl.json')))[0]
    return not bien and len(mal) >= 1 and not falsos, f'corregido={len(bien)} defectos, motor anterior={len(mal)} defectos, falsos positivos en ej15c={len(falsos)}'


@check('R40', 'BLOQUEANTE', 'EJ22 prueba 5: la puerta previa a Studio se detiene con paquete incompleto, revisión pendiente u orden insuficiente; con el expediente correcto identifica el vídeo y el siguiente paso sin ejecutar nada')
def _():
    T = tempfile.mkdtemp(); F0, j, d = _job22(T); ok0, L0 = F0.studio(j, 'publicar'); txt = '\n'.join(L0)
    r = []
    def rompe(fn, restaura):
        fn(); o, L = F0.studio(j, 'publicar'); restaura(); return not o
    r.append(rompe(lambda: os.remove(f'{j}/out/creditos_publicos.txt'), lambda: open(f'{j}/out/creditos_publicos.txt', 'w').write('c')))
    f_ = f'{j}/out_render/revision_cruzada/firmas.json'; F = json.load(open(f_)); F2 = json.loads(json.dumps(F)); F2['rol2'] = {'estado': 'CAMBIOS', 'cambios': [{'t': '1:00', 'tipo': 'veracidad', 'problema': 'x'}]}
    r.append(rompe(lambda: json.dump(F2, open(f_, 'w')), lambda: json.dump(F, open(f_, 'w'))))
    dd = json.load(open(f'{j}/fase0.json')); dd2 = json.loads(json.dumps(dd)); dd2['autorizacion']['ordenes'] = [{'accion': 'privada', 'fecha': 'x', 'texto': 'solo privada'}]
    r.append(rompe(lambda: json.dump(dd2, open(f'{j}/fase0.json', 'w')), lambda: json.dump(dd, open(f'{j}/fase0.json', 'w'))))
    ok_final, _L = F0.studio(j, 'publicar'); antes = sorted(os.listdir(f'{j}/publicacion'))
    shutil.rmtree(T); return ok0 and 'VID123' in txt and 'CONTROLA EL CÓDIGO' in txt and all(r) and ok_final, f'expediente correcto→{ok0} identifica VID123={"VID123" in txt}; se detiene con paquete incompleto/revisión con cambios/orden insuficiente={r}'


@check('R41', 'BLOQUEANTE', 'EJ22 prueba 6: un proceso interrumpido se recupera (recoger verifica el artefacto y continúa), nada se repite, y la reactivación manual/automática queda distinguida')
def _():
    F0, d = _f0(); T = tempfile.mkdtemp(); j = f'{T}/ep'; os.makedirs(j); json.dump(d, open(f'{j}/fase0.json', 'w')); art = f'{T}/render.mp4'
    F0.operacion(j, 'render-1', 'weave', 1); F0.lanzar(j, 'run-9', art, 'python3 fabrica/verifica_entrega.py ...')
    a = F0.recoger(j)[0][0]; open(art, 'wb').write(b'mp4'); b = F0.recoger(j)[0][0]; c = F0.recoger(j)[0][0]; rep = F0.operacion(j, 'render-1', 'weave', 1)[0]
    dd = json.load(open(f'{j}/fase0.json')); sig = dd['estado']['siguiente']; txt = F0.reactivar(j)
    open(art, 'wb').write(b'otro'); F0.lanzar(j, 'run-10', art, 'x', hashlib.sha256(b'mp4').hexdigest()); cor = F0.recoger(j)
    shutil.rmtree(T)
    return (a, b, c, rep) == ('PENDIENTE', 'RECOGIDO', 'YA_RECOGIDO', 'YA_HECHA') and 'verifica_entrega' in sig and 'recoger' in txt and any(e == 'CORRUPTO' for e, _ in cor), f'{a}→{b}→{c}; operación repetida={rep}; artefacto alterado detectado; continuación: manual (`recoger`) o por tarea programada con el texto de `reactivar` (el código no se autoactiva)'


@check('R42', 'BLOQUEANTE', 'EJ22 prueba 7: los episodios anteriores siguen compatibles (históricos, EJ21 con su registro, mediciones/hitos sin romper) y las mediciones distinguen fecha prevista, tarea programada y ejecución')
def _():
    import datetime, fase0 as F0
    H = json.load(open('jobs/_historicos.json'))['jobs']; faltas = [j for j in H if F0.chequea(f'jobs/{j}', 'voz') or F0.chequea(f'jobs/{j}', 'render')]
    ej21 = F0.hitos('jobs/ej21'); ms = F0.mediciones('jobs/calvosotelo', ahora=datetime.datetime(2026, 12, 10))
    est = {m['ventana']: m['estado'] for m in ms}
    T = tempfile.mkdtemp(); j = f'{T}/ep'; os.makedirs(f'{j}/publicacion'); os.makedirs(f'{j}/mediciones')
    json.dump({'publicado': '2026-12-07 11:56', 'video_id': 'V', 'mediciones': {'48h': '2026-12-09 11:56', '7d': '2026-12-14 11:56', '28d': '2027-01-04 11:56'}}, open(f'{j}/publicacion/youtube.json', 'w'))
    json.dump({'mediciones_programadas': {'7d': 'tarea-abc'}}, open(f'{j}/fase0.json', 'w')); json.dump({}, open(f'{j}/mediciones/48h.json', 'w'))
    e2 = {m['ventana']: m['estado'] for m in F0.mediciones(j, ahora=datetime.datetime(2026, 12, 10))}; shutil.rmtree(T)
    return not faltas and len(ej21) == len(F0.HITOS) and est['48h'] == 'vencida_sin_ejecutar' and est['28d'] == 'solo_fecha_prevista' and e2['48h'] == 'ejecutada' and e2['7d'] == 'programada', f'históricos con faltas={faltas}; {len(ej21)} hitos de ej21; calvosotelo a 10-12: {est}; con ejecución/programación: {e2}'


if __name__ == '__main__':
    inf = sys.argv[sys.argv.index('--informe') + 1] if '--informe' in sys.argv else None
    L = ['REGRESIÓN DE LA FÁBRICA · ' + time.strftime('%Y-%m-%d %H:%M'), '']
    for cid, g, t, ok, d in RES: L.append(f'{"PASA " if ok else "FALLA"} {cid} [{g}] {t}\n        {d}')
    fb = [r for r in RES if not r[3] and r[1] == 'BLOQUEANTE']; fa = [r for r in RES if not r[3] and r[1] != 'BLOQUEANTE']
    L += ['', f'RESUMEN: {sum(r[3] for r in RES)}/{len(RES)} pasan · fallos bloqueantes: {len(fb)} · avisos: {len(fa)}']
    print('\n'.join(L))
    if inf: os.makedirs(os.path.dirname(inf) or '.', exist_ok=True); open(inf, 'w').write('\n'.join(L) + '\n')
    sys.exit(1 if fb else 0)
