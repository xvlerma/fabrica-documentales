# -*- coding: utf-8 -*-
"""EJ20-C (sobre EJ20-B) · «4 días antes de la Guerra Civil: el asesinato de Calvo Sotelo». Construye job.json. Uso: python3 build.py [stage]
Voz: 30 unidades ElevenLabs (voz_unidades.json, voz_plan.json) partidas por párrafo con fabrica/cortes.py.
Imagen: archivo con ficha en archivo/img (Commons, UCM), IA aprobada (recursos.json, auditoria_visual.json) y tarjetas."""
import json, os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'fabrica'))
import cortes
HERE = os.path.dirname(os.path.abspath(__file__)); JID = 'calvosotelo'
stage = sys.argv[1] if len(sys.argv) > 1 else 'cast'
J = lambda f: json.load(open(os.path.join(HERE, f), encoding='utf-8'))
AI = J('recursos.json')['ai']; AUD = J('auditoria_visual.json'); VU = J('voz_unidades.json')

# ---------- guion -> párrafos ----------
P = [None]
for l in open(os.path.join(HERE, 'guion.md'), encoding='utf-8').read().splitlines():
    if not l.strip() or l.startswith(('#', '>')): continue
    P.append(re.sub(r'^\{\w+\}\s*', '', re.sub(r'\s*\[V[^\]]*\]', '', l)).strip())

def _voz(n):   # EJ20-C: unidades nuevas = vNNN.mp3 con NNN = n + 100; las reutilizadas apuntan al MP3 de EJ20-B (src)
    rel = f'jobs/{JID}/voces/v{n:02d}.mp3'
    return rel if os.path.exists(os.path.join(HERE, '..', '..', rel)) else f'voz:{n:02d}'
P1 = [None]   # guion v1 (para cortar los MP3 reutilizados por párrafos con el mismo texto con que se generaron)
for l in open(os.path.join(HERE, 'guion_v1_ej20b.md'), encoding='utf-8').read().splitlines():
    if not l.strip() or l.startswith(('#', '>')): continue
    P1.append(re.sub(r'^\{\w+\}\s*', '', re.sub(r'\s*\[V[^\]]*\]', '', l)).strip())

# ---------- atajos ----------
def A(k, at=None, **kw):
    k = 'cs_' + k
    assert k in AI and AUD.get(k, {}).get('estado') in ('aprobada', 'revisable'), f'imagen IA no aprobada: {k}'
    return dict(ai=AI[k], at=at, **kw)
IMG = f'jobs/{JID}/archivo/img/'
def L(name, at=None, **kw):
    assert os.path.exists(os.path.join(HERE, 'archivo', 'img', name + '.jpg')), name
    return dict(image=IMG + name + '.jpg', at=at, **kw)
def C(card, at=None, **kw): return dict(card=card, at=at, **kw)
def ficha(name, role, at): return C(dict(type='ficha', name=name, role=role), at)
def quote(text, attrib, at=None, **kw): return C(dict(type='quote', text=text, attrib=attrib, **kw), at)
def lectura(text, quien, fecha, at=None, **kw): return quote(text, f'{quien} · {fecha} · lectura actual del Diario de Sesiones', at, **kw)
def lista(header, items, at): return C(dict(type='list', header=header, items=items), at)
def versus(title, l, r, at, cl=None, cr=None, ll=(), lr=()): return C(dict(type='versus', title=title, left=dict(name=l, lines=list(ll), color=cl or ROJO), right=dict(name=r, lines=list(lr), color=cr or AZUL)), at)
def counter(to, label, at): return C(dict(type='counter', to=to, label=label), at)
def tline(header, ev, at, rapida=True): return C(dict(type='timeline', header=header, events=ev, **({'anim': 'rapida'} if rapida else {})), at)
def doc(name, title, lines, at, focus=None, source=None, **kw):
    return dict(card=dict(type='doc', layout='pleno', image=IMG + name + '.jpg', title=title, lines=lines,
                          source=source or 'Ahora, 14-7-1936 · Universidad Complutense de Madrid (CC BY 4.0)', focus=focus or [0.0, 0.0, 1.0, 0.4]), at=at, **kw)
def fctx(name, role, at, k, ctx, color=None): return C(dict(type='ficha_ctx', ai=AI['cs_' + k], name=name, role=role, ctx=ctx, **({'color': color} if color else {})), at)
def cap(num, title, sub, k=None, image=None):
    c = dict(type='capitulo', kicker=f'Capítulo {num}', title=title, sub=sub)
    if k: c['ai'] = AI['cs_' + k]
    if image: c['image'] = IMG + image + '.jpg'
    return dict(card=c)
ROJO = [170, 60, 50]; AZUL = [88, 128, 176]; AMB_C = [214, 150, 60]
# plano de Madrid de 1930 (recorte 16:9 de «Plano nuevo de Madrid», 1930, dominio público). Coordenadas 0-1 medidas sobre el plano.
SOL, FIG, V89, AYA, ESTE = (0.127, 0.877), (0.175, 0.608), (0.576, 0.193), (0.576, 0.291), (0.985, 0.405)
def plano(title, points, at, route=None, dashed_from=0, focus=(0.5, 0.5), route_at=1.4):
    pts = [dict(name=n, x=x, y=y, **o) for n, (x, y), o in points]
    return C(dict(type='plano', image=IMG + 'plano_madrid_1930_16x9.jpg', title=title, points=pts, route=[list(r) for r in (route or [])],
                  dashed_from=dashed_from, focus=list(focus), route_at=route_at, source='Plano nuevo de Madrid, 1930 · dominio público · trazado según testimonios'), at)
def mapa(title, bbox, pts, at, arrows=None, links=None): return C(dict(type='map', title=title, bbox=bbox, pulse=True, points=[dict(name=n, lon=x, lat=y) for n, x, y in pts], arrows=arrows or [], links=links or []), at)
SFX = 'assets/sfx/ej18d/'
def fx(n, db): return [SFX + n + '.mp3', db]
TIRO, PRENSA = fx('disparo_lejano_resaural', -30), fx('imprenta_antigua_craigsmith', -31)
AMB = dict(multitud=dict(file=SFX + 'multitud_exterior_vilaplana.mp3', db=-33), murmullo=dict(file=SFX + 'murmullo_hombres_craigsmith.mp3', db=-32))
ESP = [-10.5, 34.6, 4.5, 44.2]

# (unidad de voz = n, planos) — cada plano entra en el párrafo donde suena su ancla
U = {   # EJ20-C: claves = unidades de voz_unidades.json v2 (39). Las anclas son texto de la locución definitiva.
 1: [plano('Madrid · madrugada del 13 de julio de 1936', [('Velázquez, 89', V89, dict(pulse=True, at=1.0))], None, focus=V89),
     A('v1_camioneta_velazquez', 'Delante del portal'), ficha('Camioneta n.º 17', 'Guardia de Asalto · cuartel de Pontejos', 'La número diecisiete'), A('escalera', 'Los hombres que suben'),
     L('cs_retrato_vidagallega', 'José Calvo Sotelo es el jefe', lt=['José Calvo Sotelo', 'Diputado · jefe del Bloque Nacional'], lt_at=0.3),
     A('v4_portal_escolta', 'Pero quien ha llamado')],
 2: [A('hija_cuarto'), A('reloj', 'Fueron las últimas')],
 3: [A('velazquez_vacia', 'Y baja'), A('v5b_cementerio_alba', 'Nunca llegó'), A('deposito', 'un cadáver sin identificar'),
     doc('ahora_19360714_p3', 'Ahora · Madrid, 14 de julio de 1936', [], 'Cuatro días más tarde', focus=[0.0, 0.03, 1.0, 0.33], sfx=PRENSA, sfx_pre=0.1)],
 4: [versus('Dos lecturas', 'El crimen que empujó al Ejército', 'La excusa de un golpe ya preparado', 'Durante noventa años', ll=['Para unos'], lr=['Para otros']),
     L('monumento_calvo_sotelo', 'Para unos'), A('rapide_croydon', 'Para otros'),
     doc('ahora_19360714_portada', 'Ahora · 14 de julio de 1936', ['El teniente Castillo y José Calvo Sotelo'], 'Hoy vamos a reconstruirla', focus=[0.0, 0.1, 1.0, 0.55]),
     A('diputacion', 'el Diario de Sesiones'), A('camioneta_alba', 'Y al final podrás'),
     A('madrid_alba', '¿provocó este crimen', kw='¿CAUSA O PISTOLETAZO DE SALIDA?', kw_at=0.6, kw_dur=3.4)],
 5: [cap(1, 'El hombre al que más temían', 'José Calvo Sotelo (1893-1936)', image='urumea_mitin'),
     A('tui_catedral', 'José Calvo Sotelo nació'), L('cs_ministro', 'Abogado del Estado'), A('hacienda_despacho', 'Con treinta y dos años'),
     tline('José Calvo Sotelo', [['1893', 'Nace en Tui'], ['1924', 'Estatuto Municipal'], ['1925', 'Ministro de Hacienda'], ['1927', 'Crea la Campsa'], ['1931', 'Exilio'], ['1934', 'Vuelve con la amnistía']], 'Antes, como director'),
     A('surtidor_1928', 'Como ministro creó'), L('urumea_tribuna', 'Era un gestor'),
     A('exilio_tren', 'Cuando llegó la República'), L('urumea_mitin', 'Volvió en mil'),
     A('mitin_multitud', 'Desde su escaño'), L('urumea_tribuna2', 'Hablaba bien')],
 6: [L('urumea_mitin4', 'Un diputado republicano'),
     quote('El más distinguido enemigo de la República.', 'Mariano Ansó, diputado republicano', 'lo definió como'),
     L('cs_retrato_vidagallega', 'No era un demócrata'),
     quote('Un Estado corporativo y autoritario.', 'José Calvo Sotelo · su modelo de Estado', 'un «Estado corporativo'),
     L('urumea_tribuna', 'Lo decía en sus mítines'),
     L('gilrobles_mitin', 'había algo más', lt=['José María Gil-Robles', 'Líder de la CEDA'], lt_at=2.6),
     L('cs_ministro', 'Y el que ocupó su lugar'),
     L('elecciones_feb1936', 'Febrero de mil novecientos', lt=['Madrid, 16 de febrero de 1936', 'Elecciones generales'], lt_at=0.3),
     A('huelga_1936', 'Después vinieron'), A('iglesia_quemada', 'quemas de iglesias'),
     lista('Febrero-julio de 1936', [['Huelgas', 'en el campo y en las ciudades'], ['Iglesias', 'quemadas y asaltadas'], ['Tiroteos', 'entre pistoleros de uno y otro lado']], 'tiroteos entre pistoleros'),
     A('escanos_vacios', '¿quién mantiene el orden?')],
 7: [cap(2, 'Veintisiete días antes', 'Congreso de los Diputados · 16 de junio de 1936', k='v2b_cortes_1936'),
     A('congreso_fachada', 'Congreso de los Diputados'), A('cortes_orador', 'Calvo Sotelo se levanta'), A('lista_papeles', 'Y trae una lista'),
     counter(269, 'muertos del 16 de febrero al 15 de junio · datos de Calvo Sotelo', 'Según sus propios datos'),
     A('iglesia_quemada', 'ciento sesenta iglesias')],
 8: [lista('¿Cuántos muertos?', [['269', 'datos de Calvo Sotelo, hasta el 15 de junio'], ['384-484', 'recuentos posteriores, hasta julio']], None),
     lista('¿Quién mataba?', [['Izquierda', 'milicias y pistoleros'], ['Derecha', 'pistoleros falangistas y otros'], ['Fuerzas del orden', 'en cargas y tiroteos']], 'Y reparten la violencia'),
     A('escanos_vacios', 'Aquel día, en la Cámara')],
 9: [L('urumea_mitin4')],
 10: [lectura('Considero que también sería loco el militar que al frente de su destino no estuviera dispuesto a sublevarse en favor de España y en contra de la anarquía.', 'Calvo Sotelo', 'Cortes, 16-6-1936')],
 11: [A('cortes_orador', 'Un diputado'), L('casares_quiroga', 'Y el presidente del Gobierno', lt=['Santiago Casares Quiroga', 'Presidente del Gobierno'], lt_at=1.2)],
 12: [lectura('De cualquier cosa que pudiera ocurrir, que no ocurrirá, haré responsable ante el país a Su Señoría.', 'Casares Quiroga', 'Cortes, 16-6-1936')],
 13: [A('v2b_cortes_1936', 'Fuertes aplausos')],
 14: [lectura('Yo tengo, señor Casares Quiroga, anchas espaldas. Su Señoría es hombre fácil y pronto para el gesto de reto y para las palabras de amenaza. Me doy por notificado de la amenaza de Su Señoría.', 'Calvo Sotelo', 'Cortes, 16-6-1936', anim='rapida'),
      L('urumea_tribuna2', 'Yo digo lo que'),
      lectura('“Señor, la vida podéis quitarme, pero más no podéis.” Y es preferible morir con gloria a vivir con vilipendio.', 'Calvo Sotelo', 'Cortes, 16-6-1936', 'Señor, la vida')],
 15: [A('velazquez_vacia', 'Veintisiete días después', kw='27 DÍAS DESPUÉS', kw_at=0.3, kw_dur=2.4)],
 16: [L('pasionaria_1936', 'Y aquí hay que desmontar', lt=['Dolores Ibárruri, «Pasionaria»', 'Diputada del PCE'], lt_at=2.0),
      A('lista_papeles', 'No está en el Diario'),
      versus('«Este es tu último discurso»', 'En el Diario de Sesiones', 'En testimonios posteriores', 'El acta sí recoge', cl=AZUL, cr=AMB_C, ll=['Otras interrupciones suyas, sí'], lr=['La amenaza atribuida']),
      L('cs_retrato_vidagallega', 'Lo que nadie discute'),
      ficha('La Causa General', 'Investigación abierta por el franquismo tras la guerra · testimonio de un escolta', 'Lo cuentan la Causa General'),
      A('escoltas_portal', 'El tres de julio'), A('v4_portal_escolta', 'Son fuentes de un solo lado')],
 17: [cap(3, 'Domingo, 12 de julio', 'Madrid · diez de la noche', k='castillo_esquina'),
      plano('Domingo, 12 de julio · 22:00', [('Augusto Figueroa con Fuencarral', FIG, dict(pulse=True, at=0.8))], 'Pasadas las diez', focus=FIG),
      doc('ahora_19360714_portada', 'El teniente José del Castillo', ['Ahora, 14-7-1936'], 'Castillo es oficial', focus=[0.0, 0.08, 0.5, 0.75]),
      L('guardia_asalto_1936', 'la policía que la República'), A('v3b_pontejos_noche', 'instructor de las milicias'),
      A('tiroteo', 'En abril'), A('castillo_esquina', 'la derecha radical'),
      L('esquina_fuencarral_figueroa', 'En la esquina con Fuencarral', sfx=TIRO, sfx_pre=0.2)],
 18: [doc('ahora_19360714_portada', 'El teniente José del Castillo', ['Asesinado el 12 de julio de 1936'], 'Quién lo mató', focus=[0.0, 0.08, 0.5, 0.75]), ficha('¿Quién mató a Castillo?', 'Pistoleros de extrema derecha, según la mayoría de los historiadores · autoría no establecida', 'La mayoría de los historiadores'),
      ficha('Carlos Faraudo', 'Capitán · instructor de milicias socialistas · asesinado en mayo de 1936', 'Y Castillo no era el primero'),
      plano('Cuartel de Pontejos', [('Pontejos · Puerta del Sol', SOL, dict(pulse=True, at=0.6))], 'Esa noche, en el cuartel', focus=SOL),
      L('guardia_asalto_1936', 'Guardias de Asalto y militantes'), A('v3b_pontejos_noche', 'La rabia es')],
 19: [ficha('Fernando Condés', 'Capitán de la Guardia Civil · implicado en octubre de 1934, amnistiado en febrero de 1936', 'Entre ellos está'),
      A('condes_noche', 'Había participado'),
      L('prieto', 'A Condés le acompañan', lt=['Indalecio Prieto', 'Dirigente socialista'], lt_at=3.0),
      ficha('Luis Cuenca', 'Militante socialista de «La Motorizada» · escolta de Indalecio Prieto', 'Uno de ellos'),
      L('gilrobles_mitin', 'Su primer objetivo'), A('portal_cerrado', 'Van a buscarle'),
      plano('De Pontejos a Velázquez', [('Pontejos', SOL, {}), ('Velázquez, 89', V89, dict(pulse=True))], 'Entonces la camioneta', route=[SOL, V89], route_at=0.8)],
 20: [A('v4_portal_escolta', 'En el portal'), A('escalera', 'Arriba'), A('reloj', 'Le dicen que es'), A('hija_cuarto', 'Se viste'), A('v1_camioneta_velazquez', 'La camioneta arranca')],
 21: [A('interior_camioneta', 'Apenas ha recorrido'), A('v1_camioneta_velazquez', 'Después, silencio'),
      plano('13 de julio · madrugada', [('Velázquez, 89', V89, {}), ('Velázquez con Ayala', AYA, dict(pulse=True)), ('Hacia el cementerio del Este', ESTE, dict(dx=-18))], 'La camioneta no va', route=[V89, AYA, ESTE], route_at=0.5),
      A('v5b_cementerio_alba', 'Allí, de madrugada'), A('deposito', 'como el de un desconocido')],
 22: [versus('¿Sabía Condés cómo acabaría?', 'Probablemente no', 'Solo podía acabar así', '¿Sabía Condés', cl=AZUL, cr=ROJO, ll=['Hugh Thomas'], lr=['Otros historiadores']),
      A('condes_noche', 'Otros creen que'),
      ficha('Juan-Simeón Vidarte', 'Dirigente socialista · «Todos fuimos culpables» (memorias, 1973)', 'Años después'),
      quote('Anoche matamos a Calvo Sotelo.', 'Fernando Condés, según Juan-Simeón Vidarte', 'Anoche matamos'),
      A('madrid_alba', 'Y añadió que')],
 23: [cap(4, 'Dos entierros', 'Madrid · 13-15 de julio de 1936', k='madrid_alba'),
      A('familia_comisaria', 'La familia lleva horas'), A('deposito', 'Por la mañana')],
 24: [doc('ahora_19360714_p3', 'Ahora · 14 de julio de 1936', [], 'Madrid se despierta', focus=[0.0, 0.03, 1.0, 0.33]),
      A('castillo_esquina', 'Uno, atribuido'), L('guardia_asalto_1936', 'El otro, cometido')],
 25: [doc('ahora_19360714_p4', 'La nota del Gobierno', ['Ahora, 14-7-1936'], 'El Gobierno condena', focus=[0.0, 0.0, 1.0, 0.4]),
      A('escanos_vacios', 'Y decide suspender'), A('censor', 'Al mismo tiempo'),
      A('juez_despacho', 'La investigación judicial'),
      ficha('Ursicino Gómez Carbajo', 'Juez de guardia · apartado del caso', 'El juez de guardia'),
      lista('La investigación', [['13 jul', 'el juez de guardia, apartado'], ['Julio', 'un juez especial ordena detenciones'], ['25 jul', 'milicianos se llevan el sumario']], 'Un juez especial continúa'),
      A('supremo_milicianos', 'Pero el veinticinco de julio', kw='EL CASO NUNCA LLEGÓ A JUICIO', kw_at=5.5, kw_dur=3.2)],
 26: [A('camioneta_alba', 'Para los monárquicos'),
      A('interior_camioneta', 'Si un diputado puede', kw='¿QUÉ LEY PROTEGE A NADIE?', kw_at=3.0, kw_dur=3.0)],
 27: [A('v5b_cementerio_alba', 'Martes, catorce'), A('entierro_castillo', 'El de Castillo'), A('entierro_cs', 'El de Calvo Sotelo'),
      L('goicoechea', 'Ante su tumba', lt=['Antonio Goicoechea', 'Jefe de Renovación Española'], lt_at=1.2),
      quote('Imitar su ejemplo, vengar su muerte, salvar a España.', 'Juramento de Antonio Goicoechea · 14-7-1936', 'imitar su ejemplo'),
      A('tiroteo', 'A la salida', sfx=TIRO, sfx_pre=0.1), A('diputacion', 'Miércoles, quince'),
      L('gilrobles_mitin', 'Y allí habla Gil-Robles')],
 28: [lectura('Cuando la vida de los ciudadanos está a merced del primer pistolero […] no pretendáis que las gentes crean ni en la legalidad ni en la democracia.', 'Gil-Robles', 'Diputación Permanente, 15-7-1936')],
 29: [L('jose_diaz', 'Le contesta', lt=['José Díaz', 'Secretario general del PCE'], lt_at=1.0)],
 30: [lectura('Condenamos todo atentado. ¿Por qué no se levanta aquí el señor Gil-Robles a decir que condena también el atentado contra el teniente Castillo?', 'José Díaz', 'Diputación Permanente, 15-7-1936')],
 31: [A('diputacion', 'Los dos hablan'), A('rapide_gando', 'Y mientras discutían')],
 32: [cap(5, 'El avión que ya volaba', 'Mayo-julio de 1936', k='rapide_croydon'),
      L('mola', 'Veinticinco de mayo', lt=['General Emilio Mola', '«El Director» de la conspiración'], lt_at=1.0),
      A('roma_contrato', 'Primero de julio'), A('rapide_croydon', 'Nueve de julio'), ficha('Luis Bolín y Juan March', 'Bolín, corresponsal de ABC, alquila el avión · March, banquero, lo paga', 'con dinero del banquero'),
      L('dragon_rapide_museo', 'Su misión', lt=['Dragon Rapide G-ACYR', 'El avión de Franco · hoy en el Museo del Aire'], lt_at=0.3),
      tline('El calendario de la conspiración', [['25 may', 'Instrucción de Mola'], ['1 jul', 'Aviones en Roma'], ['9 jul', 'Se alquila el avión'], ['11 jul', 'Despega de Croydon'], ['13 jul', 'Asesinato de Calvo Sotelo'], ['14 jul', 'Llega a Gran Canaria']], 'Once de julio'),
      A('rapide_gando', 'Es decir', kw='EL AVIÓN YA VOLABA', kw_at=3.0, kw_dur=2.6)],
 33: [L('franco_mola_burgos', 'El golpe no nació'), A('mola_mesa', 'Y el propio Calvo Sotelo'),
      L('mola', 'Mola tenía la trama'), L('franco_mola_burgos', 'Y uno de los más importantes'),
      A('carta_franco', 'El veintitrés de junio'), ficha('Carta de Franco a Casares Quiroga', '23 de junio de 1936 · nunca tuvo respuesta', 'había escrito una carta'), L('casares_quiroga', 'Casares no contestó'),
      quote('Miss Canarias 1936', 'Apodo de Franco entre los conspiradores', 'Los conspiradores, cansados'),
      versus('¿Qué decidió a Franco?', 'Stanley Payne', 'Ángel Viñas', 'Para historiadores como', cl=AZUL, cr=ROJO, ll=['El crimen le decidió'], lr=['Ya estaba comprometido'])],
 34: [A('rapide_gando', 'Y en Canarias ocurre'), A('funeral_laspalmas', 'El dieciséis de julio'),
      lista('La muerte del general Balmes', [['Versión oficial', 'accidente al limpiar su pistola'], ['Ángel Viñas', 'un asesinato']], 'La versión oficial'),
      A('rapide_croydon', 'Lo cierto es que'),
      mapa('17-19 de julio de 1936', ESP, [('Melilla', -2.94, 35.29), ('Tetuán', -5.37, 35.57), ('Madrid', -3.70, 40.42)], 'Lo que sí está documentado'),
      A('melilla_cuartel', 'se subleva la guarnición'), A('rapide_marruecos', 'Al día siguiente')],
 35: [counter(4, 'días entre el crimen y la sublevación')],
 36: [cap(6, 'Lo que cambió aquella noche', 'La respuesta', k='portal_cerrado'),
      lista('Antes del 13 de julio', [['Fecha', 'plan de Mola, 25 de mayo'], ['Dinero', 'aviones contratados en Roma'], ['Avión', 'despega de Londres el 11 de julio']], 'Con los documentos'),
      A('interior_camioneta', 'Pero eso no lo convierte'), A('tiroteo', 'Hasta entonces'), A('condes_noche', 'El trece de julio, la ejerció'),
      L('cs_retrato_vidagallega', 'Y la víctima era'), L('casares_quiroga', 'el mismo hombre al que')],
 37: [L('gilrobles_mitin', 'Para la derecha parlamentaria'), L('mola', 'Para muchos oficiales'), L('franco_mola_burgos', 'Y para los conspiradores')],
 38: [ficha('Roberto Villa García', 'Historiador · Universidad Rey Juan Carlos', 'El historiador Roberto'),
      L('prieto', 'porque no querían desarmar'),
      A('somosierra', 'Fernando Condés murió'),
      lista('Qué fue de ellos', [['Condés', 'muere el 23-7-1936 en Somosierra'], ['Cuenca', 'muere en los primeros días de la guerra'], ['Juicio', 'ninguno de los dos']], 'Luis Cuenca murió'),
      L('monumento_calvo_sotelo', 'Calvo Sotelo se convirtió'), L('tumba_castillo', 'Noventa años después'),
      A('camioneta_alba', 'Visto con los documentos'), quote('El crimen no fue la causa de la guerra. Fue el momento en que dejó de parecer evitable.', 'Conclusión de este documental', 'el crimen no fue la causa')],
 39: [L('montana_1936', 'Cuatro días después'), A('oro_banco', 'Y en apenas dos meses'), L('urumea_mitin', 'En DocuVox'), A('congreso_fachada', 'Si quieres ver')],
}

# ---------- realización ----------
NP = lambda p: p if p <= 37 else (p + 1 if p <= 65 else p + 2)     # párrafo del guion v1 -> guion v2 (EJ20-C añade P38 y P67)
CAPS = {NP(p): v for p, v in {12: 3.2, 22: 3.2, 38: 3.2, 61: 3.0, 77: 3.2, 93: 3.2}.items()}
TITULOS = {NP(p): v for p, v in {12: 'El hombre al que más temían', 22: 'Veintisiete días antes', 38: 'Domingo, 12 de julio', 61: 'Dos entierros', 77: 'El avión que ya volaba', 93: 'Lo que cambió aquella noche'}.items()}
# EJ20-C (lentitud): voz a su velocidad natural (tempo 1,0; EJ20-B la frenaba al 90 %), pausas entre párrafos 0,7 s y fin de unidad 1,1 s;
# se conservan las pausas dramáticas.
GAP = {NP(p): v for p, v in {5: 1.4, 6: 1.6, 8: 2.2, 11: 1.8, 27: 1.2, 28: 1.2, 30: 1.2, 33: 2.0, 34: 1.6, 42: 1.8, 46: 1.4, 54: 1.6, 60: 1.4, 66: 1.6,
       72: 1.2, 74: 1.4, 76: 1.8, 82: 1.4, 92: 2.2, 103: 2.4}.items()}
GAP[56] = 0.25   # «le dispara dos veces en la nuca» -> disparos inmediatamente
GAP[57] = 1.2    # «Después, silencio.» -> vuelve la música con la ruta de la camioneta
GAP[67] = 1.6    # final del pasaje de las instituciones (segunda voz)
GAP[38] = 1.6    # final del pasaje de los escoltas (segunda voz)
RESP = {8: dict(secs=3.0, shots=[L('montana_1936')]), NP(92): dict(secs=2.6, shots=[L('montana_1936')])}
# Disparos: dos golpes secos y ahogados y 3,2 s de silencio real (sin música ni ambiente) antes de «Después, silencio».
SIL = {56: dict(secs=3.9, shots=[A('velazquez_vacia', sfx=['assets/sfx/ej20c/dos_disparos_camioneta.mp3', -17], sfx_pre=0.0)])}
# Música (EJ20-C): Rondeña solo en su tramo tranquilo para Castillo y vuelve, como preveía A.3, al giro del avión;
# la noche de la camioneta va con un clima oscuro; silencio en el crimen; Leyenda (firma) al volver la narración.
MUS = {1: ('tema', 0.0), 12: ('capitulo', 30.0), 22: ('clima', None), NP(38): ('tension', 120.0), NP(47): ('clima', 45.0),
       56: (None, None), 58: ('tema', 100.0), NP(61): ('capitulo', 120.0), NP(77): ('tension', 200.0), NP(93): ('tema', 114.0)}
AMBP = {NP(p): v for p, v in {22: AMB['murmullo'], 30: AMB['murmullo'], 67: AMB['multitud'], 70: AMB['multitud']}.items()}
LECTURA = {o['n'] for o in VU if o['voz'] not in ('narrador', 'narrador2')}

def limpia(d): return {k: v for k, v in d.items() if v is not None}
units, chapters = [], []
for o in VU:
    n, a, b = o['n'], o['a'], o['b']; ps = P[a:b + 1]; shots = U[n]; base = None
    if o.get('src'):   # EJ20-C: tramo de un MP3 de EJ20-B (mismo texto): se corta por los silencios entre párrafos del guion v1
        sr = o['src']; url = _voz(sr['unidad']); ps1 = P1[sr['a']:sr['b'] + 1]
        assert ps1[sr['pa'] - sr['a']:sr['pb'] - sr['a'] + 1] == ps, f'unidad {n}: el texto reutilizado no coincide con el guion v1'
        if len(ps1) == 1: t1, g1 = [[0, 0]], [[0]]
        else: t1, g1 = cortes.cortes(os.path.join(HERE, '..', '..', url), ps1)
        lo_, hi_ = sr['pa'] - sr['a'], sr['pb'] - sr['a']
        sel = [(t_, [x - lo_ for x in g_]) for t_, g_ in zip(t1, g1) if g_[0] >= lo_ and g_[-1] <= hi_]
        assert sum(len(g_) for _, g_ in sel) == len(ps), f'unidad {n}: los cortes del MP3 {url} no separan los párrafos {sr["pa"]}-{sr["pb"]}'
        tramos, grupos = [list(t_) for t_, _ in sel], [g_ for _, g_ in sel]
        base = len(ps1) > 1
    else:
        url = _voz(n + 100)
        if url.startswith('voz:') or len(ps) == 1: tramos, grupos = [[0, 0]], [list(range(len(ps)))]
        else: tramos, grupos = cortes.cortes(os.path.join(HERE, '..', '..', url), ps)
    texts = ['\n\n'.join(ps[k] for k in g) for g in grupos]
    asign = [[] for _ in grupos]; gi = 0
    for s in shots:
        if s.get('at'):
            while gi < len(grupos) and s['at'] not in texts[gi]: gi += 1
            assert gi < len(grupos), f'ancla «{s["at"]}» no está en la unidad {n} (párrafos {a}-{b}) o está fuera de orden'
        asign[gi].append(limpia(s))
    k = 0
    while k < len(grupos):
        if not asign[k] and len(grupos) > 1:
            j = k - 1 if k > 0 else k + 1; lo, hi = min(j, k), max(j, k)
            grupos[lo:hi + 1] = [grupos[lo] + grupos[hi]]; asign[lo:hi + 1] = [asign[lo] + asign[hi]]
            tramos[lo:hi + 1] = [[tramos[lo][0], round(tramos[hi][0] + tramos[hi][1] - tramos[lo][0], 3)]]
            texts[lo:hi + 1] = ['\n\n'.join(ps[x] for x in grupos[lo])]; k = 0; continue
        k += 1
    for g, (ta, td), txt, sh in zip(grupos, tramos, texts, asign):
        p0, p1 = a + g[0], a + g[-1]
        if p0 in MUS: tr, off = MUS[p0]; units.append(dict(k='B', **({'track': tr} if tr else {}), **({'offset': off} if off is not None else {})))
        tag = '[lectura] ' if n in LECTURA else '[serious] '
        u = dict(k='N', n=n, text=tag + txt, url=url, shots=sh, gap=GAP.get(p1, 1.1 if p1 == b else 0.7))
        if len(grupos) > 1 or base: u['clip'] = [ta, td]
        if p0 in CAPS: u['lead'] = CAPS[p0]
        if p0 in TITULOS: chapters.append(dict(unit=len(units), title=TITULOS[p0]))
        am = next((AMBP[p] for p in range(p0, p1 + 1) if p in AMBP), None)
        if am: u['amb'] = am
        units.append(u)
        if p1 in RESP: units.append(dict(k='M', **RESP[p1]))
        if p1 in SIL: units.append(dict(k='M', secs=SIL[p1]['secs'], shots=[limpia(x) for x in SIL[p1]['shots']]))
assert sum(o['b'] - o['a'] + 1 for o in VU) == len(P) - 1, 'hay párrafos sin unidad'

def musica(f, title, credit, lic, page): return dict(url='assets/musica/' + f, fuente='wikimedia', title=title, credit=credit, license=lic, page=page, revisado=True)
MIX = 'https://assets.mixkit.co/music/'
job = dict(id=JID, title='4 días antes de la Guerra Civil: el asesinato de Calvo Sotelo', channel='DocuVox', stage=stage, perfil='editorial',
           align=True, align_model='small', no_pad=True, reuse={'max': 1}, auto_sfx={}, sfx_max=6,
           max_shot=9.5, partir_largos=False, min_shot=1.6, anchor_lead=0.1,
           theme={'base': 'guerra_moderna', 'grade': 'neutro', 'dim': [158, 158, 150]},
           music={'tema': musica('albeniz_leyenda_musopen.ogg', 'Asturias (Leyenda), Suite española op. 47 — Isaac Albéniz', 'Isaac Albéniz (composición) · grabación de Musopen', 'Dominio público', 'https://commons.wikimedia.org/wiki/File:Isaac_Albeniz_-_suite_espanola_op._47_-_leyenda.ogg'),
                  'capitulo': musica('granados_goyescas_intermezzo_usmb.ogg', 'Intermezzo de Goyescas — Enrique Granados', 'Enrique Granados (composición) · U.S. Marine Band', 'Dominio público (obra del Gobierno de EE. UU.)', 'https://commons.wikimedia.org/wiki/File:Intermezzo_from_Goyescas_-_U.S._Marine_Band.ogg'),
                  'tension': musica('albeniz_rondena_iberia.ogg', 'Rondeña (Iberia) — Isaac Albéniz', 'Isaac Albéniz (composición) · grabación CC0', 'CC0', 'https://commons.wikimedia.org/wiki/File:Albéniz_-_Rondeña_from_Iberia.ogg'),
                  'clima': {'mixkit': MIX + '188/188.mp3', 'title': 'Echoes', 'artist': 'Andrew Ev', 'min_secs': 120}},
           audio=dict(voice_db=-20, bed_db={}, inter_db=-22, pause_stretch=1.0, pause_cap=1.0, gap_n=1.1, gap_q=1.0,
                      duck=dict(up=-21, down=-29.5, attack=0.3, release=1.1, hold=0.5, nivelar_k=1.0, max_boost=15, trim={'capitulo': 1.5, 'tension': 0.5})),
           tempo=1.0, parts=4, codec='hevc', max_kbps=750, audio_kbps='112k', intro=['assets/intro/docuvox.mp4'], seed=1936, seguro=True,
           chapters=chapters, units=units)
if os.environ.get('RERENDER'): job['permitir_rerender'] = os.environ['RERENDER']
json.dump(job, open(os.path.join(HERE, 'job.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
Ns = [u for u in units if u['k'] == 'N']
print(f'unidades {len(units)} (voz {len(Ns)}, respiros {sum(u["k"] == "M" for u in units)}, música {sum(u["k"] == "B" for u in units)}) · planos {sum(len(u.get("shots", [])) for u in units)} · capítulos {len(chapters)}')
