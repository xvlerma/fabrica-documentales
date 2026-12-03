# Shorts de DocuVox (puerta ejecutable de §16.4)

Los Shorts se **recortan del documental ya renderizado**: 0 renders nuevos, 0 voces nuevas. Se hacen con `fabrica/shorts.py` a partir de `jobs/<id>/shorts.json`.

```
python3 fabrica/shorts.py jobs/<id> --dir out [--solo id1,id2]
```
Salida en `out/shorts/`: `<id>_yt.mp4`, `<id>_tt.mp4`, `fichas.md`, `shorts_meta.json` (títulos, descripciones, texto TikTok, duración).

## Reglas de diseño
- **Una mini-historia que se entiende sola**, 35-55 s, cortada en frases completas (el script ajusta cada tramo a los cues del `.srt`; un Short puede unir varios tramos para saltar relleno). No se recorta algo solo por ser intenso: debe representar fielmente el documental, con su matiz y su veredicto.
- **Primer fotograma legible**: gancho en caja amarilla #F2FF00 (Barlow Condensed Black) desde el segundo 0, basado en un dato verificable o una pregunta; sin fundido desde negro.
- **Zona segura** (1080×1920): logo y gancho entre y=150 y 470; vídeo 16:9 a ancho completo centrado; subtítulos grandes en mayúsculas en y≈1250-1450; nada en el cuarto inferior (interfaz de YouTube/TikTok).
- **Cierre de 6 s** con pregunta abierta (`cierre_q`) + llamada: YouTube «DOCUMENTAL COMPLETO EN EL CANAL»; TikTok «SÍGUEME · BUSCA DOCUVOX» (sin la palabra YouTube ni logos ajenos).
- **Sin música añadida**: solo la mezcla del documental, para no tapar la voz.
- **Atribuir y matizar**: las cifras y valoraciones del Short son las del guion verificado; cada ficha lista sus riesgos de precisión.
- Línea editorial de DocuVox (CLAUDE.md): hechos con fuente, sin idealizar a ningún bando.

## Publicación
- **YouTube Shorts**: título del `shorts_meta.json`, descripción con enlace al documental. **El enlace en la descripción o en un comentario NO sustituye al «Vídeo relacionado»**: hay que asignarlo en Studio (Detalles → Vídeo relacionado) cuando el Short termine de procesarse. Comentario fijado con enlace y pregunta.
- **TikTok**: versión `_tt`, texto propio del JSON, hashtags escritos con teclado, etiqueta de contenido IA si procede. No prometer que TikTok enviará tráfico a YouTube: se mide. Comprobar las reglas vigentes de música y enlaces antes de automatizar (el enlace de bio solo si la cuenta lo ofrece).
- Los Shorts heredan la declaración de contenido sintético del tramo del que salen.

## Métricas (qué sí se puede leer)
- **YouTube Studio**: vistas, «Viewed vs swiped away», duración media y % visto, repeticiones; en el documental, *Fuentes de tráfico → Funciones de YouTube → Shorts* para visitas atribuibles; suscriptores ganados por vídeo (Studio → Estadísticas del Short).
- **TikTok Studio**: reproducciones, tiempo medio, tasa de finalización, visitas al perfil, seguidores nuevos y clics en el enlace (si está disponible).
- A los 7 días, anotar en el historial por Short: vistas, % visto, visitas al documental y suscriptores. Tras 5 episodios, conservar los 2-3 tipos de apertura que mejor retengan (embudo, no ingreso).
- Experimento sencillo: mismo tipo de pieza con dos aperturas (dato frente a pregunta) en episodios distintos; no sacar conclusiones con menos de ~5 Shorts por variante ni antes de 7 días. No se inventa un tamaño de muestra «científico».
