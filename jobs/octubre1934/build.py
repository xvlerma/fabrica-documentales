# -*- coding: utf-8 -*-
"""EJ19 · Reedición: misma locución y mismo guion, realización nueva (pausas por párrafo, respiros, capítulos, música
dinámica, ambientes, efectos, documentos a pantalla completa, personajes en contexto). Versión EJ18-B: build_ej18b.py.
Construye job.json de «Octubre de 1934». Uso: python3 build.py [stage] (por defecto cast).
Texto: guion.md (solo líneas locutables, sin [V]). Imágenes: IA aprobadas (recursos.json), archivo con licencia revisada (Commons) y tarjetas."""
import json, os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'fabrica'))
import cortes
HERE = os.path.dirname(os.path.abspath(__file__))
stage = sys.argv[1] if len(sys.argv) > 1 else 'cast'
J = lambda f: json.load(open(os.path.join(HERE, f), encoding='utf-8'))
AI = J('recursos.json')['ai']

# ---------- guion -> párrafos numerados ----------
P = [None]
for l in open(os.path.join(HERE, 'guion.md'), encoding='utf-8').read().splitlines():
    if not l.strip() or l.startswith(('#', '>')): continue
    P.append(re.sub(r'\s*\[V[^\]]*\]', '', l).strip())

def _voz(n):  # MP3 versionado si ya existe; si no, marcador que rellena fabrica/voces.py (nunca URLs firmadas)
    rel = f'jobs/octubre1934/voces/v{n:02d}.mp3'
    return rel if os.path.exists(os.path.join(HERE, 'voces', f'v{n:02d}.mp3')) else f'voz:{n:02d}'

# ---------- atajos de planos ----------
def A(k, at=None, **kw):
    k = 'o34_' + k
    assert k in AI, f'falta imagen aprobada {k}'
    return dict(ai=AI[k], at=at, **kw)
ARCH = {'detenidos': 'Arrested workers during the Asturian Revolution, 1934.jpg',
        'branosera': 'Column of Guardias Civiles during the 1934 Asturian Revolution, Brañosera.jpg',
        'ahora': 'Ahora, diario gráfico,17 de octubre 1934.jpg', 'barricadas': 'Barricades in Barcelona, Daily Worker, November 23, 1934.png',
        'commune': 'Asutrias Commune is the Forerunner to Victory in Spain, Daily Worker November 26, 1934.png', 'redada': "Civil Guards Raiding Workers' Homes in Spain, Daily Worker November 29, 1934.png",
        'onrun': 'On the Run! Daily Worker October 10, 1934.png', 'prisioneros': 'Taken Prisoner in Armed Struggles Against Fascist Reigme, Daily Worker, December 15, 1934.png',
        'mg02': '1934-10-17 MUNDO GRÁFICO 02.jpg', 'blindat': "Auto blindat davant d'una façana d'un edifici amb gent al voltant.jpeg", 'mg05': '1934-10-17 MUNDO GRÁFICO 05.jpg', 'mg06': '1934-10-17 MUNDO GRÁFICO 06.jpg'}
def H(k, at=None, **kw): return dict(commons=ARCH[k], at=at, **kw)
def C(card, at=None): return dict(card=card, at=at)
def ficha(name, role, at): return C(dict(type='ficha', name=name, role=role), at)
def quote(text, attrib, at): return C(dict(type='quote', text=text, attrib=attrib), at)
def lista(header, items, at): return C(dict(type='list', header=header, items=items), at)
def versus(title, l, r, at, cl=None, cr=None, ll=(), lr=()): return C(dict(type='versus', title=title, left=dict(name=l, lines=list(ll), color=cl or ROJO), right=dict(name=r, lines=list(lr), color=cr or AZUL)), at)
def counter(to, label, at): return C(dict(type='counter', to=to, label=label), at)
def tline(header, ev, at): return C(dict(type='timeline', header=header, events=ev), at)
def mapa(title, bbox, pts, at, arrows=None): return C(dict(type='map', title=title, bbox=bbox, points=[dict(name=n, lon=x, lat=y) for n, x, y in pts], arrows=arrows or []), at)
def doc(k, title, lines, at, focus=None, source='Mundo Gráfico, 17-10-1934 · dominio público', **kw): return dict(card=dict(type='doc', layout='pleno', commons=ARCH[k], title=title, lines=lines, source=source, focus=focus or [0.1, 0.1, 0.8, 0.6]), at=at, **kw)
def fctx(name, role, at, k, ctx, color=None): return C(dict(type='ficha_ctx', ai=AI['o34_' + k], name=name, role=role, ctx=ctx, **({'color': color} if color else {})), at)
def cap(num, title, sub, k=None, commons=None):
    c = dict(type='capitulo', kicker=f'Capítulo {num}', title=title, sub=sub)
    if k: c['ai'] = AI['o34_' + k]
    if commons: c['commons'] = commons
    return dict(card=c)
ROJO = [170, 60, 50]; AZUL = [88, 128, 176]; AMB = [214, 150, 60]
BCN, MAD, OVI, GIJ, MIE, SAM, TUR, AVI, CEU = ('Barcelona', 2.17, 41.39), ('Madrid', -3.70, 40.42), ('Oviedo', -5.85, 43.36), ('Gijón', -5.66, 43.54), ('Mieres', -5.77, 43.25), ('Sama', -5.69, 43.30), ('Turón', -5.73, 43.20), ('Avilés', -5.92, 43.56), ('Ceuta', -5.32, 35.89)
ESP = [-10.5, 35.5, 4.5, 44.2]; AST = [-6.6, 43.0, -5.2, 43.7]

AMB_C = [214, 150, 60]
SFX = 'assets/sfx/ej18d/'
def fx(n, db): return [SFX + n + '.mp3', db]
TIRO, BOOM, PRENSA = fx('disparo_lejano_resaural', -31), fx('explosion_lejana_qvantor', -32), fx('imprenta_antigua_craigsmith', -31)
AMB = dict(multitud=dict(file=SFX + 'multitud_exterior_vilaplana.mp3', db=-33), murmullo=dict(file=SFX + 'murmullo_hombres_craigsmith.mp3', db=-32),
           rio=dict(file=SFX + 'rio_montana_gremaud.mp3', db=-34))

U = [  # (párrafo inicial, párrafo final, planos) · la música, las pausas y el sonido van en las tablas de realización de abajo
 (1, 2, [dict(card=dict(type='capitulo', ai=AI['o34_d2_escamots'], kicker='Barcelona', title='6 de octubre de 1934', dim=0.5)),
         A('a1_balcon_noche', 'el presidente de la Generalitat', lt=['Palau de la Generalitat', 'Plaça de Sant Jaume · recreación'], lt_at=0.8),
         quote('El Gobierno que presido asume todas las facultades del poder en Cataluña.', 'Lluís Companys · 6 de octubre de 1934', 'El Gobierno que presido')]),
 (3, 6, [C(dict(type='map', title='Dos insurrecciones', bbox=ESP, pulse=True, points=[dict(name='Barcelona', lon=2.17, lat=41.39), dict(name='Oviedo', lon=-5.85, lat=43.36)], links=[[0, 1, '700 km']]), 'Esa misma noche'),
         A('a2_mineros_carretera', 'llevan ya un día', sfx=TIRO, sfx_pre=0.2), A('v1_asalto_cuartel', 'Dos insurrecciones', sfx=BOOM, sfx_pre=0.0),
         A('h1_oviedo_ocaso', 'Y una pregunta', kw='¿QUIÉN ROMPIÓ PRIMERO LA BARAJA?', kw_at=4.3, kw_dur=1.9),
         tline('Quince días de octubre', [['4 oct', 'Huelga general'], ['6 oct', 'Estado Catalán'], ['12 oct', 'Tropas en Oviedo'], ['19 oct', 'Fin en Asturias']], 'Esta es la historia'),
         doc('ahora', 'Ahora · 17 de octubre de 1934', [], 'Con documentos', focus=[0.05, 0.02, 0.9, 0.42], source='Ahora, diario gráfico · dominio público', sfx=PRENSA, sfx_pre=0.1)]),
 (7, 10, [cap(1, 'El partido que ganó y no gobernó', 'Noviembre de 1933 · primeras generales con voto femenino', k='b1_votacion_1933'),
          A('b2_mitin_cine', 'Ese mes'),
          fctx('José María Gil-Robles', 'Líder de la CEDA, el grupo más numeroso del Congreso', 'La CEDA, el partido', 'b3_cortes_1934', 'Recreación · Congreso de los Diputados', AZUL),
          ficha('Niceto Alcalá-Zamora', 'Presidente de la República', 'Pero el presidente'),
          fctx('Alejandro Lerroux', 'Líder del Partido Radical, presidente del Gobierno', 'Se lo encarga', 'c5_ministros_1934', 'Recreación · Consejo de Ministros', AMB_C),
          versus('Una situación extraña', 'CEDA', 'Radicales', 'Y deja una situación', cl=AZUL, cr=AMB_C, ll=['Primera fuerza del Congreso', 'Fuera del Gobierno'], lr=['Segunda fuerza', 'Gobiernan con su apoyo']),
          C(dict(type='timeline', anim='rapida', header='1933-1934', events=[['19 nov 1933', 'Elecciones generales'], ['Dic 1933', 'Gobierno radical de Lerroux'], ['1934', 'La CEDA lo sostiene desde fuera']]), 'Durante once meses'),
          A('b1_votacion_1933', 'Y cada vez que sube el tono')]),
 (11, 14, [A('b2_mitin_cine', 'El quince de octubre'),
           quote('La democracia no es para nosotros un fin, sino un medio para ir a la conquista de un Estado nuevo.', 'Gil-Robles · Cine Monumental, 15-10-1933', 'La democracia no es'),
           C(dict(type='map', title='Europa, 1933-1934', bbox=[-10, 36, 25, 56], pulse=True, points=[dict(name='Berlín', lon=13.4, lat=52.52), dict(name='Viena', lon=16.37, lat=48.21)], arrows=[]), 'Los socialistas, además'),
           A('b4_viena_1934', 'En febrero'), A('c4_periodicos', 'Y el PSOE')]),
 (15, 19, [versus('Dos lecturas', 'El miedo era fundado', 'La izquierda rompió primero', 'Aquí empieza', cl=ROJO, cr=AZUL, ll=['La CEDA hablaba de un Estado nuevo'], lr=['El primero en romper la legalidad fue el PSOE']),
           ficha('Stanley Payne', 'Hispanista estadounidense', 'Para otros'), A('b1_votacion_1933', 'unas elecciones libres'), A('b3_cortes_1934', 'Porque la CEDA'),
           lista('Tres cosas a la vez', [['El temor', 'era real'], ['La amenaza', 'era discutible'], ['La respuesta', 'una insurrección']], 'Las tres cosas')]),
 (20, 24, [cap(2, 'La línea roja', '1934', k='c1_armas_mina'),
           fctx('Francisco Largo Caballero', 'Líder de la UGT y del ala radical del PSOE', 'Francisco Largo Caballero', 'd1_madrid_huelga', 'Recreación · Madrid, 1934', ROJO),
           A('e7_comite_mesa', 'Desde el verano'),
           C(dict(type='map', title='Asturias, 1934', bbox=AST, pulse=True, points=[dict(name=n, lon=x, lat=y) for n, x, y in (OVI, GIJ, MIE, SAM, AVI)], arrows=[]), 'En Asturias'),
           A('c1_armas_mina', 'No es una amenaza'), A('c2_turquesa', 'En septiembre'), ficha('Indalecio Prieto', 'Dirigente socialista', 'Prieto y el empresario')]),
 (25, 26, [A('c3_vinedo_rabassaires', 'Y se abre otro frente'), lista('Ley de contratos de cultivo', [['La aprueba', 'el Parlamento de Cataluña'], ['La recurren', 'los propietarios agrarios'], ['La anula', 'el Tribunal de Garantías']], 'El Parlamento de Cataluña'), A('g5_tribunal_garantias', 'Barcelona la aprueba'), A('v3b_artilleria_generalitat', 'Es un pulso', tr='black')]),
 (27, 32, [A('c5_ministros_1934', 'El uno de octubre'), fctx('Niceto Alcalá-Zamora', 'Presidente de la República', 'Alcalá-Zamora podría', 'b3_cortes_1934', 'Recreación · Cortes de la República'),
           lista('Gobierno del 4 de octubre de 1934', [['Justicia', 'Rafael Aizpún (CEDA)'], ['Agricultura', 'Manuel Giménez Fernández (CEDA)'], ['Trabajo', 'José Oriol Anguera de Sojo (CEDA)']], 'Y el cuatro de octubre'),
           versus('Cuatro de octubre', 'Normalidad parlamentaria', 'La línea roja', 'Para la derecha', cl=AZUL, cr=ROJO, ll=['El partido más votado entra en el Gobierno'], lr=['La CEDA en el poder es inaceptable']),
           tline('Octubre de 1934', [['1 oct', 'La CEDA retira su apoyo'], ['4 oct', 'Gobierno con la CEDA'], ['4-5 oct', 'Huelga revolucionaria']], 'Esa noche empieza')]),
 (33, 36, [cap(3, 'Madrid y Barcelona', '4 a 7 de octubre de 1934', commons=ARCH['blindat']), A('d1_madrid_huelga', 'se desinfla'), A('c4_periodicos', 'la policía detiene'), H('barricadas', 'En Barcelona es distinto'),
           fctx('Lluís Companys', 'Presidente de la Generalitat · Esquerra Republicana', 'Allí gobierna', 'a1_balcon_noche', 'Recreación · Palau de la Generalitat', AMB_C),
           fctx('Josep Dencàs', 'Consejero de Gobernación de la Generalitat; organiza los escamots', 'como Josep Dencàs', 'd2_escamots', 'Recreación · escamots en Barcelona', ROJO),
           ]),
 (37, 39, [quote('…proclama el Estado Catalán de la República Federal Española.', 'Lluís Companys · balcón de la Generalitat, 6-10-1934', 'El seis de octubre sale'),
           lista('La fórmula', [['No dice', 'independencia'], ['Propone', 'un Gobierno provisional de la República en Barcelona'], ['Se presenta', 'como defensa de la legalidad']], 'Fíjate en la fórmula'),
           A('d2_escamots', 'Y es una insurrección')]),
 (40, 44, [fctx('Domingo Batet', 'General · jefe de la IV División, Cataluña', 'La guarnición', 'v3b_artilleria_generalitat', 'Recreación · artillería ante la Generalitat', AZUL),
           doc('blindat', 'Barcelona · 14 de octubre de 1934', ['Un auto blindado del Ejército en la ciudad'], 'Luego declara', focus=[0.0, 0.05, 0.5, 0.9], source='Centre Excursionista de Catalunya · dominio público', sfx=BOOM, sfx_pre=0.3),
           H('barricadas', 'Los grupos armados'),
           A('d3_alcantarilla', 'Y Dencàs'),
           C(dict(type='timeline', anim='rapida', header='7 de octubre de 1934', events=[['6:00', 'Companys se rinde'], ['Radio', 'Anuncia la rendición'], ['Después', 'Detenido con su Gobierno']]), 'En la mañana del siete')]),
 (45, 49, [counter(74, 'muertos en Cataluña · otras fuentes: 46', 'El Estado Catalán ha durado'), doc('mg06', 'Mundo Gráfico · 17 de octubre de 1934', ['Capillas dañadas en Villafranca del Penedès'], 'Según la fuente', focus=[0.0, 0.05, 0.55, 0.55]),
           A('g5_tribunal_garantias', 'Companys es detenido'), lista('Tras el seis de octubre', [['Companys', 'treinta años de cárcel'], ['Estatuto', 'suspendido']], 'Meses después'),
           tline('Domingo Batet', [['1934', 'Sofoca el Estado Catalán'], ['1936', 'Se niega a sublevarse'], ['1937', 'Fusilado']], 'Batet ha salvado'),
           C(dict(type='map', title='De Barcelona a Asturias', bbox=ESP, pulse=True, points=[dict(name='Barcelona', lon=2.17, lat=41.39), dict(name='Oviedo', lon=-5.85, lat=43.36)], arrows=[dict(path=[(2.0, 41.5), (-2.0, 42.6), (-5.6, 43.3)], color=AMB_C, label='')]), 'En Cataluña, la revolución')]),
 (50, 53, [cap(4, 'La Alianza Obrera', 'Asturias, 5 de octubre de 1934', k='h2_castillete'),
           lista('Alianza Obrera de Asturias', [['UGT', 'socialistas'], ['CNT', 'anarquistas'], ['Firmada', '31 de marzo de 1934']], 'Allí, a diferencia'), A('c1_armas_mina', 'Hay miles de hombres'),
           A('v1_asalto_cuartel', 'En la noche del cuatro', sfx=TIRO, sfx_pre=0.1), C(dict(type='map', title='5 de octubre', bbox=AST, pulse=True, points=[dict(name=n, lon=x, lat=y) for n, x, y in (MIE, SAM, OVI)], arrows=[dict(path=[(-5.77, 43.25), (-5.82, 43.33)], color=ROJO, label='Hacia Oviedo')]), 'En pocas horas'),
           A('e7_comite_mesa', 'No es un motín')]),
 (54, 56, [C(dict(type='map', title='Oviedo, 6 de octubre', bbox=[-6.05, 43.25, -5.65, 43.45], pulse=True, points=[dict(name='Oviedo', lon=-5.85, lat=43.36)], arrows=[]), 'El seis, los revolucionarios'), A('v5b_universidad_ruinas', 'Los defensores se encierran'), A('e2_fabrica_armas', 'Los mineros toman'),
           lista('El Ejército Rojo', [['Llamada a filas', 'obreros de 18 a 40 años'], ['Armas', 'fusiles y ametralladoras de La Vega']], 'llama a filas'), A('e3_combate_calle', 'En Oviedo se combate', sfx=BOOM, sfx_pre=0.2)]),
 (57, 58, [A('v4_comite_comida', 'En los pueblos mineros'), A('e7_comite_mesa', 'Comités que reparten'),
           doc('commune', 'Daily Worker · Nueva York, 26-11-1934', ['La prensa comunista convierte Asturias en símbolo'], 'Muchos historiadores', focus=[0.0, 0.0, 1.0, 0.5], source='Daily Worker, 1934 · dominio público (EE. UU.)'),
           versus('Dos lecturas', 'Insurrección defensiva', 'Una insurrección', 'David Ruiz', cl=ROJO, cr=AZUL, ll=['La lectura de David Ruiz'], lr=['La de sus críticos'])]),
 (59, 65, [A('e6_iglesia_quemada', 'Y fue una revolución'), A('e5_escuela_turon', 'En Turón'), tline('Mártires de Turón', [['9 oct 1934', 'Fusilados por el comité'], ['1999', 'Canonizados']], 'y a un religioso'),
           counter(34, 'sacerdotes y religiosos muertos · 58 iglesias destruidas · fuentes eclesiásticas', 'En conjunto'),
           lista('Víctimas de los revolucionarios', [['Asturias', 'entre 69 y 86, según los estudios'], ['Entre ellos', 'religiosos, guardias, policías, empresarios, ingenieros']], 'También mueren'),
           H('mg05', 'Para unos'), A('c5_ministros_1934', 'Para otros'), doc('mg02', 'Mundo Gráfico · 17 de octubre de 1934', ['La revolución en las páginas de la prensa'], 'Los documentos permiten', focus=[0.0, 0.3, 1.0, 0.7])]),
 (66, 69, [cap(5, 'Las tropas de África', 'Octubre de 1934', k='f3_puerto_gijon'),
           lista('Madrid, octubre de 1934', [['Diego Hidalgo', 'ministro de la Guerra'], ['Francisco Franco', 'general, asesor del ministro']], 'el ministro de la Guerra'), A('d1_madrid_huelga', 'Franco no manda las tropas'),
           A('f11_legion_monte', 'A la Legión'), A('v2_tropas_oviedo', 'A los Regulares'),
           C(dict(type='map', title='El Ejército de África', bbox=[-12, 34.5, 2, 44.5], points=[dict(name=n, lon=x, lat=y) for n, x, y in (CEU, GIJ)], arrows=[dict(path=[(-5.6, 36.0), (-9.6, 38.8), (-9.6, 43.0), (-5.8, 43.6)], color=AMB_C, label='Por mar')]), 'Es la primera vez'),
           ficha('Eduardo López Ochoa', 'General · jefe de las operaciones en Asturias', 'Al frente de las operaciones')]),
 (70, 74, [C(dict(type='map', title='De Gijón a Oviedo', bbox=AST, pulse=False, points=[dict(name=n, lon=x, lat=y) for n, x, y in (GIJ, OVI)], arrows=[dict(path=[(-5.66, 43.52), (-5.75, 43.45), (-5.84, 43.38)], color=AMB_C, label='Columnas')]), 'Desde Gijón'), ficha('Juan Yagüe', 'Teniente coronel · Ejército de África', 'teniente coronel'),
           A('f1_aviones', 'Oviedo es bombardeada', sfx=BOOM, sfx_pre=0.4), A('f4_camara_santa', 'La Cámara Santa', sfx=BOOM, sfx_pre=0.0), A('v5b_universidad_ruinas', 'La Universidad arde'), A('h1_oviedo_ocaso', 'La responsabilidad de cada'),
           A('f10_periodista', 'Lo que nadie discute'), A('v2_tropas_oviedo', 'El doce')]),
 (75, 78, [ficha('Indalecio Prieto', 'Dirigente socialista · huye a Francia', 'Algunos, como'), A('f6_balcon_sama', 'En Sama'), lista('Dos caminos', [['Seguir luchando', 'hasta la muerte'], ['Negociar', 'una rendición honrosa']], 'Les plantea dos caminos'),
           ficha('Belarmino Tomás', 'Dirigente del sindicato minero asturiano', 'Tomás se entrevista'), A('f7_entrega_armas', 'El diecinueve'), A('f8_monte', 'Grupos de mineros')]),
 (79, 86, [H('detenidos', 'Y ahí empieza'), A('f10_periodista', 'El periodista Manuel'),
           doc('ahora', 'Ahora · 17 de octubre de 1934', ['Número extraordinario sobre la revolución'], 'para el diario Ahora', focus=[0.0, 0.0, 1.0, 0.7], source='Ahora, 17-10-1934 · dominio público', sfx=PRENSA, sfx_pre=0.1),
           fctx('Lisardo Doval', 'Comandante de la Guardia Civil; dirige los interrogatorios', 'El comandante', 'f9_carcel_pasillo', 'Recreación · cárcel de Oviedo, 1934', AZUL),
           H('redada', 'Hay denuncias'),
           C(dict(type='ficha_ctx', commons=ARCH['branosera'], name='Luis de Sirval', role='Periodista · muerto bajo custodia, octubre de 1934', ctx='Archivo · guardias civiles en Brañosera, 1934', color=ROJO), 'Un periodista'),
           C(dict(type='ficha_ctx', ai=AI['o34_v2_tropas_oviedo'], name='Eduardo López Ochoa', role='General · jefe de las operaciones en Asturias', ctx='Recreación · tropas en Oviedo', color=AZUL), 'López Ochoa, según'),
           tline('Eduardo López Ochoa', [['1934', 'Dirige la campaña de Asturias'], ['1936', 'Asesinado en Madrid']], 'En agosto'),
           H('prisioneros', 'El balance de muertos'), lista('Muertos en Asturias, según quién cuente', [['Cifras oficiales', '1.137 / más de 1.300'], ['Historiadores', '1.500 – 2.000'], ['Algunas obras', 'hasta 4.000']], 'Hasta las cifras oficiales'),
           A('g2_patio_carcel', 'Y hay otra cifra'), counter(30000, 'detenidos en toda España (aprox.)', 'cerca de treinta mil')]),
 (87, 89, [cap(6, 'Castigo y política', '1934-1935', k='g1_consejo_guerra'), A('f12_detenidos_camion', 'Hay condenas a muerte'), A('f9_carcel_pasillo', 'La CEDA presiona'), A('g5_tribunal_garantias', 'Alcalá-Zamora y Lerroux'),
           ficha('Diego Vázquez', 'Sargento del Ejército · único militar fusilado por octubre de 1934', 'Solo dos sentencias')]),
 (90, 95, [lista('Mayo de 1935', [['Gil-Robles', 'ministro de la Guerra'], ['Franco', 'jefe del Estado Mayor Central']], 'Gil-Robles, a su vez'),
           A('f11_legion_monte', 'Para la derecha'), A('e3_combate_calle', 'Que los socialistas son capaces'), A('g2_patio_carcel', 'Para la izquierda'),
           doc('onrun', 'Daily Worker · Nueva York, 10-10-1934', ['Caricatura de la prensa comunista sobre la revolución española'], 'se convierten en una bandera', focus=[0.0, 0.0, 1.0, 1.0], source='Daily Worker, 1934 · dominio público (EE. UU.)'),
           lista('Dos bandos sin pacto', [['CEDA', 'sigue aspirando al poder'], ['PSOE', 'Prieto frente a Largo Caballero']], 'Ninguno de los dos'), A('c4_periodicos', 'Y el pacto')]),
 (96, 98, [C(dict(type='timeline', anim='rapida', header='De octubre a febrero', events=[['Nov 1935', 'Escándalo del estraperlo'], ['Feb 1936', 'Gana el Frente Popular'], ['Feb 1936', 'Amnistía de octubre']]), 'En noviembre'),
           A('g3_carteles_1936', 'el Frente Popular gana'), A('g4_salida_presos', 'Companys sale'), A('a1_balcon_noche', 'Y vuelve a aparecer'), A('b2_mitin_cine', 'Lo que ocurrió')]),
 (99, 106, [cap(7, 'Lo que dicen los documentos', 'Quedan cinco meses para julio de 1936', k='h1_oviedo_ocaso'),
            quote('Con la rebelión de 1934, la izquierda española perdió hasta la sombra de autoridad moral para condenar la rebelión de 1936.', 'Salvador de Madariaga · España', 'escribió una frase'),
            A('e3_combate_calle', 'Y conviene decirlo'), A('f8_monte', 'Pero sí demostró'), A('e2_fabrica_armas', 'Demostró que'), A('f3_puerto_gijon', 'Y quien estaba dispuesto'),
            C(dict(type='map', title='Quince días de octubre', bbox=ESP, pulse=True, points=[dict(name=n, lon=x, lat=y) for n, x, y in (BCN, OVI, MAD)], arrows=[]), 'Quince días'),
            A('a2_mineros_carretera', 'Y una pregunta', kw='¿QUIÉN ROMPIÓ PRIMERO LA BARAJA?', kw_at=0.5, kw_dur=3.4),
            A('h2_castillete', 'Tienes los hechos')]),
]

# ---------- realización EJ19 (por párrafo) ----------
GAP = {2: 2.2, 14: 2.0, 19: 1.8, 26: 2.0, 31: 2.0, 39: 1.8, 44: 1.6, 48: 1.2, 58: 1.6, 59: 1.6, 64: 1.2, 65: 1.4, 74: 1.6, 79: 2.0, 82: 2.2,
       86: 1.8, 89: 1.6, 95: 2.2, 99: 1.6, 100: 2.5, 102: 1.4, 104: 1.4, 105: 2.6}
CAPS = {1: 3.0, 7: 3.2, 20: 3.2, 33: 3.2, 50: 3.2, 66: 3.2, 87: 3.2, 99: 3.2}   # párrafo con apertura gráfica: segundos sin voz antes de hablar
TITULOS = {7: 'El partido que ganó y no gobernó', 20: 'La línea roja', 33: 'Madrid y Barcelona', 50: 'La Alianza Obrera', 66: 'Las tropas de África', 87: 'Castigo y política', 99: 'Lo que dicen los documentos'}
RESP = {5: dict(secs=3.2, amb=dict(AMB['rio'], pre=0.3, post=0.5), shots=[A('h2_castillete')])}
MUS = {1: ('tema', 0.0), 7: ('capitulo', 30.0), 20: ('tension', 173.0), 33: ('guerra', None), 50: ('tema', 114.0), 66: ('guerra', None), 79: ('clima', None), 99: ('capitulo', 176.0), 105: ('tema', 0.0)}
AMBP = {1: dict(AMB['multitud'], pre=0), 2: AMB['multitud'], 37: AMB['murmullo']}

def limpia(d): return {k: v for k, v in d.items() if v is not None}
units, chapters, n = [], [], 0
for a, b, shots in U:
    n += 1; url = _voz(n); ps = P[a:b + 1]
    tramos, grupos = cortes.cortes(os.path.join(HERE, '..', '..', url), ps) if not url.startswith('voz:') else ([[0, 0]], [list(range(len(ps)))])
    texts = ['\n\n'.join(ps[k] for k in g) for g in grupos]
    asign = [[] for _ in grupos]; gi = 0
    for s in shots:  # cada plano va al tramo donde suena su ancla (en orden)
        if s.get('at'):
            while gi < len(grupos) and s['at'] not in texts[gi]: gi += 1
            assert gi < len(grupos), f'ancla «{s["at"]}» no está en la unidad {n} (párrafos {a}-{b}) o está fuera de orden'
        asign[gi].append(limpia(s))
    k = 0  # un tramo sin plano propio se une al anterior (o al siguiente): el motor nunca debe inventar un plano
    while k < len(grupos):
        if not asign[k] and len(grupos) > 1:
            j = k - 1 if k > 0 else k + 1; lo, hi = min(j, k), max(j, k)
            grupos[lo:hi + 1] = [grupos[lo] + grupos[hi]]; asign[lo:hi + 1] = [asign[lo] + asign[hi]]
            tramos[lo:hi + 1] = [[tramos[lo][0], round(tramos[hi][0] + tramos[hi][1] - tramos[lo][0], 3)]]
            texts[lo:hi + 1] = ['\n\n'.join(ps[x] for x in grupos[lo])]; k = 0; continue
        k += 1
    for g, (ta, td), txt, sh in zip(grupos, tramos, texts, asign):
        p0, p1 = a + g[0], a + g[-1]
        if p0 in MUS: tr, off = MUS[p0]; units.append(limpia(dict(k='B', track=tr, offset=off)))
        u = dict(k='N', n=n, text='[serious] ' + txt, url=url, shots=sh, gap=GAP.get(p1, 1.4 if p1 == b else 0.9))
        if len(grupos) > 1: u['clip'] = [ta, td]
        if p0 in CAPS: u['lead'] = CAPS[p0]
        if p0 in TITULOS: chapters.append(dict(unit=len(units), title=TITULOS[p0]))
        am = next((AMBP[p] for p in range(p0, p1 + 1) if p in AMBP), None)
        if am: u['amb'] = am
        assert sh or units, f'tramo sin planos al principio (unidad {n})'
        units.append(u)
        if p1 in RESP: units.append(dict(k='M', **RESP[p1]))
assert sum(b - a + 1 for a, b, *_ in U) == len(P) - 1, 'hay párrafos sin unidad'

def musica(f, title, credit, lic, page): return dict(url='assets/musica/' + f, fuente='wikimedia', title=title, credit=credit, license=lic, page=page, revisado=True)
MIX = 'https://assets.mixkit.co/music/'
job = dict(id='octubre1934', title='Octubre de 1934', channel='DocuVox', stage=stage, perfil='editorial',
           align=True, align_model='small', no_pad=True, reuse={'max': 1}, auto_sfx={}, sfx_max=5,
           max_shot=9.5, partir_largos=False, min_shot=1.6, anchor_lead=0.1,
           theme={'base': 'guerra_moderna', 'grade': 'neutro', 'dim': [158, 158, 150]},
           music={'tema': musica('albeniz_leyenda_musopen.ogg', 'Asturias (Leyenda), Suite española op. 47 — Isaac Albéniz', 'Isaac Albéniz (composición) · grabación de Musopen', 'Dominio público', 'https://commons.wikimedia.org/wiki/File:Isaac_Albeniz_-_suite_espanola_op._47_-_leyenda.ogg'),
                  'capitulo': musica('granados_goyescas_intermezzo_usmb.ogg', 'Intermezzo de Goyescas — Enrique Granados', 'Enrique Granados (composición) · U.S. Marine Band', 'Dominio público (obra del Gobierno de EE. UU.)', 'https://commons.wikimedia.org/wiki/File:Intermezzo_from_Goyescas_-_U.S._Marine_Band.ogg'),
                  'tension': musica('albeniz_rondena_iberia.ogg', 'Rondeña (Iberia) — Isaac Albéniz', 'Isaac Albéniz (composición) · grabación CC0', 'CC0', 'https://commons.wikimedia.org/wiki/File:Albéniz_-_Rondeña_from_Iberia.ogg'),
                  'clima': {'mixkit': MIX + '188/188.mp3', 'title': 'Echoes', 'artist': 'Andrew Ev', 'min_secs': 120},
                  'guerra': {'mixkit': MIX + '597/597.mp3', 'title': 'Vertigo', 'artist': 'Eugenio Mininni', 'min_secs': 90}},
           audio=dict(voice_db=-20, bed_db={}, inter_db=-22, pause_stretch=1.0, pause_cap=1.0, gap_n=1.4, gap_q=1.0,
                      duck=dict(up=-21, down=-29.5, attack=0.3, release=1.1, hold=0.5, nivelar_k=1.0, max_boost=15, trim={'capitulo': 1.5, 'tension': 0.5})),
           tempo=0.9, parts=4, codec='hevc', max_kbps=750, audio_kbps='112k', intro=['assets/intro/docuvox.mp4'], seed=1934, seguro=True,
           chapters=chapters, units=units,
           permitir_rerender='Aplicación de las mejoras creativas y de realización incorporadas durante EJ18-D al documental completo')
json.dump(job, open(os.path.join(HERE, 'job.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
Ns = [u for u in units if u['k'] == 'N']
print(f'unidades {len(units)} (voz {len(Ns)}, respiros {sum(u["k"] == "M" for u in units)}, música {sum(u["k"] == "B" for u in units)}) · planos {sum(len(u.get("shots", [])) for u in units)} · capítulos {len(chapters)}')
