# EJ20-D · Calvo Sotelo · paquete editorial y subida privada a YouTube (7-12-2026)

Registro técnico de la entrega. El ID del vídeo está en `jobs/calvosotelo/publicacion/youtube.json`; el vídeo es privado (el enlace no da acceso a terceros).

## Referencia
- Máster: EJ20-C, run 47728864065, rama `out-calvosotelo-ej20c-aprobado` (f70e93d), 104.608.173 bytes, sha256 7b242abe0881bce7777b82c008d592924c484b9681427370abfdec70b9f9c2c0. La huella se recalculó en el navegador sobre el archivo exacto antes de entregarlo a Studio: coincide.
- SRT: `calvosotelo.srt` de la misma rama (304 bloques).

## Paquete (Dirección 2, con Arte, Guion e Investigación)
- **Título:** «4 días antes de la Guerra Civil: el asesinato de Calvo Sotelo | Documental completo». Conserva el título de EJ20-A3 (contexto para quien no sabe quién fue Calvo Sotelo, palabra clave para búsqueda) y añade la fórmula de formato del canal, que la miniatura D no lleva por orden de Joaquín. En móvil se lee hasta «Documental…» (simulación).
- **Miniatura:** D (CALVO SOTELO / ASESINADO POR UN SOCIALISTA). Imagen: recreación IA propia del episodio (auditoría 90), sin rostros; texto respaldado por el guion (disparó Luis Cuenca, militante socialista). Title y miniatura cuentan mitades distintas: quién y cómo (miniatura), cuándo y por qué importa (título).
- **Descripción:** `jobs/calvosotelo/publicacion/descripcion_youtube.txt` (4.058 caracteres): apertura, resumen, siguiente vídeo («El pucherazo del 36», público, comprobado en Studio), 7 capítulos, fuentes principales, 5 créditos obligatorios con enlaces comprobados en la API de Commons y UCM, invitación a suscribirse, pregunta y hashtags.
- **Datos de mercado:** no se reconsultaron. Base: EJ20-A3 (6-12-2026: 61 % Inicio, 31 % Sugeridos, 2,4 % Búsqueda; vidIQ en Chrome externo). Ningún dato de un día después podía cambiar la decisión. Consumo de vidIQ y de cualquier otro servicio en EJ20-D: 0 créditos.

## Comprobaciones
- **Capítulos contra el MP4 exacto:** cada marca coincide con la tarjeta de capítulo o la entrada musical y precede en 2–5 s a la primera frase del bloque (2:02 «Para entender…» 2:05,9; 4:06 «Martes, dieciséis de junio» 4:10; 7:27 «Domingo, doce de julio» 7:33; 11:13 «Lunes trece de julio» 11:16; 14:11 «Para responder…» 14:14; 17:19 «Entonces, volvamos…» 17:22).
- **SRT contra el audio:** inicio (6,84 s), pasajes nuevos de C (escoltas 6:58,8; juez 12:05,7; José Díaz 13:48,7) y final (19:46,4). Los bloques coinciden con el anclaje del montaje; al comienzo de algunas unidades el subtítulo se adelanta entre 0,6 y 0,9 s a la voz (medido por energía del audio). Tolerable; no se corrige en esta ejecución.
- **En Studio y en el reproductor:** canal DocuVox - Documentales Sonoros (UCKTktSCfWs-X8rpq-tjFV6A); visibilidad Privado desde el diálogo de subida («Guardado como privado»), sin programación; duración 20:08 (1207,8 s); calidades hasta hd1080 y reproducción en 1080p; miniatura personalizada aplicada; título y descripción completos guardados (4.058 caracteres, 7 marcas); capítulos activos en el reproductor (7:03 → «Veintisiete días antes»; salto a 7:27 → «Domingo, 12 de julio»); pista de subtítulos «Español (España)» manual, seleccionable y sincronizada en el pasaje de los escoltas (nuevo en C); «Comprobaciones completadas. No se han encontrado problemas»; Educación, español, contenido alterado: Sí, no es para niños, etiquetas.
- **Intervención manual:** ninguna de Joaquín. Todo por Studio en el Chrome externo con JavaScript (rangos de raw GitHub + `DataTransfer`, setter de texto, captura del input del SRT) y un clic en «Guardar».

## Recuperación sin duplicar
- Demostrado: retomando desde el registro guardado (`publicacion/youtube.json` en `main`) y la lista de contenido de Studio, se identifica un único vídeo de Calvo Sotelo con el mismo ID, privado y sin fecha. Es una **localización manual guiada por el registro**.
- No demostrado: recuperación automática del ID por código de la fábrica (`fabrica/publish.py` usa la API, no consulta un registro previo y programa publicación) ni reanudación de una transferencia interrumpida (la subida no se interrumpió).

## Estado
Máster EJ20-C aprobado por Joaquín. Paquete editorial aplicado y comprobado en YouTube. Vídeo privado, sin programar. Pendiente de aprobación de Joaquín del paquete tal como se ve en Studio.

## Publicación (orden de Joaquín, 7-12-2026 11:55)
- Joaquín aprobó título, miniatura, descripción, capítulos y subtítulos tal como estaban en Studio y ordenó publicar. Se localizó el único vídeo de Calvo Sotelo en Studio (ID del registro, privado) y se cambió **ese mismo vídeo** a Público, sin nueva subida ni cambios en el paquete.
- Publicado: **7-12-2026, 10:56 UTC (11:56 Madrid)**. Verificación sin sesión: oEmbed anónimo devuelve título y canal (no responde con vídeos privados).
- Mediciones Fase 1 (1.8): 48 h → 9-12-2026 11:56 · 7 días → 14-12-2026 11:56 · 28 días → 4-1-2027 11:56 (hora de Madrid).
- No incluido en esta orden: pantalla final, listas, comentario fijado, Shorts, pódcast y otras plataformas.
