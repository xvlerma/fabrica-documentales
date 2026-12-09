# -*- coding: utf-8 -*-
"""«Pedro Sánchez - El informe de la UCO». Construye job.json. Uso: python3 build.py [stage]
Voz: 18 unidades ElevenLabs (voz_plan.json) partidas por párrafo con fabrica/cortes.py; cortes hablados reales (archivo/habla, modo sync);
imagen: folios reales del informe (archivo/folios), retratos con ficha (archivo/img), recreaciones IA con rótulo «Recreación» (ai/) y tarjetas."""
import json, os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'fabrica'))
import cortes
HERE = os.path.dirname(os.path.abspath(__file__)); JID = 'informe_uco'; ROOT = os.path.join(HERE, '..', '..')
stage = sys.argv[1] if len(sys.argv) > 1 else 'cast'
VT = json.load(open(os.path.join(HERE, 'voz_textos.json'), encoding='utf-8'))
FOC = json.load(open(os.path.join(HERE, 'archivo', 'folios', 'focos.json'), encoding='utf-8'))
PAR = {(n, k): p.replace('PSOE', 'Pesóe') for n, u in enumerate(VT) for k, p in enumerate(u['parrafos'])}
VOZ = {n: u['voz'] for n, u in enumerate(VT)}
# unidad -> [(mp3, [párrafos])]
SRC = {n: [(f'jobs/{JID}/voces/v{n:02d}.mp3', list(range(len(VT[n]['parrafos']))))] for n in range(len(VT))}
SRC[0] = [(f'jobs/{JID}/voces/v19.mp3', [0]), (f'jobs/{JID}/voces/v00.mp3', [1, 2])]
SRC[6] = [(f'jobs/{JID}/voces/v06.mp3', [0, 1, 2, 3, 4]), (f'jobs/{JID}/voces/v18.mp3', [5, 6, 7])]
SRC[18] = [(f'jobs/{JID}/voces/v21.mp3', [0, 1, 2])]   # gancho v2 («el one»)
SRC[19] = [(f'jobs/{JID}/voces/v22.mp3', [0, 1, 2, 3, 4])]   # explicación para quien no conoce el caso
SRC[20] = [(f'jobs/{JID}/voces/v23.mp3', [0, 1])]
SRC[21] = [(f'jobs/{JID}/voces/v24.mp3', [0, 1, 2, 3, 4, 5, 6, 7])]   # quién es quién   # aviso legal y fuentes
FO = f'jobs/{JID}/archivo/folios/'; IMG = f'jobs/{JID}/archivo/img/'; AID = f'jobs/{JID}/ai/'; HAB = f'jobs/{JID}/archivo/habla/'
SIN = 'Lectura dramatizada'

# ---------- atajos ----------
def ancho(f):  # el zoom del documento debe enseñar la frase entera: más ancho a los lados y un poco de aire arriba y abajo
    x, y, w, h = f; x2 = min(0.99, x + w + 0.07); x = max(0.01, x - 0.07); y2 = min(0.995, y + h + 0.012); y = max(0.0, y - 0.012)
    return [round(x, 3), round(y, 3), round(x2 - x, 3), round(y2 - y, 3)]
def folio(ep, at, lines=None, titulo=None, focus=None):
    f = FOC[ep]; return dict(card=dict(type='doc', layout='pleno', image=FO + f['file'], title=titulo or f'Informe UCO 180/2026 · folio {f["folio"]}',
        lines=lines or [], source='UCO · Audiencia Nacional · DP 150/2025', focus=ancho(focus or f['focus'])), at=at)
def pagina(fname, at, focus, titulo, lines=None):
    return dict(card=dict(type='doc', layout='pleno', image=FO + fname, title=titulo, lines=lines or [], source='UCO · Audiencia Nacional · DP 150/2025', focus=ancho(focus)), at=at)
def ret(name, at, lt1, lt2): return dict(image=IMG + name + '.jpg', at=at, lt=[lt1, lt2], lt_at=0.4)
def rec(name, at): return dict(ai=AID + name + '.jpg', at=at, rec='Recreación')
def quote(text, attrib, at): return dict(card=dict(type='quote', text=text, attrib=attrib), at=at)
def kw(word, sub, at): return dict(card=dict(type='kw', word=word, sub=sub), at=at)
def ficha(name, role, at): return dict(card=dict(type='ficha', name=name, role=role), at=at)
def counter(to, label, at, **kw_): return dict(card=dict(type='counter', to=to, label=label, **kw_), at=at)
def lista(header, items, at): return dict(card=dict(type='list', header=header, items=items), at=at)

CLIPS = {  # nombre -> (rótulo, medio·fecha)
 'aldama_trece_gancho': ('Víctor de Aldama', 'TRECE · 2-12-2026'),
 'aldama_telecinco': ('Víctor de Aldama', 'Informativos Telecinco · 22-6-2026'),
 'aldama_telemadrid_carcel': ('Víctor de Aldama', 'Telemadrid · 23-6-2026'),
 'aldama_x_indicios': ('Víctor de Aldama', 'Su cuenta de X · 29-11-2026'),
 'aldama_x_compromiso': None,
 'aldama_trenes_orden': ('Víctor de Aldama', 'Telemadrid · octubre de 2026'),
 'aldama_comisiones_lo_imagino': None,
 'koldo_prision': ('Koldo García', 'Vídeo en YouTube · diciembre de 2026'),
 'sanchez_2024_seguir': ('Pedro Sánchez', 'La Moncloa · 29-4-2024'),
}
def clip(name):
    txt = open(os.path.join(HERE, 'archivo', 'habla', name + '.txt'), encoding='utf-8').read().strip()
    sh = dict(file=HAB + name + '.mp4', sync=True)
    if CLIPS[name]: sh.update(lt=list(CLIPS[name]), lt_fijo=True, lt_at=0.5)
    return dict(k='R', url=HAB + name + '.mp3', text=txt, gap=1.0, shots=[sh])

# ---------- shots por párrafo (unidad, párrafo) ----------
S = {
 (0, 0): [pagina('portada_pdf001.jpg', 'entrega a un juez', [0.0, 0.0, 1.0, 0.55], 'Informe UCO 180/2026 · portada'), counter(154, 'folios', 'Ciento cincuenta y cuatro'),
          pagina('folio033_mariachis.jpg', 'el treinta y tres', [0.05, 0.2, 0.9, 0.35], 'Informe UCO 180/2026 · folio 33')],
 (1, 0): [quote('Me he pasado la tarde con Pedro Sánchez y sus mariachis.', f'{SIN} · mensaje de Javier Pérez Dolset · folio 33', None)],
 (0, 1): [pagina('folio033_mariachis.jpg', 'Lo escribe', [0.12, 0.38, 0.76, 0.06], 'Folio 33 · mensaje de Dolset a su hermana'), ficha('Víctor de Aldama', 'Empresario · colabora con la justicia, según él mismo', 'un hombre que lo sabe todo')],
 (0, 2): [counter(22, 'episodios', 'Veintidós episodios', prefix='')],

 (18, 0): [rec('juzgado_pasillo', 'entrega a un juez'), counter(154, 'folios', 'ciento cincuenta y cuatro'),
           pagina('folio152_chat_santos_sanchez_22secuencias.jpg', 'ponen de manifiesto', [0.1, 0.67, 0.8, 0.08], 'Informe UCO · folio 152', [SIN + ' del informe'])],
 (18, 1): [kw('«EL ONE»', 'una palabra que se repite en los mensajes', 'una palabra que se repite'),
           quote('Por orden del one · El one dice que seguir', 'Según mensajes de Leire Díez', 'Por orden del one'),
           pagina('ep18_folio137.jpg', 'En el folio ciento treinta y siete', [0.22, 0.30, 0.72, 0.095], 'Informe UCO 180/2026 · folio 137'),
           rec('moncloa_atardecer', 'Presidente del Gobierno')],
 (18, 2): [counter(22, 'episodios', 'Veintidós episodios', prefix=''), kw('UN APODO', 'que lo cambia todo', 'apodo')],
 (19, 0): [kw('PASO A PASO', 'sin jerga y sin siglas', 'Vamos por partes')],
 (19, 1): [pagina('portada_pdf001.jpg', 'La UCO es la unidad', [0.0, 0.0, 1.0, 0.45], 'Informe UCO 180/2026 · Delincuencia Económica'),
           rec('moviles_analisis', 'los móviles'), ret('ret_leire', 'Leire Díez', 'Leire Díez', 'Investigada'),
           ret('ret_cerdan', 'Santos Cerdán', 'Santos Cerdán', 'Investigado')],
 (19, 2): [rec('agentes_uco', 'Veintidós momentos'), lista('Cada episodio trae', [['una fecha', 'mensajes'], ['documentos', 'folios del informe']], 'con fecha'),
           ret('ret_sanchez', 'Pedro Sánchez', 'Pedro Sánchez', 'Presidente del Gobierno')],
 (19, 3): [kw('NO IMPUTADO', 'Sánchez, en esta causa', 'no está imputado'), quote('Se requeriría iniciar una investigación sobre esta persona, actualmente aforada.', 'La UCO · folio 153', 'haría falta abrir')],
 (19, 4): [pagina('portada_pdf001.jpg', 'lo que dice el informe', [0.0, 0.5, 1.0, 0.5], 'Informe UCO 180/2026 · portada')],
 (21, 0): [kw('QUIÉN ES QUIÉN', 'para no perderte', 'chuleta')],
 (21, 1): [ret('ret_sanchez', 'Pedro Sánchez', 'Pedro Sánchez', 'Presidente del Gobierno')],
 (21, 2): [ret('ret_cerdan', 'Santos Cerdán', 'Santos Cerdán', 'Exsecretario de Organización del PSOE')],
 (21, 3): [ret('ret_leire', 'Leire Díez', 'Leire Díez', 'Investigada'), kw('«LA FONTANERA»', 'apodo en la prensa', 'fontanera')],
 (21, 4): [ret('ret_dolset', 'Javier Pérez Dolset', 'Javier Pérez Dolset', 'Investigado'), quote('El gran jefe', 'Dolset sobre Pedro Sánchez · folio 104', 'el gran jefe')],
 (21, 5): [ret('ret_abalos', 'José Luis Ábalos', 'José Luis Ábalos', 'Exministro de Transportes'), ret('ret_koldo', 'Koldo García', 'Koldo García', 'Su antiguo asesor')],
 (21, 6): [ficha('Víctor de Aldama', 'Empresario · caso Koldo', 'Víctor de Aldama')],
 (21, 7): [kw('ATENTO A LOS NOMBRES', '22 episodios · una red', 'Atento')],
 (20, 0): [kw('PRESUNCIÓN DE INOCENCIA', 'todas las personas mencionadas', 'presunción de inocencia')],
 (20, 1): [kw('RECREACIÓN', 'ilustración, no imagen real', 'recreación'), lista('Fuentes', [['Informe UCO 180/2026', 'Audiencia Nacional'], ['TRECE', 'Telemadrid'], ['Informativos Telecinco', 'La Moncloa'], ['El Confidencial', 'Wikimedia Commons']], 'Fuentes')],
 (2, 0): [pagina('portada_pdf001.jpg', 'Informe número ciento ochenta', [0.0, 0.0, 1.0, 0.45], 'Informe UCO 180/2026 · Delincuencia Económica'), ficha('Juez Pedraz', 'Audiencia Nacional · Diligencias Previas 150/2025', 'juez Pedraz')],
 (2, 1): [ret('ret_leire', 'Leire Díez', 'Leire Díez', 'Investigada'), ret('ret_cerdan', 'Santos Cerdán', 'Santos Cerdán', 'Investigado'), counter(22, 'secuencias de hechos', 'veintidós secuencias')],
 (3, 0): [pagina('folio152_chat_santos_sanchez_22secuencias.jpg', None, [0.1, 0.67, 0.8, 0.08], 'Informe UCO · folio 152', [SIN + ' del informe'])],
 (2, 2): [quote('Habría sido al menos uno de los destinatarios y beneficiarios últimos', 'La UCO · en condicional', 'habla en condicional')],
 (2, 3): [lista('Los cuatro planos del informe', [['1', 'quién recibe el beneficio'], ['2', 'quién conoce'], ['3', 'quién se reúne'], ['4', 'quién decide']], 'quién recibe el beneficio')],
 (4, 0): [rec('carta_despacho2', 'una carta')],
 (4, 1): [ret('ret_dolset', 'Dolset', 'Javier Pérez Dolset', 'Investigado'), ret('ret_leire', 'Leire Díez coge', 'Leire Díez', 'Investigada'), rec('avion_amanecer', 'un avión')],
 (4, 2): [rec('moncloa_atardecer', 'va a Moncloa'), pagina('folio033_mariachis.jpg', 'la frase del folio', [0.12, 0.38, 0.76, 0.06], 'Folio 33 · mensaje de Dolset a su hermana')],
 (4, 3): [rec('sala_reunion', 'hay otra reunión'), rec('sede_partido', 'en Ferraz'),
          lista('Reunión en Ferraz · 26-4-2024 · según la UCO', [['Santos Cerdán · Leire Díez', 'Javier Pérez Dolset'], ['Antolín · Serrano', 'Antonio Hernando · Gabinete de la Presidencia']], 'Cerdán, Leire'),
          kw('20:30', 'tres medios publican a la vez', 'A las ocho y media')],
 (4, 4): [rec('atril_moncloa', 'Sánchez comparece')],
 (4, 5): [ret('ret_leire', 'Y Leire Díez', 'Leire Díez', 'Investigada')],
 (5, 0): [quote('Me ha mandado Santos ir. Tenemos información que ayudaría al presidente.', f'{SIN} · mensaje de Leire Díez · abril de 2024', None)],
 (5, 1): [quote('El jefe nos va a poner en un altar.', f'{SIN} · mensaje de Leire Díez · 29-4-2024', None)],
 (6, 0): [folio('ep02', 'Episodio dos'), ret('ret_cerdan', 'con Santos', 'Santos Cerdán', 'Investigado')],
 (6, 1): [folio('ep03', 'Episodio tres'), quote('Para el Presidente: no va a leer más', 'Según el mensaje de Pérez Dolset', 'para el Presidente')],
 (6, 2): [folio('ep04', 'Episodio cuatro'), rec('maquina_fango', 'máquina del fango')],
 (6, 3): [folio('ep05', 'Episodio cinco'), rec('mensaje_movil_noche', 'Pedro S. sabe'), quote('Excepcional valor probatorio', 'La UCO, sobre este mensaje', 'La UCO le atribuye')],
 (6, 4): [folio('ep06', 'Episodio seis'), folio('ep07', 'Episodio siete'), kw('CITACIÓN COMO TESTIGO', 'según el mensaje de Leire Díez', 'Es la citación')],
 (6, 5): [folio('ep08', 'Episodio ocho'), folio('ep09', 'Episodio nueve'), quote('No consta que se presentara ninguna querella', 'La UCO', 'La UCO apunta')],
 (6, 6): [folio('ep10', 'Episodio diez'), rec('llamada_despacho', 'cuando imputan'), ret('ret_bolanos', 'a Bolaños', 'Félix Bolaños', 'Ministro de la Presidencia y Justicia'), quote('Haz lo que te diga Leire', 'Según un audio de Dolset', 'haz lo que te diga Leire')],
 (6, 7): [folio('ep11', 'Episodio once'), rec('puno_mesa', 'puñetazo'), quote('El one dice que seguir. Que estoy haciendo cosas grandes.', 'Según un mensaje de Leire Díez', 'El one dice')],
 (7, 0): [folio('ep12', 'Episodio doce'), kw('POR ORDEN DEL ONE', 'según un mensaje de Leire Díez', 'por orden del one')],
 (7, 1): [folio('ep13', 'Episodio trece'), ret('ret_abalos', 'Ábalos', 'José Luis Ábalos', 'Exministro de Transportes'), rec('impresora', 'se imprime')],
 (7, 2): [folio('ep14', 'Episodio catorce'), quote('Dile al presidente y al jefe que espabilen', 'Mensaje de Ismael Oliver a Leire Díez, según la UCO', 'Oliver contesta')],
 (7, 3): [folio('ep15', 'Episodio quince'), folio('ep16', 'Episodio dieciséis'), rec('comite_crisis', 'comité de crisis'), folio('ep17', 'Episodio diecisiete')],
 (7, 4): [folio('ep18', 'Episodio dieciocho'), quote('Estoy haciendo un trabajo enorme', 'Según un mensaje de Leire Díez', 'estoy haciendo un trabajo')],
 (7, 5): [folio('ep19a', 'Episodio diecinueve'), ret('ret_abalos', 'Ábalos declara', 'José Luis Ábalos', 'Exministro de Transportes'), rec('restaurante_mesa', 'en el postre'), folio('ep19b', 'La UCO se pregunta')],
 (7, 6): [rec('agenda', 'anotación en una agenda'), folio('ep19c', 'Indicaciones'), kw('INTERPRETACIÓN DE LA UCO', 'la propia UCO reconoce que no puede situarla en el tiempo', 'Es una interpretación'), quote('Lo hago por el PSOE y el Gobierno.', 'Según otro mensaje de Leire Díez', 'Lo hago por')],
 (9, 0): [folio('ep20a', 'Episodio veinte'), rec('sala_declaracion', 'Dos testigos'), ficha('Daniel Mateo', 'Testigo', 'Daniel Mateo')],
 (10, 0): [quote('Me dice que no, que es el presidente… se vuelve a reír y me dice que no, que es Pedro.', f'{SIN} · declaración de Daniel Mateo', None)],
 (9, 1): [folio('ep20b', 'comandante Villalba'), rec('agentes_uco', 'el uno del partido')],
 (9, 2): [folio('ep21', 'Episodio veintiuno'), rec('fiscalia_noche', 'Fiscalía General')],
 (9, 3): [folio('ep22a', 'Y episodio veintidós'), ficha('Ignacio Stampa', 'Fiscal · reunión del 7 de mayo de 2025', 'Ignacio Stampa')],
 (11, 0): [folio('ep22b', None, [SIN + ' · transcripción de la UCO'])],
 (9, 4): [quote('Lo sabrá', 'Leire Díez, ante el fiscal · se refiere al ministro de Justicia', 'Lo sabrá')],
 (12, 0): [pagina('folio152_chat_santos_sanchez_22secuencias.jpg', 'Cinco de junio', [0.1, 0.5, 0.8, 0.2], 'Informe UCO · folio 152'), kw('13:18', 'captura de un chat con «Pedro Sánchez»', 'trece horas'), ret('ret_cerdan', 'iMac de Santos Cerdán', 'Santos Cerdán', 'Investigado'), rec('imac_borrado', 'se elimina')],
 (12, 1): [pagina('folio152_chat_santos_sanchez_22secuencias.jpg', 'La imagen es esta', [0.1, 0.53, 0.8, 0.16], 'Informe UCO · folio 152 · la captura')],
 (13, 0): [quote('Leído el documento de «La democracia es esto y funciona». Tiene algunas buenas ideas. Gracias. ¿Con quién lo has escrito? — Con mi equipo y revisado con Antonio Rodicio.', f'{SIN} · captura del folio 152', None)],
 (12, 2): [pagina('folio152_chat_santos_sanchez_22secuencias.jpg', 'Eso es lo que muestra', [0.05, 0.45, 0.9, 0.3], 'Informe UCO · folio 152')],
 (14, 0): [kw('153', 'folio · conclusión de la UCO', 'Folio ciento cincuenta y tres')],
 (15, 0): [pagina('folio153_conclusion_presuncion.jpg', None, [0.1, 0.37, 0.8, 0.12], 'Informe UCO · folio 153', [SIN + ' del informe'])],
 (14, 1): [kw('LA FRASE', 'folio 153', 'la frase')],
 (15, 1): [pagina('folio153_conclusion_presuncion.jpg', None, [0.1, 0.5, 0.8, 0.12], 'Informe UCO · folio 153', [SIN + ' del informe'])],
 (15, 2): [quote('Se requeriría iniciar una investigación sobre esta persona, actualmente aforada.', 'La UCO · folio 153', None)],
 (14, 2): [rec('juez_mesa', 'Lo que venga'), ficha('Juez Pedraz', 'Audiencia Nacional · decide qué hacer con el informe', 'depende del juez')],
 (16, 0): [dict(card=dict(type='capitulo', kicker='Después del informe', title='Los que hablan', sub='Aldama · Koldo García'), at=None)],
 (16, 1): [ficha('Víctor de Aldama', 'Empresario · colabora con la justicia, según él mismo', 'Víctor de Aldama')],
 (16, 2): [kw('TELEMADRID', '23 de junio de 2026', 'Telemadrid')],
 (16, 3): [kw('29 DE NOVIEMBRE', 'su cuenta de X', 'veintinueve de noviembre')],
 (16, 4): [rec('tren_cercanias', 'contrato de trenes'), counter(2400, 'millones de euros · contrato de trenes de Cercanías, según Aldama', 'dos mil cuatrocientos')],
 (16, 5): [kw('¿QUÉ PARTE IBA AL PRESIDENTE?', 'Aldama no lo afirma', 'qué parte iba')],
 (16, 6): [ret('ret_koldo', 'Koldo García', 'Koldo García', 'Condenado · en prisión')],
 (16, 7): [dict(card=dict(type='versus', title='Dos versiones', left=dict(name='Víctor de Aldama', lines=['Colabora con la justicia, según él'], color=[170, 60, 50]), right=dict(name='Koldo García', lines=['Condenado · desmiente una noticia sobre él'], color=[88, 128, 176])), at='Dos hombres'),
           pagina('portada_pdf001.jpg', 'ciento cincuenta y cuatro', [0.0, 0.0, 1.0, 0.55], 'Informe UCO 180/2026 · 154 folios')],
 (17, 0): [ret('ret_sanchez', 'Sánchez ha dicho', 'Pedro Sánchez', 'Presidente del Gobierno')],
 (17, 1): [rec('balanza_justicia', 'no ha pedido imputarlo'), kw('2027', 'el juez no prevé decidir antes', 'dos mil veintisiete')],
 (17, 2): [pagina('folio153_conclusion_presuncion.jpg', 'Veintidós episodios', [0.1, 0.37, 0.8, 0.12], 'Informe UCO · folio 153'), kw('PRESUNCIÓN', 'la palabra que deja escrita el informe', 'una palabra')],
 (17, 3): [rec('carcel_exterior', '¿Va a la cárcel'), rec('juez_mesa', 'Tú decides'), kw('PRESUNCIÓN DE INOCENCIA', 'hasta sentencia firme', 'comentarios')],
}
# ---------- guion: orden de emisión ----------
SEQ = [(18, 0), (18, 1), 'aldama_trece_gancho', (18, 2), 'M:titulo',
       (19, 0), (19, 1), (19, 2), (19, 3), (21, 0), (21, 1), (21, 2), (21, 3), (21, 4), (21, 5), (21, 6), (21, 7), (19, 4), (3, 0), (2, 2), (2, 3),
       (4, 0), (4, 1), (5, 0), (4, 2), (4, 3), (4, 4), 'sanchez_2024_seguir', (4, 5), (5, 1),
       (6, 0), (6, 1), (6, 2), (6, 3), (6, 4), (6, 5), (6, 6), (6, 7),
       (7, 0), (7, 1), (7, 2), (7, 3), (7, 4), (7, 5), (7, 6),
       (9, 0), (10, 0), (9, 1), (9, 2), (9, 3), (11, 0), (9, 4),
       (12, 0), (12, 1), (13, 0), (12, 2),
       (14, 0), (15, 0), (14, 1), (15, 1), (15, 2), (14, 2),
       (16, 0), (16, 1), 'aldama_telecinco', (16, 2), 'aldama_telemadrid_carcel', (16, 3), 'aldama_x_indicios', 'aldama_x_compromiso',
       (16, 4), 'aldama_trenes_orden', 'aldama_comisiones_lo_imagino', (16, 5), (16, 6), 'koldo_prision', (16, 7),
       (17, 0), (17, 1), (17, 2), (17, 3), (20, 0), (20, 1)]
MUS = {(18, 0): ('tension', 0.0), (19, 0): ('tema', 0.0), (6, 0): ('clima', 0.0), (7, 0): ('tension', 30.0), (9, 0): ('clima', 40.0), (12, 0): ('tension', 60.0),
       (14, 0): ('tema', 60.0), (16, 0): ('clima', 80.0), (17, 2): ('cierre', 0.0)}
CAP = {(19, 0): 'El informe', (4, 0): 'Episodio 1: la carta y las reuniones', (6, 0): 'Episodios 2 a 11', (7, 0): 'Episodios 12 a 19', (9, 0): 'Los testigos y la grabación',
       (12, 0): 'La captura borrada', (14, 0): 'La conclusión', (16, 0): 'Los que hablan', (17, 0): 'Cierre', (20, 0): 'Aviso legal y fuentes'}
GAP = {(18, 2): 1.6, (19, 4): 1.4, (1, 0): 2.8, (5, 1): 2.4, (6, 6): 3.4, (6, 7): 2.5, (7, 4): 2.4, (7, 6): 2.2, (9, 4): 2.6, (0, 2): 1.6, (2, 3): 1.4, (14, 2): 1.6, (15, 2): 0.9, (13, 0): 1.2}
RESP = {'M:juzgado_pasillo': dict(secs=3.0, shots=[dict(ai=AID + 'juzgado_pasillo.jpg', rec='Recreación')]),
        'M:titulo': dict(secs=3.6, shots=[dict(card=dict(type='capitulo', kicker='Informe UCO 180/2026', title='EL ONE', sub='Veintidós episodios. Un presidente. Según la UCO.'))])}

# ---------- piezas de voz (cortes por silencio) ----------
PIEZAS = {}   # (n, k) -> dict(mp3, clip, paras)
for n, srcs in SRC.items():
    for mp3, ks in srcs:
        ps = [PAR[(n, k)] for k in ks]
        if len(ps) == 1: tr, gr = [[0, 0]], [[0]]
        else: tr, gr = cortes.cortes(os.path.join(ROOT, mp3), ps, min_gap=0.15)
        for t_, g_ in zip(tr, gr):
            d = dict(mp3=mp3, clip=None if len(ps) == 1 else t_, paras=[ks[x] for x in g_], n=n)
            for k in d['paras']: PIEZAS[(n, k)] = d

units, chapters, emitidos = [], [], set()
for it in SEQ:
    if isinstance(it, str) and it.startswith('M:'):
        r = RESP[it]; units.append(dict(k='M', secs=r['secs'], shots=r['shots'])); continue
    if isinstance(it, str): units.append(clip(it)); continue
    n, k = it; pz = PIEZAS[it]
    if id(pz) in emitidos: continue
    emitidos.add(id(pz)); ks = pz['paras']; txt = '\n\n'.join(PAR[(n, x)] for x in ks)
    shots = []
    for x in ks:
        for s in S[(n, x)]:
            if s.get('at'): assert s['at'] in PAR[(n, x)], f'ancla «{s["at"]}» no está en {(n, x)}: {PAR[(n, x)][:70]}'
            shots.append({a: b for a, b in s.items() if b is not None})
    first = (n, ks[0])
    if first in MUS: tr_, off = MUS[first]; units.append(dict(k='B', track=tr_, offset=off))
    tag = '[serious] ' if VOZ[n] == 'NARRADOR' else '[lectura] '
    u = dict(k='N', n=n, text=tag + txt, url=pz['mp3'], shots=shots, gap=GAP.get((n, ks[-1]), 1.1))
    if pz['clip']: u['clip'] = pz['clip']
    for x in ks:
        if (n, x) in CAP: chapters.append(dict(unit=len(units), title=CAP[(n, x)]))
    units.append(u)
# comprobación: toda pieza emitida debe contener párrafos contiguos en SEQ
seq_vox = [it for it in SEQ if isinstance(it, tuple)]
for pz in {id(v): v for v in PIEZAS.values()}.values():
    idx = [seq_vox.index((pz['n'], k)) for k in pz['paras'] if (pz['n'], k) in seq_vox]
    assert idx == list(range(idx[0], idx[0] + len(idx))) if idx else True, f'pieza {pz["n"]}{pz["paras"]}: párrafos no contiguos en la secuencia (hay un corte entre ellos que no se pudo separar)'

MIX = 'https://assets.mixkit.co/music/'
job = dict(id=JID, title='Pedro Sánchez - El informe de la UCO', channel='DocuVox', stage=stage, perfil='editorial',
           align=True, align_model='small', no_pad=True, reuse={'max': 1}, auto_sfx={}, sfx_max=4, max_shot=8.0, partir_largos=False, min_shot=1.6, anchor_lead=0.1,
           theme={'base': 'guerra_moderna', 'grade': 'neutro'},
           music={'tema': {'mixkit': MIX + '565/565.mp3', 'title': 'Fallen (Asper)', 'artist': 'Eugenio Mininni', 'min_secs': 120},
                  'tension': {'mixkit': MIX + '605/605.mp3', 'title': 'Delirium', 'artist': 'Eugenio Mininni', 'min_secs': 120},
                  'clima': {'mixkit': MIX + '188/188.mp3', 'title': 'Echoes', 'artist': 'Andrew Ev', 'min_secs': 120},
                  'cierre': {'mixkit': MIX + '594/594.mp3', 'title': 'River Flow', 'artist': 'Eugenio Mininni', 'min_secs': 120}},
           audio=dict(voice_db=-20, bed_db={}, inter_db=-22, pause_stretch=1.0, pause_cap=1.0, gap_n=1.1, gap_q=1.0,
                      duck=dict(up=-21, down=-29.5, attack=0.3, release=1.1, hold=0.5, nivelar_k=1.0, max_boost=15)),
           tempo=1.0, parts=4, codec='hevc', max_kbps=750, audio_kbps='112k', intro=['assets/intro/docuvox.mp4'], seed=2026, seguro=True,
           chapters=chapters, units=units)
if os.environ.get('RERENDER'): job['permitir_rerender'] = os.environ['RERENDER']
json.dump(job, open(os.path.join(HERE, 'job.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
Ns = [u for u in units if u['k'] == 'N']
print(f'unidades {len(units)} (voz {len(Ns)}, clips {sum(u["k"] == "R" for u in units)}, respiros {sum(u["k"] == "M" for u in units)}) · planos {sum(len(u.get("shots", [])) for u in units)} · capítulos {len(chapters)}')

# ---------- evidencias de rótulos (rotulos_evidencia.json) y fichas de retratos ----------
FR = json.load(open(os.path.join(HERE, 'archivo', 'img', 'FICHAS_RETRATOS.json'), encoding='utf-8'))
POR = {'ret_' + k: v for k, v in FR.items()}
ev = []
for u in units:
    for sh_ in u.get('shots', []):
        if not sh_.get('lt'): continue
        rec_ = sh_.get('image') or sh_.get('file'); base = os.path.splitext(os.path.basename(rec_))[0]
        if sh_.get('file'):
            hj = json.load(open(os.path.join(HERE, 'archivo', 'habla', base + '.json'), encoding='utf-8'))
            ev.append(dict(recurso=rec_, rotulo=sh_['lt'][0], subtitulo=sh_['lt'][1], contexto=' '.join(re.findall(r'\w+', open(os.path.join(HERE, 'archivo', 'habla', base + '.txt'), encoding='utf-8').read())[:3]), estado='verificada',
                           ficha=f'jobs/{JID}/archivo/habla/{base}.json', fecha=hj['fecha'],
                           acredita=f'Clip real de {hj["medio"]} ({hj["fecha"]}); el rótulo nombra a quien habla, verificado contra la transcripción y el vídeo.'))
        else:
            f = POR[base]; fj = f'jobs/{JID}/archivo/img/{base}.json'
            json.dump(dict(title=f['original'].replace('File:', ''), credit=f['autor'], license=f['licencia'], fuente='wikimedia', page=f['pagina'], fecha_consulta='2026-12-09',
                           nombre=f['nombre'], descripcion=f.get('nota', ''), revisado=f['revisado']),
                      open(os.path.join(HERE, 'archivo', 'img', base + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
            ev.append(dict(recurso=rec_, rotulo=sh_['lt'][0], subtitulo=sh_['lt'][1], contexto=sh_.get('at') or '', estado='descripcion_ficha', ficha=fj, fecha='sin fecha en la ficha; consultada el 9-12-2026',
                           acredita=f'Retrato de Wikimedia Commons titulado «{f["original"]}» ({f["licencia"]}, {f["autor"]}).'))
json.dump(ev, open(os.path.join(HERE, 'rotulos_evidencia.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('rótulos con evidencia:', len(ev))
