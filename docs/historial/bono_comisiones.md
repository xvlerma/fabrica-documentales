# bono_comisiones — historial

- 9-12-2026: v1 renderizada (18:47). Sin subir, programar ni publicar.
- 10-12-2026: Joaquín pide reescribir el guion (ráfaga inicial de clips, avisos legales concentrados al final, tono de ridiculizar el «Bono el honrado» con sus propias palabras frente a hechos documentados, menos imagen IA repetida, más documentos con zoom).
- 10-12-2026: v2 construida reutilizando voces (v21 regrabada: el BOE publica el 5-10-2024 una resolución del 2-8-2024) y clips; 31 imágenes IA nuevas (62 créditos Weave) para sustituir repeticiones.
- 10-12-2026: SEGUNDO RENDER autorizado (`permitir_rerender`): v1 ya renderizada; el guion v2 cambia ritmo, orden y 31 imágenes. Único render adicional.
- 10-12-2026: TERCER RENDER autorizado (`permitir_rerender`) por Joaquín: El Confidencial (Olmo, 10-12-2026) publica las facturas de Joasa 2012 («escanear, datar, fechar»). Se añade apertura con las facturas (v22), bloque central (v23) y aviso legal final (v24); IBAN tapado en las imágenes. Imágenes de las facturas: cita informativa con atribución a El Confidencial (marca de agua conservada).

## 10-12-2026 · Orden de publicación (v3)
- Joaquín ordena «Publica todo normal» (15:10) tras ser informado de que `licencias_estado.txt` dice `PUBLICAR: NO` (3 imágenes de facturas de El Confidencial, fotograma RTVE y foto de prensa de la miniatura sin licencia registrada). Asume el riesgo de reclamación; las fichas quedan como cita informativa con medio, fecha y URL. La puerta de licencias NO se ha falsificado: queda anotado como excepción decidida por el propietario.
- Comprobaciones hechas: 13 hojas `sincronia_NN.jpg` abiertas (coherentes; único defecto menor: rótulo de Enrique Morales solapado con el subtítulo incrustado del vídeo de The Objective). No se ejecutó `revision_cruzada.py` ni hubo escucha humana de la mezcla.
- Título final: «José Bono: ¿cobró comisiones? Facturas de «escanear», según El Confidencial | Documental completo». Miniatura: «Las comisiones de / JOSÉ BONO / EL HONRADO / Honrado, hasta que se demuestre lo contrario». Vídeo YouTube id cFyDCnT-dxY.

## 10-12-2026 · Publicación ejecutada (orden «Publica todo normal»)
- YouTube: documental público (id `cFyDCnT-dxY`), subtítulos es-ES publicados, miniatura final, comentario fijado.
- 5 Shorts recortados del render v3 (0 renders, 0 voces nuevas; `jobs/bono_comisiones/shorts.json`): facturas `We9d3Mib8Os`, consultoria `5OtX89AkIp4`, cajas `bekGK5vHm3s`, agenda `LnyqBFuWg4Q`, defensa `tMj1SyvtYWY`. Todos con «Vídeo relacionado» = documental, comentario fijado, IA «Sí», públicos (publicados sin esperar el final de la comprobación de derechos: «Publicar de todas formas»).
- Spotify for Creators: episodio publicado (MP3 del documental). iVoox: audio creado por URL (en procesamiento); el formulario de iVoox no tiene campo «Uso de IA», la descripción lo declara en créditos; la portada 1400×1400 no se adjuntó (usa la del programa).
- TikTok: NO publicado. TikTok Studio bloquea `fetch` a raw.githubusercontent.com (CSP), los MP3/MP4 están en la rama `out-bono_shorts` (`*_tt.mp4`); hace falta subirlos desde el disco.
- Pendiente: YouTube Podcast, mid-rolls (≥8 min), pantalla final/tarjetas, medición a 48 h y 7 días; `revision_cruzada.py` y escucha de la mezcla siguen sin hacerse; licencias aceptadas bajo riesgo de Joaquín.
