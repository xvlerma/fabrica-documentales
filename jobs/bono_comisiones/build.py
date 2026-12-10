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
def ancho(f):  # el zoom del documento enseña la frase entera: más ancho y un poco de aire
    x, y, w, h = f; x2 = min(0.99, x + w + 0.07); x = max(0.01, x - 0.07); y2 = min(0.995, y + h + 0.012); y = max(0.0, y - 0.012)
    return [round(x, 3), round(y, 3), round(x2 - x, 3), round(y2 - y, 3)]
def doc(img, title, source, focus, at): return dict(card=dict(type='doc', layout='pleno', image=IMG + img, title=title, lines=[], source=source, focus=ancho(focus)), at=at)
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
 'c10b_t': ('José Bono', 'Antena 3, La Mesa · noviembre de 2026'),
 'c05a_t': ('José Bono', 'RTVE, La noche en 24 horas · 13-1-2022'),
}
# v2 (10-12-2026, ritmo): párrafos de aviso o relleno que se quitan (la voz ya grabada se reutiliza; solo se omiten sus cortes)
DROP = {(3, 2), (3, 3), (3, 7), (3, 8), (3, 10), (4, 5), (4, 6), (5, 1), (5, 3), (6, 1), (6, 2), (7, 3), (8, 0), (8, 1), (13, 2), (13, 3), (14, 0), (14, 1)}
SKIP_CLIPS = {'c06a', 'c12b'}   # c06a: fuera de tema (Bárbara Rey); c12b se mueve a la ráfaga inicial
NEWTXT = {(6, 6): 'Lo que sí consta en el Boletín Oficial del Estado es una resolución del dos de agosto de dos mil veinticuatro, publicada en octubre, que autoriza la construcción de las plantas Tagus uno y Tagus dos, en Toledo, a nombre de Khons Sun Power. Según El Español, su único socio es Lightsource.'}
INS = {(19, 5): 'c10b_t'}   # eco de cierre: el «persona honrada» de la ráfaga, justo antes de la pregunta final
RAFAGA = ['c10b_t', 'c05a_t', 'c12b']
def clip(name):
    txt = open(os.path.join(HERE, 'archivo', 'habla', name + '.txt'), encoding='utf-8').read().split('\n\n')[0].strip()
    sh = dict(file=HAB + name + '.mp4', sync=True, lt=list(CLIPS[name]), lt_fijo=True, lt_at=0.5)
    return dict(k='R', url=HAB + name + '.mp3', text=txt, gap=1.0, shots=[sh])

# ---------- planos por (unidad, párrafo) ----------
def a(k, at): return A('bn_' + k, at)
S = {
 (1, 0): [a('periodico', 'Nueve de diciembre'), a('redaccion', 'Un periodista'), a('titular_pantalla', 'publica una frase')],
 (2, 0): [quote('Bono cobró comisiones por conseguir licencias del Gobierno de Sánchez para construir plantas solares por toda España.', 'Titular de El Confidencial · 9-12-2026 · lectura del titular')],
 (3, 0): [ficha('José María Olmo', 'Jefe de investigación · El Confidencial', 'Lo firma José María Olmo'), a('periodista_docs', 'facturas, correos')],
 (3, 1): [Bono('José Bono ha sido ministro'), a('congreso_fachada', 'presidente del Congreso'), a('castillo_manchego', 'presidente de Castilla-La Mancha'), a('abrazo', 'Y hace apenas')],
 (3, 2): [kw('PRESUNCIÓN DE INOCENCIA', 'Nada de lo que vas a oír es una sentencia', 'Antes de seguir'), a('sala_vista', 'Nada de lo que vas a oír'), a('reloj_espera', 'no respondió')],
 (3, 3): [A('nw_subrayando', 'Lo que sí vamos a hacer'), lista('Lo que vamos a hacer', [['Qué documentos', 'se mencionan'], ['Qué dice cada medio', 'con su nombre'], ['Qué dice él', 'con su propia voz'], ['Qué falta', 'por saber']], 'ordenar lo publicado')],
 (3, 4): [a('edificio_noche', '¿Qué hay detrás'), a('solar2', '¿Qué es un permiso solar'), a('cajas', 'cajas que Bono dice guardar')],
 (3, 5): [kw('¿QUIÉN ES BONO?', 'Si no sabes nada de él, esto es para ti', 'Empezamos por quién es Bono')],
 (3, 6): [a('albacete_pueblo', 'José Bono nació'), tline('José Bono', [['1983', 'Preside Castilla-La Mancha'], ['2004', 'Ministro de Defensa'], ['2008', 'Preside el Congreso'], ['2017', 'Apoya a Susana Díaz']], 'Ha sido todo')],
 (3, 7): [a('ministerio_defensa', 'Después, ministro de Defensa'), A('nw_congreso_alba', 'presidente del Congreso de los Diputados'), a('diario_manos', 'Cuando dejó la política')],
 (3, 8): [a('ministro_espalda', 'Durante años fue un barón crítico'), a('sala_asamblea', 'En dos mil diecisiete')],
 (3, 9): [a('multitud_manos', 'En dos mil veintiséis, la campaña'), a('mitin', 'Bono reapareció en un mitin'), a('abrazo', 'y se fundió con él')],
 (3, 10): [A('nw_periodico_cafe', 'Poco después'), A('nw_movil_noticias', 'volvió a estar en todas')],
 (4, 0): [kw('SUS PALABRAS', 'no las nuestras', 'Veamos qué dice exactamente')],
 (4, 1): [a('apreton', 'Según el diario'), a('planta_aerea', 'una corporación de proyectos renovables')],
 (4, 2): [a('correos', 'El diario asegura'), a('factura_sello', 'facturas, correos electrónicos'), a('telefono', 'Y dice que preguntó')],
 (4, 3): [a('cuentas', 'Aquí hay un dato que importa'), cadena('Lo que afirma El Confidencial', [dict(n='Corporación renovable', sub='2020 · no nombrada'), dict(n='Joasa 2012 SL', sub='Administra Bono'), dict(n='Gestiones'), dict(n='Autorizaciones', gris=True)],
                 [dict(lab='contrata'), dict(lab='según el diario'), dict(lab='no probado', estilo='punteado')], 'una sociedad', pie='Todo según El Confidencial. La última flecha no está probada.')],
 (4, 4): [A('nw_paneles_rocio', 'Y aquí lo que el diario afirma'), lista('Según El Confidencial', [['1.213 MW', 'autorizados en agosto de 2024'], ['96 %', 'de sus proyectos salió adelante'], ['66 %', 'media de sus competidoras']], 'En agosto de dos mil veinticuatro'), a('sala_inversores', 'frente al sesenta y seis')],
 (4, 5): [kw('NO ES UNA PRUEBA', 'Un dato no demuestra por sí solo un trato de favor', 'Un dato que no demuestra')],
 (4, 6): [A('nw_solar_aerea', 'El Confidencial añade'), A('nw_sobre_manos', 'a fondos y energéticas')],
 (4, 7): [a('ventanilla', 'Para entender')],
 (4, 8): [cadena('Cómo nace una planta solar', ['Terreno', 'Acceso a la red', 'Autorización administrativa', 'Construcción', 'Venta a un fondo'], [dict(), dict(), dict(), dict()], 'Una planta solar no se levanta', pie='Ejemplo general, sin nombres')],
 (4, 9): [a('red_electrica', 'Primero, el acceso a la red'), a('boe', 'Segundo, la autorización'), a('planta_detalle', 'Y solo entonces')],
 (5, 0): [a('expedientes', 'Un proyecto con esos papeles'), a('sala_inversores', 'suele poder venderse'), A('nw_calculadora', 'Por eso los permisos valen dinero')],
 (5, 1): [A('nw_torre_noche', 'Y por eso, cuando un antiguo alto cargo'), kw('NO PRUEBA NADA', 'Que surjan preguntas no es una acusación', 'surgen preguntas')],
 (5, 2): [A('nw_facturas_sello', 'Volvamos a Joasa'), counter(5342500, 'euros de ingresos totales de Joasa 2018-2025 · no son comisiones solares', 'Según El Confidencial, entre')],
 (5, 3): [a('firmas', 'Importante: es el total'), a('notaria', 'No son comisiones solares')],
 (5, 4): [A('nw_redaccion', 'En paralelo, The Objective'), barras('Activos de Joasa 2012', [dict(lab='2020', v=739, txt='739.000 €'), dict(lab='2025', v=1990, txt='casi 2 M€')], 'Fuente: The Objective', 'La sociedad cerró')],
 (6, 0): [a('cuentas', 'The Objective añade'), a('tanger_edificios', 'En dos mil veinticuatro sí aparecían'), a('tanger2', 'cinco inmuebles en Tánger'), A('nw_firma', 'valorados en unos')],
 (6, 1): [kw('¿ES ILEGAL?', 'Ningún medio lo afirma', '¿Es ilegal dejar de detallar'), a('inspector', 'Lo que sí es verdad')],
 (6, 2): [lista('Otros clientes, según El Confidencial', [['Construcciones Sarrión', ''], ['Gévora', ''], ['Escribano M&E', ''], ['Tecnove', '']], 'Además, según El Confidencial')],
 (6, 3): [ficha('El Español', 'Diario · comprueba una parte de la noticia', 'Otro periódico, El Español')],
 (6, 4): [ficha('RIC Energy', 'Promotora · admite, según El Español, una factura de consultoría a Joasa en 2020', 'La promotora que El Confidencial no nombraba'), A('nw_correos', 'Y RIC Energy ha admitido')],
 (6, 5): [kw('CONSULTORÍA', 'No «comisión»', 'Consultoría. No'), a('apreton', 'Y esa factura')],
 (6, 6): [a('boe', 'Lo que sí consta'), doc('boe_tagus2_p1.jpg', 'BOE núm. 241 · 5 de octubre de 2024', 'Boletín Oficial del Estado · BOE-A-2024-20150', [0.25, 0.238, 0.58, 0.074], 'una resolución del dos de agosto'), a('toledo', 'las plantas Tagus uno'), a('planta_aerea', 'su único socio')],
 (6, 7): [a('subestacion', 'Y El Español recuerda'), a('red_electrica', 'habían obtenido acceso')],
 (6, 8): [cadena('Tres fechas, ¿una causa?', [dict(n='2020 · Factura de consultoría', sub='RIC Energy a Joasa · admitida'), dict(n='2020 · Acceso a la red', sub='plantas de Toledo'), dict(n='2024 · Autorizaciones', sub='Resolución 2-8-2024 · BOE 5-10-2024')],
                 [dict(lab='¿relación?', estilo='punteado'), dict(lab='¿relación?', estilo='punteado')], '¿Se puede unir todo esto', pie='El orden en el tiempo no prueba una causa.')],
 (6, 9): [a('congreso_fachada', 'Las preguntas del PP'), quote('¿Cuánto cobró por conseguirlas?', 'Pregunta del Partido Popular · 9-12-2026 · una pregunta política, no un hallazgo', 'cuánto cobró por conseguirlas')],
 (7, 0): [a('carpeta', 'Hay una pieza más')],
 (7, 1): [a('furgon', 'La UCO, la unidad'), a('agenda', 'incautó su agenda'), a('diario_manos', 'recoge reuniones con Bono')],
 (7, 2): [a('mesa_reunion', 'Reuniones. No dice'), a('cafe_espaldas', 'qué se habló')],
 (7, 3): [A('nw_escenario_vacio', 'Después viene lo político'), a('multitud_manos', 'reaparecía, en plena campaña')],
 (7, 4): [A('nw_escritorio', '¿Por qué ahora?'), a('llamada_noche', 'Dijo que llamó a Sánchez'), A('nw_movil_llamada', 'y que un político'), a('furgon', 'podría haber una investigación')],
 (7, 5): [kw('REFORZÓ SU COMPROMISO', 'No miedo, según Bono · El País, 26-11-2026', 'Bono dice que eso reforzó')],
 (8, 0): [kw('DOS LECTURAS', 'de un mismo episodio', 'Dos lecturas'), a('telefono', 'La de Bono'), A('nw_pared_investigacion', 'La de quienes sospechan')],
 (8, 1): [a('micros', 'Y otra, en la boca'), quote('No sabemos si están asustados, le tiene miedo al expresidente o están avergonzados.', 'Paco Núñez, PP de Castilla-La Mancha · febrero de 2026 · una pregunta política, no un dato', 'No sabemos si están asustados')],
 (8, 2): [A('nw_archivo_sotano', 'Y llegamos')],
 (9, 0): [a('plato_tv', 'Esto lo dice él mismo'), counter(117000, 'documentos y 57.000 fotografías datadas · según Bono, RTVE 2022', 'Tiene ciento diecisiete mil')],
 (9, 1): [A('nw_pasillo_archivo', 'En esa misma')],
 (10, 0): [a('camara_acorazada', 'Son sus papeles personales'), lista('Sus papeles, según Bono', [['117.000', 'documentos archivados'], ['19.000 y pico', 'entregados'], ['Y seguirá', 'entregando']], 'Dice que los tiene a buen recaudo')],
 (10, 1): [a('sala_asamblea', 'Y todavía añade'), A('nw_sala_juntas', 'Lo contaré con todo detalle'), a('reloj_arena', 'pero aún no es el momento'), A('nw_caja_carpetas', 'Ojo: habla')],
 (11, 0): [a('corredor', 'Hasta aquí')],
 (11, 1): [a('despacho_militar', 'En sus memorias'), a('armario', 'forzó un armario'), A('nw_ministerio_dia', 'Fue el trece de octubre')],
 (11, 2): [a('corredor', 'Un coronel que estaba allí')],
 (12, 0): [quote('Asaltó mis propias dependencias… prácticamente vaciaron el armario.', 'Coronel Pardo de Donlebún · relato escrito, citado por The Objective · lectura del texto publicado')],
 (13, 0): [a('cajas_coche', 'The Objective cuenta'), a('cajas', 'cajas de cartón'), a('sobre', 'siguen en su poder'), a('cafe_espaldas', 'cubrirse las espaldas')],
 (13, 1): [a('balanza', 'Aquí tenemos que ser muy cuidadosos'), a('despacho_militar', 'Defensa abrió una investigación'), kw('SIN CONCLUSIONES', 'La investigación interna de Defensa se cerró sin demostrar nada', 'se cerró sin conclusiones')],
 (13, 2): [a('reloj_arena', 'Y, de haberse')],
 (13, 3): [a('plato_tv', 'Además, Cuatro contó'), A('nw_sobre_puerta', 'que el CNI trató'), a('hacienda', 'y que él ordenó'), a('ministerio_defensa', 'Aseguró que nadie cobró')],
 (14, 0): [A('nw_camara_acorazada', '¿Hay secretos de Estado'), A('nw_maletero_cajas', 'Es una pregunta abierta')],
 (14, 1): [a('mitin', 'Y sobre el miedo'), a('llamada_noche', 'Ninguna fuente prueba')],
 (14, 2): [A('nw_auditor_libros', 'Hay una tercera línea')],
 (14, 3): [a('inspector', 'A principios de diciembre, El Debate'), a('estrecho', 'con el que Bono compró'), a('tanger_edificios', 'Según El Debate, en Tánger'), a('santo_domingo', 'y en Santo Domingo')],
 (15, 0): [kw('FUENTES ANÓNIMAS', 'No hay conclusiones oficiales', 'Son fuentes anónimas'), A('nw_pasillo_juzgado', 'No hay conclusiones oficiales')],
 (15, 1): [ficha('Alejandro Entrambasaguas', 'Periodista · El Debate', 'El periodista Alejandro'), quote('Una contraprestación', 'Tesis del periodista, no un hecho · El Debate', 'una contraprestación')],
 (15, 2): [kw('NEGADO', 'Bono niega tener sociedades offshore', 'Bono ha negado')],
 (16, 0): [kw('SU VERSIÓN', 'Declaraciones de finales de noviembre de 2026', 'Ahora, lo que él ha dicho'), a('micros', 'Ojo: son declaraciones de finales'), A('nw_sala_espera', 'Sobre las comisiones solares')],
 (17, 0): [A('nw_escaleras_traje', 'Primero, que es una persona honrada')],
 (18, 0): [a('firmas', 'Y se ofrece')],
 (19, 0): [A('nw_justicia_estatua', 'Es su defensa'), a('sala_vista', 'Pero hay otro punto')],
 (19, 1): [a('periodico', 'Y hay un punto más'), a('sobre', 'no respondió a sus preguntas'), a('correos', 'sobre la sociedad, el cliente')],
 (19, 2): [tres('Lo que se sabe y lo que no', [
     dict(h='Documentado', color=VERDE, items=['Joasa 2012 existe y la administra Bono (El Confidencial)', 'RIC Energy admite una factura de consultoría de 2020 (El Español)', 'Autorización de construcción de 2-8-2024 (BOE 5-10-2024)', 'La agenda de Koldo recoge reuniones en 2021 (El Confidencial)', 'En sus memorias, Bono forzó un armario del Estado Mayor en 2004', 'Bono dice tener 117.000 documentos (RTVE, 2022)']),
     dict(h='Negado por Bono', color=ROJO, items=['Tener sociedades offshore', 'Haber robado', 'Que le moviera el miedo', 'Comisiones solares: sin respuesta publicada']),
     dict(h='Sin probar', color=ARENA, items=['Que cobrara comisiones por licencias', 'Que hubiera trato de favor', 'Qué se habló en las reuniones de 2021', 'Qué contienen las cajas', 'Que Hacienda haya concluido nada'])], 'Pongámoslo en una tabla')],
 (19, 3): [kw('PRESUNCIÓN DE INOCENCIA', 'Ni un juez ni la Fiscalía han dicho que haya delito · hoy', 'Ni un juez ni la Fiscalía')],
 (19, 4): [a('expedientes', 'Y, a la vez'), a('carpeta', 'Eso merece una respuesta')],
 (19, 5): [a('edificio_noche', 'Entonces, ¿cobró Bono')],
 (19, 6): [a('mesa_reunion', 'Hoy, la respuesta honesta'), a('titular_pantalla', 'un diario dice que sí'), a('factura_sello', 'Otro confirma una factura'), a('balanza', 'Bono ha negado antes'), a('hacienda', 'Y ninguna autoridad')],
 (19, 7): [a('periodista_docs', 'Lo que sí sabemos'), lista('Sin respuesta', [['2020', '¿Qué contrató aquella empresa?'], ['2021', '¿Qué se habló en las reuniones?'], ['Hoy', '¿Qué hay en las cajas?']], '¿Qué contrató exactamente')],
 (19, 8): [a('ministro_espalda', 'Cuando Bono responda')],
 (19, 9): [kw('SUSCRÍBETE', 'y cuéntanos qué te ha parecido más extraño', 'Si quieres que sigamos')],
}
# ---------- v3 (10-12-2026): facturas «escanear» (El Confidencial, Olmo) ----------
SRCF = 'El Confidencial · José María Olmo · 10-12-2026'
def fac(img, title, focus, at): return doc(img, title, SRCF, focus, at)
S.update({
 (22, 0): [fac('facturas_joasa_pareja.jpg', 'Facturas de Joasa 2012 SL · 2020', [0.03, 0.08, 0.94, 0.88], 'Según El Confidencial'),
           counter(9000, 'euros en 62 días · dos facturas de Joasa 2012', 'Nueve mil euros'),
           fac('factura_joasa_2020_06.jpg', 'Factura de Joasa 2012 SL · 30-6-2020', [0.39, 0.485, 0.2, 0.085], 'El concepto, literal')],
 (23, 0): [fac('facturas_joasa_pareja.jpg', 'Facturas de Joasa 2012 SL · 2020', [0.03, 0.08, 0.94, 0.88], 'Volvamos a esas facturas')],
 (23, 1): [fac('factura_joasa_2020_06.jpg', 'Factura de Joasa 2012 SL · 30-6-2020', [0.44, 0.395, 0.05, 0.035], 'La primera'),
           fac('factura_joasa_2020_06.jpg', 'Total: 7.260 € (6.000 € + IVA)', [0.6, 0.76, 0.05, 0.03], 'siete mil doscientos sesenta'),
           fac('factura_joasa_2020_09.jpg', 'Factura de Joasa 2012 SL · 1-9-2020', [0.42, 0.435, 0.07, 0.03], 'La segunda'),
           fac('factura_joasa_2020_09.jpg', 'Total: 3.630 € (3.000 € + IVA)', [0.6, 0.85, 0.05, 0.03], 'tres mil seiscientos treinta'),
           counter(62, 'días entre las dos facturas · 10.890 € con IVA', 'Diez mil ochocientos noventa')],
 (23, 2): [fac('factura_joasa_2020_09.jpg', 'El concepto, en las dos facturas', [0.37, 0.545, 0.22, 0.09], 'con el mismo concepto')],
 (23, 3): [tres('Lo que dice el papel · lo que dicen las fuentes', [
     dict(h='El papel', color=VERDE, items=['Prestación de servicios para escanear, datar, fechar y organizar un fichero documental para una página web', '6.000 € + IVA (30-6-2020) y 3.000 € + IVA (1-9-2020)']),
     dict(h='Fuentes cercanas a Bono', color=ROJO, items=['Esos trabajos nunca se hicieron', 'El texto ocultaba la mediación ante el Gobierno', 'Versión de El Confidencial y de esas fuentes']),
     dict(h='Bono', color=ARENA, items=['No ha respondido a las preguntas del diario'])], 'Según El Confidencial')],
 (23, 4): [kw('EL PAPEL PRUEBA LO QUE PONE', 'No prueba por sí solo que el trabajo no se hiciera ni que fuera por licencias', 'La factura prueba'),
           A('nw_solar_aerea', 'mil doscientos trece megavatios'),
           tline('Lo que cuenta el diario', [['30-6-2020', 'Primera factura'], ['1-9-2020', 'Segunda factura'], ['2024', 'Permisos para 1.213 MW'], ['2020', '+50 facturas similares']], 'Y asegura que Joasa')],
 (24, 0): [a('balanza', 'Aviso legal'), lista('Aviso legal', [['Fuentes', 'Informaciones de El Confidencial, El Español, The Objective y otros, atribuidas'], ['Estado', 'No son hechos probados judicialmente'], ['Bono', 'Goza de presunción de inocencia'], ['DocuVox', 'No afirma delito alguno; las valoraciones son opinión'], ['Rectificación', 'Escríbenos y lo publicaremos']], 'Este documental recoge'), kw('AVISO LEGAL', 'Informaciones atribuidas · presunción de inocencia', 'Si te sientes aludido')],
})
RESP = {(3, 5): dict(secs=3.5, shots=[A('nw_la_mancha', None)]), (7, 0): dict(secs=3.5, shots=[a('cajas_coche', None)]),
        (8, 2): dict(secs=3.5, shots=[a('camara_acorazada', None)]), (14, 2): dict(secs=3.0, shots=[a('notaria', None)]), (19, 5): dict(secs=3.5, shots=[a('reloj_espera', None)])}
GAP = {(2, 0): 6.8, (19, 2): 7.0, (4, 8): 2.5, (6, 2): 1.8, (12, 0): 1.4, (3, 4): 1.4, (3, 10): 1.4, (4, 5): 1.3, (4, 9): 1.4, (5, 3): 1.2, (6, 5): 1.6, (6, 8): 1.8, (7, 5): 1.6, (8, 1): 1.4, (11, 2): 1.2, (13, 2): 1.2, (14, 0): 1.4, (19, 3): 1.8, (19, 6): 1.8, (19, 8): 1.4}
# Música: Leyenda abre; Goyescas en el contexto biográfico; Rondeña en el misterio de las cajas; clima en la parte documental; Leyenda cierra.
MUS = {(1, 0): ('tema', 0.0), (3, 5): ('capitulo', 20.0), (4, 0): ('clima', 0.0), (6, 3): ('tension', 60.0), (7, 0): ('clima', 40.0), (8, 2): ('tension', 140.0),
       (14, 2): ('clima', 70.0), (19, 2): ('capitulo', 100.0), (19, 5): ('tema', 100.0)}
CAP = {(23, 0): 'Las facturas de «escanear»', (24, 0): 'Aviso legal', (1, 0): 'La exclusiva', (3, 5): 'Quién es Bono', (4, 0): 'Qué dice El Confidencial', (4, 7): '¿Qué es un permiso solar?', (5, 2): 'La sociedad y el dinero', (6, 3): 'El permiso que sí se concedió',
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
    if n == 6:   # el párrafo 6 (BOE) se sustituye por v21: la resolución es del 2-8-2024 pero se publicó en el BOE el 5-10-2024
        k = next(i for i, (_, _, g_) in enumerate(out) if 6 in g_)
        assert out[k][2] == [6], f'el párrafo 6 de la unidad 6 no queda aislado en su corte: {out[k][2]}'
        out[k] = (f'jobs/{JID}/voces/v21.mp3', None, [6])
    if n == 3:   # el párrafo 6 (1983) se sustituye por v20
        k = next(i for i, (_, _, g_) in enumerate(out) if 6 in g_)
        assert out[k][2] == [6], f'el párrafo 6 de la unidad 3 no queda aislado en su corte: {out[k][2]}'
        out[k] = (f'jobs/{JID}/voces/v20.mp3', None, [6])
    return out

units, chapters = [], []
_seq = []
for _c in RAFAGA: units.append(clip(_c))
for e in SEQ:
    if e['k'] == 'R':
        if e['clip'] not in SKIP_CLIPS: units.append(clip(e['clip']))
        continue
    n = e['n']; ps = paras(e)
    _last = max(x for x in range(len(ps)) if (n, x) not in DROP)
    for mp3, tramo, g in piezas_de(e):
        g = [x for x in g if (n, x) not in DROP]
        if not g: continue
        # unir con el siguiente grupo de la misma pieza si algún párrafo no tiene plano
        txt = '\n\n'.join(NEWTXT.get((n, x), ps[x]) for x in g); shots = []
        for x in g:
            for s in S[(n, x)]:
                if s.get('at'): assert s['at'] in NEWTXT.get((n, x), ps[x]), f'ancla «{s["at"]}» no está en {(n, x)}: {ps[x][:80]}'
                shots.append({a: b for a, b in s.items() if b is not None})
        first = (n, g[0])
        if first in RESP: units.append(dict(k='M', secs=RESP[first]['secs'], shots=[{kk: vv for kk, vv in s.items() if vv is not None} for s in RESP[first]['shots']]))
        if first in MUS: tr_, off = MUS[first]; units.append(dict(k='B', track=tr_, offset=off))
        tag = '[lectura] ' if n in LECTURA else '[serious] '
        u = dict(k='N', n=n, text=tag + txt, url=mp3, shots=shots, gap=GAP.get((n, g[-1]), 1.1 if g[-1] == _last else 0.7))
        if tramo: u['clip'] = tramo
        for x in g:
            if (n, x) in CAP: chapters.append(dict(unit=len(units), title=CAP[(n, x)]))
        if first in INS: units.append(clip(INS[first]))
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
_seq = [sh_.get('ai') for u_ in units for sh_ in u_.get('shots', []) if sh_.get('ai')]
from collections import Counter
_bad = [(k_, c_) for k_, c_ in Counter(_seq).items() if c_ > 3]
_near = [(i_, _seq[i_]) for i_ in range(len(_seq)) for j_ in range(max(0, i_ - 3), i_) if _seq[j_] == _seq[i_]]
print('AVISO usos>3:', _bad, '· cercanos:', _near)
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
