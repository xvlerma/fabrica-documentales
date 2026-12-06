# -*- coding: utf-8 -*-
"""Construye job.json de «Octubre de 1934». Uso: python3 build.py [stage] (por defecto cast).
Texto: guion.md (solo líneas locutables, sin [V]). Imágenes: IA aprobadas (recursos.json), archivo con licencia revisada (Commons) y tarjetas."""
import json, os, re, sys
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
        'mg02': '1934-10-17 MUNDO GRÁFICO 02.jpg', 'mg05': '1934-10-17 MUNDO GRÁFICO 05.jpg', 'mg06': '1934-10-17 MUNDO GRÁFICO 06.jpg'}
def H(k, at=None, **kw): return dict(commons=ARCH[k], at=at, **kw)
def C(card, at=None): return dict(card=card, at=at)
def ficha(name, role, at): return C(dict(type='ficha', name=name, role=role), at)
def quote(text, attrib, at): return C(dict(type='quote', text=text, attrib=attrib), at)
def lista(header, items, at): return C(dict(type='list', header=header, items=items), at)
def versus(title, l, r, at): return C(dict(type='versus', title=title, left=dict(name=l, lines=[], color=ROJO), right=dict(name=r, lines=[], color=AZUL)), at)
def counter(to, label, at): return C(dict(type='counter', to=to, label=label), at)
def tline(header, ev, at): return C(dict(type='timeline', header=header, events=ev), at)
def mapa(title, bbox, pts, at, arrows=None): return C(dict(type='map', title=title, bbox=bbox, points=[dict(name=n, lon=x, lat=y) for n, x, y in pts], arrows=arrows or []), at)
def doc(k, title, lines, at, focus=None, source='Mundo Gráfico, 17-10-1934 · dominio público'): return C(dict(type='doc', commons=ARCH[k], title=title, lines=lines, source=source, focus=focus or [0.1, 0.1, 0.8, 0.6]), at)
ROJO = [170, 60, 50]; AZUL = [88, 128, 176]; AMB = [214, 150, 60]
BCN, MAD, OVI, GIJ, MIE, SAM, TUR, AVI, CEU = ('Barcelona', 2.17, 41.39), ('Madrid', -3.70, 40.42), ('Oviedo', -5.85, 43.36), ('Gijón', -5.66, 43.54), ('Mieres', -5.77, 43.25), ('Sama', -5.69, 43.30), ('Turón', -5.73, 43.20), ('Avilés', -5.92, 43.56), ('Ceuta', -5.32, 35.89)
ESP = [-10.5, 35.5, 4.5, 44.2]; AST = [-6.6, 43.0, -5.2, 43.7]

U = [  # (párrafo inicial, párrafo final, pista musical o None, planos)
 (1, 2, 'tension', [A('a1_balcon_noche', 'El seis de octubre'), ficha('Lluís Companys', 'Presidente de la Generalitat', 'el presidente de la Generalitat'), quote('El Gobierno que presido asume todas las facultades del poder en Cataluña.', 'Lluís Companys · 6 de octubre de 1934', 'El Gobierno que presido')]),
 (3, 6, None, [mapa('Dos insurrecciones', ESP, [BCN, OVI, MAD], 'Esa misma noche'), A('a2_mineros_carretera', 'llevan ya un día'),
               A('v1_asalto_cuartel', 'Dos insurrecciones'), A('h1_oviedo_ocaso', 'Y una pregunta', kw='¿QUIÉN ROMPIÓ PRIMERO LA BARAJA?', kw_at=0.6, kw_dur=2.6),
               tline('Quince días de octubre', [['4 oct', 'Huelga general'], ['6 oct', 'Estado Catalán'], ['12 oct', 'Tropas en Oviedo'], ['19 oct', 'Fin en Asturias']], 'Esta es la historia')]),
 (7, 10, 'clima', [A('b1_votacion_1933', 'Para entender octubre'), A('b3_cortes_1934', 'Ese mes'),
                   ficha('José María Gil-Robles', 'Líder de la CEDA · grupo más numeroso del Congreso', 'La CEDA, el partido'),
                   ficha('Niceto Alcalá-Zamora', 'Presidente de la República', 'Pero el presidente'),
                   ficha('Alejandro Lerroux', 'Líder del Partido Radical', 'Se lo encarga'), A('c5_ministros_1934', 'Es una decisión legal'), A('b3_cortes_1934', 'la mayor fuerza de la Cámara'),
                   tline('1933', [['19 nov', 'Elecciones generales'], ['Dic', 'Gobierno radical de Lerroux'], ['1934', 'La CEDA lo sostiene desde fuera']], 'Durante once meses')]),
 (11, 14, None, [A('b2_mitin_cine', 'El quince de octubre'), ficha('José María Gil-Robles', 'Líder de la CEDA', 'Gil-Robles abre su campaña'),
                 quote('La democracia no es para nosotros un fin, sino un medio para ir a la conquista de un Estado nuevo.', 'Gil-Robles · Cine Monumental, 15-10-1933', 'La democracia no es'),
                 C(dict(type='map', title='Europa, 1933-1934', bbox=[-10, 36, 25, 56], points=[dict(name='Berlín', lon=13.4, lat=52.52), dict(name='Viena', lon=16.37, lat=48.21)], arrows=[]), 'Los socialistas, además'),
                 A('b4_viena_1934', 'En febrero'), A('c4_periodicos', 'Y el PSOE')]),
 (15, 19, None, [versus('Dos lecturas', 'El miedo era fundado', 'La izquierda rompió primero', 'Aquí empieza'),
                 ficha('Stanley Payne', 'Hispanista estadounidense', 'Para otros'), A('b1_votacion_1933', 'unas elecciones libres'), A('b3_cortes_1934', 'Porque la CEDA'),
                 lista('Tres cosas a la vez', [['El temor', 'era real'], ['La amenaza', 'era discutible'], ['La respuesta', 'una insurrección']], 'Las tres cosas')]),
 (20, 24, 'tension', [ficha('Francisco Largo Caballero', 'Líder de la UGT y del ala radical del PSOE', 'Tras la derrota'), A('e7_comite_mesa', 'Desde el verano'),
                      mapa('Asturias, 1934', AST, [OVI, GIJ, MIE, SAM, AVI], 'En Asturias'), A('c1_armas_mina', 'No es una amenaza'),
                      A('c2_turquesa', 'En septiembre'), ficha('Indalecio Prieto', 'Dirigente socialista', 'Prieto y el empresario')]),
 (25, 26, None, [A('c3_vinedo_rabassaires', 'Y se abre otro frente'), lista('Ley de contratos de cultivo', [['La aprueba', 'el Parlamento de Cataluña'], ['La recurren', 'los propietarios agrarios'], ['La anula', 'el Tribunal de Garantías']], 'El Parlamento de Cataluña'), A('g5_tribunal_garantias', 'Barcelona la aprueba'), A('v3b_artilleria_generalitat', 'Es un pulso', tr='black')]),
 (27, 32, None, [A('c5_ministros_1934', 'El uno de octubre'), ficha('Niceto Alcalá-Zamora', 'Presidente de la República', 'Alcalá-Zamora podría'),
                 lista('Gobierno del 4 de octubre de 1934', [['Justicia', 'Rafael Aizpún (CEDA)'], ['Agricultura', 'Manuel Giménez Fernández (CEDA)'], ['Trabajo', 'José Oriol Anguera de Sojo (CEDA)']], 'Y el cuatro de octubre'),
                 versus('Cuatro de octubre', 'Normalidad parlamentaria', 'La línea roja', 'Para la derecha'),
                 tline('Octubre de 1934', [['1 oct', 'La CEDA retira su apoyo'], ['4 oct', 'Gobierno con la CEDA'], ['4-5 oct', 'Huelga revolucionaria']], 'Esa noche empieza')]),
 (33, 36, 'guerra', [A('d1_madrid_huelga', 'En Madrid'), A('c4_periodicos', 'la policía detiene'), H('barricadas', 'En Barcelona es distinto'), ficha('Lluís Companys', 'Presidente de la Generalitat · Esquerra Republicana', 'Allí gobierna'),
                     ficha('Josep Dencàs', 'Consejero de Gobernación de la Generalitat', 'como Josep Dencàs'), A('d2_escamots', 'que ha organizado'), A('a1_balcon_noche', 'Companys duda')]),
 (37, 39, None, [quote('…proclama el Estado Catalán de la República Federal Española.', 'Lluís Companys · balcón de la Generalitat, 6-10-1934', 'El seis de octubre sale'),
                 lista('La fórmula', [['No dice', 'independencia'], ['Propone', 'un Gobierno provisional de la República en Barcelona'], ['Se presenta', 'como defensa de la legalidad']], 'Fíjate en la fórmula'),
                 A('d2_escamots', 'Y es una insurrección')]),
 (40, 44, None, [ficha('Domingo Batet', 'General · jefe de la IV División, Cataluña', 'La guarnición'), A('v3b_artilleria_generalitat', 'Luego declara'), H('barricadas', 'Los grupos armados'),
                 A('d3_alcantarilla', 'Y Dencàs'),
                 tline('7 de octubre de 1934', [['6:00', 'Companys se rinde'], ['Radio', 'Anuncia la rendición'], ['Después', 'Detenido con su Gobierno']], 'En la mañana del siete')]),
 (45, 49, None, [counter(74, 'muertos en Cataluña · otras fuentes: 46', 'El Estado Catalán ha durado'), doc('mg06', 'Mundo Gráfico · 17 de octubre de 1934', ['Capillas dañadas en Villafranca del Penedès'], 'Según la fuente', focus=[0.0, 0.05, 0.55, 0.55]),
                 A('g5_tribunal_garantias', 'Companys es detenido'), lista('Tras el seis de octubre', [['Companys', 'treinta años de cárcel'], ['Estatuto', 'suspendido']], 'Meses después'),
                 tline('Domingo Batet', [['1934', 'Sofoca el Estado Catalán'], ['1936', 'Se niega a sublevarse'], ['1937', 'Fusilado']], 'Batet ha salvado'),
                 mapa('De Barcelona a Asturias', ESP, [BCN, OVI], 'En Cataluña, la revolución', arrows=[dict(path=[(2.0, 41.5), (-2.0, 42.6), (-5.6, 43.3)], color=AMB, label='')])]),
 (50, 53, 'guerra', [A('h2_castillete', 'En la cuenca'), lista('Alianza Obrera de Asturias', [['UGT', 'socialistas'], ['CNT', 'anarquistas'], ['Firmada', '31 de marzo de 1934']], 'Allí, a diferencia'),
                     A('v1_asalto_cuartel', 'En la noche del cuatro'), mapa('5 de octubre', AST, [MIE, SAM, OVI], 'En pocas horas', arrows=[dict(path=[(-5.77, 43.25), (-5.82, 43.33)], color=ROJO, label='Hacia Oviedo')]),
                     A('e7_comite_mesa', 'No es un motín')]),
 (54, 56, None, [mapa('Oviedo, 6 de octubre', [-6.05, 43.25, -5.65, 43.45], [OVI], 'El seis, los revolucionarios'), A('e2_fabrica_armas', 'Los mineros toman'),
                 lista('El Ejército Rojo', [['Llamada a filas', 'obreros de 18 a 40 años'], ['Armas', 'fusiles y ametralladoras de La Vega']], 'llama a filas'), A('e3_combate_calle', 'En Oviedo se combate')]),
 (57, 58, None, [A('v4_comite_comida', 'En los pueblos mineros'), A('e7_comite_mesa', 'Comités que reparten'), A('h2_castillete', 'Durante unos días'),
                 doc('commune', 'Daily Worker · Nueva York, 26-11-1934', ['La prensa comunista convierte Asturias en símbolo'], 'Muchos historiadores', focus=[0.0, 0.0, 1.0, 0.5], source='Daily Worker, 1934 · dominio público (EE. UU.)'),
                 versus('Dos lecturas', 'Insurrección defensiva', 'Una insurrección', 'David Ruiz')]),
 (59, 65, None, [A('e6_iglesia_quemada', 'Y fue una revolución'), A('e5_escuela_turon', 'En Turón'), tline('Mártires de Turón', [['9 oct 1934', 'Fusilados por el comité'], ['1999', 'Canonizados']], 'y a un religioso'),
                 counter(34, 'sacerdotes y religiosos muertos · 58 iglesias destruidas · fuentes eclesiásticas', 'En conjunto'),
                 lista('Víctimas de los revolucionarios', [['Asturias', 'entre 69 y 86, según los estudios'], ['Entre ellos', 'religiosos, guardias, policías, empresarios, ingenieros']], 'También mueren'),
                 H('mg05', 'Para unos'), A('c5_ministros_1934', 'Para otros'), doc('mg02', 'Mundo Gráfico · 17 de octubre de 1934', ['La revolución en las páginas de la prensa'], 'Los documentos permiten')]),
 (66, 69, 'tension', [ficha('Diego Hidalgo', 'Ministro de la Guerra', 'Mientras tanto'), ficha('Francisco Franco', 'General de división · asesor del ministro', 'Francisco Franco'),
                      A('f3_puerto_gijon', 'A la Legión'), A('v2_tropas_oviedo', 'A los Regulares'),
                      mapa('El Ejército de África', [-12, 34.5, 2, 44.5], [CEU, GIJ], 'Es la primera vez', arrows=[dict(path=[(-5.6, 36.0), (-9.6, 38.8), (-9.6, 43.0), (-5.8, 43.6)], color=AMB, label='Por mar')]),
                      ficha('Eduardo López Ochoa', 'General · jefe de las operaciones en Asturias', 'Al frente de las operaciones')]),
 (70, 74, None, [A('f11_legion_monte', 'Desde Gijón'), ficha('Juan Yagüe', 'Teniente coronel · Ejército de África', 'teniente coronel'),
                 A('f1_aviones', 'Oviedo es bombardeada'), A('f4_camara_santa', 'La Cámara Santa'), A('v5b_universidad_ruinas', 'La Universidad arde'), A('h1_oviedo_ocaso', 'La responsabilidad de cada'),
                 A('f10_periodista', 'Lo que nadie discute'), A('v2_tropas_oviedo', 'El doce')]),
 (75, 78, None, [ficha('Indalecio Prieto', 'Dirigente socialista · huye a Francia', 'Algunos, como'), A('f6_balcon_sama', 'En Sama'), lista('Dos caminos', [['Seguir luchando', 'hasta la muerte'], ['Negociar', 'una rendición honrosa']], 'Les plantea dos caminos'),
                 ficha('Belarmino Tomás', 'Dirigente del sindicato minero asturiano', 'Tomás se entrevista'), A('f7_entrega_armas', 'El diecinueve'), A('f8_monte', 'Grupos de mineros')]),
 (79, 86, 'clima', [H('detenidos', 'Y ahí empieza'), A('f10_periodista', 'El periodista Manuel'), doc('ahora', 'Ahora · 17 de octubre de 1934', ['Número extraordinario sobre la revolución'], 'para el diario Ahora', focus=[0.0, 0.0, 1.0, 0.7], source='Ahora, 17-10-1934 · dominio público'), ficha('Lisardo Doval', 'Comandante de la Guardia Civil', 'El comandante'),
                    A('f9_carcel_pasillo', 'Hay detenidos torturados'), H('redada', 'Hay denuncias'), ficha('Luis de Sirval', 'Periodista · muerto bajo custodia, octubre de 1934', 'Un periodista'),
                    H('branosera', 'Es detenido'), A('v2_tropas_oviedo', 'López Ochoa, según'), ficha('Eduardo López Ochoa', 'General · jefe de las operaciones en Asturias', 'Aun así'),
                    tline('Eduardo López Ochoa', [['1934', 'Dirige la campaña de Asturias'], ['1936', 'Asesinado en Madrid']], 'En agosto'),
                    H('prisioneros', 'El balance de muertos'), lista('Muertos en Asturias, según quién cuente', [['Cifras oficiales', '1.137 / más de 1.300'], ['Historiadores', '1.500 – 2.000'], ['Algunas obras', 'hasta 4.000']], 'Hasta las cifras oficiales'),
                    A('g2_patio_carcel', 'Y hay otra cifra'), counter(30000, 'detenidos en toda España (aprox.)', 'cerca de treinta mil')]),
 (87, 89, 'clima', [A('g1_consejo_guerra', 'Pasada la insurrección'), A('f12_detenidos_camion', 'Hay condenas a muerte'), A('f9_carcel_pasillo', 'La CEDA presiona'), A('g5_tribunal_garantias', 'Alcalá-Zamora y Lerroux'),
                    ficha('Diego Vázquez', 'Sargento del Ejército · único militar fusilado por octubre de 1934', 'Solo dos sentencias')]),
 (90, 95, None, [ficha('José María Gil-Robles', 'Ministro de la Guerra desde mayo de 1935', 'Gil-Robles, a su vez'), ficha('Francisco Franco', 'Jefe del Estado Mayor Central, 1935', 'Y Franco'),
                 A('f11_legion_monte', 'Para la derecha'), A('e3_combate_calle', 'Que los socialistas son capaces'), A('g2_patio_carcel', 'Para la izquierda'), doc('onrun', 'Daily Worker · Nueva York, 10-10-1934', ['Caricatura de la prensa comunista sobre la revolución española'], 'se convierten en una bandera', focus=[0.0, 0.0, 1.0, 1.0], source='Daily Worker, 1934 · dominio público (EE. UU.)'),
                 lista('Dos bandos sin pacto', [['CEDA', 'sigue aspirando al poder'], ['PSOE', 'Prieto frente a Largo Caballero']], 'Ninguno de los dos'), A('c4_periodicos', 'Y el pacto')]),
 (96, 98, None, [tline('De octubre a febrero', [['Nov 1935', 'Escándalo del estraperlo'], ['Feb 1936', 'Gana el Frente Popular'], ['Feb 1936', 'Amnistía de octubre']], 'En noviembre'),
                 A('g3_carteles_1936', 'el Frente Popular gana'), A('g4_salida_presos', 'Companys sale'), A('a1_balcon_noche', 'Y vuelve a aparecer'), A('b1_votacion_1933', 'Lo que ocurrió'), A('b2_mitin_cine', 'es otra historia')]),
 (99, 106, 'tema', [A('h2_castillete', 'Quedan cinco meses'),
                    quote('Con la rebelión de 1934, la izquierda española perdió hasta la sombra de autoridad moral para condenar la rebelión de 1936.', 'Salvador de Madariaga · España', 'escribió una frase'),
                    A('e3_combate_calle', 'Y conviene decirlo'), A('f8_monte', 'Pero sí demostró'), A('e2_fabrica_armas', 'Demostró que'), A('f3_puerto_gijon', 'Y quien estaba dispuesto'),
                    mapa('Quince días de octubre', ESP, [BCN, OVI, MAD], 'Quince días'), A('a2_mineros_carretera', 'Y una pregunta', kw='¿QUIÉN ROMPIÓ PRIMERO LA BARAJA?', kw_at=0.5, kw_dur=3.0),
                    A('h1_oviedo_ocaso', 'Tienes los hechos')]),
]

def limpia(d): return {k: v for k, v in d.items() if v is not None}
units, n, last_b = [], 0, None
for a, b, mus, shots in U:
    if mus and mus != last_b: units.append(dict(k='B', track=mus)); last_b = mus
    n += 1; text = '[serious] ' + '\n\n'.join(P[a:b + 1])
    for s in shots:
        if s.get('at'): assert s['at'] in text, f'ancla «{s["at"]}» no está en la unidad {n} (párrafos {a}-{b})'
    units.append(dict(k='N', n=n, text=text, url=_voz(n), shots=[limpia(s) for s in shots]))
assert sum(b - a + 1 for a, b, *_ in U) == len(P) - 1, 'hay párrafos sin unidad'

MIX = 'https://assets.mixkit.co/music/'
job = dict(id='octubre1934', title='Octubre de 1934', channel='DocuVox', stage=stage, perfil='editorial',
           align=True, align_model='small', no_pad=True, reuse={'max': 1}, auto_sfx={}, sfx_max=5,
           max_shot=9.0, partir_largos=False, min_shot=1.6, anchor_lead=0.1,
           theme={'base': 'guerra_moderna', 'grade': 'neutro', 'dim': [158, 158, 150]},
           music={'tema': {'mixkit': MIX + '565/565.mp3', 'title': 'Fallen (Asper)', 'artist': 'Eugenio Mininni', 'min_secs': 120},
                  'tension': {'mixkit': MIX + '605/605.mp3', 'title': 'Delirium', 'artist': 'Eugenio Mininni', 'min_secs': 120},
                  'clima': {'mixkit': MIX + '188/188.mp3', 'title': 'Echoes', 'artist': 'Andrew Ev', 'min_secs': 120},
                  'guerra': {'mixkit': MIX + '597/597.mp3', 'title': 'Vertigo', 'artist': 'Eugenio Mininni', 'min_secs': 90}},
           audio={'voice_db': -20, 'bed_db': {'tema': -37, 'tension': -37, 'clima': -38, 'guerra': -36}, 'inter_db': -22, 'pause_stretch': 0.45, 'pause_cap': 0.6, 'gap_n': 1.5, 'gap_q': 1.0},
           tempo=0.9, parts=4, codec='hevc', max_kbps=750, audio_kbps='112k', intro=['assets/intro/docuvox.mp4'], seed=1934, seguro=True,
           units=units)
json.dump(job, open(os.path.join(HERE, 'job.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
# control previo: repeticiones consecutivas y usos por recurso
seq = [json.dumps(s.get('ai') or s.get('commons') or s.get('card'), ensure_ascii=False) for u in units if u['k'] == 'N' for s in u['shots']]
dup = [s for i, s in enumerate(seq[1:]) if s == seq[i]]
from collections import Counter
mas = {k: v for k, v in Counter(x for x in seq if 'ai_free' in x).items() if v > 2}
chars = sum(len(u['text']) for u in units if u['k'] == 'N')
print(f'unidades N: {n} · planos: {len(seq)} · caracteres de voz: {chars} · repeticiones consecutivas: {len(dup)} · imágenes usadas >2 veces: {mas}')
