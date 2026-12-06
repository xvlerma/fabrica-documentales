#!/usr/bin/env python3
"""EJ20-A.3 · comprobación de archivo para «Calvo Sotelo» (se ejecuta en GitHub Actions).

Busca en Wikimedia Commons retratos, lugares, prensa y planos con licencia y autor,
lista categorías clave y comprueba si son recuperables (HEAD) las fuentes de prensa
de 1936 localizadas en repositorios públicos. No descarga nada al repositorio:
solo deja un informe JSON en /tmp/pc (rama out-pruebas)."""
import json, os, time, urllib.parse, urllib.request

OUT = '/tmp/pc'; os.makedirs(OUT, exist_ok=True)
UA = {'User-Agent': 'DocuVox-fabrica/1.0 (investigacion de licencias)'}
API = 'https://commons.wikimedia.org/w/api.php'
FILT = 'LicenseShortName|Artist|Credit|DateTimeOriginal|ImageDescription|UsageTerms'


def get(url, timeout=60, method='GET'):
    r = urllib.request.Request(url, headers=UA, method=method)
    return urllib.request.urlopen(r, timeout=timeout)


def api(p):
    p = dict(p, format='json')
    for k in range(5):
        time.sleep(2.5)
        try:
            return json.loads(get(API + '?' + urllib.parse.urlencode(p)).read())
        except Exception as e:
            if '429' in str(e) and k < 4:
                time.sleep(20 * (k + 1)); continue
            return {'error': str(e)}


def fila(pg):
    ii = (pg.get('imageinfo') or [{}])[0]; m = ii.get('extmetadata') or {}
    if not isinstance(m, dict): m = {}
    def v(k):
        x = m.get(k) or {}
        return str(x.get('value') if isinstance(x, dict) else x or '')[:200]
    return dict(title=pg['title'], lic=v('LicenseShortName'), artist=v('Artist'), credit=v('Credit'),
                fecha=v('DateTimeOriginal'), desc=v('ImageDescription'), w=ii.get('width'), h=ii.get('height'),
                url=ii.get('url'))


def buscar(q, n=25):
    d = api(dict(action='query', generator='search', gsrsearch=q, gsrnamespace=6, gsrlimit=n,
                 prop='imageinfo', iiprop='url|size|extmetadata', iiextmetadatafilter=FILT))
    if 'error' in d: return [d]
    return [fila(p) for p in (d.get('query', {}).get('pages', {}) or {}).values()]


def categoria(c, n=60):
    d = api(dict(action='query', generator='categorymembers', gcmtitle='Category:' + c, gcmlimit=n,
                 gcmtype='file|subcat', prop='imageinfo', iiprop='url|size|extmetadata', iiextmetadatafilter=FILT))
    if 'error' in d: return [d]
    return [fila(p) if p.get('ns') == 6 else {'subcat': p['title']} for p in (d.get('query', {}).get('pages', {}) or {}).values()]


CATS = ['José Calvo Sotelo', 'Assassination of José Calvo Sotelo', 'José del Castillo Sáenz de Tejada',
        'Santiago Casares Quiroga', 'Dolores Ibárruri in the 1930s', 'Dolores Ibárruri',
        'José María Gil-Robles y Quiñones', 'Guardia de Asalto', 'Palacio de las Cortes (Madrid)',
        'Calle de Velázquez (Madrid)', 'Humilladero de Nuestra Señora de la Soledad (Madrid)',
        'Cementerio de la Almudena', 'Indalecio Prieto', 'Emilio Mola', 'Dragon Rapide G-ACVR',
        'July 1936 in Madrid', '1936 in Madrid', 'Maps of Madrid in the 1930s', 'Old maps of Madrid',
        'ABC (newspaper)', 'Ahora (newspaper)', 'Mundo Obrero', 'El Socialista', 'Diario de Sesiones de las Cortes',
        'Antonio Goicoechea', 'Fernando Condés']
QS = ['Calvo Sotelo', 'Calvo Sotelo 1936', 'Calvo Sotelo entierro', 'Calvo Sotelo funeral', 'Calvo Sotelo retrato',
      'teniente Castillo 1936', 'José del Castillo Guardia de Asalto', 'Guardia de Asalto camioneta', 'Guardias de Asalto Madrid 1936',
      'Casares Quiroga', 'Pasionaria 1936', 'Dolores Ibárruri 1936', 'Gil Robles 1936', 'Congreso de los Diputados 1936',
      'Cortes 1936 sesión', 'Calle Velázquez 89 Madrid', 'Augusto Figueroa Fuencarral', 'Plano de Madrid 1929',
      'Plano de Madrid 1930', 'plano de Madrid 1935', 'cementerio del Este Madrid', 'Dirección General de Seguridad Puerta del Sol 1936',
      'cuartel de Pontejos', 'ABC julio 1936', 'portada 14 julio 1936', 'Dragon Rapide Franco', 'Mola 1936',
      'Luis Cuenca', 'Fernando Condés', 'Renovación Española', 'Madrid 1936 calle noche']
PRENSA = {
    'Ahora 14-7-1936 (UCM patrimonio digital)': 'https://patrimoniodigital.ucm.es/files/original/e75bbac59aaade6eef4e28daee3871f8c9c58945.pdf',
    'El Debate 23-5-1936 (CEU, prueba de serie)': 'https://repositorioinstitucional.ceu.es/jspui/bitstream/10637/12039/19/El%20Debate%2019360523.pdf',
    'Politica 14-7-1936 (MCU prensa histórica)': 'https://www.mcu.es/ccbae/catalogo_imagenes/grupo.do?path=43829',
    'Politica 16-7-1936 (MCU)': 'https://www.mcu.es/ccbae/catalogo_imagenes/grupo.do?path=43831',
    'La Almudaina 19-7-1936 DS Diputacion Permanente (prensa histórica)': 'https://prensahistorica.mcu.es/en/catalogo_imagenes/grupo.do?path=74608',
}

inf = {'categorias': {}, 'busquedas': {}, 'prensa': {}}
for c in CATS:
    try: inf['categorias'][c] = categoria(c)
    except Exception as e: inf['categorias'][c] = [{'error': str(e)}]
for q in QS:
    try: inf['busquedas'][q] = buscar(q)
    except Exception as e: inf['busquedas'][q] = [{'error': str(e)}]
for k, u in PRENSA.items():
    try:
        r = get(u, timeout=60)
        inf['prensa'][k] = dict(status=r.status, tipo=r.headers.get('Content-Type'), bytes=r.headers.get('Content-Length'))
    except Exception as e:
        inf['prensa'][k] = dict(error=str(e)[:200])
json.dump(inf, open(OUT + '/ej20a3_archivo.json', 'w'), ensure_ascii=False, indent=1)
n = sum(len(v) for v in inf['categorias'].values()) + sum(len(v) for v in inf['busquedas'].values())
print('filas', n); print(json.dumps(inf['prensa'], ensure_ascii=False, indent=1))
