# checas_madrid · historial

- 10-12-2026 17:35Z · Render 1 (run 48606058284): 12,4 min, licencias PUBLICAR: SÍ. Al abrir las hojas de sincronía se detecta que del segundo 8,9 al 12,9 el vídeo está corrupto (45 paquetes HEVC con NAL inválidos, imagen gris). El fallo está dentro del plano 0, que el motor marcó como «reutilizado: clave idéntica» de la caché (restore-keys).
- 10-12-2026 · Segundo render autorizado con motivo (`permitir_rerender`): se invalida la caché de planos (cambia CODIGO_RENDER) para regenerar todos los planos. Sin cambios de montaje ni de recursos; la huella de revisión se mantiene.
- Lección: comprobar la decodificación completa del MP4 (`ffmpeg -v error -i x.mp4 -f null -`) antes de dar un render por bueno; las hojas de sincronía deben salir de fotogramas del vídeo final, no del casting.

## Cierre (10-12-2026)
- El render 2 también salió con paquetes HEVC corruptos (planos 29, 33/34, 57, 76), todos reutilizados de la caché. Causa raíz: planos restaurados de caché/artefactos entre jobs, no determinista.
- Vídeo final = empalme a nivel de paquete (PyAV) de R1 con el GOP 8,869–12,869 s de R2; decodificación completa sin errores, 745,62 s, audio de R1.
- Subido a YouTube en PRIVADO, id 2B8X74NUoLE, subtítulos .srt y declaración de IA (Sí). Pendiente: revalidar título/miniatura en vidIQ/Studio antes de publicar.
- Lección: tras cada render, decodificar el MP4 completo (ffmpeg -v error -i x.mp4 -f null -) y generar las hojas de sincronía desde el vídeo final.
- 11-12-2026 · Tercer render autorizado por Joaquín («renderiza, revisa y renderiza otra vez hasta que quede perfecto; no lo subas»): imágenes ancladas a la palabra (`at`), recordatorio de suscripción colocado por `fabrica/recordatorio.py` (audio Sophie ya generado, marcador PROVISIONAL de capa: no es el diseño), validación de la caché de planos por decodificación. NO se sube ni se programa nada.
- 11-12-2026 · El 3.er render (ejecución 48692844053, sha256 18e330c3…, 12:36, decodifica limpio) falló en una revisión de las hojas `sincronia_NN`: en la unidad 0 las anclas «Lo que voy a contarles», «Otro, porque no tuvo valor» y «Y el tercero» estaban en orden distinto al de la locución y las imágenes b03/b02 salían ~10 s tarde. Se corrige el orden y se hace el 4.º render (autorizado). Otros arreglos: ensamblado (capítulos desplazados por el bloque insertado), planos de >14 s sobre una imagen. Pendiente: «subidos a autobuses» sigue con la imagen del coche (b08_autobuses es un autobús de dos pisos, no válido para Madrid 1936).
- 11-12-2026 · 4.º render (ejecución 48698895185) OK: ENTREGA VÁLIDA sha256 159fb1eb6d70bfe7…, 62 523 597 B, 734 s, decodifica sin errores, rama `out-checas_madrid` (a6ad186). Unidad 0 sincronizada (foto 30 s → retrato 38 s → conductor 43 s → carné 46 s); recordatorio a 119,5 s con el marcador provisional. NO subido (orden de Joaquín). Pendiente de él: diseño real del recordatorio y revisión humana de la mezcla.
- 11-12-2026 · 5.º render: Joaquín aprueba el diseño del aviso (rótulo «SUSCRÍBETE» centrado con campana, fondo = la propia imagen del documental por transparencia). Se genera `assets/recordatorio/larga.mov` (6 s), `corta.mov` (4 s) y `larga_checas.mov` (10,7 s, a la medida de la toma de Sophie) con `fabrica/cta_rotulo.py`; checas usa `clip_larga` y `permitir_marcador=False`. Sin marcador provisional.
- 11-12-2026 · Subida por orden de Joaquín: 5.º render como `GtIzSJwvbnM` (12:37), programado 11-12-2026 15:00 con los mismos ajustes que el anterior (lista Guerra Civil Española, IA Sí, etiquetas 398/500, Educación), capítulos recalculados (2:17 El relojero…), tarjetas a 5:01 y 8:21, pantalla final importada (12:21–12:36). Eliminado el antiguo `2B8X74NUoLE`. Pendiente: Short(s)/enlaces que apunten al ID antiguo; subtítulos .srt no subidos (el antiguo tampoco los tenía).

- 11-12-2026: subtítulos .srt publicados en GtIzSJwvbnM; descripciones de los 5 Shorts de checas reapuntadas de 2B8X74NUoLE a GtIzSJwvbnM. Pendiente tras publicarse (15:00): «Vídeo relacionado» de los 5 Shorts y comentario fijado (el selector no lista vídeos programados).

- 11-12-2026: miniatura elegida por Joaquín = variante «TERROR ROJO» (jobs/checas_madrid/miniatura/miniatura_checas_terror_rojo.jpg), puesta en GtIzSJwvbnM. La «FINAL Checas» del chat del 10-12 no se conservó en el repo.

- 11-12-2026: miniatura definitiva = variante TERROR ROJO v2 (caja 728x144 y letras a proporciones Paracuellos): jobs/checas_madrid/miniatura/miniatura_checas_terror_rojo_v2.jpg, subida a GtIzSJwvbnM.

- 11-12-2026 15:05: documental público; «Vídeo relacionado» de los 5 Shorts = GtIzSJwvbnM; comentario con pregunta abierta publicado y fijado.

## 11-12-2026 17:00-17:30 · Publicación multiplataforma
- Spotify for Creators: episodio publicado (MP3 propio, portada 1400×1400, descripción con capítulos nuevos y enlace a GtIzSJwvbnM).
- YouTube Podcast: GtIzSJwvbnM añadido a la lista «DocuVox | Documentales sonoros» (Pódcast).
- TikTok: ya estaban los 5 Shorts (1 publicado, 4 programados 11/12/13 dic, IA ON). Subí por error un duplicado de «tres hombres» y lo eliminé (recuperable 30 días).
- iVoox: formulario completo (título, descripción, portada, IA=Sí, etiquetas); pendiente solo la casilla de términos y Publicar (esperando ok de Joaquín).
- Medición a 48 h y 7 días pendiente.

## Difusión social (11-12-2026, tarde)
- Facebook (página DocuVox): publicación con enlace y miniatura del documental; Shorts como reels (tres_hombres, denuncia, sistema, chofer, angel_rojo) con CTA a YouTube. Historia de Facebook activada solo en el primer reel de la tanda.
- X (@docuvox_esp): vídeo en el muro + respuesta con solo el enlace (para que salga tarjeta con miniatura) + respuesta con fuentes, menciones y hashtags.
- Instagram (@docuvox_esp): los 5 Shorts como reels con CTA «enlace en la bio». Stories: la web de escritorio no permite crearlas.
- Pendiente: iVoox (casilla de términos y Publicar, a la espera de su OK); medición a 48 h y 7 días.
