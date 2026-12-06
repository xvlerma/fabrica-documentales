# EJ20-B · «4 días antes de la Guerra Civil: el asesinato de Calvo Sotelo» · informe de producción

6-12-2026 · job `jobs/calvosotelo` · producción continuada desde el dictamen EJ20-A.3 · publicación pendiente de orden expresa de Joaquín.

## Entrega
- Máster: rama `out-calvosotelo` (render 2, ejecución 47707858560) · `calvosotelo.mp4` 107.527.882 bytes · sha256 c77aea1f3ffe89da… · 20:42 · −16,1 LUFS · PUBLICAR: SÍ. Las fichas salen con nombre (comprobado en el MP4) y las 14 hojas de sincronía están revisadas.
- Título recomendado: **4 días antes de la Guerra Civil: el asesinato de Calvo Sotelo** (alternativa B: «La noche que mataron a Calvo Sotelo: el crimen que precipitó la Guerra Civil»).
- Miniatura principal **D**: «CALVO SOTELO» + caja «ASESINADO POR UN SOCIALISTA», escena IA a color (portal de Velázquez, guardias de Asalto, sin rostros). Sin etiqueta DOCUMENTAL por orden expresa de Joaquín (22:29). Respaldo: disparó Luis Cuenca, militante socialista (P55). Se rechazó «Asesinado por el PSOE»: el documental (Villa García) sostiene que la dirección socialista no ordenó el crimen.
- Variantes para test A/B de Studio: A «SE LO LLEVÓ LA POLICÍA · 13-7-1936» y C «LO MATÓ UN SOCIALISTA · 13-7-1936» (con etiqueta DOCUMENTAL; reglas duras OK).

## Incidencia: segundo render
El render 1 (ejecución 47701792079, sha cf03fe2e…, 20:42, PUBLICAR: SÍ) era válido técnicamente, pero la revisión de las 14 hojas `sincronia_NN.jpg` detectó que las 9 tarjetas «ficha» salían **sin nombre** y el cargo largo se salía del cuadro. Causa: regresión propia introducida durante EJ20-B en `cards.f_ficha_v3` (una sustitución pensada para `f_plano` cayó en la función equivocada). La regresión de la fábrica (23 pruebas) no la cubría. Corrección en `cards.py` (fallback correcto y cargo partido en líneas) y comillas duplicadas en dos citas. Segundo render con `"permitir_rerender"` y motivo en `job.json`.
Lección reutilizable: un cambio en `cards.py` exige renderizar en local una tarjeta de cada tipo afectado antes del casting (se añadirá a la regresión).

## Controles
- Ensayo local: listo (0 bloqueos) · `puertas.py`: recursos, casting y revisión vigentes.
- Hojas `cast_NN.jpg`: abiertas las 22 del casting 1 y corregidos 4 defectos (mitin donde la voz dice «la Cámara», imagen de redacción bajo la lectura de Gil-Robles, retratos repetidos, respiro con imagen ya vista).
- `revision.py` global: OK (178 planos). Reparto: archivo 23 %, movimiento 38 %, metraje 0 %, grafismo 6 %, tarjetas 29 %, citas 8 % (indicadores editoriales, no bloqueantes en el perfil editorial).
- Rótulos: 10, todos con evidencia de ficha (`rotulos_evidencia.json`). `identidad.py`: OK. `coherencia.py`: sin búsquedas automáticas (todos los planos elegidos a mano).
- Licencias: PUBLICAR: SÍ, 0 bloqueos, 0 avisos; 5 créditos públicos (UCM CC BY 4.0; Commons CC BY / BY-SA con autor). Sin mención a voces sintéticas.
- Audio técnico render 1: −16,1 LUFS, LRA 4,2, pico −1,0 dBTP. Música presente 98 %, −10,5 dB bajo la voz, ducking activo, 9 respiros (27,6 s).
- Sincronía: revisadas las 14 hojas del render 1 (defecto de fichas). En el render 2 se han comprobado los 10 fotogramas de tarjeta afectados y las hojas. Queda un detalle estético menor: la línea decorativa de la ficha roza la base del nombre.
- Alcance real: no hay escucha humana. La mezcla y la interpretación de la voz requieren la escucha de Joaquín.

## Presupuesto y consumo
| Partida | Aprobado | Consumido |
|---|---|---|
| ElevenLabs (voz) | ~35.000 créditos | 14.972 (30 locuciones, 0 regeneraciones) |
| Weave imágenes | 300 créditos | 94 (47 generaciones GPT Image 2.6, incluidas las regeneradas tras cuarentena) |
| Weave clips de apertura | 150 créditos | 0 (no se usaron: el plano de 1930 y el portal resolvieron la apertura sin coste) |
| Renders | 1 | 2 (el segundo por defecto propio) |
| Castings | — | 5 en Actions (cada uno ~6 min) |

Intervenciones humanas: 1 (cambio de miniatura). Tiempos: casting ~6 min, render + montaje ~40 min por render.

## Duración, capítulos y versión
20:42 con intro · 6 capítulos (0:00 Introducción · 2:02 El hombre al que más temían · 4:22 Veintisiete días antes · 7:23 Domingo, 12 de julio · 11:38 Dos entierros · 14:17 El avión que ya volaba · 17:42 Lo que cambió aquella noche) · HEVC 1080p, AAC estéreo.
Duración menor que los 26 min del dictamen A.3: la locución definitiva salió en 15,4 min de narración.

## Pantalla final, transición y Short
- Pantalla final: últimos 20 s sobre «En DocuVox estamos reconstruyendo…»; enlazar «El oro de Moscú» (la voz lo anuncia: «sacar el oro del Banco de España. Esa historia te espera aquí») y «El pucherazo del 36» (citado en el capítulo 1).
- Short candidato: 7:23-8:40 (Castillo → Pontejos → «Y alguien sugiere a quién»), gancho «Dos asesinatos en una noche», cierre con pregunta «¿Causa o pistoletazo de salida?».

## Decisiones reutilizables
1. Tarjeta `plano` sobre plano histórico real (Madrid 1930) para recorridos urbanos, con trazado discontinuo «según testimonios».
2. Archivo local con ficha al lado (`archivo/img/<x>.json`) entra en licencias, créditos, reparto de pantalla y repeticiones (motor y `revision.py`).
3. Lecturas parlamentarias con tarjeta y voz distinta, rotuladas «lectura actual del Diario de Sesiones».
4. Contraste de miniaturas medido a resolución real (excluyendo el texto y su borde).

## Comparaciones de audiencia preparadas
A las 48 h, 7 y 28 días: CTR y retención a 30 s frente a «Octubre de 1934» y «El pucherazo del 36» (mismo periodo); test A/B D/A/C con el veredicto de Studio por tiempo de visualización; suscriptores ganados por cada 1.000 visualizaciones.
