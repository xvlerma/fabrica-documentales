#!/usr/bin/env python3
"""EJ18-D · D.10 · Prólogo de «Octubre de 1934» rehecho con las capacidades nuevas del motor.

Mismo texto y misma locución que el máster (v01, v02, v03 de Pepe García, sin créditos nuevos), con:
- tiempo audiovisual diseñado: respiros sin voz (unidades M), pausa tras «¿quién rompió primero la baraja?»,
  pausas naturales de la locución sin comprimir (pause_stretch 1.0);
- dirección musical: tema del episodio (Albéniz, «Leyenda») y apertura de capítulo con Granados («Intermezzo» de Goyescas),
  con ducking: la música baja bajo la voz y sube en pausas y respiros;
- diseño sonoro: ambientes por escena y efectos puntuales con ficha;
- grafismo: apertura de capítulo sobre imagen, presentación de personajes sobre contexto, mapa de simultaneidad,
  documento de archivo real de 1934 y comparativa.

    python3 jobs/octubre1934_d10/build_d10.py   → escribe jobs/octubre1934_d10/job.json"""
import json, os
J = 'jobs/octubre1934_d10'; O = 'jobs/octubre1934'; AI = f'{O}/ai_free/o34_'
SFX = json.load(open(f'{J}/sfx_elegidos.json')) if os.path.exists(f'{J}/sfx_elegidos.json') else {}
def ai(k, at=None, **kw): return dict(ai=f'{AI}{k}.jpg', at=at, **kw)
def C(card, at=None, **kw): return dict(card=card, at=at, **kw)
def sfx(nombre, db): return [SFX[nombre], db] if nombre in SFX else None
def amb(nombre, db=-33, **kw): return dict(file=SFX[nombre], db=db, **kw) if nombre in SFX else None
AZUL = [88, 128, 176]; AMB = [214, 150, 60]; ROJO = [170, 60, 50]
V = f'{O}/voces'

U = [
    dict(k='B', track='tema', offset=0.0),
    # 1 · Arranque en frío: tres segundos de ciudad de noche antes de la primera palabra
    dict(k='M', secs=4.2, amb=amb('noche_ciudad', -30, pre=0, post=0.4),
         shots=[C(dict(type='capitulo', ai=f'{AI}d2_escamots.jpg', kicker='Barcelona', title='6 de octubre de 1934', dim=0.5))]),
    dict(k='N', url=f'{V}/v01.mp3', clip=[0.0, 8.36], gap=0.8, amb=amb('multitud', -34),
         text='[serious] El seis de octubre de mil novecientos treinta y cuatro, hacia las ocho de la tarde, el presidente de la Generalitat sale al balcón de Barcelona.',
         shots=[ai('a1_balcon_noche', 'El seis de octubre', lt=['Palau de la Generalitat', 'Plaça de Sant Jaume · recreación'], lt_at=4.4)]),
    dict(k='N', url=f'{V}/v01.mp3', clip=[8.36, 5.1], gap=2.2, amb=amb('multitud', -32),
         text='[serious] «El Gobierno que presido asume todas las facultades del poder en Cataluña.»',
         shots=[C(dict(type='quote', text='El Gobierno que presido asume todas las facultades del poder en Cataluña.', attrib='Lluís Companys · 6 de octubre de 1934'), 'El Gobierno que presido')]),
    # 2 · Asturias y la pregunta
    dict(k='N', url=f'{V}/v02.mp3', clip=[0.0, 14.72], gap=0.35,
         text='[serious] Esa misma noche, a setecientos kilómetros, los mineros asturianos llevan ya un día disparando.\n\nDos insurrecciones. Un mismo Gobierno enfrente.\n\nY una pregunta que sigue abierta noventa años después: ¿quién rompió primero la baraja?',
         shots=[C(dict(type='map', title='Dos insurrecciones', bbox=[-10.5, 35.5, 4.5, 44.2], pulse=True,
                       points=[dict(name='Barcelona', lon=2.17, lat=41.39), dict(name='Oviedo', lon=-5.85, lat=43.36)], links=[[0, 1, '700 km']]), 'Esa misma noche'),
                ai('a2_mineros_carretera', 'llevan ya un día', sfx=sfx('disparos_lejanos', -31), sfx_pre=0.2),
                ai('v1_asalto_cuartel', 'Dos insurrecciones', sfx=sfx('explosion', -33), sfx_pre=0.0),
                ai('h1_oviedo_ocaso', 'Y una pregunta', kw='¿QUIÉN ROMPIÓ PRIMERO LA BARAJA?', kw_at=4.3, kw_dur=2.2)]),
    # 3 · Respiro: la pregunta se queda sola con la música
    dict(k='M', secs=3.6, amb=amb('rio', -34, pre=0.3, post=0.5), shots=[ai('h2_castillete', kw='¿QUIÉN ROMPIÓ PRIMERO LA BARAJA?', kw_at=0.05, kw_dur=3.3)]),
    dict(k='N', url=f'{V}/v02.mp3', clip=[14.72, 10.6], gap=1.4,
         text='[serious] Esta es la historia de quince días de octubre. Con documentos, con cifras y con sus responsables. Y con una norma: cuando los historiadores discrepen, lo diremos.',
         shots=[C(dict(type='timeline', anim='rapida', header='Quince días de octubre', events=[['4 oct', 'Huelga general'], ['6 oct', 'Estado Catalán'], ['12 oct', 'Tropas en Oviedo'], ['19 oct', 'Fin en Asturias']]), 'Esta es la historia'),
                C(dict(type='doc', commons='Ahora, diario gráfico,17 de octubre 1934.jpg', title='Ahora · 17 de octubre de 1934', lines=['La prensa de aquellos días', 'es una de las fuentes'],
                       source='Ahora, diario gráfico · dominio público', focus=[0.05, 0.02, 0.9, 0.42]), 'Con documentos', sfx=sfx('papel', -30), sfx_pre=0.1)]),
    # 4 · Apertura gráfica de capítulo con cambio de música
    dict(k='B', track='capitulo', offset=30.0),
    dict(k='M', secs=5.4, shots=[C(dict(type='capitulo', ai=f'{AI}b1_votacion_1933.jpg', kicker='Un año antes', title='Noviembre de 1933',
                                        sub='Las primeras elecciones generales con voto femenino'))]),
    dict(k='N', url=f'{V}/v03.mp3', gap=1.6,
         text='[serious] Para entender octubre hay que volver a noviembre de mil novecientos treinta y tres.\n\nEse mes, las derechas ganan las elecciones. La CEDA, el partido católico de José María Gil-Robles, es el grupo más numeroso del Congreso. Pero el presidente de la República, Niceto Alcalá-Zamora, no le encarga formar Gobierno. Se lo encarga a Alejandro Lerroux, el líder de los radicales.\n\nEs una decisión legal. Y deja una situación extraña: la mayor fuerza de la Cámara sostiene desde fuera a un Gobierno que no es el suyo.\n\nDurante once meses, la CEDA apoya a los radicales y espera. Y cada vez que sube el tono, la izquierda escucha lo mismo: que la derecha católica no ama la República, que la utiliza.',
         shots=[ai('c4_periodicos', 'Para entender octubre'),
                ai('b2_mitin_cine', 'Ese mes'),
                C(dict(type='ficha_ctx', ai=f'{AI}b3_cortes_1934.jpg', name='José María Gil-Robles', role='Líder de la CEDA, el grupo más numeroso del Congreso', color=AZUL,
                       ctx='Recreación · Congreso de los Diputados'), 'La CEDA, el partido'),
                C(dict(type='ficha', name='Niceto Alcalá-Zamora', role='Presidente de la República'), 'Pero el presidente'),
                C(dict(type='ficha_ctx', ai=f'{AI}c5_ministros_1934.jpg', name='Alejandro Lerroux', role='Líder del Partido Radical, presidente del Gobierno', color=AMB,
                       ctx='Recreación · Consejo de Ministros'), 'Se lo encarga'),
                C(dict(type='versus', title='Una situación extraña', left=dict(name='CEDA', lines=['Primera fuerza del Congreso', 'Fuera del Gobierno'], color=AZUL),
                       right=dict(name='Radicales', lines=['Segunda fuerza', 'Gobiernan con su apoyo'], color=AMB)), 'Y deja una situación'),
                C(dict(type='timeline', anim='rapida', header='1933-1934', events=[['19 nov 1933', 'Elecciones generales'], ['Dic 1933', 'Gobierno radical de Lerroux'], ['1934', 'La CEDA lo sostiene desde fuera']]), 'Durante once meses'),
                ai('b2_mitin_cine', 'Y cada vez que sube el tono')]),
]
for u in U:  # limpia claves vacías (efectos aún no elegidos)
    for s in u.get('shots', []):
        for k in [k for k, v in s.items() if v is None]: del s[k]
    if u.get('amb') is None: u.pop('amb', None)

LEY = dict(url='assets/musica/albeniz_leyenda_musopen.ogg', fuente='wikimedia', title='Asturias (Leyenda), Suite española op. 47 — Isaac Albéniz',
           credit='Isaac Albéniz (composición) · grabación de Musopen', license='Dominio público',
           page='https://commons.wikimedia.org/wiki/File:Isaac_Albeniz_-_suite_espanola_op._47_-_leyenda.ogg', revisado=True)
GOY = dict(url='assets/musica/granados_goyescas_intermezzo_usmb.ogg', fuente='wikimedia', title='Intermezzo de Goyescas — Enrique Granados',
           credit='Enrique Granados (composición) · U.S. Marine Band', license='Dominio público (obra del Gobierno de EE. UU.)',
           page='https://commons.wikimedia.org/wiki/File:Intermezzo_from_Goyescas_-_U.S._Marine_Band.ogg', revisado=True)
job = dict(id='octubre1934_d10', title='Octubre de 1934 · prólogo (muestra EJ18-D)', channel='DocuVox', stage='render', perfil='editorial',
           align=True, align_model='small', no_pad=True, reuse={'max': 1}, auto_sfx={}, sfx_max=4, max_shot=9.5, partir_largos=False, min_shot=1.6,
           anchor_lead=0.1, theme={'base': 'guerra_moderna', 'grade': 'neutro', 'dim': [158, 158, 150]},
           audio=dict(voice_db=-20, bed_db={}, inter_db=-22, pause_stretch=1.0, pause_cap=1.0, gap_n=1.5, gap_q=1.0,
                      duck=dict(up=-21, down=-29.5, attack=0.3, release=1.1, hold=0.5, nivelar_k=1.0, max_boost=15, trim={'capitulo': 1.5})),
           tempo=0.9, parts=1, codec='hevc', max_kbps=1200, audio_kbps='160k', intro=[], brand=dict(outro=False),
           music=dict(tema=LEY, capitulo=GOY), seed=1934, seguro=True, units=U,
           permitir_rerender='EJ18-D: segunda pasada de la MUESTRA (no del documental) tras revisar sincronía: arranque sin «ocho de la tarde» sobre imagen de día, cronologías con animación rápida por legibilidad, capitulo sin fundido interno')
json.dump(job, open(f'{J}/job.json', 'w'), ensure_ascii=False, indent=1)
EV = [dict(recurso=f'{AI}a1_balcon_noche.jpg', rotulo='Palau de la Generalitat', subtitulo='Plaça de Sant Jaume · recreación', contexto='el presidente de la Generalitat',
           estado='descripcion_ficha', ficha=f'{O}/ia/tanda_01.json', fecha='1934-10-06',
           acredita='Recreación IA aprobada en EJ18-B (auditoría visual; prompt en ia/tanda_01.json): fachada y balcón central del Palau de la Generalitat, '
                    'Plaça de Sant Jaume, de noche, con la multitud de espaldas. El rótulo nombra el lugar que enseña la imagen y declara que es recreación.')]
json.dump(EV, open(f'{J}/rotulos_evidencia.json', 'w'), ensure_ascii=False, indent=1)
print('unidades', len(U), '· planos', sum(len(u.get('shots', [])) for u in U), '· efectos', sorted(SFX))
