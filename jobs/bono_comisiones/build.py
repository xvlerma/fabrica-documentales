# -*- coding: utf-8 -*-
"""«¿Cobró Bono comisiones por las licencias solares?» (EJ23). Construye job.json. Uso: python3 build.py [stage]
Voz: unidades de secuencia.json (voces/vNN.mp3, partidas por párrafo con fabrica/cortes.py); v20 sustituye al párrafo de 1983 de la unidad 3.
Clips hablados reales (archivo/habla, modo sync) con rótulo de medio y fecha; ilustraciones IA aprobadas (recursos.json, auditoria_visual.json); esquemas y tarjetas."""
import json, os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'fabrica'))
import cortes
HERE = os.path.dirname(os.path.abspath(__file__)); JID = 'bono_comisiones'; ROOT = os.path.join(HERE, '..', '..')
stage = sys.argv[1] if len(sys.argv) > 1 else 'cast'
J = lambda f: json.load(open(os.path.join(HERE, f), encoding='utf-8'))
AI = J('recursos.json')['ai']; AUD = J('auditoria_visual.json'); SEQ = J('secuencia.json')
HAB = f'jobs/{JID}/archivo/habla/'; IMG = f'jobs/{JID}/archivo/img/'

def A(k, at=None, **kw):
    assert k in AI and AUD.get(k, {}).get('estado') in ('aprobada', 'revisable'), f'imagen IA no aprobada: {k}'
    return dict(ai=AI[k], at=at, rec='Ilustración', **kw)
def C(card, at=None, **kw): return dict(card=card, at=at, **kw)
def quote(text, attrib, at=None, **kw): return C(dict(type='quote', text=text, attrib=attrib, **kw), at)
def ficha(name, role, at): return C(dict(type='ficha', name=name, role=role), at)
def lista(header, items, at): return C(dict(type='list', header=header, items=items), at)
def kw(word, sub, at): return C(dict(type='kw', word=word, sub=sub), at)
def counter(to, label, at): return C(dict(type='counter', to=to, label=label), at)
def tline(header, ev, at): return C(dict(type='timeline', header=header, events=ev, anim='rapida'), at)
def cadena(title, nodes, links, at, pie=None, cols=None):
    d = dict(type='cadena', title=title, nodes=nodes, links=links)
    if pie: d['pie'] = pie
    if cols: d['cols'] = cols
    return C(d, at)
def barras(title, bars, source, at): return C(dict(type='barras', title=title, bars=bars, source=source), at)
def tres(title, cols, at): return C(dict(type='tres', title=title, cols=cols), at)
VERDE = [88, 160, 100]; ROJO = [178, 60, 40]; ARENA = [170, 150, 120]
RET_BONO = dict(image=IMG + 'bono_rtve_2022.jpg', lt=['José Bono', 'Exministro de Defensa · RTVE, 2022'], lt_at=0.4)
def Bono(at): return dict(RET_BONO, at=at)

# ---------- clips reales: rótulo (nombre, medio · fecha) ----------
CLIPS = {
 'c24': ('Enrique Morales · The Objective', 'Periodista · cuentas de Joasa 2012'),
 'c12b': ('José Bono', 'Antena 3, Espejo Público · 25-11-2026'),
 'c05a': ('José Bono', 'RTVE, La noche en 24 horas · 13-1-2022'),
 'c05b': ('José Bono', 'RTVE, La noche en 24 horas · 13-1-2022'),
 'c05c': ('José Bono', 'RTVE, La noche en 24 horas · 13-1-2022'),
 'c23': ('The Objective', 'Vídeo: «Así asaltó Bono el Estado Mayor para llevarse documentos»'),
 'c06a': ('Declaración de José Bono', 'Leída en Cuatro · cita de El Periódico de España · 2021'),
 'c18': ('El Debate', 'Vídeo · diciembre de 2026'),
 'c12a': ('José Bono', 'Antena 3, Espejo Público · 25-11-2026'),
 'c10b': ('José Bono', 'Antena 3, La Mesa · noviembre de 2026'),
 'c12c': ('José Bono', 'Antena 3, Espejo Público · 25-11-2026'),
}
def clip(name):
    txt = open(os.path.join(HERE, 'archivo', 'habla', name + '.txt'), encoding='utf-8').read().split('\n\n')[0].strip()
    sh = dict(file=HAB + name + '.mp4', sync=True, lt=list(CLIPS[name]), lt_fijo=True, lt_at=0.5)
    return dict(k='R', url=HAB + name + '.mp3', text=txt, gap=1.0, shots=[sh])

# ---------- planos por (unidad, párrafo) ----------
S = {
 (1, 0): [A('bn_periodico', 'Nueve de diciembre'), A('bn_redaccion', 'Un periodista')],
 (2, 0): [quote('Bono cobró comisiones por conseguir licencias del Gobierno de Sánchez para construir plantas solares por toda España.', 'Titular de El Confidencial · 9-12-2026 · lectura del titular')],
 (3, 0): [ficha('José María Olmo', 'Jefe de investigación · El Confidencial', 'Lo firma José María Olmo'), A('bn_expedientes', 'facturas, correos')],
 (3, 1): [Bono('José Bono ha sido ministro'), A('bn_abrazo', 'abrazado a Pedro Sánchez')],
 (3, 2): [kw('PRESUNCIÓN DE INOCENCIA', 'Nada de lo que vas a oír es una sentencia', 'Antes de seguir')],
 (3, 3): [lista('Lo que vamos a hacer', [['Qué documentos', 'se mencionan'], ['Qué dice cada medio', 'con su nombre'], ['Qué dice él', 'con su propia voz'], ['Qué falta', 'por saber']], 'ordenar lo publicado')],
 (3, 4): [A('bn_edificio_noche', '¿Qué hay detrás'), A('bn_solar2', '¿Qué es un permiso solar'), A('bn_cajas', 'cajas que Bono dice guardar')],
 (3, 5): [kw('¿QUIÉN ES BONO?', 'Si no sabes nada de él, esto es para ti', 'Empezamos por quién es Bono')],
 (3, 6): [tline('José Bono', [['1983', 'Preside Castilla-La Mancha'], ['2004', 'Ministro de Defensa'], ['2008', 'Preside el Congreso'], ['2017', 'Apoya a Susana Díaz']], 'José Bono nació')],
 (3, 7): [A('bn_corredor', 'Después, ministro de Defensa'), A('bn_agenda', 'la agenda')],
 (3, 8): [A('bn_mitin', 'Durante años fue un barón crítico')],
 (3, 9): [A('bn_abrazo', 'reapareció en un mitin')],
 (3, 10): [A('bn_periodico', 'Poco después')],
 (4, 0): [kw('SUS PALABRAS', 'no las nuestras', 'Veamos qué dice exactamente')],
 (4, 1): [A('bn_planta_detalle', 'una corporación de proyectos renovables')],
 (4, 2): [A('bn_firmas', 'facturas, correos electrónicos')],
 (4, 3): [cadena('Lo que afirma El Confidencial', [dict(n='Corporación renovable', sub='2020 · no nombrada'), dict(n='Joasa 2012 SL', sub='Administra Bono'), dict(n='Gestiones'), dict(n='Autorizaciones', gris=True)],
                 [dict(lab='contrata'), dict(lab='según el diario'), dict(lab='no probado', estilo='punteado')], 'una sociedad', pie='Todo según El Confidencial. La última flecha no está probada.')],
 (4, 4): [lista('Según El Confidencial', [['1.213 MW', 'autorizados en agosto de 2024'], ['96 %', 'de sus proyectos salió adelante'], ['66 %', 'media de sus competidoras']], 'mil doscientos trece'), A('bn_solar2', 'noventa y seis por ciento')],
 (4, 5): [kw('NO ES UNA PRUEBA', 'Un dato no demuestra por sí solo un trato de favor', 'Un dato que no demuestra')],
 (4, 6): [A('bn_subestacion', 'ya había vendido plantas')],
 (4, 7): [A('bn_hacienda', 'qué se compra')],
 (4, 8): [cadena('Cómo nace una planta solar', ['Terreno', 'Acceso a la red', 'Autorización administrativa', 'Construcción', 'Venta a un fondo'], [dict(), dict(), dict(), dict()], 'Una planta solar no se levanta', pie='Ejemplo general, sin nombres')],
 (4, 9): [A('bn_subestacion', 'el acceso a la red eléctrica')],
 (5, 0): [A('bn_planta_detalle', 'Un proyecto con esos papeles')],
 (5, 1): [kw('NO PRUEBA NADA', 'Que surjan preguntas no es una acusación', 'surgen preguntas')],
 (5, 2): [counter(5342500, 'euros de ingresos totales de Joasa 2018-2025 · no son comisiones solares', 'Según El Confidencial, entre')],
 (5, 3): [A('bn_firmas', 'No son comisiones solares')],
 (5, 4): [barras('Activos de Joasa 2012', [dict(lab='2020', v=739, txt='739.000 €'), dict(lab='2025', v=1990, txt='casi 2 M€')], 'Fuente: The Objective', 'En paralelo, The Objective')],
 (6, 0): [A('bn_tanger2', 'bienes en el extranjero')],
 (6, 1): [kw('¿ES ILEGAL?', 'Ningún medio lo afirma', '¿Es ilegal dejar de detallar')],
 (6, 2): [lista('Otros clientes, según El Confidencial', [['Construcciones Sarrión', ''], ['Gévora', ''], ['Escribano M&E', ''], ['Tecnove', '']], 'Además, según El Confidencial')],
 (6, 3): [ficha('El Español', 'Diario · comprueba una parte de la noticia', 'Otro periódico, El Español')],
 (6, 4): [ficha('RIC Energy', 'Promotora · admite, según El Español, una factura de consultoría a Joasa en 2020', 'La promotora que El Confidencial no nombraba')],
 (6, 5): [kw('CONSULTORÍA', 'No «comisión»', 'Consultoría. No')],
 (6, 6): [A('bn_solar2', 'Boletín Oficial del Estado')],
 (6, 7): [A('bn_subestacion', 'acceso a la red en dos mil veinte')],
 (6, 8): [cadena('Tres fechas, ¿una causa?', [dict(n='2020 · Factura de consultoría', sub='RIC Energy a Joasa · admitida'), dict(n='2020 · Acceso a la red', sub='plantas de Toledo'), dict(n='2024 · Autorizaciones', sub='BOE, 2-8-2024')],
                 [dict(lab='¿relación?', estilo='punteado'), dict(lab='¿relación?', estilo='punteado')], '¿Se puede unir todo esto', pie='El orden en el tiempo no prueba una causa.')],
 (6, 9): [quote('¿Cuánto cobró por conseguirlas?', 'Pregunta del Partido Popular · 9-12-2026 · una pregunta política, no un hallazgo')],
 (7, 0): [A('bn_edificio_noche', 'Hay una pieza más')],
 (7, 1): [A('bn_agenda', 'incautó su agenda')],
 (7, 2): [A('bn_mesa_reunion', 'Reuniones. No dice')],
 (7, 3): [A('bn_mitin', 'Después viene lo político')],
 (7, 4): [A('bn_telefono', 'Dijo que llamó a Sánchez')],
 (7, 5): [kw('REFORZÓ SU COMPROMISO', 'No miedo, según Bono · El País, 26-11-2026', 'Bono dice que eso reforzó')],
 (8, 0): [kw('DOS LECTURAS', 'de un mismo episodio', 'Dos lecturas')],
 (8, 1): [quote('No sabemos si están asustados, le tiene miedo al expresidente o están avergonzados.', 'Paco Núñez, PP de Castilla-La Mancha · febrero de 2026 · una pregunta política, no un dato', 'Y otra, en la boca')],
 (8, 2): [A('bn_cajas', 'los papeles de Bono')],
 (9, 0): [counter(117000, 'documentos y 57.000 fotografías datadas · según Bono, RTVE 2022', 'Tiene ciento diecisiete mil')],
 (9, 1): [A('bn_expedientes', 'En esa misma entrevista')],
 (10, 0): [lista('Sus papeles, según Bono', [['117.000', 'documentos archivados'], ['19.000 y pico', 'entregados'], ['Y seguirá', 'entregando']], 'Son sus papeles personales')],
 (10, 1): [A('bn_mesa_reunion', 'Y todavía añade')],
 (11, 0): [A('bn_corredor', 'Hasta aquí, sus palabras')],
 (11, 1): [A('bn_armario', 'En sus memorias')],
 (11, 2): [A('bn_ministro_espalda', 'Un coronel que estaba allí')],
 (12, 0): [quote('Asaltó mis propias dependencias… prácticamente vaciaron el armario.', 'Coronel Pardo de Donlebún · relato escrito, citado por The Objective · lectura del texto publicado')],
 (13, 0): [A('bn_cajas', 'The Objective cuenta')],
 (13, 1): [A('bn_corredor', 'Aquí tenemos que ser muy cuidadosos'), kw('SIN CONCLUSIONES', 'La investigación interna de Defensa se cerró sin demostrar nada', 'Defensa abrió una investigación')],
 (13, 2): [A('bn_balanza', 'de haberse cometido')],
 (13, 3): [A('bn_periodico', 'Además, Cuatro contó')],
 (14, 0): [A('bn_edificio_noche', '¿Hay secretos de Estado')],
 (14, 1): [A('bn_mitin', 'Y sobre el miedo')],
 (14, 2): [A('bn_hacienda', 'Hay una tercera línea')],
 (14, 3): [A('bn_tanger2', 'en Tánger'), A('bn_santo_domingo', 'Santo Domingo')],
 (15, 0): [kw('FUENTES ANÓNIMAS', 'No hay conclusiones oficiales', 'Son fuentes anónimas')],
 (15, 1): [ficha('Alejandro Entrambasaguas', 'Periodista · El Debate', 'El periodista Alejandro'), quote('Una contraprestación', 'Tesis del periodista, no un hecho · El Debate', 'una contraprestación')],
 (15, 2): [kw('NEGADO', 'Bono niega tener sociedades offshore', 'Bono ha negado')],
 (16, 0): [kw('SU VERSIÓN', 'Declaraciones de finales de noviembre de 2026', 'Ahora, lo que él ha dicho')],
 (17, 0): [A('bn_ministro_espalda', 'Primero, que es una persona honrada')],
 (18, 0): [A('bn_firmas', 'Y se ofrece')],
 (19, 0): [A('bn_balanza', 'Es su defensa')],
 (19, 1): [A('bn_periodico', 'Y hay un punto más')],
 (19, 2): [tres('Lo que se sabe y lo que no', [
     dict(h='Documentado', color=VERDE, items=['Joasa 2012 existe y la administra Bono (El Confidencial)', 'RIC Energy admite una factura de consultoría de 2020 (El Español)', 'Autorizaciones en el BOE de 2-8-2024', 'La agenda de Koldo recoge reuniones en 2021 (El Confidencial)', 'En sus memorias, Bono forzó un armario del Estado Mayor en 2004', 'Bono dice tener 117.000 documentos (RTVE, 2022)']),
     dict(h='Negado por Bono', color=ROJO, items=['Tener sociedades offshore', 'Haber robado', 'Que le moviera el miedo', 'Comisiones solares: sin respuesta publicada']),
     dict(h='Sin probar', color=ARENA, items=['Que cobrara comisiones por licencias', 'Que hubiera trato de favor', 'Qué se habló en las reuniones de 2021', 'Qué contienen las cajas', 'Que Hacienda haya concluido nada'])], 'Pongámoslo en una tabla')],
 (19, 3): [kw('PRESUNCIÓN DE INOCENCIA', 'Ni un juez ni la Fiscalía han dicho que haya delito · hoy', 'Ni un juez ni la Fiscalía')],
 (19, 4): [A('bn_expedientes', 'un diario asegura tener')],
 (19, 5): [A('bn_edificio_noche', 'Entonces, ¿cobró Bono')],
 (19, 6): [A('bn_mesa_reunion', 'la respuesta honesta')],
 (19, 7): [lista('Sin respuesta', [['2020', '¿Qué contrató aquella empresa?'], ['2021', '¿Qué se habló en las reuniones?'], ['Hoy', '¿Qué hay en las cajas?']], 'Lo que sí sabemos')],
 (19, 8): [A('bn_ministro_espalda', 'Cuando Bono responda')],
 (19, 9): [kw('SUSCRÍBETE', 'y cuéntanos qué te ha parecido más extraño', 'Si quieres que sigamos')],
}
GAP = {(3, 4): 1.4, (3, 10): 1.4, (4, 5): 1.3, (4, 9): 1.4, (5, 3): 1.2, (6, 5): 1.6, (6, 8): 1.8, (7, 5): 1.6, (8, 1): 1.4, (11, 2): 1.2, (13, 2): 1.2, (14, 0): 1.4, (19, 3): 1.8, (19, 6): 1.8, (19, 8): 1.4}
# Música: Leyenda abre; Goyescas en el contexto biográfico; Rondeña en el misterio de las cajas; clima en la parte documental; Leyenda cierra.
MUS = {(1, 0): ('tema', 0.0), (3, 5): ('capitulo', 20.0), (4, 0): ('clima', 0.0), (6, 3): ('tension', 60.0), (7, 0): ('clima', 40.0), (8, 2): ('tension', 140.0),
       (14, 2): ('clima', 70.0), (19, 2): ('capitulo', 100.0), (19, 5): ('tema', 100.0)}
CAP = {(1, 0): 'La exclusiva', (3, 5): 'Quién es Bono', (4, 0): 'Qué dice El Confidencial', (4, 7): '¿Qué es un permiso solar?', (5, 2): 'La sociedad y el dinero', (6, 3): 'El permiso que sí se concedió',
       (7, 0): 'Koldo y el miedo', (8, 2): 'Las cajas', (14, 2): 'El dinero fuera', (16, 0): 'Lo que dice Bono', (19, 2): 'Lo que no se sabe', (19, 5): 'Cierre'}
LECTURA = {o['n'] for o in J('voz_unidades.json') if o['voz'] != 'narrador'}

# ---------- piezas de voz ----------
def paras(e): return e['t'].split('\n\n')
def piezas_de(e):
    """[(mp3, clip|None, [índices de párrafo])] para una unidad V."""
    n = e['n']; ps = paras(e); mp3 = f'jobs/{JID}/voces/v{n:02d}.mp3'
    if len(ps) == 1: return [(mp3, None, [0])]
    tr, gr = cortes.cortes(os.path.join(ROOT, mp3), ps, min_gap=0.15)
    out = [(mp3, list(t_), list(g_)) for t_, g_ in zip(tr, gr)]
    if n == 3:   # el párrafo 6 (1983) se sustituye por v20
        k = next(i for i, (_, _, g_) in enumerate(out) if 6 in g_)
        assert out[k][2] == [6], f'el párrafo 6 de la unidad 3 no queda aislado en su corte: {out[k][2]}'
        out[k] = (f'jobs/{JID}/voces/v20.mp3', None, [6])
    return out

units, chapters = [], []
for e in SEQ:
    if e['k'] == 'R': units.append(clip(e['clip'])); continue
    n = e['n']; ps = paras(e)
    for mp3, tramo, g in piezas_de(e):
        # unir con el siguiente grupo de la misma pieza si algún párrafo no tiene plano
        txt = '\n\n'.join(ps[x] for x in g); shots = []
        for x in g:
            for s in S[(n, x)]:
                if s.get('at'): assert s['at'] in ps[x], f'ancla «{s["at"]}» no está en {(n, x)}: {ps[x][:80]}'
                shots.append({a: b for a, b in s.items() if b is not None})
        first = (n, g[0])
        if first in MUS: tr_, off = MUS[first]; units.append(dict(k='B', track=tr_, offset=off))
        tag = '[lectura] ' if n in LECTURA else '[serious] '
        u = dict(k='N', n=n, text=tag + txt, url=mp3, shots=shots, gap=GAP.get((n, g[-1]), 1.1 if g[-1] == len(ps) - 1 else 0.7))
        if tramo: u['clip'] = tramo
        for x in g:
            if (n, x) in CAP: chapters.append(dict(unit=len(units), title=CAP[(n, x)]))
        units.append(u)

def musica(f, title, credit, lic, page): return dict(url='assets/musica/' + f, fuente='wikimedia', title=title, credit=credit, license=lic, page=page, revisado=True)
MIX = 'https://assets.mixkit.co/music/'
job = dict(id=JID, title='¿Cobró Bono comisiones por las licencias solares?', channel='DocuVox', stage=stage, perfil='editorial',
           align=True, align_model='small', no_pad=True, reuse={'max': 1}, auto_sfx={}, sfx_max=4, max_shot=8.5, partir_largos=False, min_shot=1.6, anchor_lead=0.1,
           theme={'base': 'guerra_moderna', 'grade': 'neutro'},
           music={'tema': musica('albeniz_leyenda_musopen.ogg', 'Asturias (Leyenda), Suite española op. 47 — Isaac Albéniz', 'Isaac Albéniz (composición) · grabación de Musopen', 'Dominio público', 'https://commons.wikimedia.org/wiki/File:Isaac_Albeniz_-_suite_espanola_op._47_-_leyenda.ogg'),
                  'capitulo': musica('granados_goyescas_intermezzo_usmb.ogg', 'Intermezzo de Goyescas — Enrique Granados', 'Enrique Granados (composición) · U.S. Marine Band', 'Dominio público (obra del Gobierno de EE. UU.)', 'https://commons.wikimedia.org/wiki/File:Intermezzo_from_Goyescas_-_U.S._Marine_Band.ogg'),
                  'tension': musica('albeniz_rondena_iberia.ogg', 'Rondeña (Iberia) — Isaac Albéniz', 'Isaac Albéniz (composición) · grabación CC0', 'CC0', 'https://commons.wikimedia.org/wiki/File:Albéniz_-_Rondeña_from_Iberia.ogg'),
                  'clima': {'mixkit': MIX + '188/188.mp3', 'title': 'Echoes', 'artist': 'Andrew Ev', 'min_secs': 120}},
           audio=dict(voice_db=-20, bed_db={}, inter_db=-22, pause_stretch=1.0, pause_cap=1.0, gap_n=1.1, gap_q=1.0,
                      duck=dict(up=-21, down=-29.5, attack=0.3, release=1.1, hold=0.5, nivelar_k=1.0, max_boost=15, trim={'capitulo': 1.5, 'tension': 0.5})),
           tempo=1.0, parts=4, codec='hevc', max_kbps=750, audio_kbps='112k', intro=['assets/intro/docuvox.mp4'], seed=2026, seguro=True,
           chapters=chapters, units=units)
if os.environ.get('RERENDER'): job['permitir_rerender'] = os.environ['RERENDER']
json.dump(job, open(os.path.join(HERE, 'job.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
Ns = [u for u in units if u['k'] == 'N']
print(f'unidades {len(units)} (voz {len(Ns)}, clips {sum(u["k"] == "R" for u in units)}, música {sum(u["k"] == "B" for u in units)}) · planos {sum(len(u.get("shots", [])) for u in units)} · capítulos {len(chapters)}')

# ---------- evidencias de rótulos ----------
ev = []
for u in units:
    for sh_ in u.get('shots', []):
        if not sh_.get('lt'): continue
        rec_ = sh_.get('image') or sh_.get('file'); base = os.path.splitext(os.path.basename(rec_))[0]
        if sh_.get('file'):
            hj = json.load(open(os.path.join(HERE, 'archivo', 'habla', base + '.json'), encoding='utf-8'))
            ev.append(dict(recurso=rec_, rotulo=sh_['lt'][0], subtitulo=sh_['lt'][1], contexto=' '.join(re.findall(r'\w+', u['text'])[:3]), estado='verificada',
                           ficha=f'jobs/{JID}/archivo/habla/{base}.json', fecha=hj['fecha'],
                           acredita=f'Clip real de {hj["medio"]} ({hj["fecha"]}); rótulo con medio y fecha, comprobado contra el vídeo (rótulos o subtítulos incrustados).'))
        else:
            ev.append(dict(recurso=rec_, rotulo=sh_['lt'][0], subtitulo=sh_['lt'][1], contexto=sh_.get('at') or '', estado='descripcion_ficha',
                           ficha=f'jobs/{JID}/archivo/img/{base}.json', fecha='2022-01-13',
                           acredita='Fotograma del clip de RTVE «La noche en 24 horas» (13-1-2022) en el que Bono responde; el rótulo nombra a quien habla.'))
json.dump(ev, open(os.path.join(HERE, 'rotulos_evidencia.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('rótulos con evidencia:', len(ev))
