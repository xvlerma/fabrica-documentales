#!/usr/bin/env python3
"""Puertas de orden lineal (órdenes del creador, 2-12-2026). Imposible saltárselas desde engine.py.

Orden: RECURSOS -> CASTING -> REVISIÓN -> UN ÚNICO RENDER.

    python3 fabrica/puertas.py recursos jobs/<id>   # comprueba que TODOS los recursos existen; crea out/.recursos_ok
    python3 fabrica/puertas.py revision jobs/<id>   # revision.py + coherencia ya pasadas; crea out/.revision_ok (lo hace revision.py solo)
    python3 fabrica/puertas.py estado jobs/<id>

Marcas en out/: .recursos_ok -> .casting_ok (lo escribe engine al terminar el casting)
-> .revision_ok -> .render_hecho (lo escribe engine tras el render). Un segundo render exige
"permitir_rerender": "<motivo>" en job.json.
"""
import json, os, sys


def _j(p):
    return json.load(open(p)) if os.path.exists(p) else {}


_TEMPORAL = None


def urls_temporales(job):
    """Lista [(ruta_en_el_job, url_recortada)] de URLs firmadas o caducables dentro de job.json. EJ16 (recursos permanentes): un job solo
    puede apuntar a archivos del repositorio o a fuentes estables con ficha; una URL firmada (ElevenLabs, Figma/Weave, S3, CDN con
    Expires/Signature/token) caduca y deja el episodio irreproducible. Las voces van como jobs/<id>/voces/vNN.mp3 (fabrica/voces.py)."""
    import re
    global _TEMPORAL
    if _TEMPORAL is None:
        _TEMPORAL = re.compile(r'(X-Amz-|[?&](Signature|Expires|token|sig|se|sv|sp)=|elevenlabsusercontent|s3-alpha-sig\.figma|Key-Pair-Id)', re.I)
    res = []
    def rec(o, p):
        if isinstance(o, dict): [rec(v, f'{p}/{k}') for k, v in o.items()]
        elif isinstance(o, list): [rec(v, f'{p}/{i}') for i, v in enumerate(o)]
        elif isinstance(o, str) and re.match(r'https?://', o) and _TEMPORAL.search(o): res.append((p, o[:100]))
    rec(job, '')
    return res


def faltan_recursos(job_dir):
    f = []
    for ruta, u in urls_temporales(_j(f'{job_dir}/job.json'))[:20]:
        f.append(f'URL temporal en job.json ({ruta}): {u}… → descarga el recurso al repositorio y guarda su ficha (fuente, licencia)')
    for i in _j(f'{job_dir}/aprompts.json'):
        rutas = [f'{job_dir}/ai_free/{i}.jpg', f'{job_dir}/ai_free/{i}.png', _j(f'{job_dir}/recursos.json').get('ai', {}).get(i, '')]
        if not any(r and os.path.exists(r) for r in rutas): f.append(f'imagen IA {i}')
    for i in _j(f'{job_dir}/video_planos.json'):
        if not os.path.exists(f'{job_dir}/video_ia/{i}.mp4'): f.append(f'clip de vídeo IA {i}')
    for i in _j(f'{job_dir}/anim_planos.json'):
        if not os.path.exists(f'{job_dir}/anim/{i}.mp4'): f.append(f'animación {i}')
    if os.path.exists(f'{job_dir}/auditoria_visual.json') or os.path.exists(f'{job_dir}/ai_free_cuarentena'):
        import subprocess, sys
        if subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'auditor_visual.py'), 'verificar', job_dir], capture_output=True).returncode: f.append('auditoria visual: hay imagenes sin auditar/rechazadas/revisables (auditor_visual.py verificar)')
    p = f'{job_dir}/pendientes_ai.txt'
    if os.path.exists(p) and open(p).read().strip(): f.append('pendientes_ai.txt no está vacío')
    return f


def marca(job_dir, nombre, on=True, datos=None):
    """Crea/quita la marca. `datos` (dict) se guarda dentro: la aprobación de revisión lleva alcance y huella del montaje."""
    d = f'{job_dir}/out'; os.makedirs(d, exist_ok=True); p = f'{d}/.{nombre}'
    if on: open(p, 'w').write(json.dumps(datos, ensure_ascii=False, indent=1) + '\n' if datos else 'ok\n')
    elif os.path.exists(p): os.remove(p)


def lee_marca(job_dir, nombre):
    p = f'{job_dir}/out/.{nombre}'
    if not os.path.exists(p): return None
    t = open(p).read().strip()
    try: return json.loads(t)
    except Exception: return {'alcance': 'sin_huella', 'texto': t}


def hay(job_dir, nombre): return os.path.exists(f'{job_dir}/out/.{nombre}')


def revision_vigente(job_dir, edl):
    """(ok, motivo). La aprobación solo vale si es GLOBAL y su huella coincide con el montaje y los recursos que se van a renderizar.
    Una marca antigua sin huella, una parcial, o un montaje/recurso/subtítulo/evidencia cambiados después, la invalidan."""
    m = lee_marca(job_dir, 'revision_ok')
    if m is None: return False, 'no hay aprobación de revisión'
    if m.get('alcance') != 'global': return False, f"la aprobación no es global (alcance: {m.get('alcance')}); repite revision.py sin --desde/--hasta"
    import revision as REV
    h = REV.huella_montaje(job_dir, edl)['huella']
    if m.get('huella') != h:
        return False, ('la aprobación corresponde a otro montaje o a otros recursos/subtítulos/evidencias '
                       f"(aprobado {str(m.get('huella'))[:12]}…, actual {h[:12]}…); repite revision.py")
    return True, ''


def exige(job_dir, job, fase, edl=None):
    """Llamada desde engine.run. Lanza SystemExit si se salta el orden. Con `edl`, comprueba que la revisión corresponde a ese montaje."""
    if fase in ('casting', 'render'):
        import fase0 as F0   # EJ21: la duración justificada y el presupuesto se comprueban antes de seguir (solo si el job tiene fase0.json)
        faltas = F0.chequea(job_dir, 'voz') + (F0.chequea(job_dir, 'render') if fase == 'render' else [])
        if faltas: raise SystemExit('FASE 0 incompleta (fabrica/fase0.py): ' + '; '.join(faltas[:6]))
    if fase == 'casting' and not hay(job_dir, 'recursos_ok'):
        raise SystemExit('ORDEN: no se hace casting antes de generar y obtener TODOS los recursos. '
                         f'Ejecuta: python3 fabrica/puertas.py recursos {job_dir}')
    if fase == 'render':
        for m, txt in (('recursos_ok', 'recursos'), ('casting_ok', 'casting'), ('revision_ok', 'revision.py')):
            if not hay(job_dir, m):
                raise SystemExit(f'ORDEN: no se renderiza sin pasar antes por {txt}. Orden: recursos -> casting -> revisión -> UN render.')
        if edl is not None:
            ok, motivo = revision_vigente(job_dir, edl)
            if not ok: raise SystemExit(f'ORDEN: revisión no vigente: {motivo}.')
        if hay(job_dir, 'render_hecho') and not job.get('permitir_rerender'):
            raise SystemExit('ORDEN: ya hay un render hecho. Solo se renderiza UNA vez. Para repetir, pon en job.json '
                             '"permitir_rerender": "<motivo>" y anótalo en el historial.')


def main():
    cmd, job = sys.argv[1], sys.argv[2].rstrip('/')
    if cmd == 'recursos':
        f = faltan_recursos(job)
        if f:
            print('FALTAN RECURSOS (no se puede hacer casting):'); [print('  ✗', x) for x in f[:60]]
            if len(f) > 60: print(f'  … y {len(f)-60} más')
            marca(job, 'recursos_ok', False); sys.exit(1)
        marca(job, 'recursos_ok'); print('RECURSOS: completos. Se puede hacer el casting.')
    elif cmd == 'estado':
        for m in ('recursos_ok', 'casting_ok', 'revision_ok', 'render_hecho'): print(f'{m:14}', 'sí' if hay(job, m) else 'no')
    else:
        sys.exit('uso: puertas.py recursos|estado jobs/<id>')


if __name__ == '__main__':
    main()
