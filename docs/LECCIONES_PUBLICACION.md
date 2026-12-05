# Lecciones de publicación (episodio La Leyenda Negra, 3-12-2026)
Recetas que funcionaron y errores a evitar. Todo por el Chrome externo (claude-in-chrome).

## Declaración de IA (norma: decir la verdad)
- Las plataformas preguntan si hay contenido generado por IA. DocuVox usa voz sintética e imágenes IA: se declara SIEMPRE con veracidad (TikTok: «Contenido generado por IA» ACTIVADO; YouTube: contenido alterado/sintético si hay imágenes realistas; iVoox: «Sí» si hay campo). Nunca marcar «No»: es falso e incumple las normas de las plataformas.
- Esto es independiente de los créditos públicos, que no mencionan voces sintéticas ni ElevenLabs.

## TikTok
- `https://www.tiktok.com/tiktokstudio/upload`; esperar ~6 s; `find` «hidden file input for video upload» y `file_upload` (origin https://www.tiktok.com). Límite 3,8 MB por llamada: usar `<id>_tt_720.mp4`. El `fetch` desde la página falla por CSP.
- Descripción: triple_click en el campo, ctrl+a, `type` con hashtags (teclado). Ajustes: «Mostrar más» → conmutador «Contenido generado por IA» ON → Publicar. El ref del input cambia en cada carga: repetir `find`.
- Verificar en Publicaciones que el Short aparece.

## iVoox
- El archivo desde el PC da «tamaño demasiado grande»: usar «Audio desde una URL» con la URL raw de GitHub (rama `audio-<id>`).
- Los desplegables ignoran valores puestos por JS: usar clics reales. La portada 1400×1400 se carga en su propio input (no el del avatar).
- No hay campo «Uso de la IA» en este formulario. Casilla de términos, captcha y ENVIAR: los puede bloquear el sistema de seguridad o requerir al usuario; dejar todo listo y avisar.

## Spotify for Creators
- Se publica desde `https://creators.spotify.com/pod/show/0ljuy4XAHcWJft9Ts6ZAKd/episode/wizard` con el MP3 propio. El editor rico ignora la entrada programática: usar el conmutador HTML.

## YouTube
- «Vídeo relacionado» de cada Short = documental (el selector cambia de orden por Short; esperar a que procese; si da error, 2-3 min y recargar). Enlace en descripción y comentario fijado con el enlace.
- Pantalla final con 2 vídeos + suscribirse: hay un workaround, ver historial.
- Subtítulos .srt y pulsar Publicar en el editor. ID del vídeo copiado del href de Studio.

## Fábrica / GitHub Actions
- El workflow debe conservar en la rama `out-<id>` las marcas ocultas de puertas (`.casting_ok`) y copiar con `cp -a $GITHUB_WORKSPACE/$O/. .`.
- Comprobar que las URLs de voz no han caducado antes de lanzar casting o render; si caducan, renovarlas (cuesta rondas de casting).
- Planear ≥4 rondas de ajuste de repeticiones antes del render único; usar `permitir_rerender` solo con motivo anotado.

## Debilidades detectadas (corregir en el siguiente)
- Capítulos aproximados: calcularlos del .srt, no a ojo.
- Algunos planos flojos: coherencia imagen-locución más estricta en el casting.
- Pico de audio -0,5 dBFS: limitar a -1 dBFS.
- Shorts de más de 60 s: mantener ≤60 s.

## Subida a Studio sin file_upload (validado 4-12-2026, «cortes»)
- Vídeo grande: desde la pestaña de Studio, `fetch` a raw.githubusercontent por rangos de 10 MB (`Range: bytes=a-b`; el GET completo falla con «Failed to fetch»), `new File(chunks)` y `DataTransfer` sobre el input de la subida. Comprobar que el tamaño coincide.
- Subtítulos .srt: antes de pulsar «Continuar» parchear `HTMLInputElement.prototype.click` para capturar el input sin abrir el diálogo nativo; luego DataTransfer + change, y «Hecho».
- Shorts: los 5 en un solo DataTransfer; editar cada uno en /video/<id>/edit (título, descripción, NOT_MFK, ALTERED_CONTENT_YES), «Vídeo relacionado» y luego «Editar borrador» → Visibilidad → Público → Publicar.
- iVoox: «Audio desde una URL» no avanzó; el MP3 cargado por rangos en su input sí. La casilla de términos la bloquea el sistema: la marca el creador.
- Spotify for Creators puede pedir login de nuevo: lo hace el creador.

## iVoox y Spotify (4-12-2026, «cortes», publicado)
- MP3 grande: desde la pestaña de iVoox/Spotify, `fetch` COMPLETO (sin cabecera Range: aquí el Range da «Failed to fetch» por CORS) a raw.githubusercontent de la rama `pub-<id>` → `File` → DataTransfer en el input de audio. Funciona en ambas.
- iVoox: la pestaña del borrador no sobrevive; hay que rellenar y publicar en la misma sesión. Título/descripción por setter nativo + una pulsación real; portada por DataTransfer y «Recortar»; «Uso de la IA: Sí» SÍ existe ahora. Términos y Publicar: con autorización expresa del creador en el chat.
- Spotify: el límite de 4000 caracteres cuenta el HTML; quitar «En este documental», «Suscríbete» y hashtags. La portada del asistente a veces no se guarda: revisarla tras publicar y cambiarla en Detalles («Finalizar»).

## Pronunciación de siglas en la locución (EJ18-B, 6-12-2026)
- ElevenLabs lee «PSOE» letra a letra; en España se dice «Pesóe». En el texto que se envía a la voz, escribir «Pesóe» (el rótulo y los subtítulos mantienen «PSOE»). Revisar todas las siglas antes de generar: PSOE→«Pesóe» (llana, tónica en la ó); CEDA, UGT y CNT se dejan tal cual salvo indicación.
