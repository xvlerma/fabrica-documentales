# -*- coding: utf-8 -*-
"""«García Lorca: ¿quién ordenó matarlo?» · construye job.json. Uso: python3 build.py [stage]
Voz: 9 unidades ElevenLabs (voz_unidades.json, voz_plan.json) partidas por párrafo con fabrica/cortes.py (pausas entre párrafos).
Imagen: archivo con ficha en archivo/img, recreaciones IA aprobadas (recursos.json, auditoria_visual.json) y tarjetas."""
import json, os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'fabrica'))
import cortes
HERE = os.path.dirname(os.path.abspath(__file__)); JID = 'lorca'
stage = sys.argv[1] if len(sys.argv) > 1 else 'cast'
J = lambda f: json.load(open(os.path.join(HERE, f), encoding='utf-8'))
AI = J('recursos.json')['ai']; AUD = J('auditoria_visual.json'); VU = J('voz_unidades.json')
P = [None]
for l in open(os.path.join(HERE, 'guion.md'), encoding='utf-8').read().splitlines():
    if not l.strip() or l.startswith(('#', '>', '---')): continue
    P.append(re.sub(r'^\{\w+\}\s*', '', re.sub(r'\s*\[V[^\]]*\]', '', l)).replace('**', '').strip())
PA = [None]
for l in open(os.path.join(HERE, 'guion_abogado.md'), encoding='utf-8').read().splitlines():
    if not l.strip() or l.startswith(('#', '>', '---')): continue
    PA.append(l.strip())
def _voz(n): return f'jobs/{JID}/voces/v{n:02d}.mp3'
# ---------- atajos ----------
def A(k, at=None, **kw):
    k = 'lo_' + k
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
def fctx(name, role, at, k, ctx, color=None): return C(dict(type='ficha_ctx', ai=AI['lo_' + k], name=name, role=role, ctx=ctx, **({'color': color} if color else {})), at)
def cap(num, title, sub, k=None, image=None, at=None, kicker=None):
    c = dict(type='capitulo', kicker=kicker or f'Capítulo {num}', title=title, sub=sub)
    if k: c['ai'] = AI['lo_' + k]
    if image: c['image'] = IMG + image + '.jpg'
    return dict(card=c, at=at)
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


def lista3(header, items, at): return lista(header, items, at)
GR = (-3.5986, 37.1773)
U = {
 1: [A('t01_vista_granada', 'Agosto de mil novecientos'), A('u03_calle_noche', 'Nadie firmó su ejecución'),
     L('lorca_huerta_1932', 'Federico García Lorca es hoy', lt=['Federico García Lorca', '1898-1936'], lt_at=0.4),
     A('w01_teatro_vacio', 'una película sobre su figura'), A('w10_reloj', '¿lo mataron por sus ideas'),
     A('u04_escritorio_libros', 'En este documental'), A('w19_balcon', 'Y te decimos quién'),
     cap(1, '¿Por qué estaba Lorca en Granada?', 'Granada · verano de 1936', at='Primera pregunta'),
     L('fuente_vaqueros_museo', 'Federico había nacido'), L('lorca_barraca', 'Bodas de sangre'),
     A('t09_kiosco_prensa', 'A mediados de julio'), A('u13_patio', 'Quería estar en su casa')],
 2: [L('mapa_julio_1936', 'Ese mismo día'), A('val1_guardias_albaicin', 'En Granada la sublevación'),
     L('albaicin_1901', 'Solo resistió'), mapa('Granada · agosto de 1936', [-4.6, 36.6, -2.6, 37.8], [('Granada', GR[0], GR[1])], 'Una isla'),
     L('valdes_guzman', 'El nuevo gobernador', lt=['José Valdés Guzmán', 'Comandante · gobernador civil de Granada'], lt_at=0.4), A('u01_telefono_candelero', 'Controlaba el orden'),
     A('u05_archivo', 'Empezaron las detenciones'), L('del_arco', 'El historiador Miguel', lt=['Miguel Ángel del Arco', 'Historiador · Universidad de Granada'], lt_at=0.4),
     L('lorca_calle_1933', 'Lorca no era un dirigente'), L('fernando_rios_1931', 'amigo del ministro', lt=['Fernando de los Ríos', 'Ministro socialista'], lt_at=0.4),
     L('fernandez_montesinos', 'Y su cuñado', lt=['Manuel Fernández-Montesinos', 'Alcalde socialista de Granada · cuñado de Lorca'], lt_at=0.4),
     cap(2, '¿Por qué buscó refugio en casa de un falangista?', 'Granada · agosto de 1936', k='u02_huerta_agosto', at='Segunda pregunta'),
     L('huerta_san_vicente', 'El nueve de agosto'), A('w07_arado', 'La familia descartó'), A('val2_salon_piano_1936', 'Federico pensó')],
 3: [ficha('Familia Rosales', 'Católica, acomodada y de Falange', 'La familia Rosales'), A('t11_dormitorio', 'Para Lorca, eso'),
     A('w04_manuscritos', 'Allí pasó una semana'), A('u06_puerta', 'El domingo dieciséis'), A('u12_coche_noche', 'coches en la calle'),
     ficha('Ramón Ruiz Alonso', 'Exdiputado de la CEDA · encabezó la detención', 'Lo encabeza'),
     L('gil_robles_mitin', 'la derecha católica', lt=['José María Gil-Robles', 'Líder de la CEDA'], lt_at=0.4),
     lista('Los que acudieron', [['Ramón Ruiz Alonso', 'exdiputado de la CEDA'], ['Juan Luis Trescastro', 'acompañante'], ['Luis García-Alix', 'acompañante']], 'Le acompañan'),
     A('t10_imprenta', 'Ruiz Alonso había trabajado'), A('val5_detencion_de_espaldas', 'La madre de los Rosales'),
     quote('Más daño con su pluma que otros con la pistola.', 'Miguel Rosales · testimonio recogido años después', 'Según Miguel Rosales'),
     A('u07_dos_hombres_cafe', 'Es un testimonio recogido'),
     cap(3, '¿Quién decidió qué hacer con él?', 'Granada · 16 de agosto de 1936', at='Tercera pregunta')],
 4: [ficha('Gobierno Civil de Granada', 'Calle Duquesa, 14 · militarizado tras el golpe', 'El Gobierno Civil estaba'),
     lista('Según Del Arco', [['Planta baja', 'los detenidos'], ['Pisos de arriba', 'soldados y guardias de asalto']], 'los detenidos abajo'),
     A('t03_cafe', 'Los Rosales no se quedan'), A('t05_maquina_escribir', 'Pero existe una denuncia'),
     ficha('Denuncia de Ruiz Alonso', 'Perdida · solo se conoce por el relato de Gibson', 'Y hoy está perdida'),
     lista('Los cargos, según Gibson', [['Espía', 'de los rusos'], ['Radio', 'comunicarse con ellos'], ['Secretario', 'de Fernando de los Ríos'], ['Homosexual', 'acusación atribuida']], 'Según Gibson, acusaba'),
     L('falla_lorca_1926', 'Mientras tanto, Manuel de Falla', lt=['Manuel de Falla (a la derecha, con Lorca)', 'Compositor · intentó salvar a su amigo'], lt_at=0.4),
     versus('Dos versiones', 'La tradicional', 'La de Caballero', 'Sobre quién ordenó', ll=['Valdés Guzmán, a partir de la denuncia'], lr=['Velasco Simarro, en ausencia del gobernador']),
     ficha('Miguel Caballero', 'Autor de «Las trece últimas horas en la vida de García Lorca»', 'Miguel Caballero, autor'),
     L('agustin_penon', 'Caballero lo apoya', lt=['Agustín Penón', 'Investigador · entrevistó a Ruiz Alonso en 1956'], lt_at=0.4),
     A('w26_pasillo', 'la orden se la dio Velasco Simarro')],
 5: [A('t02_radio', 'Y aquí empieza el misterio'),
     L('ian_gibson', 'Según Ian Gibson, antes', lt=['Ian Gibson', 'Hispanista · biógrafo de Lorca'], lt_at=0.4),
     L('queipo_llano', 'Queipo de Llano', lt=['Gonzalo Queipo de Llano', 'General · jefe de los sublevados en Andalucía'], lt_at=0.4),
     L('paul_preston', 'Paul Preston lo da', lt=['Paul Preston', 'Historiador · da la llamada por cierta'], lt_at=0.4),
     quote('Dadle café, mucho café.', 'Frase atribuida · según la tradición de Gibson', 'De esa llamada'),
     lista('Indicio, no prueba', [['Llamada a Queipo', 'atribuida'], ['Orden escrita', 'no existe']], 'Pero no hay ninguna'),
     A('u10_radio_vecinos', 'Y Caballero sostiene'), A('w14_mapa_mesa', 'porque Valdés dependía'), A('t08_plaza_pueblo', 'Del Arco lo resume'),
     quote('¿Habías oído hablar de la familia Roldán antes de este vídeo?', 'Pregunta para los comentarios', 'Antes de seguir'),
     cap(4, '¿Cómo acabó aquella noche?', 'Granada–Víznar · agosto de 1936', at='Cuarta pregunta'),
     ficha('Informe de la Policía de Granada', 'Jefatura Superior · 9 de julio de 1965', 'Hay un documento oficial'),
     quote('Fue sacado del Gobierno Civil por fuerzas dependientes del mismo.', 'Informe de la Jefatura Superior de Policía · 9-7-1965', 'fue sacado del Gobierno Civil'),
     A('t06_camion_amanecer', 'Lo condujeron en coche'), L('fuente_grande', 'junto a Fuente Grande'),
     lista('Con Lorca, según otras fuentes', [['Dióscoro Galindo', 'maestro'], ['Joaquín Arcollas', 'banderillero'], ['Francisco Galadí', 'banderillero']], 'Otras fuentes hablan de cuatro')],
 6: [L('marcelle_auclair', 'Un detalle importante', lt=['Marcelle Auclair', 'Escritora francesa · pidió el informe por la Embajada'], lt_at=0.4),
     quote('Nunca llegó a recibirlo.', 'Marcelle Auclair · el informe no se envió', 'Nunca llegó'),
     tline('¿Cuándo murió?', [['17-8', 'Caballero: unas trece horas tras la detención'], ['18-8', 'Gibson: madrugada'], ['19-8', 'Otras fuentes']], 'Cuando decimos'),
     quote('¿Según quién?', 'La pregunta ante cualquier fecha', 'Por eso, cuando alguien'),
     A('val4_camino_viznar_noche', 'Lo que no se discute'), A('w13_carretera', 'en el camino entre Víznar'), A('u11_cementerio_cipreses', 'No hace falta más detalle'),
     cap(5, '¿Por qué lo mataron?', 'Cuatro explicaciones', at='Quinta pregunta'),
     lista('Primera explicación: la política', [['Quién la sostiene', 'Ian Gibson'], ['Su tesis', 'víctima de la represión de los sublevados']], 'Primera: la política'),
     ficha('Ian Gibson', 'Valdés, principal responsable: podía salvarlo', 'Su argumento'),
     lista('Segunda explicación: los pleitos familiares', [['Quién la sostiene', 'Miguel Caballero y Pilar Góngora'], ['Su tesis', 'rencillas privadas con los Roldán']], 'Segunda: los pleitos')],
 7: [ficha('Juan Luis Trescastro', 'Según Caballero, conocía la rivalidad con los Roldán', 'Según Caballero, Trescastro'),
     lista('Tercera explicación: el rencor de la Guardia Civil', [['Quién la sostiene', 'Miguel Caballero'], ['Motivo', '«Romance de la Guardia Civil española» (1928)']], 'Tercera: el rencor'),
     lista('Cuarta explicación: la homosexualidad', [['Fuente', 'informe policial de 1965'], ['Límite', 'una carta del Ministerio la desmiente']], 'Cuarta: la homosexualidad'),
     ficha('Carta del Ministerio del Interior', 'Aportada por la ARMH · reproduce la acusación y la desmiente', 'Pero una carta'),
     versus('¿Cuál pesa más?', 'Tesis política', 'Tesis privadas', '¿Cuál pesa más?', ll=['Gibson'], lr=['Caballero y Góngora']),
     cap(6, '¿Cómo sabemos lo que sabemos?', 'Historia de la investigación', at='Sexta pregunta'),
     tline('El silencio del régimen', [['1948', 'Brenan'], ['1955-56', 'Penón'], ['1971', 'Gibson'], ['1983', 'Molina Fajardo'], ['2015', 'Informe policial']], 'Durante décadas'),
     L('gerald_brenan', 'Gerald Brenan', lt=['Gerald Brenan', 'Hispanista · el primer extranjero que investigó (1948)'], lt_at=0.4),
     L('agustin_penon', 'Entre mil novecientos cincuenta', lt=['Agustín Penón', 'Entrevistó a los testigos (1955-56)'], lt_at=0.4),
     ficha('Hermanos Rosales', 'Entre los entrevistados por Penón en Granada', 'los hermanos Rosales'), ficha('Investigación inédita', 'El trabajo de Penón no se publicó durante décadas', 'Su investigación quedó')],
 8: [ficha('Ian Gibson · 1971', '«La represión nacionalista de Granada en 1936…» · prohibido por el régimen', 'setenta y uno'),
     L('molina_fajardo', 'ochenta y tres', lt=['Eduardo Molina Fajardo', 'Periodista falangista · «Los últimos días de García Lorca»'], lt_at=0.4),
     L('viznar_casas', 'De ahí salió'), lista('Molina Fajardo', [['Valor', 'primer relato publicado desde dentro'], ['Límite', 'testimonios orales no siempre fiables']], 'Tiene un valor'),
     ficha('Informe policial de 2015', 'Publicado por Cadena SER y eldiario.es', 'Y en dos mil quince'),
     cap(7, '¿Dónde está Lorca?', 'Fuente Grande · Alfacar', at='Última pregunta'),
     L('viznar_casas', 'En dos mil nueve'), A('w20_excavacion', 'Se basaba en las investigaciones'), ficha('Manuel Castilla', 'Enterrador forzoso · «Manolo el Comunista» · 17 años en 1936', 'el testimonio del enterrador'), L('viznar_entrada', 'No apareció ningún resto'), A('u09_ladera_olivos', 'Hubo un cuarto intento'), A('w21_georradar', 'Caballero habla de evidencias')],
 9: [L('parque_lorca_avenida', 'La familia de Lorca no ha querido'), A('w24_libros_fotos', 'Otras familias'), L('maria_servini', 'En dos mil dieciséis', lt=['María Servini', 'Jueza argentina · aceptó la denuncia de la ARMH (2016)'], lt_at=0.4),
     ficha('ARMH', 'Asociación para la Recuperación de la Memoria Histórica · denunció la desaparición', 'una denuncia de la ARMH'),
     L('parque_lorca_homenaje', 'Gibson ha dicho'),
     quote('¿Quién ordenó matar a Federico García Lorca?', 'La pregunta de este documental', 'Volvamos a la pregunta'),
     lista('Lo documentado', [['Detención', 'grupo encabezado por Ruiz Alonso'], ['Destino', 'Gobierno Civil → Víznar'], ['Fuente', 'informe de la policía franquista']], 'Lo documentado'),
     lista('Lo atribuido', [['Valdés', 'dio la orden'], ['Queipo', 'consultado'], ['Velasco Simarro', 'firmó la detención'], ['Los Roldán', 'detrás']], 'Lo atribuido'),
     lista('Lo que no se sabe', [['La fecha', 'exacta'], ['La última palabra', 'quién la dijo'], ['La tumba', 'dónde está']], 'Lo que no se sabe'),
     ficha('Nuestra valoración', 'La cadena local de Granada basta para explicar el crimen; el motivo sigue en debate', 'Nuestra valoración'),
     L('lorca_huerta_1932', 'Y hay algo que no admite'),
     ficha('Siguiente documental', '«4 días antes de la Guerra Civil: el asesinato de Calvo Sotelo»', 'Si te ha gustado')],
}

# ---------- Contrapunto · el abogado del diablo (v10 narrador, v11 voz del abogado, v12 narrador) ----------
U[10] = [cap(0, 'El abogado del diablo', 'La versión de los sublevados', image='mapa_julio_1936', at='Antes de cerrar', kicker='Contrapunto'),
         A('w12_soldados_lejos', 'Vamos a exponer'), A('w22_historiador', 'Pero un documental serio')]
U[11] = [ficha('Abogado del diablo', 'Recreación narrativa · argumentos atribuidos a los sublevados y sus defensores', 'Empecemos por lo que'),
         counter(484, 'muertos por violencia política entre febrero y julio de 1936', 'cuatrocientos ochenta y cuatro'),
         L('virgen_luna_1936', 'Iglesias quemadas'),
         L('calvo_sotelo', 'El trece de julio', lt=['José Calvo Sotelo', 'Diputado monárquico · asesinado el 13-7-1936'], lt_at=0.4),
         L('calvo_sotelo_mitin', 'Para los sublevados'),
         L('granada_elecciones_1936', 'En Granada, sostienen'), L('albaicin_1901', 'con el Albaicín todavía'),
         ficha('Ramón Ruiz Alonso', 'Exdiputado de la CEDA · autor de la denuncia', 'Su defensor diría'),
         L('fernando_rios_1931', 'amigo de Fernando de los Ríos', lt=['Fernando de los Ríos', 'Ministro socialista'], lt_at=0.4),
         quote('«No existe una orden escrita»', 'Segundo argumento de la defensa de los sublevados', 'Y hay un segundo argumento'),
         L('franco_1930', 'Que no hay prueba de que Franco', lt=['Francisco Franco', 'General · futuro jefe del Estado'], lt_at=0.4),
         L('emilio_mola', 'Mola o Queipo', lt=['Emilio Mola', 'General · director del golpe'], lt_at=0.4),
         quote('Un error de aquellos días.', 'Versión del régimen franquista sobre el crimen', 'un episodio fortuito'),
         ficha('Familia Rosales', 'Falangistas · intentaron salvar a Lorca', 'los Rosales, falangistas'),
         ficha('Zona republicana', 'Ejecuciones sin juicio en el verano de 1936 · también miles de religiosos', 'en la zona republicana'),
         versus('Dos lecturas', 'Crimen de Estado', 'Tragedia de guerra', 'Concluyen que no fue', ll=['Tesis de los acusadores'], lr=['Tesis del abogado del diablo'])]
U[12] = [A('w23_tribunal', 'Ahora, lo que responden los hechos'),
         quote('Ninguna violencia previa justifica una ejecución sin juicio.', 'Lo que responden los hechos · 1', 'Primero:'),
         ficha('Informe de la Policía de Granada', 'Jefatura Superior · 9 de julio de 1965 · desmiente el «error»', 'Segundo:'),
         quote('Sin orden escrita no es sin cadena de mando.', 'Lo que responden los hechos · 3', 'Tercero:'),
         quote('Una injusticia no borra la otra.', 'Lo que responden los hechos · 4', 'Y cuarto:'),
         ficha('Aviso legal', 'Ejercicio periodístico de contraste · argumentos atribuidos a sus autores', 'Aviso legal'),
         ficha('DocuVox', 'No expresa su opinión ni justifica, avala o disculpa el crimen', 'No expresa la opinión'),
         ficha('Recreación narrativa', 'La voz del abogado del diablo no reproduce palabras literales de ninguna persona real', 'La voz del abogado'),
         ficha('Fuentes', 'Datos de fuentes historiográficas, atribuidos a sus autores', 'Los datos citados'),
         L('lorca_huerta_1932', 'Este documental respeta')]
PAUSA_ANTES, VA_CARTEL, PAUSA_DESPUES = 3.0, 1.6, 2.4  # respiro tras el capítulo anterior · segundos de cartel antes de la voz · respiro tras la pregunta
NP = lambda p: p
CAPS = {p: 3.2 for p in (5, 13, 24, 40, 48, 57, 63, 1001)}
TITULOS = {1001: 'Contrapunto: el abogado del diablo', 5: 'Primera pregunta: ¿por qué estaba Lorca en Granada?', 13: 'Segunda pregunta: ¿por qué buscó refugio en casa de un falangista?',
           24: 'Tercera pregunta: ¿quién decidió qué hacer con él?', 40: 'Cuarta pregunta: ¿cómo acabó aquella noche?',
           48: 'Quinta pregunta: ¿por qué lo mataron?', 57: 'Sexta pregunta: ¿cómo sabemos lo que sabemos?', 63: 'Última pregunta: ¿dónde está Lorca?'}
# Pausas (aviso de Joaquín 13-12): 1,5 s entre párrafos, 1,8 s al fin de unidad; más largas tras pregunta, revelación o cita fuerte.
GAP = {2: 1.9, 4: 1.7, 12: 1.8, 27: 2.0, 33: 2.0, 35: 1.9, 36: 2.0, 45: 2.0, 46: 1.9, 47: 2.4, 56: 2.0, 69: 1.9, 70: 2.0, 73: 2.0, 75: 2.2}
RESP = {11: dict(secs=2.6, shots=[A('t07_barranco')]), 37: dict(secs=3.0, shots=[A('w16_callejon')]),
        47: dict(secs=3.5, shots=[A('w17_campanario')]), 69: dict(secs=3.0, shots=[A('w08_acequia')])}
SIL = {}
MUS = {1001: ('capitulo', 60.0), 1003: ('tension', 30.0), 1010: ('tema', 40.0), 1: ('tema', 0.0), 13: ('capitulo', 30.0), 33: ('tension', 120.0), 40: ('clima', 45.0), 47: (None, None), 48: ('tema', 100.0),
       63: ('capitulo', 120.0), 70: ('tema', 114.0)}
AMBP = {}
LECTURA = set()
GIRO = {32}
def limpia(d): return {k: v for k, v in d.items() if v is not None}
AB = [dict(n=10, a=1, b=2, ab=True), dict(n=11, a=3, b=9, ab=True), dict(n=12, a=10, b=11, ab=True)]
VU = [o for o in VU if o['n'] != 9] + AB + [o for o in VU if o['n'] == 9]
units, chapters = [], []
for o in VU:
    n, a, b = o['n'], o['a'], o['b']; OFF = 1000 if o.get('ab') else 0; ps = (PA if o.get('ab') else P)[a:b + 1]; shots = U[n]; base = None
    if True:
        url = _voz(n)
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
        p0, p1 = a + g[0] + OFF, a + g[-1] + OFF
        pm = next((p for p in range(p0, p1 + 1) if p in MUS), None)
        if pm is not None: tr, off = MUS[pm]; units.append(dict(k='B', **({'track': tr} if tr else {}), **({'offset': off} if off is not None else {})))
        tag = '[lectura] ' if n in LECTURA else '[serious] '
        u = dict(k='N', n=n, text=tag + txt, url=url, shots=sh, gap=max([GAP[p] for p in range(p0, p1 + 1) if p in GAP] or [1.8 if p1 - OFF == b else 1.5]))
        if len(grupos) > 1 or base: u['clip'] = [ta, td]
        pt = next((p for p in range(p0, p1 + 1) if p in TITULOS), None)
        if pt is not None and pt == p0:  # cartel de capítulo: unidad T propia (respiro antes, voz con el cartel en pantalla, respiro después)
            for x in reversed(units):
                if x['k'] == 'N': x['gap'] = max(x.get('gap', 1.5), PAUSA_ANTES); break
            cs = [{k_: v_ for k_, v_ in s_.items() if k_ != 'at'} for s_ in sh]
            assert len(cs) == 1 and cs[0].get('card', {}).get('type') == 'capitulo', f'el cartel del capítulo (p{p0}) debe estar solo en su párrafo: {sh}'
            tu = dict(k='T', text=u['text'], url=url, shots=cs, secs=round(VA_CARTEL + td + PAUSA_DESPUES, 2), voice_at=VA_CARTEL)
            if len(grupos) > 1 or base: tu['clip'] = [ta, td]
            pm_ = next((p for p in range(p0, p1 + 1) if p in MUS), None)
            chapters.append(dict(unit=len(units), title=TITULOS[pt])); units.append(tu); continue
        if pt is not None: chapters.append(dict(unit=len(units), title=TITULOS[pt]))
        am = next((AMBP[p] for p in range(p0, p1 + 1) if p in AMBP), None)
        if am: u['amb'] = am
        if p1 in GIRO: u['giro'] = True
        units.append(u)
        for pr in [p for p in range(p0, p1 + 1) if p in RESP]: units.append(dict(k='M', **RESP[pr]))
assert sum(o['b'] - o['a'] + 1 for o in VU if not o.get('ab')) == len(P) - 1 and sum(o['b'] - o['a'] + 1 for o in VU if o.get('ab')) == len(PA) - 1, 'hay párrafos sin unidad'

def musica(f, title, credit, lic, page): return dict(url='assets/musica/' + f, fuente='wikimedia', title=title, credit=credit, license=lic, page=page, revisado=True)
MIX = 'https://assets.mixkit.co/music/'
job = dict(id=JID, recordatorio_suscripcion=dict(activar=True, primera=True, mitad=False, cierre=False, tiempos={'primera': 3000}, max_plano=20.0, clip_larga='assets/recordatorio/larga.mov', clip_corta='assets/recordatorio/corta.mov', audio_larga=f'jobs/{JID}/voces/recordatorio_larga.mp3', audio_corta=f'jobs/{JID}/voces/recordatorio_corta.mp3', permitir_marcador=False), title='García Lorca: ¿quién ordenó matarlo? | Documental completo', channel='DocuVox', stage=stage, perfil='editorial',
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
