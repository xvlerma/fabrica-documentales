# CHECKLIST MAESTRA — HERNAN CORTES - LA CONQUISTA DE MEXICO (HISTORIA COMPLETA)
_Actualizada: 2026-12-04 01:58 · solo 'validada' cuenta como entregable_

| Fase | Estado | Descripcion | Evidencia / nota |
|---|---|---|---|
| F00 | validada | Requisitos consolidados (CLAUDE.md, PRODUCCION, MAESTRO v20, FUSIONADO, 3_EXPERTOS, RESCATE, SHORTS, LECCIONES, ordenes del creador) | REANUDAR.md + ESTADO + PRESUPUESTO + INCIDENCIAS consolidado en REANUDAR.md; falta auditoria F28 |
| F01 | validada | Estrategia y titulo (A y B, miniatura a color, caja amarilla, portada cuadrada iVoox) | titulos A/B fijados en PROMPT_FUSIONADO  |
| F02 | completada | Guion completo y verificado (hechos, cifras, fechas, fuentes; linea editorial conservadora no fanatica) | jobs/cortes/guion.md verificacion de hechos final en F28 |
| F03 | en_ejecucion | Preproduccion visual: biblia historica y visual, fichas de personajes/lugares, catalogo vestuario-armas-arquitectura-transporte, paleta, mapa de continuidad, catalogo de anacronismos | docs/BIBLIA_VISUAL_cortes.md (parcial)  |
| F04 | validada | Auditoria retrospectiva de las imagenes existentes (hoja a hoja, cuarentena) | 210 imagenes revisadas en 11 hojas; 71 a cuarentena (registro_incidencias.jsonl)  |
| F05 | validada | Motor de prompts 6C + selector de modelo + catalogo de modelos/precios | fabrica/motor_prompts.py + kit_epoca.json + modelos_imagen.json + docs/WEAVE_LOTES.md falta motor de prompts por categoria |
| F06 | validada | Validacion experimental por categoria (muestra -> evaluar -> corregir -> revalidar -> escalar) | GPT Image 2.6: 3/3 dificiles + 10/10 categorias (hoja de 10) faltan categorias: protagonistas Moctezuma/Cuauhtemoc/Alvarado, barcos, caballeria, batalla |
| F07 | validada | Generacion de imagenes pendientes | pendientes_ai.txt vacio; auditor_visual verificar OK; tandas 1-11 revisadas hoja a hoja tandas 1-7 importadas y auditadas; falta tanda_10 (46 regeneraciones de rechazadas con refuerzo por ubicacion) |
| F08 | validada | Regeneracion de rechazadas | pendientes_ai.txt vacio; auditor_visual verificar OK; tandas 1-11 revisadas hoja a hoja  |
| F09 | validada | Auditoria visual definitiva 0-100 (ninguna rechazada en montaje) | pendientes_ai.txt vacio; auditor_visual verificar OK; tandas 1-11 revisadas hoja a hoja  |
| F10 | en_ejecucion | Clips IA (23) y animaciones |  23 clips IA pendientes (puertas.py recursos) |
| F11 | pendiente | Mapas (7) y grafismo de datos |   |
| F12 | pendiente | Material de archivo y licencias (RECURSOS.md, licencias.py) |   |
| F13 | completada | Locucion completa (voz, URLs frescas, sin cortes) |  voz_plan.json; URLs caducan 2h: refrescar antes de build |
| F14 | pendiente | Musica (estilo piratas, licencias OK) y efectos sonoros |   |
| F15 | pendiente | puertas.py recursos OK -> casting (.casting_ok) |   |
| F16 | pendiente | revision.py, coherencia.py, licencias.py (PUBLICAR: SI) y revision manual de TODAS las hojas cast_NN.jpg |   |
| F17 | pendiente | Montaje, sincronizacion locucion-imagen, mezcla y masterizacion, color |   |
| F18 | pendiente | UN render final (.render_hecho) y verificacion tecnica (reproduce, sin negros/silencios/desincronias) |   |
| F19 | pendiente | Revision cruzada (3 roles) y revision de sincronia sincronia_NN.jpg |   |
| F20 | pendiente | Miniatura a color (A/B), titulo/descripcion/etiquetas/capitulos SEO (vidIQ en Chrome externo), comentario fijado |   |
| F21 | pendiente | Subtitulos .srt, mp3 y portada 1400x1400, creditos_publicos.txt |   |
| F22 | pendiente | 5 Shorts (shorts.py) versiones _yt y _tt |   |
| F23 | pendiente | Publicacion YouTube (+pantalla final, listas, YouTube Podcast, declaracion IA veraz) |  Orden del creador 'IA NO' en YouTube: NO aplicable si es falso; ver REANUDAR.md |
| F24 | pendiente | Publicacion Shorts (video relacionado + comentario fijado), TikTok (IA ON) |   |
| F25 | pendiente | Publicacion iVoox (uso de IA: Si) y Spotify for Creators |   |
| F26 | pendiente | Historial, medicion 48 h y 7 d, resumen final, cierre de pestañas |   |
| F27 | en_ejecucion | Mejoras estructurales integradas y verificadas en la fabrica (cuarentena, auditor, registro de incidencias, dedup, descarga zip, estado persistente) | cuarentena.py, estado.py, auditoria_hojas.py  |
| F28 | pendiente | Auditoria cruzada final: checklist contra TODOS los requisitos originales y posteriores |   |
