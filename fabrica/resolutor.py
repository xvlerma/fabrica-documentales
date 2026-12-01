#!/usr/bin/env python3
"""Decide plano a plano qué material usar, según lo que HAY, no según un reparto fijo.

El router (router.py) dice qué *quiere* cada plano. Esto decide qué *puede* tener,
y resuelve el choque. Son dos cosas distintas y antes estaban confundidas: un plano
podía estar marcado «archivo» aunque de ese hecho no exista metraje, y entonces
acababa en relleno genérico, que es justo lo que las reglas de la casa prohíben.

TRES ETAPAS, de la más barata a la más cara:

  1. INTENCIÓN   reglas sobre el texto. Coste: cero. (router.py)
  2. SONDEO      ¿existe material real para esta frase? ¿queda cuota en los
                 generadores? Llamadas a buscadores y lectura del libro de cuotas.
                 Coste: red, no modelo.
  3. RESOLUCIÓN  escalera de preferencia por clase. Solo lo que queda en la banda
                 dudosa sale a `revisar.json` para que lo mire un humano o el modelo.

La idea que ahorra tokens: **el modelo solo mira donde mirar cambia la decisión.**
Si el sondeo no encuentra nada, no hay nada que juzgar: baja un escalón. Si lo que
encuentra encaja con la frase sin margen de duda, se acepta solo. Lo caro, que es
juzgar si una imagen enseña lo que dice la frase, se gasta en la franja de en medio.

ESCALERAS (cada escalón se prueba y, si falla, se cae al siguiente):

  archivo  vídeo de archivo > foto de archivo + parallax > ilustración IA + parallax > tarjeta
  mapa     mapa animado > vídeo de archivo > ilustración IA
  datos    gráfico o tarjeta animada > ilustración IA
  ia       clip IA (si es plano estrella y queda cuota) > ilustración IA + parallax > tarjeta

Uso:
    python3 fabrica/resolutor.py jobs/<id> [--sondeo] [--escribe]

Sin --sondeo no toca la red: resuelve con lo que ya haya en recursos.json y en el
libro de cuotas. Con --sondeo busca en los archivos reales y es más lento.
"""
import json, os, re, sys, unicodedata

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import router

ESCALERA = {
    'archivo': ['video_archivo', 'foto_archivo', 'ia_imagen', 'tarjeta'],
    'mapa':    ['mapa_animado', 'video_archivo', 'ia_imagen'],
    'datos':   ['grafico', 'tarjeta', 'ia_imagen'],
    'ia':      ['ia_video', 'ia_imagen', 'tarjeta'],
}
# Qué cuesta cada escalón, para poder ordenar por precio cuando hay empate.
# 0 = gratis e ilimitado · 1 = gratis con cuota · 2 = cuota escasa · 3 = de pago
COSTE = {'video_archivo': 0, 'foto_archivo': 0, 'mapa_animado': 0, 'grafico': 0,
         'tarjeta': 0, 'ia_imagen': 1, 'ia_video': 2}

# Entidades que hacen buscable una frase en un archivo real.
MAYUS = re.compile(r'\b([A-ZÁÉÍÓÚÑ][a-záéíóúñ]{3,})\b')
VACIAS = {'Para', 'Porque', 'Pero', 'Cuando', 'Durante', 'Primero', 'Segunda', 'Tercera',
          'Esto', 'Esta', 'Esos', 'Esas', 'Según', 'Hubo', 'Fíjate', 'Piensa', 'Quiero',
          'Antes', 'Ahora', 'Hoy', 'España', 'Españas'}


def entidades(frase):
    """Nombres propios utilizables como consulta de archivo."""
    t = re.sub(r'\[[^\]]*\]', ' ', frase)
    return [m for m in MAYUS.findall(t) if m not in VACIAS][:4]


def cuota_disponible(job):
    """Qué generadores tienen cuota hoy, leyendo el libro de la pasada de navegador."""
    import datetime
    p = os.path.join(job, 'video_pasada', 'gastado.json')
    G = json.load(open(p)) if os.path.exists(p) else {}
    hoy = datetime.date.today().isoformat()
    gastado = {}
    for v in G.values():
        if v.get('fecha') == hoy:
            gastado[v['plataforma']] = gastado.get(v['plataforma'], 0) + 1
    return gastado


def sondea_archivo(frase, limite=6):
    """¿Hay material real para esta frase? Devuelve (n_video, n_foto, consulta)."""
    ents = entidades(frase)
    if not ents: return 0, 0, ''
    q = ' '.join(ents[:2])
    try:
        import sources
        vid = sources.commons_search(q, video=True, n=limite) or []
        fot = sources.commons_search(q, video=False, n=limite) or []
        return len(vid), len(fot), q
    except Exception as e:
        print(f'  (sondeo falló para «{q}»: {e})')
        return -1, -1, q


def resuelve(n, frase, intencion, conf, sondeo=None, marcados=()):
    """Baja la escalera de la clase hasta encontrar un escalón viable."""
    for paso in ESCALERA[intencion]:
        if paso in ('video_archivo', 'foto_archivo'):
            if sondeo is None:                      # sin sondear: no se puede afirmar
                continue
            nv, nf, q = sondeo
            if nv < 0: continue                     # el sondeo falló: no decidir a ciegas
            hay = nv if paso == 'video_archivo' else nf
            if hay == 0: continue
            # Banda dudosa: hay material pero pocos candidatos. Que lo mire alguien.
            duda = hay < 3 or conf < 0.25
            return paso, ('revisar' if duda else 'auto'), f'{hay} resultados para «{q}»'
        if paso == 'ia_video':
            if str(n) not in marcados: continue     # solo planos estrella
            return paso, 'auto', 'plano estrella marcado'
        if paso in ('mapa_animado', 'grafico', 'tarjeta', 'ia_imagen'):
            return paso, ('revisar' if conf < 0.25 else 'auto'), 'sin alternativa más barata'
    return 'ia_imagen', 'revisar', 'ningún escalón viable'


def main():
    job = sys.argv[1].rstrip('/')
    con_sondeo = '--sondeo' in sys.argv
    U = json.load(open(os.path.join(job, 'vunits.json')))
    mp = os.path.join(job, 'video_planos.json')
    marcados = set(json.load(open(mp))) if os.path.exists(mp) else set()

    plan, revisar, cuenta, coste_total = {}, [], {}, 0
    for u in U:
        n, frase = u[0], u[2]
        intencion, conf, _ = router.clasifica(frase)
        s = sondea_archivo(frase) if (con_sondeo and intencion in ('archivo', 'mapa')) else None
        paso, estado, por = resuelve(n, frase, intencion, conf, s, marcados)
        plan[str(n)] = dict(intencion=intencion, usa=paso, estado=estado, porque=por,
                            confianza=conf, frase=frase[:100])
        cuenta[paso] = cuenta.get(paso, 0) + 1
        coste_total += COSTE.get(paso, 1)
        if estado == 'revisar': revisar.append((n, intencion, paso, por, frase[:80]))

    print(f'{len(plan)} unidades · sondeo de archivo: {"sí" if con_sondeo else "no"}\n')
    for k, v in sorted(cuenta.items(), key=lambda x: -x[1]):
        print(f'  {k:15} {v:3}  (coste {COSTE.get(k, 1)})')
    print(f'\ncoste total del episodio: {coste_total} (0 sería todo gratis e ilimitado)')
    print(f'{len(revisar)} planos piden una mirada humana:')
    for n, i, p, por, f in revisar[:25]:
        print(f'  u{n:<3} {i:8} -> {p:14} {por[:38]:40} {f[:55]}')
    if '--escribe' in sys.argv:
        json.dump(plan, open(os.path.join(job, 'plan_fuentes.json'), 'w'), ensure_ascii=False, indent=1)
        json.dump([r[0] for r in revisar], open(os.path.join(job, 'revisar.json'), 'w'))
        print('\nescritos plan_fuentes.json y revisar.json')


if __name__ == '__main__':
    main()
