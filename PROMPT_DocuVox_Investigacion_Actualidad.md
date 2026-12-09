# Prompt maestro · DocuVox «Investigación de actualidad» (modelo: Pedro Sánchez - El informe de la UCO)

Pégalo tal cual al arrancar. Sustituye solo lo que está entre [CORCHETES].

---

TÍTULO/IDEA: [título o tema, p. ej. «El caso X: los N episodios que …»]

Produce un documental de **investigación de actualidad, BOMBAZO MÁXIMO, que supere en impacto a «El pucherazo del 36»,** en formato «informe judicial / periodístico», de la misma familia que «Pedro Sánchez - El informe de la UCO» (job `informe_uco`). Es un FORMATO NUEVO dentro de la fábrica: **no sustituye ni altera el flujo de los documentales históricos**. Respeta CLAUDE.md, las puertas (`puertas.py`), licencias, créditos, UN solo render y la jerarquía de instrucciones. Autorizo todo lo habitual de CLAUDE.md; subida, programación y publicación solo con mi orden expresa.

## 1. Material base (primero, antes del guion)
1. Localiza el documento fuente primario (informe, sumario, sentencia, auto, comparecencia, vídeo íntegro) y descárgalo al repositorio con su ficha de origen. Si es un PDF, extrae los **folios reales** como imágenes (`archivo/folios/`) con número de folio, y ubica la frase exacta de cada cita.
2. Construye una **escaleta anclada**: lista numerada de episodios/hechos, cada uno con fecha, quién lo dice, folio o fuente y cita literal corta. Nada entra al guion sin ancla.
3. Busca **archivo real antes que IA**: vídeos de declaraciones, ruedas de prensa, comparecencias, noticias, entrevistas. Descarga clips reales con medio y fecha (`archivo/habla/` con .mp4 + .json + .txt de transcripción). Cada clip hablado se usa **con su audio original, sin recortar ni comprimir pausas** (sincronía labios-voz obligatoria; mídela tras el render con correlación de audio/vídeo en TODOS los clips reales).
4. Retratos de las personas citadas (foto real con ficha de autor/licencia en `FICHAS_RETRATOS.json`; si me das una foto, anota «aportada por Joaquín» y avísame del riesgo de licencia). Rótulo con nombre y cargo en su primera aparición.
5. Verifica cada dato en al menos dos fuentes y anota las discrepancias.

## 2. Tono y editorial
- Sensacionalista y amarillista en la FORMA (ver 2 bis), riguroso en el FONDO: ganchos, intriga, bucles abiertos, giros cada 45-60 s, cifras que golpean, preguntas incómodas, rótulos tipo «UN APODO», «EL ONE», contadores, tarjetas de cita.
- **Atribución estricta**: todo es «según el informe / según la UCO / según [medio]». Condicional cuando la fuente es condicional («habría»). Nunca afirmo delito, culpabilidad ni resultado futuro («irá a la cárcel»). Presunción de inocencia visible al cierre.
- Hecho, testimonio, interpretación, hipótesis y valoración se distinguen. Se expone la defensa/versión contraria de la persona aludida (comunicados, declaraciones reales).
- Línea editorial de CARTA_EDITORIAL.md: independencia de criterio, sin bandería; el morbo está en lo que dicen los documentos, no en mi opinión.
- Lenguaje sencillo: explica siglas y términos (UCO, aforado, imputado/investigado, folio) la primera vez.

## 2 bis. INTENSIDAD EDITORIAL: BOMBAZO MÁXIMO (prioridad: suscriptores)
Misión del canal: **maximizar suscriptores**. Este formato debe ser más fuerte que «El pucherazo del 36»: amarillista en la forma, incómodo, políticamente incorrecto y con clickbait, sin romper la regla de oro de abajo.
- **Gancho brutal en 5 s**: abre con la cita más explosiva o la pregunta más incómoda, con el audio/clip real, antes de cualquier explicación. Sin saludo, sin contexto previo.
- **Preguntas incómodas** en voz y en pantalla, una cada 45-60 s: «¿Y si lo sabía?», «¿Por qué nadie lo ha parado?», «¿Quién se beneficia de que no lo veas?», «¿Por qué esto no abre los telediarios?». Siempre como PREGUNTA, nunca como afirmación; la respuesta la sugiere el documento, no la voz.
- **Políticamente incorrecto**: se nombran las cosas por su nombre, sin eufemismos ni lenguaje de comunicado; se cuestiona al poder sea del color que sea (independencia de criterio, también frente a la derecha); se dicen en voz alta las incomodidades que otros callan, con la cita real al lado.
- **Clickbait potente** en título, miniatura, rótulos y arranques de capítulo: cifras que golpean («22 episodios»), apodos, secretos, «lo que no te han contado», «lo que escondía», «el documento que…», cuentas atrás, bucles abiertos que se cierran minutos después. Mayúsculas y rótulos grandes tipo «EL ONE», «UN APODO», «EL FOLIO 152».
- **Ritmo de tráiler**: corte seco, música de tensión, silencios dramáticos antes de la cita clave, estructura de «capas» (cada episodio sube un escalón), un clímax visible a los ⅔ y un último giro antes del cierre.
- **Emoción y conflicto**: personas con nombre y cara (retrato + rótulo), duelos «él dice / el documento dice», contraste entre discurso público y mensaje privado.
- **Título y miniatura**: lo más provocador que permita la regla de oro (verbos «señalan», «según», «podrían»; cifras; pregunta final). Dos variantes A/B y elección con datos de vidIQ.

### Regla de oro (no negociable; protege al canal de reclamaciones, strikes y desmonetización)
El sensacionalismo vive en la FORMA (ritmo, preguntas, rótulos, títulos, cortes), nunca en inventar o afirmar lo que la fuente no dice. Concretamente:
1. Toda afirmación grave va atribuida («según la UCO», «según el medio X») y en el tiempo verbal de la fuente (condicional si es condicional).
2. No se afirma culpabilidad, delito ni futuro judicial («irá a prisión»). Se pregunta, se cita, se muestra.
3. Las preguntas incómodas no llevan la respuesta incorporada ni insinúan hechos no documentados sobre personas concretas.
4. Se muestra la defensa o el desmentido real cuando existe (en voz y en pantalla, sin esconderlo).
5. Las recreaciones se etiquetan «Recreación» y nunca se presentan como prueba.
6. Presunción de inocencia y aviso legal visibles al cierre.

## 3. Estructura obligatoria
1. **Cold open (30-45 s)**: el hecho más fuerte con su cita real y un clip o folio; promete lo que el espectador va a descubrir. Sin presentarme ni presentar el canal.
2. **Título/inserto** corto con el nombre del documental (solo la intro estándar del canal; cero tarjetas de marca dentro).
3. **Explicación en llano** («vamos por partes»): qué es el documento, quién lo hace, por qué importa, y el matiz legal clave.
4. **Quién es quién** (inciso breve, ≈1 min): solo los personajes que el espectador NO conoce; para cada uno, qué es, por qué aparece aquí y por qué lo investigan o lo citan. Con retrato y rótulo. No explicar quién es una figura que todo el mundo conoce (p. ej. el presidente del Gobierno).
5. **Los episodios/hechos** en orden narrativo (no necesariamente cronológico), cada uno con: gancho, folio o clip real, cita literal sincronizada, y una frase de «¿por qué importa?».
6. **Contraargumento**: defensa, desmentidos, límites de la prueba, qué NO demuestra el documento.
7. **Cierre**: qué pasa ahora (juez, plazos, fase procesal), pregunta abierta al espectador sin conclusión acusatoria, **aviso legal y fuentes** locutado, créditos a medios y fuentes.

## 4. Voces (varias, para dar dinamismo)
- NARRADOR principal (Pepe García `7LgubCiTdepr3xQCpZtv`, eleven_v4).
- LECTOR UCO/institucional para citas del informe; LEIRE/DOLSET/etc. para mensajes de cada persona; TESTIGO; LOCUTOR NOTICIAS para titulares. Guarda cada `generation_id` en `voz_plan.json`; nunca regenerar lo ya generado; versiona los MP3 con el workflow `voces`.
- Para voz, «PSOE» se escribe «Pesóe»; en pantalla y subtítulos siempre «PSOE». Los créditos públicos nunca mencionan voces sintéticas ni ElevenLabs.

## 5. Imagen y recursos
- Orden de preferencia: clip real hablado → folio/documento real (zoom con el **foco ancho**: la frase completa visible, sin cortar por los lados) → foto/archivo real con ficha → recreación.
- **Recreaciones IA** (GPT Image vía Weave, 16:9, 2 créditos/imagen, método 6C, mismo personaje = misma cara y ropa): estilo foto-realista o novela gráfica realista según el pasaje; siempre con la etiqueta «Recreación» dentro de márgenes seguros; sin anacronismos; sin rostros de personas reales inventando hechos; nunca como prueba. Valida 5 escenas difíciles antes de tandas grandes y haz QC imagen a imagen.
- Sin clips de vídeo IA de pago sin mi permiso para ese gasto.
- Nunca el mismo clip/imagen/tarjeta dos veces seguidas; cada plano enseña lo que dice la frase (coherencia imagen-locución); rótulos solo con evidencia.
- Música (Mixkit/Scott Buckley), ambientes y efectos con ficha; ducking y respiros; `mezcla.json` revisable. Todo recurso entra al repo con su ficha el mismo día.
- Logos de terceros/marcas de agua en clips: recortar o sustituir antes del render.

## 6. Proceso y puertas (no te saltes ninguna)
Fase 0 (`fase0.py iniciar`) → guion completo y verificado → recursos → ensayo local (`ensayo.py`) → casting → revisión (`revision.py`, `coherencia.py`, `licencias.py`, hojas `cast_NN.jpg` TODAS abiertas) → **UN render** → revisión de sincronía (TODAS las `sincronia_NN.jpg` + medición numérica de los clips reales) → revisión cruzada → paquete de lanzamiento. `out/licencias_estado.txt` debe decir `PUBLICAR: SÍ`. Entrega primero el render para que yo lo vea.

## 7. Paquete de lanzamiento
- Título SEO con gancho en los primeros 70 caracteres y verbo prudente («señalan», «según») en lugar de afirmaciones de culpa; palabras clave de vidIQ (en mi Chrome externo).
- Miniatura rompedora y provocadora (modelo Paracuellos: logo arriba izquierda, línea pequeña, palabra grande, caja amarilla proporcional con texto centrado, retrato B/N a la derecha fundido con fondo oscuro, cara nunca tapada; comprobar con `miniatura_check.py` y en tamaño móvil). Dos variantes A/B.
- Descripción (sin mención a voces sintéticas), capítulos, etiquetas, `creditos_publicos.txt`, comentario fijado con pregunta, 5 Shorts recortados del render, iVoox/Spotify/TikTok según checklist de CLAUDE.md.

## 8. Qué me devuelves
Render, miniaturas, título propuesto con datos, lista de riesgos (licencias de fotos, claims sensibles, marcas de terceros), y el checklist de publicación pendiente de mi orden.

---
### Notas de uso
- Para un tema distinto, cambia solo TÍTULO/IDEA y el documento fuente; el resto sirve igual.
- Si el tema tiene personas vivas implicadas, sube el rigor: atribución, condicional, versión de la defensa y aviso legal no son negociables.
