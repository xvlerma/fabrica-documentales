#!/usr/bin/env python3
"""Planificador de anclas: coloca cada plano en la frase que lo justifica, sin tocar el job a mano.

Se activa con "anclas": {...} en job.json (opcional: "reordenar": true, "alias": {"William the Silent": "Orange"}, "unidades": [..]).
Lo llama engine.run() después de alinear la voz y antes de montar. NO contiene nada de ningún episodio.

Qué hace, por cada unidad de narración con planos:
  1. Busca en las palabras de ESA unidad (align.json) la frase que justifica cada plano, por este orden de evidencia:
       · rótulo (lt[0]): la persona o lugar nombrado
       · cifra de una tarjeta de contador/lista (to/value) dicha en palabras («diecisiete», «mil quinientos noventa y ocho»)
       · nombre propio del recurso (consulta de la foto), probando prefijos cada vez más cortos y coincidencia aproximada
         («Theodor de Bry» ~ «Teodoro de Bry», «Frankfurt» ~ «Fráncfort»)
       · alias declarado en el job (nombre del recurso en otro idioma → palabra de la narración)
     Un plano que ya trae "at" a mano se respeta (no se toca).
  2. Resuelve conflictos: un plano por palabra y anclas separadas al menos min_shot; el segundo queda sin ancla (y se informa).
  3. Reordena (si "reordenar") los planos de la unidad según el orden en que la narración los nombra, y reparte los planos SIN ancla
     en los huecos entre anclas de modo que ningún hueco largo quede sin plano. Es solo reorden dentro de la unidad.
  4. Escribe out/plan_montaje.json: por plano, evidencia, frase ancla, palabra y tiempo, y los que se quedaron sin ancla (incidencias).
Lo que el planificador NO puede saber: si el recurso enseña de verdad lo que dice la frase. Eso sigue en el casting y en las hojas cast_NN.
"""
import json, os, re, copy

GENERICAS = {'retrato', 'portrait', 'engraving', 'grabado', 'map', 'mapa', 'painting', 'siglo', 'century', 'oleo', 'lienzo', 'codex',
             'photo', 'foto', 'vista', 'view', 'ruinas', 'ruins', 'the', 'de', 'del', 'la', 'las', 'el', 'los', 'y', 'am', 'of', 'and'}
UN = ['cero', 'uno', 'dos', 'tres', 'cuatro', 'cinco', 'seis', 'siete', 'ocho', 'nueve', 'diez', 'once', 'doce', 'trece', 'catorce', 'quince',
      'dieciséis', 'diecisiete', 'dieciocho', 'diecinueve', 'veinte', 'veintiuno', 'veintidós', 'veintitrés', 'veinticuatro', 'veinticinco',
      'veintiséis', 'veintisiete', 'veintiocho', 'veintinueve']
DEC = {3: 'treinta', 4: 'cuarenta', 5: 'cincuenta', 6: 'sesenta', 7: 'setenta', 8: 'ochenta', 9: 'noventa'}
CEN = {1: 'ciento', 2: 'doscientos', 3: 'trescientos', 4: 'cuatrocientos', 5: 'quinientos', 6: 'seiscientos', 7: 'setecientos', 8: 'ochocientos', 9: 'novecientos'}


def num_es(n):
    """Número en palabras como lo locuta el narrador (hasta 9999). 1598 → «mil quinientos noventa y ocho»."""
    n = int(n)
    if n < 30: return UN[n]
    if n < 100: return DEC[n // 10] + ('' if n % 10 == 0 else ' y ' + UN[n % 10])
    if n == 100: return 'cien'
    if n < 1000: return CEN[n // 100] + ('' if n % 100 == 0 else ' ' + num_es(n % 100))
    m = n // 1000; r = n % 1000
    return ('mil' if m == 1 else num_es(m) + ' mil') + ('' if r == 0 else ' ' + num_es(r))


def _tok(AL, t): return [n for _, n in AL.tokens(t)]


def _nombre_recurso(sp):
    for k in ('photo', 'video', 'anim'):
        v = sp.get(k)
        if isinstance(v, str) and '/' not in v and '.' not in v[-5:]: return v
    return None


def candidatos(AL, sp, alias, words):
    """[(peso, frase_a_buscar, evidencia)] por orden de preferencia. `words`: palabras de la unidad."""
    cs = []
    lt = sp.get('lt')
    if lt and lt[0]:
        toks = lt[0].split()
        for L in range(len(toks), 0, -1):
            fr = ' '.join(toks[:L])
            if L == 1 and (len(toks[0]) < 5 or toks[0].lower() in GENERICAS): continue
            cs.append((9 - (len(toks) - L), fr, 'rótulo'))
    c = sp.get('card') or {}
    if c.get('type') in ('counter', 'list') and ('to' in c or 'value' in c):
        try:
            v = int(c.get('to', c.get('value')))
            cs.append((9, num_es(v), 'cifra'))
            if 1000 <= v <= 2100:
                cs.append((8, num_es(v), 'cifra'))
        except Exception: pass
    if c.get('type') == 'counter' and c.get('label'):
        for t in re.findall(r'[A-ZÁÉÍÓÚÑ][\wáéíóúñ]{3,}', c['label']): cs.append((3, t, 'etiqueta'))
    if c.get('type') == 'map':
        for p in (c.get('points') or []): cs.append((6, p.get('name', ''), 'lugar del mapa'))
        if c.get('title'):
            for t in re.findall(r'[\wáéíóúñ]{6,}', c['title']): cs.append((2, t, 'título de tarjeta'))
    res = _nombre_recurso(sp)
    if res:
        for a, b in (alias or {}).items():
            if _norm(AL, a) in _norm(AL, res): cs.append((7, b, 'alias'))
        toks = [t for t in re.findall(r"[\wáéíóúñÁÉÍÓÚÑ]+", res)]
        propios = [t for t in toks if t[:1].isupper() or t.lower() in ('de', 'del', 'la', 'las', 'am')]
        # prefijos de nombres propios: «Theodor de Bry engraving America» → «Theodor de Bry»
        seq = []
        for t in toks:
            if t[:1].isupper() or (seq and t.lower() in ('de', 'del', 'la', 'las', 'am')): seq.append(t)
            else: break
        while seq and seq[-1].lower() in ('de', 'del', 'la', 'las', 'am'): seq.pop()
        for L in range(len(seq), 0, -1):
            fr = ' '.join(seq[:L])
            if L == 1 and len(seq[0]) < 4: continue
            cs.append((5 - (len(seq) - L) * 0.5, fr, 'nombre del recurso'))
    return cs


def _norm(AL, s): return ' '.join(_tok(AL, s))


def busca(AL, words, frase, desde=0):
    """Índice de palabra donde la narración dice `frase` (exacto o aproximado, vía AL.find) o None."""
    if not _tok(AL, frase): return None
    k = AL.find(words, frase, desde)
    return k


def planifica(job, U, A, out_dir, AL, log=print):
    cfg = job.get('anclas')
    if not cfg: return None
    if cfg is True: cfg = {}
    reord = cfg.get('reordenar', False); alias = cfg.get('alias', {}); min_shot = job.get('min_shot', 1.6)
    solo = set(cfg.get('unidades') or [])
    W = A.get('words', {}); filas = []; incid = []
    for e in A['tl']:
        i = e['i']; u = U[i]; shots = u.get('shots')
        if not shots or i not in W or (solo and i not in solo): continue
        words = W[i]['words']; off = W[i]['off']
        info = []
        pos = {}
        for m, s in enumerate(shots):
            d = dict(m=m, spec=s, at=s.get('at'), evid=None, k=None, manual=bool(s.get('at')))
            if d['manual']:
                d['k'] = AL.find(words, s['at'], 0); d['evid'] = 'ancla manual del job'
            else:
                best = None
                for peso, fr, ev in sorted(candidatos(AL, s, alias, words), key=lambda x: -x[0]):
                    k = busca(AL, words, fr, 0)
                    if k is not None: best = (peso, fr, ev, k); break
                if best:
                    d['k'] = best[3]; d['evid'] = f'{best[2]}: «{best[1]}»'; d['peso'] = best[0]
                    d['at'] = ' '.join(w['w'] for w in words[best[3]:best[3] + max(1, min(3, len(_tok(AL, best[1]))))]).strip(' ,.;:')
            info.append(d)
        # conflictos: una palabra → un plano. Dos anclas más juntas que min_shot SE MANTIENEN si el motor, al retrasar la segunda
        # lo justo para respetar min_shot, la deja dentro de la tolerancia (por defecto 0,4 s; el margen de «a tiempo» es 0,5 s);
        # si no cabe, se queda el ancla de más peso y el otro plano sin ancla (se informa).
        tol = cfg.get('tolerancia', 0.4)
        anc = sorted([d for d in info if d['k'] is not None], key=lambda d: words[d['k']]['t'])
        mant = []
        for d in anc:
            t = off + words[d['k']]['t']
            if mant:
                prev = mant[-1]; tp = off + words[prev['k']]['t']
                if t - tp < min_shot:
                    retraso = min_shot - (t - tp)
                    if d['manual'] or retraso > tol:
                        pd_, dd_ = (prev.get('peso', 99) if not prev['manual'] else 99), (d.get('peso', 99) if not d['manual'] else 99)
                        perd = d if dd_ <= pd_ else prev
                        perd['conflicto'] = (f"ancla a {off + words[perd['k']]['t']:.1f}s a menos de {min_shot} s de otra, y retrasarla {retraso:.2f} s superaría la tolerancia "
                                             f"({tol} s): queda sin ancla"); perd['k'] = None
                        if perd is prev: mant.pop(); mant.append(d)
                        continue
                    d['nota'] = f'el motor la retrasa {retraso:.2f} s para respetar min_shot'
            mant.append(d)
        # orden
        if reord:
            ancl = sorted([d for d in info if d['k'] is not None], key=lambda d: words[d['k']]['t'])
            libres = [d for d in info if d['k'] is None]
            U_ini, U_fin = e['t'], e['t'] + e['d']
            tiempos = [off + words[d['k']]['t'] - job.get('anchor_lead', 0.1) for d in ancl]
            lim = [U_ini] + [max(U_ini, t) for t in tiempos] + [U_fin]
            hueco = [lim[g + 1] - lim[g] for g in range(len(lim) - 1)]       # hueco g: antes del ancla g (el último, tras el último ancla)
            cnt = [0] * len(hueco)
            def prop(g): return hueco[g] / (cnt[g] + (1 if g > 0 else 0)) if (cnt[g] + (1 if g > 0 else 0)) else float('inf')
            for _ in libres:
                cand = [g for g in range(len(hueco)) if hueco[g] / (cnt[g] + 1 + (1 if g > 0 else 0)) >= min_shot]
                g = max(cand or range(len(hueco)), key=lambda g: (prop(g), -g))
                cnt[g] += 1
            orden, it = [], iter(libres)
            for g in range(len(hueco)):
                if g > 0: orden.append(ancl[g - 1])
                orden += [next(it) for _ in range(cnt[g])]
        else:
            orden = info
            ult = -1
            for d in info:   # sin reordenar: un ancla fuera de orden se descarta (el motor exige anclas crecientes)
                if d['k'] is not None:
                    if d['k'] < ult: d['conflicto'] = 'fuera de orden narrativo (activa "reordenar" para colocarlo): queda sin ancla'; d['k'] = None; d['at'] = None
                    else: ult = d['k']
        nuevo = []
        for d in orden:
            s = dict(d['spec'])
            if d['k'] is not None and not d['manual']: s['at'] = d['at']
            nuevo.append(s)
        cambio = [d['m'] for d in orden] != list(range(len(shots)))
        u['shots'] = nuevo
        for pos_, d in enumerate(orden):
            res = _nombre_recurso(d['spec']) or (d['spec'].get('card') or {}).get('label') or (d['spec'].get('card') or {}).get('title') or (d['spec'].get('ai') or d['spec'].get('file') or '')
            fila = dict(unidad=i, pos_original=d['m'], pos_nueva=pos_, recurso=str(res)[:60], estado='anclado' if d['k'] is not None else 'sin_ancla',
                        evidencia=d['evid'], frase_ancla=d['at'] if d['k'] is not None else None,
                        t_palabra=round(off + words[d['k']]['t'], 2) if d['k'] is not None else None, manual=d['manual'])
            if d.get('conflicto'): fila['conflicto'] = d['conflicto']
            if d.get('nota'): fila['nota'] = d['nota']
            filas.append(fila)
            if d['k'] is None and 'card' not in d['spec'] and 'ai' not in d['spec'] and 'file' not in d['spec']:
                incid.append(f"unidad {i}: «{res}» sin frase que lo justifique en la narración (queda repartido por la unidad; revisar a mano si importa)")
        if cambio: log(f'  anclas: unidad {i} reordenada según la narración: {[d["m"] for d in orden]}')
    plan = dict(job=job.get('id'), config=cfg, planos=filas, incidencias=incid,
                resumen=dict(planos=len(filas), anclados=sum(1 for f in filas if f['estado'] == 'anclado'), sin_ancla=sum(1 for f in filas if f['estado'] == 'sin_ancla'),
                             reordenadas=len({f['unidad'] for f in filas if f['pos_original'] != f['pos_nueva']})))
    os.makedirs(out_dir, exist_ok=True)
    json.dump(plan, open(f'{out_dir}/plan_montaje.json', 'w'), ensure_ascii=False, indent=1)
    log(f"   anclas: {plan['resumen']['anclados']}/{plan['resumen']['planos']} planos anclados, {plan['resumen']['reordenadas']} unidades reordenadas → out/plan_montaje.json")
    return plan


def ajusta_contadores(job, shots, CARDS, out_dir=None, log=print):
    """Segunda pasada, con los tiempos ya montados: un contador anclado a su cifra puede quedarse con una ventana corta (la frase
    siguiente llega enseguida). Solo para contadores (el mínimo de lectura probado: 1,0 s con el dato completo), usa la animación
    que ya admite cards.py: primero 'rapida' y, si aún no basta, 'estatica'. No toca tiempos ni recursos. Lo que haga se anota en
    out/plan_montaje.json (clave «contadores_ajustados») para que quede a la vista."""
    ajustes = []
    for s in shots:
        c = (s['spec'] or {}).get('card')
        if not c or c.get('type') != 'counter' or c.get('anim'): continue
        need = CARDS.lectura_min(c); comp = CARDS.completo_a(c, s['d'])
        if s['d'] - comp >= need: continue
        for modo in ('rapida', 'estatica'):
            c2 = dict(c, anim=modo); comp2 = CARDS.completo_a(c2, s['d'])
            if s['d'] - comp2 >= need:
                s['spec'] = dict(s['spec'], card=c2); ajustes.append(dict(t=round(s['t'], 2), d=round(s['d'], 2), etiqueta=c.get('label'), antes_legible=round(s['d'] - comp, 2), anim=modo, despues_legible=round(s['d'] - comp2, 2))); break
        else: log(f"  ! contador «{c.get('label')}» t={s['t']:.1f}s: ni 'rapida' ni 'estatica' bastan ({s['d']:.2f} s): hay que alargar el plano")
    if out_dir and os.path.exists(f'{out_dir}/plan_montaje.json'):
        p = json.load(open(f'{out_dir}/plan_montaje.json')); p['contadores_ajustados'] = ajustes
        json.dump(p, open(f'{out_dir}/plan_montaje.json', 'w'), ensure_ascii=False, indent=1)
    if ajustes: log(f'   anclas: {len(ajustes)} contadores con ventana corta pasan a animación rápida/estática')
    return ajustes
