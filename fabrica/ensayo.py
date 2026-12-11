#!/usr/bin/env python3
"""EJ18-D · Ensayo local del montaje ANTES de lanzar el casting en Actions.

En EJ18-B hicieron falta seis castings: cada ejecución en Actions descubría un defecto distinto (auditoría sin registrar,
repeticiones, planos largos, legibilidad, marcas perdidas). Este ensayo corre en local, en segundos y sin red, las
mismas comprobaciones deterministas con alineación proporcional (whisper solo está en Actions):

    python3 fabrica/ensayo.py jobs/<id>

Comprueba: puerta de recursos, pre-vuelo de tarjetas, repeticiones (la misma regla que bloquea el render), planos largos o
cortos, rótulos que el motor retiraría, evidencia de rótulos, respiros y nivel de música (ducking). Devuelve 1 si algo
bloquearía el casting o el render. Los tiempos son aproximados (±1 s): la sincronía fina la da el casting real."""
import copy, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def main(job_dir):
    import engine as E, revision as REV, puertas as PU, prevuelo as PV
    job = json.load(open(f'{job_dir}/job.json')); job = copy.deepcopy(job); job['stage'] = 'cast'; job['align'] = False; job['dir'] = job_dir
    import recordatorio as REC
    U, rec_ap, rec_av = REC.insertar(job, job['units'], job_dir); job['units'] = U; bloq, avis = [], list(rec_av)
    bloq += [f'recursos: {x}' for x in PU.faltan_recursos(job_dir)]
    malos, _ = PV.tarjetas(job); bloq += [f'tarjeta inexistente: {m}' for m in malos]
    A = E.build_audio(job, U)
    E.align_audio(job, U, A, job_dir, '/tmp/ensayo_out') if os.makedirs('/tmp/ensayo_out', exist_ok=True) is None else None
    shots = E.build_edl_sync(job, U, A)
    rep = REV.repeticiones([dict(t=x['t'], spec=x['spec']) for x in shots])
    bloq += [f'plano {i} repite el {j} (t={t:.0f}s): {m}' for j, i, t, m in rep]
    bloq += [f'unidad de voz {i} sin planos: el motor pondría una tarjeta de título del canal' for i, u in enumerate(U) if u['k'] == 'N' and not u.get('shots') and not u.get('recordatorio')]
    bloq += [x for x in E.SYNC if 'título dentro' in x]; avis += [x for x in E.SYNC if 'título dentro' not in x]
    for n, s in enumerate(shots):
        if s['d'] < 0.6: bloq.append(f'plano {n} dura {s["d"]:.2f} s (<0,6)')
        if s['d'] > 14 and 'card' not in s['spec'] and not s['spec'].get('sync') and not s['spec'].get('recordatorio'): bloq.append(f'plano {n} dura {s["d"]:.1f} s (>14) [{(s["spec"].get("image") or s["spec"].get("ai") or s["spec"].get("file") or "")[-40:]}]')
    E_ = [dict(n=k, t=x['t'], d=x['d'], unit=x['unit'], heard=x.get('heard', ''), spec=x['spec']) for k, x in enumerate(shots)]
    bloq += [f'auditoría: {x}' for x in REV.auditoria(E_)]
    con_lt = [s for s in shots if s['spec'].get('lt')]
    if con_lt and not os.path.exists(f'{job_dir}/rotulos_evidencia.json'): bloq.append(f'{len(con_lt)} rótulos sin rotulos_evidencia.json')
    if REC.conf(job):
        rb, ra = REC.escribe('/tmp/ensayo_out', A, job, A['end'] + 3); bloq += [f'recordatorio: {x}' for x in rb]; avis += [f'recordatorio: {x}' for x in ra]
        for x in A.get('recordatorios', []): print(f'  RECORDATORIO «{x["id"]}» ({x["version"]}): {x["t"]:.0f} s ({x["t"]/60:.1f} min de {(A["end"]+3)/60:.1f}) · {x["d"]:.1f} s · plano {x["plano"]}')
    E.mix_audio(A, [], '/tmp/ensayo_out/mezcla.wav')
    m = E.MEZCLA
    if not A.get('duck'): avis.append('sin "duck" en audio: la música irá a nivel fijo (en EJ18-B resultó inaudible)')
    if not A.get('respiros'): avis.append('ningún respiro sin voz (unidades M): riesgo de efecto «metralleta»')
    print(f'ENSAYO {job_dir}: {len(shots)} planos · {A["end"]/60:.1f} min · respiros {len(A.get("respiros", []))} · mezcla {m}')
    for b in bloq: print('  ✗', b)
    for a in avis: print('  ·', a)
    print('RESULTADO:', 'BLOQUEA (corrige antes de lanzar el casting)' if bloq else 'listo para el casting en Actions')
    return 1 if bloq else 0


if __name__ == '__main__': sys.exit(main(sys.argv[1].rstrip('/')))
