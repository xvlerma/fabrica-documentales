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

Salida 0 = puede seguir; 1 = incompleto (lista de lo que falta). Un job SIN fase0.json solo recibe AVISO (jobs anteriores a EJ21).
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
        'autorizacion': {'proveedores': {}, 'publicacion': ''},
        'revision_cruzada': {'atribucion': '', 'detalle': ''},
        'audio': {'escucha': '', 'alcance': ''},
        'titulo_definitivo': {'titulo': '', 'miniatura': '', 'evidencia': {'fuente': '', 'fecha': '', 'resumen': ''}, 'vigencia': ''},
        'subfases': {k: {'responsable': '', 'decision': '', 'evidencia': '', 'estado': 'pendiente', 'siguiente': ''} for k in SUBFASES},
        'direcciones': {k: {'decision': '', 'evidencia': '', 'fecha': '', 'revisor_real': ''} for k in DIRECCIONES},
        'estado': {'ultima_accion': '', 'siguiente': '', 'procesos': [], 'situacion': ''}}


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


def chequea(job_dir, fase):
    """Para llamar desde puertas.exige. Lista de faltas; [] si no hay fase0.json (jobs previos a EJ21)."""
    d = _j(f'{job_dir}/fase0.json')
    if d is None: return []
    return {'voz': faltan_voz, 'render': faltan_render, 'publicar': faltan_publicar, 'cobertura': faltan_cobertura}[fase](d)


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
    job = sys.argv[2].rstrip('/'); fp = f'{job}/fase0.json'
    if cmd == 'iniciar':
        if os.path.exists(fp): sys.exit(f'{fp} ya existe; no se sobrescribe')
        json.dump(plantilla(), open(fp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print('creado', fp); return
    d = _j(fp)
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
    else: sys.exit(__doc__)


if __name__ == '__main__':
    main()
