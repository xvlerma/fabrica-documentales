#!/usr/bin/env python3
"""Estado de produccion persistente y verificable (Fabrica V3).
  estado.py init jobs/<id> [--titulo T]     crea ESTADO_PRODUCCION.json con TODAS las fases
  estado.py set jobs/<id> <fase> <estado> [--evidencia txt] [--nota txt]
      estados: pendiente | en_ejecucion | completada | validada | bloqueada
  estado.py ver jobs/<id>                   regenera CHECKLIST_MAESTRA.md y muestra el resumen
'completada' = accion ejecutada; 'validada' = resultado VERIFICADO (con evidencia). Solo 'validada' cuenta para entregar."""
import argparse, json, os, time
FASES = [
 ('F00','Requisitos consolidados (CLAUDE.md, PRODUCCION, MAESTRO v20, FUSIONADO, 3_EXPERTOS, RESCATE, SHORTS, LECCIONES, ordenes del creador)'),
 ('F01','Estrategia y titulo (A y B, miniatura a color, caja amarilla, portada cuadrada iVoox)'),
 ('F02','Guion completo y verificado (hechos, cifras, fechas, fuentes; linea editorial conservadora no fanatica)'),
 ('F03','Preproduccion visual: biblia historica y visual, fichas de personajes/lugares, catalogo vestuario-armas-arquitectura-transporte, paleta, mapa de continuidad, catalogo de anacronismos'),
 ('F04','Auditoria retrospectiva de las imagenes existentes (hoja a hoja, cuarentena)'),
 ('F05','Motor de prompts 6C + selector de modelo + catalogo de modelos/precios'),
 ('F06','Validacion experimental por categoria (muestra -> evaluar -> corregir -> revalidar -> escalar)'),
 ('F07','Generacion de imagenes pendientes'),
 ('F08','Regeneracion de rechazadas'),
 ('F09','Auditoria visual definitiva 0-100 (ninguna rechazada en montaje)'),
 ('F10','Clips IA (23) y animaciones'),
 ('F11','Mapas (7) y grafismo de datos'),
 ('F12','Material de archivo y licencias (RECURSOS.md, licencias.py)'),
 ('F13','Locucion completa (voz, URLs frescas, sin cortes)'),
 ('F14','Musica (estilo piratas, licencias OK) y efectos sonoros'),
 ('F15','puertas.py recursos OK -> casting (.casting_ok)'),
 ('F16','revision.py, coherencia.py, licencias.py (PUBLICAR: SI) y revision manual de TODAS las hojas cast_NN.jpg'),
 ('F17','Montaje, sincronizacion locucion-imagen, mezcla y masterizacion, color'),
 ('F18','UN render final (.render_hecho) y verificacion tecnica (reproduce, sin negros/silencios/desincronias)'),
 ('F19','Revision cruzada (3 roles) y revision de sincronia sincronia_NN.jpg'),
 ('F20','Miniatura a color (A/B), titulo/descripcion/etiquetas/capitulos SEO (vidIQ en Chrome externo), comentario fijado'),
 ('F21','Subtitulos .srt, mp3 y portada 1400x1400, creditos_publicos.txt'),
 ('F22','5 Shorts (shorts.py) versiones _yt y _tt'),
 ('F23','Publicacion YouTube (+pantalla final, listas, YouTube Podcast, declaracion IA veraz)'),
 ('F24','Publicacion Shorts (video relacionado + comentario fijado), TikTok (IA ON)'),
 ('F25','Publicacion iVoox (uso de IA: Si) y Spotify for Creators'),
 ('F26','Historial, medicion 48 h y 7 d, resumen final, cierre de pestañas'),
 ('F27','Mejoras estructurales integradas y verificadas en la fabrica (cuarentena, auditor, registro de incidencias, dedup, descarga zip, estado persistente)'),
 ('F28','Auditoria cruzada final: checklist contra TODOS los requisitos originales y posteriores'),
]
ESTADOS = ('pendiente','en_ejecucion','completada','validada','bloqueada')
def P(j): return f'{j}/ESTADO_PRODUCCION.json'
def carga(j): return json.load(open(P(j)))
def guarda(j, e):
    e['actualizado'] = time.strftime('%Y-%m-%d %H:%M'); json.dump(e, open(P(j),'w'), ensure_ascii=False, indent=1)
    md = [f"# CHECKLIST MAESTRA — {e.get('titulo','')}", f"_Actualizada: {e['actualizado']} · solo 'validada' cuenta como entregable_", '',
          '| Fase | Estado | Descripcion | Evidencia / nota |','|---|---|---|---|']
    for f in e['fases']:
        md.append(f"| {f['id']} | {f['estado']} | {f['nombre']} | {f.get('evidencia','')} {f.get('nota','')} |")
    open(f'{j}/CHECKLIST_MAESTRA.md','w').write('\n'.join(md)+'\n')
ap = argparse.ArgumentParser(); ap.add_argument('cmd'); ap.add_argument('job'); ap.add_argument('fase', nargs='?'); ap.add_argument('est', nargs='?')
ap.add_argument('--titulo',default=''); ap.add_argument('--evidencia',default=''); ap.add_argument('--nota',default='')
a = ap.parse_args(); j = a.job.rstrip('/')
if a.cmd == 'init':
    if not os.path.exists(P(j)):
        guarda(j, {'titulo': a.titulo, 'fases': [{'id':i,'nombre':n,'estado':'pendiente'} for i,n in FASES]})
elif a.cmd == 'set':
    e = carga(j)
    assert a.est in ESTADOS, ESTADOS
    for f in e['fases']:
        if f['id'] == a.fase:
            f['estado'] = a.est
            if a.evidencia: f['evidencia'] = a.evidencia
            if a.nota: f['nota'] = a.nota
    guarda(j, e)
e = carga(j); c = {}
for f in e['fases']: c[f['estado']] = c.get(f['estado'],0)+1
print(c)
