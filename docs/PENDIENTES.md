# Pendientes y decisiones vigentes de la fábrica (léase al iniciar cada episodio)

Registro único de lo que sigue abierto y de las decisiones del creador que se aplican en los próximos episodios.
Historial anterior: `docs/PENDIENTES_EJ18.md`. Detalle del cierre de EJ20-C: `docs/historial/EJ20C_CALVOSOTELO_RENDER.md`.

## Documental modelo
- **0.11 · Aprobada por Joaquín (7-12-2026): EJ20-C es el documental modelo.** «4 días antes de la Guerra Civil: el asesinato de
  Calvo Sotelo», máster de la ejecución 47728864065, sha256 `7b242abe0881bce7777b82c008d592924c484b9681427370abfdec70b9f9c2c0`,
  rama protegida `out-calvosotelo-ej20c-aprobado` (commit f70e93d). No se reedita, no se regenera, no se rerenderiza; publicar
  sigue requiriendo orden expresa.

## Decisiones de EJ20-C que rigen el siguiente episodio
1. **Rótulo de mapa fuera de pantalla · defecto técnico que escapó al control previo al render.** En el máster (10:25, plano 95,
   tarjeta `plano`) la etiqueta del extremo derecho, «Hacia el cementerio del Este» (x = 0,985), queda cortada. La revisión aprobó
   el montaje; lo detectó Joaquín en el máster. **Pendiente de prevención (técnico y arte):** comprobar en la salida real del motor
   que texto y fondo de cada etiqueta quedan dentro del área visible durante toda la animación, también en puntos cercanos a los
   bordes. Caso de regresión conservado: `tests/casos/ej20c_rotulo_mapa_borde.json`. El control solo se declara operativo cuando
   detecte este caso, acepte un caso correcto y corra en la ruta habitual antes del render completo. Hoy: **operativo desde EJ22** (`fabrica/encuadre.py`, enganchado a `revision.py` y `ensayo.py`; arreglo de `cards.put`, anclajes `rm`/`rt`; prueba R39 con este caso). Sigue siendo cierto que no prueba legibilidad ni estética: revisar hojas de casting.
   Mientras tanto, revisar a mano los rótulos de mapas y planos cerca de los bordes en las hojas de casting.
2. **Escena decisiva · criterio de dirección sonora.** En la escucha de Joaquín (10:14) los dos disparos apenas se reconocían como
   tales, tenían poca presencia y la pausa fue demasiado breve para el peso del asesinato. La medición (dos eventos + silencio) no
   garantizó el efecto. **Aprendizaje:** en una escena decisiva, revisar el fragmento ya mezclado, a volumen normal de visionado,
   con la narración anterior y posterior: ¿se reconoce el efecto?, ¿destaca lo suficiente?, ¿la pausa deja asimilar el hecho? Si
   solo hay mediciones, registrar el resultado técnico y dejar la valoración perceptiva como **pendiente**, nunca aprobada. La
   duración de la pausa se decide en cada escena.
3. **Segunda voz · casting que requiere aprobación de Joaquín.** Se mantiene repartir el peso narrativo entre dos voces cuando
   favorezca la historia; Pepe García (`7LgubCiTdepr3xQCpZtv`) sigue como narrador principal de referencia. Francesca Dari queda
   **descartada para el segundo papel** (tenue, poca fuerza). En el próximo documental con dos narradores: muestras breves de las
   candidatas leyendo el mismo pasaje sustantivo, junto a una entrada de Pepe, con una mezcla representativa, para juzgar
   presencia, naturalidad, contraste y continuidad en el relevo. **No generar bloques completos de la voz alterna sin la
   confirmación de Joaquín.** No usar una subida general de volumen como sustituto del casting.

## Estado del roadmap
Se mantiene en un único sitio: `docs/ROADMAP_MAESTRO.md` (línea **Estado** de cada subfase). Tras EJ20-C: 0.11 aceptada por
Joaquín; encuadre de rótulos pendiente en 0.2/0.7; aprendizaje de escucha en 0.8 (sonido); elección de voz alterna pendiente
de Joaquín en 0.8 (voces).

## Otros pendientes abiertos
- Música «Echoes» (Mixkit) sin copia en el repositorio: depende de la URL de Mixkit y no se puede previsualizar en local.
- El motor no renderiza fragmentos de vídeo sueltos para previsualizar antes del render completo.
- Calvo Sotelo PUBLICADO (7-12-2026 11:56, https://youtu.be/EyPx38vy68o). Mediciones de Fase 1: 48 h el 9-12, 7 días el 14-12, 28 días el 4-1-2027. Sin hacer (fuera de la orden): pantalla final, listas, comentario fijado, Shorts, pódcast y otras plataformas. Pendiente técnico: que la fábrica localice por código un vídeo ya subido (registro `publicacion/youtube.json`) antes de cualquier transferencia.
- **Entregas privadas (7-12-2026):** Octubre de 1934 (`S2UaMzpT0U0`) y reedición de Cortés (`PaxfpwLWxx4`) subidas PRIVADAS, sin programar; la Cortés antigua (`IoV-Rn8qoTs`) sigue pública e intacta. Faltan pantalla final, listas, comentario fijado, Shorts y plataformas. Estreno, visibilidad pública y transición de la antigua: orden de Joaquín. Detalle y plan: `docs/historial/ENTREGA_PRIVADA_OCTUBRE1934_CORTES_REED.md`.
- Los puntos aún vigentes de `docs/PENDIENTES_EJ18.md` (contraste de temas, jobs antiguos con URLs temporales, jitter de sincronía).
