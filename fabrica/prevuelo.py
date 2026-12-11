#!/usr/bin/env python3
"""Pre-vuelo (Ej15, rama de prueba): dos comprobaciones baratas ANTES de gastar render de imagen.

1) tarjetas: cada tarjeta que pide el job existe en el cards.py de ESTA versión del motor (la que ejecuta Actions).
   Falla pronto indicando unidad, toma y frase ancla. No renderiza nada.
2) audio: si el encargo exige conservar una locución (`"locucion_fija": {"ref": "<job.json de referencia>"}`), reconstruye la línea de
   tiempo de las unidades de voz con las mismas reglas del motor (pausas N/R/P, tarjetas T, pausa de 0,9 s antes de R/P) y la compara
   con la de la referencia. Informa del PRIMER punto donde aparece el desfase. No decodifica audio: las duraciones de voz son las mismas
   en ambos montajes, así que solo cuentan las pausas y huecos que cada montaje añade entre voces.

    python3 fabrica/prevuelo.py tarjetas jobs/<id>
    python3 fabrica/prevuelo.py audio jobs/<id> [--ref jobs/x/job.json] [--tol 0.15]
Sale con código 1 si falla.  engine.py las llama al arrancar (no en casting para audio).
"""
import json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def _tipos_disponibles():
    import cards
    return set(cards.KIND)


def tarjetas(job):
    """Devuelve lista de problemas [(unidad, toma, tipo, ancla)]. Tarjetas de tomas y de unidades T/M."""
    kinds = _tipos_disponibles(); malos = []
    for i, u in enumerate(job['units']):
        if isinstance(u.get('card'), dict):  # unidad T con tarjeta propia
            t = u['card'].get('type')
            if t not in kinds: malos.append((i, 'tarjeta de unidad %s' % u.get('k'), t, u.get('text', '')[:40]))
        for j, sh in enumerate(u.get('shots') or []):
            c = sh.get('card') if isinstance(sh, dict) else None
            if isinstance(c, dict) and c.get('type') not in kinds:
                malos.append((i, f'toma {j}', c.get('type'), sh.get('at', '')))
    return malos, sorted(kinds)


def _gaps(job):
    A = job.get('audio', {})
    return A.get('gap_n', 1.6), A.get('gap_q', 1.1)


def _huecos(job):
    """Para cada unidad de voz (clave = nombre del mp3): tiempo acumulado NO de voz antes de ella (pausas + T + M + S)."""
    gn, gq = _gaps(job); U = job['units']; acum = 0.0; res = []; prev = None
    for i, u in enumerate(U):
        k = u['k']
        if k in ('N', 'P', 'R'):
            clave = os.path.basename(u.get('url', '')) or f'u{i}'
            res.append(dict(i=i, clave=clave, k=k, antes=acum, prev=prev))
            nxt = U[i + 1]['k'] if i + 1 < len(U) else None
            gap = u.get('gap', gn if k == 'N' else gq)
            if nxt in ('R', 'P'): gap = 0.9
            acum += gap; prev = dict(i=i, k=k, gap=gap, nxt=nxt)
        elif k == 'T':
            acum += u.get('secs', 4.5)  # (si la T lleva voz propia, su duración es la misma en ambos montajes)
        elif k == 'M': acum += u.get('secs', 0)
        elif k == 'S': acum += 1.2
    return res


def audio(job, ref, tol=0.15):
    a, b = _huecos(ref), _huecos(job)
    ra = {x['clave']: x for x in a}; comunes = [x for x in b if x['clave'] in ra]
    if not comunes: return None, 'ninguna voz en común con la referencia'
    base_a = ra[comunes[0]['clave']]['antes']; base_b = comunes[0]['antes']; primero = None; maxd = 0
    for x in comunes:
        d = (x['antes'] - base_b) - (ra[x['clave']]['antes'] - base_a)
        maxd = max(maxd, abs(d))
        if abs(d) > tol and primero is None: primero = dict(x, desfase=d)
    return primero, maxd


def main():
    cmd, jd = sys.argv[1], sys.argv[2]; job = json.load(open(f'{jd}/job.json')); rc = 0
    if cmd == 'tarjetas':
        malos, kinds = tarjetas(job)
        for i, t, ty, at in malos: print(f'✗ tarjeta «{ty}» no existe en este motor: unidad {i}, {t}, frase «{at}»')
        print('tipos disponibles:', ', '.join(kinds)); rc = 1 if malos else 0
        if not malos: print('TARJETAS: todas las que pide el job existen')
    elif cmd == 'recordatorio':  # recordatorio de suscripción: posición, solapes, separación y locución (estimado, sin audio del montaje)
        import recordatorio as R
        if not R.conf(job): print('RECORDATORIO: no activado en este job'); return 0
        estricto = '--render' in sys.argv
        med, b, a, D = R.estimado(job, [u for u in job['units'] if not u.get('recordatorio')], jd, estricto)
        for x in med: print(f'  recordatorio «{x["id"]}»: {x["t"]:.0f} s de {D:.0f} s ({x["t"]/D*100:.0f} %) · locución {"sí" if x["locucion"] else "NO"} · clip {"PROVISIONAL" if x["provisional"] else "final"}')
        for x in b: print('✗', x)
        for x in a: print('·', x)
        rc = 1 if b else 0; print('RECORDATORIO:', 'BLOQUEA' if b else 'correcto')
    elif cmd == 'audio':
        lf = job.get('locucion_fija'); ref_p = (sys.argv[sys.argv.index('--ref') + 1] if '--ref' in sys.argv else (lf or {}).get('ref'))
        tol = float(sys.argv[sys.argv.index('--tol') + 1]) if '--tol' in sys.argv else (lf or {}).get('tol', 0.15)
        if not ref_p: print('sin locucion_fija ni --ref: nada que comprobar'); return 0
        p, m = audio(job, json.load(open(ref_p)), tol)
        if p is None and isinstance(m, str): print('✗', m); rc = 1
        elif p is None: print(f'AUDIO: la locución cae en los mismos puntos que la referencia (máx. {m:.2f} s, tolerancia {tol} s)')
        else:
            pv = p['prev'] or {}
            print(f'✗ AUDIO: primer desfase en la voz de la unidad {p["i"]} ({p["clave"]}): {p["desfase"]:+.2f} s respecto de la referencia (tolerancia {tol} s).')
            print(f'  Causa probable: la unidad anterior de voz (u{pv.get("i")}, tipo {pv.get("k")}) deja una pausa de {pv.get("gap")} s porque la siguiente unidad es «{pv.get("nxt")}».')
            print('  Las pausas de 0,9 s solo se aplican si la unidad siguiente es R o P; una cama B/M/S intercalada cambia la pausa.')
            rc = 1
    return rc


def exige(job_dir, job, audio_tambien=True):
    """Para engine.run: aborta pronto con SystemExit si algo falla."""
    malos, _ = tarjetas(job)
    if malos:
        det = '; '.join(f'«{ty}» en unidad {i}, {t}, frase «{at}»' for i, t, ty, at in malos)
        raise SystemExit(f'PRE-VUELO tarjetas: este motor no tiene {len(malos)} tarjeta(s) que pide el job: {det}')
    if audio_tambien:  # recordatorio de suscripción: en el render exige locución y diseño final (en casting solo avisa)
        import recordatorio as R
        if R.conf(job):
            _, b, _, _ = R.estimado(job, [u for u in job['units'] if not u.get('recordatorio')], job_dir, True)
            if b: raise SystemExit('PRE-VUELO recordatorio de suscripción: ' + '; '.join(b))
    lf = job.get('locucion_fija')
    if lf and audio_tambien:
        p, m = audio(job, json.load(open(lf['ref'])), lf.get('tol', 0.15))
        if isinstance(m, str): raise SystemExit('PRE-VUELO audio: ' + m)
        if p: raise SystemExit(f'PRE-VUELO audio: primer desfase en la unidad {p["i"]} ({p["clave"]}): {p["desfase"]:+.2f} s (tolerancia {lf.get("tol", 0.15)} s)')


if __name__ == '__main__': sys.exit(main())
