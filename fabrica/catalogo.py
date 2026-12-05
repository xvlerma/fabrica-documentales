#!/usr/bin/env python3
"""Catálogo dinámico de tecnologías y recursos (EJ17). Consulta BAJO DEMANDA: no se carga en el contexto salvo que una tarea lo pida.
Agrega sin duplicar: licencias.FUENTES (recursos), modelos_imagen.json (imagen IA) y catalogo_extra.json (voces, vídeo IA, música, motion, herramientas, candidatas).

    python3 fabrica/catalogo.py lista [--categoria X] [--estado Y]     # una línea por entrada
    python3 fabrica/catalogo.py ficha <id>                              # todos los campos
    python3 fabrica/catalogo.py registra <id> --categoria C --nombre N [--estado candidata] [--coste ..] [--licencia ..] [--nota ..]
    python3 fabrica/catalogo.py prueba <id> --resultado adopta|descarta|mantiene --evidencia "<qué se midió y dónde>"

PROTOCOLO DE INVESTIGACIÓN: cuando una tarea no encuentra buen recurso (o aparece una novedad que podría resolverla mejor): 1) consulta `lista`; 2) si no hay ajuste,
busca en la web y `registra` la candidata (estado candidata); 3) pruébala AISLADA (rama prueba-<id>, sin tocar main ni gastar sin permiso) con un caso medible;
4) `prueba --resultado`: se adopta solo con ventaja demostrada (calidad, coste, velocidad o fiabilidad) y licencia comercial verificada; si no, se descarta con su evidencia."""
import json, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); EXTRA = f'{HERE}/catalogo_extra.json'
CAMPOS = ('id', 'categoria', 'nombre', 'estado', 'coste', 'calidad', 'licencia', 'disponibilidad', 'fiabilidad', 'automatizable', 'evidencia', 'actualizado')
ESTADOS = ('en_uso', 'restringido', 'candidata', 'probando', 'adoptada', 'descartada', 'vigilar', 'vetada_modo_seguro')


def _extra(): return json.load(open(EXTRA, encoding='utf-8'))


def entradas():
    sys.path.insert(0, HERE)
    import licencias
    out = []
    for k, f in licencias.FUENTES.items():
        vet = k in licencias.VETADAS_SEGURO
        out.append(dict(id=f'fuente:{k}', categoria='recurso-audiovisual', nombre=f.get('nombre', k), estado='vetada_modo_seguro' if vet else 'en_uso', coste='gratis',
                        calidad=None, licencia=f.get('licencia') or 'según la ficha del recurso', disponibilidad=', '.join(f.get('dominios', ())), fiabilidad=None,
                        automatizable=None, evidencia='docs/RECURSOS.md', actualizado=None))
    mi = json.load(open(f'{HERE}/modelos_imagen.json', encoding='utf-8'))['modelos']
    for n, m in mi.items():
        out.append(dict(id=f'imagen:{n}', categoria='imagen-ia', nombre=n, estado={'RECOMENDADO': 'en_uso', 'ALTERNATIVA': 'en_uso', 'RESTRINGIDO': 'restringido', 'DESCARTADO': 'descartada'}.get(m.get('estado'), 'vigilar'),
                        coste=f"{m.get('precio')} créditos/imagen", calidad=m.get('observado'), licencia=None, disponibilidad='Weave', fiabilidad=None, automatizable='parcial', evidencia='fabrica/modelos_imagen.json', actualizado=None))
    return out + _extra()['entradas']


def main():
    a = sys.argv[1:]
    if not a: sys.exit(__doc__)
    def flag(n):
        if n in a: i = a.index(n); v = a[i + 1]; del a[i:i + 2]; return v
    cmd = a[0]
    if cmd == 'lista':
        cat, est = flag('--categoria'), flag('--estado')
        for e in entradas():
            if (cat and e['categoria'] != cat) or (est and e['estado'] != est): continue
            print(f"{e['id']:34} {e['categoria']:20} {e['estado']:18} {e['nombre'][:60]}")
    elif cmd == 'ficha':
        for e in entradas():
            if e['id'] == a[1]: [print(f'{k:14}', e.get(k)) for k in CAMPOS]; return
        sys.exit('no existe: ' + a[1])
    elif cmd == 'registra':
        X = _extra(); i = a[1]; d = dict(id=i, categoria=flag('--categoria') or 'otra', nombre=flag('--nombre') or i, estado=flag('--estado') or 'candidata', coste=flag('--coste'), calidad=None,
                                          licencia=flag('--licencia'), disponibilidad=None, fiabilidad=None, automatizable=None, evidencia=flag('--nota'), actualizado=time.strftime('%Y-%m-%d'))
        if d['estado'] not in ESTADOS: sys.exit('estado no válido: ' + d['estado'])
        X['entradas'] = [e for e in X['entradas'] if e['id'] != i] + [d]; json.dump(X, open(EXTRA, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print('registrada', i)
    elif cmd == 'prueba':
        X = _extra(); i = a[1]; r = flag('--resultado'); ev = flag('--evidencia')
        if r not in ('adopta', 'descarta', 'mantiene') or not ev: sys.exit('hace falta --resultado adopta|descarta|mantiene y --evidencia')
        for e in X['entradas']:
            if e['id'] == i:
                e['estado'] = {'adopta': 'adoptada', 'descarta': 'descartada', 'mantiene': e['estado']}[r]; e['evidencia'] = ev; e['actualizado'] = time.strftime('%Y-%m-%d')
                json.dump(X, open(EXTRA, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print(i, '→', e['estado']); return
        sys.exit('solo se actualizan entradas de catalogo_extra.json; registra primero: ' + i)
    else: sys.exit(__doc__)


if __name__ == '__main__': main()
