# Plan de producción · «García Lorca: ¿quién ordenó matarlo?» (13-12-2026)
Guion v2 (`guion.md`, 9 bloques), verificación en `verificacion.md`, origen del tema y desviaciones de la adenda en `SELECCION.md`.

## Cinco decisiones editoriales (Carta Editorial)
1. **Pregunta única:** ¿quién ordenó matar a García Lorca? Se plantea en la apertura y se responde en el cierre separando lo documentado, lo atribuido y lo que no se sabe.
2. **Ángulo:** la cadena de decisiones hora a hora en Granada (detención → Gobierno Civil → Víznar), con quién sostiene cada explicación y con qué fuente.
3. **Tesis provisional (valoración editorial, marcada como tal):** la cadena local (Ruiz Alonso → Gobierno Civil/Valdés → fuerzas a sus órdenes) basta para explicar el crimen; el motivo sigue debatido.
4. **Mejor argumento contrario:** la tesis de Caballero/Góngora (orden de Velasco Simarro y venganza de la familia Roldán) y la del encargo desde Sevilla (Gibson); se exponen con su mejor versión y su límite.
5. **Conclusión sobria:** no se inventa un culpable único; se distingue hecho, testimonio, interpretación, valoración y dato discutido. «Dadle café» y la fecha de la muerte, siempre atribuidos.

## Qué entiende o descubre el espectador (por bloque)
| Bloque | Entiende / siente | Qué aporta la imagen que la voz no da |
|---|---|---|
| 0 Apertura | Un crimen sin firmante; la pregunta | Retrato con rótulo (nombre y fechas), cielo/Granada de 1936 sin imagen gráfica |
| 1 Granada, una isla | Por qué Granada era una trampa | Mapa del frente en agosto del 36 con Granada cercada |
| 2 El refugio | La paradoja del falangista amigo | Casa Rosales en plano de la ciudad; retratos rotulados |
| 3 Dos días | Quién pudo decidir; el giro de la llamada a Sevilla | Plano del Gobierno Civil; tarjeta de lectura de la denuncia perdida |
| 4 Víznar | La madrugada, sin morbo | Mapa Granada–Víznar–Alfacar; paisaje del barranco |
| 5 Cuatro explicaciones | Cuatro tesis comparadas con la misma vara | Tarjeta «versus» con quién la sostiene y su límite |
| 6 Quién investigó | Cómo se supo y cuándo se ocultó | Portadas de libros (Brenan, Gibson), informe de 1965 |
| 7 La tumba | Por qué sigue sin aparecer | Mapa de excavaciones 2009 y 2013-16 |
| 8 Cierre | Lo documentado / atribuido / ignorado | Tarjeta de tres columnas; CTA con Calvo Sotelo en pantalla |

## Plan de tiempo
Voz ≈ 13,6 min (12.398 car. a 911 car./min) + pausas, respiros y aperturas de capítulo ≈ 17 min total. Rango declarado 16-19. Voz lenta (público 65+), rótulos grandes (TV 61,5 %), un plano nuevo cada 8-15 s, ninguno fijo > 15 s.

## Imagen
Prioridad: archivo real con ficha (Commons, BNE/Hemeroteca, Europeana, Archivo Municipal de Granada, Memoria de Madrid) > mapas y tarjetas propias > recreaciones IA identificadas (GPT Image en Weave, 16:9, sin anacronismos, sin violencia gráfica ni armas apuntando en los primeros 30 s). Prohibido material de «La bola negra». Sin repetición consecutiva.

## Voz
Pepe García (narrador). Lecturas de documentos como tarjetas rotuladas con la misma voz hasta que Joaquín confirme una segunda voz.

## Música y sonido
Dominio público/CC0: Albéniz (Granada/Rondeña/Leyenda), Granados, Falla si hay grabación libre; Mixkit como apoyo. Ducking activo; efectos con ficha (viento, pasos, campanas lejanas, imprenta). Sin escucha humana disponible: la mezcla queda «solo medida» y se declara así.

## Avisos de Joaquín para el montaje (13-12-2026) — obligatorios
1. **Sin efecto «metralleta».** El último documental (Largo Caballero) salió sin pausas entre pasajes. Aquí el locutor respira: `pause_stretch: 1.0` (no comprimir pausas); pausa perceptible (`gap` ≈ 2,0 s) tras cada pregunta de bloque («Primera pregunta…», «Cuarta pregunta…»), cada cita fuerte y cada revelación (denuncia perdida, «Dadle café», informe de 1965, «Mataron a un poeta sin juicio»); respiros `M` de 2-4 s sin voz tras explicaciones densas (Gobierno Civil/Valdés/Velasco; las cuatro explicaciones); apertura de capítulo con `lead` 3 s. Se parte cada MP3 por párrafos con `fabrica/cortes.py` y el ensayo debe mostrar los gaps efectivos antes del casting. Referencia: `docs/PRODUCCION.md` «Plan de tiempo audiovisual».
2. **Recordatorio de suscripción a mitad de vídeo** (decisión 11-12-2026, `docs/PRODUCCION.md` «Recordatorio de suscripción»): activar `"recordatorio_suscripcion": true` en el job (larga hacia el 15-25 % del metraje en un giro/respiro, corta al cierre; nunca tras unidad clave ni sobre tarjeta/rótulo). Clips en `assets/recordatorio/larga.mov` y `corta.mov`. Falta el audio de locución con la voz del narrador (`assets/recordatorio/larga.mp3`/`corta.mp3` o `jobs/lorca/voces/recordatorio_*.mp3`): sin él el render bloquea; son ≈100 caracteres de Pepe García (no existe todavía en el repo para este job). Comprobar con `prevuelo.py recordatorio jobs/lorca`. Largo Caballero NO lo llevó: error a no repetir.
3. **No empezar el montaje hasta tener Weave** (orden de Joaquín 13-12 06:16).

## Pausas de locución (decisión de Joaquín 13-12 07:05): opción 1, sin regenerar voz
Diagnóstico: unidades de voz largas (82–119 s, 7–10 párrafos) ⇒ efecto metralleta. Regla: hueco en cada punto y cambio de párrafo.
- Entre párrafos: partir con `jobs/lorca/cortes_voz.json` (generado con `fabrica/cortes.py`) e insertar ≥1,5 s de hueco (2,0 s tras pregunta, revelación o cita fuerte); `pause_stretch: 1.0`.
- 70 tramos de 76 párrafos; 6 fronteras sin silencio claro (unidad 2: párrafos 1-2, 3-4, 7-8; u1 4-5; u5 3-4; u7 7-8): ahí el hueco se mete con la unidad `M` o con la alineación whisper del casting.
- Entre frases (puntos) dentro de un párrafo: cortar en silencios ≥0,3 s detectados y estirarlos hasta ~0,7 s (nunca partir una palabra).
- Pendiente de decidir solo si el resultado a oído sigue siendo metralleta: regenerar por párrafo (≈6.200 créditos).
