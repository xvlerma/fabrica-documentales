# -*- coding: utf-8 -*-
"""EJ21 · «La Sanjurjada». Construye job.json. Uso: python3 jobs/ej21/build.py [stage]
Voz: 7 unidades ElevenLabs (voz_plan.json; una por sección del guion) partidas por párrafo con fabrica/cortes.py (sin regenerar).
Imagen: archivo con ficha (archivo/img), IA aprobada (recursos.json + auditoria_visual.json) y tarjetas. Recreaciones IA rotuladas en créditos."""
import json, os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'fabrica'))
import cortes
HERE = os.path.dirname(os.path.abspath(__file__)); JID = 'ej21'
stage = sys.argv[1] if len(sys.argv) > 1 else 'cast'
J = lambda f: json.load(open(os.path.join(HERE, f), encoding='utf-8'))
AI = J('recursos.json')['ai']; AUD = J('auditoria_visual.json')

P = [None]
for l in open(os.path.join(HERE, 'guion.md'), encoding='utf-8').read().splitlines():
    if not l.strip() or l.startswith(('#', '>')): continue
    P.append(re.sub(r'\s*\[V[^\]]*\]', '', l).strip())
# unidades de voz = secciones del guion: (n, primer párrafo global, último)
VU, a0 = [], 1
for n, k in enumerate([6, 8, 9, 8, 8, 8, 7]): VU.append(dict(n=n, a=a0, b=a0 + k - 1)); a0 += k
assert a0 - 1 == len(P) - 1, (a0 - 1, len(P) - 1)

def A(k, at=None, **kw):
    assert k in AI and AUD.get(k, {}).get('estado') in ('aprobada', 'revisable'), f'imagen IA no aprobada: {k}'
    return dict(ai=AI[k], at=at, **kw)
IMG = f'jobs/{JID}/archivo/img/'
def L(name, at=None, **kw):
    assert os.path.exists(os.path.join(HERE, 'archivo', 'img', name + '.jpg')), name
    f = json.load(open(os.path.join(HERE, 'archivo', 'img', name + '.json')))
    assert f.get('revisado') and f.get('uso') in ('OK', 'RETRATO', 'SOLO_1936', 'RIF_1921'), f'ficha no revisada: {name}'
    return dict(image=IMG + name + '.jpg', at=at, **kw)
def C(card, at=None, **kw): return dict(card=card, at=at, **kw)
def ficha(name, role, at): return C(dict(type='ficha', name=name, role=role), at)
def lista(header, items, at): return C(dict(type='list', header=header, items=items), at)
def versus(title, l, r, at, cl=None, cr=None, ll=(), lr=()): return C(dict(type='versus', title=title, left=dict(name=l, lines=list(ll), color=cl or ROJO), right=dict(name=r, lines=list(lr), color=cr or AZUL)), at)
def counter(to, label, at): return C(dict(type='counter', to=to, label=label), at)
def tline(header, ev, at): return C(dict(type='timeline', header=header, events=ev, anim='rapida'), at)
def doc(name, title, lines, at, focus=None, source=None, **kw):
    return dict(card=dict(type='doc', layout='pleno', image=IMG + name + '.jpg', title=title, lines=lines, source=source, focus=focus or [0.0, 0.0, 1.0, 0.5]), at=at, **kw)
def mapa(title, bbox, pts, at): return C(dict(type='map', title=title, bbox=bbox, pulse=True, points=[dict(name=n, lon=x, lat=y) for n, x, y in pts], arrows=[], links=[]), at)
ROJO = [170, 60, 50]; AZUL = [88, 128, 176]; AMB_C = [214, 150, 60]
ESP = [-10.5, 34.6, 4.5, 44.2]
SEV, MAD, HUE = ('Sevilla', -5.99, 37.39), ('Madrid', -3.70, 40.42), ('Huelva', -6.95, 37.26)

U = {
 0: [A('e1_coche_sevilla', 'Sevilla. Madrugada', kw='SEVILLA · 10 DE AGOSTO DE 1932', kw_at=0.4, kw_dur=3.0),
     L('jose_sanjurjo_sacanell', 'Uno es un general condecorado'),
     L('general_sanjurjo', 'El general se llama', lt=['José Sanjurjo', 'General · marqués del Rif'], lt_at=0.6),
     mapa('Sevilla · Huelva · frontera de Portugal', ESP, [SEV, HUE], 'huirá hacia Portugal'),
     L('sanjurjada_10_de_agosto_de_1932', 'tiene nombre'),
     ficha('La Sanjurjada', '10 de agosto de 1932 · primer golpe militar contra la Segunda República', 'Fue el primer golpe'),
     A('e15_mola_despacho', 'Es qué aprendieron'),
     versus('¿Un ensayo?', '10 de agosto de 1932', '18 de julio de 1936', '¿Fue la Sanjurjada el ensayo', cl=AMB_C, cr=AZUL, ll=['La Sanjurjada'], lr=['El golpe de julio'])],
 1: [L('sanjurjo_neila_ciria', 'hay que mirar el Ejército'),
     lista('El Ejército de 1931', [['Exceso de oficiales', 'la reforma de Azaña quería reducirlos'], ['Mando civil', 'el ministro de la Guerra era un civil']], 'Era un Ejército con exceso'),
     L('general_sanjurjo_ortiz_btv1b53101248t', 'Sanjurjo mandaba la Guardia Civil'),
     tline('Sanjurjo, 1932', [['3 feb 1932', 'Azaña lo aparta de la Guardia Civil'], ['1932', 'Destino: Carabineros']], 'Azaña lo apartó'),
     lista('Rechazo entre conservadores, Ejército e Iglesia', [['Estatuto de Cataluña', 'autonomía regional'], ['Reforma agraria', 'tierras y propietarios'], ['Reforma militar', 'oficiales y mandos']], 'El Estatuto de Cataluña'),
     ficha('Entrevista · abril de 1932', 'Sanjurjo, a un periódico francés: el Ejército debía intervenir contra la anarquía', 'Sanjurjo dijo a un periódico'),
     lista('Alrededor de Sanjurjo', [['Barrera', 'militar'], ['Cavalcanti', 'militar'], ['Goded', 'militar'], ['Fernández Pérez', 'militar']], 'Alrededor de él'),
     versus('¿Qué buscaban?', 'Devolver la monarquía', 'Cambiar el Gobierno', '¿Buscaban devolver', cl=ROJO, cr=AZUL, ll=['Una lectura'], lr=['Otra lectura']),
     ficha('Sanjurjo, 1932', 'Su rebelión era contra el Gobierno, no contra el régimen', 'Sanjurjo afirmó')],
 2: [mapa('El plan: dos mitades', ESP, [SEV, MAD], 'El plan tenía dos mitades'),
     tline('10 de agosto de 1932', [['≈3:00', 'Sanjurjo llega a Sevilla'], ['3:30', 'Se alza la Remonta, en Madrid'], ['4:00', 'Hora fijada del golpe']], 'fijaron la hora'),
     A('e6_gobierno_sabe', 'Pero en Madrid'),
     A('e2_cuartel_tetuan', 'A las tres y media'),
     counter(72, 'hombres: 69 soldados y 3 oficiales · Remonta de Caballería, Tetuán', 'Setenta y dos hombres'),
     ficha('Objetivos en Madrid', 'Ministerio de la Guerra y Palacio de Comunicaciones · no los consiguieron', 'Iban a tomar'),
     counter(10, 'muertos en Madrid · según el corresponsal de The Times', 'El corresponsal de The Times'),
     L('sanjurjada_10_de_agosto_de_1932', 'Mientras tanto'),
     A('e9_guarnicion_sevilla', 'Durante unas horas'), A('e8_tablada', 'Solo el aeródromo'),
     A('e7_huelga_sevilla', 'Pero los sindicatos')],
 3: [A('e3_comision_oficiales', 'La una de la madrugada'),
     ficha('Sevilla · 1 de la madrugada', 'Los oficiales de la guarnición no se enfrentarán a las tropas que llegan de Madrid', 'Se acabó'),
     mapa('La huida', ESP, [SEV, HUE], 'Sanjurjo sale de Sevilla'),
     A('e4_policia_huelva', 'A primera hora'),
     ficha('Huelva · 11 de agosto de 1932', 'Un policía, Joaquín Segovia, detiene al general Sanjurjo', 'El policía levantó el fusil'),
     L('arrestation_du_general_sanjuijo_btv1b9035454m', 'Fue detenido junto'),
     tline('La Sanjurjada', [['10 ago 1932', 'Golpe en Sevilla y Madrid'], ['11 ago 1932', 'Sanjurjo, detenido en Huelva']], 'La Sanjurjada había terminado')],
 4: [ficha('Cortes · 11 de agosto de 1932', 'Azaña presenta un proyecto para apartar de sus puestos a los funcionarios implicados', 'Un día después del golpe'),
     A('e10_prensa_cerrada', 'Fueron cerrados'),
     counter(5000, 'detenidos en toda España (más de)', 'Más de cinco mil'),
     L('juicio_de_la_sanjurjada', 'Sanjurjo fue juzgado'),
     doc('luz_diario_de_la_republica_25_de_agosto_de_1932_juicio_de_la', 'Luz · 25 de agosto de 1932', [], 'El Tribunal lo condenó', focus=[0.0, 0.05, 1.0, 0.3], source='Luz, diario de la República, 25-8-1932 · Hemeroteca Digital (BNE) · dominio público'),
     L('adueso_espagne_vue_exterieure_de_la_prison_ou_sanjuyo_purger', 'Fue trasladado en secreto', lt=['Penal del Dueso, Santoña', 'Agencia Mondial · 1932'], lt_at=0.6),
     L('a_dueso_espagne_la_cellule_52_ou_sera_sanjuyo_btv1b9035653w', 'el preso número'),
     A('e11_vapor_deportados', 'segunda respuesta'),
     counter(145, 'jefes, oficiales y civiles deportados · 11 de septiembre de 1932', 'ciento cuarenta y cinco'),
     L('la_deportation_des_conspirateurs_espagnols_le_fort_et_l_aero', 'Villa Cisneros', lt=['Villa Cisneros (Sáhara)', 'Agencia Mondial · septiembre de 1932'], lt_at=0.6),
     L('a_dueso_espagne_les_deportes_dans_la_cour_de_la_prison_btv1b', 'La República se defendía'),
     A('e12_barco_pesca', 'Aquel invierno'),
     counter(29, 'deportados escaparon a Portugal en un barco de pesca', 'veintinueve'),
     ficha('Marzo de 1934', 'El Gobierno de Lerroux amnistía a Sanjurjo', 'En marzo de'),
     A('e13_estoril', 'Se instaló')],
 5: [versus('¿Radicalizó a la izquierda?', 'Para algunos historiadores', 'Para otros', 'Para algunos historiadores', cl=ROJO, cr=AZUL, ll=['Estatuto de Cataluña y reforma agraria, semanas después'], lr=['Esos proyectos ya se tramitaban desde 1931']),
     ficha('Septiembre de 1932', 'Las Cortes aprueban el Estatuto de Cataluña y la ley de reforma agraria', 'Pocas semanas después'),
     lista('Por qué no bastó', [['Improvisación', 'sin una preparación sólida'], ['Un general famoso', 'a la cabeza'], ['Sin coordinación', 'entre las guarniciones']], 'Para los conspiradores'),
     counter(5, '% de los oficiales apoyó la Sanjurjada · estimación de Stanley Payne', 'El historiador Stanley Payne'),
     A('e15_mola_despacho', 'En mil novecientos treinta y seis'),
     mapa('Principales ciudades de España', ESP, [MAD, SEV, ('Barcelona', 2.17, 41.39), ('Valencia', -0.38, 39.47), ('Pamplona', -1.64, 42.82)], 'Una de las condiciones'),
     L('general_sanjurjo', 'Y un nombre volvió'),
     A('e14b_avioneta', 'Murió el veinte')],
 6: [L('josesanjurjo', 'Entonces'),
     lista('Lo que enseñó', [['Planificación', 'más cuidada'], ['Coordinación', 'entre guarniciones'], ['Mando', 'el de Mola']], 'En lo que enseñó'),
     versus('Dos golpes', '1932 · Sanjurjada', '1936 · 18 de julio', 'En lo que era', cl=AMB_C, cr=AZUL, ll=['Derribar a un Gobierno', 'Pronunciamiento de viejo estilo'], lr=['Destruir un régimen', 'Conspiración que acabó en guerra']),
     lista('Dos formas de golpe', [['1932', 'pronunciamiento de viejo estilo'], ['1936', 'conspiración que acabó en una guerra']], 'Y la Sanjurjada fue'),
     lista('Dos hechos', [['1932', 'el Ejército ya se había levantado contra un Gobierno legítimo'], ['1934', 'su jefe sale de la cárcel, amnistiado, 19 meses después']], 'Dos cosas son hechos'),
     ficha('Argumento contrario', 'Para algunos historiadores, la conspiración de 1936 empezó tras las elecciones de febrero', 'Y hay un argumento contrario'),
     ficha('Su razonamiento', 'Ver en la Sanjurjada un ensayo sería proyectar el final hacia atrás', 'Ver en la Sanjurjada un ensayo'),
     ficha('Calvo Sotelo', '13 de julio de 1936 · documental ya publicado en DocuVox', 'Se llamó Calvo Sotelo'),
     L('sanjurjotribunal', 'Y tú')],
}
TITULOS = {0: 'Apertura', 1: 'Un general apartado', 2: 'La noche del diez de agosto', 3: 'Veinticuatro horas', 4: 'Lo que hizo la República', 5: 'Qué aprendió cada uno', 6: '¿Ensayo o precedente?'}
GAP = {26: 1.6, 4: 1.2, 29: 1.1, 54: 1.5}   # «Se acabó», «huirá hacia Portugal», «le estrechó la mano», cierre (pausas del guion, sin relleno)
MUS = {1: ('tema', 0.0), 7: ('capitulo', 30.0), 15: ('clima', None), 24: (None, None), 27: ('tension', 120.0), 32: ('capitulo', 120.0), 40: ('tension', 200.0), 48: ('tema', 114.0)}

def limpia(d): return {k: v for k, v in d.items() if v is not None}
units, chapters = [], []
for o in VU:
    n, a, b = o['n'], o['a'], o['b']; ps = P[a:b + 1]; shots = U[n]
    url = f'jobs/{JID}/voces/v{n:02d}.mp3'
    tramos, grupos = cortes.cortes(os.path.join(HERE, '..', '..', url), ps)
    assert sum(len(g) for g in grupos) == len(ps)
    texts = ['\n\n'.join(ps[k] for k in g) for g in grupos]
    asign = [[] for _ in grupos]; gi = 0
    for s in shots:
        if s.get('at'):
            while gi < len(grupos) and s['at'] not in texts[gi]: gi += 1
            assert gi < len(grupos), f'ancla «{s["at"]}» no está en la unidad {n} o está fuera de orden'
        asign[gi].append(limpia(s))
    k = 0
    while k < len(grupos):
        if not asign[k] and len(grupos) > 1:
            j = k - 1 if k > 0 else k + 1; lo, hi = min(j, k), max(j, k)
            grupos[lo:hi + 1] = [grupos[lo] + grupos[hi]]; asign[lo:hi + 1] = [asign[lo] + asign[hi]]
            tramos[lo:hi + 1] = [[tramos[lo][0], round(tramos[hi][0] + tramos[hi][1] - tramos[lo][0], 3)]]
            texts[lo:hi + 1] = ['\n\n'.join(ps[x] for x in grupos[lo])]; k = 0; continue
        k += 1
    first = True
    for g, (ta, td), txt, sh in zip(grupos, tramos, texts, asign):
        p0, p1 = a + g[0], a + g[-1]
        if p0 in MUS: tr, off = MUS[p0]; units.append(dict(k='B', **({'track': tr} if tr else {}), **({'offset': off} if off is not None else {})))
        if first: chapters.append(dict(unit=len(units), title=TITULOS[n])); first = False
        u = dict(k='N', n=n, text='[serious] ' + txt, url=url, shots=sh, gap=GAP.get(p1, 1.1 if p1 == b else 0.7))
        if len(grupos) > 1: u['clip'] = [ta, td]
        units.append(u)

def musica(f, title, credit, lic, page): return dict(url='assets/musica/' + f, fuente='wikimedia', title=title, credit=credit, license=lic, page=page, revisado=True)
MIX = 'https://assets.mixkit.co/music/'
cs = json.load(open(os.path.join(HERE, '..', 'calvosotelo', 'job.json'), encoding='utf-8'))
job = dict(id=JID, title='La Sanjurjada: el golpe de 1932 que fracasó en un día', channel='DocuVox', stage=stage, perfil='editorial',
           align=True, align_model='small', no_pad=True, reuse={'max': 1}, auto_sfx={}, sfx_max=0,
           max_shot=9.5, partir_largos=False, min_shot=1.6, anchor_lead=0.1,
           theme={'base': 'guerra_moderna', 'grade': 'neutro', 'dim': [158, 158, 150]},
           music=cs['music'], audio=cs['audio'], tempo=1.0, parts=2, codec='hevc', max_kbps=750, audio_kbps='112k',
           intro=['assets/intro/docuvox.mp4'], seed=1932, seguro=True, chapters=chapters, units=units)
if os.environ.get('RERENDER'): job['permitir_rerender'] = os.environ['RERENDER']
json.dump(job, open(os.path.join(HERE, 'job.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
Ns = [u for u in units if u['k'] == 'N']
print(f'unidades {len(units)} (voz {len(Ns)}, música {sum(u["k"] == "B" for u in units)}) · planos {sum(len(u.get("shots", [])) for u in units)} · capítulos {len(chapters)}')
