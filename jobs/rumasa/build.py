# -*- coding: utf-8 -*-
"""Rumasa · «La noche en que el Estado se quedó con el imperio de Ruiz-Mateos». Construye job.json. Uso: python3 jobs/rumasa/build.py [stage]
Voz: 49 unidades ElevenLabs (voz_plan.json; Pepe García y Oliver), partidas por párrafo con fabrica/cortes.py (sin regenerar).
Imagen: archivo real con ficha (archivo/img), vídeo real de TVE (Telediario 23-2-1984, CC BY 4.0, Internet Archive), caricaturas IA aprobadas y tarjetas."""
import json, os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'fabrica'))
import cortes
HERE = os.path.dirname(os.path.abspath(__file__)); JID = 'rumasa'
stage = sys.argv[1] if len(sys.argv) > 1 else 'cast'
J = lambda f: json.load(open(os.path.join(HERE, f), encoding='utf-8'))
AI = J('recursos.json')['ai']; AUD = J('auditoria_visual.json')
VT = J('voz_textos.json')
PS = [[p.strip() for p in x['t'].split('\n') if p.strip()] for x in VT]       # párrafos por unidad de voz
assert len(PS) == 49

ERR = []
def anc(n, p, s):
    """Texto de arranque de la frase s del párrafo p de la unidad n (ancla del plano)."""
    if isinstance(s, str):
        if s not in ' '.join(PS[n]): ERR.append(f'U{n}: «{s}»'); return PS[n][0][:34]
        return s
    par = PS[n][min(p, len(PS[n]) - 1)]
    fr = [f for f in re.split(r'(?<=[.!?…»])\s+', par) if f.strip()]
    return fr[min(s, len(fr) - 1)][:34]

def A(k, **kw):
    assert k in AI and AUD.get(k, {}).get('estado') in ('aprobada', 'revisable'), f'imagen IA no aprobada: {k}'
    return dict(ai=AI[k], **kw)
IMG = f'jobs/{JID}/archivo/img/'
def L(name, **kw):
    kw.pop('lt', None); kw.pop('lt_at', None)
    assert os.path.exists(os.path.join(HERE, 'archivo', 'img', name + '.jpg')), name
    f = json.load(open(os.path.join(HERE, 'archivo', 'img', name + '.json')))
    assert f.get('revisado') and f.get('uso') in ('OK', 'RETRATO'), f'ficha no revisada: {name}'
    return dict(image=IMG + name + '.jpg', **kw)
TVE = dict(fuente='archive', revisado=True, license='CC BY 4.0', page='https://archive.org/details/telediario-1-2321984-tve-1-rtve.es',
           credit='RTVE · Telediario 1, TVE 1, 23 de febrero de 1984 (Internet Archive, CC BY 4.0)')
def V(name, **kw):
    f = f'jobs/{JID}/archivo/ia/clips/{name}.mp4'; assert os.path.exists(os.path.join(HERE, '..', '..', f)), name
    return dict(url=f, title='Telediario 1 · TVE 1 · 23-2-1984', **TVE, **kw)
def C(card, **kw): return dict(card=card, **kw)
def ficha(name, role): return dict(type='ficha', name=name, role=role)
def lista(header, items): return dict(type='list', header=header, items=items)
def versus(title, l, r, cl=None, cr=None, ll=(), lr=()): return dict(type='versus', title=title, left=dict(name=l, lines=list(ll), color=cl or ROJO), right=dict(name=r, lines=list(lr), color=cr or AZUL))
def counter(to, label): return dict(type='counter', to=to, label=label)
def tline(header, ev): return dict(type='timeline', header=header, events=ev, anim='rapida')
def mapa(title, bbox, pts): return dict(type='map', title=title, bbox=bbox, pulse=True, anim='rapida', points=[dict(name=n, lon=x, lat=y) for n, x, y in pts], arrows=[], links=[])
ROJO = [170, 60, 50]; AZUL = [88, 128, 176]; AMB_C = [214, 150, 60]
EUR = [-12.0, 34.0, 12.0, 53.0]
JER, MAD, LON, FRA = ('Jerez', -6.14, 36.69), ('Madrid', -3.70, 40.42), ('Londres', -0.13, 51.51), ('Fráncfort', 8.68, 50.11)
card = lambda c: ('card', c)

# Cada unidad: lista de (párrafo, frase | ancla literal, plano). Los planos van en orden del guion.
U = {
 0: [(0, 0, A('consejo_noche', kw='MADRID · 23 DE FEBRERO DE 1983', kw_at=0.4, kw_dur=3.0)),
     (0, 1, C(ficha('Real Decreto-ley 2/1983', '23 de febrero de 1983 · expropiación de las empresas del grupo Rumasa'))),
     (1, 0, C(lista('Lo que se quedó el Estado', [['Bancos', 'una veintena'], ['Grandes almacenes', 'Galerías Preciados'], ['Bodegas y hoteles', 'Garvey, Hotasa…'], ['Constructora y lujo', 'Hispano Alemana, Loewe']]))),
     (1, 1, L('galerias_callao_1974')),
     (2, 0, C(ficha('José María Ruiz-Mateos', 'Presidente de Rumasa · Jerez, 1931'))),
     (2, 1, A('telefono_medianoche'))],
 1: [(0, 'Spoiler', A('tv_salon')), (0, 'intentará pegar', A('punetazo')), (0, 'se fugará a Londres', L('londres_1983', lt=['City de Londres · 1983', 'Geograph · Ben Brooksbank · CC BY-SA 2.0'], lt_at=0.4)),
     (0, 'fundará su propio partido', A('urnas_1989'))],
 2: [(0, 0, A('balanza')), (0, 1, C(versus('La pregunta', '¿Un rescate?', '¿Un despojo?', cl=AZUL, cr=ROJO, ll=['miles de trabajadores y ahorradores'], lr=['un imperio privado a golpe de decreto']))),
     (1, 0, C(ficha('Las dos versiones tienen pruebas', 'Y las dos tienen un problema'))), (1, 1, A('jerez_bodega'))],
 3: [(0, 0, A('jerez_bodega')), (1, 0, L('jerez_1981', lt=['Jerez de la Frontera · 1981', 'Foto: LBM1948 · CC BY-SA 4.0'], lt_at=0.4)),
     (2, 0, L('bodega_zoilo_2021')),
     (3, 0, C(tline('Rumasa', [['1931', 'Nace Ruiz-Mateos'], ['1961', 'Funda Rumasa'], ['1964', 'Compra su primer banco']])))],
 4: [(0, 0, C(counter(300000, 'pesetas de capital · fundación de Rumasa, 1961'))), (0, 2, A('globo_contable'))],
 5: [(0, 0, C(ficha('Años sesenta', 'Despegue económico de España · tecnócratas en el Gobierno'))), (1, 0, C(ficha('Supernumerario del Opus', 'Desde 1963 · puente entre empresarios y políticos'))),
     (2, 0, A('inspector_lupa')),
     (3, 0, V('td84_banco_de_jerez')),
     (4, 0, C(lista('El círculo del modelo', [['Bodegas', 'financiadas por los bancos del grupo'], ['Hoteles', 'financiados por los bancos del grupo'], ['Almacenes', 'financiados por los bancos del grupo']])))],
 6: [(0, 0, A('abeja_ruinas')), (0, 'un magistrado', A('colmena_monte'))],
 7: [(0, 0, A('colmena_monte')), (1, 0, L('banco_de_espana_cibeles')),
     (2, 1, C(lista('El imperio', [['Galerías Preciados', 'grandes almacenes'], ['Loewe', 'lujo'], ['Bodegas', 'Paternina, Garvey, Dry Sack, Segura Viudas'], ['Hotasa', 'hoteles'], ['Banco Atlántico', 'banca']]))),
     (3, 0, C(counter(350000, 'millones de pesetas · facturación del grupo en 1982, según sus propias cifras'))),
     (4, 0, A('obreros_abejas')), (4, 1, C(counter(60000, 'personas empleadas · otras fuentes hablan de 65.000')))],
 8: [(0, 0, C(versus('¿Cuántas empresas?', 'Unas 200-400', 'Hasta unas 700', cl=AMB_C, cr=AZUL, ll=['según cómo se cuenten'], lr=['sociedades inscritas'])))],
 9: [(0, 0, L('banco_de_espana_cibeles')), (1, 0, C(lista('Lo que inquietaba al Banco de España', [['1', 'Los bancos del grupo prestaban a empresas del propio grupo'], ['2', 'Las cuentas no cuadraban'], ['3', 'Se negaban a las auditorías externas']]))),
     (2, 0, C(ficha('Finales de enero de 1983', 'Rumasa rescinde el contrato con su auditora, Arthur Andersen'))),
     (3, 0, C(ficha('Miguel Boyer', 'Ministro de Economía y Hacienda · PSOE, mayoría absoluta')))],
 10: [(0, 0, A('espana_enferma')), (0, 1, L('boyer_1983', lt=['Miguel Boyer · 1983', 'Pool Moncloa · Gobierno de España'], lt_at=0.4)),
      (1, 0, A('rueda_prensa')), (2, 0, A('inspector_lupa')),
      (3, 0, C(ficha('Boyer y Ruiz-Mateos', 'Una sola reunión cara a cara · no llegan a un acuerdo'))),
      (5, 0, C(lista('Los tres datos del Gobierno', [['Riesgos', 'concentrados en sus propias empresas'], ['Cuentas', 'falseadas ante el Banco de España'], ['Auditorías', 'negativa a hacerlas a tiempo']]))),
      ],
 11: [(0, 0, C(counter(20689, 'millones de pesetas · según la versión del Gobierno'))), (0, 1, A('contribuyente'))],
 12: [(0, 0, C(versus('Dos versiones', 'El Gobierno', 'Ruiz-Mateos', cl=AZUL, cr=AMB_C, ll=['cuentas falseadas', 'riesgo para los depositantes'], lr=['no había quiebra', 'persecución política'])))],
 13: [(0, 0, A('globo_contable')), (1, 0, C(versus('El truco contable', 'Lo que pagaba', 'Lo que anotaba', cl=AZUL, cr=ROJO, ll=['10.000'], lr=['15.000'])))],
 14: [(0, 0, A('globo_contable'))],
 15: [(0, 0, L('banco_de_espana_cibeles')), (0, 1, C(ficha('Mariano Rubio', 'Subgobernador del Banco de España · años de presión'))),
      (1, 0, C(lista('Fondo de Garantía de Depósitos', [['Exigió', 'auditorías externas a los bancos del grupo'], ['Resultado', 'plazos incumplidos en casi todos']]))),
      (2, 0, A('inspector_lupa')),
      (3, 0, C(counter(51000, 'millones de pesetas de capital y reservas · frente a unos 800.000 millones de activo')))],
 16: [(0, 0, A('ahorradores'))],
 17: [(0, 0, A('consejo_noche')), (1, 0, C(ficha('Decreto-ley', '«Extraordinaria y urgente necesidad» · artículo 86 de la Constitución'))),
      (2, 0, A('telefono_medianoche'))],
 18: [(0, 0, A('telefono_medianoche'))],
 19: [(0, 0, L('rueda_prensa_boyer_sotillos_1983', lt=['Rueda de prensa del Gobierno · 24 de febrero de 1983', 'Pool Moncloa · Gobierno de España'], lt_at=0.4)),
      (1, 0, C(ficha('Roca Radiadores', 'Una empresa sin relación con Rumasa, incluida en el decreto'))), (1, 1, L('sede_boe'))],
 20: [(0, 0, A('rueda_prensa'))],
 21: [(0, 0, L('sede_boe')), (1, 0, C(versus('Dos versiones', 'El Gobierno dice', 'Los críticos dicen', cl=AZUL, cr=ROJO, ll=['no había otra salida', 'los bancos quebraban'], lr=['expropiación sin pagar', 'precio: cero pesetas por acción']))),
      (2, 0, A('subasta')), (3, 0, A('balanza')),
      (4, 0, L('congreso_fachada')), (4, 'otros cincuenta y cuatro', C(counter(55, 'diputados firmaron el recurso de inconstitucionalidad · encabezados por Ruiz Gallardón'))),
      (5, 0, V('td84_tarta_aniversario')), (5, 'Constitucional', L('tribunal_constitucional')),
      (5, 1, C(ficha('Sentencia 111/1983', '2 de diciembre de 1983 · el Constitucional desestima el recurso'))),
      (7, 0, A('juicio_hijos'))],
 22: [(0, 0, A('balanza'))],
 23: [(0, 0, A('rueda_prensa')), (1, 0, L('congreso_fachada')), (2, 0, C(ficha('«La patata caliente»', 'Así resumió una crónica de la época el debate del Congreso'))),
      (3, 0, V('td84_torres_banco')), (3, 'una lista', C(counter(88, 'empresas participadas por Rumasa, hasta entonces desconocidas'))),
      (4, 0, L('rueda_prensa_boyer_sotillos_1983', lt=['Rueda de prensa del Gobierno · 24 de febrero de 1983', 'Pool Moncloa · Gobierno de España'], lt_at=0.4)),
      (5, 0, A('balanza'))],
 24: [(0, 0, L('londres_1983')), (0, 1, C(ficha('Marzo de 1983', 'Ruiz-Mateos se marcha a Londres'))), (1, 0, A('espana_enferma')),
      (2, 0, A('rueda_prensa')), (3, 0, L('frankfurt_1983', lt=['Fráncfort del Meno · 1983', 'Foto: Robert Hösle · CC BY-SA 4.0'], lt_at=0.4)), (3, 'lo detienen', A('celda_frankfurt'))],
 25: [(0, 0, C(mapa('Jerez · Londres · Fráncfort · Madrid', EUR, [JER, LON, FRA, MAD])))],
 26: [(0, 0, C(ficha('1986', 'El Opus Dei lo expulsa de la Obra tras un ultimátum'))), (1, 0, A('juicio_hijos'))],
 27: [(0, 0, A('tv_salon')), (1, 0, A('punetazo')), (1, 'Otro, con traje', A('celda_frankfurt'))],
 28: [(0, 0, A('abeja_ruinas'))],
 29: [(0, 0, C(counter(1500, 'procesos judiciales · cifra estimada, según The Independent'))), (0, 1, A('montana_expedientes')),
      (1, 0, A('juicio_hijos')), (2, 0, A('punetazo')), (3, 0, A('tv_salon'))],
 30: [(0, 0, A('globo_contable'))],
 31: [(0, 0, A('urnas_1989')), (1, 0, L('papeleta_europeas_1989', lt=['Papeleta · Elecciones europeas de 1989', 'Junta Electoral Central · dominio público'], lt_at=0.4)),
      (2, 0, C(counter(609128, 'votos · Agrupación Ruiz-Mateos, junio de 1989'))), (3, 0, L('parlamento_europeo')),
      (4, 0, A('eurocamara'))],
 32: [(0, 0, A('eurocamara'))],
 33: [(0, 0, C(ficha('Agrupación Ruiz-Mateos', 'Fundada en 1989 · disuelta en 1995')))],
 34: [(0, 0, A('contribuyente')), (1, 0, V('td84_delmoral_inicio')), (2, 0, A('subasta')),
      (2, 'El Estado vendió', L('galerias_callao_1974')),
      (3, 0, V('td84_delmoral_pasivo')), (3, 'Según un trabajo', C(counter(677000, 'millones de pesetas · coste del saneamiento y la reprivatización, según la Universidad de Zaragoza'))),
      (4, 0, C(counter(3600, 'millones de euros · desde la nacionalización hasta la liquidación en 2015, según Economist & Jurist'))),
      (5, 0, L('sede_boe')), (5, 'cifraba', C(counter(650000, 'millones de pesetas · coste estimado a finales de 1987, según el Tribunal de Cuentas')))],
 35: [(0, 0, A('contribuyente'))],
 36: [(0, 0, V('td84_gente_calle'))],
 37: [(0, 0, L('audiencia_nacional')), (0, 1, C(ficha('1997', 'Ruiz-Mateos, absuelto'))), (1, 0, A('montana_expedientes')),
      (2, 0, C(ficha('Nueva Rumasa', 'Desde comienzos de los noventa'))), (3, 0, C(lista('Las marcas', [['Clesa', 'lácteos'], ['Trapa', 'chocolates'], ['Dhul', 'bebidas'], ['Hotasa', 'hoteles'], ['Garvey', 'bodegas'], ['Rayo Vallecano', 'fútbol']])))],
 38: [(0, 0, A('rayo_barrio')), (1, 0, L('estadio_teresa_rivero_2011')), (2, 0, C(ficha('Teresa Rivero', '12 de enero de 1994 · primera mujer que preside un club de Primera División'))),
      (3, 0, C(counter(13, 'hijos · y cincuenta y siete nietos')))],
 39: [(0, 0, A('rayo_barrio'))],
 40: [(0, 0, L('campo_vallecas_teresa_rivero'))],
 41: [(0, 0, A('ahorradores')), (0, 1, C(counter(8, '% anual de interés garantizado · pagarés de Nueva Rumasa desde 2008'))),
      (1, 0, C(ficha('17 de febrero de 2011', 'Diez empresas de Nueva Rumasa, al preconcurso de acreedores'))),
      (2, 0, A('obreros_abejas')), (3, 0, L('campo_vallecas_teresa_rivero')),
      (4, 0, A('juicio_hijos'))],
 42: [(0, 0, A('juicio_hijos')), (0, 'siete años y cuatro meses', C(counter(7, 'años y cuatro meses de cárcel · para cada uno de los seis hijos varones'))),
      (1, 0, C(ficha('7 de septiembre de 2015', 'Muere Ruiz-Mateos en El Puerto de Santa María, a los 84 años'))),
      (2, 0, L('tribunal_supremo'))],
 43: [(0, 0, A('balanza'))],
 44: [(0, 0, A('embargo_mudanza')), (0, 'unos doscientos veinte', C(counter(220, 'inmuebles embargados · por el juez Pablo Ruz'))),
      (1, 0, L('ruiz_mateos_2013', lt=['José María Ruiz-Mateos · 2013', 'Foto: Ignacio Fernández Candela · CC BY-SA 3.0'], lt_at=0.4)),
      (2, 0, A('molino_holandes'))],
 45: [(0, 0, A('molino_holandes'))],
 46: [(0, 0, A('balanza')), (1, 0, C(ficha('Primero: un precedente', 'El Estado puede expropiar un grupo entero por decreto-ley'))),
      (2, 0, C(ficha('Segundo: una duda', '¿Por qué las empresas saneadas se vendieron y pagó el contribuyente?'))),
      (3, 0, C(versus('Tercero: una lección', 'Para el Estado', 'Para el empresario', cl=AZUL, cr=AMB_C, ll=['un decreto-ley no sustituye a un proceso transparente'], lr=['no hay imperio sin auditorías ni bancos propios']))),
      (4, 0, A('contribuyente'))],
 47: [(0, 0, A('abeja_ruinas'))],
 48: [(0, 0, A('colmena_monte')), (0, 2, C(lista('Imágenes de este documental', [['Vídeo de archivo', 'RTVE · Telediario 1 · 23-2-1984 · Internet Archive (CC BY 4.0)'], ['Fotografías', 'Wikimedia Commons y Pool Moncloa · créditos en la descripción'], ['Caricaturas', 'Generadas con IA']])))],
}

EXTRA = {
 2: [(0, 'Felipe González', L('felipe_gonzalez_1983'))],

 3: [(1, 1, A('almacenista_jerez')), (2, 3, A('globo_contable'))],
 5: [(0, 1, A('tecnocratas')), (2, 1, A('caja_fuerte_abejas')), (4, 1, A('colmena_monte')), (4, 4, A('inspector_lupa'))],
 7: [(0, 0, A('espana_enferma')), (1, 0, C(ficha('1973', 'La crisis del petróleo hunde a la banca · Rumasa compra el Banco del Noroeste'))), (2, 0, L('galerias_callao_1974')), (4, 2, A('abeja_ruinas'))],
 9: [(0, 1, A('caja_fuerte_abejas')), (3, 2, A('ministro_calculadora'))],
 10: [(1, 0, A('tecnocratas')), (1, 1, A('colmena_monte')), (2, 1, A('caja_fuerte_abejas')), (3, 1, A('apreton_manos')), (3, 2, A('ministro_calculadora'))],
 12: [(0, 1, A('tira_cuerda')), (0, 3, A('consejo_noche'))],
 13: [(0, 1, A('caja_fuerte_abejas')), (1, 1, A('colmena_monte')), (1, 2, A('ministro_calculadora'))],
 14: [(0, 1, A('inspector_lupa'))],
 15: [(0, 2, A('caja_fuerte_abejas')), (0, 3, A('balanza')), (1, 1, L('sede_boe')), (2, 1, A('abeja_ruinas'))],
 16: [(0, 2, A('contribuyente'))],
 17: [(1, 1, L('sede_boe')), (2, 1, A('tecnocratas'))],
 18: [(0, 2, A('abeja_ruinas'))],
 19: [(0, 1, A('rueda_prensa')), (1, 2, A('inspector_lupa'))],
 20: [(0, 2, A('colmena_monte'))],
 21: [(0, 1, L('congreso_fachada')), (1, 1, A('ahorradores')), (2, 1, C(ficha('Precio fijado', '0 pesetas por acción'))), (3, 1, A('embargo_cuadros')), (3, 3, A('tira_cuerda')),
      (4, 'José María Ruiz Gallardón', A('hemiciclo_gritos')), (6, 0, A('magistrados')), (7, 1, A('balanza'))],
 23: [(0, 1, A('hemiciclo_gritos')), (1, 1, A('montana_expedientes')), (2, 1, A('tira_cuerda')), (3, 1, A('hemiciclo_gritos')), (4, 1, A('ahorradores')),
      (5, 1, A('magistrados')), (5, 2, L('tribunal_constitucional'))],
 24: [(0, 'se marcha a Londres', A('aeropuerto_carrera')), (1, 1, A('rueda_prensa')), (2, 0, A('tira_cuerda'))],
 26: [(1, 1, A('juicio_hijos'))],
 27: [(0, 1, A('rueda_juzgado'))],
 29: [(1, 0, A('tecnocratas')), (1, 'El juez expulsa', A('rueda_juzgado')), (2, 0, A('punetazo')), (3, 1, A('tv_salon'))],
 31: [(1, 0, A('mitin_1989')), (4, 0, A('burbuja_inmunidad')), (4, 2, A('juicio_hijos'))],
 34: [(1, 0, A('colmena_monte')), (1, 1, A('tira_cuerda')), (2, 0, A('subasta')), (3, 0, A('contribuyente'))],
 37: [(0, 1, L('audiencia_nacional')), (1, 0, A('celda_frankfurt')), (3, 1, A('obreros_abejas'))],
 38: [(1, 0, A('fans_estadio')), (3, 0, A('presidenta_familia'))],
 41: [(0, 'Miles de ahorradores', A('ahorradores')), (2, 0, A('fabrica_vacia')), (3, 1, A('rayo_barrio')), (3, 2, A('fans_estadio')), (4, 1, L('tribunal_supremo'))],
 42: [(0, 'La sentencia habla', A('hijos_banquillo')), (2, 1, A('balanza'))],
 44: [(0, 'unos doscientos veinte', A('embargo_cuadros')), (1, 1, A('hijos_banquillo')), (2, 0, A('molino_holandes'))],
 46: [(4, 1, A('balanza')), (4, 3, A('ahorradores'))],
}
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
for _n, _xs in EXTRA.items():
    base = [(_pos(_n, p, s), (p, s, sh)) for p, s, sh in U.get(_n, [])]
    taken = {k for k, _ in base}
    ext = []
    for p, s, sh in _xs:
        k = _pos(_n, p, s)
        if k in taken: continue
        taken.add(k); ext.append((k, (p, s, sh)))
    U[_n] = [it for _, it in sorted(base + ext, key=lambda t: t[0])]

# --- densificado automático (jobs/rumasa/densificar.json, generado a partir del ensayo) y límite de usos por imagen IA ---
_GEN = ['abeja_ruinas', 'colmena_monte', 'caja_fuerte_abejas', 'globo_contable', 'contribuyente', 'montana_expedientes', 'obreros_abejas', 'inspector_lupa', 'ahorradores', 'balanza']
POOLS = {
 'banca': _GEN, 'gobierno': _GEN + ['tira_cuerda'], 'cierre': _GEN,
 'circo': ['punetazo', 'tv_salon', 'rueda_juzgado', 'aeropuerto_carrera', 'celda_frankfurt', 'juicio_hijos'],
 'escano': ['urnas_1989', 'mitin_1989', 'burbuja_inmunidad', 'eurocamara'],
 'factura': _GEN + ['subasta'],
 'rayo': ['rayo_barrio', 'fans_estadio', 'presidenta_familia', 'fabrica_vacia', 'ahorradores', 'obreros_abejas', 'hijos_banquillo', 'molino_holandes', 'montana_expedientes'],
}
def _grupo(n):
    return 'banca' if n < 10 else 'gobierno' if n < 24 else 'circo' if n < 31 else 'escano' if n < 34 else 'factura' if n < 37 else 'rayo' if n < 46 else 'cierre'
def _frase(n, p, s):
    txt = ' '.join(PS[n]); at = s if isinstance(s, str) else anc(n, p, s)
    a = txt.find(at); a = 0 if a < 0 else a
    m = re.search(r'[.!?…»]', txt[a + 20:]); b = a + 20 + (m.end() if m else 120)
    fr = txt[a:b].strip()
    if len(fr) > 120: fr = fr[:117].rsplit(' ', 1)[0] + '…'
    return fr[0].upper() + fr[1:]
_dp = os.path.join(HERE, 'densificar.json')
if os.path.exists(_dp):
    for _n, _lst in json.load(open(_dp, encoding='utf-8')).items():
        _n = int(_n); base = [(_pos(_n, p, s), (p, s, sh)) for p, s, sh in U.get(_n, [])]
        taken = {k for k, _ in base}; ext = []
        for lit in _lst:
            k = _pos(_n, 0, lit)
            if k in taken: continue
            taken.add(k); ext.append((k, (0, lit, dict(ai='__POOL__'))))
        U[_n] = [it for _, it in sorted(base + ext, key=lambda t: t[0])]
ARC = {g: [] for g in POOLS}
EXT_OK = {'abeja_ruinas','colmena_monte','caja_fuerte_abejas','globo_contable','contribuyente','montana_expedientes','obreros_abejas','inspector_lupa','ahorradores','balanza','tira_cuerda','subasta','espana_enferma','rueda_juzgado','hemiciclo_gritos','tribunal_fondo'}
_kf = lambda sh: sh.get('ai') or sh.get('image') or sh.get('url') or (('q:' + sh['card'].get('text', '')) if sh.get('card', {}).get('type') == 'quote' else None)
_seq = [(n, i) for n in sorted(U) for i in range(len(U[n]))]
_vistos = {}; _borrar = set()
BAN = {24: {'espana_enferma'}, 37: {'presidenta_familia'}, 38: {'fabrica_vacia', 'presidenta_familia', 'hijos_banquillo', 'molino_holandes', 'montana_expedientes', 'obreros_abejas'}, 41: {'presidenta_familia', 'hijos_banquillo'}, 42: {'fabrica_vacia', 'presidenta_familia'}}
_banned = lambda n, k: bool(k) and any(AI.get(b) == k for b in BAN.get(n, ()))
for j, (n, i) in enumerate(_seq):
    p, s, sh = U[n][i]
    k = _kf(sh)
    if not k: continue
    prev3 = {_kf(U[a][b][2]) for a, b in _seq[max(0, j - 3):j] if (a, b) not in _borrar} - {None}
    nxt3 = {_kf(U[a][b][2]) for a, b in _seq[j + 1:j + 4]} - {None}
    if k == '__POOL__' or _banned(n, k) or (not k.startswith('q:') and _vistos.get(k, 0) >= 3) or k in prev3:
        g = _grupo(n); ok = lambda key: not _banned(n, key) and key not in prev3 and key not in nxt3 and _vistos.get(key, 0) < 3
        cand = [c for c in POOLS[g] if ok(AI[c])]
        new = None
        if cand:
            c = min(cand, key=lambda c: (_vistos.get(AI[c], 0), POOLS[g].index(c))); new = dict(ai=AI[c])
        else:
            _ext = [c for c in AI if c not in POOLS[g] and ok(AI[c]) and c in EXT_OK]
            arc = [c for c in ARC[g] if ok(IMG + c + '.jpg')]
            if _ext:
                c = min(_ext, key=lambda c: (_vistos.get(AI[c], 0), list(AI).index(c))); new = dict(ai=AI[c])
            elif arc: c = min(arc, key=lambda c: (_vistos.get(IMG + c + '.jpg', 0), ARC[g].index(c))); new = L(c)
            else:
                q = dict(card=dict(type='quote', text=_frase(n, p, s)))
                _t = q['card']['text']
                if len(_t) > 55: q['card']['text'] = _t[:54].rsplit(' ', 1)[0].rstrip(',;:') + '…'
                if _kf(q) not in prev3 and _kf(q) not in nxt3: new = q
        if new is None: _borrar.add((n, i)); continue
        U[n][i] = (p, s, new); k = _kf(new)
    _vistos[k] = _vistos.get(k, 0) + 1
for n, i in sorted(_borrar, reverse=True): del U[n][i]
# tarjetas que el casting midió demasiado cortas para leerse (revision.py): se retiran y el plano vecino las absorbe
_CORTAS = ('Las dos versiones tienen', 'José María Ruiz Gallardón', 'El decreto tenía que convalid', 'Ese matiz es la clave', 'procesos judiciales', 'La escena da la vuelta',
           'El Estado vendió Galerías', 'Y un informe del Tribunal', 'La historia, además, no acaba', 'Ruiz-Mateos se creyó un héroe', 'Si te ha gustado esta historia')
def _txt(sh):
    c = sh.get('card') or {}
    return ' '.join(str(v) for v in c.values() if isinstance(v, (str, int)))
for n in list(U):
    U[n] = [it for it in U[n] if not any(_txt(it[2]).startswith(t) or t in _txt(it[2])[:60] for t in _CORTAS)]
TIT = {0: 'Apertura', 3: 'La colmena', 7: 'El imperio de las pesetas', 10: 'El cerco', 13: 'Las cuentas', 17: 'La noche del miércoles', 21: 'Dos versiones',
       23: 'El Congreso', 24: 'La fuga', 27: 'El circo', 31: 'El escaño', 34: 'La factura', 37: 'El absuelto', 38: 'La marquesa y el Rayo', 41: 'La caída',
       42: 'El veredicto', 44: 'El embargo', 46: 'Lo que queda'}
GAP = {}
RESP = {3: dict(secs=3.2, shots=[L('bodega_zoilo_2021')]), 17: dict(secs=3.0, shots=[L('felipe_gonzalez_1983')]), 31: dict(secs=3.0, shots=[L('parlamento_europeo')]),
        41: dict(secs=3.0, shots=[A('embargo_mudanza')]), 46: dict(secs=3.4, shots=[L('audiencia_nacional')])}
MUS = {0: ('tema', 0.0), 3: ('capitulo', 30.0), 10: ('tension', 120.0), 13: (None, None), 17: ('tension', 200.0), 21: ('capitulo', 120.0), 27: ('tema', 114.0), 34: ('capitulo', 100.0),
       41: ('tension', 60.0), 46: ('tema', 114.0)}

def limpia(d): return {k: v for k, v in d.items() if v is not None}
units, chapters = [], []
for n in range(49):
    ps = PS[n]; url = f'jobs/{JID}/voces/v{n:02d}.mp3'
    tramos, grupos = cortes.cortes(os.path.join(HERE, '..', '..', url), ps)
    assert sum(len(g) for g in grupos) == len(ps)
    texts = ['\n\n'.join(ps[k] for k in g) for g in grupos]
    asign = [[] for _ in grupos]; gi = 0
    for p, s, shot in sorted(U[n], key=lambda t: (t[0], 0)) if False else U[n]:
        at = anc(n, p, s)
        sh = dict(shot); kind = None
        if 'card' in sh: sh = dict(card=sh['card'])
        sh['at'] = at
        while gi < len(grupos) and at not in texts[gi]: gi += 1
        assert gi < len(grupos), f'ancla «{at}» no está en la unidad {n} o está fuera de orden'
        asign[gi].append(limpia(sh))
    k = 0
    while k < len(grupos):
        if not asign[k] and len(grupos) > 1:
            j = k - 1 if k > 0 else k + 1; lo, hi = min(j, k), max(j, k)
            grupos[lo:hi + 1] = [grupos[lo] + grupos[hi]]; asign[lo:hi + 1] = [asign[lo] + asign[hi]]
            tramos[lo:hi + 1] = [[tramos[lo][0], round(tramos[hi][0] + tramos[hi][1] - tramos[lo][0], 3)]]
            texts[lo:hi + 1] = ['\n\n'.join(ps[x] for x in grupos[lo])]; k = 0; continue
        k += 1
    if n in RESP: units.append(dict(k='M', **RESP[n]))
    if n in MUS: tr, off = MUS[n]; units.append(dict(k='B', **({'track': tr} if tr else {}), **({'offset': off} if off is not None else {})))
    if n in TIT: chapters.append(dict(unit=len(units), title=TIT[n]))
    for g, (ta, td), txt, sh in zip(grupos, tramos, texts, asign):
        u = dict(k='N', n=n, text='[serious] ' + txt, url=url, shots=sh, gap=GAP.get(n, 1.1 if g[-1] == len(ps) - 1 else 0.7))
        if len(grupos) > 1: u['clip'] = [ta, td]
        units.append(u)

assert not ERR, ERR
cs = json.load(open(os.path.join(HERE, '..', 'calvosotelo', 'job.json'), encoding='utf-8'))
job = dict(id=JID, title='Rumasa: el día que el Estado expropió el mayor grupo empresarial (1983)', channel='DocuVox', stage=stage, perfil='editorial',
           align=True, align_model='small', no_pad=True, reuse={'max': 2, 'gap': 420}, auto_sfx={}, sfx_max=0,
           max_shot=9.5, partir_largos=False, min_shot=1.6, anchor_lead=0.1,
           theme={'base': 'guerra_moderna', 'grade': 'neutro', 'dim': [158, 158, 150]},
           music={k: v for k, v in cs['music'].items() if k != 'clima'}, audio=cs['audio'], tempo=1.0, parts=2, codec='hevc', max_kbps=750, audio_kbps='112k',
           intro=['assets/intro/docuvox.mp4'], seed=1983, seguro=True, chapters=chapters, units=units)
if os.environ.get('RERENDER'): job['permitir_rerender'] = os.environ['RERENDER']
json.dump(job, open(os.path.join(HERE, 'job.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
Ns = [u for u in units if u['k'] == 'N']
print(f'unidades {len(units)} (voz {len(Ns)}, música {sum(u["k"] == "B" for u in units)}) · planos {sum(len(u.get("shots", [])) for u in units)} · capítulos {len(chapters)}')
