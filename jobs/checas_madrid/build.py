# -*- coding: utf-8 -*-
"""«Las checas de Madrid» (1936). Construye job.json. Uso: python3 build.py [stage]
30 unidades de voz (voces/vNN.mp3, una toma por unidad, eleven_v4); ilustraciones IA hiperrealistas (ai/*.jpg) y tarjetas de datos."""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'fabrica'))
HERE = os.path.dirname(os.path.abspath(__file__)); JID = 'checas_madrid'
stage = sys.argv[1] if len(sys.argv) > 1 else 'cast'
U = json.load(open('/root/.docuvox_weave/units.json', encoding='utf-8')) if os.path.exists('/root/.docuvox_weave/units.json') else json.load(open(os.path.join(HERE, 'voz_unidades.json'), encoding='utf-8'))
def AI(n):
    # 'nombre@frase' ancla la imagen a esa frase de la locución (cambia 0,1 s antes de la palabra)
    n, _, at = n.partition('@')
    return dict(ai=f'jobs/{JID}/ai/{n}.jpg', rec='Ilustración', **({'at': at} if at else {}))
def C(card, at=None): return dict(card=card, **({'at': at} if at else {}))
def kw(word, sub): return C(dict(type='kw', word=word, sub=sub))
def counter(to, label): return C(dict(type='counter', to=to, label=label))
def tres(title, cols): return C(dict(type='tres', title=title, cols=cols))
VERDE = [88, 160, 100]; ROJO = [178, 60, 40]; ARENA = [170, 150, 120]
# unidad -> planos (en orden; sin ancla: se reparten por la duración de la voz)
S = {
 0: ['k02_ra_ventana_lluvia', 'b01_ra_butaca@Este cuaderno', 'c01_calle_coche_noche@Yo era periodista', 'k01_ra_foto_manos@Vi cosas que no pude publicar', 'c05_ra_retrato@Uno estaba allí para morir', 'b03_to_coche@Otro, porque no tuvo valor', 'b02_rj_puerta@Y el tercero', 'c02_ra_manos_cuaderno@Lo que voy a contarles', 'k02_ra_ventana_lluvia@cuánto hubo de verdad'],
 1: ['b06_sol_julio', 'c07_reparto_armas@El Gobierno había repartido armas', 'c11_barricada@Cuando terminó el combate', 'c08_camion_milicianos@en cada barrio', 'c10_ministerio_caos@La policía no se fiaba', 'c12_mujer_balcon@Detenían', 'b09_alcala@El propio Gobierno'],
 2: ['b07_puerta_taller', 'd01_ma_hija_reloj@Le gustaban los relojes', 'b05_familia_cocina@Tenía una hija de doce años', 'd07_pilar_espera@Y una mujer, Pilar', 'd02_lavapies_vecinos@En agosto, la guerra', 'c04_pendulo@Se hablaba por lo bajo', 'c10_ministerio_caos@política de Lenin'],
 3: ['d06_sombrero_calle'], 4: ['d04_carta_anonima', 'c03_tres_ventanas'], 5: ['d05_despedida_puerta'], 6: ['d07_pilar_espera'],
 7: ['d08_despacho_oficial', 'd09_fachada_bellas_artes@Su primera sede', 'c06_avenida_atardecer@Después se trasladó', 'd10_pasillo_fomento@una casa de la calle', 'd11_coches_negros@A Fomento se le atribuyen', 'd13_mapa_pinchos@Hubo unos doscientos', 'd14_brigada_puno@La de García Atadell', 'b10_sala_sombra@Durante mucho tiempo', 'd08_despacho_oficial@la burocracia del Partido', 'd10_pasillo_fomento@Lo fusilaron', 'd12_fichero@las fichas del Ministerio', 'g01_fomento_noche@Esto no era una turba'],
 8: ['e01_to_camion_pan'], 9: ['e02_to_parado'], 10: ['e04_to_coche_detenido', 'e03_to_fusil@Le dieron un fusil'], 11: ['e05_to_nauseas'],
 12: ['e08_to_desayuno', 'e07_to_cama@Porque no volver', 'e11_to_lista@en los juicios de la posguerra', 'e05_to_nauseas@Algunos decían'],
 13: ['f01_le_entra', 'b04_le_despacho@De pronto', 'f02_le_sello@un sello'],
 14: ['f03_le_espejo', 'f08_le_sonrisa@Después me di cuenta'],
 15: ['f04_le_lista', 'f05_le_perfil@Y es el que más te asusta', 'f07_dedos@Pero conviene decir también lo contrario'],
 16: ['g01_fomento_noche', 'g05_pasillo_oscuro@Entré con mi carné', 'f06_pasillo_zapatos@Lo primero que vi'], 17: ['g02_ma_celda'],
 18: ['b02_rj_puerta', 'f09_le_pasillo@Dentro estaba Leandro', 'k03_rj_cuaderno_noche@Esperé media hora'], 19: ['g03_ma_interrogatorio'],
 20: ['c09_comite_local', 'e09_fusil_gorra@Quien lo conseguía'], 21: ['e10_to_silueta_garaje'], 22: ['b03_to_coche'],
 23: ['h01_carretera_parabrisas', 'h03_to_volante_ojos@Yo no podía mirarle'], 24: ['d03_ma_cierra_taller'], 25: ['g04_gafas_rotas'],
 26: ['i03_defensor_trinchera', 'i01_gobierno_valencia@El seis, el Gobierno', 'i02_junta_defensa@La defensa de la capital', 'g06_amanecer_camion@El siete de noviembre', 'e04_to_coche_detenido@subidos a autobuses', 'h02_convoy@Los llevaron a Paracuellos', 'h04_paisaje_alba@Los historiadores aún discuten', 'i02_junta_defensa@que fuera Santiago Carrillo', 'h05_arroyo_sombreros@Lo que no se discute'],
 27: ['j01_angel_puerta_alcala', 'b09_alcala@inspector de Prisiones', 'j02_angel_multitud@una multitud quiso asaltar', 'j03_presos_salen@y no entraron'],
}
CARDS = {
 7: [C(dict(type='kw', word='COMITÉ PROVINCIAL DE INVESTIGACIÓN PÚBLICA', sub='Madrid · agosto de 1936 · sede en Fomento, 9'), 'Comité Provincial de Investigación')],
 26: [counter(1532, 'presos en la cárcel de Alcalá de Henares · 8-12-1936')],
 28: [kw('«CHECAS»: ¿MITO O REALIDAD?', 'Los historiadores no se ponen de acuerdo'),
      counter(8000, 'ejecuciones en Madrid en 1936 · estimación mínima de Julius Ruiz'),
      tres('Lo que dicen unos y otros', [
          dict(h='Documentado', color=VERDE, items=['Ejecuciones sin juicio en Madrid en 1936', 'Sacas de presos desde la cárcel Modelo desde el 7 de noviembre', 'Comités con policías, partidos y sindicatos']),
          dict(h='Discutido', color=ARENA, items=['Cifras exactas', 'Quién dio la orden de las sacas', 'Si «checa» es el término adecuado']),
          dict(h='También cierto', color=ROJO, items=['El bando sublevado ejecutó a decenas de miles', 'Un golpe militar en marcha y un enemigo a las puertas', 'La Causa General es una fuente tendenciosa'])]),
      AI('k03_rj_cuaderno_noche'), AI('d13_mapa_pinchos'), AI('i03_defensor_trinchera'), AI('d11_coches_negros'), AI('c08_camion_milicianos')],
 29: [AI('d01_ma_hija_reloj'), AI('c04_pendulo'), AI('k02_ra_ventana_lluvia'), AI('k01_ra_foto_manos'), AI('c05_ra_retrato'), kw('SUSCRÍBETE', '¿Usted habría conducido el coche?')],
}
GAP = {2: 0.6, 3: 0.3, 4: 0.5, 5: 0.5, 6: 3.0, 7: 1.6, 11: 1.4, 12: 2.4, 14: 0.8, 15: 1.2, 17: 0.4, 18: 0.8, 19: 0.4, 21: 0.6, 22: 3.4, 23: 0.6, 24: 0.4, 25: 4.0, 27: 2.0, 28: 2.0}
CAP = {0: 'Frío', 1: 'El Estado se rompe', 2: 'El relojero', 7: 'El comité', 8: 'El obligado', 13: 'El que disfruta', 16: 'La noche en Fomento', 23: 'La carretera', 26: 'La gran saca', 27: 'El Ángel', 28: 'La palabra', 29: 'Epílogo'}
MUS = {0: ('tema', 0.0), 2: ('clima', 0.0), 7: ('tension', 60.0), 13: ('clima', 40.0), 16: ('tension', 140.0), 23: ('tension', 0.0), 26: ('capitulo', 20.0), 27: ('capitulo', 100.0), 29: ('tema', 100.0)}
RESP = {7: (3.5, 'e06_to_espejo'), 13: (3.0, 'd03_ma_cierra_taller'), 23: (3.5, 'g06_amanecer_camion'), 26: (3.5, 'h05_arroyo_sombreros')}
units, chapters = [], []
for e in U:
    i = int(e['id'][1:3]) if 'id' in e else e['n']
    if i in RESP: units.append(dict(k='M', secs=RESP[i][0], shots=[AI(RESP[i][1])]))
    if i in MUS: t_, off = MUS[i]; units.append(dict(k='B', track=t_, offset=off))
    shots = [AI(n) if isinstance(n, str) else n for n in S.get(i, [])] + CARDS.get(i, [])
    # las tarjetas de la unidad 7/26 se intercalan al principio
    if i in (7, 26): shots = ([AI(S[7][0])] + CARDS[7] + [AI(n) for n in S[7][1:]]) if i == 7 else [AI(n) for n in S.get(i, [])] + CARDS[i]
    if i in (28, 29): shots = CARDS[i]
    if i in CAP: chapters.append(dict(unit=len(units), title=CAP[i]))
    units.append(dict(k='N', n=i, text='[serious] ' + (e['t'] if 't' in e else '\n\n'.join(e.get('parrafos', []))), url=f'jobs/{JID}/voces/v{i:02d}.mp3', shots=shots, gap=GAP.get(i, 1.1)))

def musica(f, title, credit, lic, page): return dict(url='assets/musica/' + f, fuente='wikimedia', title=title, credit=credit, license=lic, page=page, revisado=True)
MIX = 'https://assets.mixkit.co/music/'
job = dict(id=JID, recordatorio_suscripcion=dict(activar=True, max_plano=20.0, mitad=False, cierre=False, clip_larga='assets/recordatorio/larga_checas.mov', audio_larga=f'jobs/{JID}/voces/recordatorio_larga.mp3', texto_larga='Perdone la pausa. Si le está gustando, suscríbase y active la campanita: somos un canal pequeño y nos ayuda mucho. Y ahora, volvamos a la historia.', permitir_marcador=False),  title='Las checas de Madrid: la noche que vinieron a buscarme (1936)', channel='DocuVox', stage=stage, perfil='editorial',
           align=True, align_model='small', no_pad=True, reuse={'max': 1}, auto_sfx={}, sfx_max=4, max_shot=8.5, partir_largos=False, min_shot=1.6, anchor_lead=0.1,
           theme={'base': 'guerra_moderna', 'grade': 'neutro'},
           music={'tema': musica('albeniz_leyenda_musopen.ogg', 'Asturias (Leyenda), Suite española op. 47 — Isaac Albéniz', 'Isaac Albéniz (composición) · grabación de Musopen', 'Dominio público', 'https://commons.wikimedia.org/wiki/File:Isaac_Albeniz_-_suite_espanola_op._47_-_leyenda.ogg'),
                  'capitulo': musica('granados_goyescas_intermezzo_usmb.ogg', 'Intermezzo de Goyescas — Enrique Granados', 'Enrique Granados (composición) · U.S. Marine Band', 'Dominio público (obra del Gobierno de EE. UU.)', 'https://commons.wikimedia.org/wiki/File:Intermezzo_from_Goyescas_-_U.S._Marine_Band.ogg'),
                  'tension': musica('albeniz_rondena_iberia.ogg', 'Rondeña (Iberia) — Isaac Albéniz', 'Isaac Albéniz (composición) · grabación CC0', 'CC0', 'https://commons.wikimedia.org/wiki/File:Albéniz_-_Rondeña_from_Iberia.ogg'),
                  'clima': {'mixkit': MIX + '188/188.mp3', 'title': 'Echoes', 'artist': 'Andrew Ev', 'min_secs': 120}},
           audio=dict(voice_db=-20, bed_db={}, inter_db=-22, pause_stretch=1.0, pause_cap=1.0, gap_n=1.1, gap_q=1.0,
                      duck=dict(up=-21, down=-29.5, attack=0.3, release=1.1, hold=0.5, nivelar_k=1.0, max_boost=15, trim={'capitulo': 1.5, 'tension': 0.5})),
           tempo=1.0, parts=4, permitir_rerender='11-12-2026 (5.º render, con el diseño aprobado del recordatorio): orden de Joaquín de renderizar, revisar y repetir hasta que quede bien: imágenes ancladas a la palabra, recordatorio de suscripción colocado por la fábrica y caché de planos validada por decodificación (engine 47caa58)', codec='hevc', max_kbps=750, audio_kbps='112k', intro=['assets/intro/docuvox.mp4'], seed=2026, seguro=True,
           chapters=chapters, units=units)
if os.environ.get('RERENDER'): job['permitir_rerender'] = os.environ['RERENDER']
json.dump(job, open(os.path.join(HERE, 'job.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(f'unidades {len(units)} · planos {sum(len(u.get("shots", [])) for u in units)} · capítulos {len(chapters)}')
