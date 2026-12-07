# Cortés · reedición · Lista 1: hallazgos autónomos (7-12-2026, antes de abrir las tablas de incidencias)

Método: máster A reensamblado (rama `out-cortes`, 56:03, sha256 f7bddc09…), su `edl.json` (634 planos), `align.json`, `guion.md`, el guion
heredado, `fabrica/revision.py` (controles de la versión e25457f) ejecutado sobre el EDL real de A, y 2 hojas de sincronía abiertas.
Alcance honesto de la prueba: ANTES de esta lista había leído `HISTORIAL_ENTRADA_cortes.md` y `REANUDAR.md` (renders fallidos, Meninas/Velázquez,
Cuauhtémoc/Azcatitlan, etc.) para fijar versión y recuperar el job. Por eso esos casos NO cuentan como hallazgos autónomos. No había abierto
`INCIDENCIAS_VISUALES.json`, `registro_incidencias.jsonl`, `auditoria_visual.json`, `auditoria/` ni `qc_*`.

## Hallazgos (H) con localizador en A
- H1 · ANCLAJE. El montaje A reparte los planos de cada unidad a intervalos iguales (4,37 s, 4,34 s, 6,99 s…): no hay anclas a la palabra (0 planos con
  `at`; `align.json` sí tiene tiempos de palabra de las 74 voces). Efecto concreto: el contador «Barcos de la flota 11» entra en 5:05 (plano 65, «acto de
  rebeldía de su vida») y la voz dice «once barcos» hacia 5:40; «Soldados españoles 500» entra en 5:18 (plano 68, «Será un traidor») y la voz dice
  «quinientos soldados» hacia 5:42; y vuelve a aparecer «Los que zarpan · soldados 500» en 5:58 (plano 77), otra vez 500 cuando la voz ya ha pasado a la
  bandera. Tres cifras idénticas competidoras en 55 s, ninguna sincronizada.
- H2 · TARJETAS DE «CITA» QUE NO SON CITAS. Con `partir_largos` el motor inserta una tarjeta `quote` con el texto del propio narrador (no de un testigo):
  34 casos. Los 15 finales (t=3095–3337 s, planos 594–633) muestran párrafos de 25–35 palabras que quedan completos a ~2,8 s de 4,1 s: legibles 1,2 s
  (mínimo provisional 5–8 s). Incluye el reclamo «suscríbete a DocuVox» maquetado como cita (plano 633). Es el cierre emocional del episodio.
- H3 · COZUMEL. Plano 84 (6:28): vídeo de dron moderno de playa (stock Pixabay «Cozumel beach», sin ficha de lugar) con rótulo «COZUMEL · hoy» en el
  momento en que la voz aún dice «En marzo de mil quinientos diecinueve, la flota llega a…»; el nombre suena en el plano siguiente. La palabra «hoy»
  ayuda, pero no hay evidencia de que el recurso sea Cozumel (la revisión actual lo bloquea por «evidencia pendiente»). El mapa «Cozumel, marzo de 1519»
  (plano 91) llega 30 s después de nombrar la isla y queda legible 1,6 s.
- H4 · PLANO 82 (6:19) con consulta «Cozumel Yucatán isla mapa» enseña un grabado de galeón de finales del XVI/XVII (no un mapa ni una nao de 1519) bajo
  «Cortés no zarpa a ciegas»: sirve de ilustración de barco, pero con la función equivocada y probable anacronismo naval.
- H5 · ILUSTRACIÓN FUERA DE FUNCIÓN. Planos 73–79: retrato de Cortés bajo «once barcos»; busto moderno de bronce de Bernal Díaz (pared de ladrillo) bajo
  «marineros, dieciséis caballos y catorce piezas de artillería»; el mismo busto otra vez bajo «Quinientos hombres. Contra un…» (plano 79).
- H6 · RÓTULOS. La propia puerta de sincronía retiró 16 rótulos («Hernán Cortés», «Moctezuma II», «Popocatépetl», «Malintzin», «Carlos V»…) por no
  sonar el nombre en ±2 s; tras ello quedan 3 rótulos sin evidencia registrada (Cortés engraving p.36, Cozumel p.84, Cuauhtémoc p.516).
- H7 · CONTADOR «Presagios» (p.206, 0:16:12): 1,9 s de plano, completa a 1,11 s, legible 0,79 s: INSUFICIENTE (bloqueo actual). Mapa «Hacia Tenochtitlan»
  (p.257): legible 0,06 s; «La cadena de la lengua» (p.132): 1,0 s.
- H8 · GRAFISMO CONTRADICE A LA VOZ. Cronología «La conquista, paso a paso: feb 1519, Sale de Cuba» en plano 63 mientras la voz dice «el dieciocho de noviembre de
  mil quinientos dieciocho zarpa de Santiago de Cuba» (la fecha de febrero es la de La Habana, dicha 40 s después). La misma cronología aparece 7 veces.
- H9 · «VÍDEO IA» QUE NO LO ES. El EDL etiqueta como `video_ia` 23 planos que son Ken Burns sobre imágenes (confirmado con un plano que sí lleva
  `kenburns`); el informe de resumen debe decirlo.
- H10 · RELLENO DE STOCK. «tropical river jungle» (p.603) bajo «el emperador Carlos V lo nombra gobernador»; «ocean waves rocks» (p.69, 87) bajo «puertos de
  Cuba» y «dos hombres barbudos»; «Iztaccihuatl mountain» dos veces en los últimos 2:30 (p.606, 622) bajo «Funda ciudades» y «Hay que entenderlo»;
  «Spanish armour 16th century» sobre un traje de museo. Son imágenes bonitas sin relación con la frase.
- H11 · REPETICIÓN. El motor avisó 23 reutilizaciones («Hernán Cortés retrato óleo» ×3, «Codex Durán battle» ×3, «Florentine Codex gods» ×3…); a la
  frecuencia de un plano cada 4–7 s, el espectador ve el mismo códice y el mismo retrato muchas veces.
- H12 · ERRORES FACTUALES EN LA LOCUCIÓN HEREDADA (verificados con fuentes, ver `FACTUAL.md`):
  (a) «cruz roja sobre fondo negro y azul»: Tapia y Bernal describen fuegos blancos y azules con una cruz colorada → «negro» es un error (unidad 14, ~5:49).
  (b) «Seis días después llegan a Tlaxcala» tras Otumba (7 julio 1520): llegaron el 8 de julio (Cossich/Jaramillo, Noticonquista UNAM).
  (c) Cuauhtémoc: la frase del puñal se retiró por el filtro de voz y la cita queda abreviada; está marcada [DR] (dramatización) en el guion, pero no hay nada
  que lo indique en pantalla.
  No encontré ningún error que falsee la película; (a) y (b) se resuelven editorialmente (no mostrar colores de bandera; no fechar con rótulo) y no
  exigen voz nueva. Si Joaquín quiere corregirlos en la locución: 2 frases, ≈330 caracteres de ElevenLabs.
