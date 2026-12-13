# -*- coding: utf-8 -*-
"""«Franco y Hitler en Hendaya (1940): ¿por qué España no entró en la Segunda Guerra Mundial?» · construye job.json.
Uso: python3 build.py [stage]   (estructura copiada de jobs/lorca: capítulo con 3,0 s antes y 2,4 s después, contrapunto, voces partidas por párrafo)
Voz: 29 tramos ElevenLabs (voz_plan.json) ya nivelados a -20 LUFS (voces/vNN.mp3), partidos por párrafo con fabrica/cortes.py."""
import json, os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'fabrica'))
import cortes
HERE = os.path.dirname(os.path.abspath(__file__)); JID = 'hendaya1940'
stage = sys.argv[1] if len(sys.argv) > 1 else 'cast'
J = lambda f: json.load(open(os.path.join(HERE, f), encoding='utf-8'))
AI = J('recursos.json')['ai']; AUD = J('auditoria_visual.json'); RUNS = J('runs.json')
def paras(n): return [p.strip() for p in open(os.path.join(HERE, 'voz_texto', f'{n:02d}.txt'), encoding='utf-8').read().split('\n\n') if p.strip()]
def _voz(n): return f'jobs/{JID}/voces/v{n:02d}.mp3'
def A(k, at=None, **kw):
    k = 'hd_' + k
    assert k in AI and AUD.get(k, {}).get('estado') in ('aprobada', 'revisable'), f'imagen IA no aprobada: {k}'
    return dict(ai=AI[k], at=at, **kw)
IMG = f'jobs/{JID}/archivo/img/'
def L(name, at=None, **kw):
    assert os.path.exists(os.path.join(HERE, 'archivo', 'img', name + '.jpg')), name
    return dict(image=IMG + name + '.jpg', at=at, **kw)
def C(card, at=None, **kw): return dict(card=card, at=at, **kw)
def ficha(name, role, at): return C(dict(type='ficha', name=name, role=role), at)
def quote(text, attrib, at=None, **kw): return C(dict(type='quote', text=text, attrib=attrib, **kw), at)
def lista(header, items, at): return C(dict(type='list', header=header, items=items), at)
def versus(title, l, r, at, ll=(), lr=()): return C(dict(type='versus', title=title, left=dict(name=l, lines=list(ll), color=ROJO), right=dict(name=r, lines=list(lr), color=AZUL)), at)
def counter(to, label, at): return C(dict(type='counter', to=to, label=label), at)
def tline(header, ev, at): return C(dict(type='timeline', header=header, events=ev, anim='rapida'), at)
def mapa(title, bbox, pts, at): return C(dict(type='map', title=title, bbox=bbox, pulse=True, points=[dict(name=n, lon=x, lat=y) for n, x, y in pts], arrows=[], links=[]), at)
def cap(num, title, sub, k=None, at=None, kicker=None):
    c = dict(type='capitulo', kicker=kicker or f'Capítulo {num}', title=title, sub=sub)
    if k: c['ai'] = AI['hd_' + k]
    return dict(card=c, at=at)
ROJO = [170, 60, 50]; AZUL = [88, 128, 176]
def lt(n, r): return dict(lt=[n, r], lt_at=0.4)
# ---------- planos por tramo de voz (ancla = texto que se oye al empezar el plano) ----------
U = {
 1: [A('14_anden_frontera', 'El 23 de octubre'), L('franco_reus', 'Francisco Franco y Adolf', **lt('Francisco Franco', 'Jefe del Estado español')),
     A('17_tren_alejandose', 'Después, España no entró'),
     A('03_manos_pluma_mapas', 'La versión de siempre'), A('09_despacho_nocturno_madrid', 'Pero los documentos'),
     quote('¿Dijo Franco que no, o fue Hitler quien no quiso pagar?', 'La pregunta de este documental', '¿Dijo Franco que no'),
     A('07_puerto_sacos_grano', 'En este documental'), ficha('Fuentes', 'Al final del vídeo y en la descripción', 'Las fuentes')],
 2: [cap(1, '¿Qué necesitaba España en 1940?', 'España · octubre de 1940', k='11_mujeres_lavando_rio', at='¿Qué necesitaba España'),
     A('11_mujeres_lavando_rio', 'Empecemos por el país'), A('13_locomotora_via_danada', 'Faltan puentes'), A('05_labrador_bueyes', 'En el campo'),
     A('12_comedor_benefico', 'Y falta comida'), A('18_mujer_cesta_vacia', 'El racionamiento'),
     lista('Muertes por hambre · estimaciones', [['Mínimo', 'unas 200.000'], ['Máximo', 'hasta unas 600.000'], ['Cifra firme', 'no existe']], 'El hambre de aquellos'),
     A('06_estraperlo_callejon', 'Es el país que Franco'),
     ficha('Primera razón: la deuda', 'Ayuda de Alemania e Italia en la Guerra Civil', 'Primera razón'),
     A('03_manos_pluma_mapas', 'Y la voluntad de colaborar'),
     ficha('Mensaje de Franco a Hitler · 3-6-1940', 'Documentos diplomáticos alemanes citados por Paul Preston', 'así consta'),
     ficha('Segunda razón: el momento', 'Francia cae en seis semanas · junio de 1940', 'Segunda razón'),
     A('10_telegrafista', 'Parece que Alemania'),
     A('04_mapa_marruecos_gibraltar', 'Franco mira al mapa'),
     mapa('Lo que Franco quería', [-9.5, 30.5, 3.0, 40.0], [('Gibraltar', -5.35, 36.14), ('Orán', -0.64, 35.70), ('Marruecos francés', -6.84, 34.02)], 'el Marruecos francés')],
 3: [A('21_pasillo_ministerio', 'Los historiadores coinciden'),
     quote('No beligerancia', 'Fórmula del régimen en 1940 · en la práctica, a punto de entrar', 'no beligerancia')],
 4: [ficha('Ramón Serrano Suñer', 'Cuñado de Franco · ministro de Exteriores desde el 18-10-1940', 'Incluso hay un cambio'),
     L('serrano_himmler_berlin', 'En septiembre, Franco', **lt('Ramón Serrano Suñer', 'Enviado de Franco a Berlín · septiembre de 1940')),
     L('ribbentrop', 'El 16 de septiembre', **lt('Joachim von Ribbentrop', 'Ministro de Exteriores alemán')),
     versus('Dos lecturas de lo mismo', 'Alemania', 'España', 'Alemania ve las peticiones', ll=['Peticiones excesivas'], lr=['Promesas vagas']),
     A('02_salon_tren_espanol', 'De esa tensión'),
     lista('Primera pregunta, respondida', [['España necesita', 'comida y petróleo'], ['Franco quiere', 'territorio']], 'Primera pregunta, respondida')],
 5: [cap(2, '¿Qué pasó de verdad en Hendaya?', 'Hendaya · 23 de octubre de 1940', k='14_anden_frontera', at='¿Qué pasó de verdad'),
     mapa('Hendaya', [-4.5, 42.5, 0.5, 45.5], [('Hendaya', -1.78, 43.37)], 'Hendaya es una pequeña'),
     A('14_anden_frontera', 'El tren de Hitler llega'), L('hitler_franco_anden', 'Hitler baja, espera'), A('20_mesa_cena_vagon', 'Después llega el tren de Franco'),
     quote('Unos ocho minutos, casi diez según la prensa de la época', 'El retraso del tren de Franco', 'Y llega con retraso'),
     ficha('Serrano Suñer lo negó', 'Un retraso involuntario · sin prueba de que fuera táctica', 'Serrano Suñer lo negó'),
     A('01_tren_blindado', 'Hitler llega a la estación'), A('23_vagon_salon_validacion', 'Su tren es el de'),
     lista('Dentro del coche-salón', [['Jefes de Estado', 'Franco y Hitler'], ['Ministros', 'Ribbentrop y Serrano Suñer'], ['Intérpretes', 'sin nombre firme']], 'Seis personas'),
     ficha('Los intérpretes', 'Del lado español, el barón de las Torres · del alemán, dudas', 'Del lado español')],
 6: [A('25_despacho_validacion', 'Aquí hay un detalle'),
     lista('Fuentes del encuentro', [['Serrano Suñer', 'testimonio posterior'], ['Paul Schmidt', 'intérprete alemán'], ['Conde Ciano', 'diario']], 'Lo que sabemos'),
     ficha('Sin acta fiable', 'Cada fuente cuenta lo que le conviene', 'Y cada uno')],
 7: [L('mussolini_ciano_hitler_munich', 'Ciano, yerno', **lt('Galeazzo Ciano', 'Ministro de Exteriores italiano · yerno de Mussolini')),
     quote('Preferiría que le sacaran tres muelas', 'Atribuida a Hitler · Ciano anota 3, otras versiones 7 o 4', 'Es una frase atribuida')],
 8: [A('20_mesa_cena_vagon', '¿Por qué estaba tan irritado'), A('24_estacion_validacion', 'La primera conversación'),
     tline('Una jornada larga', [['15:20', 'Llega Hitler'], ['Tarde', 'Primera entrevista, algo más de dos horas'], ['20:00', 'Segunda reunión durante la cena'], ['Madrugada', 'La parte decisiva']], 'Y a las ocho'),
     A('02_salon_tren_espanol', 'Y lo que España pedía')],
 9: [cap(3, '¿Qué pidió Franco, y qué le ofreció Hitler?', 'El precio de entrar', k='04_mapa_marruecos_gibraltar', at='¿Qué pidió Franco'),
     A('27_gibraltar_validacion', 'Franco pide Gibraltar'),
     lista('Lo que pedía Franco', [['Gibraltar', 'británico'], ['Marruecos francés', 'territorio de Francia'], ['Orán', 'norte de África'], ['Río de Oro y Guinea', 'ampliación'], ['Trigo', 'unas 100.000 toneladas']], 'Pero Franco pide más'),
     versus('El nudo', 'Franco quiere', 'Hitler necesita', 'Aquí está el nudo', ll=['El Marruecos francés'], lr=['Mantener el acuerdo con Vichy']),
     L('petain', 'Y Francia, derrotada', **lt('Philippe Pétain', 'Mariscal · jefe del régimen de Vichy')),
     L('petain_hitler_montoire', 'Al día siguiente')],
 10: [ficha('Serrano Suñer', 'Alemania no puede disponer de un territorio que no ocupa', 'Serrano resumió')],
 11: [A('03_manos_pluma_mapas', 'Hitler y Ribbentrop'), quote('Sin promesa por escrito, Franco no entra', 'Resumen del nudo', 'Y sin esa promesa')],
 12: [ficha('Paul Preston', 'Historiador · «Franco y Hitler: el mito de Hendaya»', 'que dedicó un artículo'),
      L('hitler_reichstag', 'prueba de que Hitler', **lt('Hitler', 'Canciller alemán · 1940')),
      quote('Franco salió decepcionado, no victorioso', 'Tesis de Paul Preston', 'Franco salió decepcionado')],
 13: [A('21_pasillo_ministerio', 'Y entonces llega el giro'),
      quote('El no lo dijo Hitler, al precio', 'Lectura de Preston · giro del documental', 'El «no» lo dijo'),
      ficha('Protocolo de Hendaya', 'Documento secreto · adhesión al Pacto Tripartito sin fecha', 'Y el protocolo'),
      A('09_despacho_nocturno_madrid', 'Serrano Suñer se resiste'), A('16_mano_carta', 'El texto es ambiguo'),
      ficha('Franco no queda satisfecho', 'Él y Serrano envían su propia versión revisada', 'Y Franco no queda satisfecho')],
 14: [ficha('Bertram Gordon', 'Historiador · estudio de 2000', 'Para el historiador Bertram'),
      quote('Franco sí prometió entrar', 'Tesis de Gordon · solo desde febrero de 1941 intenta quedarse fuera', 'Gordon sostiene')],
 15: [quote('Hoy somos yunque, mañana seremos martillo', 'Frase atribuida por Serrano Suñer', 'La frase que más'),
      ficha('Segunda respuesta', 'En Hendaya no hay un no. Hay un regateo', 'Segunda respuesta'),
      quote('¿Habrías prometido por escrito el Marruecos francés a Franco, sabiendo que era de Vichy?', 'Pregunta para los comentarios · respóndela abajo', 'Y aquí quiero hacerte'),
      A('20_mesa_cena_vagon', 'Si hubieras sido Hitler'), ficha('¿Prometer o esperar?', 'La pregunta para los comentarios', 'O le habrías dicho'), ficha('DocuVox', 'Suscríbete: nos permite seguir haciendo historia con fuentes', 'Y si el documental')],
 16: [cap(4, '¿Qué pasó después de Hendaya?', 'Octubre de 1940 – febrero de 1941', k='19_carretera_pirineos', at='¿Qué pasó después'),
      A('19_carretera_pirineos', 'Hendaya no cierra nada'),
      tline('Un pulso de meses', [['30-10', 'Carta de Franco a Hitler'], ['12-11', 'Directiva 18'], ['17-18 nov', 'Serrano, en el Berghof'], ['5-12', 'Hitler pide el paso por España'], ['7-12', 'Canaris visita a Franco'], ['12-2-1941', 'Bordighera']], 'El 30 de octubre'),
      A('16_mano_carta', 'El 30 de octubre, Franco escribe'),
      ficha('Directiva 18', '12 de noviembre de 1940 · preparar la toma de Gibraltar', 'El 12 de noviembre'),
      A('15_refugio_alpino', 'Entre el 17 y el 18'),
      ficha('Investigación de Barro', 'Revista General de Marina · 2015', 'según la investigación'),
      quote('Franco exige un compromiso escrito sobre África; Hitler se niega', 'Berghof · noviembre de 1940', 'rechaza entrar ya'),
      A('22_vapor_estrecho', 'El 5 de diciembre'),
      L('canaris', 'Dos días después', **lt('Wilhelm Canaris', 'Almirante · jefe del espionaje militar alemán')),
      L('mussolini_ciano_hitler_munich', 'El 12 de febrero', **lt('Benito Mussolini', 'Líder italiano · Bordighera, 12-2-1941')),
      A('17_tren_alejandose', 'Y entonces, los dos bandos'),
      lista('Tercera respuesta', [['Una decisión de un día', 'no'], ['Un proceso de meses', 'negociación, hambre, guerra, temor a la derrota']], 'Tercera respuesta')],
 17: [cap(5, '¿Quién inventó la leyenda de Hendaya?', 'La propaganda posterior', k='21_pasillo_ministerio', at='¿Quién inventó'),
      A('21_pasillo_ministerio', 'Entonces, ¿de dónde sale')],
 18: [ficha('Paul Preston · 1992', '«Franco y Hitler: el mito de Hendaya»', 'El historiador Paul Preston'),
      quote('Uno de los mitos centrales de la propaganda franquista', 'Preston sobre el encuentro', 'Allí define')],
 19: [A('09_despacho_nocturno_madrid', 'La lógica es sencilla'),
      versus('La leyenda y los hechos', 'La leyenda', 'Lo que sabemos', 'El retraso de ocho minutos', ll=['Retraso = maniobra', 'Peticiones = truco', 'Muelas = Führer humillado'], lr=['Sin prueba de intención', 'Un precio real', 'Un protocolo, una promesa']),
      A('13_locomotora_via_danada', 'Pero, como hemos visto'),
      ficha('Cada pieza, otra lectura', 'Retraso · peticiones · protocolo', 'Y el protocolo, una promesa')],
 20: [A('19_carretera_pirineos', 'Preston añade'), L('petain_hitler_montoire', 'y el viaje a Hendaya', **lt('Pétain y Hitler', 'Montoire · 24-10-1940'))],
 21: [A('02_salon_tren_espanol', 'No hace falta')],
 22: [cap(6, '¿Y si Franco sí supo decir que no?', 'Contrapunto', k='08_oficiales_maqueta_gibraltar', at='¿Y si Franco sí', kicker='Contrapunto'),
      A('08_oficiales_maqueta_gibraltar', 'Hasta aquí hemos defendido'),
      ficha('El abogado del diablo', 'Una voz defenderá la tesis contraria', 'En este tramo'),
      ficha('Aviso', 'Ejercicio de contraste · no es la posición de DocuVox', 'Lo que vas a oír')],
 23: [ficha('Abogado del diablo', 'Recreación narrativa · argumentos de quienes sostienen la tesis contraria', 'Empecemos por una pregunta'),
      A('18_mujer_cesta_vacia', 'Argumento uno'),
      ficha('Serrano Suñer', '«Entre Hendaya y Gibraltar» · memorias', 'Serrano Suñer lo contó'),
      A('10_telegrafista', 'Argumento dos'), A('19_carretera_pirineos', 'Argumento tres'), A('22_vapor_estrecho', 'Argumento cuatro')],
 24: [quote('Franco, el astuto gallego, que engañó a Hitler', 'La tesis que dominó la propaganda', 'Esta es la tesis que')],
 25: [ficha('Tres objeciones', 'Protocolo · presión en 1940 · prudencia desde 1941', 'Los historiadores actuales'),
      lista('Las objeciones', [['Primera', 'el protocolo habla de adhesión'], ['Segunda', 'presionó para entrar todo el verano'], ['Tercera', 'prudencia solo desde 1941']], 'Primera: el protocolo')],
 26: [A('16_mano_carta', 'Y una última cosa'), quote('No aceptó ni una promesa vaga', 'Último argumento del abogado del diablo', 'No la aceptó')],
 27: [ficha('Aviso legal', 'Ejercicio periodístico de contraste · no expresa la opinión de DocuVox', 'Gracias'),
      ficha('Fuentes', 'Enlace en la descripción', 'El enlace a las fuentes'),
      A('14_anden_frontera', 'Ahora volvamos')],
 28: [cap(7, '¿Franco dijo que no… o no le dejaron decir que sí?', 'La respuesta', k='17_tren_alejandose', at='¿Franco dijo que no'),
      A('17_tren_alejandose', 'Volvamos a la pregunta'),
      versus('La respuesta más sólida', 'Franco', 'Hitler', 'Con lo que se sabe hoy', ll=['Quiso entrar, a su precio'], lr=['No podía pagar sin perder Vichy']),
      L('hitler_franco_saludo', 'Franco quiso entrar'),
      lista('Por qué España se quedó fuera', [['El hambre', ''], ['La falta de recursos', ''], ['Una negociación sin cierre', ''], ['Una guerra que cambió de rumbo', '']], 'España se quedó fuera'),
      A('12_comedor_benefico', 'Que la guerra cambiara'), A('23_vagon_salon_validacion', 'La historia no siempre'),
      A('22_vapor_estrecho', 'Y aquí está lo que queda'), ficha('Diecinueve meses', 'Del final de la Guerra Civil a Hendaya', 'Diecinueve meses después'), L('franco_1940', 'Se fue decidiendo')],
 29: [ficha('Siguiente documental', 'El asesinato de Calvo Sotelo · la chispa de la Guerra Civil', 'En el siguiente documental')],
}
PAUSA_ANTES, VA_CARTEL, PAUSA_DESPUES = 3.0, 1.6, 2.4
CAPS_RUN = {2: 'Primera pregunta: ¿qué necesitaba España en 1940?', 5: 'Segunda pregunta: ¿qué pasó de verdad en Hendaya?', 9: 'Tercera pregunta: ¿qué pidió Franco, y qué le ofreció Hitler?',
            16: 'Cuarta pregunta: ¿qué pasó después de Hendaya?', 17: 'Quinta pregunta: ¿quién inventó la leyenda de Hendaya?', 22: 'Contrapunto: el abogado del diablo',
            28: 'Última pregunta: ¿Franco dijo que no… o no le dejaron decir que sí?'}
GAPRUN = {1: 1.8, 4: 1.9, 8: 1.8, 15: 2.0, 16: 2.0, 28: 2.2}   # pausa al final de la unidad (s); más larga tras pregunta o revelación
RESP = {11: ('04_mapa_marruecos_gibraltar', 2.6), 13: ('15_refugio_alpino', 3.0), 21: ('06_estraperlo_callejon', 3.0)}   # respiros sin voz tras las revelaciones
MUS = {1: ('tema', 0.0), 2: ('capitulo', 20.0), 9: ('tension', 0.0), 13: ('tension', 40.0), 16: ('capitulo', 60.0), 22: ('tema', 30.0), 28: ('tema', 90.0)}
def limpia(d): return {k: v for k, v in d.items() if v is not None}
units, chapters = [], []
for r in RUNS:
    n = RUNS.index(r) + 1; ps = paras(n); shots = U[n]; url = _voz(n)
    if len(ps) == 1: tramos, grupos = [[0, 0]], [[0]]
    else: tramos, grupos = cortes.cortes(os.path.join(HERE, '..', '..', url), ps)
    texts = ['\n\n'.join(ps[k] for k in g) for g in grupos]
    asign = [[] for _ in grupos]; gi = 0
    for s in shots:
        if s.get('at'):
            while gi < len(grupos) and s['at'] not in texts[gi]: gi += 1
            assert gi < len(grupos), f'ancla «{s["at"]}» no está en el tramo {n} o está fuera de orden'
        asign[gi].append(limpia(s))
    k = 0
    while k < len(grupos):
        if not asign[k] and len(grupos) > 1:
            j = k - 1 if k > 0 else k + 1; lo, hi = min(j, k), max(j, k)
            grupos[lo:hi + 1] = [grupos[lo] + grupos[hi]]; asign[lo:hi + 1] = [asign[lo] + asign[hi]]
            tramos[lo:hi + 1] = [[tramos[lo][0], round(tramos[hi][0] + tramos[hi][1] - tramos[lo][0], 3)]]
            texts[lo:hi + 1] = ['\n\n'.join(ps[x] for x in grupos[lo])]; k = 0; continue
        k += 1
    if n in MUS: tr, off = MUS[n]; units.append(dict(k='B', track=tr, offset=off))
    for gidx, (g, (ta, td), txt, sh) in enumerate(zip(grupos, tramos, texts, asign)):
        last = gidx == len(grupos) - 1
        u = dict(k='N', n=n, text='[serious] ' + txt, url=url, shots=sh, gap=(GAPRUN.get(n, 1.8) if last else 1.5))
        if len(grupos) > 1: u['clip'] = [ta, td]
        if gidx == 0 and n in CAPS_RUN and g == [0]:   # cartel de capítulo: unidad T propia (respiro antes, voz con el cartel, respiro después)
            for x in reversed(units):
                if x['k'] == 'N': x['gap'] = max(x.get('gap', 1.5), PAUSA_ANTES); break
            cs = [{k_: v_ for k_, v_ in s_.items() if k_ != 'at'} for s_ in sh]
            assert len(cs) == 1 and cs[0].get('card', {}).get('type') == 'capitulo', f'el cartel del capítulo del tramo {n} debe estar solo en su párrafo: {sh}'
            tu = dict(k='T', text=u['text'], url=url, shots=cs, secs=round(VA_CARTEL + td + PAUSA_DESPUES, 2), voice_at=VA_CARTEL)
            if len(grupos) > 1: tu['clip'] = [ta, td]
            chapters.append(dict(unit=len(units), title=CAPS_RUN[n])); units.append(tu); continue
        units.append(u)
        if last and n in RESP: units.append(dict(k='M', secs=RESP[n][1], shots=[A(RESP[n][0])]))
def musica(f, title, credit, lic, page): return dict(url='assets/musica/' + f, fuente='wikimedia', title=title, credit=credit, license=lic, page=page, revisado=True)
job = dict(id=JID, title='Franco y Hitler en Hendaya: ¿por qué España no entró en la guerra? | Documental completo', channel='DocuVox', stage=stage, perfil='editorial',
           recordatorio_suscripcion=dict(activar=False),
           align=True, align_model='small', no_pad=True, reuse={'max': 1}, auto_sfx={}, sfx_max=6, max_shot=9.5, partir_largos=False, min_shot=1.6, anchor_lead=0.1,
           theme={'base': 'guerra_moderna', 'grade': 'neutro', 'dim': [158, 158, 150]},
           music={'tema': musica('albeniz_leyenda_musopen.ogg', 'Asturias (Leyenda), Suite española op. 47 — Isaac Albéniz', 'Isaac Albéniz (composición) · grabación de Musopen', 'Dominio público', 'https://commons.wikimedia.org/wiki/File:Isaac_Albeniz_-_suite_espanola_op._47_-_leyenda.ogg'),
                  'capitulo': musica('granados_goyescas_intermezzo_usmb.ogg', 'Intermezzo de Goyescas — Enrique Granados', 'Enrique Granados (composición) · U.S. Marine Band', 'Dominio público (obra del Gobierno de EE. UU.)', 'https://commons.wikimedia.org/wiki/File:Intermezzo_from_Goyescas_-_U.S._Marine_Band.ogg'),
                  'tension': musica('albeniz_rondena_iberia.ogg', 'Rondeña (Iberia) — Isaac Albéniz', 'Isaac Albéniz (composición) · grabación CC0', 'CC0', 'https://commons.wikimedia.org/wiki/File:Albéniz_-_Rondeña_from_Iberia.ogg')},
           audio=dict(voice_db=-20, bed_db={}, inter_db=-22, pause_stretch=1.0, pause_cap=1.0, gap_n=1.1, gap_q=1.0,
                      duck=dict(up=-21, down=-29.5, attack=0.3, release=1.1, hold=0.5, nivelar_k=1.0, max_boost=15, trim={'capitulo': 1.5, 'tension': 0.5})),
           tempo=1.0, parts=3, codec='hevc', max_kbps=750, audio_kbps='112k', intro=['assets/intro/docuvox.mp4'], seed=1940, seguro=True, chapters=chapters, units=units)
json.dump(job, open(os.path.join(HERE, 'job.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
Ns = [u for u in units if u['k'] in 'NT']
print(f'unidades {len(units)} (voz {len(Ns)}, música {sum(u["k"] == "B" for u in units)}) · planos {sum(len(u.get("shots", [])) for u in units)} · capítulos {len(chapters)}')
