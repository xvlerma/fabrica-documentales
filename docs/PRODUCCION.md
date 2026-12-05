# Manual de producción · DocuVox

Este documento existe por un fracaso concreto. El 1 de diciembre de 2026 se renderizó entero
«¿Y si la República hubiera ganado la Guerra Civil?» y el resultado era un tostón: 51,6 % de
texto sobre fondo, 5,6 % de archivo real, 0 % de material en movimiento, un rótulo de marca por
minuto con el título cortado, y un guion que contaba lo que pasó cuando el título prometía
imaginar lo que pudo pasar. Antes de eso se habían repetido tres castings y un render por fallos
que una comprobación de diez segundos habría cazado.

Nada de aquello fue mala suerte. Cada fallo tiene una causa y cada causa tiene aquí una puerta.

---

## Las cuatro lecciones que lo explican todo

**Una comprobación que corre después del render llega tarde.** Las tres puertas que importan
(premisa, reparto de pantalla y casting) van ANTES de gastar media hora de máquina.

**Un parche sobre un síntoma fabrica el siguiente problema.** Los planos duraban demasiado
porque faltaba material visual. Se taparon con 129 tarjetas de texto y así nació el montaje
más aburrido del canal. Cuando algo falla, se arregla la causa o no se arregla.

**Lo que no está versionado no existe.** `visual.py` contenía el guion visual entero y era un
fichero suelto sin añadir al repo. El montaje no lo veía, las claves caían a modo búsqueda y el
casting se llenó de metro de Hamburgo para «u1_0» y del grupo U2 para «u2_0».

**La prisa de quien pide no es permiso para saltarse una puerta.** Si piden terminar ya y una
puerta no pasa, se dice que no pasa y por qué. Publicar algo malo cuesta más que llegar tarde.

---

## Las puertas, en orden

### Puerta 0 · Premisa
Antes de escribir una línea, el título se convierte en **una frase de promesa**, y esa frase
decide el reparto del guion.

- Un contrafactual («¿y si…?») dedica **más de la mitad del metraje a lo que no pasó**. Si se
  pasa el rato narrando los hechos, ha fallado la promesa aunque todo lo que diga sea cierto.
- Una comparación («X frente a Y») alterna entre las dos partes, no las cuenta una después de otra.
- Una revelación («lo que nadie te contó») coloca lo que nadie contó en el primer tercio, no al final.

**No pasa** si alguien puede resumir el vídeo y el resumen no es la promesa del título.

### Puerta 1 · Guion
- Gancho en los primeros 15 segundos: una colisión concreta, no una introducción.
- Cada bloque abre con una pregunta y la cierra; ninguno se alarga sin giro.
- El mid-roll va **justo después de un cliffhanger resuelto**, nunca en mitad de la tensión: Studio marca como interruptivo un corte en mitad de una frase o una acción.
- Las cifras se dicen una vez y aparecen en pantalla a la vez.
- Los casos reales de otros países son la prueba que sostiene cada afirmación, repartidos por el
  episodio, no un capítulo al final.

### Puerta 2 · Guion visual
El guion visual (`visual.py`) dice qué se ve en cada unidad y **se versiona siempre**.

- Toda unidad hablada tiene al menos un plano propio.
- Ninguna clave de ilustración puede quedar sin resolver: si `lib.ai()` no la encuentra, cae a
  búsqueda por texto y el resultado es basura. Comprobar `pendientes_ai.txt` vacío antes de seguir.
- La fuente de cada plano la decide `router.py` y la resuelve `resolutor.py` según lo que haya:
  lo que ocurrió va a archivo real, lo que no ocurrió va a ilustración o vídeo IA, y las cifras
  van a gráfico animado.

### Puerta 3 · Casting
**Se abren TODAS las hojas `cast_NN.jpg`. Sin excepción.** Esta puerta es la que cazó el desastre
del metro de Hamburgo, y solo porque alguien abrió la primera hoja.

Se rechaza un plano si lleva texto inventado, objetos fuera de época, caras reconocibles, paleta
equivocada, o si no enseña lo que dice la frase. Nunca relleno genérico, y nunca un rótulo de
lugar sobre algo que no es ese lugar.

### Puerta 4 · Reparto de pantalla
`python3 fabrica/revision.py jobs/<id> out/edl.json`. Si sale con código 1, **no se renderiza**. Perfil por defecto: `editorial` (EJ16).

| Cuota (referencia) | Valor | Tratamiento en `editorial` |
|---|---|---|
| Texto sobre fondo | ≤ 30 % | indicador; **suelo duro 60 %** |
| Tarjetas de cita | ≤ 10 % | indicador |
| Archivo real | ≥ 55 % (perfil archivo) | indicador |
| Material en movimiento | ≥ 50 % | indicador; **suelo duro 10 %** |
| Metraje real | ≥ 15 % | indicador |
| Grafismo de datos | ≥ 5 % | indicador |
| Rótulos de marca | ≤ 1 cada 7 min | indicador |

Siempre bloquean, en cualquier perfil: repeticiones consecutivas, huecos o solapes, planos <0,6 s o >14 s, archivos inexistentes, recursos usados >3 veces, más de una
tarjeta de título/marca, rótulos sin evidencia y tarjetas ilegibles. Con `"perfil": "estricto"` (o los antiguos `archivo`/`contrafactual`/`mixto`) las cuotas también bloquean.
Las cuotas de referencia vienen de pilotos con un solo episodio de cada tipo: son orientativas hasta tener más datos (medir y registrar en el historial).

### Puerta 5 · Marca y legibilidad
- Solo la intro estándar del canal; **cero tarjetas de título/marca dentro del episodio** (decisión 2-12-2026; `revision.py` bloquea más de una).
- Ningún texto se sale del encuadre: se mide el ancho antes de dibujarlo, y si no cabe se parte
  o se reduce. El título cortado por el borde es el defecto más visible y más barato de evitar.
- Los rótulos de nombre solo aparecen si ese nombre suena en ±2 s. Si no, se retiran solos.

### Puerta 6 · Música
- Cada capa musical corresponde a la emoción de su tramo. Una capa que no cambia en diez minutos
  aplana el episodio.
- La música baja bajo la voz y respira en los silencios marcados.
- Se elige antes que nada visual, porque marca el ritmo del montaje.

### Puerta 7 · Render y comprobación
- Se abren **todas** las hojas `sincronia_NN.jpg`.
- Silencios, animación y duración, comprobados.
- El máster se escribe con `-map_metadata -1`: ni cuenta, ni software, ni autor, ni GPS.

### Puerta 7b · Revisión cruzada (Fase 4)
`python3 fabrica/revision_cruzada.py prepara out/<id>.mp4 out/edl.json`. Los tres roles revisan el vídeo y cada uno firma su área en `out/revision_cruzada/firmas.json`: un solo CAMBIOS bloquea; máximo 2 rondas; `... decide` da el veredicto. Un bloqueo duro (licencia, veracidad, coherencia, créditos, declaración, repetición, audio) tras 2 rondas impide publicar. Detalle en el maestro 5.6.

### Puerta 8 · Licencias
`out/licencias_estado.txt` debe decir `PUBLICAR: SÍ`. El informe dice además qué planos salieron
de un generador no comercial y da el comando para rehacerlos el día que el canal monetice.

---

## Qué usar para cada cosa

| Lo que dice la frase | Lo que se ve | Con qué |
|---|---|---|
| Un hecho que ocurrió y está filmado | Metraje de archivo | Library of Congress, Prelinger, NARA, Commons |
| Un hecho que ocurrió sin metraje | Foto de archivo con parallax | Commons |
| Algo que NO ocurrió | Ilustración IA, y clip IA en los planos clave | La cascada de `genfree.py` y `genvideo.py` |
| Una cifra, una evolución, una comparación | Gráfico animado | `lemo-opuscar`, `cards.py` |
| Un movimiento geográfico | Mapa animado | `lemo-opuscar` |

El archivo real es gratis e ilimitado y además es cierto: se agota antes de recurrir a nada más.
La IA de vídeo se guarda para lo que no tiene archivo posible, que en un contrafactual es
precisamente la mitad que justifica el episodio.

---

## Si alguien pide terminar ya

Se avanza todo lo que las puertas permitan y se dice con números qué falta y por qué. Lo que no
se hace es pasar una puerta a ojo. Un episodio publicado a medias se queda publicado.

## Flujo principal y qué lo hace cumplir
| Paso | Qué se hace | Quién lo hace cumplir |
|---|---|---|
| 1 Estrategia y título | Puerta 0 (premisa), validación con vidIQ | revisión de roles |
| 2 Guion | Puerta 1; hechos con fuente; criterio editorial | revisión cruzada (guion y retención) |
| 3 Recursos | todo en disco y en el repo, con ficha; sin URLs temporales | `puertas.py recursos` → `.recursos_ok` |
| 4 Casting | `stage: cast`; abrir TODAS las `cast_NN.jpg`; `coherencia.py`, `identidad.py` | `engine.py` → `.casting_ok`; pre-vuelo de tarjetas |
| 5 Revisión | `revision.py` global; aprobación ligada a la huella; `licencias.py`; pre-vuelo de audio si hay locución fija | `.revision_ok` (invalida si cambia el montaje) |
| 6 Render | UNO; `permitir_rerender` + motivo para otro | `engine.py`; entrega con manifiesto y SHA-256; último máster válido apartado |
| 7 Revisión | todas las `sincronia_NN.jpg`; revisión cruzada (máx. 2 rondas) | `revision_cruzada.py` |
| 8 Publicar | checklist de `CLAUDE.md`; Shorts recortados; historial y medición | `docs/LECCIONES_PUBLICACION.md`, `shorts.py` |

Estado en cualquier momento: `python3 fabrica/puertas.py estado jobs/<id>`. Regresión de la fábrica: `python3 tests/regresion.py` (o el workflow `regresion`, que además
hace un casting real de `ej15c` y lo compara con la referencia).

## Voces (ElevenLabs): procedimiento validado
1. Generar con el conector y guardar cada `generation_id` en `jobs/<id>/voz_plan.json` (lo generado no se regenera: créditos). 2. URLs frescas con `creative_get_generations` a `jobs/<id>/voz_urls.json` (fuera de git; caducan ~2 h).
3. `build.py` escribe en `job.json` la ruta `jobs/<id>/voces/vNN.mp3` si la voz ya está en el repo o el marcador `voz:NN`. 4. Workflow `voces` (`fabrica/voces.py`): descarga, valida (cabecera MP3, tamaño, ffprobe), versiona los MP3 y cambia marcadores por rutas.
`fabrica.yml` se niega a arrancar con marcadores `voz:`. Nunca URLs firmadas en el repo.

## Capacidades y madurez (EJ16)
- **Probadas (regresión R01–R16 + cast real de ej15c):** anclas, revisión global con huella, protección del último máster, verificación de entrega, pre-vuelo de tarjetas y de audio, perfil editorial con suelo, puertas de orden, bloqueo de URLs temporales, licencias en modo seguro, `kw` con encabezado y `timeline` con `layout: plano`.
- **Con un solo uso real (tratar como experimentales):** cuotas de pantalla del perfil editorial, suelos 60 % / 10 %, tarjeta `flow`, `locucion_fija` (solo Lehman), caché de planos entre renders distintos, pregunta de giros (criterio, no código).
- **Sin probar de extremo a extremo con la versión candidata:** publicación (no se ejecutó en EJ16), Shorts, revisión cruzada, generación de voces e imágenes (no se gastó crédito).

## Qué decide la fábrica sola
Estructura narrativa y ritmo; elección de recursos entre fuentes permitidas (router/resolutor, archivo antes que IA); tipo de tarjeta y grafismo; música (Mixkit por defecto); casting y sustitución de planos que no cuadran;
reintentos y correcciones técnicas; perfil de pantalla; orden de tandas. **Se detiene y pregunta solo** ante: gasto de pago nuevo (clips de vídeo IA), una decisión irreversible no autorizada, un dato histórico dudoso sin fuente
(un dato dudoso bloquea), una licencia no clara, o una orden expresa de no publicar.

## Credenciales y SEO
Todas las credenciales y sesiones están en el Chrome externo: no se piden secretos. Lo publicable se optimiza para retención y suscripciones (ver `CLAUDE.md`).

### Línea editorial
Rige el criterio de `CLAUDE.md`. Puerta de guion y de revisión cruzada: el tono sigue la línea vigente para el tipo de tema y NO hay datos sin fuente ni atribuciones inventadas. Un dato dudoso bloquea.

### Shorts (puerta 9) · `python3 fabrica/shorts.py jobs/<id> --dir out` desde `jobs/<id>/shorts.json`; reglas en `docs/SHORTS.md`. «Vídeo relacionado» en Studio es obligatorio.
### Lecciones de publicación: `docs/LECCIONES_PUBLICACION.md`. Aprendizajes de los pilotos: `docs/APRENDIZAJES_PILOTOS.md`.
