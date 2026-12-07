# EJ20-C · Calvo Sotelo · render correctivo (7-12-2026)

- Motivo (`permitir_rerender`): render correctivo autorizado por Joaquín en la orden EJ20-C (correcciones de montaje, sonido, segunda voz y línea editorial).
- El máster EJ20-B queda intacto en la rama `out-calvosotelo-ej20b` (run 47707858560, sha256 c77aea1f3ffe89da…).
- Casting previo: run 47728327340 (178 planos, 20 hojas `cast_NN.jpg` revisadas). Revisión global OK, huella abf476861dd0….
- Regresión: 24/25 (R24 y R25 nuevas pasan; R17 es aviso preexistente de jobs antiguos).

## Resultado (run 47728864065)
- MP4 20:08, HEVC 1080p + AAC estéreo, −16,2 LUFS, −1,1 dBTP, 105 MB, sha256 7b242abe0881bce7…, entrega OK, PUBLICAR: SÍ, 7 capítulos, .srt 304 bloques sin etiquetas.
- Caché: 39 planos reutilizados por clave idéntica, 139 regenerados (cambio de tiempos o contenido).
- Comprobado en el MP4: línea central de los dos versus hasta la fila 1079; cita de José Díaz 10,9 s en pantalla y literal; ficha de la carta de Franco 8 s; dos disparos (picos −5 y −1 dBFS) y 2,5 s de silencio digital antes de «Después, silencio» (10:18), sin música desde 10:08.
- Las 14 hojas `sincronia_NN.jpg` revisadas: sin planos que contradigan la frase.
- Coste EJ20-C: ElevenLabs 5.323 créditos (acumulado 20.295 de 35.000); Weave imágenes 8 (acumulado 102 de 300); clips 0 de 150.

## Cierre editorial (7-12-2026, decisión de Joaquín)
- **Aprobado** como documental modelo de DocuVox; subfase 0.11 aceptada. Máster: ejecución 47728864065, sha256 7b242abe0881bce7777b82c008d592924c484b9681427370abfdec70b9f9c2c0, rama protegida `out-calvosotelo-ej20c-aprobado` (commit f70e93d). Encargo de solo registro: sin reedición, voces, render ni publicación.
- Defecto que escapó al control previo: rótulo del mapa cortado a 10:25 (plano 95). Caso de regresión: `tests/casos/ej20c_rotulo_mapa_borde.json`.
- Sonido: los disparos de 10:14 no funcionaron en la escucha (poca presencia, pausa corta) aunque la medición era correcta.
- Voz alterna: Francesca Dari descartada; la próxima elección requiere muestras y confirmación de Joaquín.
- Las tres decisiones y el estado del roadmap rigen desde `docs/PENDIENTES.md`.
