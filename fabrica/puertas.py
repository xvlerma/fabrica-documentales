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


def faltan_recursos(job_dir):
    f = []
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


def marca(job_dir, nombre, on=True):
    d = f'{job_dir}/out'; os.makedirs(d, exist_ok=True); p = f'{d}/.{nombre}'
    if on: open(p, 'w').write('ok\n')
    elif os.path.exists(p): os.remove(p)


def hay(job_dir, nombre): return os.path.exists(f'{job_dir}/out/.{nombre}')


def exige(job_dir, job, fase):
    """Llamada desde engine.run. Lanza SystemExit si se salta el orden."""
    if fase == 'casting' and not hay(job_dir, 'recursos_ok'):
        raise SystemExit('ORDEN: no se hace casting antes de generar y obtener TODOS los recursos. '
                         f'Ejecuta: python3 fabrica/puertas.py recursos {job_dir}')
    if fase == 'render':
        for m, txt in (('recursos_ok', 'recursos'), ('casting_ok', 'casting'), ('revision_ok', 'revision.py')):
            if not hay(job_dir, m):
                raise SystemExit(f'ORDEN: no se renderiza sin pasar antes por {txt}. Orden: recursos -> casting -> revisión -> UN render.')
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
