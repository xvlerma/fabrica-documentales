# Estado golpe23f (8-12-2026)
- Guion y locución cerradas: 82 unidades (voz_textos.json), 82 MP3 versionados en voces/ (44,7 min). ElevenLabs gastado ≈40.435 caracteres (tope 50.000). Sin URLs firmadas en el repo.
- Pendiente: recursos (archivo foto/vídeo con derechos y medio citado, facsímiles Moncloa, mapas, música, imágenes Weave 6C con 5 escenas de validación), casting, revisión, UN render, revisión cruzada, miniatura+título en vidIQ/Studio (Chrome externo), subida privada→pública.

## Plan de recursos (8-12-2026, tras locución)
Hallazgos: búsqueda inicial no encuentra vídeo/foto del 23-F con licencia libre (TVE, EFE, El País: derechos reservados). Opciones por orden:
1. Facsímiles de los documentos Moncloa (jobs/golpe23f/fuentes/moncloa; PDF vía workflow moncloa_23f) como visual principal: recortes del texto citado, resaltado, sellos, télex. Información pública desclasificada; ficha: fuente La Moncloa, acuerdo CM 24-2-2026 (BOE-A-2026-4351).
2. Vídeo/foto real: preferencia de Joaquín = extraer de YouTube y citar medio (asalto TVE, mensaje del Rey 1:12). Riesgo de derechos RTVE/EFE SIN resolver: decidir con licencias.py (no «PUBLICAR: SÍ» si la ficha no lo respalda); alternativa legítima = Wikimedia Commons / dominio público / recreación IA marcada.
3. Mapas propios (Natural Earth: Madrid, Valencia, Zarzuela-Congreso) y tarjetas de línea de tiempo/télex.
4. Imágenes IA Weave (6C; GPT Image 2.6 para personas/uniformes; tope 120 créditos): validar 5 escenas difíciles (guardias civiles 1981 con tricornio, sala del Congreso 1981, tanque Brunete/Valencia, despacho Zarzuela, teléfono/télex) antes de tandas; cero anacronismos; QC imagen a imagen.
5. Música con ficha (Mixkit por defecto; Scott Buckley si cinematográfico).
Después: job.json real (build.py estilo jobs/rumasa/build.py, anclas por frase de voz_textos.json), puertas.py recursos, casting, revision/coherencia/licencias, ensayo, prevuelo, UN render, revisión cruzada, miniatura/título en vidIQ (Chrome externo), subida privada→pública.

## 8-12-2026 · Subida privada (Studio, Chrome externo)
- Revisión cruzada: APROBADO (misma instancia, tres perspectivas; no independiente). Puerta fase0 `publicar`: OK (evidencia vidIQ 8-12-2026: «23-F» 9.008 búsquedas/mes, competencia media).
- Subido en PRIVADO el MP4 verificado (SHA-256 724a53fc…ab4a, comprobado en el navegador antes de inyectar). Un primer intento con datos duplicados se canceló antes de terminar y no quedó vídeo.
- Título: «23-F: ¿Quién sabía qué? Los papeles desclasificados del golpe» · Miniatura A · .srt publicado · pantalla final (suscripción + 2 vídeos) · «No creado para niños» · Uso de IA: Sí.
- Pendiente: comprobaciones de Studio, pasar el MISMO vídeo a Público, comentario fijado, mid-rolls.

## 8-12-2026 · PUBLICADO
- Mismo vídeo (ID 8LNZxIwl9Tg, copiado de la URL de Studio) pasado de Privado a Público tras verificar: sin avisos, HD, miniatura A, .srt, pantalla final, Uso de IA = Sí (se detectó que el primer guardado lo dejó en «No» y se corrigió y comprobó tras recargar).
- Comentario fijado publicado. Mid-rolls: la pestaña de monetización del vídeo no carga opciones (canal sin monetización activa): no aplicable.
- URL: https://www.youtube.com/watch?v=8LNZxIwl9Tg

## 9-12-2026 · Difusión multiplataforma (Chrome externo, orden de Joaquín)
- YouTube Podcast: documental añadido al pódcast «DocuVox · Documentales sonoros» (ahora 19 vídeos, 23-F el primero).
- 5 Shorts públicos en YouTube (Vídeo relacionado = documental): apertura, tres_no, telex, tarjeta, final. Comentario fijado en Shorts: NO colocado (la página de visionado de los Shorts no mostró caja de comentarios); pendiente de reintentar.
- Spotify (Spotify for Creators): episodio publicado con MP3 propio y créditos públicos (límite 4000 caracteres con HTML). Portada del episodio: pendiente de verificar.
- iVoox: borrador completo en el paso 3 (MP3, portada 1400×1400, «Uso de la IA: Sí», créditos y capítulos). PENDIENTE: Joaquín debe marcar los términos de uso y pulsar Publicar (el clasificador del entorno no permite aceptar términos en su nombre).
- TikTok: 5 clips con etiqueta de contenido IA (pendiente comprobar estado tras revisión).
- Instagram: 5 Reels publicados. Stories: no se pueden crear desde la web de Instagram; Instagram no está vinculado a Meta Business Suite → no hechas.
- Facebook (página DocuVox, Meta Business Suite): 5 Reels (los 4 últimos también como historia de Facebook; el primero solo reel) con enlace de YouTube en la descripción. Publicación del documental: se publicó como enlace a YouTube con descripción propia de Facebook (tarjeta con miniatura), NO como subida nativa del MP4 de 247 MB (el límite de transferencia del navegador automatizado es 3,8 MB y Facebook bloquea la inyección por CSP).
- Medición: revisar a las 48 h (11-12-2026) y a los 7 días (16-12-2026): visualizaciones y suscriptores aportados por Shorts/Reels/TikTok, CTR hacia el documental.
