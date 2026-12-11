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

## EJ22 · Revisión de restricciones y libertad creativa (aprobada por Joaquín, 9-12-2026)
Se integra en la reorganización arquitectónica híbrida de EJ22, sobre la infraestructura existente: **sin documentos ni componentes nuevos** si caben en los actuales; al implementarla se consolidan las instrucciones contradictorias u obsoletas (en especial `CLAUDE.md` «Reglas duras», `PROMPT_DOCUVOX_FUSIONADO.md`, `DOCUMENTO_MAESTRO.md`, `RECURSOS.md`, `DESIGN_SYSTEM.md`). Esto no es una arquitectura paralela. Estado: **decisiones aprobadas; implementación pendiente** (no se ha tocado código ni reglas vigentes).

**Principio.** El agente investiga, recomienda, advierte y ejecuta lo autorizado. Ante un inconveniente informa: problema, origen, consecuencias, alternativas y si afecta a creación, uso privado o publicación. Después decide Joaquín. Ninguna recomendación o preferencia interna se convierte en prohibición. Antes de pedir su intervención, el agente agota las alternativas dentro de sus capacidades reales; Joaquín no es el operador manual de la fábrica (aportar retratos no es tarea habitual).
Clasificación obligatoria de toda limitación: (1) restricción interna modificable · (2) preferencia editorial · (3) recomendación profesional · (4) limitación técnica · (5) restricción externa obligatoria · (6) condición de utilización personal o comercial · (7) requisito de publicación. Las tres primeras se adaptan a las decisiones de Joaquín.

| # | Decisión aprobada | Qué cambia (documento o código) | Sigue existiendo |
|---|---|---|---|
| 1 | Se eliminan las prohibiciones internas innecesarias. | Consolidación en `CLAUDE.md`, `PRODUCCION.md`, `PROMPT_DOCUVOX_FUSIONADO.md`, `DOCUMENTO_MAESTRO.md` | Lo clasificado como 4-7 |
| 2 | Fotos auténticas de políticos, militares, empresarios, personajes históricos y famosos: uso habitual. Recuperar y mejorar el procedimiento de archivo de «El pucherazo del 36» (búsqueda `photo` en `commons,europeana`, 551 planos). Fuentes distintas de Commons; verificar identidad, procedencia y condiciones. | `archivo_busca.py`, `identidad.py`, `RECURSOS.md`, `DESIGN_SYSTEM.md` | Límite del entorno del agente (ver abajo) |
| 3 | Fuera la prohibición generalizada de caras reconocibles en IA. Admitidos, cuando proveedor y uso lo permitan: retratos, caricaturas, ilustraciones, sátira, recreaciones históricas, reconstrucciones fotorrealistas identificadas, referencias, personajes con consistencia facial. Se investiga la política de GPT Image, Nano Banana, Flux y otros, **modelo por modelo** (`fabrica/modelos_imagen.json`). | `PROMPT_DOCUVOX_FUSIONADO.md`, `DOCUMENTO_MAESTRO.md` (§ realista), `QC_IA.md`, `WEAVE_LOTES.md`, `modelos_imagen.json` | Políticas de cada proveedor; límites del agente; recreación rotulada |
| 4 | Coherencia imagen-locución: criterio editorial **configurable**. La imagen puede dar contexto, anticipar, emocionar o explicar, sin ilustrar cada palabra. Siguen bloqueando: identificación falsa, atribución incorrecta, presentación documental engañosa. | `coherencia.py` (aviso configurable frente a bloqueo), `PRODUCCION.md` | Identidad y atribución veraces |
| 5 | Dos destinos: **privado** (recursos de uso privado permitido, aunque no sean monetizables) y **publicable** (comprobaciones de derechos y plataforma). Si hay recursos con condiciones pendientes: identificar el problema y las sustituciones para preparar la versión publicable. **Sin duplicar renders** salvo que el encargo lo exija. | `licencias.py`, `engine.py`, `puertas.py`, `fase0.py`, `PRODUCCION.md`; campo de destino en `job.json` | Derechos reales para publicar; `PUBLICAR: SÍ` solo aplica al destino publicable |
| 6 | Investigación activa de vídeo de archivo, fotos, noticias, entrevistas, discursos, grabaciones históricas, audio original y fragmentos de televisión, **antes** de recurrir a tarjetas o recreaciones genéricas; prioridad al audio original cuando aporte valor. Cada pieza lleva su procedencia, derechos y base de utilización; si hay limitación comercial: autorización, sustitución o uso privado. | `RECURSOS.md`, `licencias.py` (fuentes de vídeo y audio de terceros), `PRODUCCION.md` | Derechos del titular; Content ID; políticas de YouTube |
| 7 | Revisar **todos** los vetos generalizados (Pexels, Coverr, Pixabay, Jamendo, BBC SFX, Openverse/ccMixter, Internet Archive, biblioteca de YouTube, NC/ND y SA): condiciones actuales por proveedor y, si procede, por recurso. Se eliminan los que no tengan justificación suficiente. Content ID se trata por su riesgo real. Sin listas cerradas. | `RECURSOS.md`, `licencias.py` | Licencias reales (p. ej. las no comerciales) |
| 8 | Música y sonido: se elimina el orden obligatorio (Mixkit, luego Buckley). Dirección sonora por documental (género, época, emoción). Investigar libre, dominio público, grabaciones autorizadas, efectos, ambientes y generativos. | `RECURSOS.md`, `PROMPT_DOCUVOX_FUSIONADO.md`, `escucha.py` | Licencia de cada pista; la mezcla exige escucha humana |
| 9 | Miniaturas: se mantiene la dirección creativa (rompedoras, provocadoras, controvertidas, caricaturescas, rostros reconocibles, retratos auténticos). Toda restricción adicional exige justificación concreta. | `MINIATURAS.md`, `miniatura_check.py` | Defectos técnicos o factuales; licencia de la imagen |

**Se mantiene (clasificación 5 o 7):** declaración veraz de contenido IA en YouTube, TikTok e iVoox; distinción archivo auténtico / recreación con rótulo visible; no atribuir declaraciones o actos inventados a personas reales; licencias NC/ND y créditos exigidos; nada que identifique a Joaquín en YouTube.

**Límites del agente (Claude), clasificados como 5 y no modificables por la fábrica:** no genera imágenes fotorrealistas de personas reales identificables ni las muestra diciendo lo que no dijeron; no descarga fotos de personas públicas halladas en la web ni las incorpora a archivos del episodio. Caricatura, sátira o retrato ilustrado de personas reales: decisión caso por caso, puede ser rechazada. Alcance: solo el agente, no la fábrica ni otros modelos o herramientas. Vías compatibles a investigar en la implementación: fuentes institucionales con ficha y reutilización explícita; descarga y verificación por flujos revisados por una persona; retratos con ficha ya existentes en el repositorio; modelos y proveedores cuya política admita el uso concreto.

**Implicación inmediata para «Paracuellos»:** el bloqueo `PUBLICAR: NO` procede de los 8 retratos sin licencia verificada (condición de publicación). Con el destino privado el máster actual ya es visionable; para publicar hay que sustituir o documentar esos retratos, sin segundo render salvo que sea necesario.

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

## Recordatorio de suscripción (11-12-2026)
- **Hecho:** lógica de colocación, locución como bloque propio, capa sobre el plano sin cortar la imagen, controles en pre-vuelo/ensayo/revisión y `mezcla.json`; regresión R36-R39 (8, 18 y 35 min).
- **Pendiente (Joaquín):** diseño final del clip (larga ≈6 s, corta ≈4 s) en `assets/recordatorio/` y audio con la voz del narrador de cada documental (`recordatorio_larga.mp3`, `_corta.mp3`). Hasta entonces el render rechaza el marcador provisional.
- **Pendiente (previo):** R22 falla desde antes (21 workflows activos, máx. 12): archivar los pruebas/puntuales en `.github/workflows_archivo/`.
- [hecho 11-12-2026] Diseño final del recordatorio (rótulo centrado + campana) en `assets/recordatorio/{larga,corta}.mov`; regenerable: `python3 fabrica/cta_rotulo.py <salida.mov> <segundos>`. Pendiente: audios de narrador `recordatorio_larga/_corta.mp3` para otros jobs.
