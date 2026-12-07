#!/usr/bin/env python3
"""Fase 0 en la ruta real (EJ21, 7-12-2026): cada decisión se comprueba cuando todavía puede cambiar el resultado.

Registro por episodio: jobs/<id>/fase0.json (se crea con `iniciar`). Doc: docs/FASE0.md.

    python3 fabrica/fase0.py iniciar   jobs/<id>      # crea fase0.json con todos los campos vacíos
    python3 fabrica/fase0.py accesos                  # comprueba AHORA la cuenta y permisos de gh api (nunca fiarse de un resumen)
    python3 fabrica/fase0.py voz       jobs/<id>      # ANTES de generar voz: duración justificada, presupuesto, accesos
    python3 fabrica/fase0.py gasto     jobs/<id> <proveedor> <coste>   # ¿cubre la autorización vigente esta operación?
    python3 fabrica/fase0.py render    jobs/<id>      # ANTES del render: atribución de la revisión y alcance de la escucha
    python3 fabrica/fase0.py publicar  jobs/<id>      # ANTES de hacer público: título+miniatura contrastados con evidencia fechada
    python3 fabrica/fase0.py cobertura jobs/<id>      # subfases 0.1-0.11 y diez direcciones con decisión localizable
    python3 fabrica/fase0.py siguiente jobs/<id>      # qué hacer ahora (para una conversación nueva)
    python3 fabrica/fase0.py arranque  "<título o idea>"   # EJ22: reconoce o inicializa el episodio (slug), muestra el siguiente paso
    python3 fabrica/fase0.py hitos     jobs/<id> [--json]  # EJ22: lista de hitos del episodio (estado, evidencia, responsable, siguiente)
    python3 fabrica/fase0.py studio    jobs/<id> <privada|programar|publicar>   # EJ22: puerta previa a ejecutar nada en YouTube Studio
    python3 fabrica/fase0.py operacion jobs/<id> <clave> <proveedor> <coste>    # EJ22: gasto idempotente (misma clave = no se repite)
    python3 fabrica/fase0.py cerrar    jobs/<id> <clave> "<resultado>"          # EJ22: registra el resultado de una operación
    python3 fabrica/fase0.py lanzar    jobs/<id> <id_proceso> <artefacto> "<siguiente comando>" [sha256]   # EJ22: deja anotado un proceso largo
    python3 fabrica/fase0.py recoger   jobs/<id>      # EJ22: ¿terminó?; verifica el artefacto y dice cómo continuar (idempotente)
    python3 fabrica/fase0.py reactivar jobs/<id>      # EJ22: texto de la tarea programada que retoma el episodio
    python3 fabrica/fase0.py mediciones jobs/<id>     # EJ22: 48 h / 7 d / 28 d: fecha prevista, tarea programada, medición ejecutada

Salida 0 = puede seguir; 1 = incompleto (lista de lo que falta). Un job SIN fase0.json: si está en jobs/_historicos.json (anterior a EJ22, o
reedición declarada) solo recibe AVISO; si NO está, es un episodio nuevo sin inicializar y las puertas lo detienen ANTES de gastar.
"""
import json, os, subprocess, sys

SUBFASES = {
    '0.1': 'Auditoría', '0.2': 'Prevención técnica', '0.3': 'Pilotos', '0.4': 'Simplificación', '0.5': 'Recursos e innovación',
    '0.6': 'Rendimiento y coste', '0.7': 'Arte', '0.8': 'Guion y sonido', '0.9': 'Estrategia y equipo', '0.10': 'Integración', '0.11': 'Entrega'}
ESTADOS_SUBFASE = ('ejecutada_en_el_episodio', 'cubierta_por_evidencia_previa_vigente', 'parcial', 'pendiente')
DIRECCIONES = {
    '1': 'Ejecutiva y estrategia', '2': 'Estrategia de canal, programación y audiencias', '3': 'Guion, narrativa y retención',
    '4': 'Investigación, rigor y derechos', '5': 'Audiovisual', '6': 'Arte y Design System', '7': 'Tecnología creativa e IA',
    '8': 'Vocal, musical y sonora', '9': 'Ingeniería y rendimiento', '10': 'Calidad, analítica y aprendizaje'}
ATRIBUCIONES = ('misma_instancia', 'segunda_instancia', 'persona')
ESCUCHAS = ('escuchado_en_contexto', 'solo_medido')
SITUACIONES = ('proceso_ejecutandose', 'tarea_preparada', 'detenida_por_plataforma', 'accion_humana_imprescindible')
FUENTES_TITULO = ('vidiq', 'studio')


def _j(p):
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else None


def plantilla():
    return {
        'tema': {'origen': '', 'comparacion': '', 'alternativa_otro_genero': ''},
        'duracion': {'objetivo_min': [], 'fundamento': '', 'material': '', 'formato': '', 'comparables': '',
                     'voz_estimada_min': None, 'final_estimado_min': None, 'monetizacion': {'disponible': None, 'nota': ''},
                     'fecha': '', 'responsables': ['Guion', 'Estrategia']},
        'autorizacion': {'proveedores': {}, 'publicacion': '', 'ordenes': []},
        'version_aprobada': {'master_sha256': '', 'ref': ''}, 'operaciones': {},
        'revision_cruzada': {'atribucion': '', 'detalle': ''},
        'audio': {'escucha': '', 'alcance': ''},
        'titulo_definitivo': {'titulo': '', 'miniatura': '', 'evidencia': {'fuente': '', 'fecha': '', 'resumen': '', 'titulo_validado': ''}, 'vigencia': ''},
        'subfases': {k: {'responsable': '', 'decision': '', 'evidencia': '', 'estado': 'pendiente', 'siguiente': ''} for k in SUBFASES},
        'direcciones': {k: {'decision': '', 'evidencia': '', 'fecha': '', 'revisor_real': ''} for k in DIRECCIONES},
        'estado': {'ultima_accion': '', 'siguiente': '', 'procesos': [], 'situacion': '', 'reactivacion': {}}}


def accesos():
    """Comprobación efectiva y actual de gh api. FASE0_GH_SIMULADO='login:permiso' solo para pruebas controladas."""
    sim = os.environ.get('FASE0_GH_SIMULADO')
    if sim:
        login, _, perm = sim.partition(':'); return (bool(login), login, perm == 'push', f'simulado ({login or "sin sesión"})')
    try:
        u = subprocess.run(['gh', 'api', 'user', '--jq', '.login'], capture_output=True, text=True, timeout=30)
        if u.returncode: return False, '', False, (u.stderr or u.stdout).strip()[:120]
        r = subprocess.run(['gh', 'api', 'repos/xvlerma/fabrica-documentales', '--jq', '.permissions.push'], capture_output=True, text=True, timeout=30)
        return True, u.stdout.strip(), r.stdout.strip() == 'true', 'gh api en esta sesión'
    except Exception as e:
        return False, '', False, f'{type(e).__name__}: {e}'


def faltan_voz(d):
    f = []; du = (d or {}).get('duracion') or {}
    o = du.get('objetivo_min') or []
    if not (isinstance(o, list) and len(o) == 2 and all(isinstance(x, (int, float)) for x in o) and o[0] <= o[1]):
        f.append('duracion.objetivo_min: intervalo [min, máx] en minutos')
    for k in ('fundamento', 'material', 'formato', 'comparables', 'fecha'):
        if not str(du.get(k) or '').strip(): f.append(f'duracion.{k}: vacío (qué promete la historia, qué material la sostiene, formato, comparables, fecha)')
    for k in ('voz_estimada_min', 'final_estimado_min'):
        if not isinstance(du.get(k), (int, float)): f.append(f'duracion.{k}: falta la estimación numérica (distinguir voz y montaje final)')
    m = du.get('monetizacion') or {}
    if m.get('disponible') is None or not str(m.get('nota') or '').strip(): f.append('duracion.monetizacion: registrar disponibilidad real y nota')
    if not f and isinstance(o, list):
        fin = du['final_estimado_min']
        if not (o[0] <= fin <= o[1]):
            f.append(f'incoherencia: final estimado {fin} min fuera del objetivo {o[0]}-{o[1]} min; justifica o corrige el objetivo ANTES de generar la voz')
        if du['voz_estimada_min'] > fin: f.append('incoherencia: la voz estimada no puede durar más que el montaje final')
    if not (d or {}).get('autorizacion', {}).get('proveedores'): f.append('autorizacion.proveedores: presupuesto vigente por proveedor y tipo de recurso')
    return f


def gasto(job_dir, d, proveedor, coste):
    """('CUBIERTA'|'EXCEDE'|'SIN_AUTORIZACION', texto). Consulta la autorización ya concedida ANTES de preguntar al usuario."""
    p = ((d or {}).get('autorizacion') or {}).get('proveedores', {}).get(proveedor)
    if not p: return 'SIN_AUTORIZACION', f'no hay autorización registrada para {proveedor}: pedir a Joaquín solo este alcance'
    pres = _j(f'{job_dir}/PRESUPUESTO.json') or {}
    usado = pres.get(p.get('campo_gasto') or ('gasto_creditos' if p.get('unidad') == 'creditos' else 'elevenlabs_caracteres'), 0) or 0
    resto = p['tope'] - usado
    if coste <= resto: return 'CUBIERTA', f'{proveedor}: {usado}+{coste} ≤ {p["tope"]} {p.get("unidad", "")}; aplica la autorización vigente, sin preguntar'
    return 'EXCEDE', f'{proveedor}: {usado}+{coste} supera el tope {p["tope"]} {p.get("unidad", "")}; detener y pedir a Joaquín'


def faltan_render(d):
    f = []; r = (d or {}).get('revision_cruzada') or {}; a = (d or {}).get('audio') or {}
    if r.get('atribucion') not in ATRIBUCIONES: f.append(f'revision_cruzada.atribucion ∈ {ATRIBUCIONES} (quién revisó de verdad)')
    elif r['atribucion'] == 'misma_instancia' and not str(r.get('detalle') or '').strip(): f.append('revision_cruzada.detalle: una sola instancia con varias perspectivas debe declararse como tal')
    if a.get('escucha') not in ESCUCHAS: f.append(f'audio.escucha ∈ {ESCUCHAS} (medir no es escuchar)')
    return f


def faltan_publicar(d):
    f = []; t = (d or {}).get('titulo_definitivo') or {}; e = t.get('evidencia') or {}
    if not str(t.get('titulo') or '').strip(): f.append('titulo_definitivo.titulo vacío')
    if not str(t.get('miniatura') or '').strip(): f.append('titulo_definitivo.miniatura vacío (combinación título+miniatura)')
    if e.get('fuente') not in FUENTES_TITULO: f.append(f'titulo_definitivo.evidencia.fuente ∈ {FUENTES_TITULO}: el título FINAL necesita contraste específico (investigar el tema no basta)')
    for k in ('fecha', 'resumen'):
        if not str(e.get(k) or '').strip(): f.append(f'titulo_definitivo.evidencia.{k} vacío')
    if str(t.get('titulo') or '').strip():
        if 'titulo_validado' not in e: f.append('titulo_definitivo.evidencia.titulo_validado: copia el título EXACTO que se contrastó (sin él no se sabe si el título actual es el validado)')
        elif str(e['titulo_validado']).strip() != str(t['titulo']).strip():
            f.append(f'título cambiado tras la validación: validado «{e["titulo_validado"]}», actual «{t["titulo"]}»; repite el contraste (solo título/miniatura; la voz y el montaje no se tocan)')
    return f


def faltan_cobertura(d):
    f = []; s = (d or {}).get('subfases') or {}
    for k, n in SUBFASES.items():
        x = s.get(k) or {}
        if x.get('estado') not in ESTADOS_SUBFASE: f.append(f'{k} {n}: estado ∈ {ESTADOS_SUBFASE}')
        elif x['estado'] != 'pendiente':
            for c in ('responsable', 'decision', 'evidencia'):
                if not str(x.get(c) or '').strip(): f.append(f'{k} {n}: falta {c}')
            if x['estado'] == 'cubierta_por_evidencia_previa_vigente' and 'vigen' not in str(x.get('evidencia', '')).lower() + str(x.get('decision', '')).lower():
                f.append(f'{k} {n}: evidencia previa sin explicar por qué sigue vigente')
    dr = (d or {}).get('direcciones') or {}
    for k, n in DIRECCIONES.items():
        x = dr.get(k) or {}
        if not str(x.get('decision') or '').strip() or not str(x.get('evidencia') or '').strip(): f.append(f'dirección {k} {n}: sin decisión o evidencia localizable')
        elif not str(x.get('revisor_real') or '').strip(): f.append(f'dirección {k} {n}: indica quién la realizó de verdad (no atribuir a quien no participó)')
    return f


def _historicos(job_dir):
    """jobs/_historicos.json: {"jobs": {id: {"tipo": "historico|reedicion", "motivo": ...}}}. Ruta compatible explícita para trabajos previos y reediciones."""
    d = _j(os.path.join(os.path.dirname(os.path.abspath(job_dir)), '_historicos.json')) or {}
    return (d.get('jobs') or {}).get(os.path.basename(os.path.abspath(job_dir)))


def chequea(job_dir, fase):
    """Para llamar desde puertas.exige. Lista de faltas. Sin fase0.json: [] solo si el job está declarado histórico/reedición;
    un job nuevo sin inicializar NO pasa (EJ22: un episodio nuevo no se trata como trabajo histórico por omisión)."""
    d = _j(f'{job_dir}/fase0.json')
    if d is None:
        if _historicos(job_dir) is not None or fase == 'cobertura': return []
        return [f'{job_dir} no tiene fase0.json y no está en jobs/_historicos.json: es un episodio nuevo sin inicializar → '
                f'python3 fabrica/fase0.py iniciar {job_dir}  (o --historico/--reedicion "<motivo>" si es trabajo anterior o reedición)']
    return {'voz': faltan_voz, 'render': faltan_render, 'publicar': faltan_publicar, 'cobertura': faltan_cobertura}[fase](d)



# ───────────────────────── EJ22: operativa autónoma ─────────────────────────
import datetime, hashlib, re, unicodedata

MOMENTOS = {  # dirección → (momento de intervención, entrega a)
    '1': ('inicio (tema, presupuesto) y cierre (orden de publicación)', 'Estrategia de canal / Guion'),
    '2': ('antes del guion (tema) y antes de publicar (título final en Studio+vidIQ)', 'Guion / Ejecutiva'),
    '3': ('guion y duración justificada, antes de la voz', 'Investigación / Voz'),
    '4': ('verificación del guion, licencias y fichas antes del casting', 'Guion / Calidad'),
    '5': ('plan de tiempo, casting y revisión de hojas cast_NN y sincronia_NN', 'Arte / Calidad'),
    '6': ('miniatura, tarjetas y Design System antes del render', 'Audiovisual / Estrategia'),
    '7': ('recursos e IA antes del casting; cálculo y reuso de generaciones', 'Audiovisual / Ingeniería'),
    '8': ('voz, música y mezcla; medir y ESCUCHAR antes del render', 'Calidad / Joaquín (voz alternativa)'),
    '9': ('prevuelo, un solo render, rendimiento, recuperación de procesos', 'Calidad / Publicación'),
    '10': ('revisión cruzada, métricas 48 h/7 d/28 d y aprendizaje', 'Ejecutiva (decisión siguiente)')}

HITOS = [  # id, subfase, direcciones, descripción
    ('tema', '0.9', '1,2', 'Tema elegido (Joaquín o delegado, con alternativa de otro ciclo si se delegó)'),
    ('duracion', '0.8', '3,2', 'Duración justificada antes de la voz'),
    ('voz', '0.8', '8,3', 'Voz generada y versionada (voz_plan.json; generation_id)'),
    ('recursos', '0.5', '7,4', 'Todos los recursos en el repositorio con ficha (puertas.py recursos)'),
    ('casting', '0.10', '5,7', 'Casting hecho y hojas cast_NN abiertas'),
    ('revision', '0.2', '10,5', 'Revisión global vigente (revision.py, encuadre incluido)'),
    ('render', '0.6', '9,5', 'UN render hecho'),
    ('rev_cruzada', '0.1', '10', 'Revisión cruzada firmada con atribución real'),
    ('licencias', '0.2', '4,10', 'out/licencias_estado.txt: PUBLICAR: SÍ'),
    ('titulo', '0.9', '2,6', 'Título+miniatura contrastados en vidIQ/Studio (título final validado)'),
    ('studio', '0.11', '1,9', 'Subida privada / publicación en Studio por orden de Joaquín'),
    ('mediciones', '0.11', '10,2', 'Mediciones 48 h / 7 d / 28 d programadas y ejecutadas')]


def slug(t):
    t = unicodedata.normalize('NFKD', t).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+', '_', t).strip('_')[:40] or 'episodio'


def _w(p, d): json.dump(d, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


def _ahora(): return datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%MZ')


def _sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return h.hexdigest()


def arranque(titulo, raiz='jobs'):
    """Reconoce o inicializa. Devuelve (estado, ruta). estado ∈ NUEVO|EN_CURSO|HISTORICO."""
    jid = slug(titulo); job = f'{raiz}/{jid}'
    if os.path.exists(f'{job}/fase0.json'): return 'EN_CURSO', job
    if _historicos(job) is not None: return 'HISTORICO', job
    os.makedirs(job, exist_ok=True); _w(f'{job}/fase0.json', plantilla())
    return 'NUEVO', job


def hitos(job):
    """Lista de hitos con estado derivado de EVIDENCIA presente (no de una afirmación). 'comprobado' solo con evidencia y vigente."""
    d = _j(f'{job}/fase0.json') or {}; o = f'{job}/out'; res = []
    ov = d.get('hitos') or {}
    def ex(*r): return all(os.path.exists(x) for x in r)
    def lee(p): return open(p, encoding='utf-8').read() if os.path.exists(p) else ''
    try:
        import puertas as PU
    except Exception: PU = None
    ev = {}
    fv = faltan_voz(d) if d else ['sin fase0.json']
    t_ = d.get('tema') or {}; delegado = bool(t_.get('origen')) and not str(t_['origen']).lower().startswith('joaqu')
    ev['tema'] = (bool(t_.get('origen')) and bool(t_.get('comparacion')) and (not delegado or bool(str(t_.get('alternativa_otro_genero') or '').strip())), 'fase0.json:tema',
                  'registrar origen y comparación; si el tema es delegado, añadir alternativa de otro ciclo/género (un tema elegido por Joaquín tiene prioridad y no la exige)')
    ev['duracion'] = (not fv, 'fase0.json:duracion', '; '.join(fv[:2]) or '')
    ev['voz'] = (ex(f'{job}/voz_plan.json') and os.path.isdir(f'{job}/voces'), 'voz_plan.json + voces/', 'generar voz (puerta: fase0.py voz)')
    ev['recursos'] = (PU is not None and PU.hay(job, 'recursos_ok'), 'out/.recursos_ok', f'python3 fabrica/puertas.py recursos {job}')
    ev['casting'] = (PU is not None and PU.hay(job, 'casting_ok'), 'out/.casting_ok', 'casting (engine)')
    ev['revision'] = (PU is not None and PU.hay(job, 'revision_ok'), 'out/.revision_ok (huella)', f'python3 fabrica/revision.py {job}')
    ev['render'] = (PU is not None and PU.hay(job, 'render_hecho'), 'out/.render_hecho', 'UN render (workflow fabrica, solo manual)')
    fr = faltan_render(d) if d else ['sin fase0.json']
    firmas = next((x for x in (f'{job}/out_render/revision_cruzada/firmas.json', f'{o}/revision_cruzada/firmas.json') if os.path.exists(x)), None)
    ev['rev_cruzada'] = (bool(firmas) and not fr, firmas or 'revision_cruzada/firmas.json', '; '.join(fr[:2]) or 'firmas.json con atribucion')
    ev['licencias'] = ('PUBLICAR: SÍ' in lee(f'{o}/licencias_estado.txt'), 'out/licencias_estado.txt', 'python3 fabrica/licencias.py')
    fp = faltan_publicar(d) if d else ['sin fase0.json']
    ev['titulo'] = (not fp, 'fase0.json:titulo_definitivo.evidencia', '; '.join(fp[:2]))
    yt = _j(f'{job}/publicacion/youtube.json') or {}
    ev['studio'] = (bool(yt.get('video_id')) and yt.get('visibilidad') in ('PÚBLICO', 'PROGRAMADO', 'PRIVADO'), 'publicacion/youtube.json', f'fase0.py studio {job} privada|publicar (requiere orden de Joaquín)')
    ms = mediciones(job); ev['mediciones'] = (bool(ms) and all(m['estado'] == 'ejecutada' for m in ms), 'mediciones/*.json', 'ver fase0.py mediciones')
    for k, sf, dirs, desc in HITOS:
        ok, evid, sig = ev[k]; x = ov.get(k) or {}
        est = x.get('estado') or ('comprobado' if ok else ('en curso' if k in ('studio', 'mediciones') and (yt or ms) else 'pendiente'))
        if x.get('estado') in ('bloqueado', 'no aplicable') and not str(x.get('motivo') or '').strip(): est = 'pendiente'   # sin motivo no vale
        res.append(dict(hito=k, descripcion=desc, subfase=f'{sf} {SUBFASES[sf]}', direcciones=[DIRECCIONES[n] for n in dirs.split(',')],
                        estado=est, evidencia=evid if (ok or est != 'pendiente') else '—', siguiente='' if est in ('comprobado', 'no aplicable') else sig,
                        motivo=x.get('motivo', '')))
    return res


def studio(job, accion):
    """Puerta ANTES de cualquier acción en YouTube Studio. No sube ni publica: decide y dice el siguiente paso. → (ok, líneas)"""
    d = _j(f'{job}/fase0.json'); L = []; f = []
    if accion not in ('privada', 'programar', 'publicar'): return False, ['acción ∈ privada|programar|publicar']
    if d is None: return False, [f'{job} sin fase0.json: no hay orden, versión ni título registrados']
    # 1) orden de Joaquín específica de ESTA acción y vigente para ESTE vídeo
    ord_ = [x for x in ((d.get('autorizacion') or {}).get('ordenes') or []) if x.get('accion') == accion and str(x.get('texto') or '').strip() and str(x.get('fecha') or '').strip()]
    if not ord_: f.append(f'orden: no hay orden registrada de Joaquín para «{accion}» (autorizacion.ordenes: accion, fecha, texto). Subida privada, programación y publicación requieren su orden expresa (roadmap §5)')
    # 2) versión aprobada = el máster que se va a subir
    va = d.get('version_aprobada') or {}; yt = _j(f'{job}/publicacion/youtube.json') or {}
    if not va.get('master_sha256'): f.append('version_aprobada.master_sha256 vacío: no consta qué versión se aprobó')
    else:
        ent = _j(f'{job}/out/entrega.json') or {}
        if ent.get('sha256') and ent['sha256'] != va['master_sha256']: f.append(f'el máster de la última entrega ({ent["sha256"][:12]}…) no es la versión aprobada ({va["master_sha256"][:12]}…)')
        if yt.get('master_sha256') and yt['master_sha256'] != va['master_sha256']: f.append('publicacion/youtube.json apunta a otro máster que la versión aprobada')
    # 3) paquete final
    o = f'{job}/out'
    lic = open(f'{o}/licencias_estado.txt', encoding='utf-8').read() if os.path.exists(f'{o}/licencias_estado.txt') else ''
    if 'PUBLICAR: SÍ' not in lic: f.append('out/licencias_estado.txt no dice PUBLICAR: SÍ')
    import glob
    for nom, ok_ in (('out/creditos_publicos.txt', os.path.exists(f'{o}/creditos_publicos.txt')), ('descripción (publicacion/descripcion_youtube.txt)', os.path.exists(f'{job}/publicacion/descripcion_youtube.txt')),
                     ('subtítulos .srt (publicacion/ u out/)', bool(glob.glob(f'{job}/publicacion/*.srt') + glob.glob(f'{o}/*.srt')) or bool(yt.get('srt')))):
        if not ok_: f.append(f'paquete incompleto: falta {nom}')
    mini = str((d.get('titulo_definitivo') or {}).get('miniatura') or '').split(' ')[0]
    if not mini or not any(os.path.exists(f'{job}/miniaturas/{mini}{e}') or os.path.exists(f'{job}/publicacion/miniatura_final_{mini}.jpg') for e in ('.jpg', '.png')):
        f.append(f'miniatura «{mini or "?"}»: no existe el archivo en miniaturas/ ni publicacion/')
    # 4) título con evidencia vigente
    f += faltan_publicar(d)
    # 5) revisión: render hecho + revisión cruzada que decide publicar
    try:
        import puertas as PU, revision_cruzada as RC
        if not PU.hay(job, 'render_hecho'): f.append('no hay render hecho de este episodio')
        fp_ = next((x for x in (f'{job}/out_render/revision_cruzada/firmas.json', f'{o}/revision_cruzada/firmas.json') if os.path.exists(x)), None)
        if not fp_: f.append('revisión cruzada: no hay firmas.json')
        else:
            v, why = RC.decide(fp_, f'{o}/licencias_estado.txt')
            if not v.startswith('PUBLICAR'): f.append(f'revisión cruzada: {v} — {why}')
            else: L.append(f'revisión cruzada: {v} (atribución: {json.load(open(fp_)).get("atribucion")})')
    except Exception as e: f.append(f'revisión cruzada no evaluable: {type(e).__name__}: {e}')
    # 6) estado del vídeo y siguiente paso (sin tocar nada)
    if accion == 'privada':
        if yt.get('video_id'): f.append(f'ya hay un vídeo subido ({yt["video_id"]}); no se sube otro: usa «publicar» sobre ese')
        else: L.append('siguiente: Studio (Chrome externo) → subir por la vía GitHub (rama out-<id>, fetch del blob + DataTransfer), Visibilidad Privado; copiar el ID del href de Studio; registrar en publicacion/youtube.json')
    else:
        if not yt.get('video_id'): f.append('no hay vídeo privado registrado (publicacion/youtube.json: video_id) sobre el que programar o publicar')
        else: L.append(f'vídeo identificado: {yt["video_id"]} · título actual «{yt.get("titulo")}» · visibilidad registrada {yt.get("visibilidad")}'); L.append('siguiente: abrir Studio del ID, verificar título/miniatura/versión y cambiar visibilidad solo a la acción ordenada')
    L.append('CONTROLA EL CÓDIGO: orden registrada, versión, paquete, título validado, revisión y licencias, vídeo identificado. '
             'DEPENDE DEL OPERADOR: que el vídeo abierto en Studio sea el del ID, subtítulos/pantalla final/etiquetas en el editor, y no ejecutar más que la acción ordenada.')
    return not f, f + L


def operacion(job, clave, proveedor, coste):
    """Gasto idempotente. → (estado, texto) con estado ∈ YA_HECHA|CUBIERTA|EXCEDE|SIN_AUTORIZACION. Registra la operación como iniciada."""
    fp = f'{job}/fase0.json'; d = _j(fp)
    if d is None: return 'SIN_AUTORIZACION', 'sin fase0.json'
    ops = d.setdefault('operaciones', {})
    if clave in ops and ops[clave].get('estado') in ('hecha', 'iniciada'):
        o = ops[clave]; return 'YA_HECHA', f'{clave} ya {o["estado"]} el {o.get("fecha")}: reutilizar «{o.get("resultado") or "pendiente de recoger"}» y verificar el archivo antes de proponer regenerar'
    est, txt = gasto(job, d, proveedor, coste)
    if est == 'CUBIERTA': ops[clave] = dict(proveedor=proveedor, coste=coste, estado='iniciada', fecha=_ahora(), resultado=''); _w(fp, d)
    return est, txt


def cerrar(job, clave, resultado):
    fp = f'{job}/fase0.json'; d = _j(fp); o = (d.get('operaciones') or {}).get(clave)
    if not o: return False
    o.update(estado='hecha', resultado=resultado, cerrada=_ahora()); _w(fp, d); return True


def lanzar(job, pid, artefacto, siguiente, sha=''):
    fp = f'{job}/fase0.json'; d = _j(fp); e = d.setdefault('estado', {}); ps = [p for p in e.setdefault('procesos', []) if p.get('id') != pid]
    ps.append(dict(id=pid, artefacto=artefacto, sha256=sha, recoger=siguiente, lanzado=_ahora(), estado='lanzado'))
    e['procesos'] = ps; e['situacion'] = 'proceso_ejecutandose'; e['ultima_accion'] = f'lanzado {pid}'; e['siguiente'] = f'recoger {pid}: {siguiente}'; _w(fp, d)


def recoger(job):
    """Para cada proceso 'lanzado': ¿existe y coincide el artefacto? Si sí lo marca 'recogido' (una sola vez) y da el siguiente comando; si no, dice qué falta.
    Idempotente: un proceso ya recogido no se vuelve a lanzar ni a recoger. NO reactiva nada por sí mismo."""
    fp = f'{job}/fase0.json'; d = _j(fp); out = []
    for p in (d.get('estado') or {}).get('procesos', []):
        if p.get('estado') == 'recogido': out.append(('YA_RECOGIDO', f"{p['id']}: ya recogido el {p.get('recogido_en')}; no se repite")); continue
        a = p.get('artefacto', '')
        if not a or not os.path.exists(a): out.append(('PENDIENTE', f"{p['id']}: aún no existe {a}; esperar o consultar la ejecución (no relanzar: duplicaría gasto)")); continue
        if p.get('sha256') and _sha(a) != p['sha256']: out.append(('CORRUPTO', f"{p['id']}: {a} no coincide con el sha256 esperado; investigar antes de continuar o regenerar")); continue
        p.update(estado='recogido', recogido_en=_ahora()); d['estado'].update(situacion='tarea_preparada', ultima_accion=f"recogido {p['id']}", siguiente=p.get('recoger', ''))
        out.append(('RECOGIDO', f"{p['id']}: artefacto verificado ({a}). Continuar: {p.get('recoger')}"))
    _w(fp, d); return out


def reactivar(job):
    """Texto autónomo para crear la tarea programada (create_trigger / send_later) que retoma el episodio en una sesión nueva."""
    return (f"Retoma el episodio {job} de la fábrica DocuVox (repo xvlerma/fabrica-documentales). Ejecuta `python3 fabrica/fase0.py recoger {job}` y luego "
            f"`python3 fabrica/fase0.py siguiente {job}`; verifica el artefacto indicado y continúa con el siguiente paso SIN repetir gasto, render ni subidas ya hechas "
            f"(`fase0.py operacion` devuelve YA_HECHA para lo ya gastado). Si hace falta una orden de Joaquín (subida privada, programar, publicar), detente y deja registrada la acción concreta pendiente.")


def _fecha(s):
    for fm in ('%Y-%m-%d %H:%M', '%Y-%m-%dT%H:%MZ', '%Y-%m-%d'):
        try: return datetime.datetime.strptime(s, fm)
        except Exception: pass
    return None


def mediciones(job, ahora=None):
    """48 h/7 d/28 d desde publicacion/youtube.json: fecha prevista ≠ tarea programada ≠ medición ejecutada."""
    yt = _j(f'{job}/publicacion/youtube.json') or {}; m = yt.get('mediciones') or {}; res = []; ahora = ahora or datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None)
    prog = (_j(f'{job}/fase0.json') or {}).get('mediciones_programadas') or {}
    for v in ('base', '48h', '7d', '28d'):
        prev = m.get(v) if v != 'base' else yt.get('publicado') or yt.get('subida')
        ej = os.path.exists(f'{job}/mediciones/{v}.json')
        pr = prog.get(v)
        if v == 'base' and not ej and not yt: continue
        fch = _fecha(str(prev or '')[:16].replace('T', ' ')) if prev else None
        est = 'ejecutada' if ej else ('programada' if pr else ('vencida_sin_ejecutar' if fch and fch < ahora else 'solo_fecha_prevista'))
        res.append(dict(ventana=v, fecha_prevista=prev, tarea_programada=pr, medicion=f'{job}/mediciones/{v}.json' if ej else None, estado=est))
    return res


def _salida(titulo, faltas):
    if faltas:
        print(f'{titulo}: INCOMPLETO'); [print('  ✗', x) for x in faltas]; sys.exit(1)
    print(f'{titulo}: OK')


def main():
    if len(sys.argv) < 2: sys.exit(__doc__)
    cmd = sys.argv[1]
    if cmd == 'accesos':
        ok, login, push, via = accesos(); print(f'GITHUB: {"OK" if ok and push else "SIN ACCESO"} · cuenta={login or "—"} · push={push} · vía: {via}')
        sys.exit(0 if ok and push else 1)
    if len(sys.argv) < 3: sys.exit(__doc__)
    if cmd == 'arranque':
        est, job = arranque(' '.join(sys.argv[2:]))
        print(f'{est}: {job}' + (' (creado fase0.json: sigue docs/FASE0.md; la voz y el casting están bloqueados hasta completarlo)' if est == 'NUEVO' else ''))
        if est == 'HISTORICO': print('  declarado histórico/reedición en jobs/_historicos.json: las puertas de fase 0 no se aplican a este trabajo')
        else: print(f'  siguiente: python3 fabrica/fase0.py hitos {job}')
        return
    job = sys.argv[2].rstrip('/'); fp = f'{job}/fase0.json'
    if cmd == 'iniciar':
        flag = next((a for a in sys.argv[3:] if a in ('--historico', '--reedicion')), None)
        if flag:
            motivo = ' '.join(a for a in sys.argv[3:] if not a.startswith('--')).strip()
            if not motivo: sys.exit(f'{flag} exige un motivo: fase0.py iniciar {job} {flag} "<motivo>"')
            hp = os.path.join(os.path.dirname(os.path.abspath(job)), '_historicos.json'); h = _j(hp) or {'jobs': {}}
            h['jobs'][os.path.basename(os.path.abspath(job))] = dict(tipo=flag[2:], motivo=motivo, fecha=_ahora()); _w(hp, h); print(f'registrado {flag[2:]}:', job); return
        if os.path.exists(fp): sys.exit(f'{fp} ya existe; no se sobrescribe')
        os.makedirs(job, exist_ok=True); _w(fp, plantilla()); print('creado', fp); return
    d = _j(fp)
    if d is None and _historicos(job) is None and cmd in ('voz', 'gasto', 'render', 'publicar', 'siguiente', 'studio', 'operacion', 'hitos', 'lanzar', 'recoger', 'cerrar', 'reactivar'):
        print(f'INCOMPLETO: {job} es un episodio NUEVO sin inicializar (sin fase0.json y no declarado histórico): `fase0.py iniciar {job}`'); sys.exit(1)
    if d is None and cmd == 'mediciones':
        for m in mediciones(job): print(f"{m['ventana']:5} prevista={m['fecha_prevista']} tarea={m['tarea_programada']} → {m['estado']}")
        return
    if d is None:
        print(f'AVISO: {job} no tiene fase0.json (episodio anterior a EJ21 o sin iniciar): ejecuta `fase0.py iniciar {job}`'); sys.exit(0 if cmd != 'siguiente' else 1)
    if cmd == 'voz':
        f = faltan_voz(d); ok, login, push, via = accesos()
        if not (ok and push): f.append(f'acceso a GitHub por API no confirmado en ESTA sesión ({via}); un resumen antiguo no sustituye la comprobación')
        _salida('PUERTA DE VOZ', f)
    elif cmd == 'gasto':
        est, txt = gasto(job, d, sys.argv[3], float(sys.argv[4])); print(f'{est}: {txt}'); sys.exit(0 if est == 'CUBIERTA' else 1)
    elif cmd == 'render': _salida('PUERTA DE RENDER (fase 0)', faltan_render(d))
    elif cmd == 'publicar': _salida('PUERTA DE PUBLICACIÓN (fase 0)', faltan_publicar(d))
    elif cmd == 'cobertura': _salida('COBERTURA 0.1–0.11 + 10 DIRECCIONES', faltan_cobertura(d))
    elif cmd == 'siguiente':
        e = d.get('estado') or {}
        if e.get('situacion') not in SITUACIONES: print('estado.situacion no definida; ∈', SITUACIONES); sys.exit(1)
        print(f"ÚLTIMA ACCIÓN: {e.get('ultima_accion')}\nSIGUIENTE: {e.get('siguiente')}\nSITUACIÓN: {e['situacion']}")
        for p in e.get('procesos', []): print(f"  proceso {p.get('id')} → recoger: {p.get('recoger')}")
    elif cmd == 'hitos':
        H = hitos(job)
        if '--json' in sys.argv: print(json.dumps(H, ensure_ascii=False, indent=1)); return
        for h in H: print(f"[{h['estado']:11}] {h['hito']:11} {h['subfase']:28} {', '.join(h['direcciones'])}\n              evid: {h['evidencia']}" + (f"\n              siguiente: {h['siguiente']}" if h['siguiente'] else ''))
    elif cmd == 'studio':
        ok, L = studio(job, sys.argv[3]); print('STUDIO: ' + ('AUTORIZADO ' + sys.argv[3] if ok else 'DETENIDO')); [print(('  ✗ ' if not ok and i < len(L) - 2 else '  · ') + x) for i, x in enumerate(L)]; sys.exit(0 if ok else 1)
    elif cmd == 'operacion':
        est, txt = operacion(job, sys.argv[3], sys.argv[4], float(sys.argv[5])); print(f'{est}: {txt}'); sys.exit(0 if est in ('CUBIERTA', 'YA_HECHA') else 1)
    elif cmd == 'cerrar': sys.exit(0 if cerrar(job, sys.argv[3], sys.argv[4]) else 1)
    elif cmd == 'lanzar': lanzar(job, sys.argv[3], sys.argv[4], sys.argv[5], sys.argv[6] if len(sys.argv) > 6 else ''); print('anotado')
    elif cmd == 'recoger':
        R = recoger(job); [print(f'{e}: {t}') for e, t in R]; sys.exit(0 if all(e in ('RECOGIDO', 'YA_RECOGIDO') for e, _ in R) else 1)
    elif cmd == 'reactivar': print(reactivar(job))
    elif cmd == 'mediciones':
        for m in mediciones(job): print(f"{m['ventana']:5} prevista={m['fecha_prevista']} tarea={m['tarea_programada']} → {m['estado']}")
    else: sys.exit(__doc__)


if __name__ == '__main__':
    main()
