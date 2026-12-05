#!/usr/bin/env python3
"""Integración (EJ16): después de un casting REAL de jobs/ej15c en Actions, comprueba que el motor produce el mismo montaje que el de referencia.
uso: regresion_integracion.py jobs/ej15c/out [--informe ruta]   (desde la raíz del repo; requiere haber ejecutado engine.py con stage=cast)"""
import json, os, subprocess, sys
out = sys.argv[1].rstrip('/'); R = []
def chk(cid, tit, ok, det): R.append((cid, tit, bool(ok), det))
E = json.load(open(f'{out}/edl.json')); F = json.load(open('tests/regresion/fixtures/ej15c_edl.json'))
chk('I01', 'El casting termina y concede .casting_ok', os.path.exists(f'{out}/.casting_ok'), 'marca presente' if os.path.exists(f'{out}/.casting_ok') else 'sin marca')
chk('I02', 'Mismo número de planos que la referencia', len(E) == len(F), f'{len(E)} frente a {len(F)}')
dt = max((abs(a['t'] - b['t']) for a, b in zip(E, F)), default=99); dd = max((abs(a['d'] - b['d']) for a, b in zip(E, F)), default=99)
peor = sorted(((abs(a['t'] - b['t']) + abs(a['d'] - b['d']), i, a['t'], b['t'], a['d'], b['d']) for i, (a, b) in enumerate(zip(E, F))), reverse=True)[:3]
chk('I03', 'Anclas y sincronía: tiempos del montaje iguales a la referencia (tolerancia 0,15 s; salto observado entre ejecuciones ≤0,12 s)', dt < .15 and dd < .15, f'desvío máximo de inicio {dt:.3f} s, de duración {dd:.3f} s; peores planos (i, t_run, t_ref, d_run, d_ref): ' + '; '.join(f'{i}: {a:.2f} {b:.2f} {c:.2f} {d:.2f}' for _, i, a, b, c, d in peor))
try:
    P = json.load(open(f'{out}/plan_montaje.json')); sin = P.get('sin_ancla') or P.get('incidencias') or []
    chk('I04', 'Plan de anclas: todos los planos con ancla colocados', not sin, f'{len(sin)} sin ancla')
except Exception as e: chk('I04', 'Plan de anclas legible', False, str(e))
p = subprocess.run([sys.executable, 'fabrica/revision.py', os.path.dirname(out), f'{out}/edl.json'], capture_output=True, text=True)
chk('I05', 'Revisión global del montaje generado: OK', p.returncode == 0, p.stdout.strip().splitlines()[-1][:140])
bad = [r for r in R if not r[2]]
L = ['INTEGRACIÓN (casting real de ej15c en Actions)', ''] + [f'{"PASA " if r[2] else "FALLA"} {r[0]} {r[1]}\n        {r[3]}' for r in R] + ['', f'RESUMEN: {len(R)-len(bad)}/{len(R)}']
print('\n'.join(L))
if '--informe' in sys.argv: open(sys.argv[sys.argv.index('--informe') + 1], 'w').write('\n'.join(L) + '\n')
sys.exit(1 if bad else 0)
