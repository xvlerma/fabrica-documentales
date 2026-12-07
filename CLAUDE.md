# Fábrica de documentales DocuVox

DocuVox es un canal documental **generalista** (historia, política, economía, ciencia…). La fábrica decide según narrativa, temática y experiencia del espectador.
Roadmap maestro: `docs/ROADMAP_MAESTRO.md`. Equipo funcional (10 direcciones), clasificación de controles, audio, rendimiento y catálogo de tecnologías: `docs/PRODUCCION.md`; Design System: `docs/DESIGN_SYSTEM.md`.
Jerarquía de instrucciones: **este archivo** > `docs/PRODUCCION.md` (flujo y puertas) > `docs/PROMPT_DOCUVOX_FUSIONADO.md` (prompt de arranque) > manuales de detalle
(`docs/DOCUMENTO_MAESTRO.md` v20 es solo referencia de oficio). Lo obsoleto está en `docs/archivo/`; los historiales de episodios en `docs/historial/`.

## Arranque
Joaquín dice solo el TÍTULO/idea (o «busca el mejor próximo vídeo»). Sin preguntas: abre el repo `xvlerma/fabrica-documentales` (si la conversación no lo tiene, conéctalo; la memoria personal no hace falta), lee este archivo y
**`docs/OPERATIVA.md` (procedimiento maestro único)**, y ejecuta `python3 fabrica/fase0.py arranque "<título>"`. Después: `docs/PRODUCCION.md` (puertas), `docs/PENDIENTES.md` (decisiones vigentes; modelo: EJ20-C),
`docs/ROADMAP_MAESTRO.md` y `docs/PROMPT_DOCUVOX_FUSIONADO.md`; el estado del episodio está en `jobs/<id>/fase0.json` (`fase0.py hitos|siguiente`). Se ejecuta todo hasta el paquete de lanzamiento. **Subida privada, programación y
publicación requieren la orden de Joaquín** (decisión vigente, roadmap §5; `fase0.py studio` lo comprueba antes de actuar). Autorización permanente: crear/ejecutar código, workflows, commits y pushes, generar/procesar multimedia, usar sus
cuentas y servicios, y consumir créditos ya contratados dentro de los topes registrados (`fase0.py operacion`). No se piden autorizaciones ya concedidas. Salvedades: «no publicar» o «sin gasto» manda; los bloqueos de seguridad
no se eluden; se interrumpe a Joaquín solo si es imprescindible, hay una decisión irreversible no autorizada o se agotaron las alternativas.

## Flujo (detalle y criterios en `docs/PRODUCCION.md`)
1 estrategia y título → 2 guion completo y verificado → 3 recursos (archivo, imágenes IA, clips, música, mapas) → 4 casting → 5 revisión (`revision.py`, `coherencia.py`,
`licencias.py`, hojas `cast_NN.jpg`) → 6 UN render → 7 revisión cruzada y de sincronía → 8 publicar. El orden está **bloqueado por código** (`fabrica/puertas.py`): sin
recursos no hay casting, sin revisión vigente no hay render, un segundo render exige `"permitir_rerender": "<motivo>"` en `job.json` y nota en el historial. Antes del casting, ensayo local (`fabrica/ensayo.py jobs/<id>`, segundos, sin red); antes del
render corre el pre-vuelo (`prevuelo.py`) y la regresión de la fábrica es `python3 tests/regresion.py` (workflow `regresion`); métricas por episodio: `fabrica/metricas.py`; investigar tecnologías: `fabrica/catalogo.py`.

## Reglas duras
- **Licencias:** modo seguro por defecto (`docs/RECURSOS.md`, control en `fabrica/licencias.py`). Fuentes vetadas: Pexels, Coverr, Jamendo, BBC SFX, Pixabay Music, Openverse/ccMixter, música de Internet Archive, Biblioteca de YouTube estándar, licencias NC/ND, y SA en música o en la miniatura (CC BY-SA vale en imagen y vídeo con crédito). `"revisado": true` solo tras comprobar la ficha. Música primero (Mixkit por defecto; Scott Buckley si hace falta tono cinematográfico); cada recurso manual lleva `"fuente"`. Antes de publicar, `out/licencias_estado.txt` debe decir `PUBLICAR: SÍ`.
- **Créditos:** pega `out/creditos_publicos.txt` en YouTube e iVoox; si existe `out/locucion_cierre.txt`, va locutada al cierre de iVoox. Los créditos públicos nunca mencionan voces sintéticas ni ElevenLabs. La declaración de IA en las plataformas es siempre veraz.
- **Recursos permanentes:** nada depende de URLs temporales; todo recurso entra al repositorio con su ficha el mismo día (`docs/RECURSOS.md`, sección Permanencia). `puertas.py recursos` lo bloquea.
- **Coherencia imagen-locución:** cada plano enseña lo que dice la frase; nunca relleno genérico, ni rótulo de lugar o persona sobre algo que no es eso (`coherencia.py`, `identidad.py`). Se abren TODAS las hojas `cast_NN.jpg` y, tras el render, TODAS las `sincronia_NN.jpg`.
- **Sin repeticiones consecutivas** del mismo clip/imagen/tarjeta (lo bloquea `revision.py`). Cero tarjetas de título/marca de DocuVox dentro del episodio (solo la intro estándar del canal).
- **Reparto de pantalla:** perfil `editorial` por defecto (cuotas orientativas que se miden y se registran; bloquean los defectos técnicos y un suelo anti-tostón). `"perfil": "estricto"` las vuelve bloqueantes. Nadie se salta una puerta por prisa.
- **Imágenes IA:** tolerancia cero a anacronismos; validar con 5 escenas difíciles antes de tandas grandes y QC imagen a imagen (`docs/WEAVE_LOTES.md`). Generación por lotes con Weave: `docs/WEAVE_LOTES.md`.
- **Clips de vídeo IA de pago** (Weave/Figma, Kling, MiniMax…): prohibidos sin permiso explícito de Joaquin para ESE gasto; solo herramientas gratuitas o sin clips. Los gastos de pago se comunican antes.
- **Voces ElevenLabs:** generar con el conector, guardar cada `generation_id` en `jobs/<id>/voz_plan.json` (lo ya generado no se regenera), URLs frescas a `voz_urls.json` (fuera de git), y workflow `voces` (`fabrica/voces.py`) para versionar los MP3 en `jobs/<id>/voces/`. Nunca URLs firmadas en el repo. Detalle en `docs/PRODUCCION.md`.
- **Miniaturas:** `docs/MINIATURAS.md` (bloque «Dirección creativa» de 7-12-2026: portadas rompedoras y provocadoras, ángulo fuerte por episodio; `fabrica/miniatura_check.py` bloquea solo defectos técnicos o factuales; cuotas de diseño = alertas; siempre a color). **Shorts:** se recortan del documental renderizado (`fabrica/shorts.py`, `docs/SHORTS.md`), 0 renders y 0 voces nuevas.
- **Criterio editorial:** `docs/CARTA_EDITORIAL.md` (EJ18-D, decisión del creador): productora generalista, democrática, liberal-conservadora, con independencia de criterio (también frente a la derecha). Rigor primero: hecho, testimonio, interpretación, valoración, dato discutido, hipótesis y contrafactual se distinguen; nunca se inventa ni tergiversa; se expone el mejor argumento contrario.
- **Tiempo y sonido (EJ18-D):** el documental respira: plan de tiempo audiovisual (pausas, respiros `M`, aperturas `capitulo`), música con ducking y entrada elegida (`escucha.py`), ambientes y efectos con ficha; `out/mezcla.json` se revisa y la mezcla exige escucha humana (`docs/PRODUCCION.md`, Puerta 6).
- **Experiencia:** emoción, intriga, ritmo, giros cada 45-60 s, ganchos y bucles abiertos. En cada giro o cierre: «¿Qué entiende o descubre el espectador gracias a esta imagen que la voz por sí sola no le da?» (sostener la imagen y dejar hablar a la voz es válido).

## Acceso a GitHub por API (regla permanente)
Antes de cualquier ejecución que necesite GitHub Actions, comprobar la API autorizada de la sesión: `gh api user --jq .login` (cuenta efectiva) y `gh api repos/xvlerma/fabrica-documentales --jq .permissions`; la cuenta visible en Chrome, el navegador interno y los diagnósticos de turnos anteriores NO prueban nada sobre la API. Nunca declarar un bloqueo sin esta comprobación. Procedimiento, verificación con audio existente y efectos del workflow: `docs/PRODUCCION.md` («Acceso a GitHub por API»). Tokens y URLs firmadas fuera de Git y de los logs.

## Fase 0 (EJ21/EJ22)
Un episodio nuevo sin `fase0.json` se detiene antes de la voz/casting; el trabajo anterior o la reedición se declaran con `iniciar --historico|--reedicion "<motivo>"`. Detalle y comandos: `docs/OPERATIVA.md`, `docs/FASE0.md`.

## Publicación y SEO
Checklist obligatorio (cópialo al resumen final): YouTube (título/descripción SEO, miniatura, etiquetas, subtítulos .srt y Publicar en el editor, mid-rolls si ≥8 min, pantalla final, listas, «No se han encontrado problemas», Público, comentario fijado; ID del vídeo copiado del href de Studio, nunca a mano) · YouTube Podcast · 5 Shorts (con «Vídeo relacionado» = documental y comentario fijado) · TikTok (etiqueta de contenido IA) · iVoox (MP3 + portada 1400×1400, «Uso de la IA: Sí») · Spotify desde Spotify for Creators (`creators.spotify.com/pod/show/0ljuy4XAHcWJft9Ts6ZAKd/episode/wizard`) con el MP3 propio · historial, medición a 48 h y 7 días. Recetas y errores: `docs/LECCIONES_PUBLICACION.md` (léelo antes de publicar). Todo título, miniatura, descripción, etiquetas, capítulos y Shorts se optimiza para retención y suscripciones (gancho en los primeros 70 caracteres, palabra clave al principio, pregunta abierta + comentario fijado, hashtags relevantes al tema); vidIQ antes de fijar título/etiquetas. Revisión cruzada antes de publicar: `fabrica/revision_cruzada.py` (un CAMBIOS bloquea; máx. 2 rondas).

## Entorno
- **VidIQ y YouTube Studio: solo Chrome externo** (sesión de pago de Joaquín; nunca el conector `mcp__vidIQ__*`, ligado a otra cuenta, ni el navegador interno); receta y errores en `docs/ESTRATEGIA_CANAL.md`.
- **Chrome externo para TODAS las herramientas** (plataformas de IA, vidIQ, YouTube Studio, iVoox, TikTok, Spotify, GitHub…); el navegador interno solo para Canva. Si el Chrome externo no responde, se dice y se espera.
- Todas las credenciales y sesiones están en el Chrome externo; no hay secretos en el repo ni en el entorno. El vídeo (>3,8 MB) se sube con la vía GitHub (URL de la rama `out-<id>`, `fetch` del blob y `DataTransfer` sobre el input de Studio).
- Carpeta local por documental: `C:\Users\verge\Desktop\CLAUDE\DocuVox\<nombre del documental>` (las descargas de Descargas se traspasan ahí). Nada que identifique a Joaquin en YouTube.
- Workflows activos: `fabrica` (solo manual), `voces`, `regresion`, `archivo`, `clips`, `genfree`, `genvideo`, `fetchurls`, `pruebas-fuentes`. Pruebas puntuales archivadas en `.github/workflows_archivo/` y `fabrica/experimental/`.
