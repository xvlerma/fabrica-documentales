# Informe ejecutivo · Ejecución 16 · Consolidación de DocuVox (5-12-2026)

**Dictamen: APTA para producir el próximo documental completo**, con tres condiciones (al final). Sin gasto de créditos, sin publicación, `main` intacta.

## 1. Versión candidata (identificable y reversible)
- **Candidata:** rama `candidata-ej16` (commit del informe; antes de él, `542943a`). Parte de la rama de pruebas `prueba-ej12-crisis2008` (43 commits que `main` aún no tiene).
- **Volver atrás:** `main` no se ha tocado (`bc515eb`, copia en la rama `respaldo-main-pre-ej16`). La versión anterior de la fábrica es la rama `prueba-ej12-crisis2008` (`86d04d0`), intacta. Si la candidata se integra y hay que deshacerla: `git revert -m 1 <merge>` o restaurar `main` desde `respaldo-main-pre-ej16`. (El entorno no dejó crear etiquetas remotas; las ramas de respaldo cumplen esa función.)

## 2. Mejoras integradas y su madurez
| Mejora | Estado | Evidencia |
|---|---|---|
| Sincronía por anclas (`anclas.py`) | **Probada** | cast real en Actions: 54 planos, 0 sin ancla (I04); salto ≤0,12 s entre ejecuciones |
| Revisión global previa al render, aprobación ligada a huella | **Probada** | R08–R11, R13 |
| Caché de planos por contenido, protección del último máster | **Probada en uso real** (ej15b/ej15c); sin prueba aislada | R18 solo comprueba presencia; se ejercita en cada render |
| Verificación de integridad de la entrega (manifiesto + SHA-256 + ejecución) | **Probada** | R14 (4 casos) y entregas reales |
| Pre-vuelo de tarjetas y de locución | **Probada** en ambos sentidos | R02–R05 |
| Puertas de orden (recursos → casting → revisión → un render) | **Probada** | R12 |
| Grafismo: `kw` con encabezado/entrada escalonada; `timeline` con `layout: plano` | **Probada** (retrocompatibilidad idéntica píxel a píxel) | R06, R07; cast real |
| Perfil editorial (cuotas orientativas + controles técnicos obligatorios) | **Integrada como defecto**; las **cuotas** son experimentales | un solo episodio de cada tipo; el episodio publicado `leyenda_negra` pasa los suelos con holgura (texto 3 %, movimiento 65 %) |
| Suelo anti-tostón (texto >60 % o movimiento <10 % bloquea) | **Nuevo, experimental** | R09; 60 % elegido por encima del 52 % del piloto de tarjetas |
| Puerta de recursos permanentes (bloquea URLs temporales en `job.json`) | **Nueva, probada** | R16 |
| Licencias en modo seguro | **Probada** | R15 |
| Pregunta de giros, tarjeta `flow`, `locucion_fija` | **Experimentales** (un solo uso, Lehman) | `docs/APRENDIZAJES_PILOTOS.md` |

## 3. Simplificación
- **CLAUDE.md:** de 87 a 41 líneas; una sola jerarquía (CLAUDE > PRODUCCION > prompt de arranque > manuales). El orden lineal estaba descrito en 3 sitios: ahora solo en PRODUCCION.
- **Contradicciones resueltas:** reparto de pantalla bloqueante (CLAUDE/PRODUCCION) frente a indicadores (perfil editorial) → un perfil por defecto + `estricto`; «cartel de marca al principio y al final» (PRODUCCION) frente a «cero tarjetas de marca» (CLAUDE) → solo la intro del canal; «rama main» en el prompt; línea editorial única conservadora frente a canal generalista → ver condición 2; SEO con hashtags de Guerra Civil → relevantes al tema.
- **Perfiles:** de 4 (`archivo`, `contrafactual`, `mixto`, `editorial`) a 2 (`editorial` por defecto y `estricto`); los nombres antiguos siguen funcionando.
- **Archivado:** `docs/archivo/` (PROMPT_3_EXPERTOS, PROMPT_RESCATE_VIDEO —ya fusionados en el prompt vigente—, BIBLIA_VISUAL_cortes y los 4 documentos de Ej15), `docs/historial/` (3 historiales), `fabrica/experimental/` (3 scripts de Ej13/pruebas de vídeo), `.github/workflows_archivo/` (3 workflows puntuales). Fuera de git: `__pycache__`.
- **Recuperado:** el checklist de publicación íntegro, el procedimiento de voces (ahora en PRODUCCION), las reglas de imagen IA (ahora en WEAVE_LOTES), el Maestro v20 como manual de referencia (con aviso de que no manda). `DOCUMENTO_MAESTRO` queda de 1232 líneas: no se reescribió.
- **Workflows:** `fabrica` solo manual (antes arrancaba solo con cualquier push a `jobs/*/job.json`, contrario al «un render»); nuevo `regresion`.
- **Recursos permanentes:** política y puerta de código en `docs/RECURSOS.md` y `puertas.py`.

## 4. Validación conjunta (una sola ejecución en Actions)
Workflow `regresion` (batería offline + casting real de `ej15c`): **batería 17/18 (0 fallos bloqueantes; 1 aviso) e integración 5/5.** Informe: rama `out-regresion-candidata-ej16`.
- **Pendientes registrados:**
  1. *Media* — `main` no tiene la candidata: hay que integrarla (decisión tuya) antes de producir.
  2. *Media* — Línea editorial: «conservador/centro-derecha» pasa a aplicarse solo a temas políticos/históricos contestados; el resto, sin sesgo. Contradice una lectura literal de tu orden del 2-12 y de «DocuVox es generalista». **Necesito tu confirmación.**
  3. *Baja* — 10 jobs antiguos con URLs caducadas (aviso R17): no reproducibles desde cero; sus másteres y fichas se conservan.
  4. *Baja* — Los tiempos de anclas varían hasta 0,12 s entre ejecuciones con el mismo `align.json`; la prueba admite 0,15 s. Causa sin aislar (no afecta a la sincronía audible, solo a cortes).
  5. *Baja* — No se pudieron crear etiquetas remotas (el entorno las rechaza).
  6. *Sin prueba en EJ16 (no se gastó ni se publicó)*: generación de voces/imágenes, Shorts, revisión cruzada y publicación. Se ejercitaron en episodios reales anteriores, no con la candidata.
  7. *Pendiente tuyo (de Ej15)*: cierre de las obras (4:33) y escucha de la mezcla; yo no puedo escuchar audio, solo medirlo.
- **No impide producir:** ninguno de los anteriores bloquea el uso de la fábrica en un documental real.

## 5. Qué decide la fábrica sola / cuándo para
Decide: estructura, ritmo, recursos entre fuentes permitidas (archivo antes que IA), tipo de tarjeta y grafismo, música, casting, perfil de pantalla, correcciones y reintentos técnicos. Para y pregunta solo ante: gasto de pago nuevo (clips de vídeo IA), decisión irreversible no autorizada, dato histórico dudoso sin fuente, licencia no clara, orden expresa de no publicar.

## 6. Condiciones del dictamen APTA
1. Integrar `candidata-ej16` en `main` (o producir sobre la rama) con tu aprobación; hasta entonces `main` sigue siendo la versión anterior.
2. Confirmar o corregir el alcance de la línea editorial (pendiente 2).
3. El primer episodio completo trata las cuotas del perfil editorial como **medición**: se anotan en el historial para validarlas (o reemplazarlas) con datos.
