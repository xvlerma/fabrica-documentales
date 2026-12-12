# -*- coding: utf-8 -*-
"""Largo Caballero: ¿quién dio la orden de Paracuellos? Construye job.json. Uso: python3 jobs/largo_caballero/build.py [stage]
Voz: 22 unidades ElevenLabs (voz_plan.json, voces/v01..v22), partidas por párrafo con fabrica/cortes.py (sin regenerar).
Imagen: retratos y archivo real con ficha revisada, recreaciones IA aprobadas (auditoria_visual.json; sin rótulo de lugar) y tarjetas.
Asignación: anclas por frase; tarjetas y retratos fijados a mano donde la locución los motiva; el resto lo reparte un asignador por etiquetas."""
import json, os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'fabrica'))
import cortes
HERE = os.path.dirname(os.path.abspath(__file__)); JID = 'largo_caballero'
stage = sys.argv[1] if len(sys.argv) > 1 else 'cast'
J = lambda f: json.load(open(os.path.join(HERE, f), encoding='utf-8'))
AI = J('recursos.json')['ai']; AUD = J('auditoria_visual.json')
NU = 22
PS = [[p.strip() for p in open(os.path.join(HERE, 'voz_texto', f'{n + 1:02d}.txt'), encoding='utf-8').read().split('\n\n') if p.strip()] for n in range(NU)]
IMG = f'jobs/{JID}/archivo/img/'
LT = []                                      # rótulos de nombre (para rotulos_evidencia.json)

def A(k, **kw):
    assert k in AI and AUD.get(k, {}).get('estado') in ('aprobada', 'revisable'), f'imagen IA no aprobada: {k}'
    return dict(ai=AI[k], **kw)
def L(name, lt=None, **kw):
    assert os.path.exists(os.path.join(HERE, 'archivo', 'img', name + '.jpg')), name
    f = json.load(open(os.path.join(HERE, 'archivo', 'img', name + '.json')))
    assert f.get('revisado') and f.get('uso') in ('OK', 'RETRATO'), f'ficha no revisada: {name}'
    d = dict(image=IMG + name + '.jpg', **kw)
    if lt: d['lt'] = list(lt); d['lt_at'] = 0.3; LT.append((name, lt, f))
    return d
def C(card): return dict(card=card)
def ficha(name, role): return C(dict(type='ficha', name=name, role=role))
def lista(header, items): return C(dict(type='list', header=header, items=items))
def versus(title, l, r, ll=(), lr=()): return C(dict(type='versus', title=title, left=dict(name=l, lines=list(ll), color=ROJO), right=dict(name=r, lines=list(lr), color=AZUL)))
def counter(to, label): return C(dict(type='counter', to=to, label=label))
def tline(header, ev): return C(dict(type='timeline', header=header, events=ev, anim='rapida'))
def quote(text, attrib): return C(dict(type='quote', text=text, attrib=attrib))
def mapa(title, bbox, pts): return C(dict(type='map', title=title, bbox=bbox, pulse=True, anim='rapida', points=[dict(name=n, lon=x, lat=y) for n, x, y in pts], arrows=[], links=[]))
ROJO = [170, 60, 50]; AZUL = [88, 128, 176]
ESP = [-10.5, 35.3, 5.0, 44.3]; MAD = ('Madrid', -3.70, 40.42); VAL = ('Valencia', -0.38, 39.47)

# ---- etiquetas de las imágenes IA ----
TAGS = dict(
 val_convoy_noche='convoy coches noche gobierno valencia salida', val_milicianos_barricada='milicias barricadas calle comites patrullas',
 val_estuquista='estuquista oficio yeso obrero trabajo infancia', val_barcelona_1937='barcelona barricadas poum cnt mayo',
 val_sachsenhausen='campo detenido gestapo prisionero', madrid_asedio='madrid asedio artilleria defensa franco',
 autobuses_noche_carretera='autobuses sacas presos noche carretera', barranco_paracuellos='paracuellos fusilamientos barranco matanzas',
 asamblea_ugt_1910='ugt sindicato afiliados asamblea', huelga_1917='huelga general condena 1917', penal_cartagena_1917='carcel penal cartagena celda condena',
 dictadura_1925='primo dictadura consejo estado', republica_1931='republica proclamacion monarquia abril multitud', mitin_1933='mitin discurso revolucion calle',
 asturias_1934='asturias insurreccion octubre huelga', junta_defensa_mesa='junta defensa miaja mapas mesa', melchor_puerta_prision='melchor presos prision angel',
 prision_alicante='alicante prision jose antonio', frontera_1939='frontera exilio francia cruza', refugiados_costa='exilio refugiados francia',
 despacho_valencia='despacho valencia gobierno ministro guerra', carcel_modelo_exterior_v2='carcel presos modelo prision cruz roja',
 consejo_ministros_1936_v2='consejo ministros gobierno comunistas cnt', cortes_hemiciclo_v2='cortes elecciones congreso coalicion',
 entierro_1978_v2='restos funeral entierro madrid regreso', jurado_mixto_1932_v2='jurados mixtos ministerio trabajo leyes contrato',
 rotativa_prensa_v2='prensa apodo lenin periodicos', tribunal_1935_v2='tribunal proceso absolucion juicio rebelion')
assert set(TAGS) == set(AI), (set(AI) ^ set(TAGS))
# retratos y archivo real: (ficha, etiquetas obligatorias para entrar en el reparto automático)
REAL = dict(caballero_1911='caballero joven', caballero_1927='caballero dictadura', caballero_1930s='caballero ministro presidente',
            prieto_1936='prieto', besteiro_1917='besteiro', besteiro_joven='besteiro', besteiro_1930='besteiro',
            pablo_iglesias_1923='iglesias pablo', asturias_detenidos='asturias detenidos insurreccion', cartel_cnt_ugt='ugt cnt sindicato',
            azana_1933='azana presidente', gobierno_azana_1933='ministerio trabajo consejo ministros republica leyes', negrin_1920s='negrin hacienda', miaja='miaja junta defensa',
            companys='companys catalan', gilrobles='gilrobles ceda derecha', melchor_rodriguez='melchor prisiones angel', madrid_milicianos='madrid milicias asedio defensa',
            madrid_combate_calle='madrid asedio defensa calle', madrid_ciudad_universitaria='madrid asedio defensa', octavilla_5_regimiento='madrid milicias defensa',
            araquistain_retrato='araquistain consejero', la_voz_elecciones_1936='elecciones frente popular febrero', claridad_1935='claridad revista araquistain socialista',
            leviatan_1934='leviatan revista araquistain', sachsenhausen_memorial='sachsenhausen campo',
            caballero_retrato='caballero presidente ministro guerra', caballero_1927b='caballero dictadura', prieto_retrato='prieto', besteiro_biblioteca='besteiro',
            besteiro_retrato='besteiro', pablo_iglesias_fundador='iglesias pablo')


# ---- cronología: en qué unidades (índice 0-based) puede aparecer cada recurso en el reparto automático (coherencia imagen-locución) ----
ALLOW = dict(
 val_convoy_noche={0, 13, 15}, val_milicianos_barricada={13, 15, 16, 17}, val_estuquista={0, 2}, val_barcelona_1937={17}, val_sachsenhausen={19},
 madrid_asedio={0, 15, 16}, autobuses_noche_carretera={0, 16}, barranco_paracuellos={16}, asamblea_ugt_1910={2, 3}, huelga_1917={2, 3, 9},
 penal_cartagena_1917={2, 3}, dictadura_1925={4}, republica_1931={5, 6}, mitin_1933={7, 11, 12}, asturias_1934={9, 10}, junta_defensa_mesa={15, 16},
 melchor_puerta_prision={16}, prision_alicante={14}, frontera_1939={19}, refugiados_costa={19}, despacho_valencia={13, 14, 15, 17, 18}, carcel_modelo_exterior_v2={14, 16},
 consejo_ministros_1936_v2={13, 14, 17, 18}, cortes_hemiciclo_v2={5, 6, 7, 11, 12}, entierro_1978_v2={19, 21}, jurado_mixto_1932_v2={5}, rotativa_prensa_v2={7, 8}, tribunal_1935_v2={10, 20},
 prieto_1936={4, 11, 12, 13, 14}, prieto_retrato={4, 11, 12, 13, 14}, besteiro_1917={3, 7}, besteiro_joven={3, 7}, besteiro_1930={3, 7}, besteiro_biblioteca={3, 7}, besteiro_retrato={3, 7},
 pablo_iglesias_1923={2, 4}, pablo_iglesias_fundador={2, 4}, asturias_detenidos={9, 10}, cartel_cnt_ugt={3, 9}, azana_1933={11, 13}, gobierno_azana_1933={5, 6},
 negrin_1920s={13, 17, 18}, miaja={15, 16}, companys={9}, gilrobles={9, 11}, melchor_rodriguez={16}, madrid_milicianos={0, 15, 16}, madrid_combate_calle={15, 16},
 madrid_ciudad_universitaria={0, 15, 16}, octavilla_5_regimiento={0, 15, 16}, araquistain_retrato={7}, la_voz_elecciones_1936={11, 12}, claridad_1935={7, 11}, leviatan_1934={7, 9},
 sachsenhausen_memorial={19})
for _k in ('mitin_1933', 'asturias_1934', 'huelga_1917', 'cortes_hemiciclo_v2', 'republica_1931', 'jurado_mixto_1932_v2', 'consejo_ministros_1936_v2', 'despacho_valencia',
           'junta_defensa_mesa', 'madrid_asedio', 'val_convoy_noche', 'rotativa_prensa_v2', 'val_barcelona_1937', 'entierro_1978_v2', 'prieto_1936', 'prieto_retrato',
           'carcel_modelo_exterior_v2', 'autobuses_noche_carretera', 'tribunal_1935_v2', 'val_milicianos_barricada'):
    ALLOW[_k] = set(ALLOW[_k]) | {20, 21}          # conclusión: repaso visual de lo ya contado
# recursos que solo aparecen donde la frase los nombra (fijados a mano)
for _k in ('azana_1933', 'negrin_1920s', 'miaja', 'companys', 'gilrobles', 'melchor_rodriguez', 'melchor_puerta_prision', 'besteiro_1917', 'besteiro_joven', 'besteiro_1930',
           'besteiro_biblioteca', 'besteiro_retrato', 'claridad_1935', 'leviatan_1934', 'la_voz_elecciones_1936', 'val_barcelona_1937', 'val_sachsenhausen', 'sachsenhausen_memorial',
           'refugiados_costa', 'araquistain_retrato', 'frontera_1939', 'entierro_1978_v2', 'prision_alicante'):
    ALLOW[_k] = set()
ALLOW['leviatan_1934'] = {8}; ALLOW['claridad_1935'] = {8}
ALLOW['prieto_1936'] = {4, 11, 14}; ALLOW['prieto_retrato'] = {14}; ALLOW['pablo_iglesias_1923'] = ALLOW['pablo_iglesias_fundador'] = {2}
ALLOW['val_convoy_noche'] = {0, 15}; ALLOW['autobuses_noche_carretera'] = {0, 15, 16}; ALLOW['barranco_paracuellos'] = {15, 16}; ALLOW['huelga_1917'] = {2, 3, 20, 21}
ALLOW['madrid_asedio'] = set(ALLOW['madrid_asedio']) | {13}; ALLOW['madrid_milicianos'] = set(ALLOW['madrid_milicianos']) | {13}; ALLOW['octavilla_5_regimiento'] = set(ALLOW['octavilla_5_regimiento']) | {13}; ALLOW['val_milicianos_barricada'] = {12, 13, 15, 16, 17, 20, 21}
CABALLERO = {'caballero_1911', 'caballero_1927', 'caballero_1927b', 'caballero_1930s', 'caballero_retrato'}

# ---- plan por unidad: etiquetas temáticas ----
T = {0: 'madrid valencia convoy noche asedio', 1: 'caballero leyenda guerra', 2: 'caballero joven estuquista infancia ugt sindicato huelga condena penal carcel', 3: 'ugt sindicato afiliados asamblea besteiro',
     4: 'primo dictadura consejo estado prieto caballero dictadura', 5: 'republica ministerio trabajo leyes jurados contrato caballero ministro', 6: 'cortes coalicion',
     7: 'cortes elecciones mitin revolucion besteiro caballero', 8: 'prensa apodo lenin caballero', 9: 'asturias octubre insurreccion huelga detenidos', 10: 'tribunal proceso absolucion caballero',
     11: 'prieto cortes elecciones mitin caballero', 12: 'caballero mitin guerra', 13: 'consejo ministros gobierno valencia cnt comunistas caballero ministro presidente',
     14: 'alicante prision jose antonio', 15: 'madrid asedio valencia convoy junta defensa carcel presos', 16: 'junta defensa carcel cruz roja melchor presos autobuses paracuellos',
     17: 'barcelona poum cnt consejo ministros barricadas', 18: 'consejo ministros caballero', 19: 'frontera exilio francia gestapo campo detenido restos funeral', 20: 'caballero cortes tribunal', 21: 'caballero entierro restos'}
# fijados: (unidad idx 0-based) -> [(ancla, plano)]; ancla = (párrafo, frase) | texto literal presente en la unidad
PIN = {
 0: [((0, 0), ficha('6 de noviembre de 1936', 'Madrid · las tropas de Franco, a pocos kilómetros del centro')),
     ('Van hacia Valencia', mapa('Madrid · Valencia', ESP, [MAD, VAL])),
     ('un hombre de sesenta y siete años', L('caballero_1930s')),
     ('Al día siguiente, el siete', A('autobuses_noche_carretera')),
     ],
 1: [((0, 0), L('caballero_1927', lt=('Francisco Largo Caballero', 'Presidente del Gobierno y ministro de la Guerra'))), ('Al final podrás juzgar tú', ficha('La pregunta', '¿Qué parte de lo que pasó fue suya, y qué parte no?'))],
 2: [((0, 0), ficha('15 de octubre de 1869', 'Nace Francisco Largo Caballero · Chamberí, Madrid')), ('Su familia era humilde', A('val_estuquista')),
     ('En mil ochocientos noventa', L('caballero_1911')),
     ('fundado por Pablo Iglesias', L('pablo_iglesias_1923', lt=('Pablo Iglesias', 'Fundador del Partido Socialista'))),
     ('Aróstegui, su biógrafo', ficha('Aróstegui', 'Biógrafo de Largo Caballero · lo define como «pablista», heredero de Pablo Iglesias')),
     ('Y sus cuatro dirigentes', lista('Condenados en 1917', [['Julián Besteiro', 'Penal de Cartagena'], ['Anguiano', 'Penal de Cartagena'], ['Saborit', 'Penal de Cartagena'], ['Largo Caballero', 'Penal de Cartagena']])),
     ('En mil novecientos diecisiete', A('huelga_1917'))],
 3: [('ya entonces comparte celda con Besteiro', L('besteiro_biblioteca', lt=('Julián Besteiro', 'Presidente de la UGT · rival de Largo Caballero desde 1933'))),
     ('de unos cien mil afiliados', counter(200000, 'afiliados de la UGT hacia 1920 · el doble en dos años'))],
 4: [('Septiembre de mil novecientos veintitrés', ficha('Septiembre de 1923', 'Golpe de Estado de Primo de Rivera · se disuelven las Cortes')),
     ('Su defensa era práctica', versus('La dictadura de Primo de Rivera', 'Largo Caballero', 'Prieto', ['entra en el Consejo de Estado (1924)', '«desde dentro se protege mejor a los obreros»'], ['dimite de la Ejecutiva del PSOE', 'el 25 de octubre, en protesta'])),
     ('Prieto lo vio de otra manera', L('prieto_1936', lt=('Indalecio Prieto', 'Dirigente socialista · rival de Largo Caballero'))),
     ('En el verano de mil novecientos veintinueve', L('caballero_1927'))],
 5: [((0, 0), ficha('Abril de 1931', 'Cae la monarquía · Segunda República')),
     ('Largo Caballero es el primer ministro de Trabajo', L('caballero_1927b')),
     ('Durante dos años y medio', L('gobierno_azana_1933')),
     ('Con él se aprueba', lista('Su obra como ministro de Trabajo', [['Ley de Contrato de Trabajo', ''], ['Jurados mixtos', 'patronos y obreros resuelven conflictos'], ['Términos municipales', 'defensa de los jornaleros'], ['Laboreo forzoso', 'defensa de los jornaleros']])),
     ('En octubre de mil novecientos treinta y dos', ficha('Octubre de 1932', 'Largo Caballero, presidente del Partido Socialista'))],
 7: [((0, 0), tline('Del Gobierno a la calle · 1933-1934', [['Sep 1933', 'Se rompe la coalición'], ['Nov 1933', 'Gana la derecha'], ['5 nov 1933', 'Mitin en Jaén'], ['Ene 1934', 'Mitin en Madrid']])),
     ('El cinco de noviembre, en Jaén', ficha('Jaén · 5 de noviembre de 1933', 'Para él, la clase obrera es la única que puede redimir a la Humanidad')),
     ('Los historiadores discuten', versus('¿Por qué cambió?', 'Fuentes', 'Aróstegui', ['influencia de su consejero Luis Araquistáin'], ['no fue un viraje: un movimiento defensivo'])),
     ('Aróstegui, su biógrafo, sostiene', L('claridad_1935')),
     ('Juan Francisco Fuentes', L('araquistain_retrato', lt=('Luis Araquistáin', 'Consejero de Largo Caballero'))),
     ('Besteiro, por su parte', L('besteiro_1930', lt=('Julián Besteiro', 'Moderado · derrotado en la UGT en enero de 1934')))],
 8: [((0, 0), quote('el Lenin español y su equívoco adjunto', 'Stanley Payne · título de un capítulo')),
     ('Paul Preston matiza', ficha('Paul Preston', 'Su leninismo era «sobre todo verbal»'))],
 9: [((0, 0), L('gilrobles', lt=('José María Gil-Robles', 'Líder de la CEDA · entra en el Gobierno el 4 de octubre de 1934'))), ('En Asturias se convierte', L('asturias_detenidos')),
      ('En Cataluña', L('companys', lt=('Lluís Companys', 'Presidente de la Generalitat de Cataluña'))),
      ('Para los socialistas, es la señal', ficha('La señal', 'Huelga general · en Asturias, insurrección armada · en Cataluña, un «Estado catalán»')),
      ('Esa es la lectura de Marta Bizcarrondo', ficha('Marta Bizcarrondo', 'Octubre del 34 fue una reacción defensiva ante la CEDA')),
      ('Es la tesis de Stanley Payne', ficha('Payne · Álvarez Tardío · Villa García', 'Fue la ruptura del pacto constitucional')),
      ('Aquí solo nos importa', ficha('La pregunta', '¿Qué papel tuvo Largo Caballero en Octubre del 34?')),
      ('Dos lecturas enfrentadas', versus('Dos lecturas de Octubre del 34', 'Reacción defensiva', 'Ruptura del pacto', ['Marta Bizcarrondo y buena parte de la historiografía de izquierdas'], ['Payne, Álvarez Tardío y Villa García'])),
      ('La primera', A('asturias_1934')), ('Si quieres el relato completo', L('cartel_cnt_ugt'))],
 10: [((0, 0), tline('Su proceso', [['14 oct 1934', 'Detenido'], ['1934-35', 'Procesado por rebelión militar'], ['30 nov 1935', 'Absuelto por falta de pruebas']])),
      ('Salvador de Madariaga', ficha('Salvador de Madariaga', 'Liberal y republicano · con aquel alzamiento, la izquierda perdió la autoridad moral'))],
 11: [((0, 0), ficha('El Partido Socialista, roto en dos', 'Prieto, moderado · Largo Caballero, radical')),
      ('Piensa lo que significa', ficha('Lo que significa', 'El socialista más capaz de frenar el desorden no pudo gobernar por la oposición de su propio partido')),
      ('En Linares', ficha('Linares · enero de 1936', 'Para ser socialista hay que ser marxista')),
      ('En diciembre de mil novecientos treinta y cinco', ficha('Diciembre de 1935', 'Prieto sale de una reunión del Comité Nacional con un portazo')),
      ('Ganan los partidos', L('la_voz_elecciones_1936')),
      ('Llegan las elecciones', ficha('Febrero de 1936', 'Ganan los partidos del Frente Popular · Largo Caballero no entra en el Gobierno')),
      ('el candidato natural es Prieto', L('prieto_retrato')),
      ('En Alicante', ficha('Alicante · 30 de enero de 1936', 'Si triunfan las derechas, habrá que ir a la guerra civil'))],
 12: [('Atención al condicional', ficha('Un condicional', 'Si triunfan las derechas, habrá que ir a la guerra civil: una advertencia, no una orden')),
      ('Es la misma frontera', ficha('La frontera de Octubre', 'Anunciar no es ordenar · pero tampoco es lo mismo que callar')),
      ('Cinco meses después', ficha('18 de julio de 1936', 'El Ejército se levanta contra la República'))],
 13: [((0, 0), ficha('4 de septiembre de 1936', 'Cae el Gobierno de Giral · Largo Caballero, jefe del Gobierno y ministro de la Guerra')),
      ('A su lado', lista('El Gobierno de septiembre de 1936', [['Negrín', 'Hacienda'], ['Prieto', 'Marina y Aire'], ['Álvarez del Vayo', 'Estado'], ['Ángel Galarza', 'Gobernación']])),
      ('llama al hombre más fuerte', L('azana_1933', lt=('Manuel Azaña', 'Presidente de la República'))),
      ('En noviembre integra a la CNT', ficha('Noviembre de 1936', 'Por primera vez, ministros anarquistas en un Gobierno de España'))],
 14: [((0, 0), ficha('20 de noviembre de 1936', 'Fusilamiento de José Antonio Primo de Rivera · cárcel de Alicante')),
      ('Primo de Rivera, el fundador', A('prision_alicante')),
      ('Dos versiones, una sola fecha', ficha('Dos versiones, una fecha', '20 de noviembre de 1936 · ningún documento decide entre ellas')),
      ('¿Pesó Largo Caballero', ficha('La pregunta', '¿Pesó Largo Caballero en la decisión? Las fuentes se contradicen')),
      ('Pero Prieto, y el propio', ficha('La otra versión', 'Prieto y las memorias de Largo Caballero: se enteraron después, por un telegrama')),
      ('Y que Largo Caballero se negó', ficha('El «enterado»', 'Se negó a firmarlo: le repugnaba un hecho ya consumado')),
      ('Mientras no aparezca', ficha('Veredicto', 'Ningún documento decide entre las dos versiones')),
      ('El historiador José María Zavala', versus('Dos versiones', 'José María Zavala', 'Prieto y las memorias', ['el jefe del Gobierno presionó para que se ejecutara'], ['se enteraron después, por un telegrama']))],
 15: [((0, 0), ficha('Principios de noviembre de 1936', 'Las columnas de Franco, a las puertas de Madrid')),
      ('presidida por Miaja', L('miaja', lt=('José Miaja', 'General · presidente de la Junta de Defensa de Madrid'))),
      ('Los anarquistas de la CNT madrileña', quote('Viva Madrid sin Gobierno', 'Consigna de la CNT madrileña')),
      ('La Consejería de Orden Público', ficha('Santiago Carrillo', 'Consejero de Orden Público de la Junta de Defensa · 21 años')),
      ('¿Cuántos fueron?', counter(2000, 'desde unos 2.000 · la cifra total sigue en disputa'))],
 16: [('Segundo: la Junta', ficha('Segundo Serrano Poncela', 'Director de Seguridad · firmaba los traslados')),
      ('Cuarto: Corral', ficha('Pedro Corral', 'Señala también una responsabilidad última de Largo Caballero')),
      ('Y fue reprendido', A('melchor_puerta_prision')),
      ('quien sí detuvo las sacas', ficha('Melchor Rodríguez', '«El Ángel Rojo» · anarquista y católico · delegado de Prisiones · detiene las sacas')),
      ('Lo que queda cuando se separan', lista('Lo que se sabe', [['Hecho', 'las sacas ocurren con su Gobierno en el poder'], ['No consta', 'que Largo Caballero ordenara Paracuellos'], ['Sí consta', 'que su Gobierno no lo evitó a tiempo'], ['En disputa', 'cuánto pudo y cuánto sabía']]))],
 17: [((0, 0), ficha('Febrero de 1937', 'Cae Málaga')), ('Entre el tres y el ocho de mayo', tline('Barcelona · mayo de 1937', [['3 mayo', 'Comienzan los combates'], ['8 mayo', 'Terminan las barricadas'], ['17 mayo', 'Dimite Largo Caballero']])),
      ('La CNT y el POUM de un lado', A('val_barcelona_1937')),
      ('Y ahora recuerda aquel retrato', ficha('El retrato del principio', 'Un hombre pragmático, que pacta con quien hace falta, pero que no se deja imponer')),
      ('Cuando la crisis llega', ficha('Consejo de Ministros', 'Los ministros comunistas exigen disolver el POUM · Largo Caballero se niega')),
      ('El diecisiete de mayo', ficha('17 de mayo de 1937', 'Dimite · Azaña encarga formar Gobierno a Juan Negrín')),
      ('Azaña encarga formar Gobierno', L('negrin_1920s', lt=('Juan Negrín', 'Ministro de Hacienda · presidente del Gobierno desde mayo de 1937')))],
 18: [((0, 0), ficha('¿Legalidad o poder personal?', 'Sus defensores: legalidad republicana · los comunistas de la época: poder personal'))],
 19: [((0, 0), ficha('1937-1939', 'La guerra la perderá la República sin él')), ('En enero de mil novecientos treinta y nueve', A('frontera_1939')), ('En febrero de mil novecientos cuarenta y tres', ficha('Febrero de 1943', 'La Gestapo lo detiene')), ('En julio de ese año', A('val_sachsenhausen')),
      ('Y allí lo encuentra', L('sachsenhausen_memorial')), ('El Lenin español, liberado', ficha('La ironía de la historia', 'Liberado por el ejército de Lenin')),
      ('Vive un año más', tline('El final', [['Ene 1939', 'Cruza la frontera francesa'], ['Feb 1943', 'La Gestapo lo detiene'], ['Jul 1943', 'Campo de Sachsenhausen'], ['24 abr 1945', 'Liberado'], ['23 mar 1946', 'Muere en París']])),
      ('Sus restos vuelven', A('entierro_1978_v2'))],
 20: [('Una: entre', ficha('Una', '1933-1936 · eligió la vía revolucionaria cuando había hecho funcionar la vía legal')),
      ('Dos: en mayo', ficha('Dos', 'Mayo de 1936 · su facción impidió que Prieto presidiera un Gobierno')),
      ('Tres: como jefe de Gobierno', ficha('Tres', 'Presidió la zona republicana en su año más violento · no consta que ordenara Paracuellos')),
      ('Lo que dice su acusación', versus('Acusación y defensa', 'Acusación', 'Defensa', ['anunció una revolución durante tres años', 'impidió a Prieto frenar el desorden'], ['cayó antes de ceder ante los comunistas', 'su leninismo fue más retórica que programa']))],
 21: [('Y cuéntanos en los comentarios', ficha('La pregunta', '¿Dónde pondrías tú la frontera entre anunciar una guerra civil y provocarla?'))],
}
TIT = {0: 'La noche del seis de noviembre', 2: 'El estuquista', 4: 'El consejero de Primo de Rivera', 5: 'El ministro de la ley', 7: 'El giro', 9: 'Octubre del treinta y cuatro',
       11: 'El año de la advertencia', 13: 'Presidente en guerra', 14: 'El caso de José Antonio', 15: 'Madrid, Paracuellos y la huida a Valencia',
       17: 'Mayo de mil novecientos treinta y siete', 19: 'Sachsenhausen', 20: '¿Qué sostenemos?'}
RESP = {7: dict(secs=3.0, shots=[A('mitin_1933')]), 15: dict(secs=3.2, shots=[A('madrid_asedio')]), 19: dict(secs=3.0, shots=[A('refugiados_costa')])}
MUS = {0: ('tema', 0.0), 2: ('capitulo', 30.0), 5: ('tema', 114.0), 7: ('tension', 120.0), 11: ('capitulo', 120.0), 13: ('tension', 60.0), 14: (None, None),
       15: ('tension', 200.0), 17: ('capitulo', 100.0), 19: ('tema', 114.0), 20: ('capitulo', 30.0)}
assert len(PS) == NU

# ---- asignador ----
ERR = []
WPS = 2.5
def frases(n):
    out = []
    for p, par in enumerate(PS[n]):
        for s_, f in enumerate([f for f in re.split(r'(?<=[.!?…»])\s+', par) if f.strip()]):
            out.append((p, s_, f))
    fin = []
    def parte(p, s_, f):
        w = f.split()
        if len(w) <= 24: fin.append((p, s_, f)); return
        mid = len(w) // 2; best = None
        for j in range(6, len(w) - 6):
            if w[j].lower() in ('que', 'y', 'pero', 'porque', 'con', 'cuando', 'donde', 'como', 'mientras', 'si', 'sin', 'para'):
                if best is None or abs(j - mid) < abs(best - mid): best = j
        j = best if best is not None else mid
        parte(p, s_, ' '.join(w[:j])); parte(p, s_, ' '.join(w[j:]))
    for p, s_, f in out: parte(p, s_, f)
    return fin
def posicion(n, fr, a):
    if isinstance(a, tuple):
        for i, (p, s_, f) in enumerate(fr):
            if (p, s_) == a: return (i, 0), f[:34]
        ERR.append(f'U{n}: ancla {a}'); return (0, 0), fr[0][2][:34]
    for i, (p, s_, f) in enumerate(fr):
        k = f.find(a)
        if k >= 0: return (i, k), f[k:k + 34]
    for i in range(len(fr) - 1):
        j = (fr[i][2] + ' ' + fr[i + 1][2]).find(a)
        if j >= 0: return (i, j), a[:34]
    ERR.append(f'U{n}: «{a}» no está'); return (0, 0), fr[0][2][:34]

USOS = {}; RECI = []
POOL = {k: ('ai', TAGS[k]) for k in AI}
POOL.update({k: ('real', v) for k, v in REAL.items()})
def clave(sh):
    if sh.get('ai'): return next((k for k in AI if AI[k] == sh['ai']), None)
    if sh.get('image'): return os.path.basename(sh['image'])[:-4]
    return str(sh.get('card'))
def elegir(tags, t, unidad, excl=()):
    cand = []
    for k, (kind, tg) in POOL.items():
        if k in RECI[-5:] or k in excl: continue
        if k in CABALLERO:
            ok = k != 'caballero_1911' or unidad in (2, 3)
        else: ok = unidad in ALLOW.get(k, ())
        if not ok: continue
        sc = sum(len(tags) - tags.index(x) for x in set(tg.split()) & set(tags))
        u = USOS.get(k, [])
        if len(u) >= 3: continue
        pen = (300 if u and t - u[-1] < 430 else 0) + len(u) * 8 - sc + (16 if k in CABALLERO else 0)
        cand.append((pen, k))
    cand.sort()
    return cand[0][1] if cand else None
def forma(k):
    return A(k) if POOL[k][0] == 'ai' else L(k)

def forma_pin(x): return A(x) if isinstance(x, str) else x
tcur = 0.0
PLAN = {}
for n in range(NU):
    for _sh in RESP.get(n, {}).get('shots', []):
        _k = clave(_sh); USOS.setdefault(_k, []).append(tcur); RECI.append(_k)
    fr = frases(n); words = sum(len(f.split()) for _, _, f in fr); tags = T[n].split()
    cum = []; c = 0
    for _, _, f in fr: cum.append(c); c += len(f.split())
    anchors = {}
    for a, s_ in PIN.get(n, []):
        pos, at = posicion(n, fr, a); anchors[pos[0]] = ((pos, at), s_)
    last = None
    for i in range(len(fr)):
        if i in anchors: last = cum[i]; continue
        if last is None or cum[i] - last >= 16:
            if i + 1 in anchors and cum[i + 1] - cum[i] < 5: continue
            if i - 1 in anchors and cum[i] - cum[i - 1] < 5 and last is not None: continue
            anchors[i] = (((i, 0), fr[i][2][:34]), None); last = cum[i]
    if 0 not in anchors: anchors[0] = (((0, 0), fr[0][2][:34]), None)
    out = []
    ordenadas = sorted(anchors)
    for ix, i in enumerate(ordenadas):
        (pos, at), s_ = anchors[i]
        tt = tcur + cum[i] / WPS
        if s_ is None:
            sig = [clave(forma_pin(anchors[j][1])) for j in ordenadas[ix + 1:ix + 3] if anchors[j][1] is not None]
            k = elegir(tags, tt, n, excl=sig)
            assert k, f'sin recurso para U{n} t={tt:.0f}: ' + str({kk: (len(USOS.get(kk, [])), kk in RECI[-5:]) for kk in POOL if kk in CABALLERO or n in ALLOW.get(kk, ())})
            s_ = forma(k)
        sh = dict(s_); sh['at'] = at; out.append(sh)
        key = clave(s_); USOS.setdefault(key, []).append(tt); RECI.append(key)
    PLAN[n] = out
    tcur += words / WPS + 1.5

# ---- construcción ----
def limpia(d): return {k: v for k, v in d.items() if v is not None}
units, chapters = [], []
for n in range(NU):
    ps = PS[n]; url = f'jobs/{JID}/voces/v{n + 1:02d}.mp3'
    tramos, grupos = cortes.cortes(os.path.join(HERE, '..', '..', url), ps)
    assert sum(len(g) for g in grupos) == len(ps)
    texts = ['\n\n'.join(ps[k] for k in g) for g in grupos]
    asign = [[] for _ in grupos]; gi = 0
    for sh in PLAN[n]:
        at = sh['at']
        while gi < len(grupos) and at not in texts[gi]: gi += 1
        assert gi < len(grupos), f'ancla «{at}» no está en la unidad {n} o está fuera de orden'
        asign[gi].append(limpia(sh))
    k = 0
    while k < len(grupos):
        if not asign[k] and len(grupos) > 1:
            j = k - 1 if k > 0 else k + 1; lo, hi = min(j, k), max(j, k)
            grupos[lo:hi + 1] = [grupos[lo] + grupos[hi]]; asign[lo:hi + 1] = [asign[lo] + asign[hi]]
            tramos[lo:hi + 1] = [[tramos[lo][0], round(tramos[hi][0] + tramos[hi][1] - tramos[lo][0], 3)]]
            texts[lo:hi + 1] = ['\n\n'.join(ps[x] for x in grupos[lo])]; k = 0; continue
        k += 1
    if n in RESP: units.append(dict(k='M', **RESP[n]))
    if n in MUS: tr, off = MUS[n]; units.append(dict(k='B', **({'track': tr} if tr else {}), **({'offset': off} if off is not None else {})))
    if n in TIT: chapters.append(dict(unit=len(units), title=TIT[n]))
    for g, (ta, td), txt, sh in zip(grupos, tramos, texts, asign):
        u = dict(k='N', n=n + 1, text='[serious] ' + txt, url=url, shots=sh, gap=1.1 if g[-1] == len(ps) - 1 else 0.7)
        if len(grupos) > 1: u['clip'] = [ta, td]
        units.append(u)

assert not ERR, ERR
cs = json.load(open(os.path.join(HERE, '..', 'calvosotelo', 'job.json'), encoding='utf-8'))
job = dict(id=JID, title='Largo Caballero: ¿quién dio la orden de Paracuellos? | Documental completo', channel='DocuVox', stage=stage, perfil='editorial',
           align=True, align_model='small', no_pad=True, reuse={'max': 3, 'gap': 420}, auto_sfx={}, sfx_max=0,
           max_shot=9.5, partir_largos=False, min_shot=1.6, anchor_lead=0.1,
           theme={'base': 'guerra_moderna', 'grade': 'neutro', 'dim': [158, 158, 150]},
           music={k: v for k, v in cs['music'].items() if k != 'clima'}, audio=cs['audio'], tempo=1.0, parts=3, codec='hevc', max_kbps=750, audio_kbps='112k',
           intro=['assets/intro/docuvox.mp4'], seed=1936, seguro=True, chapters=chapters, units=units)
if os.environ.get('RERENDER'): job['permitir_rerender'] = os.environ['RERENDER']
json.dump(job, open(os.path.join(HERE, 'job.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
# evidencia de rótulos de nombre (ficha de Commons)
ev, vistos = [], set()
for name, lt, f in LT:
    if name in vistos: continue
    vistos.add(name)
    ctx = next((a for n_, pins in PIN.items() for a, s_ in pins if isinstance(s_, dict) and s_.get('image', '').endswith(name + '.jpg') and s_.get('lt')), '')
    ev.append(dict(recurso=IMG + name + '.jpg', rotulo=lt[0], subtitulo=lt[1], contexto=('tres ministros de la CEDA' if name == 'gilrobles' else (ctx if isinstance(ctx, str) and ctx else lt[0])), estado='descripcion_ficha',
                   ficha=IMG + name + '.json', fecha=(__import__('re').search(r'(1[89]\d\d|20\d\d)', f.get('title','') + ' ' + name) or [''])[0] or 'c. 1930', acredita=f"Ficha de Commons: «{f.get('title', '')}»; dominio público."))
json.dump(ev, open(os.path.join(HERE, 'rotulos_evidencia.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
Ns = [u for u in units if u['k'] == 'N']
import collections
print(f'unidades {len(units)} (voz {len(Ns)}, música {sum(u["k"] == "B" for u in units)}) · planos {sum(len(u.get("shots", [])) for u in units)} · capítulos {len(chapters)}')
print('usos máx:', collections.Counter(len(v) for v in USOS.values()))
print('IA sin usar:', [k for k in AI if k not in USOS])
