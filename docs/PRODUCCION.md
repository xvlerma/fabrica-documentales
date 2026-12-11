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

### Puerta 6 · Música y sonido (EJ18-D: ahora lo hace el motor, no solo lo dice el manual)
- **Plan musical** en `plan.md`: tema del episodio (o de la colección), motivos, apertura, tensión, transiciones,
  reflexión, tramos **sin música** y cierre. Cada pista con procedencia, licencia de la **composición** y de la
  **grabación** por separado y ficha en `assets/musica/<pista>.json` (`docs/RECURSOS.md`).
- **Ducking obligatorio** en `job.json`: `"audio": {"duck": {"up": -21, "down": -29.5, ...}}`. La música baja bajo la voz y
  **sube sola** en pausas y respiros. Sin `duck` el motor usa el nivel fijo antiguo (en EJ18-B, −37 dB: inaudible).
- Entrada elegida de cada pista: `{"k": "B", "track": "tema", "offset": 0}`; se escoge con `fabrica/escucha.py`
  (tramos de calma para ir bajo voz, subidas para revelaciones) y se manda una **muestra breve al creador**:
  el agente mide, no oye.
- **Diseño sonoro:** ambiente por unidad (`"amb": {"file": "assets/sfx/...", "db": -33}`) y efectos puntuales por plano
  (`"sfx": [archivo, dB]`). Todo efecto vive en el repo con su ficha al lado (`<archivo>.json`). Solo si aporta
  información o tensión; nada genérico ni anacrónico; un sonido recreado que pueda pasar por registro auténtico se
  declara como recreación.
- El motor escribe `out/mezcla.json` (música presente %, nivel bajo la voz, nivel en pausas, respiros) y la revisión
  cruzada lo enseña. La aceptación final de la mezcla exige escucha humana.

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

## Equipo funcional: diez direcciones, un solo flujo (EJ17)
Son **capacidades**, no agentes ni documentos obligatorios. Cada una se resuelve con criterios compartidos, un módulo o doc que ya existe y se consulta **bajo demanda**. El flujo principal es el de arriba; ninguna dirección añade una aprobación nueva.

| Dirección | Responde de | Criterio / dónde está | Se consulta cuando |
|---|---|---|---|
| 1 Ejecutiva y estrategia | prioridades, coste, qué se produce | `CLAUDE.md` (autonomía, gasto), `docs/INFORME_EJ*.md`, métricas | elegir tema, gastar, decidir ante conflicto |
| 2 Estrategia de canal, programación editorial y audiencias | tema, título, miniatura, SEO, colecciones, medición | `docs/ESTRATEGIA_CANAL.md` (acceso a VidIQ/Studio, línea base, criterios, referentes), responde del paquete título+portada (`MINIATURAS.md`, bloque «Dirección creativa»), `metricas.py` | paso 1 y paso 8 |
| 3 Guion, narrativa y retención | promesa, gancho, giros, intención de cada escena | Puertas 0–1; pregunta de giros; «plan narrativo» (abajo) | paso 2 |
| 4 Investigación, rigor y derechos | datos con fuente, licencias, créditos | `licencias.py`, `RECURSOS.md`, revisión cruzada | pasos 2, 3 y 5 |
| 5 Audiovisual | casting, coherencia imagen-locución, ritmo | `coherencia.py`, `identidad.py`, hojas `cast_NN`/`sincronia_NN` | pasos 4–7 |
| 6 Arte y Design System (incluye la dirección de arte de portadas) | piel, tarjetas, legibilidad, ángulo, texto y realización de la miniatura | `docs/DESIGN_SYSTEM.md`, `themes.json`, `cards.py`, `docs/MINIATURAS.md` | al abrir el job y al crear un grafismo |
| 7 Tecnología creativa e IA | generadores, prompts, nuevas herramientas | `fabrica/catalogo.py` (protocolo de prueba aislada), `WEAVE_LOTES.md` | cuando una tarea no tiene buen recurso |
| 8 Vocal, musical y sonora | voz, música, efectos, mezcla | sección «Audio» (abajo), `metricas.py audio` | paso 3 (música primero) y paso 7 |
| 9 Ingeniería y rendimiento | tiempos, tokens, cachés, módulos | sección «Rendimiento» (abajo), `metricas.py`, `regresion` | cada episodio y cada cambio de código |
| 10 Calidad, analítica, aprendizaje | controles, regresión, historial | sección «Clasificación de controles», `tests/regresion.py`, `docs/historial/` | pasos 5, 7 y cierre |

**Plan narrativo (para los especialistas visuales y sonoros).** Por cada bloque del guion, una línea: *qué debe entender* el espectador, *qué debe sentir*, y *qué aporta la imagen que la voz no da* (o «sostener / silencio»). Va en el `plan.md` del job y es lo único que los demás roles necesitan para elegir imagen, prompt, animación, voz y música.

**Plan de tiempo audiovisual (EJ18-D, contra el efecto «metralleta»).** El guion marca, con intención, dónde respira el
documental, y `build.py` lo traduce a unidades del motor:

| Momento | Qué se hace | En el job |
|---|---|---|
| Pregunta, revelación, cita fuerte | pausa perceptible; la música sube | `"gap": 2.0` en la unidad, o unidad `M` sin pista |
| Cambio de época, lugar o capítulo | apertura gráfica sobre imagen + cambio de pista; el título **sigue en pantalla mientras la voz lo dice** | `B` con `offset` + tarjeta `capitulo` como primer plano de la unidad de voz con `"lead": 3` (segundos sin voz antes de hablar). El motor avisa si el título se va y la voz lo repite |
| Pregunta destacada | se prepara con una pausa, aparece **una sola vez**, se deja leer y después queda un espacio | `kw` en un plano; el siguiente respiro sin texto. Repetir el mismo `kw` o `lt` en planos seguidos **bloquea** |
| Tras una explicación compleja | 2–4 s de imagen y música sin voz | `{"k": "M", "secs": 3, "shots": [...]}` |
| Arranque en frío / secuencia visual | ambiente y música antes de la primera palabra | `M` con `amb` |
| Presentación de un documento | el documento se ve antes de leerlo | plano `doc` con ancla un poco antes |
| Entre párrafos | respiración natural de la voz | `"pause_stretch": 1.0` (no comprimir pausas) |

Una frase larga se parte en dos unidades con `"clip": [inicio, duración]` sobre la misma voz: no cuesta voz nueva. Para partir
una locución entera por párrafos (reediciones, EJ19) `fabrica/cortes.py` busca el silencio real de cada frontera; si no lo
hay, no corta. Un tramo sin plano propio se une al vecino: una unidad de voz sin planos **bloquea** el ensayo (el motor
pondría una tarjeta de título del canal).
La duración de cada pausa sale del contenido y la emoción; no hay intervalos fijos. La «Arquitectura vocal» (narrador,
lectores de documentos, citas) y sus reglas están en la sección «Audio».

**Colaboración en un solo flujo:** guionista (pregunta, giros, pausas en el guion) → dirección audiovisual (plan narrativo y
de tiempo) → tecnología creativa (qué recurso o herramienta) → prompts (imágenes IA) → arte (componentes del Design System)
→ voz y sonido (voces, música, efectos, mezcla) → montaje (`build.py`, casting) → calidad (revisión, hojas, mezcla, escucha).

## Clasificación de controles (EJ17)
| Clase | Qué es | Controles | Cómo actúan |
|---|---|---|---|
| Bloqueo técnico | el montaje o el archivo estaría roto | repeticiones, huecos/solapes, plano <0,6 s o >14 s, archivos inexistentes, recurso >3 usos, tarjeta ilegible, tarjeta inexistente (pre-vuelo), desfase de locución fija, orden de puertas, aprobación vencida (huella), entrega sin manifiesto/SHA, URLs temporales | impiden renderizar o entregar |
| Bloqueo factual | dato o identidad falsos | rótulos sin evidencia, identidad (`identidad.py`), dato dudoso sin fuente (revisión cruzada) | impiden renderizar/publicar |
| Bloqueo de publicación | derechos | `licencias.py` (`PUBLICAR: SÍ`), créditos, declaración de IA veraz | impiden publicar |
| Suelo anti-tostón | defecto catastrófico | movimiento <10 % (el único con precedente: 1-12-2026, 0 %) | bloquea; **excepción motivada** `"suelo_movimiento": {"min", "motivo"}` en el job, que queda registrada |
| Indicador editorial | calidad de pantalla | texto/cita/archivo/movimiento/metraje/grafismo/marca vs referencia; texto >60 % (severidad alta) | se miden y se registran en el historial; no bloquean |
| Preferencia de arte | gusto | piel, tipografías, ritmo de tarjetas | criterio de la dirección de arte |

**Evidencia de los suelos (EJ17).** Un fracaso conocido (1-12-2026: 51,6 % de texto, 0 % de movimiento); episodios válidos medidos: `leyenda_negra` 3 % de texto / 65 % de movimiento, `ej13b` 27 % / 44 %, `ej15c` 52 % / 34 % (tramo hecho de tarjetas). El **60 % de texto no tiene precedente que lo respalde** (el episodio malo no lo rebasaba) y un montaje de texto tiene movimiento ≈0, que sí bloquea: por eso pasó de bloqueo a indicador de severidad alta. El **10 % de movimiento** se mantiene como bloqueo porque no hay ningún caso válido por debajo de 34 %, pero podría frenar un documental de fotografía fija deliberada (fotos `flat` cuentan 0): para eso existe la excepción motivada. Las cuotas siguen siendo experimentales hasta tener más episodios (se registran con `metricas.py`).

## Audio: lo técnico y lo artístico
- **Técnico (código, `metricas.py audio`):** sonoridad integrada −18…−14 LUFS (pauta del canal −16), pico real ≤ −1 dBTP, silencios >2 s, desfase de locución fija (`prevuelo.py audio`), integridad del MP3 de cada voz (`voces.py`).
- **Artístico (requiere escucha; el agente no puede escuchar):** naturalidad e interpretación de la voz, ritmo de respiración, adecuación de la banda sonora a cada escena, mezcla de efectos y ambientes. El informe lo marca «escucha pendiente» y se pide una escucha al creador, nunca se da por válido. En una escena decisiva se revisa el fragmento ya mezclado a volumen normal, con la narración de antes y de después (criterio EJ20-C, `docs/PENDIENTES.md`).
- **Arquitectura vocal (EJ18-D):** un narrador con autoridad (Pepe García en historia y política) y, cuando aporte contexto,
  contraste o emoción, **voces de lectura** para documentos, discursos y cartas. Reglas: la lectura sintética se rotula
  «Lectura dramatizada» y nunca se procesa para parecer una grabación de época; no se inventan testimonios ni
  declaraciones de expertos; una grabación auténtica solo si tiene ficha y licencia. Proveedor principal: **ElevenLabs**
  (narrador Pepe García; otras voces de la cuenta para lecturas dramatizadas, documentos y registros distintos, elegidas por
  calidad, interpretación, naturalidad, pronunciación y género). Piper (gratis) quedó **descartado** por falta de
  naturalidad (escucha del creador, EJ18-D); MiniMax es candidato a evaluación y posible migración futura
  (`catalogo.py ficha minimax_tts`). No se cambia de proveedor sin esa evaluación. Pronunciaciones: `docs/LECCIONES_PUBLICACION.md`.
- **Criterios de dirección:** voz según género (grave y sobria para historia/política, más ligera para ciencia); eleven_v4 con puntuación que dirija el ritmo; pausas y silencios decididos por el guion (N/R/P), no por relleno; música elegida **antes** del montaje, una capa por emoción, baja bajo la voz; efectos solo si aportan información o tensión.

## Rendimiento y tokens
- **Continuidad (EJ18-D, causa de las interrupciones de EJ18-B):** el trabajo solo avanza mientras dura un turno del agente; un
  workflow de Actions sigue solo, pero nadie recoge su resultado si el turno ya terminó, y en la interfaz no se ve «Ejecutando».
  Receta: (1) mantener el turno vivo durante las esperas con consultas en primer plano (`until`/`sleep` ≤ 10 min por llamada) en
  lugar de cerrar el turno; (2) mientras corre Actions, avanzar trabajo independiente en local (documentación, fichas, ensayo);
  (3) `jobs/<id>/ESTADO.md` con hecho / en curso (id de la ejecución) / pendiente / siguiente acción, actualizado en cada hito;
  (4) solo si la espera supera la sesión, aviso programado (`send_later`) que reanuda desde `ESTADO.md`. Al usuario se le dice
  siempre cuál de estos estados hay: trabajo en ejecución, operación externa pendiente (id), tarea programada, bloqueo real o
  turno terminado.
- **Ensayo local antes de Actions (EJ18-D):** `python3 fabrica/ensayo.py jobs/<id>` reproduce en segundos las comprobaciones deterministas (recursos, tarjetas, repeticiones, planos largos/cortos, rótulos, respiros y mezcla) con alineación proporcional. En EJ18-B cada defecto se descubría en un casting de Actions distinto (seis castings); el ensayo los adelanta a una sola pasada local.
- **Carga bajo demanda:** el contexto fijo es `CLAUDE.md` (≤60 líneas, lo comprueba R22). Todo lo demás se abre solo en su paso: catálogo (`catalogo.py lista`), manual (`DOCUMENTO_MAESTRO.md` por sección), Design System, RECURSOS (por sección). No se pegan documentos enteros en el contexto.
- **Determinista antes que modelo:** alineación, anclas, revisión, licencias, métricas y regresión son código; el modelo decide guion, casting y juicio editorial. Tareas independientes en paralelo (casting por lotes, voces).
- **Evitar trabajo repetido:** la caché de planos por contenido se conserva entre ejecuciones (`/tmp/fabrica_work/shots` en la caché de Actions); lo ya generado (voces, imágenes aprobadas) no se regenera; el pre-vuelo falla antes de gastar render.
- **Medir:** `python3 fabrica/metricas.py registra jobs/<id> --mp4 ... --creditos N --tokens N --minutos "casting=..,render=.."` añade una línea a `docs/metricas/historial.jsonl`. Créditos, tokens (estimados por el agente) y minutos por fase los anota quien los ve; todo lo demás sale del código. Cuellos de botella conocidos: whisper en CPU y el render de planos en Actions.

## Investigación permanente de tecnologías
`python3 fabrica/catalogo.py lista|ficha|registra|prueba` (50 entradas: recursos, modelos de imagen, voces, vídeo IA, música generativa, motion, herramientas). Protocolo (en la cabecera del módulo): consultar el catálogo → si no hay ajuste, buscar y registrar candidata → probarla **aislada** en rama `prueba-<id>` sin gastar sin permiso → adoptar solo con ventaja medida (calidad, coste, velocidad, fiabilidad) y licencia comercial verificada → descartar con evidencia. Prioridad: gratis y código abierto; de pago de bajo coste cuando el beneficio lo justifique y con permiso explícito para ese gasto (clips de vídeo IA).

**Líneas abiertas de investigación (EJ18-D, bajo demanda):** mapas históricos y geográficos (punto de partida aceptado: `map` con
`pulse`/`links`), motion graphics y animación, documentos animados, retratos y archivo histórico (Biblioteca Virtual de Prensa
Histórica, Hemeroteca de la BNE, Memòria Digital de Catalunya), composición cinematográfica (`parallax.py` 2,5D sin usar aún),
recursos gratuitos, música y efectos. Se evalúa por utilidad real, calidad, coste e integración; la investigación de red se
ejecuta en Actions con `pruebas/` y el workflow `pruebas-fuentes` (salida en la rama `out-pruebas`).

## Roadmap maestro (fases 0–3)
Referencia única: **`docs/ROADMAP_MAESTRO.md`** (misión, fases 0–3 con subfases 0.1–0.11, 1.1–1.8, 2.1–2.6 y 3.1–3.4, estado
verificado de cada capacidad, organigrama de responsables, decisiones que conserva Joaquín y siguiente paso). Documental modelo:
EJ20-C, *Calvo Sotelo*. Pendientes vigentes: `docs/PENDIENTES.md`.

## Voces (ElevenLabs): procedimiento validado
Casting de la voz alterna: muestras de candidatas y confirmación de Joaquín antes de generar bloques completos (`docs/PENDIENTES.md`, decisión 3).
1. Generar con el conector y guardar cada `generation_id` en `jobs/<id>/voz_plan.json` (lo generado no se regenera: créditos). 2. URLs frescas con `creative_get_generations` a `jobs/<id>/voz_urls.json` (fuera de git; caducan ~2 h).
3. `build.py` escribe en `job.json` la ruta `jobs/<id>/voces/vNN.mp3` si la voz ya está en el repo o el marcador `voz:NN`. 4. Workflow `voces` (`fabrica/voces.py`): descarga, valida (cabecera MP3, tamaño, ffprobe), versiona los MP3 y cambia marcadores por rutas.
**Ruta de transferencia comprobada (7-12-2026, EJ21):** los MP3 de Calvo Sotelo y Octubre llegaron con el workflow `voces` lanzado como «Manually run by **xvlerma**» (6 ejecuciones, commits del bot `fabrica`); las URLs firmadas solo viajaron como entrada del workflow. Requisito: sesión GitHub del propietario `xvlerma` (o token válido) para «Run workflow». Con otra cuenta (p. ej. `vergellermatube-debug`, sin escritura) o sin token **no hay dispatch**. Vías descartadas hoy: URLs desde el sandbox (sin red a elevenlabsusercontent.com), `showDirectoryPicker`/«Guardar como» desde Chrome (exige gesto de usuario y diálogo nativo), gist (sandbox sin acceso), URLs en el repo (prohibido). Vía alternativa: Chrome descarga a Descargas y `device_stage_files` (requiere permiso «Permitir» a `C:\Users\verge\Downloads`).
**Vía que funcionó (7-12-2026, EJ21), verificada:** `gh api` de la sesión autentica como `xvlerma` (permisos push/admin; no hace falta sesión web ni Descargas). `POST /repos/xvlerma/fabrica-documentales/actions/workflows/<id>/dispatches` con `ref=main` e `inputs[voces]` = líneas `<n> <url>` → HTTP 204; ejecución 47824809095 (v00) y 47825144198 (v01–v06), éxito; los MP3 llegan por commit del bot a `jobs/ej21/voces/` y se validan con ffprobe/ffmpeg. Para EJ21 se usa `voces_ej21.yml` (baja a la rama `ej21`, enmascara las URLs en el log, no toca `job.json` ni lanza la fábrica). Con la URL «preview» de `creative_get_generations` (≈2 h de vigencia). Comprobar SIEMPRE antes `gh api user -q .login` y `.permissions` del repo.
**Comprobación previa obligatoria (antes de generar un lote):** con UN audio ya existente, comprobar de extremo a extremo ElevenLabs → `jobs/<id>/voces/vNN.mp3` (decodifica con ffprobe y corresponde a su sección). Si falla, resolver el acceso ANTES de gastar créditos.

`fabrica.yml` se niega a arrancar con marcadores `voz:`. Nunca URLs firmadas en el repo.

## Capacidades y madurez (EJ16; estado actualizado en `docs/ROADMAP_MAESTRO.md`)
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
Rige `docs/CARTA_EDITORIAL.md` (desde EJ18-D): las cinco decisiones del plan narrativo (pregunta, ángulo, tesis provisional,
mejor argumento contrario, conclusión) y la tabla de categorías de afirmación en `verificacion.md`. Puerta de guion y de revisión cruzada: el tono sigue la línea vigente para el tipo de tema y NO hay datos sin fuente ni atribuciones inventadas. Un dato dudoso bloquea.

### Shorts (puerta 9) · `python3 fabrica/shorts.py jobs/<id> --dir out` desde `jobs/<id>/shorts.json`; reglas en `docs/SHORTS.md`. «Vídeo relacionado» en Studio es obligatorio.
### Lecciones de publicación: `docs/LECCIONES_PUBLICACION.md`. Aprendizajes de los pilotos: `docs/APRENDIZAJES_PILOTOS.md`.

## Acceso a GitHub por API (regla permanente, EJ21 · 7-12-2026)
1. **Comprobación inicial** (siempre antes de una ejecución que use Actions): `gh api user --jq .login` → cuenta efectiva; `gh api repos/xvlerma/fabrica-documentales --jq .permissions` → lectura/push/admin; `gh api repos/xvlerma/fabrica-documentales/actions/workflows --jq '.workflows[]|[.id,.name]'` → el workflow previsto existe en `main`. Distinguir: leer el repo, poder hacer push y poder lanzar el workflow (un 204 solo acredita recepción; confirmar el ID de ejecución y su resultado). No disparar un render para probar permisos.
2. **Caso EJ21:** `gh api` funcionó como `xvlerma` mientras el Chrome externo mostraba `vergellermatube-debug` y el navegador interno no tenía sesión; el diagnóstico previo («token inválido») era de EJ11/otro turno y no se reverificó (≈1,5 h perdidas). Evidencia: ejecuciones 47824809095 (v00) y 47825144198 (v01–v06), HTTP 204.
3. **Antes de un lote de voces:** probar con un audio ya existente el recorrido completo; revisar rama de destino, entradas y efectos del workflow (`voces.yml` escribe en `main` y al final lanza `fabrica.yml`: usar la variante `voces_<id>.yml`, que baja a la rama del job, enmascara las URLs y no lanza render); registrar el ID de ejecución; comprobar que el MP3 llega al job y decodifica.
4. **Si la API falla:** leer el error actual y probar la vía por proxy autorizada del proyecto; pedir a Joaquín solo cuando se pueda explicar qué acceso falta y por qué impide seguir. Tokens y URLs firmadas nunca en Git ni en logs visibles (`::add-mask::`).
5. **vidIQ y YouTube Studio:** siempre en el Chrome externo de Joaquín; la comprobación de GitHub por API no exige cambiar esas sesiones.

## Autorización de gasto ya concedida (regla permanente, EJ21)
Cuando el encargo ya autoriza proveedor, tipo de recurso y presupuesto acumulado, **consultar esa autorización antes de formular preguntas de gasto**: llevar la cuenta del saldo (`PRESUPUESTO.json`) y continuar de forma autónoma dentro del alcance (en Weave, `weave_run_model` pide `acknowledgedCost`: se repite con el coste cotizado si cabe en el tope). Volver a Joaquín solo para ampliar el alcance o si la aplicación exige realmente una acción suya. Si existe un permiso oficial persistente o por proyecto en la herramienta, identificar su alcance antes de recomendarlo.

## Fase 0 integrada (EJ21)
Procedimiento, puertas y registro por episodio en `docs/FASE0.md` (`fabrica/fase0.py`, `jobs/<id>/fase0.json`). Pruebas R26–R32 en `tests/regresion.py`.

### Recordatorio de suscripción (decisión 11-12-2026; lógica en `fabrica/recordatorio.py`)
Aviso hablado corto, con capa superpuesta, que la fábrica coloca sola según la duración. **El diseño visual lo define Joaquín aparte**: aquí solo está la colocación y el enchufe.
- **Cuándo:** primera aparición entre el 15 y el 25 % del metraje (mín. 90 s, máx. 10 min), en el giro o cierre de bucle más cercano al centro de la ventana (unidades `M`, `T`, cambio de cama `B`, o la unidad marcada `"giro": true`); si no hay giro, en la frontera ordinaria más cercana. Cierre (versión corta) a 20-30 s del final si dura > 6 min. Mitad solo si dura > 30 min. Separación mínima 4 min entre apariciones.
- **Nunca:** justo después de una unidad `"clave": true` o `"recordatorio": "no"`, entre dos unidades `"tension": true`, junto a un clip hablado/testimonio (`R`/`P`), ni con rótulo de nombre, glosario, palabra clave, mapa o tarjeta de datos en el plano que queda debajo.
- **Imagen sin cortar:** el bloque de voz (unidad `N` con `"recordatorio": "larga"|"corta"`) no tiene plano propio; el plano que estaba en pantalla continúa y la capa se superpone (`spec["recordatorio"]` en ese plano; no se parte con tarjeta de cita). No cuenta como tarjeta de título ni de marca ni como repetición (`revision.py` la ignora en las cuotas y las repeticiones; los planos bajo la capa pueden llegar a 16 s).
- **Locución:** larga «Si le está gustando, suscríbase y active la campanita: somos un canal pequeño y nos ayuda mucho.» (≈6 s) y corta «Si le ha gustado, suscríbase: nos ayuda mucho.» (≈4 s), con la voz del narrador del episodio. Audio ya generado, sin regenerar: `jobs/<id>/voces/recordatorio_larga.mp3` / `_corta.mp3`, o `assets/recordatorio/larga.mp3`, o ruta en job.json. `python3 fabrica/recordatorio.py textos` imprime los textos. La música baja con el ducking ordinario. Nada público menciona voces sintéticas.
- **job.json** (opcional; sin la clave el job no cambia): `"recordatorio_suscripcion": true` o `{"activar", "primera", "mitad", "cierre", "version_primera|mitad|cierre", "tiempos": {"primera": s, ...}, "clip_larga", "clip_corta", "croma", "audio_larga", "audio_corta", "texto_larga", "texto_corta", "permitir_marcador"}`.
- **Controles:** `prevuelo.py recordatorio jobs/<id> [--render]` (posición, solapes, separación, locución, clip), `ensayo.py` (coloca y escribe `mezcla.json`), motor (`out/recordatorio.json`, `out/mezcla.json` → sección `recordatorio_suscripcion`) y `revision.py` (bloquea ventana, solape, separación y falta de locución). En casting la falta de locución o de diseño solo avisa; **en render bloquea** (el marcador provisional no sale sin `"permitir_marcador"`).
- **Pruebas:** `tests/regresion/gen_recordatorio.py` genera jobs de 8, 18 y 35 min; regresión R36-R39.
