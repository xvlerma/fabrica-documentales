# -*- coding: utf-8 -*-
"""Mario Conde · «Los siete días de Banesto» (V5.1, ~50 min). Construye job.json. Uso: python3 jobs/mario_conde/build.py [stage]
Voz: 50 unidades ElevenLabs (v51/voz_plan_v51.json; Pepe García, Jorge Hernández, Santiago, Gonzalo), orden de v51/orden_v51.json.
Imagen: archivo real con ficha (archivo/img), recreaciones IA GPT Image (ai_free, QC en ai/qc_lote.json) y tarjetas con fuente.
El recordatorio de suscripción usa la propia frase de la unidad 20 (recortada a recordatorio_larga.mp3), sin voces nuevas."""
import json, os, re, sys, subprocess
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'fabrica'))
import cortes
HERE = os.path.dirname(os.path.abspath(__file__)); JID = 'mario_conde'; ROOT = os.path.join(HERE, '..', '..')
stage = sys.argv[1] if len(sys.argv) > 1 else "render"
J = lambda f: json.load(open(os.path.join(HERE, f), encoding='utf-8'))
V = {x['n']: x for x in J('v51/voz_textos_v51.json')}
for x in J('v51/extra_v51.json'): V[x['n']] = x
for x in J('v51/gancho_v52.json'): V[x['n']] = x   # gancho nuevo (V5.2): de banquero de oro a la cárcel
ORDEN = [50, 51, 52] + [n for n in J('v51/orden_v51.json')['orden'] if n != 0]
PS = {n: [p.strip() for p in V[n]['texto'].split('\n') if p.strip()] for n in V}
QC = J('ai/qc_lote.json')['aprobadas']
ERR = []

def frases(par): return [f for f in re.split(r'(?<=[.!?…»])\s+', par) if f.strip()]
def anc(n, p, s):
    if isinstance(s, str):
        if s not in ' '.join(PS[n]): ERR.append(f'U{n}: «{s}»'); return PS[n][0][:34]
        return s
    par = PS[n][min(p, len(PS[n]) - 1)]; fr = frases(par)
    return fr[min(s, len(fr) - 1)][:34]

AIP = f'jobs/{JID}/ai_free/'
def A(k, **kw):
    assert k in QC and os.path.exists(os.path.join(HERE, 'ai_free', k + '.jpg')), f'imagen IA no aprobada: {k}'
    return dict(ai=AIP + k + '.jpg', rec='Recreación', **kw)
IMG = f'jobs/{JID}/archivo/img/'
def L(name, **kw):
    assert os.path.exists(os.path.join(HERE, 'archivo', 'img', name + '.jpg')), name
    f = json.load(open(os.path.join(HERE, 'archivo', 'img', name + '.json'), encoding='utf-8'))
    assert f.get('revisado') and f.get('uso') in ('OK', 'RETRATO'), f'ficha no revisada: {name}'
    return dict(image=IMG + name + '.jpg', **kw)
def P(name, nombre, cargo):   # retrato con rótulo (nombre y quién es)
    return L(name, lt=[nombre, cargo])
def CONDE(cargo='Presidente de Banesto · 1987-1993'):
    if os.path.exists(os.path.join(HERE, 'archivo', 'img', 'conde_moncloa_1988.jpg')):
        return P('conde_moncloa_1988', 'Mario Conde', cargo)
    return C(ficha('Mario Conde', cargo))
def C(card, **kw): return dict(card=card, **kw)
def ficha(name, role): return dict(type='ficha', name=name, role=role)
def lista(header, items): return dict(type='list', header=header, items=items, anim='rapida')
def versus(title, l, r, cl=None, cr=None, ll=(), lr=()): return dict(type='versus', title=title, left=dict(name=l, lines=list(ll), color=cl or ROJO), right=dict(name=r, lines=list(lr), color=cr or AZUL))
def counter(to, label): return dict(type='counter', to=to, label=label)
def tline(header, ev): return dict(type='timeline', header=header, events=ev, anim='rapida')
def quote(t): return dict(type='quote', text=t)
def mapa(title, bbox, pts): return dict(type='map', title=title, bbox=bbox, pulse=True, anim='rapida', points=[dict(name=n, lon=x, lat=y) for n, x, y in pts], arrows=[], links=[])
ROJO = [170, 60, 50]; AZUL = [88, 128, 176]; AMB = [214, 150, 60]; VERDE = [96, 150, 100]
FUENTE_TC = 'Tribunal de Cuentas · informe de fiscalización (BOE, 1999)'

# Cada unidad: lista de (párrafo, frase | ancla literal, plano), en orden del guion.
U = {
 50: [(0, 0, L('banesto_equitativa', kw='MADRID · 1987', kw_at=0.3, kw_dur=2.2)), (0, 'El banquero más joven', C(counter(39, 'años · presidente de Banesto'))),
      (0, 'Portadas de revista', A('periodicos_kiosko')), (0, 'El Rey presidiendo', L('paraninfo_complutense')), (0, 'Y la prensa especulando', A('rueda_prensa')),
      (0, 'Lo tenía todo', L('conde_felipe_escamez_1988')), (0, 'Y entonces, en solo una semana', A('silla_vacia'))],
 51: [(0, 0, A('telediario_salon', kw='28 DE DICIEMBRE DE 1993', kw_at=0.2, kw_dur=2.4)), (0, 'su presidente, Mario Conde', P('conde_moncloa_1988', 'Mario Conde', 'Presidente de Banesto · 1987-1993')),
      (0, 'Las acciones del banco', A('bolsa_suspendida'))],
 52: [(0, 0, A('celda_prision', kw='ALCALÁ-MECO · DICIEMBRE DE 1994', kw_at=0.3, kw_dur=2.6)), (0, 'Treinta años más tarde', A('libro_sistema')),
      (0, '¿Cayó por sus cuentas', C(versus('¿Por qué cayó?', 'Sus cuentas', 'El poder', cl=AZUL, cr=ROJO, ll=['la versión oficial'], lr=['la versión de Conde']))),
      (0, 'La versión oficial', L('banco_de_espana_cibeles')), (0, 'Con los papeles en la mano', A('extracto_antiguo'))],
 1: [(0, 0, A('opositor_biblioteca', kw='VERANO DE 1973', kw_at=0.3, kw_dur=2.4)), (0, 1, A('imprenta_boe')), (0, 3, C(ficha('Mario Conde Conde', 'Número 1 · Abogados del Estado · 24 años'))),
     (1, 0, L('tui_catedral', kw='TUI · PONTEVEDRA', kw_at=0.3, kw_dur=2.2)), (1, 1, A('tui_mino')), (1, 2, A('tren_madrid')), (1, 'Derecho en Deusto', A('deusto_estudiantes')),
     (2, 4, A('abogado_estado_1975')), (2, 1, C(lista('Lo que decidió su padre', [['Colegio', 'ciencias'], ['Carrera', 'Derecho, en Deusto'], ['Después', 'oposiciones a abogado del Estado']]))),
     (3, 1, A('opositor_biblioteca')),
     (4, 0, C(lista('La banca de entonces', [['Santander', 'Botín'], ['Banesto', 'Garnica'], ['Bilbao', 'Ybarra']]))), (4, 3, A('consejo_banco')),
     (5, 0, A('bar_playa_noche', kw='PLAYA AMÉRICA · GALICIA', kw_at=0.3, kw_dur=2.4)), (5, 3, C(ficha('Lourdes Arroyo', 'Esposa de Mario Conde · casados en 1973'))), (5, 4, A('boda_1973')),
     (6, 0, C(versus('Una proporción', '20 años', '6 años', cl=VERDE, cr=AZUL, ll=['casados'], lr=['presidente de Banesto']))), (6, 3, A('bar_playa_noche'))],
 2: [(0, 0, A('abogado_estado_1975')), (0, 2, C(ficha('Juan Abelló', 'Empresario farmacéutico · socio de Conde'))),
     (1, 0, A('laboratorio_fermentacion')), (1, 2, C(lista('El despacho', [['Enrique Lasarte', 'negociará con la Inspección'], ['Arturo Romaní', 'se sentará en el banquillo']]))),
     (3, 0, C(tline('Dos ventas', [['1', 'Laboratorios Abelló · a una multinacional'], ['2', 'Antibióticos, S. A. · planta de León']]))),
     (3, 1, A('laboratorio_fermentacion')), (3, 2, C(counter(23, '% de Antibióticos · Conde, en 1984 (según su relato)'))), (3, 4, P('botin', 'Emilio Botín', 'Accionista de Antibióticos')),
     (5, 0, C(ficha('Marzo de 1987', 'Montedison compra Antibióticos'))), (5, 2, A('consejo_banco')),
     (6, 1, C(ficha('Mariano Rubio', 'Gobernador del Banco de España · 1984-1992'))), (7, 0, C(lista('Fíjense en el orden', [['1', 'Se vende la farmacéutica'], ['2', 'Se entra en Banesto']])))],
 3: [(0, 0, A('periodicos_kiosko', kw='28 DE OCTUBRE DE 1987', kw_at=0.3, kw_dur=2.4)), (0, 2, C(ficha('José María López de Letona', 'Antiguo gobernador · presidente previsto de Banesto'))),
     (1, 0, C(versus('Noviembre de 1987', 'Banco de Bilbao', 'Banesto', cl=ROJO, cr=AZUL, ll=['lanza su ataque'], lr=['defensa: Conde']))),
     (1, 3, L('banesto_equitativa')), (1, 5, C(counter(39, 'años · presidente de Banesto'))), (2, 0, L('conde_felipe_escamez_1988', lt=['Mario Conde, Alfonso Escámez y Felipe González', 'La Moncloa · 1988'])),
     (2, 1, C(ficha('1988', 'Banesto + Banco Central: el gran grupo bancario del país'))), (2, 3, A('consejo_banco')), (3, 1, C(ficha('23 de febrero de 1989', 'Abelló se va de Banesto'))), (3, 3, A('comision_congreso'))],
 4: [(0, 0, C(quote('«Había maquillajes en el balance…»')))],
 5: [(0, 0, C(versus('La frase', 'Primera parte', 'Segunda parte', cl=ROJO, cr=AMB, ll=['apunta a Conde'], lr=['apunta al supervisor']))), (1, 0, L('banesto_torre'))],
 6: [(0, 0, L('indurain_tour_1994', lt=['Miguel Induráin · Tour de Francia 1994', 'Commons · CC BY-SA 2.0'])), (0, 1, A('ciclista_puerto')),
     (1, 0, A('sucursal_1993')), (1, 1, C(lista('Corporación industrial', [['Años buenos', 'más poder para el presidente'], ['Recesión', 'créditos impagados y acciones que caen']]))),
     (2, 0, A('calculadora_balance')), (3, 0, C(ficha('6 de junio de 1993', 'Felipe González gana sin mayoría absoluta'))), (3, 1, P('felipe_gonzalez_1983', 'Felipe González', 'Presidente del Gobierno · 1982-1996')),
     (3, 2, L('paraninfo_complutense', kw='PARANINFO · UNIVERSIDAD COMPLUTENSE', kw_at=0.3, kw_dur=2.4)), (3, 3, A('paraninfo_honoris')), (4, 2, C(quote('«Sociedad civil y poder político»'))), (6, 0, A('inspector_libros')), (6, 1, A('paraninfo_honoris'))],
 49: [(0, 'el editor Jesús Polanco', P('polanco', 'Jesús de Polanco', 'Editor · fundador del Grupo PRISA')), (0, 1, C(lista('Sus amistades, según Vozpópuli', [['Adolfo Suárez', 'expresidente'], ['Jesús Polanco', 'editor'], ['Juan Carlos I', 'Rey']]))),
      (0, 2, P('felipe_gonzalez_1996', 'Felipe González', 'Presidente del Gobierno')), (0, 'y que había quien', C(ficha('Prensa extranjera', 'Conde, cada vez más cerca del Rey'))), (0, 3, C(versus('Ojo', 'Percepción', 'Hecho', cl=AMB, cr=AZUL, ll=['lo que se decía'], lr=['lo que consta'])))],
 43: [(0, 1, C(counter(110, 'bancos en España · finales de 1977'))), (0, 2, C(counter(51, 'bancos con problemas de solvencia en seis años'))), (0, 3, A('crisis_80')),
      (0, 4, C(ficha('Fondo de Garantía de Depósitos', 'Nace de la crisis bancaria de 1977-1983'))), (0, 6, C(ficha('1983', 'El Estado expropia Rumasa'))),
      (1, 0, C(lista('Dos lecciones', [['1', 'España ya sabía salvar bancos'], ['2', 'Cada rescate: decisión técnica y política']]))),
      (2, 2, C(ficha('Mariano Rubio', 'Gobernador del Banco de España · 1984-1992'))),
      (3, 2, P('rojo_1996', 'Luis Ángel Rojo', 'Gobernador del Banco de España · desde 1992')), (3, 3, L('banco_de_espana_cibeles'))],
 7: [(0, 0, A('sucursal_1993', kw='VERANO DE 1993', kw_at=0.3, kw_dur=2.2)), (0, 3, A('folletos_emision')),
     (1, 0, A('inspector_libros', kw='MARZO DE 1992 · INSPECCIÓN', kw_at=0.3, kw_dur=2.4)), (2, 1, C(counter(100, 'millones prestados a una promotora (ejemplo)'))),
     (2, 4, C(versus('Toda la batalla', 'Cuánto se recupera', 'Y cuándo', cl=AZUL, cr=AMB))), (3, 0, A('comision_congreso')),
     (3, 1, C(versus('Dos cifras (Montoro)', '+120.000 M', '-52.000 M', cl=ROJO, cr=AZUL, ll=['dudoso cobro · Inspección, nov. 1992'], lr=['provisión en el folleto']))),
     (4, 2, CONDE()), (4, 3, L('banco_de_espana_cibeles')), (5, 1, C(counter(95000, 'millones de pesetas · dos tramos de la ampliación'))),
     (5, 2, A('oficina_morgan')), (6, 0, C(ficha('Roberto Mendoza', 'J. P. Morgan · consejero de Banesto'))), (6, 2, A('fax_nueva_york')),
     (7, 0, C(ficha('6 de septiembre de 1993', 'Carta de la Inspección (José Pérez) a Banesto'))),
     (8, 0, C(tline('Otoño de 1993', [['Octubre', 'vende Acerinox'], ['Noviembre', 'aplaza el último tramo'], ['9 de diciembre', 'sin dividendo']]))), (8, 3, C(counter(19, 'días le quedan a Mario Conde')))],
 8: [(0, 0, C(lista('Dos fuentes', [['Conde', 'Congreso · octubre de 1994'], ['El País', 'cronología · marzo de 1994']]))), (0, 2, A('periodicos_kiosko')), (1, 0, A('despacho_gobernador', kw='15 DE DICIEMBRE DE 1993', kw_at=0.3, kw_dur=2.4)), (1, 1, A('inspector_libros')), (1, 2, C(ficha('Según Conde', 'El plan de saneamiento está aceptado de hecho')))],
 9: [(0, 0, C(quote('«Lo voy a elevar a la vía política»')))],
 10: [(0, 0, A('banco_espana_noche')), (0, 1, C(ficha('Según Conde', 'Solo lo saben el gobernador, él y el director de la Inspección'))), (1, 1, CONDE()),
      (2, 0, C(versus('Martes 21 · el agujero', 'Banesto', 'Supervisor', cl=AZUL, cr=ROJO, ll=['≈ 370.000 M'], lr=['> 500.000 M']))),
      (3, 0, A('banco_espana_noche', kw='MIÉRCOLES 22', kw_at=0.2, kw_dur=1.8)), (3, 1, A('oficina_morgan')), (3, 2, C(versus('Miércoles 22', 'Según Conde', 'Según El País', cl=AZUL, cr=ROJO, ll=['Morgan cuadra con la Inspección'], lr=['Mendoza no pone más dinero']))),
      (4, 0, A('reunion_domicilio', kw='JUEVES 23', kw_at=0.2, kw_dur=1.8)), (4, 2, C(ficha('Emilio Ybarra', 'Presidente del BBV'))),
      (5, 0, A('moncloa_nochebuena', kw='VIERNES 24 · NOCHEBUENA', kw_at=0.2, kw_dur=2.2)), (5, 2, A('consejo_noche_be')), (5, 3, P('felipe_gonzalez_1996', 'Felipe González', 'Presidente del Gobierno')),
      (5, 'Pedro Solbes', P('solbes_1996', 'Pedro Solbes', 'Ministro de Economía')),
      (6, 0, A('reunion_domicilio', kw='DOMINGO 26', kw_at=0.2, kw_dur=1.8)), (6, 2, C(versus('Domingo 26', 'Santander', 'BBV', cl=ROJO, cr=AZUL, ll=['no asume Banesto'], lr=['no asume Banesto']))), (6, 4, P('saenz', 'Alfredo Sáenz', 'Vicepresidente del BBV')),
      (7, 0, A('coche_oficial_lluvia', kw='LUNES 27', kw_at=0.2, kw_dur=1.8)), (7, 2, P('aznar_1999', 'José María Aznar', 'Líder de la oposición (PP)')),
      (8, 0, C(ficha('Martes 28', '«Intervención», según Conde, se dice por primera vez'))),
      (9, 0, C(tline('Cinco días', [['Jueves', 'el BBV ofrece gestores'], ['Domingo', 'reunión en casa del gobernador'], ['Martes', 'Conde dice que se entera']])))],
 44: [(0, 0, A('libro_sistema')), (0, 2, C(ficha('1993', 'Gobierno sin mayoría absoluta'))), (0, 4, A('comision_congreso'))],
 45: [(0, 0, P('aznar_1999', 'José María Aznar', 'Presidente del PP')), (0, 'llegó a decir', C(quote('«En unos días nos cargamos a Mario Conde»')))],
 46: [(0, 1, C(versus('La tesis del pacto', 'Confirmación', 'Desmentido', cl=AZUL, cr=ROJO, ll=['ningún testigo ni documento'], lr=['tampoco']))),
      (0, 2, P('felipe_gonzalez_1983', 'Felipe González', 'Presidente del Gobierno')), (0, 3, C(ficha('Lunes 27 de diciembre', 'González y Aznar hablan del problema (El País)')))],
 11: [(0, 0, A('periodicos_kiosko', kw='30 DE DICIEMBRE DE 1993', kw_at=0.2, kw_dur=2.4))],
 12: [(1, 'un diputado le recordó', L('congreso_fachada')), (1, 'enviada al Congreso de los Estados Unidos', A('firma_documento')), (1, 'Y en el Diario de Sesiones', C(ficha('Diario de Sesiones', 'La carta de Conde, fechada el 28 de enero'))), (0, 0, A('fax_nueva_york')), (0, 2, C(versus('La carta de Morgan', 'Versión 1', 'Versión 2', cl=AZUL, cr=ROJO, ll=['completar la ampliación'], lr=['retirar el apoyo (El País)']))),
      (1, 1, A('comision_congreso')), (1, 3, C(lista('Demasiadas cartas', [['Febrero', 'al Congreso de EE. UU.'], ['28 de enero', 'según el Diario de Sesiones'], ['27 de diciembre', 'la del fax']]))),
      (2, 0, CONDE('Ante el Congreso · 1994'))],
 13: [(0, 0, C(quote('«Lo mejor para Banesto, sus accionistas y el sistema financiero»')))],
 14: [(0, 0, A('juzgado_pasillo', kw='20 DE JUNIO DE 1995', kw_at=0.3, kw_dur=2.4)), (0, 2, C(ficha('Roberto Mendoza', 'Declara cuatro horas ante el juez García-Castellón'))), (0, 3, A('firma_documento')),
      (0, 4, C(ficha('El apoyo de Morgan', 'dependía de cómo estuviera el mercado'))), (1, 2, A('bolsa_suspendida')), (2, 1, C(quote('«No volvería a escribirla»'))),
      (3, 0, L('banco_de_espana_cibeles')), (3, 1, C(lista('La pregunta', [['¿Cuánto faltaba?', ''], ['¿Cuándo se lo dijeron a Conde?', '']])))],
 15: [(0, 0, L('bolsa_madrid', kw='28 DE DICIEMBRE · 14:15', kw_at=0.3, kw_dur=2.4)), (0, 2, A('bolsa_suspendida')), (1, 0, A('despacho_gobernador'))],
 16: [(0, 0, C(quote('«Vender mis acciones o pedir yo la intervención. Me negué»')))],
 17: [(0, 0, C(versus('Palabra contra palabra', 'Conde', 'Mendoza', cl=AZUL, cr=ROJO, ll=['le sugirieron vender'], lr=['Conde preguntó cómo salir']))), (1, 0, A('imprenta_boe'))],
 18: [(0, 'Alfredo Sáenz', P('saenz', 'Alfredo Sáenz', 'Vicepresidente del BBV · nuevo presidente de Banesto')), (0, 'Ildefonso', C(lista('Administradores provisionales', [['Alfredo Sáenz', 'presidente ejecutivo'], ['Ildefonso Ayala', ''], ['Marcial Portela', ''], ['Epifanio Ridruejo', ''], ['Matías Rodríguez Inciarte', '']])))],
 19: [(0, 0, C(lista('De dónde viene cada uno', [['Sáenz', 'BBV'], ['Ayala', 'Popular'], ['Portela', 'Argentaria'], ['Ridruejo', 'Central Hispano'], ['Rodríguez Inciarte', 'Santander']]))),
      (1, 1, C(counter(3, 'de esos bancos pujarán por Banesto')))],
 47: [(0, 0, P('solbes_1996', 'Pedro Solbes', 'Ministro de Economía')), (0, 1, A('cola_depositantes')), (0, 'entre setenta y cinco mil', C(counter(100000, 'millones retirados por los clientes (entre 75.000 y 100.000)'))),
      (0, 2, L('congreso_fachada', kw='30 DE DICIEMBRE · CONGRESO', kw_at=0.3, kw_dur=2.2)), (1, 1, C(versus('La acción', '≈ 1.900', '855', cl=AZUL, cr=ROJO, ll=['pesetas · día de la intervención'], lr=['pesetas · 1 de febrero de 1994']))),
      (1, 0, A('bolsa_telefonos')), (1, 3, A('accionistas_cocina'))],
 20: [(0, 0, A('rueda_prensa')), (0, 2, A('calculadora_balance')), (1, 0, C(versus('El agujero', 'Primer día', 'Semanas después', cl=AMB, cr=ROJO, ll=['medio billón'], lr=['> 600.000 M']))),
      (1, 4, C(ficha('Tribunal de Cuentas', 'Informe de fiscalización · BOE, 1999')))],
 21: [(0, 0, C(versus('Tribunal de Cuentas', 'Inicial', 'Definitiva', cl=AMB, cr=ROJO, ll=['503.415 M'], lr=['605.123 M'])))],
 22: [(0, 0, C(lista('De dónde sale la diferencia', [['Créditos', 'más cobertura'], ['Cartera industrial', 'menos valor']]))), (0, 3, A('calculadora_balance')),
      (1, 1, A('pensiones_archivo')), (1, 2, C(versus('Pensiones', 'Conde', 'Tribunal de Cuentas', cl=AZUL, cr=ROJO, ll=['≈ 65.000 M «de repente»'], lr=['> 66.000 M ya en la 1.ª columna']))),
      (2, 1, C(counter(82000, 'millones · riesgo con el grupo Oasis (junio de 1993)'))), (3, 1, A('inspector_libros')), (4, 0, A('auditores_cuentas'))],
 23: [(0, 0, C(lista('Lo que llegó después de echarle', [['Activos dañados', 'pérdida de 285.000 M'], ['Préstamo', '315.000 M a cuatro años'], ['Primer año', 'sin intereses']]))),
      (1, 0, A('cartera_valores')), (2, 0, C(counter(180000, 'millones · aporta el Fondo de Garantía de Depósitos'))), (2, 1, C(counter(73, '% del banco pasa al Fondo'))),
      (3, 0, C(tline('El préstamo', [['Año 1', '0 %'], ['Año 2', '3 %'], ['Año 3', '5,3 %'], ['Año 4', '7 %']]))), (3, 6, C(counter(41000, 'millones · valor de la ventaja financiera (Tribunal de Cuentas)'))),
      (4, 2, A('mesa_noche')), (5, 1, C(counter(100, 'millones · solo por inscribirse en el concurso'))), (5, 2, A('sobres_ofertas', kw='25 DE ABRIL · 17:00', kw_at=0.3, kw_dur=2.2))],
 24: [(0, 0, C(lista('Las ofertas (pesetas por acción)', [['Argentaria', '566'], ['BBV', '667'], ['Santander', '762']])))],
 25: [(0, 0, C(counter(95, 'pesetas por encima del segundo'))), (0, 2, C(counter(35000, 'millones más que el BBV para el Fondo'))),
      (1, 0, A('notario_sobre')), (1, 2, A('hoja_sin_firma')), (2, 0, P('botin', 'Emilio Botín', 'Presidente del Banco Santander')), (2, 4, C(quote('«Un olvido»'))),
      (3, 1, C(quote('¿Y si la firma hubiera faltado en la oferta más baja?'))), (4, 0, L('banco_de_espana_cibeles', kw='21:33 · ROJO ANUNCIA EL GANADOR', kw_at=0.3, kw_dur=2.4)),
      (4, 1, C(ficha('29 de abril de 1994', 'El Gobierno renuncia a su derecho de compra preferente')))],
 26: [(0, 4, A('cartera_valores')), (0, 1, C(lista('Dos lotes', [['Lote 1', 'se compite'], ['Lote 2', '400 pesetas · para los antiguos accionistas']]))),
      (1, 0, C(counter(313458, 'millones de pesetas · la operación completa'))), (1, 2, C(versus('La paradoja del Fondo', 'Gana', 'Pierde', cl=VERDE, cr=ROJO, ll=['> 133.000 M vendiendo el banco'], lr=['192.500 M en la operación completa']))),
      (2, 0, C(counter(32500, 'millones que el Fondo necesita mientras tanto'))), (2, 3, L('santander_ciudad') if False else A('santander_ciudad')),
      (3, 0, C(ficha('Tribunal de Cuentas', 'Lo recuperado en los pleitos no volvía al Fondo'))), (4, 1, A('sala_juicio')), (4, 2, P('botin', 'Emilio Botín', 'Presidente del Banco Santander')),
      (5, 3, C(lista('Tres momentos', [['1', 'reuniones previas al relevo'], ['2', 'un directivo en la administración provisional'], ['3', 'su banco acaba comprando']]))),
      (6, 0, L('banesto_torre')), (6, 2, C(ficha('2013', 'Desaparece la marca Banesto')))],
 48: [(0, 1, C(lista('Rescates (agencia EFE)', [['Banesto', '≈ 1.168 M €'], ['Urquijo Unión (1985)', '≈ 232 M €'], ['Banco de Levante', '≈ 148 M €']]))),
      (0, 5, C(versus('Lo que prueba', 'No prueba', 'Sí prueba', cl=AMB, cr=AZUL, ll=['un trato distinto'], lr=['nunca se había intervenido uno así'])))],
 27: [(0, 0, A('libro_sistema', kw='SEPTIEMBRE DE 1994', kw_at=0.3, kw_dur=2.2)), (0, 3, C(lista('La tesis de «El sistema»', [['Dinero', ''], ['Medios', ''], ['Política', '']]))),
      (1, 1, CONDE()), (2, 0, A('periodicos_kiosko')), (3, 0, A('hemiciclo_1994', kw='OCTUBRE DE 1994 · CONGRESO', kw_at=0.3, kw_dur=2.4))],
 28: [(0, 0, C(quote('«Hubo irregularidades en la intervención»')))],
 29: [(2, 'Y la diputada socialista', C(ficha('Mercedes Aroz', 'Diputada socialista: la carta no comprometía dinero de Morgan'))), (3, 'Pero que los gestores', A('inspector_libros')), (0, 1, C(lista('Conclusiones de la comisión (unanimidad)', [['1', 'La intervención estaba justificada'], ['2', 'La culpa principal: la gestión']]))), (1, 0, A('consejo_banco')),
      (2, 0, A('hemiciclo_1994')), (3, 0, L('congreso'))],
 30: [(0, 0, A('juzgado_pasillo', kw='23 DE DICIEMBRE DE 1994', kw_at=0.3, kw_dur=2.4)), (0, 1, C(ficha('Juez García-Castellón', 'Envía a Mario Conde a prisión'))), (0, 2, A('celda_prision')),
      (1, 0, A('mujer_prision', kw='2 DE ENERO', kw_at=0.3, kw_dur=2.0)), (2, 2, C(counter(90, 'minutos de visita'))), (3, 0, A('mujer_prision')), (4, 0, A('amanecer_salida')), (4, 2, C(ficha('Lourdes Arroyo', 'La próxima vez, será ella quien denuncie')))],
 31: [(0, 0, A('zurich_banco', kw='JULIO DE 1990', kw_at=0.3, kw_dur=2.0)), (0, 1, C(counter(600, 'millones de pesetas pagados por Banesto'))),
      (0, 3, C(lista('Dos preguntas', [['1', '¿Qué recibió Banesto a cambio?'], ['2', '¿Dónde acabó el dinero?']]))), (1, 0, A('sala_juicio')), (2, 3, A('extracto_antiguo'))],
 32: [(0, 0, A('juzgado_pasillo', kw='22 DE DICIEMBRE DE 2000', kw_at=0.2, kw_dur=2.2))],
 33: [(0, 0, A('zurich_banco')), (0, 3, C(ficha('Lourdes Arroyo', 'Su denuncia destapó las cuentas')))],
 34: [(0, 0, L('audiencia_nacional')), (0, 1, A('urna_galicia')), (1, 0, A('sala_juicio')), (1, 3, C(counter(10, 'años y dos meses · Audiencia Nacional'))),
      (2, 0, L('tribunal_supremo', kw='TRIBUNAL SUPREMO · 2002', kw_at=0.3, kw_dur=2.2)), (2, 4, C(counter(20, 'años · condena del Supremo'))),
      (3, 1, C(versus('La doble instancia', 'Condenado', 'Absuelto y luego condenado', cl=AZUL, cr=ROJO, ll=['puede recurrir'], lr=['¿quién revisa?']))),
      (4, 0, L('onu_ginebra_sala'))],
 35: [(0, 0, L('onu_ginebra_xix', kw='COMITÉ DE DERECHOS HUMANOS · ONU', kw_at=0.3, kw_dur=2.6))],
 36: [(0, 0, A('ginebra_comite')), (0, 3, C(quote('¿Se vulneró algún derecho de Mario Conde?'))), (0, 5, A('carta_ue_onu')),
      (1, 2, C(versus('Lo que dijo la ONU', 'No dijo', 'Sí dijo', cl=ROJO, cr=AZUL, ll=['que fuera inocente'], lr=['que se revisaran las condenas'])))],
 37: [(0, 0, A('amanecer_salida', kw='NOVIEMBRE DE 2005', kw_at=0.3, kw_dur=2.2)), (0, 1, C(lista('Tercer grado', [['Cada mañana', 'sale a trabajar'], ['Cada noche', 'vuelve a dormir a prisión']]))), (1, 0, A('periodicos_kiosko')),
      (2, 0, A('iglesia_funeral', kw='13 DE OCTUBRE DE 2007', kw_at=0.3, kw_dur=2.4)), (2, 3, C(ficha('Lourdes Arroyo', '34 años casados'))), (3, 1, A('mujer_prision')),
      (4, 1, A('playa_galicia_ocaso')), (4, 2, L('parlamento_galicia'))],
 38: [(0, 0, L('parlamento_galicia', kw='GALICIA · 2012', kw_at=0.3, kw_dur=2.0)), (0, 1, C(counter(15000, 'votos aprox. · Sociedad Civil y Democracia'))), (0, 3, C(counter(0, 'escaños')))],
 39: [(0, 0, A('urna_galicia')), (0, 4, C(ficha('¿Pruebas de que el Gobierno lo apartara?', 'Para que no se presentara a nada')))],
 40: [(0, 0, A('detencion_noche', kw='11 DE ABRIL DE 2016', kw_at=0.3, kw_dur=2.4)), (0, 1, C(ficha('Operación Fénix', 'Guardia Civil · abril de 2016'))), (0, 2, C(quote('La sospecha: dinero sacado de Banesto que vuelve a España'))), (0, 3, A('celda_prision')),
      (1, 0, C(tline('El orden', [['Marzo de 1987', 'venta de Antibióticos'], ['Meses después', 'entrada en Banesto']]))), (1, 4, A('extracto_antiguo')),
      (2, 0, A('sala_juicio')), (3, 0, C(versus('La cuenta que no sale', 'Suiza', 'Banesto', cl=AMB, cr=AZUL, ll=['dinero anterior'], lr=['no salió de ahí']))),
      (4, 1, C(ficha('Indemnización', 'Rechazada por presentarla fuera de plazo')))],
 41: [(0, 0, A('libro_sistema')), (1, 0, C(lista('¿Había razones serias?', [['Sí', 'inspección larga, agujero, Congreso']]))),
      (2, 0, C(lista('¿Había que echarle así?', [['No está demostrado', ''], ['Carta de Morgan', 'hubo apoyo, no prueba que cubriera todo']]))),
      (3, 0, A('reunion_domicilio')), (4, 0, A('santander_ciudad')), (4, 3, C(lista('Tres momentos', [['1', 'reuniones previas'], ['2', 'directivo en la administración'], ['3', 'compra']]))),
      (5, 1, L('tribunal_supremo')), (5, 2, L('onu_ginebra_xix')), (5, 4, C(quote('Las tres cosas son verdad a la vez.')))],
 42: [(4, '¿qué podía haber firmado', C(quote('¿Qué podía haber firmado alguien aquella noche para que Conde siguiera siendo presidente?'))), (5, 'Esa respuesta', C(quote('Esa respuesta hay que pedírsela a quienes podían aceptar la firma.'))), (0, 0, A('silla_vacia', kw='29 DE DICIEMBRE DE 1993', kw_at=0.3, kw_dur=2.4)), (0, 1, P('saenz', 'Alfredo Sáenz', 'Presidente de Banesto')), (0, 2, A('cola_depositantes')),
      (1, 0, CONDE('Presidente de Banesto · 1987-1993')), (2, 0, A('tui_mino')), (2, 1, A('reunion_domicilio')), (3, 0, A('banco_espana_noche')),
      (4, 1, A('despacho_gobernador', kw='LUNES 27 DE DICIEMBRE', kw_at=0.3, kw_dur=2.2)), (5, 0, A('silla_vacia'))],
}

# refuerzos V5.2 (tramos que se quedaban largos)
EXTRA = {
 43: [(0, 'Rubio deja el cargo', C(ficha('Caso Ibercorp · 1992', 'Mariano Rubio deja el Banco de España'))), (1, 'Pero es un hecho', C(ficha('Un hecho', 'El supervisor de Banesto acabó bajo sospecha')))],
 8: [(0, 'La otra, una cronología', C(ficha('El País', 'Cronología · marzo de 1994'))), (0, 'Ninguna de las dos es un acta', C(quote('Ninguna de las dos es un acta.')))],
 22: [(0, 'Esta segunda es justo', C(ficha('La cartera industrial', 'Lo que Conde considera más discutible'))), (2, 'Y una crónica de enero', C(ficha('Enero de 1994', 'Crónica basada en el acta de la Inspección'))),
      (2, 'El banco no podía sacar', C(counter(250, 'millones: por debajo, sin imagen fiable del riesgo'))),
      (2, 'Es un problema para la dirección', C(versus('Un problema doble', 'Dirección', 'Supervisor', cl=AZUL, cr=ROJO, ll=['no controlaba lo que acumulaba'], lr=['trabajaba con el mismo error'])))],
 27: [(1, 'Quizá esa sea la lección', C(ficha('La lección más amarga', 'Cuánto vale la amistad del poder'))), (2, 'El siete de septiembre', C(ficha('7 de septiembre de 1994', 'El País: «decepcionante»'))), (2, '¿Campaña?', C(quote('¿Campaña?')))],
 29: [(0, 'La culpa principal era de la gestión', C(lista('La culpa, según la comisión', [['Poder', 'concentrado en el presidente'], ['Crédito', 'sin control'], ['Contabilidad', 'normas incumplidas']]))),
      (0, 'Y fijó una fecha', C(ficha('Final de 1989', 'Banesto estaba saneado, según la comisión'))), (1, 'Antes, los propios accionistas', C(counter(98, '% de los votos: los accionistas ratifican la intervención')))],
 37: [(1, 'Durante una década', C(versus('Las cifras de Conde', 'Antes', 'Ahora', cl=AZUL, cr=ROJO, ll=['miles de millones'], lr=['días de permiso'])))],
}
EXTRA2 = {
 43: [(0, 'y acaba investigado por el Congreso', C(ficha('Mariano Rubio', 'Investigado por el Congreso y los tribunales')))],
 23: [(0, 'meter capital nuevo', C(lista('La oferta imaginaria', [['Activos dañados', '285.000 M de pérdida asumida'], ['Préstamo', '315.000 M a cuatro años'], ['Año 1', 'sin intereses']]))),
      (1, '¿Se podía haber negociado', C(quote('¿Se podía haber negociado algo así con Conde al frente?')))],
 26: [(0, 'por los que paga más de cuatrocientos', C(counter(400, 'millones de intereses para el Fondo')))],
 37: [(1, 'Ahora cuentan cuántos días', C(lista('Lo que se cuenta ahora', [['Días', 'que puede salir'], ['Noches', 'dónde tiene que dormir'], ['Fines de semana', 'si puede ir a casa']])))],
 40: [(4, 'La fecha de su dinero', C(versus('Dos fechas', 'La de su dinero', 'La de su escrito', cl=AZUL, cr=ROJO, ll=['desmontó la sospecha'], lr=['le cerró la puerta'])))],
 46: [(1, 'De qué hablaron exactamente', C(quote('De qué hablaron exactamente, nadie lo ha contado.')))],
}
for n, xs in EXTRA.items(): U[n] = U[n] + xs
for n, xs in EXTRA2.items(): U[n] = U[n] + xs
EXTRA3 = {
 1: [(2, 'Después su padre decidió', A('deusto_estudiantes_d')), (2, 'Al terminar la carrera', C(quote('¿Qué había decidido él, Mario, hacer a continuación?')))],
 2: [(6, 'Es la primera vez en su relato', C(ficha('Primer choque', 'El Banco de España aparece como adversario'))), (6, 'Faltan seis años', C(counter(6, 'años para la intervención')))],
 6: [(4, 'Al día siguiente, el banquero', A('periodicos_kiosko_e')), (5, 'En una entrevista en Salvados', C(ficha('Salvados', 'Entrevista a Mario Conde')))],
 7: [(7, 'Dos años después, Mendoza', C(versus('La carta de la Inspección', 'Mendoza', 'Conde', cl=ROJO, cr=AZUL, ll=['debieron enseñársela'], lr=['la pasó al consejero delegado'])))],
 10: [(1, 'Y que es la primera vez', C(quote('«Es la primera vez que va a llevar algo así a las instancias políticas»'))) if False else (1, 'Informar al Gobierno', C(ficha('El tercer banco del país', 'en peligro: informar al Gobierno es lo normal')))],
 14: [(2, 'Pero lo que Mendoza pensaba', C(versus('Lo que cuenta', '1995', '1993', cl=AMB, cr=AZUL, ll=['lo que Mendoza pensaba'], lr=['lo que Mendoza firmó'])))],
 17: [(0, 'Palabra contra palabra', C(quote('Palabra contra palabra.')))],
 25: [(4, 'El camino está despejado', A('santander_ciudad_d'))],
 26: [(1, 'Pero pierde dinero en la operación', C(counter(208000, 'millones: lo que pierde el Fondo con la financiación'))),
      (5, 'La hipótesis tropieza', C(versus('¿Todo preparado para Botín?', 'En contra', 'A favor', cl=AZUL, cr=ROJO, ll=['pagó más que nadie'], lr=['reuniones previas, un directivo suyo, la compra'])))],
 29: [(3, 'Pero que los gestores lo hicieran mal', C(lista('La otra pregunta', [['¿Cuándo?', 'pudo verlo el supervisor'], ['¿Por qué?', 'dejó entrar a los inversores de agosto']])))],
 34: [(2, 'Ve continuidad delictiva', C(ficha('Continuidad delictiva', 'La prescripción desaparece'))), (2, 'Y además lo condena por falsedad', C(ficha('Tribunal Supremo · 2002', 'Condena también por falsedad')))],
 40: [(1, 'Eso es lo que concluye la justicia', C(ficha('24 de octubre de 2018', 'El juez Pedraz archiva la causa'))), (3, 'Conde había pasado más de dos meses', A('celda_prision_e'))],
}
for n, xs in EXTRA3.items(): U[n] = U[n] + xs
EXTRA4 = {
 6: [(5, 'La prueba de verdad llegaría', C(ficha('La prueba de verdad', 'Diciembre: qué pudo conseguir de esos amigos')))],
 40: [(1, 'En mayo de dos mil diecinueve', C(ficha('Mayo de 2019', 'La Audiencia Nacional confirma el archivo'))), (1, 'los fondos estaban en Suiza antes', A('zurich_banco_e'))],
 30: [(3, 'Aquella mañana, para poder verlo', A('mujer_prision_d'))],
 26: [(5, 'Lo que sí podemos decir es que Botín', A('reunion_domicilio_e')), (3, 'El acuerdo con Banesto no obligaba', A('auditores_cuentas_d'))],
}
for n, xs in EXTRA4.items(): U[n] = U[n] + xs

# --- densificado: ningún tramo de voz sin plano más de ~8 s; banco por bloque; un mismo recurso como máximo 2 veces, separadas ---
POOLS = {
 'origen': ['boda_1973', 'abogado_estado_1975', 'tui_mino', 'tren_madrid', 'deusto_estudiantes', 'opositor_biblioteca', 'bar_playa_noche', 'laboratorio_fermentacion', 'consejo_banco'],
 'banesto': ['consejo_banco', 'crisis_80', 'inspector_libros', 'paraninfo_honoris', 'ciclista_puerto', 'sucursal_1993', 'periodicos_kiosko', 'calculadora_balance'],
 'dias': ['telediario_salon', 'consejo_noche_be', 'coche_oficial_lluvia', 'accionistas_cocina', 'bolsa_telefonos', 'imprenta_boe', 'sucursal_1993', 'folletos_emision', 'banco_espana_noche', 'despacho_gobernador', 'reunion_domicilio', 'oficina_morgan', 'fax_nueva_york', 'bolsa_suspendida',
          'cola_depositantes', 'periodicos_kiosko', 'rueda_prensa', 'silla_vacia', 'moncloa_nochebuena', 'mesa_noche'],
 'agujero': ['auditores_cuentas', 'cartera_valores', 'accionistas_cocina', 'calculadora_balance', 'pensiones_archivo', 'sobres_ofertas', 'notario_sobre', 'hoja_sin_firma', 'santander_ciudad', 'extracto_antiguo', 'inspector_libros', 'plaza_cibeles_dia'],
 'despues': ['hemiciclo_1994', 'celda_prision', 'playa_galicia_ocaso', 'telediario_salon', 'libro_sistema', 'comision_congreso', 'juzgado_pasillo', 'mujer_prision', 'zurich_banco', 'extracto_antiguo', 'sala_juicio', 'ginebra_comite', 'carta_ue_onu',
             'amanecer_salida', 'iglesia_funeral', 'urna_galicia', 'detencion_noche', 'silla_vacia', 'plaza_cibeles_dia'],
}
GRUPO = {}
for i, n in enumerate(ORDEN):
    GRUPO[n] = 'dias' if n in (50, 51, 52) else 'origen' if n in (1, 2) else 'banesto' if n in (3, 4, 5, 6, 49, 43) else 'dias' if ORDEN.index(n) <= ORDEN.index(47) else 'agujero' if ORDEN.index(n) <= ORDEN.index(48) else 'despues'
CPS = 15.7   # caracteres por segundo de locución (medido: 39.691 c en 2.521 s)
MAXC = int(5.0 * CPS)

def _pos(n, p, s):
    if isinstance(s, str):
        for i, par in enumerate(PS[n]):
            if s in par: return (i, par.index(s))
        return (p, 0)
    par = PS[n][min(p, len(PS[n]) - 1)]; off = 0
    for _ in range(s):
        m = re.search(r'[.!?…»]\s+', par[off:])
        if not m: break
        off += m.end()
    return (min(p, len(PS[n]) - 1), off)
def _gpos(n, k):   # posición global (caracteres) dentro de la unidad
    p, o = k; return sum(len(x) + 1 for x in PS[n][:p]) + o
_key = lambda sh: sh.get('ai') or sh.get('image') or ('q:' + sh['card'].get('text', '') if sh.get('card', {}).get('type') == 'quote' else None)
_uso = {AIP + k + '.jpg': 1 for k in ('tui_mino', 'coche_oficial_lluvia', 'celda_prision', 'playa_galicia_ocaso')}; _uso.update({IMG + k + '.jpg': 1 for k in ('banesto_equitativa', 'bolsa_madrid_2', 'congreso', 'banesto_torre')}); _ult = {}; T0 = 0; _rec = []   # _rec: últimas claves de imagen en pantalla (todas las unidades)
def _puntos(n):
    """Puntos de corte posibles: inicio de cada frase y, en frases largas, tras comas, dos puntos o punto y coma."""
    pts = []
    for pi, par in enumerate(PS[n]):
        off = 0
        for f in frases(par):
            i = par.find(f, off); pts.append(((pi, i), par[i:i + min(34, len(f))])); off = i + len(f)
            if len(f) > 55:
                for m in re.finditer(r'[,;:]\s+(?=\S)', f):
                    j = i + m.end()
                    if j - i > 25 and i + len(f) - j > 18: pts.append(((pi, j), par[j:min(j + 34, i + len(f))]))
    return sorted(pts)
def _pool(n, tg, f, vistos):
    """Relleno coherente: una imagen ya vista EN ESTE MISMO PÁRRAFO (al menos 3 planos atrás); si no, la cita de la frase
    (si cabe leerla); si tampoco, el plano anterior se alarga."""
    ok = lambda key: key not in _rec[-3:] and _uso.get(key, 0) < 3
    for key, sh in vistos:
        if ok(key): return sh
    for key, sh in vistos:   # plano detalle de una imagen de la misma escena
        base = (sh.get('ai') or '')[:-4]
        if base.endswith(('_d', '_e')): base = base[:-2]
        for suf in ('_d', '_e'):
            kd = base + suf + '.jpg'
            if base and os.path.exists(os.path.join(ROOT, kd)) and ok(kd) and kd != sh.get('ai'): return dict(sh, ai=kd)
    t = (f or '').strip()
    if not t or len(t) > 90 or not re.search(r'[.!?…»]$', t): return None   # nunca una frase a medias
    return C(quote(t))
for n in ORDEN:
    xs = sorted([(_pos(n, p, s), (p, s, sh)) for p, s, sh in U.get(n, [])], key=lambda t: t[0])
    ocup = [_gpos(n, k) for k, _ in xs]
    nuevos = []
    for k, txt in _puntos(n):
        g = _gpos(n, k)
        prev = max([o for o in ocup if o <= g], default=None)
        nxt = min([o for o in ocup if o > g], default=None)
        if prev is not None and g - prev < MAXC: continue
        if prev is None and g < MAXC: continue
        if nxt is not None and nxt - g < 30: continue
        frase = next((f for f in frases(PS[n][k[0]]) if PS[n][k[0]].find(f) <= k[1] < PS[n][k[0]].find(f) + len(f)), txt)
        nuevos.append((k, (k[0], txt, dict(ai='__POOL__', _f=PS[n][k[0]][k[1]:k[1] + 90].split('.')[0] if k[1] != PS[n][k[0]].find(frase) else frase)))); ocup.append(g)
    out = []; _prevu = [x[1:] for x in _vis_unidad] if '_vis_unidad' in dir() else []; _vis_unidad = []
    _todo = sorted(xs + nuevos, key=lambda t: t[0]); _gs = [_gpos(n, k) for k, _ in _todo] + [sum(len(x) + 1 for x in PS[n]) + 20]
    for _i, (k, (p, s, sh)) in enumerate(_todo):
        tg = T0 + _gpos(n, k) / CPS; hueco = (_gs[_i + 1] - _gs[_i]) / CPS
        kk = _key(sh)
        img = kk and not kk.startswith('q:')
        if sh.get('ai') == '__POOL__' or (img and (kk in _rec[-3:] or _uso.get(kk, 0) >= 3)):
            frase_entera = k[1] == 0 or bool(re.search(r'[.!?…»]\s*$', PS[n][k[0]][:k[1]]))
            manual = sh.get('ai') != '__POOL__'; orig = sh
            vis = [x[1:] for x in _vis_unidad if x[0] == k[0]]   # solo la misma escena (mismo párrafo)
            sh = _pool(n, tg, sh.get('_f') if frase_entera else '', vis)
            if sh is None:
                if manual and kk not in _rec[-1:] and _uso.get(kk, 0) < 3: sh = orig
                elif manual and orig.get('lt'): sh = C(ficha(orig['lt'][0], orig['lt'][1]))
                elif manual and orig.get('kw'): sh = C(ficha(orig['kw'].capitalize(), ''))
                else: continue
            kk = _key(sh); img = kk and not kk.startswith('q:')
            if not img and sh['card'].get('type') == 'quote':
                pal = len(sh['card']['text'].split())
                if hueco < max(4.0, 0.42 * pal + 1.8) or (out and _key(out[-1][2]) or '').startswith('q:'): continue
        if img:
            _uso[kk] = _uso.get(kk, 0) + 1; _ult[kk] = tg; _rec.append(kk)
            if not any(kk == x[1] for x in _vis_unidad): _vis_unidad.append((k[0], kk, {k2: v for k2, v in sh.items() if k2 not in ('kw', 'kw_at', 'kw_dur', 'lt')}))
        out.append((p, s, sh))
    U[n] = out
    T0 += sum(len(x) + 1 for x in PS[n]) / CPS + 1.0


TIT = {}; _last = None
for n in ORDEN:
    c = V[n].get('cap') or ''
    if n == 49: c = '4b · EL VIGILANTE'
    if n == 50: c = 'PRÓLOGO · De banquero de oro a la cárcel'
    if c and c != _last:
        t = c.split('·', 1)[-1].strip() if '·' in c else c
        t = t[0] + t[1:].lower()
        for a, b in (('tour', 'Tour'), ('nueva york', 'Nueva York'), ('botín', 'Botín'), ('lourdes', 'Lourdes'), ('zúrich', 'Zúrich')): t = t.replace(a, b)
        TIT[n] = t; _last = c
RESP = {1: dict(secs=2.8, shots=[A('tui_mino')]), 6: dict(secs=3.0, shots=[L('banesto_equitativa')]), 8: dict(secs=3.0, shots=[A('coche_oficial_lluvia')]),
        15: dict(secs=3.2, shots=[L('bolsa_madrid_2')]), 20: dict(secs=2.8, shots=[L('banesto_torre')]), 27: dict(secs=3.0, shots=[L('congreso')]),
        34: dict(secs=3.0, shots=[A('celda_prision')]), 42: dict(secs=3.4, shots=[A('playa_galicia_ocaso')])}
MUS = {50: ('tension', 0.0), 1: ('capitulo', 0.0), 6: ('clima', 0.0), 43: (None, None), 7: ('tension', 30.0), 8: ('tema', 0.0), 11: (None, None),
       15: ('tension', 0.0), 20: ('capitulo', 20.0), 23: (None, None), 27: ('clima', 10.0), 30: ('tema', 60.0), 34: ('tension', 40.0), 37: ('capitulo', 40.0), 41: ('tema', 100.0)}
GAP = {}

# recordatorio de suscripción: la frase ya locutada en v20 (párrafo 0) se usa como audio del recordatorio y sale de la unidad 20
REC_TXT = PS[20][0]
rec_mp3 = os.path.join(HERE, 'voces', 'recordatorio_larga.mp3')
tr20, gr20 = cortes.cortes(os.path.join(HERE, 'voces', 'v20.mp3'), PS[20])
if not os.path.exists(rec_mp3):
    a, d = tr20[0]; assert gr20[0] == [0], gr20
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(max(0, a - 0.05)), '-t', str(d + 0.25), '-i', os.path.join(HERE, 'voces', 'v20.mp3'), '-c:a', 'libmp3lame', '-b:a', '128k', rec_mp3], check=True)

def limpia(d): return {k: v for k, v in d.items() if v is not None and not k.startswith('_')}
units, chapters = [], []
T_REC = None; t_acc = 0.0
PAUSA_FRASE, PAUSA_PARRAFO, PAUSA_UNIDAD = 0.55, 1.35, 2.0   # Joaquín 17-12: «modo metralleta»: el documental respira
for n in ORDEN:
    ps = PS[n]; url = f'jobs/{JID}/voces/v{n:02d}.mp3'
    piezas = [(pi, f) for pi, par in enumerate(ps) for f in frases(par)]
    tramos, grupos = cortes.cortes(os.path.join(ROOT, url), [f for _, f in piezas])
    assert sum(len(g) for g in grupos) == len(piezas)
    if n == 20:   # fuera el párrafo del recordatorio (ya locutado; va en recordatorio_larga.mp3)
        quitar = [i for i, g in enumerate(grupos) if all(piezas[x][0] == 0 for x in g)]
        assert quitar and not any(any(piezas[x][0] == 0 for x in g) for i, g in enumerate(grupos) if i not in quitar), 'el recordatorio no se separa limpio'
        grupos = [g for i, g in enumerate(grupos) if i not in quitar]; tramos = [t for i, t in enumerate(tramos) if i not in quitar]
    def texto(g):
        out = ''
        for x in g:
            pi, f = piezas[x]
            out += ('' if not out else ('\n\n' if piezas[x - 1][0] != pi else ' ')) + f
        return out
    texts = [texto(g) for g in grupos]
    asign = [[] for _ in grupos]; gi = 0
    for p, s_, shot in U[n]:
        if n == 20 and p == 0: continue
        at = anc(n, p, s_)
        sh = dict(shot)
        if 'card' in sh: sh = dict(card=sh['card'])
        sh['at'] = at
        while gi < len(grupos) and at not in texts[gi]: gi += 1
        assert gi < len(grupos), f'ancla «{at}» no está en la unidad {n} o está fuera de orden'
        asign[gi].append(limpia(sh))
    k = 0
    while k < len(grupos):   # un tramo sin plano se une al anterior (o al siguiente)
        if not asign[k] and len(grupos) > 1:
            j = k - 1 if k > 0 else k + 1; lo, hi = min(j, k), max(j, k)
            grupos[lo:hi + 1] = [grupos[lo] + grupos[hi]]; asign[lo:hi + 1] = [asign[lo] + asign[hi]]
            tramos[lo:hi + 1] = [[tramos[lo][0], round(tramos[hi][0] + tramos[hi][1] - tramos[lo][0], 3)]]
            texts[lo:hi + 1] = [texto(grupos[lo])]; k = 0; continue
        k += 1
    if n == ORDEN[0]:  # 17-12: Joaquín pide una pantalla con el título entre la intro del canal y el contenido
        tr, off = MUS[n]; units.append(dict(k='B', track=tr, offset=off))
        units.append(dict(k='M', secs=4.5, shots=[C(dict(type='title', title='Mario Conde', sub='De banquero de oro a la cárcel'))])); t_acc += 4.5
    if n in RESP: units.append(dict(k='M', **RESP[n])); t_acc += RESP[n]['secs']
    if n in MUS and n != ORDEN[0]: tr, off = MUS[n]; units.append(dict(k='B', **({'track': tr} if tr else {}), **({'offset': off} if off is not None else {})))
    if n in TIT: chapters.append(dict(unit=len(units), title=TIT[n]))
    if n == 20: T_REC = t_acc
    for gi_, (g, (ta, td), txt, sh) in enumerate(zip(grupos, tramos, texts, asign)):
        ult = g[-1]; fin_par = ult == len(piezas) - 1 or piezas[ult + 1][0] != piezas[ult][0]
        gap = PAUSA_UNIDAD if gi_ == len(grupos) - 1 else PAUSA_PARRAFO if fin_par else PAUSA_FRASE
        u = dict(k='N', n=n, text='[serious] ' + txt, url=url, shots=sh, gap=GAP.get(n, gap))
        if len(grupos) > 1 or n == 20: u['clip'] = [ta, td]
        units.append(u); t_acc += td + u['gap']

assert not ERR, ERR
cs = json.load(open(os.path.join(HERE, '..', 'calvosotelo', 'job.json'), encoding='utf-8'))
# Música nueva y no usada en ningún episodio anterior (Joaquín 17-12, fase de apelación): Mixkit, licencia gratuita, sin crédito
MK = lambda i, t, a: dict(mixkit=f'https://assets.mixkit.co/music/{i}/{i}.mp3', title=t, artist=a)
AUDIO = json.loads(json.dumps(cs['audio'])); AUDIO['duck']['trim']['capitulo'] = -3.0  # 17-12: Joaquín, la de capítulos tapaba la voz
MUSICA = dict(tema=MK(538, 'Nield Grohm Hanging 1', 'Eugenio Mininni'), tension=MK(404, 'Greed', 'Arulo'), capitulo=MK(592, 'Miss You', 'Eugenio Mininni'), clima=MK(73, 'Torn Threads', 'Ahjay Stelino'))
job = dict(id=JID,
           recordatorio_suscripcion=dict(activar=True, max_plano=20.0, primera=False, mitad=True, version_mitad='larga', cierre=False, tiempos=dict(mitad=round(T_REC + 6, 1)),
                                         clip_larga='assets/recordatorio/larga.mov', audio_larga=f'jobs/{JID}/voces/recordatorio_larga.mp3', texto_larga=REC_TXT, permitir_marcador=False),
           title='Mario Conde: de banquero de oro a la cárcel (documental completo)', channel='DocuVox', stage=stage, perfil='editorial',
           align=True, align_model='small', no_pad=True, reuse={'max': 3, 'gap': 420}, auto_sfx={}, sfx_max=0,
           max_shot=9.5, partir_largos=False, min_shot=1.6, anchor_lead=0.1,
           theme={'base': 'guerra_moderna', 'grade': 'neutro', 'dim': [158, 158, 150]},
           music=MUSICA, audio=AUDIO, tempo=1.0, parts=4, codec='hevc', max_kbps=750, audio_kbps='112k',
           intro=['assets/intro/docuvox.mp4'], seed=1993, seguro=True, chapters=chapters, units=units)
# rotulos_evidencia.json se mantiene a mano (identidad contrastada con ficha e imagen); build.py no lo escribe
if os.environ.get('RERENDER'): job['permitir_rerender'] = os.environ['RERENDER']
json.dump(job, open(os.path.join(HERE, 'job.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
Ns = [u for u in units if u['k'] == 'N']
print(f'unidades {len(units)} (voz {len(Ns)}, música {sum(u["k"] == "B" for u in units)}) · planos {sum(len(u.get("shots", [])) for u in units)} · capítulos {len(chapters)} · recordatorio ≈ {T_REC:.0f} s · voz ≈ {t_acc/60:.1f} min')
