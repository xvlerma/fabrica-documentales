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
   detecte este caso, acepte un caso correcto y corra en la ruta habitual antes del render completo. Hoy: **no operativo**.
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

## Estado del roadmap tras EJ20-C
| Subfase | Estado | Pendiente |
|---|---|---|
| 0.1 Auditoría y diagnóstico | Demostrado en EJ20 | — |
| 0.2 Reconstrucción técnica | Corregido en EJ20-C, pendiente de generalizar (lecturas, divisor, ficha) | Control de encuadre de rótulos (decisión 1) |
| 0.3 Pilotos editoriales y audiovisuales | Parcial | Criterio de escucha de escenas decisivas (decisión 2) |
| 0.4 Consolidación y simplificación | Demostrado previamente y vigente | — |
| 0.5 Investigación e innovación | Sin ocasión de prueba en EJ20 | — |
| 0.6 Rendimiento, tokens y coste | Parcial | Medir tokens; ensayo local con voz alineada (el proporcional no vio 3 fallos de lectura) |
| 0.7 Dirección de arte y diseño | Corregido en EJ20-C, pendiente de generalizar | Prevención del rótulo fuera de pantalla (decisión 1) |
| 0.8 Guion, narrativa, retención | Pendiente de audiencia | Medición a 48 h y 7 días cuando se publique |
| 0.9 Modelo operativo y direcciones | Demostrado en EJ20 | Casting de voz alterna con aprobación (decisión 3) |
| 0.10 Validación e integración | Demostrado previamente y vigente (cierre EJ17) | — |
| 0.11 Documental completo de referencia | **Aprobada por Joaquín: EJ20-C es el documental modelo** | — |

## Otros pendientes abiertos
- Música «Echoes» (Mixkit) sin copia en el repositorio: depende de la URL de Mixkit y no se puede previsualizar en local.
- El motor no renderiza fragmentos de vídeo sueltos para previsualizar antes del render completo.
- Los puntos aún vigentes de `docs/PENDIENTES_EJ18.md` (contraste de temas, jobs antiguos con URLs temporales, jitter de sincronía).
