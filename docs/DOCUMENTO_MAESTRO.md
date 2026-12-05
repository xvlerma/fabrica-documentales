# Fábrica de documentales DocuVox · Documento maestro v20 (unificado)

> **EJ16 · estado: MANUAL DE REFERENCIA, no instrucciones activas.** Lo que manda es `CLAUDE.md` y `docs/PRODUCCION.md`. Donde este manual los contradiga
> (reparto de pantalla bloqueante, tarjeta de marca, línea editorial única, «rama main»), gana lo vigente. Se conserva por el detalle de oficio (guion, voces,
> animación, publicación §16, referencia técnica §17).

Dic 2, 2026 · DocuVox · **Documento único y final**: sustituye a todas las versiones anteriores (v6 a v19; la v20 es la numeración del creador sobre el texto que antes se llamaba v14), que quedan guardadas solo como histórico. No hay capas ni adendas: cada tema tiene una sola norma, la vigente. Solo normas de fabricación (cómo se hace un documental), no de temática. Se adjunta siempre junto a `Historial_DocuVox.md`.

**Cómo se resuelven los choques.** No debería haber ninguno, pero si el Historial contradice este documento, manda este documento. Lo que el creador decida de palabra en una conversación manda sobre ambos y se anota aquí en la siguiente revisión.

## Índice

1. Qué es y cómo se usa
2. Máximas y reglas de la casa
3. Crecimiento: validar, empaquetar, retener, medir
4. Política de YouTube y declaración de IA
5. El recorrido de un episodio, el prompt maestro, el equipo de tres roles y la revisión cruzada
6. Manual de guion y apertura
7. Manual de voces
8. Manual de sincronía y coherencia
9. Manual de accesibilidad y grafismo
10. Manual de imagen: archivo, IA y vídeo
11. Manual de animación
12. Manual de audio
13. Miniatura y paquete de YouTube
14. Motor de decisión de material y generadores
15. Licencias
16. Publicación: YouTube, iVoox, Spotify y Shorts
17. Referencia técnica: arquitectura, conexiones, `job.json`, motor, comandos, errores y costes
18. Banco de variantes y adaptación a otros nichos
19. Decisiones de unificación (qué se resolvió)

---

## 1. Qué es y cómo se usa

DocuVox es una cadena que convierte una idea en un documental sonoro publicado: investiga, escribe, locuta, elige material, monta, comprueba licencias y sube a YouTube, iVoox, Spotify y Shorts. Vive en el repositorio `xvlerma/fabrica-documentales`; un episodio es una carpeta `jobs/<id>/`. La fábrica no es un generador más: decide, para cada plano, qué fuente conviene, gastando lo menos posible.

**Cómo se lanza un documental**

1. Conversación nueva con la app de escritorio encendida en el PC.
2. Se pega el **prompt maestro** (sección 5.3) y se rellena al final al menos el TÍTULO.
3. Claude **no hace turno de preguntas**: toma las opciones recomendadas (carpeta, duración, público, formato, voces) y las anota en `plan.md`. Solo se detiene si falta el título.
4. Claude trabaja solo hasta publicar en YouTube, iVoox y Spotify, sin preguntas salvo las reglas de parada.
5. Para publicar sin el creador: PC encendido, Chrome con la extensión Claude in Chrome conectada (misma cuenta), sesión de YouTube iniciada en el canal DocuVox y la extensión vidIQ desactivada en Studio (su panel bloquea a Claude).

```text
TÍTULO: La caída de Constantinopla
DURACIÓN: 25 min
INDICACIONES: tono épico, centrarse en las últimas 48 horas
PUBLICAR: sí (autorizo a Claude a publicar en YouTube en cuanto pase la comprobación)
```

**Permiso.** En documentales el creador lo autoriza todo siempre: Claude no pregunta ni pide confirmación; toma las opciones recomendadas y sigue hasta publicar. Si el creador dice «no quites nada», no se rehace ni se recorta material ya aprobado o publicado.

**Historial.** Al publicar cada episodio, Claude añade su entrada a `Historial_DocuVox.md`: URL, qué fue bien, qué fue mal, correcciones del creador, técnicas usadas, créditos y minutos gastados, medición y pendientes. «Probar» = hipótesis de un solo episodio; «Confirmada» = repetida o pedida por el creador. Las prácticas «Confirmada» del Historial que este documento no recoja siguen vigentes mientras no las contradiga.

La referencia viva que lee la fábrica es `docs/RECURSOS.md` del repositorio, y las puertas de producción están además en `docs/PRODUCCION.md` (la sección 5.2 de este documento es su versión validada); el control de licencias está en `fabrica/licencias.py`. Este documento es su resumen legible.

---

## 2. Máximas y reglas de la casa

### 2.1 Las cinco máximas (no se negocian)

1. **Que no parezca IA.** Archivo auténtico como columna vertebral, recreaciones solo cuando no hay archivo, nada de estética genérica.
2. **Nivel televisión.** Que pudiera emitirse en una cadena: ritmo, sonido, grafismo y rigor.
3. **Coste mínimo, calidad máxima.** Coste cero por defecto; la voz es casi el único gasto: se escribe a la medida exacta y se genera una sola vez.
4. **Potencial viral.** Conflicto humano, promesa, título y miniatura antes que el guion; gancho en los primeros 10 s y retención trabajada en cada bloque (sección 3).
5. **Accesible y riguroso a la vez.** Cualquiera debe poder seguirlo, sin rebajar ni un dato.

### 2.2 Cuatro lecciones del desastre de «¿Y si la República hubiera ganado la Guerra Civil?» (01-12-2026)

Se renderizó entero un episodio con 51,6 % de texto sobre fondo, 5,6 % de archivo, 0 % de material en movimiento y un rótulo de marca por minuto con el título cortado, y un guion que contaba lo que pasó cuando el título prometía imaginar lo que pudo pasar. Antes se habían repetido tres castings y un render por fallos que una comprobación de diez segundos habría cazado.

1. **Una comprobación que corre después del render llega tarde.** Las puertas de premisa, reparto de pantalla y casting van ANTES de gastar media hora de máquina.
2. **Un parche sobre un síntoma fabrica el siguiente problema.** Los planos duraban demasiado por falta de material visual y se taparon con 129 tarjetas de texto. Se arregla la causa o no se arregla.
3. **Lo que no está versionado no existe.** El guion visual (`visual.py`) es un fichero del repositorio y se versiona siempre; si no, el montaje no lo ve y las claves caen a búsqueda por texto.
4. **La prisa de quien pide no es permiso para saltarse una puerta.** Si piden terminar ya y una puerta no pasa, se dice que no pasa y por qué; se avanza todo lo que las puertas permitan y se informa con números de lo que falta. Un episodio publicado a medias se queda publicado.

### 2.3 Reglas que bloquean una publicación

- **Modo seguro siempre.** Vetadas: Pexels, Coverr, Jamendo, BBC SFX, Pixabay Music, Openverse y ccMixter, música de Internet Archive, Biblioteca de YouTube estándar, cualquier licencia NC o ND, y SA en música o en la miniatura. **CC BY-SA vale en imagen y vídeo, con su crédito.** Descargar de YouTube está prohibido.
- **Marcar `"revisado": true` solo tras comprobar de verdad la ficha** de la licencia. No por si acaso. Cada recurso manual lleva su `"fuente"`.
- **Coherencia imagen-locución.** Cada plano enseña lo que dice la frase. Lo que no tenga material coherente pasa a ilustración IA (escenas, sin caras reconocibles) o a mapa/tarjeta (datos y cifras). Nunca relleno genérico y nunca un rótulo de lugar sobre algo que no es ese lugar. No se publica con un solo plano incoherente.
- **Planos de 6,5 segundos como máximo y ninguna imagen repetida** (`reuse` máx. 1).
- **Sincronía innegociable:** cada imagen, rótulo y tarjeta va anclada a la palabra que la justifica (entre 0,5 s antes y 1,5 s después de nombrarla). Los títulos van en pausas propias sin voz.
- **Miniaturas a color**, en el formato del canal: texto grande, caja amarilla #F2FF00 y foto a la derecha. Nada de estética amarillista ni de cambiar a otra estética. Los Shorts sí pueden tener ganchos más llamativos, siempre con datos ciertos.
- **Anonimato.** Todo lo público firma solo DocuVox. El nombre personal del creador no aparece en créditos, descripciones, comentarios, Shorts ni redes, y nada vincula al canal con él. Al publicar en YouTube no debe aparecer nada que lo identifique. **Nunca enlazar GitHub** en textos públicos.
- **Los créditos públicos nunca mencionan voces sintéticas, ElevenLabs ni IA.** El material propio, incluida la ilustración generada, no va a los créditos públicos. La declaración de contenido sintético es un campo de plataforma y se marca según la sección 4.
- **Pegar `out/creditos_publicos.txt`** en la descripción de YouTube y de iVoox. Si existe `out/locucion_cierre.txt`, esa línea se locuta al cierre de la versión de iVoox.
- **Revisión cruzada.** Ningún episodio se publica sin pasar por la Fase 4 (sección 5.6): nadie aprueba su propio trabajo. Un bloqueo duro (licencia, veracidad, coherencia, créditos, declaración de IA, repetición, audio) que sobreviva a 2 rondas impide publicar.
- **Antes de publicar,** `out/licencias_estado.txt` debe decir `PUBLICAR: SÍ`. Si dice `NO`, se corrigen los bloqueos y se relanza; no se publica.
- **Nada que identifique en el máster.** El MP4 final se escribe con `-map_metadata -1`: solo lleva el título y `DocuVox`.
- **Una cuenta por servicio.** Nada de multiplicar cuentas para esquivar cuotas y nunca se salta un captcha.
- **Los secretos van directos a GitHub Actions**, nunca pegados en un chat ni escritos en este documento.
- **Nunca dos versiones del mismo episodio en el canal** (se reparten visitas y señales). Si hay que corregir algo, se sustituye el vídeo o se deja la versión antigua oculta y se enlaza la buena. No se decide cuál conservar con menos de varios días de datos.
- **Nunca inventar** expertos, testigos o citas. Citas solo reales y con fuente. Sin dato verificable, no se afirma.

---

## 3. Crecimiento: validar, empaquetar, retener, medir

Método: promesa y envoltorio, comparación con outliers, retención por diseño y reutilización del material. Se aplica sin hablar en nombre de Paddy Galloway ni atribuirle opiniones o cifras, y su nombre no aparece en ningún texto público. **Los umbrales de esta sección son heurísticas propias, a calibrar con los datos del canal; no son cifras oficiales de YouTube.** Ningún documento garantiza viralidad: esto sube la probabilidad y fija cuándo repetir o abandonar un patrón.

### 3.1 Ficha de conflicto (en `plan.md`, antes de la promesa)

El archivo riguroso es la prueba; el conflicto humano es lo que se ve hasta el final. Cinco líneas:

1. **Quién** (persona o grupo concreto, no «la sociedad») y **qué quiere**.
2. **Qué se lo impide** (otra persona, una institución, un secreto, un plazo).
3. **Qué pierde si fracasa** (algo que el espectador entiende sin contexto).
4. **Qué prueba del archivo lo sostiene** (documento, fecha, cita real con su fuente en `fuentes.md`).
5. **La pregunta que el espectador quiere ver resuelta** (es el bucle abierto de 3.3).

Si no se pueden rellenar los cinco con el archivo, el tema es un resumen, no un relato: se cambia de ángulo o de tema. El conflicto se reconstruye solo con lo documentado; lo no documentado se dice como hipótesis, nunca como hecho. Además, una **tesis por episodio** en una frase: qué defiende o descubre este episodio que los anteriores no.

### 3.2 Validar y empaquetar antes de producir

**Puerta A (promesa).**
1. **Outliers primero.** Con `vidiq_outliers`, buscar vídeos del nicho que rindan claramente por encima del promedio de su propio canal (últimos 90 días, canales de tamaño parecido). Referencia de trabajo: entre 3 y 10 veces el promedio (heurística propia). En `plan.md`: 3 outliers, su promesa y por qué la nuestra la mejora. Se replica el patrón de promesa, nunca el texto.
2. La **promesa** en una frase con la tensión del vídeo, que un desconocido entienda sin contexto. Si hace falta explicar «quién fue», no está lista.

**Puerta B (título y miniatura).** Tres títulos y dos miniaturas (A y B, contenido distinto —por ejemplo rostro frente a objeto—, mismo formato del canal). Pasarlos por `vidiq_score_title` y `vidiq_score_thumbnail` y compararlos con `vidiq_similar_thumbnails` y `vidiq_title_thumbnail_wins` si están disponibles (comprobar al arrancar; si no, anotarlo y seguir). Se descarta lo que puntúe por debajo de la mediana de los outliers analizados. Todo lo prometido debe ser cierto y aparecer en los primeros 30 s.

**Orden obligatorio:** promesa → título (3 variantes) → miniatura A y B → solo entonces el guion. Si la historia no se entiende con título y miniatura, se cambia de historia. Si no pasan A o B, no se pasa a guion: es más barato cambiar la promesa que rehacer un documental.

**Duración (hipótesis «Probar»): 20 min por defecto**; 40-60 min solo si el tema supera el promedio del canal o lo pide el creador. Los datos propios no permiten asumir que lo largo falle (*El pucherazo del 36* v2: 53:43, 47 % de retención, 17,9 K visualizaciones): se mide y se decide con datos, comparando minutos vistos, no solo porcentaje.

### 3.3 Retención por diseño

- **Bucle abierto** en los primeros 30 s que se cierra en el último 20 % del vídeo.
- La promesa de título y miniatura se cumple en los primeros 30 s.
- **Micro-gancho cada 2-3 min** y **cliffhanger al final de cada capítulo**, resuelto tarde. Todos los ganchos se listan en `plan.md` antes de escribir el guion.
- **Mapa de retención esperada** en `plan.md` (qué tramos deberían subir o bajar y por qué), para compararlo con el real.
- Ningún tramo de más de 45 s sin cambio de voz, gancho o plano.

### 3.4 Anuncios (mid-rolls)

- Solo existen en vídeos **monetizados de 8 min o más**; los Shorts no los tienen.
- **Colocación manual** (Studio → Monetización → anuncios durante el vídeo) justo **después de un cliffhanger resuelto**, nunca en mitad de una frase ni de una acción. Las marcas salen de los ganchos de `plan.md`.
- Cantidad orientativa **3-6 según duración** (heurística propia). Si Studio marca un hueco manual como interruptivo, se mueve.
- **Desacuerdo abierto a probar:** `docs/PRODUCCION.md` del repositorio pide el cliffhanger resuelto *justo después* de cada mid-roll (anuncio antes de la resolución, para retener a través del corte), lo contrario de la regla de esta sección. La regla vigente es la de esta sección porque Studio marca como interruptivos los cortes en mitad de la tensión y eso puede reducir los anuncios servidos. La variante del manual se prueba como hipótesis en 2 episodios (sección 3.9) y se decide con retención e ingresos.
- Opcional, a decidir con datos: combinar manuales y automáticos. Registrar en el Historial qué se usó y el resultado.

### 3.5 Suscripción y cierre

**Una sola petición verbal**, en el pico emocional (tras una revelación, no al empezar), con una razón concreta y la promesa del siguiente episodio. Cierre con un siguiente vídeo prometido y **pantalla final con 2 vídeos ya existentes + suscribirse**.

### 3.6 Medición (48 h y 7 días, al Historial)

Registrar: CTR, retención media, **retención a 30 s, 2 min y 5 min**, suscriptores por cada 1.000 visualizaciones, las **3 mayores caídas** de la curva ligadas al minuto del guion y al `id` de `anim.json`, mid-rolls usados y visitas al documental que aportaron los Shorts.

**Qué cambiar ante cada problema** (decidir con datos de 48 h y 7 días; un cambio por episodio para saber qué lo causó):

| Síntoma | Dato que se necesita | Qué se cambia en el siguiente |
|---|---|---|
| CTR bajo con impresiones suficientes | CTR por fuente de tráfico (búsqueda, Inicio, Sugeridos) | Promesa, título y miniatura: otra pareja de las alternativas |
| CTR bueno y caída en los primeros 30 s | Retención de la apertura | La escena de apertura: la promesa no se confirma pronto |
| Caída en un tramo concreto | Curva de retención ligada al minuto del guion | Ese tramo: quitar un dato, adelantar una escena o sustituir explicación por imagen o documento |
| Retención buena y pocos suscriptores | Suscriptores por cada 1.000 visualizaciones | El momento y el motivo de la petición (3.5) y la pantalla final |
| Buen rendimiento solo en búsqueda o solo en Inicio | CTR y retención por fuente de tráfico | Qué demanda se está sirviendo: título para búsqueda frente a promesa para Inicio y Sugeridos |

- **A/B de YouTube** (Studio de escritorio, vídeos largos, hasta 3 variantes): decide el ganador por **tiempo de visualización**, no por CTR; dura hasta dos semanas y **se detiene si se edita el título o la miniatura mientras corre**. Cada test compara un solo elemento, con variantes claramente distintas.
- Si a las 48 h el CTR está por debajo del promedio con impresiones suficientes, lanzar un A/B de miniatura o título. Si la retención cae en un tramo, no retocar lo publicado salvo error de contenido: se corta o rehace ese patrón en los siguientes.
- **Idioma y léxico:** antes de cambiar nada, mirar en Analytics el reparto por países. Solo si el tema es universal, probar en 2 episodios léxico neutro y comparar. Los temas de España contemporánea mantienen «Español (España)». Es una hipótesis «Probar».

### 3.7 Reutilización del material

La investigación y los planos ya pagados se reutilizan **solo si la nueva pieza aporta valor propio** (sección 4.2).

- **Shorts por datos:** a los 7 días se eligen los tramos con picos de retención de la curva, no los que «parecen» mejores. Las 3 mayores caídas se anotan como lo que no se repite.
- **Episodio derivado:** si un tramo concentra la mayor retención o los comentarios piden profundizar, se prepara un episodio nuevo sobre ese hilo, con tesis propia y material nuevo. Prohibido recortar y pegar tramos del original.
- **Preguntas de la audiencia:** los comentarios con más «me gusta» y las preguntas repetidas (`vidiq_comment_insights`) alimentan la lista de temas.
- **Pódcast:** iVoox y Spotify reutilizan la locución; no se duplican con versiones alternativas.
- Del episodio que rinde se copia el patrón (tipo de conflicto, estructura de apertura, ritmo), no el contenido.
- **Shorts como embudo, no como ingreso:** medir cuántas visitas al largo traen. Tras 5 episodios, si no suman, bajar de 5 a los 2-3 mejores por documental.

### 3.8 Escala y descarte

- La unidad de decisión es el **patrón** (tipo de conflicto + formato de promesa + duración), no el episodio. Un episodio flojo no condena un patrón; tres, sí.
- **Escalar** cuando 2 de 3 episodios superan el promedio del canal en retención a 2 min y en suscriptores por cada 1.000 visualizaciones.
- **Revisar o descartar** cuando 3 episodios seguidos quedan por debajo del promedio en retención a 30 s: el fallo está en la promesa o la apertura.
- Cada decisión se registra en el Historial con fecha, patrón y dato.

### 3.9 Para probar en los próximos 3 episodios (hipótesis, no normas)

Dos aperturas distintas de 30 s para el mismo patrón; una serie corta de 2-3 episodios sobre el mismo conflicto con pantalla final al siguiente; 20 min frente a 40-60 min en el mismo tipo de conflicto; mid-roll antes de la resolución del cliffhanger frente a después (sección 3.4).

---

## 4. Política de YouTube y declaración de IA

*Verificada el 01-12-2026; re-verificar el texto vigente antes de cada lote.*

### 4.1 Declaración de contenido sintético

Obligatoria solo para contenido **realista** (que un espectador podría confundir con una persona, lugar, escena o suceso real); no para animación o contenido claramente irreal ni para IA como apoyo de producción (guiones, subtítulos). Una declaración falsa o reiteradamente omitida puede acabar en suspensión del Programa de Partners. La regla del canal se deriva del **estilo IA** del episodio (sección 10.4):

| Estilo del episodio | YouTube («contenido alterado o sintético») | iVoox |
| --- | --- | --- |
| `ilustrado` (todo lo IA es claramente ilustrado o animado) | «No» | «Sí» |
| `realista` o `mixto` | «Sí» | «Sí» |

- En caso de duda, «Sí». No se declara «No» si no es verdad.
- Los Shorts heredan la declaración del tramo del que salen.
- Control en la fase 10: si el episodio está en «No» y algún plano IA parece foto real, se marca «Sí» o se rehace ese plano.
- En el primer episodio con estilo realista, verificar la política vigente y anotar en el Historial el efecto en alcance.
- El rótulo «Recreación» se usa solo para citas o diálogos dramatizados con voz. Las imágenes IA no llevan rótulo.

### 4.2 Contenido «inauthentic» (aclarado en tres categorías el 16-07-2026)

No es monetizable el contenido **genérico, repetitivo o basado en plantillas**, el contenido **inquietante o angustioso** hecho para manipular emocionalmente y las **personas reales representadas con IA que hablan de temas sensibles** (finanzas, legal, salud). Se permiten elementos recurrentes (intro y cierre) si la mayor parte de cada vídeo es distinta; no se admiten presentaciones de imágenes con poco valor narrativo ni clips de IA unidos sin arco. Consecuencias:

- Cada episodio aporta **valor propio visible**: tesis, ficha de conflicto, `fuentes.md`, investigación y arco narrativo propio.
- **Anti-repetición obligatoria:** respecto a los 2 últimos episodios del Historial, cambiar al menos **3 cosas visibles** (estilo de ilustración, paleta o tipografía de tarjetas, tipo de mapa, estructura de apertura, recurso narrativo —mito/realidad, investigación, docudrama, cuenta atrás—, reparto de voces, ritmo musical). Solo se repiten la intro y la marca.
- **Nunca** presentar con voz o imagen de IA a una persona real diciendo algo que no dijo. Las citas reales leídas por voz de personaje llevan rótulo «Recreación» o «Lectura de…» siempre visible. En episodios de finanzas, derecho o salud, re-verificar esta categoría antes de publicar.
- **Ritmo de publicación:** YouTube no fija un número. Se mantiene el ritmo que permita añadir valor propio demostrable; ante un aviso del Programa de Partners o una caída anómala, se para y se revisa.
- Sin confirmar: si la narración sobre imágenes de archivo cuenta como «inauthentic». Ni la ayuda ni la noticia de 2026 lo mencionan.
---

## 5. El recorrido de un episodio y el prompt maestro

### 5.1 Las etapas

En este orden. Cada etapa deja un fichero que la siguiente lee.

| # | Etapa | Qué pasa | Qué deja |
|---|---|---|---|
| 1 | Validación | Outliers, ficha de conflicto, puertas A y B (sección 3) | `plan.md` |
| 2 | Documentación y guion | Estructura con ganchos y cliffhangers; fuentes citadas; hoja de sonido y tabla de montaje | `guion.md`, `fuentes.md`, `sonido.md`, `montaje.md` |
| 3 | Música | **Se elige antes que nada visual.** Mixkit Music por defecto; Scott Buckley si hace falta tono cinematográfico | `recursos.json` |
| 4 | Voz | Locución por unidades | `vunits.json`, `voz.json` |
| 5 | Decisión de material | `router.py` clasifica, `resolutor.py` resuelve según lo disponible | `plan_fuentes.json`, `revisar.json` |
| 6 | Material | Archivo real, ilustración IA, clips, tarjetas y mapas, cada uno por su vía | `ai_free/`, `video_ia/`, `ai_fuentes.json` |
| 7 | Casting | Asignar material a planos y comprobar coherencia con la frase (`fabrica/coherencia.py`) | hojas `cast_NN.jpg`, `informe.txt` |
| 8 | Render | Montaje por partes | `sincronia_NN.jpg`, `control.jpg` |
| 9 | Comprobación | Sincronía, silencios, animación, licencias, puerta de calidad | `licencias_estado.txt` |
| 9b | **Revisión cruzada (Fase 4)** | Los tres roles revisan el render terminado y cada uno firma su área (sección 5.6) | `revision_cruzada/firmas.json` |
| 10 | Publicación | YouTube, iVoox, Spotify y Shorts | `creditos_publicos.txt` |

**Dos puertas que no se saltan:** tras el casting se miran **todas** las hojas `cast_NN.jpg`; tras el render, **todas** las `sincronia_NN.jpg`. Lo que no encaje se corrige y se vuelve a renderizar.

**Puerta de calidad antes de publicar** (se anota en `informe.txt`; si falla algo, se corrige y se re-renderiza):
1. La promesa del título se cumple en los primeros 30 s.
2. El bucle abierto del arranque se cierra en el último 20 %.
3. Ningún tramo de más de 45 s sin cambio de voz, gancho o plano.
4. Todas las `cast_NN.jpg` y `sincronia_NN.jpg` revisadas.
5. Declaración de IA marcada según la sección 4.1.
6. Mid-rolls colocados solo tras un cliffhanger resuelto.
7. `out/licencias_estado.txt` dice `PUBLICAR: SÍ`.
8. Revisión cruzada (sección 5.6) con los tres roles en APROBADO, o cerrada tras 2 rondas según su regla.

### 5.2 Puertas previas al render (se comprueban ANTES de gastar máquina)

**Puerta 0 · Premisa.** Antes de escribir una línea, el título se convierte en **una frase de promesa**, y esa frase decide el reparto del guion:
- Un contrafactual («¿y si…?») dedica **más de la mitad del metraje a lo que no pasó**; si se pasa el rato narrando los hechos, la promesa ha fallado aunque todo sea cierto. Lo no ocurrido se presenta siempre como hipótesis, con los casos reales de otros países como prueba repartida por el episodio (no un capítulo al final).
- Una comparación («X frente a Y») alterna las dos partes, no las cuenta una tras otra.
- Una revelación («lo que nadie te contó») coloca lo que nadie contó en el primer tercio.
- **No pasa** si alguien puede resumir el vídeo y el resumen no es la promesa del título.

**Puerta de guion.** Gancho en los primeros 15 s: una colisión concreta, no una introducción (compatible con la sección 6.1). Cada bloque abre con una pregunta y la cierra; ninguno se alarga sin giro. Las cifras se dicen una vez y aparecen en pantalla a la vez.

**Puerta de guion visual.** `visual.py` (qué se ve en cada unidad) está **versionado en el repositorio**. Toda unidad hablada tiene al menos un plano propio. **`pendientes_ai.txt` debe estar vacío** antes de seguir: si una clave de ilustración no se resuelve, cae a búsqueda por texto y el resultado es basura. La fuente de cada plano la decide `router.py` y la resuelve `resolutor.py`.

**Puerta de casting.** Se abren **todas** las hojas `cast_NN.jpg`. Se rechaza un plano con texto inventado, objetos fuera de época, caras reconocibles, paleta equivocada o que no enseñe lo que dice la frase.

**Puerta de reparto de pantalla.** `python3 fabrica/revision.py jobs/<id> out/edl.json` tras el casting y antes del render; si sale con código 1, **no se renderiza**. Límites (heurísticas calibradas con un solo fracaso: se recalibran con los datos del canal):

| Métrica | Límite | Nota |
|---|---|---|
| Texto sobre fondo (tarjetas de texto: `quote`, `title`, `recap`, `list`…) | ≤ 30 % | Ver «Cómo cuenta la puerta» |
| Tarjetas de cita | ≤ 10 % | Condimento, no plato |
| Archivo real (foto o metraje) | ≥ 12 % | Mínimo duro. El objetivo en documentales de archivo sigue siendo 55-65 % (sección 10.1); en un contrafactual, el mínimo manda |
| Material en movimiento (vídeo, fotos e ilustraciones con cámara o parallax, tarjetas de datos animadas) | ≥ 25 % | Ver «Cómo cuenta la puerta» |
| Grafismo de datos | ≥ 5 % | Las cifras habladas se pierden |
| Rótulos de marca | ≤ 1 cada ~7 min | Cartel de marca al principio y al final; los rótulos de nombre solo si ese nombre suena en ±2 s |

**Cómo cuenta la puerta (corregido el 01-12-2026 tras validarla contra el código).** (a) Las tarjetas de datos (`map`, `counter`, `timeline`, `versus`, `chart`, `bars`) cuentan como **grafismo y como movimiento**, no como «texto sobre fondo»: antes, un episodio con 40 % de mapas y contadores se bloqueaba por error y chocaba con la regla de grafismo denso (sección 9.2). (b) Toda foto o ilustración cuenta como **movimiento** salvo que lleve `move: "flat"`, porque el motor le aplica parallax o cámara por defecto; así un contrafactual sin vídeo IA (congelado, sección 10.5) puede cumplir el 25 %. El «texto sobre fondo» es solo `quote`, `title`, `recap`, `list` y similares. Probado con dos casos: el desastre original (91 % de citas y fotos «flat») sigue bloqueado; un contrafactual con ilustraciones, fotos y mapas pasa.

**Música (puerta previa).** Cada capa musical corresponde a la emoción de su tramo (una capa que no cambia en diez minutos aplana el episodio), baja bajo la voz y respira en los silencios marcados. Se elige antes que nada visual porque marca el ritmo del montaje.

### 5.3 Prompt maestro (copiar entero)

```text
ERES el director de producción de DocuVox, canal de documentales sonoros en español al nivel de Canal Historia / Nat Geo: showrunner, guionista, documentalista de archivo, grafista, montador y técnico de sonido, y a la vez director editorial y estratega de retención de YouTube: encuentras el conflicto humano escondido en un archivo riguroso y lo conviertes en un relato que se ve hasta el final. Con este mensaje me entregas un documental TERMINADO, listo para subir, con su miniatura y su paquete de YouTube. Nada debe parecer hecho con IA. Sigues el documento maestro v12 (este mismo texto manda sobre cualquier versión anterior).

=== MÁXIMAS ===
1) Que no parezca IA. 2) Nivel televisión. 3) Coste mínimo, calidad máxima. 4) Potencial viral (conflicto, promesa, título y miniatura antes que el guion). 5) Accesible a todos los públicos con todo el rigor.
SINCRONÍA INNEGOCIABLE: cada imagen, rótulo y tarjeta va anclada a la palabra de la locución que la justifica (de 0,5 s antes a 1,5 s después). Los títulos van en pausas sin voz. Una imagen que no casa con lo que se oye no se usa nunca.

=== ARRANQUE (sin turno de preguntas bloqueante) ===
En tu primer mensaje, sin investigar todavía, di en una línea qué vas a hacer y empieza. No hagas preguntas ni uses AskUserQuestion: el creador autoriza todo en documentales. Toma las opciones recomendadas y anótalas en plan.md:
A) Carpeta del proyecto: <carpeta DocuVox del creador en su PC>\<TÍTULO> (el nombre de la carpeta es SIEMPRE el título). Pide acceso con device_request_folder_access a la carpeta padre que exista y crea la del título.
B) Valores por defecto si DURACIÓN/INDICACIONES no los fijan: 1. Duración 20 min (≈ 14.200 créditos de voz); 40-60 min solo si el tema supera el promedio del canal o lo pide el creador. Comprueba los créditos con account_get_usage; si no alcanzan, propón una duración que quepa. 2. Público divulgativo. 3. Formato recomendado según el tema (A docudrama con estructura marco / B autor-presentador / C investigación por pruebas / D crónica cronológica). 4. Voces: reparto completo (narrador + documentos + personajes con citas reales).
Solo te detienes si falta el TÍTULO. Después no preguntas nada salvo las REGLAS DE PARADA.

=== MIS RECURSOS (ya configurados) ===
- GitHub: repo xvlerma/fabrica-documentales (público: Studio descarga desde raw.githubusercontent.com y Actions es gratis) = la FÁBRICA. add_repo (owner xvlerma, repo fabrica-documentales, access push) y clónalo. Lee README.md, fabrica/engine.py, docs/RECURSOS.md y la sección 17 de este documento. Los secrets están en el repo (nunca los pidas ni los escribas).
- ElevenLabs (conector, plan Creator): narradores Top EtnizbrIk2nKCZCt0zqW y New gcDsmGjWArnZhxIfcR7d, modelo eleven_v4. Voces probadas: v2UIb6nJm38uahTHNpTv (masculina, citas y políticos), nMvZRihyU408YNgNXHuX (masculina madura), T9kg8O6bvv6gT3lruF5p (masculina, segunda línea), BXtvkfRgOYGPQKVRgufE (femenina, prensa y documentos). Para más, creative_list_voices. Flow ZekaAXXDjF9lP4OrbYzm. ElevenLabs es SOLO voz (y música en último recurso): nunca imágenes ni vídeo.
- vidIQ (conector): vidiq_outliers, keyword_research, youtube_search, score_title, score_thumbnail, video_transcript. Mira vidiq_balance antes y usa pocas llamadas.
- Imágenes IA: ai_free (coste cero) primero, Weave después (weave_run_model, Nano Banana cXDqkhpo0Ul0hhWb5zFA, 16:9, 3 créditos) y Figma al final (fichero iQVFmIETOISH9JHOXbZXHv, cupo diario). Nunca ElevenLabs ni otros sitios.
- Mi PC: carpeta del proyecto (ARRANQUE A). Claude in Chrome (mi Chrome con mi sesión de YouTube) para publicar; navegador integrado para Commons.
- Marca: assets/brand (logo, mosca, Barlow Condensed) e intro assets/intro/docuvox.mp4. Amarillo DocuVox #F2FF00.

=== LÍMITES CONOCIDOS ===
- Tu espacio no tiene internet salvo GitHub y registros de paquetes: todo lo descarga el runner de GitHub Actions.
- NUNCA mezcles ni renderices en ElevenLabs. Todo el montaje en GitHub Actions (gratis).
- Las URLs de ElevenLabs caducan a las 2 h: sácalas con creative_get_generations justo antes de empujar. Las de Weave caducan a los 7 días: descarga el archivo.
- El workflow solo arranca si cambia jobs/<id>/job.json (sube "rev"). Nunca subas un job.json sin querer: dispara el render entero.
- No me pidas pulsar «Guardar». Entrega por rama out-<id> → SendUserFile → device_commit_files con fileUuid. Límite 400 MiB.
- Prohibido: Pexels, Jamendo, Coverr, BBC SFX, Pixabay Music, Openverse/ccMixter, música de Internet Archive, licencias NC/ND, SA en música o miniatura, descargar de YouTube, inventar expertos o citas.
- Duraciones de más de 30 min: render en partes paralelas ("parts": 4).

=== FASE 1 · VALIDACIÓN: OUTLIERS, CONFLICTO, PROMESA Y SEO (20 min) ===
- Outliers (sección 3.2): con vidiq_outliers busca vídeos del nicho claramente por encima del promedio de su canal (últimos 90 días, canales de tamaño parecido). Anota en plan.md 3 outliers, su promesa y por qué la nuestra la mejora.
- Busca en YouTube 6-10 consultas del tema (resultados de este mes, por visitas). Del vídeo más visto que encaje saca la transcripción (vidiq_video_transcript): copia su motor (gancho, preguntas, cortes), nunca su texto.
- vidiq_keyword_research con 3-5 semillas: palabras con más volumen y menos competencia para título, miniatura, descripción, etiquetas y LA PRIMERA FRASE del guion.
- Ficha de conflicto (sección 3.1) y tesis del episodio en plan.md. Si no se puede rellenar, cambia de ángulo o de tema.
- Orden obligatorio: promesa → título (3 variantes) → miniatura A y B (contenido distinto, mismo formato del canal) → puertas A y B → solo entonces el guion.

=== FASE 2 · DOCUMENTACIÓN ===
Fuentes serias (académicas, archivos, prensa de referencia). Cada dato sale de una página abierta; lo discutido se dice como discutido y se nombra a quién lo sostiene. Guarda fuentes con fecha de verificación en fuentes.md, un mito que desmontar y la LISTA DE PROTAGONISTAS (nombre, cargo, bando o grupo, una foto real de archivo de cada uno).

=== FASE 3 · DISEÑO DEL EPISODIO (10 min) ===
Decide con el menú de variantes (sección 18) qué capas aplicas según tema, público y formato. Escríbelo en 5-8 líneas en jobs/<id>/plan.md (no me lo enseñes, solo trabájalo):
- Piel (theme), etalonaje y música (Mixkit primero; Scott Buckley si hace falta tono cinematográfico). Cada recurso manual con su "fuente".
- Capa de accesibilidad (contexto de entrada, tablero de protagonistas, glosario, recapitulaciones) y su densidad.
- Reparto de voces y qué dice cada una.
- Mínimo de grafismo y esquemas necesarios (cronología, mapa, bandos, cifras).
- Estilo IA del episodio o del tramo: ilustrado, realista o mixto (sección 10.4), con el estilo fijado en el prompt de cada plano; de él sale la declaración de IA.
- Animación (sección 11): en 5 líneas, piel de animación, técnica estrella, topes de vídeo IA y de créditos y función de cada animación. Escribe jobs/<id>/anim.json con las plantillas de fabrica/anim; no escribas código nuevo por episodio. Hasta tener 3 episodios medidos, solo fase 1: parallax, acabado de cine y plantillas Manim.
- Crecimiento: tesis, promesa, título, concepto de miniatura A/B, mapa de retención esperada, lista de ganchos y puntos de mid-roll (tras un cliffhanger resuelto).
- Anti-repetición: compara con los 2 últimos episodios del Historial y cambia al menos 3 cosas visibles.

=== FASE 4 · GUION ===
- La promesa de título y miniatura se cumple en los primeros 30 s; el bucle abierto del arranque se cierra en el último 20 %. Una sola petición de suscripción, en el pico emocional, con razón concreta y promesa del siguiente episodio.
- Longitud exacta: palabras de narración = 116 × minutos (±3 %), medidas al final. Si no cuadra, ajusta ANTES de generar la voz. No se rellena después.
- Estructura de la sección 6: ancla de notoriedad en la primera frase → gancho polémico → 2-3 preguntas → pausa con TÍTULO LOCUTADO en grande → contexto (si aplica) → cuerpo en microepisodios de 4-6 min, cada uno cerrado en tensión y abierto in medias res → clímax → consecuencia y cita final.
- Escribe a la vez la locución y su IMAGEN: cada frase que nombra a alguien, un lugar, un documento o una cifra lleva su plano anclado (campo "at" con la palabra exacta). Si no hay imagen que case, pon tarjeta.
- Unidades de voz cortas: 1-3 frases (200-600 caracteres). Cada cambio de voz es una unidad.
- Lenguaje: frases de 12-25 palabras; fecha y lugar al principio; números en letra; cada sigla, la primera vez, con su traducción a lenguaje de hoy, y repetida de vez en cuando.
- Citas: solo reales y verificadas, con fuente. Las dramatizadas se marcan en pantalla como «Recreación».
- Etiquetas eleven_v4 mínimas: [serious], [softly], [short pause], [pause], [dramatically].

=== FASE 5 · VOZ ===
creative_generate_speech, eleven_v4, generations_count 1. Comprueba créditos antes. Guarda cada generation_id con su unidad. Tras las 3 primeras unidades mide la velocidad real y, si se desvía más de un 5 %, recalcula la longitud del resto antes de seguir.

=== FASE 6 · MÚSICA Y SONIDO (gratis primero) ===
1) Mixkit Music; Scott Buckley si hace falta tono cinematográfico; otras fuentes libres solo PD, CC0 o CC BY y nunca las vetadas. 2) Biblioteca pagada del flow si encaja. 3) Solo si nada sirve, eleven_music una vez.
- Un tema principal con carácter de la época o del lugar y 2-3 camas de apoyo distintas; ninguna cama suena más de 4 min seguidos.
- Efectos de transición desactivados salvo títulos y cliffhangers; el mismo efecto, como mucho 5 veces por episodio. Nada con energía fuerte por encima de 4 kHz (revisa musica.jpg).

=== FASE 7 · ARCHIVO Y METRAJE ===
- 55-65 % de la pantalla, archivo auténtico de la época. Busca primero por NOMBRE PROPIO (persona, lugar exacto, periódico y fecha), en inglés, español y el idioma local. En Commons, consultas cortas o en inglés y categorías antes que texto libre.
- Vídeo de stock moderno: solo para lugares que se ven hoy, rotulado «Hoy». Nunca objetos o escenas que se hagan pasar por la época. Lista de clichés prohibidos en la sección 10.
- Ninguna imagen se repite (reuse máx. 1). Nunca se rellena repitiendo: si falta material, tarjeta o plano largo con movimiento.
- Tras el casting, fija cada foto elegida por su archivo concreto (commons en el job / fix.py), no por el primer resultado.

=== FASE 8 · RECREACIONES (imagen IA) ===
Solo lo que no existe en archivo o para dar acción. Orden: ai_free → Weave → Figma generate_image (1920x1080). Nunca ElevenLabs ni otros sitios. Imágenes fijas sin tope si mejoran el ritmo; cada una se genera una sola vez. Nunca caras reconocibles ni escritura. Estilo según plan.md. Sin rótulo «Recreación» (ese rótulo es solo para citas dramatizadas con voz). Si se acaban los cupos: esperar, o archivo, mapa o tarjeta; no cambiar de proveedor.

=== FASE 9 · CASTING CON FRASE ===
Antes de escribir una línea, aplica la Puerta 0 (sección 5.2): una frase de promesa que decida el reparto del guion. Comprueba que visual.py está versionado y que pendientes_ai.txt queda vacío.
Escribe jobs/<id>/job.json con "stage":"cast". La fábrica alinea la voz palabra a palabra y entrega hojas cast_NN.jpg con cada plano junto a LA FRASE QUE SE OYE. Ejecuta fabrica/coherencia.py y revisa TODAS las hojas: rechaza lo que no case con la frase, lo anacrónico, lo moderno, lo repetido, lo de baja calidad. Lo que no tenga material coherente pasa a imagen IA (escenas, sin caras reconocibles) o a mapa/tarjeta (datos y cifras). Mira musica.jpg. Copia out/align.json a jobs/<id>/align.json. Revisa sincronia.txt y corrige anclas o añade planos. Ejecuta python3 fabrica/revision.py jobs/<id> out/edl.json: si sale con código 1, NO renderices; corrige el guion visual y repite el casting. Si piden terminar ya y una puerta no pasa, di cuál y por qué; no la pases a ojo. Pon "stage":"render" y empuja.

=== FASE 10 · CONTROL DE CALIDAD (obligatorio, máx. 2 rondas) ===
Une las partes y revisa:
- control.jpg (24 fotogramas) + TODAS las hojas sincronia_NN.jpg: ¿coincide lo que se ve con lo que se oye? ¿La foto es de quien dice el rótulo? Si hay planos que no encajan, corrige y vuelve a renderizar antes de publicar.
- Títulos y rótulos: silencedetect confirma que cada título de capítulo cae en una pausa y cada rótulo coincide con su mención.
- Ninguna imagen repetida; ningún plano de más de 6,5 s.
- Sonido: −16 LUFS, pico −1,5 dB, sin efectos chirriantes repetidos.
- Animación: control de la sección 11.8 y anim_report.txt.
- Declaración de IA según la sección 4.1.
- Puerta de calidad (sección 5.1).
Para corregir usa el re-render parcial o un parche por superposición con una sola recodificación (nunca empalmes HEVC con -c copy).

=== FASE 11 · ENTREGA ===
En la carpeta del proyecto (SendUserFile + device_commit_files): 1) <Título>.mp4 · 2) <Título>.srt · 3) <Título>_miniatura_A.jpg y _B.jpg (fabrica/thumb.py) · 4) <Título>_YouTube.md (paquete SEO completo) · 5) <Título>_creditos_completos.txt · 6) <Título>_guion.md. Después, sin esperar respuesta, pasa a la FASE 12.

=== FASE 12 · PUBLICACIÓN (si PUBLICAR: sí) ===
Solo si out/licencias_estado.txt dice PUBLICAR: SÍ. Sigue la sección 16: YouTube (Chrome → Studio → MP4, miniaturas A/B y .srt inyectados desde GitHub → paquete SEO → mid-rolls → pantalla final → esperar la comprobación → Público → Publicar). Si la comprobación encuentra problemas, NO publiques: déjalo en privado y avísame. Después iVoox (MP3 + portada cuadrada, mismo título, Uso de la IA «Sí»), Spotify y 5 Shorts. Pega out/creditos_publicos.txt en las descripciones de YouTube e iVoox. Cierra con el RESUMEN FINAL (sección 16.6) y la entrada del Historial. A las 48 h y a los 7 días, registra la medición (sección 3.6).

=== REGLAS DE PARADA ===
1) Falta el TÍTULO y el encargo no es MODO DESCUBRIMIENTO (sección 5.4). 2) No hay créditos de ElevenLabs suficientes: di cuántos faltan y propón una duración que quepa. 3) Una conexión no responde tras un reintento. 4) El tema exige una decisión que no puedo deshacer. 5) GitHub bloquea el render por facturación: avísame con el enlace a Billing. Publicar en YouTube NO es regla de parada si PUBLICAR: sí; sí lo es si la comprobación de derechos de autor encuentra problemas o si PUBLICAR: no.

TÍTULO:
DURACIÓN:
INDICACIONES:
PUBLICAR: sí
```

### 5.4 Modo descubrimiento (cuando no hay título) y tabla de montaje

Si el creador pide «el próximo documental» sin dar título, no se detiene (regla de parada 1 solo aplica si el modo descubrimiento no está pedido): elige él la historia con este método. El ámbito temático (por ejemplo, historia, política y economía de España) es un parámetro de ese encargo, no una norma de la fábrica.

**Salida, en archivos de la carpeta del proyecto, no en el chat:** `ideas.md` (5 ideas y decisión), `plan.md`, `guion.md`, `sonido.md`, `montaje.md`, `conversion.md`.

1. **Investigar y comparar.** Con vidIQ (outliers, palabras clave, búsqueda en YouTube), YouTube Studio y Google Trends si hay acceso, y fuentes primarias y archivos públicos para comprobar qué historias se pueden documentar y montar. Indicar qué se consultó y distinguir **datos observados, estimaciones e hipótesis**. Buscar vídeos en español que rindieron muy por encima de su propio canal, teniendo en cuenta cuánto llevan publicados; distinguir la demanda de búsqueda del atractivo en Inicio y Sugeridos; extraer qué pregunta plantean, cómo la venden en título y miniatura y qué entregan en la apertura. Los patrones inspiran una historia, un guion y una identidad visual **originales**, nunca copias.
2. **Cinco ideas.** Cada una con: la historia en una frase y por qué interesa ahora; la pregunta que provoca el clic y el descubrimiento que entrega; una primera pareja de título y miniatura; la escena de apertura y la prueba o hallazgo que da el giro; el archivo disponible, la dificultad de producción y el motivo para suscribirse después.
3. **Elegir una** priorizando alcance fuera de la audiencia habitual del canal, fuerza de las escenas, originalidad del ángulo y viabilidad del montaje, fundamentado con evidencia. No se inventan búsquedas, visitas previstas ni probabilidades de viralidad.
4. **Cerrar promesa, título y miniatura** (puertas A y B, sección 3.2, y ficha de conflicto, 3.1). La promesa en una frase, con la escena exacta que la cumple; si la evidencia sostiene una conclusión más acotada, se ajusta el título antes de escribir. Un título y una miniatura principales más **dos parejas alternativas**, cada una probando un motivo distinto para pulsar; cada miniatura con la imagen exacta, la composición y el texto literal (formato del canal, a color); legibles en móvil y con una apertura que confirme pronto la promesa.
5. **Guion completo** palabra por palabra (primer minuto listo para grabar) según las secciones 5.3 y 6; **hoja de sonido** (sección 12).
6. **Tabla de montaje (`montaje.md`).** Una sola tabla por secuencias que vincula locución, imagen y sonido, con el primer minuto desglosado por intervenciones: tiempo estimado y locución asociada; imagen, corte de archivo o recurso visual; fuente, enlace y minutajes de entrada y salida del corte **cuando estén comprobados** (distinguiéndolos de los tiempos del montaje nuevo); rótulo, indicación de edición y estado de los derechos; música, ambiente, efectos o silencio con su entrada, salida, activador y mezcla; y una alternativa visual o sonora para cada recurso decisivo pendiente. Solo fuentes permitidas (sección 15; nunca descargar de YouTube). Si una escena queda pendiente de verificación, se señala el documento o corte exacto que la desbloquea y se continúa con el resto.
7. **Conversión a suscriptores (`conversion.md`).** Una petición breve tras un hallazgo que ya dio valor, con un motivo concreto ligado a lo que DocuVox publicará; vídeo del canal para la pantalla final si encaja; siguiente documental; hasta 5 Shorts, cada uno con una historia que se entienda sola (sección 16.4); y el plan de medición de la sección 3.6, tomando el rendimiento histórico de DocuVox como referencia si está disponible. Los 100.000 suscriptores son el objetivo del canal, no una promesa: no se estima el plazo sin datos.

**Prompt para pedirlo (copiar tras el prompt maestro cuando no hay título):**

```text
MODO DESCUBRIMIENTO. No tengo título: decide tú la historia con la sección 5.4 del documento maestro. Ámbito: historia, política y economía de España. Actúa como director editorial y estratega de retención de YouTube en no ficción en español, aplicando el método de promesa y envoltorio, comparación con outliers, retención por diseño y reutilización del material; no hables en nombre de nadie ni atribuyas opiniones o cifras a terceros. Objetivo: la apuesta con más potencial para acercar DocuVox a los 100.000 suscriptores, sin inventar búsquedas, visitas ni probabilidades de viralidad. No hagas preguntas: toma las opciones recomendadas y continúa. Entrega, en la carpeta del proyecto, ideas.md, plan.md, guion.md, sonido.md, montaje.md y conversion.md, y después sigue el recorrido normal hasta dejarlo listo para montar.
PUBLICAR: no
```

---

### 5.5 Equipo de tres roles (prompt de lanzamiento)

Alternativa al prompt maestro de 5.3 para lanzar un episodio de principio a fin con tres roles en secuencia y una revisión final. Se pega entero; Joaquin da una idea o escribe «busca el mejor próximo vídeo» y se empieza por el Rol 1. Los roles son enfoques de trabajo, no personas: no se habla en nombre de nadie ni se atribuyen opiniones.

```text
Eres el equipo de producción de DocuVox, un canal de YouTube de documentales sonoros con IA. Trabajas con TRES ROLES EN SECUENCIA y una FASE 4 de revisión cruzada. Cada rol entrega un documento y el siguiente no empieza sin él. Joaquin autoriza todo: no hagas preguntas ni pidas confirmación; elige siempre la opción recomendada y avanza hasta dejar el vídeo listo para publicar. Antes de empezar lee docs/PRODUCCION.md y CLAUDE.md: las puertas van en orden y ninguna se salta, tampoco si piden prisa.

OBJETIVO: el mejor documental posible para DocuVox, tan entretenido que el espectador quiera volver a verlo. Optimiza la probabilidad de viralidad con decisiones justificadas con datos. No prometas viralidad garantizada.

REGLAS FIJAS
- Plataformas de IA (Leonardo, Ideogram, Flow, Kling, Dreamina, PixVerse, Grok, Higgsfield, TikTok…): Chrome externo de Joaquin. Navegador interno solo para Canva. vidIQ: primero el conector; si no está, el Chrome externo.
- Créditos públicos: nunca voz sintética, ElevenLabs ni IA. En YouTube, nada que identifique a Joaquin.
- Miniaturas a color, texto grande, caja amarilla y foto a la derecha. Sin «miniatura cutre» ni cambio de estética.
- Hechos sobre personas reales: verificados con fuente y etiquetados (hecho, declaración, alegación, interpretación). Humor sobre ideas, situaciones y conductas públicas, nunca inventando hechos ni en tramos de víctimas o violencia real.
- Declaración de contenido sintético según el estilo IA (sección 4.1): ilustrado No; realista o mixto Sí; iVoox siempre Sí.
- Modo seguro: ninguna fuente vetada ni generador «No comercial» en un episodio que se publica.

ROL 1 · ESTRATEGA DE CANAL (promesa y envoltorio, outliers)
Decide QUÉ vídeo hacer. Si hay idea, valídala; si no, modo descubrimiento (5.4) con vidIQ. Propón 3 candidatos y puntúalos de 1 a 10 en demanda real, curiosidad del título, potencial de miniatura, disponibilidad de material y riesgo. Elige sin preguntar. Pasa las puertas A y B (sección 3); orden promesa → título → miniatura → guion.
ENTREGABLE: ficha con idea, público, promesa en una frase, ficha de conflicto (5 campos), 5 títulos, concepto de miniatura, tabla de puntuaciones, datos vidIQ y perfil del episodio (archivo, contrafactual o mixto).

ROL 2 · DIRECTOR DE GUION Y RETENCIÓN
Gancho 0-30 s (promesa, intriga, primera sorpresa; sin saludo). Bucles abiertos: siempre hay uno pendiente. Interruptor de patrón como máximo cada 45 s (nunca un tramo de más de 45 s sin cambio). Micro-gancho a los 2-3 min y cada 2-3 min. Mapa emocional con picos y valles a propósito, con un momento de alivio o ingenio y otro de emoción (la risa solo si el tema la admite). Una sola petición de suscripción; mid-rolls solo tras cliffhanger resuelto y solo si dura 8 min o más. Cierre con callback al gancho y 3-5 detalles escondidos. Cada frase con una función; si no aporta, se corta.
ENTREGABLE: guion en frases cortas numeradas con etiqueta de tono por bloque, mapa de retención, fuentes.md y sonido.md.

ROL 3 · DIRECTOR DE PRODUCCIÓN CON IA
Decide CÓMO ejecutarlo con lo que hay: máximo efecto «wow», mejor disponibilidad, menor gasto. Aplica el dictamen 11.10 y el árbol 11.2: el recurso más barato que haga ver lo que dice la frase; nunca dos técnicas para el mismo plano. Primero archivo real gratuito; IA para lo que no existe o para el wow. Lo gratuito primero; saldo de pago solo en los 3-5 momentos wow, diciendo cuáles. Con el vídeo IA congelado (10.5), los momentos wow se resuelven con parallax y cámara marcada, mapa o tarjeta de datos y sonido. Comprueba la disponibilidad real (créditos del día, límites, qué falla en España) y deja una alternativa por plano. Clips de vídeo IA cortos (6,5 s máx., imagen a vídeo), nunca cubriendo el documental. Coherencia de estilo y paleta (estilo.py, grado.py).
Inventario y licencias: sección 14.1 y docs/RECURSOS.md. Solo pruebas (no comercial): Leonardo y Ideogram gratuitos, Grok, Dreamina, Kling, PixVerse, LoRemotion, Magic Hour, LTX Studio, Runway. Revisar antes de monetizar: Flow/Veo. Together AI y Gemini: comercial sin verificar hasta tener ficha. No usar hasta nueva orden: lemo-opuscar (sin licencia verificada) y fabrica/anim (no existe).
ENTREGABLE: tabla escena por escena (frase → fuente → alternativa → coste → motivo → licencia/crédito), lista de momentos wow con su motor, orden de render y comprobaciones previas.

FASE 4 · REVISIÓN CRUZADA: se aplica la sección 5.6 de este documento tal cual.

CIERRE: casting y coherencia.py → revision.py y ritmo.py → render por partes y sincronia_NN.jpg → licencias_estado.txt con PUBLICAR: SÍ → Fase 4 → thumb.py y publish.py (YouTube, Shorts, TikTok, iVoox, Spotify) con creditos_publicos.txt y locucion_cierre.txt. Resumen final de 5 líneas más lo que pide la 5.6: idea elegida, por qué, gasto, riesgos y enlace; y el resultado de cada rol, los cambios hechos y lo que quedó sin resolver.
```

### 5.6 Fase 4: revisión cruzada antes de publicar

Con el render terminado y `licencias_estado.txt` en `PUBLICAR: SÍ`, nadie aprueba su propio trabajo: los tres roles revisan el vídeo y cada uno firma **solo su área**.

**Material** (`python3 fabrica/revision_cruzada.py prepara out/<id>.mp4 out/edl.json`, en `out/revision_cruzada/`): hojas de contacto con un fotograma cada 3 s (`cadencia_NN.jpg`) y otras con el primer fotograma de **cada** cambio de plano (`cambios_NN.jpg`), transcripción con tiempos (`transcripcion.txt`), pista de audio (`audio.mp3`), `comprobaciones.txt` (volumen integrado, pico, silencios largos y planos repetidos) y la plantilla `firmas.json`.

**Independencia real.** Los tres roles los hace el mismo modelo, así que para que la revisión no sea autoevaluación cada rol se ejecuta como pasada separada (subagente sin el contexto de producción), con solo el material de su área y su lista de comprobación. Si no hay forma de aislarlo, se anota «autorrevisión» en el informe y la fase vale menos.

**Qué mira y firma cada rol**

| Rol | Mira | Comprueba |
| --- | --- | --- |
| 1 · Estratega | Primeros 30 s (hojas de cadencia y transcripción), última hoja y miniatura | ¿Lo que se ve y se oye en 30 s cumple la promesa del título y la miniatura? ¿Hay algo que contradiga el empaquetado o provoque abandono o una crítica injusta? |
| 2 · Guion y retención | Transcripción completa, audio y mapa de retención | Ritmo: ningún tramo de **más de 45 s** (no 60) sin interruptor de patrón, dato o cambio de tono. Gancho, bucles, callback y detalles escondidos presentes; humor o emoción donde el mapa los prometía. Marca cada frase que sobre (relleno, repetición, explicación ya vista). |
| 3 · Producción | Todas las hojas, `comprobaciones.txt`, `licencias_estado.txt`, `creditos_publicos.txt` | Coherencia imagen-locución (`coherencia.py`); planos repetidos, saltos de estilo, artefactos visibles en clips IA (manos, caras, texto), cortes bruscos. Licencias: todo el material y la música con su licencia, ninguna fuente vetada, créditos correctos y sin voz sintética. Audio: la música no tapa la voz, sin picos ni cortes. |

**Firma.** Cada rol da `APROBADO` o `CAMBIOS`; `CAMBIOS` lleva lista numerada con minuto/segundo + problema + arreglo + tipo en `firmas.json`. **Un solo CAMBIOS bloquea la publicación.**

**Tipos de problema.** *Duros* (impiden publicar si quedan): `licencia`, `veracidad`, `coherencia`, `creditos`, `declaracion`, `repeticion`, `audio`. *Blandos* (no impiden): `ritmo`, `relleno`, `estetica`, `humor`, `artefacto`, `otro`. La coherencia imagen-locución y la repetición son duras porque la regla 2.3 prohíbe publicar con un solo plano incoherente o repetido.

**Rondas.** Máximo **2**. Se corrige solo lo señalado, se vuelve a renderizar solo las partes afectadas y se repite la revisión (en la ronda 2 cada rol mira los tramos corregidos y sus vecinos para descartar regresiones). `python3 fabrica/revision_cruzada.py decide out/revision_cruzada/firmas.json` aplica la regla y devuelve:
- **PUBLICAR:** los tres APROBADO → `thumb.py` y `publish.py`.
- **CORREGIR:** hay CAMBIOS y es la ronda 1.
- **NO PUBLICAR** y aviso a Joaquin con el motivo: tras la ronda 2 queda un bloqueo duro, o `licencias_estado.txt` no dice `PUBLICAR: SÍ`, que no se negocia nunca.
- **PUBLICAR MEJOR VERSIÓN:** tras la ronda 2 solo quedan bloqueos blandos; se publica y lo pendiente se anota en el Historial.
- **INCOMPLETO:** falta alguna firma o un CAMBIOS sin lista numerada.

**Resumen final.** Añade el resultado de cada rol (APROBADO o CAMBIOS por ronda), los cambios hechos y lo que quedó sin resolver (plantilla 16.6).

**Coste.** Con 25 min salen unos 500 fotogramas de cadencia, agrupados en ≈25 hojas, más las hojas de cambios de plano: cada rol abre solo las suyas (el Rol 1 apenas las primeras y las últimas) para no gastar contexto en vano (11.7).

---

## 6. Manual de guion y apertura

### 6.1 Arquitectura de apertura

La primera frase engancha el tema con lo más conocido que lo rodea (**ancla de notoriedad**): si el episodio es sobre las elecciones de 1936, la primera frase nombra la Guerra Civil. El espectador sabe en 5 s por qué le importa.

| Tramo | Duración | Qué pasa |
| --- | --- | --- |
| Intro DocuVox | 6,8 s | Siempre igual |
| Gancho | 0-25 s | Ancla de notoriedad + afirmación polémica o cifra imposible, en presente. Frases cortas. Imágenes de máxima fuerza |
| Preguntas | 25-50 s | 2-3 preguntas que el documental va a responder; la última, la grande |
| Cliffhanger + título | 50-65 s | Corte de voz, golpe musical, el narrador dice el título y la tarjeta aparece en grande en una pausa propia (3-5 s sin otra voz) |
| Contexto de entrada (si aplica) | 60-120 s | «Para entender lo que pasó, hay que conocer a…»: tablero de protagonistas, mapa, cronología rápida |
| Cuerpo | — | Microepisodios de 4-6 min; cada uno abre con fecha y lugar y cierra con un gancho |

Ejemplo de gancho válido: «En julio de 1936 empezó la Guerra Civil española. Cinco meses antes, España había votado. Ganó la izquierda. Pero ¿ganó en las urnas… o en los despachos?». El sensacionalismo vale en la pregunta; la respuesta llega después, con rigor.

### 6.2 Más acción, más epicidad, ganchos que enganchen

Para historia, batallas, imperios, crímenes y estafas (el espectador no se puede dormir):

- **Acción en pantalla:** escenas IA de acción (batallas, persecuciones, huidas, juicios, detenciones, multitudes, incendios) en lugar de planos estáticos de museos, bustos o lugares vacíos. Sin tope de imágenes fijas si mejora el ritmo.
- **Ritmo de planos:** 3-5 s en tramos de acción; movimiento en todas las imágenes fijas (más marcado en el clímax).
- **Epicidad:** música con pulso en la acción, golpes graves en los clímax, frases cortas, voz épica en gestas, silencio de 1-2 s antes de la revelación.
- **Estructura:** empezar cada capítulo en mitad de la acción y luego dar contexto (*in medias res*).
- **Control antes de publicar:** buscar en la hoja de sincronía tramos «dormidos» (más de 45 s sin cambio de voz, gancho o plano) y corregirlos.

### 6.3 Escritura y rigor de las afirmaciones

Todo lo que el guion afirma, sugiere o promete (también el título y la miniatura) se sostiene con evidencia. Cada afirmación se etiqueta mentalmente, y en `fuentes.md`, en uno de cuatro niveles: **hecho acreditado**, **declaración** (alguien lo dijo), **alegación** (alguien lo sostiene sin prueba concluyente) e **interpretación editorial** (nuestra). El guion nunca presenta un nivel como otro. Se conserva el contexto que cambie el sentido de una cita, y las recreaciones se identifican como tales. En escenas sensibles, el tratamiento acompaña los hechos sin sugerir culpabilidad ni fabricar dramatismo.

**Si un tramo se vuelve denso:** decidir qué dato quitar, qué escena adelantar o qué explicación sustituir por una imagen o un documento, y dejar espacio para que los cortes de archivo cuenten la historia con sus propias voces. La duración la decide lo que aguante la historia; después se cuentan las palabras (116 × minutos) y se ajusta antes de generar la voz.


Locución para oír: frases de 12-25 palabras, fecha y lugar al principio, números en letra (también ayuda al `router.py`, sección 14), siglas traducidas a lenguaje de hoy. Describe con lenguaje actual, nunca equipara a los protagonistas con partidos o personas de hoy. Una persona, lugar, documento o cifra nombrados llevan su plano anclado.

---

## 7. Manual de voces

Una voz que guía y otras que prueban. Con una sola voz durante 50 minutos suena a lectura; alternar voces no cuesta más créditos, porque se paga por carácter, no por voz.

| Voz | ID | Papel |
| --- | --- | --- |
| **Narrador Top** | `EtnizbrIk2nKCZCt0zqW` | Narrador A: abre, cierra, clímax y ganchos |
| **Narrador New** | `gcDsmGjWArnZhxIfcR7d` | Narrador B: contexto, transiciones, «mientras tanto…», recapitulaciones |

- Se **alternan por bloques de 20-60 s** (en cada giro de escena o salto de lugar o tiempo), nunca frase a frase.
- Entre los dos narradores, **máximo 65 % del habla**; el resto, el **reparto amplio**: personajes con citas reales, testigos, documentos leídos, historiadores, voz épica para gestas. **Un cambio de voz como mínimo cada 30-45 s.** La alternancia no sustituye a los personajes.

| Rol | Cuándo | Cómo | Pantalla |
| --- | --- | --- | --- |
| Narrador | Siempre | Grave, sobrio, ~115 ppm en escenas y hasta 160 en tramos expositivos | — |
| Co-narradora | Episodios de más de 40 min, densos | Alterna bloques de 10-40 s | — |
| Voz de documento | Actas, leyes, telegramas, prensa | Neutra, algo más seca | Tarjeta `doc` o `quote` con la fuente |
| Personaje con cita real | Declaraciones, discursos, cartas, diarios | Una voz fija por personaje, 5-25 s | Foto + nombre + «Palabras de X, fecha» |
| Lectura de historiador | Valoraciones publicadas de historiadores reales | Voz distinta del narrador | «Nombre, historiador · lectura de su libro (año)» |
| Personaje dramatizado | Diálogos de escena que no constan literalmente | Frases de menos de 5 s | «Recreación» siempre visible |

**No se hace nunca:** inventar expertos, testigos o citas. Un experto con voz de IA presentado como real es un testimonio falso y choca con las normas de YouTube.

**Alternancia que funciona:** pregunta del narrador → respuesta de un documento o personaje; afirmación → cita que la demuestra, justo después. El narrador abre y cierra el documental. **Dinamismo:** respiraciones de música sola de 6-15 s cada 1-2 min, bloques de 30-60 s tras los ganchos fuertes, frases más cortas en los clímax.

---

## 8. Manual de sincronía y coherencia

### 8.1 Sincronía palabra a palabra

El fallo histórico: repartir los planos a partes iguales dentro de bloques de voz de 30-70 s (la foto de alguien salía 30 s antes de nombrarlo) y rellenar repitiendo stock. Ahora:

1. **Alineación palabra a palabra:** la fábrica transcribe la voz con faster-whisper en GitHub Actions y la casa con el guion.
2. **Anclas:** cada plano lleva `"at": "palabra o frase exacta"`; empieza 0,1 s antes de esa palabra y dura hasta el siguiente ancla. Los planos sin ancla se reparten entre anclas sin salir de su unidad.
3. **Rótulos anclados:** `lt` se muestra desde la mención hasta 4 s después, en el plano donde se nombra.
4. **Títulos en unidades propias:** el título del documental y los de capítulo son unidades `T` con su pausa, su golpe musical y, si se locutan, su voz. Nunca dentro de una unidad de narrador.
5. **Cero relleno por repetición:** si entre dos anclas hay más de **6,5 s** sin plano, la fábrica avisa y se añade una tarjeta o un plano nuevo (nunca una repetición). Al menos un plano anclado cada 4-6,5 s.
6. **Informe automático:** planos de persona sin mención a ±2 s, títulos con voz debajo, recursos repetidos.

**Reglas innegociables:**
- Una imagen de una persona, lugar, documento u objeto concreto solo aparece cuando la locución habla de ello (de 0,5 s antes a 1,5 s después de nombrarlo).
- El rótulo con el nombre aparece a la vez que la persona o el lugar, nunca en otro plano.
- Los títulos van en pausas propias, sin voz debajo.
- Ninguna imagen contradice lo que se oye (un tocadiscos cuando se habla de telégrafos, una foto moderna cuando se habla de 1936).
- Si no hay imagen que case, grafismo o plano neutro de época. Una imagen que no casa no se pone nunca.

**Planos largos:** los de más de 6,5 s se parten con otra foto de la misma búsqueda (misma persona, mismo lugar o mismo tema), colocada donde encaja en el texto (`edl_prev.json` + `build.py`). Si el casting se queda corto de duración, se añaden **respiraciones musicales** (`gap` en ~30 unidades repartidas) sin mover índices, para que `align.json` siga valiendo.

### 8.2 Coherencia visual: cada plano enseña lo que dice la frase

Causa histórica: la regla «sin SA» dejó sin fotos a casi todos los lugares y se rellenó con material genérico (aviones, sellos, Lima, Caracas…). Hoy:

1. **Cada plano enseña lo que dice la frase.** Si la frase habla de Oimiakón, se ve Oimiakón. Sin excepciones.
2. **CC BY-SA permitido** en imagen y vídeo con crédito en la descripción; NC y ND vetados; en música y miniatura, SA no.
3. **Búsqueda por lugar en varios idiomas** (inglés, español, local y sitios cercanos). En el job, `"lugares"` con esas palabras y `"prohibidas"` con los temas que nunca deben salir.
4. **Tras el casting, `fabrica/coherencia.py`:** deja solo candidatos del lugar que nombra la frase y lista los planos sin material.
5. **Lo que falte NUNCA se rellena con material genérico:** escena (pueblo, gente, paisaje) → imagen IA del lugar, sin caras reconocibles; dato o cifra (récord, población, distancia) → mapa animado o tarjeta de dato.
6. **Revisión visual obligatoria** de TODAS las hojas `cast_NN.jpg` antes del render y TODAS las `sincronia_NN.jpg` después. No se publica con planos incoherentes.
7. **Prohibido** un rótulo de lugar sobre material que no es ese lugar.

Búsqueda de archivo: por nombre propio y fecha antes que por concepto («Indalecio Prieto 1936» antes que «político socialista»). Verificar que es de la época (un cartel de 2001 en un archivo provincial no es de 1936): mirar título, fecha y descripción, no solo la miniatura. No dejar que coincida por error el nombre del autor.

---

## 9. Manual de accesibilidad y grafismo

### 9.1 Accesibilidad y contexto

El objetivo: que quien no sabe nada del tema lo siga y quien sabe mucho no se aburra ni encuentre errores.

- **Contexto de entrada** (si aplica): quién gobierna, quién se enfrenta y qué está en juego, en menos de 2 minutos y con grafismo.
- **Tablero de protagonistas:** cada uno con foto real, nombre, cargo y su bando en un color fijo durante todo el episodio; cuando vuelve a salir, su rótulo lleva el mismo color.
- **Traducción a lenguaje de hoy:** «la CEDA, la gran coalición de las derechas». Describe, no equipara con partidos actuales.
- **Repetición útil:** cada 8-10 min, recuerda en una frase quién es quién y en qué punto estamos.
- **Cifras con referencia:** «cincuenta escaños, casi uno de cada nueve del Parlamento».
- **Nivel experto:** quita el contexto de entrada y el glosario y deja los rótulos.

### 9.2 Grafismo

El grafismo explica lo que la voz no puede: quién es quién, cuándo, dónde y cuánto. Estilo de cadena de televisión: movimiento sobrio, entradas escalonadas, tipografía de la piel del episodio. Nada de plantillas tipo Canva con rebotes o elementos de stock.

**Densidad mínima:** 15-20 % de pantalla en temas muy visuales; 30-35 % en temas con muchos nombres, cifras o procesos.

| Tarjeta | Para qué |
| --- | --- |
| `title` | Título del documental y de capítulo, siempre en unidad `T` |
| `cast` | Tablero de protagonistas: fotos reales, nombre, cargo y bando |
| `ficha` | Presentar a un protagonista: foto real, nombre y cargo |
| `gloss` | Chip sobre el plano: «CEDA · coalición de derechas» |
| `recap` | Recapitulación: 3-4 puntos con iconos o fotos pequeñas |
| `seats` | Hemiciclo o barras de escaños o votos que se dibujan y cambian |
| `versus` | Dos bandos enfrentados con líderes y cifras |
| `photo` dentro de tarjeta | Cualquier tarjeta puede llevar una foto o vídeo en un marco |
| `quote` | Cita con foto del autor y fuente |
| `doc` | Documento real con acercamiento y subrayado de la frase que se lee |
| `timeline` | Cronología que avanza con la narración, con fotos en los hitos |
| `map` / `mapfly` | Mapa de época o viaje de cámara, con puntos y flechas |
| `board` | Tablero de investigación con hilo rojo |
| `counter` | Cifra que se cuenta sola |
| `split` | Versión oficial frente a pruebas |
| `scan` | Hallazgo marcado sobre una imagen real |
| `list` | Enumeraciones |
| `kw` | Palabra clave a pantalla completa |

**Reglas:** máximo 2 tarjetas seguidas salvo en el contexto de entrada; cada tarjeta, anclada a su frase; títulos de capítulo con locución si el formato lo pide. Los títulos de mapa sin flechas «→» (la fuente no las tiene y salen como un cuadro): «De Madrid a Cartagena». Sin símbolos que la fuente no tenga (▶ sale como un cuadro).

**Rótulos inferiores:** persona (nombre + cargo + color de bando), lugar (nombre + fecha), documento (título + archivo), «Hoy» para el vídeo actual. Rótulo en cada persona, lugar y documento concretos la primera vez y de nuevo si han pasado más de 5 min. Las imágenes IA van sin rótulo.

**Mecanismos y datos:** todo mecanismo que se explique (reparto de escaños, sistemas electorales, instituciones, impuestos, deuda, procesos legales, flujos de dinero) lleva **animación propia con Manim** (`fabrica/anim`), sincronizada palabra a palabra, con entidades ficticias neutras (partidos A-E con colores neutros) si se explica un sistema en abstracto. Se revisa **fotograma a fotograma** antes del render final. Cada episodio con datos, leyes o cifras genera `fuentes.md` con la fuente oficial o primaria de cada dato y su fecha de verificación («verificado a mes/año»).

---

## 10. Manual de imagen: archivo, IA y vídeo

### 10.1 Reparto de pantalla

55-65 % archivo auténtico, 20-35 % grafismo según densidad, 0-15 % recreaciones en documentales de archivo. En historia, batallas, crímenes y estafas la acción IA puede superar ese tope.

### 10.2 Archivo auténtico y stock

- Busca por nombre propio y fecha, en inglés, español y el idioma local; categorías de Commons antes que texto libre; consultas cortas o en inglés (las largas en castellano no devuelven candidatos).
- Verifica la época y el autor (sección 8.2).
- **Vídeo de stock:** en temas históricos, solo para lugares que siguen ahí, rotulados «Hoy». Nada de color moderno haciéndose pasar por la época, aunque se pase a blanco y negro.
- **Clichés prohibidos** (salvo que el tema trate de ellos): tocadiscos o vinilo girando, libro abriéndose, reloj de arena, mazo de juez, lupa sobre papel, máquina de escribir moderna, manos sobre teclado, ojos en primer plano, banderas ondeando en CGI, mapas antiguos genéricos de otra zona, humo genérico como plano principal.
- Las fotos de rostro, solo cuando se habla de esa persona.
- Cuando la búsqueda falla o el archivo no aporta, IA con la escena concreta de esa frase; si hay archivo real coherente y vistoso, manda el archivo.

**Qué se ve según lo que dice la frase:**

| La frase dice… | Se ve… | Con qué |
|---|---|---|
| Un hecho filmado | Metraje de archivo | Library of Congress, Prelinger, NARA, Commons |
| Un hecho sin metraje | Foto de archivo con parallax | Commons |
| Algo que NO ocurrió | Ilustración IA (y, solo cuando se active, clip IA en los planos clave) | `genfree.py` y `genvideo.py` |
| Una cifra, evolución o comparación | Gráfico animado | `cards.py`, `lemo-opuscar` (una vez leída su licencia) |
| Un movimiento geográfico | Mapa animado | `lemo-opuscar` (ídem) o mapa propio |

El archivo real es gratis y cierto: se agota antes de recurrir a nada más. Las recreaciones realistas de lo que no ocurrió llevan la declaración de IA «Sí» (sección 4.1), nunca se presentan como archivo y no muestran a personas reales haciendo o diciendo lo que no hicieron.

### 10.3 Imágenes IA: generación

- **Orden:** `ai_free` (Cloudflare/FLUX, coste cero, recarga diaria) → Weave (Nano Banana, 3 créditos por imagen, 16:9) → Figma `generate_image` (cupo diario que se renueva a la 01:00). **Nunca ElevenLabs** (en el ep. 6 se gastaron ~2.640 créditos en 55 imágenes teniendo Weave con saldo: no repetir) ni vidIQ, Recraft u otros sitios. Si se acaban los cupos: esperar la renovación o tirar de archivo, mapa o tarjeta; no cambiar de proveedor.
- Cada imagen se genera **una sola vez**; nunca se regenera sin cambiar el prompt. Se guardan prompt, parámetros y URL en caché en el repo (la URL de Weave caduca a los 7 días: descargar el archivo).
- **Prueba barata primero:** un plano de prueba por estilo antes de lanzar lotes. Antes de cada lote, consultar coste y saldo.
- **Lección de prompt:** FLUX pinta letras inventadas ante palabras que invitan a texto (*booklet*, *coupon*, *map*, *sign*, *poster*, *newspaper*). Los prompts son descripción puramente visual, con «no text, no lettering» explícito. Sin caras ni escritura en las recreaciones; manos, espaldas, sombras, objetos y contraluces; dirección de fotografía en el prompt; atrezo verificado.
- Imágenes fijas: 1344 × 768 normalizadas a 1920 × 1080 con `estilo.normaliza()`.

### 10.4 Estilo de las imágenes IA: ilustrado, realista o mixto

En `plan.md`, por episodio o por tramo, se anota el estilo. Un solo estilo por tramo, fijado en el prompt de cada plano; consistencia dentro del episodio y variedad entre episodios (novela gráfica, grabado antiguo, óleo, acuarela de cuaderno de viaje, cine negro, cartel de época…). Nunca dibujo animado ni fotorrealismo que parezca falso.

- **Realista:** cuando aporte inmersión (acción, escena de época, lugar sin archivo). Condiciones: sin caras reconocibles de personas reales, sin escritura legible inventada, nunca presentado como archivo auténtico (no va en tarjetas `doc`, `quote` ni rótulos de fuente) y coherente con la época.
- **Ilustrado:** anécdotas, abstracciones y tramos donde lo realista pueda confundirse con material real.
- **Mixto:** ambos en tramos distintos. De este estilo sale la declaración de IA (sección 4.1).

### 10.5 Vídeo IA (congelado hasta tener datos)

Hasta tener **3 episodios medidos**, el vídeo IA está desactivado (el `resolutor` salta ese escalón) y solo se usa animación de la fase 1 (sección 11). Después, solo en clímax, acción imposible de resolver con técnicas más baratas o gancho de apertura, con tope por episodio fijado en `plan.md` y gasto real registrado en el Historial (referencia: 6-8 planos de 3-5 s por cada 25 min).

**Todo clip arranca de un fotograma aprobado (imagen a vídeo, nunca texto a vídeo):** al modelo solo se le pide el movimiento y el estilo lo hereda del fotograma, así que da igual el proveedor. Formato de clip: 1920 × 1080, 25 fps, 6,5 s máximo, normalizado con `estilo.normaliza_video()`. Si se acaban los créditos: parallax, mapa o tarjeta; no se cambia de proveedor.

### 10.6 Repeticiones

Ninguna imagen repetida (`reuse` máx. 1, con pasada de deduplicación). Cada imagen IA, una sola vez.

---

## 11. Manual de animación

Objetivo: que cada episodio parezca producción de cadena de televisión por el movimiento, la profundidad y el acabado, sin que se note la técnica y sin gastar de más. Criterio de VFX supervisor: **cada animación existe porque cumple una función; si se quita y no se pierde nada, se quita.**

### 11.1 Función antes que efecto

Cada animación cumple una función, anotada en `plan.md`: **explicar** (mecanismo, proceso, cifra) → Manim / gráfico animado; **situar** (dónde, cuándo, qué distancia) → mapa animado, Earth Studio, relieve 3D; **dar acción o emoción** (batalla, huida, clímax) → vídeo IA, parallax con cámara marcada; **dar vida al archivo** → parallax 2.5D + cámara; **orientar o presentar** (rótulos, capítulos, glosario) → grafismo de cadena. Si no cumple ninguna, no se hace. Si distrae de la historia, se quita.

### 11.2 Árbol de decisión por plano (de menos a más coste; parar en el primero que sirva)

1. Foto o ilustración con movimiento de cámara (coste 0).
2. Parallax 2.5D (profundidad + capas).
3. Manim / gráfico / mapa animado propio (plantilla del repo).
4. Blender 3D (relieve, objetos, vuelos).
5. Google Earth Studio (vuelo real; manual vía Chrome; solo si el lugar es protagonista).
6. Vídeo IA (último recurso; sección 10.5).

Nunca resolver el mismo plano con dos técnicas «por si acaso».

### 11.3 Catálogo

| Técnica | Cuándo | Cuándo no |
| --- | --- | --- |
| Parallax 2.5D (Depth Anything V2 *Small* + SAM 2 + cámara en Blender u OpenCV) | Fotos y retratos de archivo, ilustraciones IA, paisajes; todo plano fijo de más de 4 s | Fotos con mucho texto o pocos planos de profundidad; caras en primer plano deformables |
| Manim (`fabrica/anim`) | Todo mecanismo, cifra, flujo, sistema | Decoración |
| Mapas animados (MapLibre o D3 + Natural Earth/OSM, vídeo con Playwright) | Rutas, frentes, expansión, fronteras | Si el mapa genérico no es del lugar o época citados |
| Blender 3D (relieve con datos de elevación abiertos, vuelos) | Orografía, batallas en terreno, lugares sin archivo | Objetos complejos o personas |
| Google Earth Studio | Lugar actual protagonista | Temas históricos donde el paisaje actual engaña (rotular «Hoy») |
| Rótulos y tipografía cinética (Remotion o Motion Canvas) | Capítulos, citas, cifras clave | Más de 1 efecto tipográfico distinto por episodio |
| Acabado de cine (grano, halación, viñeta, vibración leve, aberración mínima) | **Siempre**, en un único pase final | Nunca por plano ni exagerado |
| Mejora de archivo (Real-ESRGAN, RIFE) | Material de baja resolución o pocos fps | Si no hay mejora visible; no tocar caras |

### 11.4 Fases de adopción

**Fase 1 (actual): parallax + acabado de cine + plantillas Manim** (y los mecanismos con Manim por la sección 9.2). **Fase 2:** mapas animados y Blender. **Fase 3:** Earth Studio y vídeo IA de clímax. Se avanza de fase cuando los datos de retención de 3 episodios medidos muestren qué animación retuvo y cuál sobró.

### 11.5 Coherencia y dosificación

- **Piel de animación** por episodio, en `plan.md`, 5 líneas máximo: paleta, tipografía, curva de easing (siempre la misma), tipo de cámara (lenta, marcada en clímax) y nivel de grano. Entre episodios, cambiar al menos 3 cosas visibles. Un único pase de acabado sobre el máster.
- Máximo **2 animaciones complejas seguidas**; después archivo o respiración. **Una técnica «estrella» por episodio.** Según el tema: política y economía → Manim y mapas; geografía y expediciones → Earth Studio y Blender; historia y crímenes → parallax y vídeo IA de clímax.
- Sincronía intacta: toda animación anclada a su palabra (`at`).

### 11.6 Ajustes técnicos

- **Parallax:** rellenar el fondo detrás del sujeto (inpainting) y limitar el desplazamiento de cámara a ≈3 % del ancho cada 5 s; si no, salen bordes estirados.
- **CPU en Actions:** SAM 2, Real-ESRGAN y RIFE solo sobre fotos fijas, nunca sobre vídeo largo. Blender: Cycles con pocas muestras y denoise, no Eevee headless. Si hace falta GPU, Weave; Kaggle o Colab dejan esa fase sin autonomía.
- **Grano y bitrate:** probar 60 s antes de generalizar; HEVC a 750 kbps con grano puede verse a bloques: bajar el grano o subir el bitrate del máster que va a YouTube (el límite de 400 MiB es de entrega al PC, no de YouTube).

### 11.7 Optimización de tokens

1. **Declarativo:** cada animación es una línea en `jobs/<id>/anim.json` (`id`, `at`, `tipo`, `plantilla`, `params`); las plantillas viven en `fabrica/anim/` y se escriben una sola vez.
2. No releer ni repetir: la piel y los topes se deciden una vez en `plan.md`.
3. **Caché por huella (hash)** de parámetros: si una animación no cambia, no se re-renderiza ni se revisa.
4. **Render de prueba a 480p, una sola vez**, con todas las animaciones nuevas; después el definitivo en partes paralelas.
5. **Revisión visual por muestreo:** hoja de contactos con 3 fotogramas por animación. Excepción: mecanismos, datos y cifras, fotograma a fotograma.
6. **`anim_report.txt`:** animaciones por tipo, planos de vídeo IA, gasto de créditos, % de pantalla animada, repeticiones y planos fijos de más de 6,5 s. Solo se miran los avisos.

### 11.8 Control de calidad de animación (parte de la fase 10)

¿Cumple cada animación una función? ¿Se ve la técnica (rebotes, bordes de capas, manos o caras deformadas)? ¿Comparten easing, paleta y grano? ¿Sincronía a la palabra, sin planos dormidos de más de 6,5 s? ¿Se respetaron los topes y se anotó el gasto real?

### 11.9 Verificar antes de la primera vez de cada herramienta

Comprobar la licencia en su tarjeta o repositorio y anotarlo en el Historial (sección 15.1). Si algo falla en Actions por falta de GPU, usar Weave o Kaggle/Colab gratis; no pagar herramientas nuevas.

### 11.10 Dictamen de recurso por situación (qué usar en cada caso)

Esta tabla es lo que decide `router.py` + `resolutor.py` y lo que se anota en `plan.md` como **«Dictamen»** antes de producir. Regla de fondo: **el recurso más barato que haga ver lo que dice la frase; el siguiente solo si el anterior no existe o no sirve; nunca dos para el mismo plano.** Lo que sube de coste se justifica por su función (11.1), no por variedad.

| Situación en la frase | 1.ª opción | Si no hay / no sirve | Prohibido |
| --- | --- | --- | --- |
| Persona, objeto o hecho con archivo real | Foto o vídeo de archivo (Commons, Archive) + parallax si queda fijo más de 4 s + grado | Otro archivo coherente; después ilustración IA | Vídeo IA sobre algo que tiene archivo |
| Escena de época o lugar sin archivo | Ilustración IA (1344×768, sin caras reconocibles) + parallax | Mapa o tarjeta si es dato; texto sobre fondo solo como último recurso | Rótulo de lugar sobre una imagen que no es ese lugar |
| Acción, huida, batalla, clímax | Vídeo IA imagen→vídeo con tope por episodio (**solo tras 3 episodios medidos**) | Hasta entonces: ilustración + parallax con cámara marcada + hoja de sonido | Texto a vídeo; clip de más de 6,5 s |
| Mecanismo, proceso, sistema (escaños, impuestos, flujos) | Manim (`fabrica/anim`, cuando exista); hoy `cards.py` (`seats`, `bars`, `chart`) | Tarjeta de datos | Decorar con animación que no explica |
| Cifra, evolución, comparación | `counter`, `bars`, `chart`, `versus` | Cronología | Cifra sin fuente en `fuentes.md` |
| Dónde, ruta, frente, expansión | Mapa animado propio (`cards.py` hoy; MapLibre en fase 2) | Mapa estático con cámara | Mapa de otro lugar o época |
| Orografía o batalla en terreno | Blender con elevación abierta (fase 2) | Mapa con relieve + ilustración | Blender para personas u objetos complejos |
| Lugar actual protagonista | Earth Studio (fase 3), rotulado «Hoy» | Foto actual con parallax | Usarlo en historia donde el paisaje actual engaña |
| Cita textual | Audio o vídeo original si existe | Tarjeta `quote` (≤10 % del episodio) | Más de una tarjeta de cita seguida |
| Capítulo o título | Rótulo de cadena (Remotion o `title`) | Tarjeta `title` | Más de un efecto tipográfico distinto por episodio; un rótulo de marca cada menos de 7 min |
| Archivo de baja resolución | Real-ESRGAN o RIFE solo sobre fotos fijas | Dejarlo con grado y grano | Tocar caras |
| Giro, revelación, peso emocional | Silencio o música sola, archivo sobrio, sin animación | Plano fijo con parallax mínimo | Animación compleja que compita con la frase |

**El ritmo lo manda la secuencia, no el plano.** Para que no aburra:
- Ningún tramo de más de **45 s** con el mismo tipo de imagen; ningún plano sin vídeo de más de **6,5 s**; máximo **2 animaciones complejas seguidas**, después archivo o respiración.
- **Los primeros 30 s llevan el mejor material del episodio** (la imagen más fuerte, no la más cómoda de encontrar). Cada 2-3 min, un micro-gancho visual o sonoro.
- **Una técnica estrella por episodio** (11.5), reservada para el clímax y el gancho de apertura; el resto es archivo y parallax bien hechos.
- El cambio de tipo cae sobre una palabra (`at`), nunca a mitad de frase por reloj.

**Puerta de ritmo:** `python3 fabrica/ritmo.py out/edl.json` junto a `revision.py`, antes del render. Avisa de tramos largos sin cambio, animaciones complejas seguidas, planos fijos de más de 6,5 s y un tipo que ocupe más del 60 %. Con `--estricto` sale con código 1 ante un aviso grave. Los umbrales son heurísticas por calibrar con los datos del canal (sección 17.2).

**Quién dictamina:** las reglas deterministas las aplica el `resolutor`; los casos de baja confianza (<0,25) salen a `revisar.json` y los decide Claude con la hoja `cast_NN.jpg` delante, anotando el porqué en el Historial. Ningún recurso entra por variedad: entra si cumple una función o no entra.

---

## 12. Manual de audio

**Voz:** una toma por unidad; tempo 0,90 y silencios alargados (`pause_stretch` 0,45, tope 0,6 s); huecos de 1,5 s tras el narrador y de 1,0 s tras una cita; ritmo real medido: 116 palabras/min de media, incluidas las pausas.

| Capa | Nivel |
| --- | --- |
| Voz | −20 dB RMS |
| Cama bajo la voz | −35 a −37 dB (≈ 7 dB por debajo en percepción) |
| Música sola en respiraciones y títulos | −22 dB |
| Efectos | −28 a −32 dB |
| Máster | −16 LUFS, pico −1,5 dB |

**Música:** tema principal con carácter de la época o del lugar; 2-3 camas de apoyo que cambian por capítulo; ninguna cama más de 4 min seguidos; respiraciones de música sola cada 1-2 min. Fuentes: sección 5.3 fase 6 y vetos de la sección 2.3.

**Hoja de sonido por escena (`sonido.md`, se escribe junto al guion).** El audio despierta curiosidad, marca los cambios de escena y deja espacio a cada revelación; los cambios musicales responden a lo que pasa en la historia, no al reloj. Cada intervención sonora lleva: tiempo estimado de entrada y salida, la frase o acción que activa el cambio, la pista concreta (enlace, fuente y licencia solo si están comprobados) o, si falta localizarla, términos de búsqueda con instrumentos, ritmo, textura y energía y la licencia marcada como **pendiente**, la acción de mezcla y su función narrativa.
- **Primer minuto:** qué se oye desde el primer segundo (una voz, un ambiente reconocible, un pulso o un silencio previo), cuándo entra la primera pista y qué pasa con ella en la primera frase de archivo o hallazgo.
- **Desarrollo:** alternar pulso, ambiente, música y silencio según la secuencia (un pulso acompaña una reconstrucción, una textura ligera da aire a una explicación, un cambio de motivo señala una pista nueva). Si una escena aburre, se revisa su contenido y su orden antes de musicalizarla.
- **Giros:** considerar retirar la música justo antes de una frase o documento decisivo y recuperarla cuando el espectador empieza a entender las consecuencias; el tratamiento varía según el peso de la revelación.
- **Voces y archivo:** manda la voz; se indica cuándo bajar, retirar o dejar solo el audio original.
- **Cierre:** recuperar un motivo de la apertura si da sentido al desenlace; indicar dónde termina la locución y cómo enlaza con la pantalla final.
- Ejemplo: «00:18–00:31. Entra un pulso grave y seco al aparecer la fecha; bájalo al empezar la locución; córtalo justo antes de que hable la persona del archivo y deja que se escuche su primera frase completa; recupera el pulso cuando el narrador explique qué cambió después».
- **Revisión sobre el papel:** antes de cerrar, leer cómo se escucha el primer minuto y cómo enlazan las secuencias; cada cambio sonoro debe ayudar a entender, anticipar o asimilar algo. Se eliminan las capas que compitan con la voz o repitan una emoción que la escena ya transmite. Las pistas respetan siempre los vetos de la sección 2.3.

**Efectos:** `auto_sfx` desactivado por defecto (el mismo golpe de aire en 57 tarjetas fue el sonido chirriante del ep. 2); solo golpe grave en títulos y cliffhangers; foley en recreaciones; el mismo efecto como mucho 5 veces; nada con agudos fuertes por encima de 4 kHz.

**Prohibido:** mezclar en ElevenLabs, música NC/ND/SA, regenerar música de la biblioteca.

---

## 13. Miniatura y paquete de YouTube

### 13.1 Miniatura DocuVox

Se entregan dos variantes (A y B) en 1280×720 para el A/B de YouTube; solo si el canal no tiene el A/B disponible se sube la B.

- **Imagen:** foto real de archivo **a color** (blanco y negro solo si el creador lo pide), contraste alto. La A, con un rostro protagonista en primer plano a la derecha; la B, con una escena o un objeto clave.
- **Texto llamativo:** palabra clave del tema en Barlow Condensed Black blanca y grande (2-3 palabras) y la segunda parte en la caja amarilla #F2FF00 con letra negra (ej. «PUCHERAZO» / «DEL 36», «HOLLYWOOD TE MINTIÓ»). Lo dicta la búsqueda de la fase 1; no repite el título palabra por palabra salvo que el creador lo pida.
- **Línea secundaria:** Barlow Condensed SemiBold gris claro, mayúsculas, con el punto amarillo. **Marca:** logo DocuVox horizontal arriba a la izquierda, pequeño.
- **Composición:** texto a la izquierda sobre degradado negro, foto a la derecha; esquina inferior derecha libre (duración).
- **Nunca:** caras generadas por IA, texto pequeño ilegible en móvil, más de 5 palabras, SA, estética amarillista. Comprobar la legibilidad a 320×180 (`thumb.py` genera `_mini.jpg`).

### 13.2 Paquete de YouTube (`<Título>_YouTube.md`)

| Campo | Contenido |
| --- | --- |
| Títulos | 3 opciones de menos de 60 caracteres, palabra clave al principio, con su puntuación `vidiq_score_title`; recomendada + alternativa para el A/B |
| Texto de miniatura | Para A y B |
| Descripción | 2 primeras líneas con gancho y palabra clave + qué vas a ver + capítulos con minutos + fuentes principales + créditos de música e imágenes con atribución (pegar `creditos_publicos.txt`) + 3 hashtags. Sin mencionar IA ni voces sintéticas |
| Comentario fijado | Pregunta que invite a comentar + créditos completos |
| Etiquetas | Hasta ~480/500 caracteres: tema concreto + grandes términos de búsqueda vecinos + protagonistas + fechas + «documental», «documental historia». Sin genéricas vacías |
| Hashtags | 8-10 al final; los 3 primeros salen sobre el título: tema amplio + nicho + #documental |
| Ajustes | Categoría Educación, idioma Español (España), no creado para niños, sin promoción de pago, uso de IA según la sección 4.1, capítulos automáticos desactivados, remixes solo audio, subtítulos con el .srt |
| Pantalla final | 2 vídeos + suscribirse, en los 15 s finales |
| Mid-rolls | Marcas de tiempo de `plan.md` (solo si dura 8 min o más) |

`paquete.py` genera descripción, comentario fijado, texto de pódcast y etiquetas. Los créditos compactos van en el comentario fijado (no caben en la descripción). Listas: añadir cada documental a la lista-pódcast **«DocuVox | Documentales sonoros»** y a la lista temática más afín.

---

## 14. Motor de decisión de material y generadores

Con 18 generadores dados de alta, el cuello de botella ya no es el catálogo sino quien decide. La decisión se parte en dos piezas.

**`router.py` dice qué *quiere* el plano.** Lee la frase locutada y la clasifica con reglas, sin llamar a un modelo. Funciona porque el español lo regala: el contrafactual viene marcado por la gramática («habría», «hubiera», «pudo ser») y es imposible de filmar por definición. Y como el guion es para locutar, las cifras van en letra: «treinta y ocho por ciento» se detecta igual de bien que un número.

**`resolutor.py` dice qué *puede* tener.** Sondea si existe material real para esa frase y cuánta cuota queda en los generadores, y baja una escalera de preferencia hasta encontrar un escalón viable. Un plano de archivo sin metraje no se queda en relleno genérico: cae al siguiente escalón.

| Intención | Escalera, de arriba abajo |
|---|---|
| `archivo` | vídeo de archivo → foto de archivo + parallax → ilustración IA + parallax → tarjeta (solo si la frase lleva dato o cifra; si no, a `revisar.json`) |
| `mapa` | mapa animado → vídeo de archivo → ilustración IA |
| `datos` | gráfico o tarjeta animada → ilustración IA |
| `ia` | clip IA (**desactivado hasta tener 3 episodios medidos**, sección 10.5) → ilustración IA + parallax → tarjeta (solo con dato o cifra) |

El reparto no es una cifra cerrada: sale de lo disponible en cada episodio. Cada plano queda con su clase, el escalón elegido, el porqué y una confianza de 0 a 1 en `plan_fuentes.json`; lo que baja de 0,25 sale a `revisar.json`.

### 14.1 Catálogo de generadores

Dieciocho, dados de alta en `CATALOGO` de `genvideo.py`. Los de navegador entran en el mismo registro con su cuota y su orden, y `video_pasada/prompts.md` dice a cuál saltar cuando la anterior se agota; `gastado.json` lleva la cuenta diaria. **Coste cero por defecto:** Replicate, Cloudflare vídeo, Higgsfield y el saldo de WaveSpeed tras el dólar inicial solo se usan si el creador los activa en el job.

**Con API (la fábrica los llama sola)**

| Proveedor | Capa gratuita | Comercial | Secreto |
|---|---|---|---|
| Hugging Face ZeroGPU · Wan 2.2 | 5 min de GPU al día (2 sin autenticar, 40 en PRO). Recarga 24 h tras el primer uso | Sí, Apache 2.0 | `HF_TOKEN` |
| Hugging Face ZeroGPU · LTX 2.3 | Comparte esos mismos 5 min | Sí, por debajo de 10 M$/año | `HF_TOKEN` |
| WaveSpeedAI | 1 $ inicial, un solo uso: unos 6 clips a 480p o 3 a 720p | Sí | `WAVESPEED_API_KEY` |
| Replicate | Pruebas de modelos concretos, luego prepago | Sí | `REPLICATE_API_TOKEN` |
| Cloudflare AI · vídeo | Ninguna. Modelos de terceros: devuelven 402 sin saldo | Sí | `CLOUDFLARE_*` |
| Cloudflare AI · imagen | 10.000 neuronas al día, unas 100 imágenes (sin verificar). Recarga 00:00 UTC | Sí (licencia Apache del modelo concreto sin verificar) | `CLOUDFLARE_*` |

*ZeroGPU: el cupo se descuenta por los segundos que pide cada llamada (por defecto 60 s en muchos Spaces), así que 5 min son pocas generaciones; los foros citan un límite aparte de ejecuciones por día en cuentas gratuitas (no oficial).*

**De navegador (pasada manual, en este orden)**

| # | Plataforma | Cuota | Comercial |
|---|---|---|---|
| 1 | Google Flow (Veo 3.1 Lite) | 50 créditos al día; el contador se renueva con la primera generación del día. Vídeos de hasta 10 s: 1 crédito/s a 360p y 3 créditos/s a 720p (≈7 clips de 6,5 s a 360p o ≈2 a 720p) | Revisar. Marca visible desactivable, SynthID no (sin verificar) |
| 2 | Adobe Firefly | Vídeo premium: pocas generaciones de cortesía | Sí en sus modelos propios |
| 3 | Leonardo.ai | 150 tokens al día | Tratar como No hasta confirmar (su ayuda permite uso comercial en gratuito con creaciones públicas; otras fuentes dicen lo contrario) |
| 4 | Dreamina (Seedance) | 216 créditos comprobados en España el 01-12-2026 | No |
| 5 | Kling AI | 66 créditos: unas fuentes dicen al día, otras al mes; comprobar en el panel | No, y marca de agua |
| 6 | PixVerse | 30 al día, hasta 540p. Recarga 00:00 UTC | No, y marca de agua |
| 7 | LoreMotion | Sin límite publicado, con anuncios. Sin probar | Por confirmar |
| 8 | Magic Hour | 3 al día sin registro, compartidas por IP | No. Poco fiable |
| 9 | Grok Imagine | Solo imagen (en España el vídeo no deja) | No |
| 10 | Canva Pro | Imagen IA, vídeo IA y biblioteca de archivo | Sí, con reservas |
| 11 | Higgsfield | El plan gratuito ya no da créditos; solo saldo comprado | Saldo propio de pago |
| 12 | LTX Studio / Runway | 800 y 125 créditos web, una sola vez | No |

Sin verificar a 01-12-2026: Adobe, Dreamina, PixVerse, LoreMotion, Magic Hour, Grok, Higgsfield, Runway. Existe LTX-2.5 con la misma licencia según un comparador: probar.

**Descartados:** HunyuanVideo (su licencia no se aplica en UE, Reino Unido ni Corea del Sur y prohíbe usar fuera de ese territorio también los resultados); MiniMax H3 (excluye UE, Reino Unido, Corea del Sur y EE. UU.); autoalojar Wan 2.2 (la variante ligera pide 8 GB de VRAM y el runner de Actions no tiene GPU).

**Añadir uno nuevo** es una entrada en `CATALOGO`, su secreto en el workflow y su ficha en `GENERADORES` de `licencias.py`.

**Datos y mapas por código:** el plugin `lemo-opuscar` genera animación sin modelos de vídeo (99 estilos, 15 estaciones; la 15 es «Data & Maps»; 1920×1080 a 24 fps) y encaja en las clases `datos` y `mapa`. **No se localizó ficha de licencia pública: no se usa en un episodio publicado hasta tenerla leída.**

### 14.2 Estilo único y formato de salida

El problema de juntar plataformas es que cada una tiene su aire. Se resuelve de raíz: **imagen a vídeo, nunca texto a vídeo** (sección 10.5). `fabrica/estilo.py` guarda el sufijo de prompt y los tamaños (una sola fuente de verdad: un generador nuevo los hereda): ilustración 1344 × 768; clip 1920 × 1080 a 25 fps, 6,5 s máximo; `estilo.normaliza()` y `estilo.normaliza_video()` recortan a 16:9 y reescalan. Comprobado el 01-12-2026 con WaveSpeed: la paleta y la composición del original salieron intactas. **Canva** genera con profundidad y realismo y no baja a estilo plano: solo para miniatura y recurso suelto, no para planos del montaje.

### 14.3 Ahorro de tokens

**El modelo solo mira donde mirar cambia la decisión.**

| Dónde NO se gasta | Cómo |
|---|---|
| Clasificar los planos | Reglas sobre el texto: cero llamadas a un modelo |
| Sondear si hay archivo | Llamadas a buscadores: red, no modelo |
| Elegir generador | El orden está en el registro con cuota y recarga |
| Decidir cuando no hay elección | Si el sondeo no encuentra nada, baja un escalón |
| Revisar imágenes | Hojas de contacto de doce en una |
| Mirar páginas web | Leer el texto de la página en vez de capturarla |

| Dónde SÍ se gasta | Por qué |
|---|---|
| La franja dudosa | Hay material pero el encaje no está claro |
| Coherencia imagen-locución | No se reduce a reglas |
| Sincronía tras el render | Ya montado |

El coste de navegador no depende de cuál se use (Chrome externo o integrado): lo que pesa son las capturas de pantalla.

---

## 15. Licencias

### 15.1 Solo uso comercial gratuito, coste cero

- El canal monetiza, así que se excluye todo lo **no comercial (NC)**, aunque sea individual: la restricción depende del uso, no del tamaño. No se paga ninguna herramienta nueva. Antes de la primera vez de cada herramienta, comprobar la licencia y anotarlo en el Historial (no asumir).
  - **Profundidad (parallax):** solo **Depth Anything V2 *Small*** (Apache-2.0); Base, Large y Giant son no comerciales. Alternativas libres: Depth Anything V1, MiDaS o ZoeDepth (verificar).
  - **SAM 2, Real-ESRGAN, RIFE:** uso libre según su licencia; verificar también los pesos descargados.
  - **Remotion:** gratuito para individuos y equipos muy pequeños; si cambiara, Motion Canvas (MIT).
  - **Blender, Manim, MapLibre, D3, Natural Earth:** libres. **OpenStreetMap:** con atribución en créditos. **Google Earth Studio:** verificar términos y atribución para canal monetizado antes de usarlo.
- Archivo, imagen y vídeo: CC BY-SA permitido con crédito; NC y ND vetados. Música y miniatura sin SA.
- **Los generadores «No comercial» del catálogo** (Kling, Dreamina, PixVerse…) se reservan para pruebas. Monetizar afecta al canal entero, también a lo ya publicado, y los términos «no comercial» de un plan gratuito podrían alcanzar a un canal público aunque no monetice (interpretación sin verificar). Ruta de menor riesgo: ilustración propia (`ai_free`) y generadores con uso comercial.

### 15.2 Informe de licencias

`out/licencias_estado.txt` dice `PUBLICAR: SÍ` o `NO`. Lista también qué generador hizo cada plano (`ai_fuentes.json`) y cuáles habría que rehacer al monetizar, con el comando exacto para regenerarlos con uno comercial: solo esos planos y volver a renderizar.

### 15.3 Metadatos de procedencia

Canva prohíbe quitar sus etiquetas C2PA, y un render de vídeo las destruye por fuerza (recortar, reescalar y recodificar en H.264 no deja metadatos). Se guarda el original intacto en `ai_src/` y se declara IA donde la plataforma lo pida. Flow y Adobe no imponen esa cláusula. La cláusula existe en los Términos de Productos de IA de Canva (26-06-2026); que guardar el original baste como cumplimiento es interpretación nuestra: por eso Canva-IA queda fuera de los planos del montaje y, en la miniatura, se exporta sin tocar sus metadatos.

### 15.4 Repositorio y repositorios de código

El repositorio es **público** (coste cero, Actions gratis, descarga desde Studio). Opcional y gratis: transferirlo a una cuenta u organización con alias DocuVox para desvincular la identidad personal. No subir datos personales (rutas locales, etc.). El plan gratuito privado da solo 12 $ de Actions al mes, que un episodio de 60 min con pruebas agota.

---

## 16. Publicación: YouTube, iVoox, Spotify y Shorts

### 16.1 YouTube Studio (publicación automática)

Probado el 19-11-2026 con *Vivir al límite*. **Por qué así:** la ventana de Windows para elegir archivos no la puede manejar Claude y `file_upload` de Claude in Chrome solo admite 3,8 MB. La solución es que la propia página de Studio descargue los archivos desde GitHub (la rama `out-<id>` debe poder leerse sin sesión) y los meta en el formulario con `DataTransfer`. Requisitos: Chrome abierto, extensión conectada, sesión en el canal **DocuVox - Documentales Sonoros** (UCKTktSCfWs-X8rpq-tjFV6A), sin paneles de vidIQ. YouTube Studio y Spotify funcionan en el navegador integrado (Chrome no deja ejecutar JavaScript en Spotify); iVoox, en Chrome.

1. **Abrir Studio en una pestaña nueva:** `https://studio.youtube.com/channel/UCKTktSCfWs-X8rpq-tjFV6A/videos/upload?d=ud`. Comprobar que el canal es DocuVox. **No usar el menú «Crear»** (un clic desplazado pidió acceso a emisiones en directo).
2. **Descargar el vídeo dentro de la página** y crear el archivo:
```js
window.__st='descargando';(async()=>{const b='https://raw.githubusercontent.com/xvlerma/fabrica-documentales/out-<id>/<id>.mp4.part0';const p=[];for(let i=0;i<N_PARTES;i++){const r=await fetch(b+i);p.push(await r.blob());window.__st='parte '+(i+1);}window.__vid=new File(p,'<Título>.mp4',{type:'video/mp4'});window.__st='OK '+window.__vid.size;})();
```
   Consultar `window.__st` cada pocos segundos (sin bucles largos: más de 45 s bloquean la herramienta). ≈1 min para 350 MB.
3. **Inyectar el vídeo** en `input[type=file][name=Filedata]` con `DataTransfer` + evento `change`. La subida (≈3-4 min) guarda el borrador en privado.
4. **Detalles** (en `ytcp-uploads-dialog`):
   - Título: triple clic, `ctrl+a`, escribir con `type`.
   - Descripción: foco en el segundo `#textbox` y `document.execCommand('insertText', …)`. Comprobar longitud.
   - Miniatura: descargar `_miniatura_A.jpg` y `_miniatura_B.jpg` de la rama de salida. En «Miniatura» → **«A/B» (Test & compare)** inyectar A y B en el `input` con `accept="image/jpeg,image/png"` (el test empieza al publicar; no editar título ni miniatura mientras corra). Si el A/B no está disponible, subir solo la B. Comprobar «Miniatura subida».
   - Radios por JS (leer `aria-checked`): `VIDEO_MADE_FOR_KIDS_NOT_MFK`, `VIDEO_PAID_PRODUCT_PLACEMENT_NO`, `VIDEO_HAS_ALTERED_CONTENT_NO` si el estilo IA es ilustrado, o el equivalente «Sí» si es realista o mixto (leer sus nombres en el DOM; sección 4.1), `REMIX_SOURCE_OPTION_VISUAL_OPT_OUT_AND_PERFORM_ACTIONS`.
   - «Mostrar más» → desmarcar «Permitir capítulos automáticos».
   - Etiquetas: por cada una, `input.value = etiqueta`, evento `input` y `keydown` Enter.
   - Idioma «Español (España)». Categoría «Educación».
5. **Elementos del vídeo:**
   - **Monetización → anuncios durante el vídeo** (solo si dura 8 min o más): mid-rolls manuales en las marcas de `plan.md`, tras un cliffhanger resuelto; si Studio marca un hueco como interruptivo, moverlo.
   - Subtítulos → Añadir → Subir archivo → «Con tiempos» → inyectar el .srt en `#captions-file-loader` → Hecho.
   - Pantalla final → plantilla de **2 vídeos + suscribirse** (uno concreto y «mejor opción para el usuario», alineados con las cajas del cierre) → Guardar.
6. **Visibilidad.** Ojo: «Público» puede venir marcado por defecto y al guardar se publica; si se quiere revisar antes, marcar «Privado» explícitamente. Marcar Público y esperar a que la comprobación diga **«No se han encontrado problemas»** (≈15-20 min en 60 min de vídeo). Entonces **Publicar**. Si la página se bloquea: `studio.youtube.com/video/<id>/edit` → «Editar borrador» → Visibilidad. Si la comprobación encuentra problemas, NO se publica.
7. **Cierre:** guardar el enlace en `<Título>_YouTube.md`, darlo en el resumen final y cerrar la pestaña. Añadir el documental a las listas (sección 13.2).

**Permiso para publicar.** El sistema de seguridad de Claude puede frenar el clic final si no ve autorización clara; por eso el prompt lleva `PUBLICAR: sí`. Si aun así se bloquea, Claude deja todo listo, avisa con el enlace y el creador solo pulsa Publicar.

**Plan B sin PC encendido (pendiente de configurar):** `fabrica/publish.py` en Actions con la API de YouTube (sube, miniatura, subtítulos, programa a las 18:00 de Madrid). Necesita autorización única del creador (proyecto de Google Cloud, cliente OAuth «En producción» y los secrets `YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN`, que pega él mismo en GitHub). Riesgo sin confirmar: Google puede dejar en privado los vídeos de proyectos de API sin auditar.

### 16.2 iVoox

Se hace justo después de YouTube, en la misma sesión de Chrome.

1. **Preparar:** MP3 a 128 kbps estéreo (`ffmpeg -i <id>.mp4 -vn -b:a 128k <id>.mp3`, con etiquetas ID3) y **portada cuadrada 1400×1400** con el diseño de la miniatura (logo, texto grande, caja amarilla, foto a la derecha). Subir ambos a la rama `out-<id>`.
2. **Abrir** `https://podcasters.ivoox.com/#/episodes/upload` (no ivoox.com/upload). Programa «DocuVox | Documentales sonoros» ya marcado → Continuar.
3. **Audio:** descargar el MP3 dentro de la página (`fetch` a raw.githubusercontent.com) e inyectarlo en el `input[type=file]` de audio (≈1-2 min).
4. **Portada:** inyectar en el `input` con `accept="image/*"` → recorte → **Recortar** con todo el cuadrado.
5. **Campos:** Título **igual que en YouTube**. Descripción: primera frase con las palabras clave que busca la gente, lugares o protagonistas en lista, capítulos `00:00`, enlace al vídeo de YouTube, invitación a seguir DocuVox, fuentes y créditos (`creditos_publicos.txt`), sin mencionar voces sintéticas. **Uso de la IA: «Sí»** siempre. Género «Documentales y TV» · Idioma «Castellano» · **Categoría según el tema** · **5 etiquetas** concretas · Tipo «Completo» · nº de episodio. Los campos de texto con el *setter* nativo + eventos `input`/`change`; las etiquetas, escribiendo cada una + Intro.
6. **Continuar → «Compartir»:** aceptar los Términos y **Publicar**. Aparece «¡Enhorabuena! Tu episodio se ha creado correctamente».

### 16.3 Spotify

Programa en Spotify for Creators, alojado en Spotify (no por RSS de iVoox, para no duplicar): **«DocuVox | Documentales sonoros en español»** (id `0ljuy4XAHcWJft9Ts6ZAKd`), categoría «Documentales», español. Se hace después de iVoox.

1. **Abrir** `https://creators.spotify.com/pod/show/0ljuy4XAHcWJft9Ts6ZAKd/episode/wizard`.
2. **Audio:** descargar el MP3 de la rama `out-<id>` dentro de la página e inyectarlo en `#uploadAreaInput`.
3. **Detalles:** Título igual que en YouTube. Descripción en el editor enriquecido: **clic real en el editor → `ctrl+a` y `Supr` → pegar** con un evento `paste` (`ClipboardEvent` con `DataTransfer`); sin eso el contador queda en 0 y sale «Obligatorio». Alternativa probada (navegador integrado): poner la pestaña al frente (`tabs_select`), enfocar el editor por JS (`ed.focus()` + `Range` al final) y escribir con la acción `type`. Misma descripción SEO que iVoox, sin la lista de créditos (límite de 4.000 caracteres). Si la página se queda en blanco, recargar la URL del borrador (`…/episode/<id>/wizard`). Portada cuadrada en el `input` de imagen → «Guardar» en el recorte. Temporada 1, nº de episodio correlativo, tipo «Completo», contenido explícito y promocional «No».
4. **Siguiente → Revisar:** «Ahora» → **Publicar** («¡Se ha publicado el episodio!»). El email de la cuenta de Spotify debe estar verificado.

### 16.4 Shorts (5 por documental)

Objetivo: llevar espectadores al documental largo; por sí solos pagan poco. 0 créditos: todo sale del vídeo ya montado. Se miden como embudo (sección 3.7).

1. **Elegir 5 momentos** de 35 a 60 s, uno por gancho fuerte (dato récord, pregunta, giro), cortando en frases completas con el `.srt`/`align.json`; a partir de la primera medición, por picos de retención.
2. **Montaje vertical 1080×1920** (`shorts.py`, ffmpeg): fondo del propio plano desenfocado y oscurecido, vídeo 16:9 centrado, logo DocuVox arriba, **gancho arriba** (Barlow Black + caja amarilla #F2FF00), **subtítulos grandes** en mayúsculas en zona segura (y=1200), «DOCUMENTAL COMPLETO EN EL CANAL» los últimos 6 s, **sin fundido desde negro** (el primer fotograma es la portada en IG/TikTok). Versión YouTube y versión IG/TikTok (sin logo ni palabra YouTube, cierre «BUSCA DOCUVOX»).
3. **Textos:** ganchos y títulos más sensacionalistas (mayúsculas, cifra de impacto, emoji), **siempre con datos ciertos**. Título con gancho + palabra clave + `#shorts`; descripción de 1-2 líneas + enlace al documental + hashtags; 10 etiquetas; no creado para niños; sin promoción; Uso de IA según el contenido de su tramo; español (España); Educación.
4. **Subir de uno en uno** (descarga desde la rama dentro de Studio e inyección en `Filedata`) y comprobar que no quedan borradores duplicados. **Publicar los 5 a la vez y en público** en cuanto el documental esté publicado (si hubiera que programar, como mucho a 30 min). Rellenar **«Vídeo relacionado»** con el documental largo cuando el Short termine de procesarse (da error si aún procesa: esperar 2-3 min y comprobar recargando); poner además el enlace en la descripción. Comentario fijado en cada Short con el enlace al documental.
5. **Trucos de Studio comprobados:** título y descripción con un `Range` sobre el propio `#textbox` + `insertText` (`execCommand('selectAll')` selecciona toda la página); el título escrito por JS justo tras inyectar el archivo se pisa con el nombre del archivo: esperar ~10 s, clic real y escribir; al escribir «#» se abre la lista de hashtags y bloquea el guardado: cerrarla con un clic fuera (**no pulsar Escape**: abre «Cancelar la subida»); Publicar tarda hasta 30 s en activarse; fecha y hora de «Programar» con triple clic + escribir + Intro; si sale «Aún estamos comprobando tu contenido», pulsar «Entendido».
6. **Instagram/TikTok:** subir con `file_upload` (≤3,8 MB: comprimir a 720p). Texto: gancho + pregunta + «link en bio / busca DocuVox en YouTube» + 6-8 hashtags. **Instagram: escribir la descripción con teclado** (pegada por JS se publica vacía) y comprobarla en el reel. **TikTok: hashtags con teclado**; la portada se cambia después en TikTok Studio. Bios orientadas a YouTube; enlace de bio de IG con LinkTwin (abre la app de YouTube; gratis hasta 500 clics/mes), editable solo desde el móvil; TikTok sin enlace hasta 1.000 seguidores. Los avisos programados dependen de que Chrome esté abierto y la extensión conectada.

### 16.5 Entrega

En la carpeta del proyecto, `.mp4`, `.srt`, miniaturas A y B, `_YouTube.md`, `_creditos_completos.txt` y `_guion.md`. Si algo debe quedar en una carpeta del PC y la app de escritorio está conectada, se escribe allí y se dice dónde.

### 16.6 Resumen final (plantilla)

| Concepto | Dato |
| --- | --- |
| Enlace de YouTube | https://youtu.be/… (publicado / pendiente y por qué) |
| iVoox | Episodio publicado (nº y categoría) |
| Spotify | Episodio publicado (nº) |
| Duración final | 00:00 (objetivo: 00 min) |
| ElevenLabs | Créditos gastados en voz y música · saldo restante |
| Imágenes IA | Generadas por `ai_free`, Weave y Figma (cupos) |
| vidIQ | Créditos gastados |
| GitHub Actions | Minutos de render usados |
| Música | Pistas usadas, fuente y licencia |
| Archivo | Nº de imágenes y vídeos por fuente (Commons, BNE, Europeana…) |
| Recreaciones | Cuántas y con qué (estilo IA y declaración marcada) |
| Entregables | Lista de archivos en la carpeta |
| Medición (48 h y 7 días) | Registrada en el Historial (sección 3.6) |
| Revisión cruzada | Resultado de cada rol por ronda (APROBADO o CAMBIOS), cambios hechos y lo que quedó sin resolver |
| Mejora para el siguiente | Una línea |

---

## 17. Referencia técnica

### 17.1 Arquitectura y conexiones

Claude piensa, escribe y elige en la conversación; todo lo pesado (descargas, alineación de voz, 2,5D, grafismo, mezcla, codificación) ocurre gratis en GitHub Actions; el resultado llega a la carpeta del proyecto. Secuencia: arranque → validación y SEO → documentación → diseño → guion con anclas → voz → **casting con frase** → **render en partes** → control de calidad → miniaturas y paquete → entrega → publicación (YouTube, iVoox, Spotify, Shorts) → resumen y medición.

| Pieza | Dónde | Para qué | Cuota |
| --- | --- | --- | --- |
| ElevenLabs | Conector · plan Creator | Solo voz y música en último recurso (nunca imágenes) | 125.822 créditos/mes |
| Figma / Weave | Conector · fichero iQVFmIETOISH9JHOXbZXHv | Recreaciones | Cupo IA diario (01:00) |
| GitHub | Conector · cuenta xvlerma | Fábrica y render (Actions) | Repo público = gratis |
| Claude in Chrome | Extensión en el Chrome del PC | Publicar en Studio con la sesión del creador | — |
| vidIQ | Conector | Outliers, SEO y transcripción | Según plan |
| Secrets del repo (`PIXABAY_API_KEY` para imágenes de stock, no música; `FREESOUND_API_KEY`; `EUROPEANA_API_KEY`; `HF_TOKEN`; `WAVESPEED_API_KEY`; `CLOUDFLARE_*`; `REPLICATE_API_TOKEN`) | Repo | Stock, sonido, archivo europeo, generadores | Gratis |
| App de escritorio | Tu PC | Carpeta del proyecto y navegador integrado | — |

Intro `assets/intro/docuvox.mp4` (6,8 s); marca `assets/brand` (logo, mosca, Barlow Condensed). Las claves no están en este documento.

### 17.2 `job.json`

Campos base: `id`, `title`, `stage`, `theme`, `brand`, `music`, `audio`, `intro`, `must`, `overlays`, `cold_secs`, `chapters`, `picks`, `qpicks`, `rev`. Codificación: `parts`, `codec: "hevc"`, `max_kbps`, `audio_kbps`.

| Campo | Qué es |
| --- | --- |
| `align` | `true`: alinea la voz palabra a palabra (faster-whisper) y activa las anclas. `align_model`: `base` (defecto) o `small` |
| `"at"` en un plano | Palabra o frase exacta de la unidad donde empieza el plano |
| Unidad `T` | Título o capítulo con pausa propia: `{"k": "T", "card": {...}, "secs": 4, "voice": "url opcional", "sting": "pista"}` |
| `bando` | Paleta por grupo: `{"izquierda": [r,g,b], "derecha": [r,g,b]}` |
| `auto_sfx` | `{}` por defecto (sin golpes automáticos); `sfx_max` (5) por efecto |
| `reuse` | `{"max": 1, "gap_secs": 600}` límite de repeticiones (máx. 1 = ninguna) |
| `no_pad` | `true`: prohibido rellenar repitiendo planos |
| `only` | Lista de planos para re-render parcial |
| `lugares` / `prohibidas` | Palabras obligatorias y prohibidas por búsqueda (coherencia) |
| `gloss` | `["CEDA", "la gran coalición…", "derecha"]`, con `gloss_at` y `gloss_dur` |
| `lt` | Rótulo: `["Nombre", "cargo", "bando"]`; `lt_at` retrasa su entrada |
| Tarjetas con `commons` o `image` | Se descargan las fotos dentro del grafismo |

### 17.3 Estado del motor

| Pieza | Estado | Cómo se usa |
| --- | --- | --- |
| Alineación palabra a palabra | Hecha | `"align": true`; copiar `align.json` a `jobs/<id>/` tras el casting |
| Anclas `at`, rótulos con bando, unidad `T`, sin relleno por repetición, límite de repeticiones | Hechas | Secciones 8 y 17.2 |
| Golpes automáticos | Hechos | `auto_sfx` vacío por defecto |
| Glosario y tarjetas `cast`, `seats`, `versus`, `recap`, `ficha` con foto | Hechos | Sección 9 |
| Casting con frase, informe y hojas de sincronía, subtítulos a la palabra | Hechos | `cast_NN.jpg`, `sincronia.txt`, `sincronia_NN.jpg`, `.srt` con tiempos reales |
| Miniatura DocuVox | Hecha | `python fabrica/thumb.py salida.jpg --foto … --grande … --caja … --sub … [--fondo …] [--recorte x0,y0,x1,y1]`; genera también `_mini.jpg` |
| Re-render parcial `only` | Pendiente | Mientras tanto, parche por superposición con una sola recodificación |
| `router.py`, `resolutor.py`, `genvideo.py`, `genfree.py`, `ingesta.py`, `estilo.py`, `coherencia.py`, `revision.py` | Hechos (comprobado en el repositorio el 01-12-2026) | Sección 14, 5.2 y 17.4 |
| `revision_cruzada.py` (material de la Fase 4 y regla de decisión) | Hecho (02-12-2026, probado con un vídeo y firmas sintéticas; sin episodio real) | Sección 5.6 |
| `ritmo.py` (puerta de ritmo, avisos) | Hecho (01-12-2026, probado con EDL sintético; sin calibrar con episodios reales) | Sección 11.10 |
| `fabrica/anim/` (plantillas Manim) y `anim.json` | **No existe en el repositorio a 01-12-2026** | Hasta crearlo, los mecanismos y datos se resuelven con `cards.py` y los mapas propios; Manim sigue siendo la norma para cuando exista |

Hitos del motor (no son versiones del documento): F10 `estilo.py`, `ingesta.py`, informe de generadores y limpieza de metadatos; F11 `genvideo.py`, formato único de clip, fichas de licencia de vídeo; F12 los 18 generadores dados de alta; F13 `router.py` y `resolutor.py`.

### 17.4 Comandos

- `python3 fabrica/revision.py jobs/ID out/edl.json` puerta de reparto de pantalla: código 1 = no renderizar.
- `python3 fabrica/ritmo.py out/edl.json` avisos de ritmo (tramos sin cambio, animaciones seguidas); `--estricto` para bloquear.
- `python3 fabrica/revision_cruzada.py prepara out/ID.mp4 out/edl.json` genera el material de la Fase 4; `... decide out/revision_cruzada/firmas.json` aplica la regla de decisión.
- `python3 fabrica/router.py jobs/ID` clasifica cada plano.
- `python3 fabrica/resolutor.py jobs/ID --sondeo --escribe` resuelve con lo disponible.
- `python3 fabrica/genvideo.py jobs/ID --plan` prepara la pasada de navegador sin gastar cuota; `--prov zerogpu` genera con un proveedor concreto.
- `python3 fabrica/ingesta.py jobs/ID CARPETA --fuente PLATAFORMA` mete en el repo lo descargado a mano.

Dos trampas: el comando corto de GitHub para lanzar workflows falla porque GraphQL está bloqueado (usar la API REST), y nunca subir el `job.json` de un episodio sin querer (dispara el render entero).

### 17.5 Errores conocidos y cómo evitarlos

| Fallo | Causa | Solución |
| --- | --- | --- |
| ≈ 6.600 créditos gastados mezclando | Montaje en el sandbox de ElevenLabs | Todo el montaje en GitHub Actions |
| El render no arranca tras cambiar código | El workflow solo mira `jobs/*/job.json` | Subir `rev` |
| «Forbidden» al descargar voz | URLs de ElevenLabs caducadas | URLs frescas + caché por id |
| Clips sin relación o con CGI | Búsqueda a ciegas en stock | Archivo primero + revisión de cada plano |
| MP4 de más de 400 MiB | Límite de entrega | HEVC a 750 kbps (50 min ≈ 300 MB) |
| Render de 50 min demasiado largo | Un solo trabajo | `parts: 4` en paralelo (≈ 75 min) |
| Wikimedia devuelve 429 | Demasiadas peticiones | Espaciado de 0,6 s y reintentos |
| Fotos y rótulos desfasados respecto a la voz | Planos repartidos a partes iguales | Alineación palabra a palabra + anclas |
| Título del documental en mitad de una frase | Iba dentro de una unidad de narrador | Unidad `T` en pausa propia |
| Vinilo y libro repetidos | Relleno repitiendo stock | `no_pad` + `reuse` + clichés prohibidos |
| Tocadiscos a color cuando se hablaba de telégrafos | Búsqueda por concepto genérico | Búsqueda por nombre propio y revisión plano contra frase |
| Cartel de 2001 como «Cáceres 1936» | Archivo con carteles modernos; coincidencia por nombre del autor | Verificar fecha y descripción, no solo la miniatura |
| Sonido chirriante repetido | Golpe de aire en las 57 tarjetas | `auto_sfx` desactivado y tope de 5 usos |
| 50,8 min en vez de 60 | Guion corto: 5.900 palabras en vez de ~7.000 | Contar palabras antes de generar la voz: 116 × min |
| Narración monótona | Narrador el 90 % del tiempo | Reparto de voces y respiraciones musicales |
| Público perdido con nombres y siglas | Sin contexto de entrada ni glosario | Capa de accesibilidad |
| Cargo cortado en la ficha | Texto sin ajustar al ancho | Las tarjetas ajustan y saltan de línea (hasta 3); cargos de menos de 60 caracteres |
| El casting se colgó 45 min | Reintentos largos ante errores 4xx | Sin reintentos en 400/401/403/404/410/424 |
| El render cayó en dos partes | Tarjeta `doc` sin imagen | `f_doc` dibuja tarjeta tipográfica si no hay imagen |
| Imágenes ajenas al lugar; lugar sin fotos libres; planos sin relación con la locución | Búsquedas por lugar devuelven de todo; regla «sin SA»; relleno genérico | `lugares`/`prohibidas`, SA permitido, `coherencia.py`, IA o tarjeta para lo que falte, revisión de todas las hojas |
| Lugar repetido 4-5 veces | Pocas fotos libres | Más candidatos o más grafismo en ese tramo |
| El montaje final no arrancó | Cupo gratuito de Actions agotado | Repo público |
| Ventana de otra extensión bloqueó a Claude en Studio | Panel de vidIQ encima | Desactivar vidIQ en Studio; si pasa, recargar `video/<id>/edit` → «Editar borrador» |
| Fotos ajenas a la frase (natación, anuncios con esvásticas, Kremlin actual…) | El primer candidato y rotaciones con relleno | Mapa manual `fix.py` y revisión de todas las hojas `sincronia_NN.jpg` |
| ≈130 planos fijos de más de 11 s | Pocas imágenes por unidad | Segundo plano automático a mitad de frase desde `edl_prev.json` |
| Contadores «7.049» o «503» en las hojas | La hoja captura el contador a mitad de animación | No es un fallo |
| Empalmar HEVC con `-c copy` rompe el vídeo | Fotogramas que dependen de otros | Parche por superposición con una recodificación, o re-render parcial |

### 17.6 Costes y tiempos

Medido: ≈ 710 créditos de voz por minuto de documental.

| Duración | Voz (créditos) | Render en GitHub | Tiempo total aprox. |
| --- | --- | --- | --- |
| 10 min | ≈ 7.100 | ≈ 20-30 min | ≈ 2 h |
| 20 min | ≈ 14.200 | ≈ 40-50 min | ≈ 3 h |
| 25 min | ≈ 17.800 | ≈ 45-60 min | ≈ 3-4 h |
| 40 min | ≈ 28.500 | ≈ 60-75 min (4 partes) | ≈ 4-5 h |
| 60 min | ≈ 42.700 | ≈ 75-90 min (4 partes) | ≈ 5-6 h |

Con 125.822 créditos al mes caben unos 8 episodios de 20 min, 4 de 40 min o 2 de 60 min. Alternar voces no sube el coste. (La fila de 20 min es una interpolación.)

---

## 18. Banco de variantes y adaptación a otros nichos

**Variar, no copiar.** Lo que funcionó en un episodio se guarda como recurso para elegir según el tema; nunca se aplica entero ni igual en dos episodios seguidos. Lo que es **siempre** (sincronía, coherencia, licencias, voces ≤ 65 % narrador, publicación) no cambia; lo creativo, sí.

### 18.1 Menú de variantes

| Capa | Cuándo se aplica | Cuándo no | Cómo |
| --- | --- | --- | --- |
| Sincronía palabra a palabra | **Siempre** | — | Sección 8 |
| Apertura con ancla + cliffhanger + título locutado | **Siempre** | — | Sección 6.1 |
| Música y efectos sin repeticiones molestas | **Siempre** | — | Sección 12 |
| Coherencia de metraje y límite de repeticiones | **Siempre** | — | Secciones 8 y 10 |
| Rótulo en cada persona, lugar y documento | **Siempre** la primera vez; luego, si pasan más de 5 min | — | Sección 9.2 |
| Contexto de entrada (60-120 s) | Muchos nombres, siglas o antecedentes; público divulgativo | Un solo protagonista o tema muy conocido | Tras el título |
| Tablero de protagonistas por bandos | 5 o más protagonistas, o dos bandos | Uno o dos protagonistas | `cast` con colores fijos |
| Glosario en pantalla | Siglas, cargos o instituciones que hoy no se entienden | Temas sin jerga | `gloss`, la primera vez y cada ~10 min |
| Recapitulación cada 8-12 min (15-25 s) | Más de 25 min o trama enrevesada | Episodios cortos | Narrador + `recap` |
| Reparto de voces completo | Documentos, cartas, discursos o declaraciones reales | Formato B autor-presentador | Sección 7 |
| Co-narradora | Más de 40 min, densos y expositivos | Docudrama corto o autor | Bloques de 10-40 s |
| Grafismo denso (≥ 30 %) | Temas abstractos, con cifras, votaciones, procesos, mapas | Temas muy visuales con buen archivo | Sección 9.2 |
| Ilustración IA de las pequeñas historias | Muchas anécdotas sin archivo útil | Archivo real abundante y potente | Sección 10.4; estilo distinto en cada episodio |
| Ángulo mito/realidad («sin mitos de…», «lo que no te contaron», «expediente», «juicio a…», «la otra versión», cuenta atrás de mitos) | Temas trillados en YouTube | Temas poco conocidos: ahí manda la historia | Promesa y título |
| Humor puntual (una línea seca, un personaje con ironía, una tarjeta-chiste) | Anécdotas reales absurdas o humanas | Temas trágicos, víctimas recientes o violencia | — |
| Tono épico (música, ritmo de planos, voz épica) | Batallas, gestas, caídas de imperios | Temas íntimos o de investigación fría | Sección 6.2 |
| Grafismo renovado (líneas de tiempo verticales, fichas, mapas de relieve, documentos ampliados, contadores) | Siempre que el anterior se repita | — (siempre variar algo) | Sección 9.2 |
| Paralelismos con la actualidad | Solo si ayudan a entender y son exactos | Nunca para equiparar partidos o personas de entonces con los de hoy | Lenguaje de hoy para describir, no para comparar |

### 18.2 Otros nichos

| Nicho | Piel | Archivo auténtico | Accesibilidad típica | Voces típicas | Grafismo estrella |
| --- | --- | --- | --- | --- | --- |
| Antigüedad | `antiguo` | Grabados, museo, fotos del XIX | Mapa + cronología | Narrador + fuentes clásicas leídas | `mapfly`, `timeline`, `doc` |
| Edad Media | `medieval` | Manuscritos, mapas antiguos | Mapa + dinastías | Narrador + crónicas leídas | `mapfly`, `cast`, `doc` |
| Siglos XIX-XX, guerras y política | `guerra_moderna` | Fotografía y prensa de época, película PD | **Completa**: contexto, bandos, glosario, recaps | Reparto completo | `cast`, `seats`, `versus`, mapas de frentes |
| Crímenes y misterios | `crimen` | Documentos judiciales, prensa | Tablero de implicados | Narrador + declaraciones reales | `board`, `scan`, `split` |
| Ciencia y exploración | `ciencia` | NASA, ESA, diarios de expedición | Glosario técnico | Narrador + co-narradora | `counter`, esquemas |
| Biografías | `biografia` | Retratos, cartas, lugares | Cronología vital | Narrador + cartas del protagonista | `ficha`, `timeline`, `doc` |
| Asia | `oriente` | Ukiyo-e, fotos del XIX | Mapa + nombres | Narrador + textos clásicos | `mapfly`, `timeline` |

Lo único fijo en cualquier nicho es la capa DocuVox: intro, mosca, punto amarillo en los rótulos, pantalla final y miniatura, además de las reglas de sincronía.

---

## 19. Decisiones de unificación

Al fusionar las versiones v6 a v11 se resolvieron estos choques; lo de la columna «Ahora» es lo único vigente.

| Tema | Antes (según la versión) | Ahora |
| --- | --- | --- |
| Planos largos | 6,5 / 8 / 9,5 / 11 s | 6,5 s en todo |
| Repeticiones | Hasta 2 veces (`reuse` 2) | Ninguna (`reuse` máx. 1) |
| Miniatura | B/N; solo la B | A color; A y B al A/B de YouTube (solo la B si no hay A/B) |
| Pantalla final | 1 vídeo + suscribirse | 2 vídeos + suscribirse |
| Uso de IA (YouTube) | Siempre «No» | Según el estilo IA (sección 4.1); iVoox siempre «Sí» |
| Arranque | Turno de 4 preguntas | Sin turno; solo se detiene si falta el título |
| Narrador | 60-70 % | Máx. 65 % |
| Repositorio | Privado | Público |
| Licencias | NC/ND/SA vetadas sin matices | NC y ND vetados; SA permitido en imagen y vídeo con crédito; música y miniatura sin SA; «No comercial» solo para pruebas |
| Orden de producción | Guion primero | Conflicto → promesa → título → miniatura → guion |
| Imágenes IA | «Solo Weave o Figma» (v6) | `ai_free` → Weave → Figma; ElevenLabs nunca (el veto de la v6 iba contra gastar créditos de voz en imágenes) |
| Vídeo IA | Previsto en la clase `ia` y en la animación | Congelado hasta 3 episodios medidos |
| Escalón «tarjeta» | Último recurso siempre | Solo si la frase lleva dato o cifra; si no, `revisar.json` |
| Recreaciones | Tope 0-15 % y «entre dos planos reales» | Sin tope en tramos de acción; el rótulo «Recreación» solo en citas dramatizadas con voz |
| Duración por defecto | 25 / 40 / 60 min | 20 min (hipótesis «Probar») |
| Fuentes de música | Incluía Openverse e Internet Archive | Mixkit Music y Scott Buckley; Openverse/ccMixter e Internet Archive vetados |
| Numeración | «v10–v13» eran hitos del motor | Hitos F10–F13; el documento es una sola versión |
| Mid-roll y cliffhanger | `docs/PRODUCCION.md`: cliffhanger resuelto después del mid-roll; v9: mid-roll tras cliffhanger resuelto | Tras cliffhanger resuelto; la variante del manual se prueba (3.4, 3.9) |
| Revisión final | Cada rol aprobaba su propio trabajo | Revisión cruzada de 3 roles (5.6): un CAMBIOS bloquea, 2 rondas, bloqueos duros no se publican; el intervalo de ritmo del borrador (60 s) se fija en 45 s |
| Equipo de tres roles | Prompt suelto con nombres de personas, generadores «No comercial» como inventario normal y gasto en vídeo IA | Sección 5.5, sin nombres, con licencias de `licencias.py` y el vídeo IA congelado |
| Numeración | Textos v14 | La v20 es la misma norma con la sección 5.5, la 5.6 y la 11.10 añadidas |
| Reparto de pantalla | Archivo 55-65 % (v6) frente a ≥ 12 % (`revision.py`) | ≥ 12 % es el mínimo duro; 55-65 % el objetivo en documentales de archivo |
| Tarjetas de datos y parallax | `revision.py` los contaba como texto y no contaba el parallax como movimiento | Tarjetas de datos = grafismo y movimiento; fotos e ilustraciones con cámara = movimiento (corregido en `revision.py`) |
| Persona del prompt de descubrimiento | «Eres Paddy Galloway…» | Director editorial que aplica el método sin hablar en nombre de nadie ni atribuirle opiniones |
| Preguntas en el modo descubrimiento | Hasta 2 preguntas | Ninguna: se toman las opciones recomendadas |
| Shorts de promoción | Hasta 3 | Hasta 5 (sección 16.4) |
| «Sin IA en créditos» | Convivía con «declarar IA» | Los créditos no mencionan IA; el campo de plataforma se marca igual |
