# ROADMAP MAESTRO DE DOCUVOX · Fases 0–3

Punto de referencia único del roadmap (integrado el 7-12-2026). Explica qué se hace, quién responde, dónde está el procedimiento y
qué evidencia lo da por cumplido. Los procedimientos siguen en sus documentos; los pendientes y decisiones vigentes del último
episodio, en `docs/PENDIENTES.md`. Jerarquía: `CLAUDE.md` > `docs/PRODUCCION.md` > este roadmap > manuales de detalle.

**Vocabulario de estado:** *acordado* (decidido, sin implementar) · *implementado* (existe en código o documento) · *probado en un
piloto* · *probado en producción* (en un episodio real) · *aceptado por Joaquín* · *pendiente*. Un nombre en el catálogo, un script
disponible o un informe redactado acreditan cosas distintas.

## Respuestas rápidas para una conversación nueva
| Pregunta | Dónde |
|---|---|
| ¿Qué pretende DocuVox? | §3 Misión |
| ¿En qué fase estamos y cuál es el modelo? | §4 y 0.11 (EJ20-C, *Calvo Sotelo*; siguiente fase: 1) |
| ¿Cómo se elige el próximo documental? | 0.9 (vía A: tema de Joaquín; vía B: delegado) |
| ¿Quién responde de cada decisión? | §5 Organigrama (detalle operativo en `docs/PRODUCCION.md`, Equipo funcional) |
| ¿Qué sabe hacer ya la fábrica? | línea **Estado** de cada subfase y de cada fase |
| ¿Antes del estreno / YouTube / otras plataformas? | 0.11 · Fase 1 · Fase 2 |
| ¿Qué es autónomo y qué decide Joaquín? | §5 «Decisiones que conserva Joaquín» y `CLAUDE.md` (Arranque) |
| ¿Qué hacer a continuación? | §6 Siguiente paso |

## 3. Misión

DocuVox es un canal documental generalista en español. Produce películas de historia, política, economía y otros géneros que tengan una promesa clara para su audiencia. Aspira a una realización audiovisual profesional, reconocible y suficientemente buena para sostener el interés por la historia que cuenta.

**YouTube es la plataforma principal.** Buscamos que una persona descubra un documental, encuentre lo que le prometieron el título y la portada, quiera ver otro episodio y tenga una razón para suscribirse. En Spotify e iVoox también buscamos oyentes recurrentes y posibles ingresos propios.

Cada decisión de producción debe considerar:

- La aportación real al documental.
- El rigor de lo que se afirma y de lo que la imagen parece acreditar.
- La identidad editorial y estética de DocuVox.
- El efecto sobre comprensión, emoción y ritmo.
- El coste total en dinero, créditos, tiempo, tokens y retrabajo.
- La posibilidad de recuperar el material y repetir el proceso en una conversación nueva.

Los recursos gratuitos y los ya disponibles tienen prioridad cuando resuelven bien la escena. Joaquín está dispuesto a añadir créditos cuando una mejora los justifique. La fábrica debe explicar qué se conseguiría con ellos y trabajar dentro del presupuesto autorizado para cada encargo.

## 4. Estado general y decisión de partida

| Fase | Objetivo | Estado al cierre de EJ20-C |
|---|---|---|
| **0 · Fábrica y documental modelo** | Producir de principio a fin y entregar un documental profesional con su paquete de lanzamiento. | **Hito editorial cumplido.** Joaquín aprobó *Calvo Sotelo* como documental modelo. Siguen identificadas mejoras para próximos episodios y una prueba técnica de subida privada. |
| **1 · Crecimiento y monetización en YouTube** | Mejorar descubrimiento, visionado, continuidad entre documentales, suscripción e ingresos. | **Siguiente fase.** Hay datos y experiencias anteriores. El ciclo completo del documental modelo debe medirse con audiencia real. |
| **2 · Distribución multiplataforma y audio** | Adaptar contenido a Facebook, Instagram y TikTok, y desarrollar distribución sonora en Spotify e iVoox. | **Pendiente de validación por destino.** Comprobar qué parte del proceso está ya implementada y cuál ha funcionado en una entrega real. |
| **3 · Expansión empresarial** | Desarrollar canales propios y diversificar ingresos con margen sostenible. | **Horizonte posterior.** Las decisiones dependen de demanda, capacidad y resultados económicos. |

**Decisión vigente:** conservar el máster EJ20-C. Joaquín acepta sus incidencias conocidas y quiere avanzar. El documental no necesita otro render para cerrar el roadmap, comprobar su paquete editorial o probar una futura subida privada.

**Hernán Cortés:** la reedición desde una conversación nueva queda como posible prueba de transferencia de la fábrica a otro documental. Se registrará como trabajo realizado cuando exista una ejecución autorizada y verificable.

## 5. Organigrama funcional y forma de trabajar

Son diez direcciones con responsabilidades concretas. Pueden compartir una ejecución, un informe y los mismos materiales. La especialización debe mejorar las decisiones sin multiplicar el número de pasos.

| Dirección | De qué responde | Qué debe dejar resuelto |
|---|---|---|
| **1. Dirección ejecutiva y estrategia** | Prioridades, alcance, presupuesto, calendario, autorizaciones y conflictos entre objetivos. | Qué se produce, con qué recursos, qué decisiones ya están autorizadas y qué queda pendiente del creador. |
| **2. Dirección de estrategia de canal, programación editorial y audiencias** | Visión global de DocuVox, estudio del catálogo, SEO de YouTube, oportunidades, competencia, colecciones, promesa, títulos, concepto de portada, distribución y conversión. | Una recomendación justificada de programación y un paquete de lanzamiento completo. Es la responsable final de coordinar ese paquete. |
| **3. Dirección de guion, narrativa y retención** | Guion según género, estudio de referentes, apertura, personajes, preguntas, giros, estructura, ritmo y cierre. | Por cada bloque, qué debe comprender el espectador, qué emoción se busca y qué debe aportar la imagen o el sonido. Estas indicaciones llegan a realización y a quienes preparan prompts. |
| **4. Dirección de investigación, rigor y derechos** | Verificación de hechos, citas, nombres, fechas y discrepancias. Procedencia, licencias, atribuciones y límites de uso. | Qué puede afirmarse, con qué fuente, qué está discutido y qué acredita cada recurso utilizado en la película o en su promoción. |
| **5. Dirección audiovisual y realización** | Casting visual, documentos, archivo, recreaciones, mapas, gráficos, animación, montaje, sincronía y capítulos. | La elección de recurso y duración más apropiada para cada escena, con especial atención a los momentos narrativos decisivos. |
| **6. Dirección de arte y Design System** | Estilo, tipografías, color, jerarquía, retratos, documentos, mapas, gráficos, paneles, etiquetas, portadas y adaptaciones por plataforma. | Una imagen profesional, legible y coherente con la marca. Revisa composiciones reales y comprueba la lectura en móvil. |
| **7. Dirección de tecnología creativa, IA y recursos** | Investigación continua de recursos gratuitos y de bajo coste, archivo, prompts de imagen y vídeo, generadores, animación, plugins, MCP y herramientas emergentes. | Una solución probada para una necesidad concreta. Compara coste, resultado, derechos, permanencia y facilidad de uso antes de incorporarla. |
| **8. Dirección vocal, musical y sonora** | Casting de voces, interpretación, pronunciación, música, ambientes, efectos, silencios y mezcla. Investiga música libre o generativa cuando proceda. | Una banda sonora con intención narrativa, una mezcla inteligible y evidencia de qué se escuchó y qué se midió. |
| **9. Dirección de ingeniería, rendimiento y optimización** | Fiabilidad, tiempos, tokens, costes, cachés, reutilización, automatización, recuperación y prevención de errores. | El proceso más sencillo que consiga el resultado requerido. Identifica dónde se repiten tareas y qué errores podrían detectarse antes. |
| **10. Dirección de calidad, analítica y aprendizaje** | Revisión previa, regresiones, comprobación del máster, verificación en destino, análisis de incidencias y lectura de resultados junto a Estrategia. | Evidencia verificable, alcance de cada prueba, incidencias pendientes y aprendizajes aplicables al siguiente documental. |

### Procedimiento estándar al aceptar un máster

Al aceptar el máster de un documental nuevo, Estrategia cierra el título, la miniatura, la descripción y el recorrido al siguiente vídeo. El equipo valida capítulos y subtítulos contra el archivo definitivo y realiza la entrega privada dentro del mismo encargo cuando esté autorizada. En una reedición se identifica el nuevo máster, se preserva el original y se planifica la transición de URLs y visibilidad. Una optimización de título o portada sobre el mismo montaje puede realizarse en la publicación existente. El estreno y los cambios de visibilidad pública corresponden a Joaquín.

### Decisiones que conserva Joaquín

- **EJ22 (9-12-2026):** revisión de restricciones aprobada (libertad creativa, destino privado/publicable, archivo de terceros, vetos y música sujetos a revisión). Decisiones y plan de integración en `docs/PENDIENTES.md` («EJ22 · Revisión de restricciones»); se integra en la reorganización híbrida sin documentos nuevos.
- Encargar un tema porque quiere hacerlo, aunque los datos favorezcan otra propuesta.
- Delegar la elección y aceptar o rechazar la recomendación estratégica.
- Determinar la línea editorial del canal y aceptar el documental modelo.
- Elegir una nueva voz alternativa cuando proceda y aprobar el gasto que exceda lo ya autorizado.
- Decidir si una incidencia justifica corregir el máster o se traslada al siguiente episodio.
- Autorizar la subida privada cuando corresponda y dar la orden de programar o publicar.

La fábrica debe recordar las decisiones ya concedidas, comunicar bloqueos reales y seguir avanzando en el trabajo autorizado que pueda realizar de forma independiente.

---

# FASE 0 · FÁBRICA, PRODUCCIÓN Y ENTREGA DEL DOCUMENTAL MODELO

## 0.1 · Auditoría y diagnóstico

Reconstruir cómo funciona la fábrica en la práctica. Contrastar instrucciones, job, recursos, tiempos, casting, montaje y archivo final. Localizar el punto concreto donde aparece una desviación.

**Evidencia histórica:** auditorías iniciales, diferencias de anclaje entre episodios y revisión de incidencias de los pilotos y de EJ20.

**Registro útil:** documental, versión, minuto, comportamiento esperado, resultado observado, causa si se conoce, quién lo detectó y en qué etapa podía prevenirse. Si solo se examinó un fragmento, dejar visible ese alcance.

**Estado:** probado en producción (EJ16, EJ20-C: causa de cada defecto clasificada). **Dónde:** `docs/INFORME_EJ16.md`, `docs/historial/`.
## 0.2 · Reconstrucción técnica y prevención

Mantener una revisión global vinculada al contenido aprobado. Invalidar la caché cuando cambie el recurso, el plano o el código relevante. Verificar el ensamblado y asociar el máster a su nombre, tamaño, huella y ejecución. Conservar el último máster válido cuando falle una entrega.

**Evidencia:** EJ08–11 demostraron controles sobre aprobación parcial, cambios de contenido con el mismo nombre, ensamblado con un plano ajeno y fallo controlado en Actions. EJ20-C comunicó controles de lectura probados sobre voz alineada.

**Pendiente con caso de prueba:** en *Calvo Sotelo*, hacia 10:25, un rótulo del mapa se sale por el borde derecho. Para acreditar la prevención, la comprobación debe abarcar texto y fondo durante la animación, detectar el original defectuoso, aceptar un caso correcto y ejecutarse antes del render en el flujo habitual.

**Estado:** implementado y probado en producción (revisión global con huella, protección del máster, verificación de entrega: EJ16–EJ20; control de lecturas R25 y divisor/ficha R24 desde EJ20-C). Prevención de rótulos fuera de encuadre: **pendiente** (caso `tests/casos/ej20c_rotulo_mapa_borde.json`).
**Dónde:** `fabrica/revision.py`, `fabrica/puertas.py`, `fabrica/prevuelo.py`, `tests/regresion.py`, `docs/PRODUCCION.md` (Puertas, Clasificación de controles).
## 0.3 · Pilotos editoriales y audiovisuales

Fijar los criterios antes de comparar. Cuando el cambio es visual, conservar intervalo y voz para que la comparación sea interpretable. Documentar la diferencia que percibe Joaquín y comprobar si la solución puede reproducirse con el motor ordinario.

**Evidencia:** Cortés y *Leyenda Negra* sirvieron para trabajar la sincronía. En Lehman, Joaquín eligió C para un pasaje y el motor reprodujo las entradas y la cronología. *El helicóptero* se cerró sin B y sin comparación.

Reutilizar estos resultados cuando sigan siendo aplicables. Un nuevo piloto debe responder a una pregunta que la evidencia previa deje abierta.

**Estado:** probado en piloto (Lehman, «El helicóptero», A/B de montaje); dos voces y escena sin música en EJ20-C, aceptado por Joaquín con aprendizajes. **Dónde:** `docs/APRENDIZAJES_PILOTOS.md`, `docs/archivo/pilotos_ej15/`.
## 0.4 · Consolidación y simplificación

Mantener una jerarquía de instrucciones, procedimientos consultables bajo demanda y regresión agrupada. Una conversación nueva debe poder recuperar el estado, el modelo aprobado, las autorizaciones y los pendientes relevantes.

**Evidencia:** EJ16–17 consolidaron instrucciones, procedimientos y roles. La prueba práctica de autonomía será que la fábrica los aplique en otro encargo sin que Joaquín tenga que recordarle cada decisión.

**Estado:** implementado (jerarquía `CLAUDE.md` > `PRODUCCION.md` > prompt; pendientes vigentes en `docs/PENDIENTES.md`). La prueba de transferencia a otro encargo sigue **pendiente**.
## 0.5 · Investigación e innovación tecnológica permanentes

Elegir recursos según la escena. Investigar, cuando sea pertinente, archivo gratuito, fotografías, documentos, mapas, gráficos, recreación IA, vídeo, animación, música, efectos, plugins y herramientas emergentes. El catálogo permanece abierto.

**Método:** identificar la carencia; comparar alternativas viables; probar una muestra pequeña cuando exista riesgo de retrabajo; registrar qué se adoptó, qué se descartó y por qué. Para generación IA, revisar las escenas difíciles antes de autorizar un lote grande.

Conservar recurso aceptado, procedencia, licencia, atribución y archivo recuperable. Las URLs temporales de Figma impidieron reconstruir episodios antiguos. La selección de Commons para *El helicóptero* mostró que una fotografía puede acreditar un lugar o un modelo sin acreditar el hecho narrado.

**Criterio de evaluación:** si una herramienta del catálogo resolvió una escena, identificar la escena y el resultado. Si un episodio se resolvió mejor con medios ya conocidos, explicar esa decisión brevemente. La innovación no exige introducir una herramienta nueva en cada película.

**Estado:** implementado (catálogo y protocolo de prueba aislada); en EJ20 no se incorporó herramienta nueva. **Dónde:** `fabrica/catalogo.py`, `docs/WEAVE_LOTES.md`, `docs/RECURSOS.md` (Permanencia), workflow `pruebas-fuentes`. Pendiente conocido: la música «Echoes» (Mixkit) aún no tiene copia en el repositorio.
## 0.6 · Rendimiento, procesos, tokens y coste

Registrar, cuando se puedan obtener, créditos por proveedor, euros adicionales, tiempo, tokens, recursos aceptados y descartados, reutilización, castings, renders e intervenciones humanas. Distinguir mediciones de estimaciones.

**Evidencia:** EJ19 aprovechó material previo. En EJ20-C se comunicaron 39 de 178 planos reutilizados y 28 unidades de voz recuperadas. La medición fiable de tokens continúa pendiente.

**Criterio de render:** aspirar a un primer render válido mediante comprobaciones útiles. Si un defecto exige un render correctivo, preservar el máster anterior y registrar motivo y autorización. Un cambio de documentación, descripción, título o portada puede resolverse sin renderizar el documental.

**Estado:** implementado parcialmente (`fabrica/metricas.py`, `cache_planos.json`, `voz_plan.json`); tokens **pendiente** de medición fiable. **Dónde:** `docs/PRODUCCION.md` (Rendimiento y tokens).
## 0.7 · Dirección de arte y Design System audiovisual

Revisar jerarquía, tipografía, contraste, color, espacio, composición, encuadre y legibilidad. Aplicarlo a documentos históricos, retratos, rótulos, mapas, gráficos, comparativas, cronologías, portadas y piezas derivadas.

Comprobaciones especialmente relevantes:

- Tiempo de lectura del texto completo una vez terminada su animación.
- Correspondencia entre la frase narrada y el tiempo durante el cual se ve el rótulo.
- Etiquetas que permanecen dentro del encuadre durante el movimiento del mapa.
- Documentos suficientemente grandes para reconocer qué se está mostrando.
- Identificación clara de retrato auténtico, imagen de contexto y recreación.
- Miniatura final revisada en móvil junto al título, con procedencia comprobada de sus elementos.
- Coherencia visual entre documental, portada y adaptaciones sin imponer idéntica composición a todos los formatos.

**Portadas (sede principal de la política creativa, decisión de Joaquín 7-12-2026):** Arte (Dirección 6, especialidad de portadas) elige el mecanismo de impacto, redacta el titular, dirige la imagen, compone y verifica la lectura en móvil; Estrategia responde del paquete. Criterio: la máxima intensidad defendible, no la versión institucional. Procedimiento y clasificación de reglas (qué bloquea, qué avisa, qué es preferencia artística) en `docs/MINIATURAS.md`, bloque «Dirección creativa».

**Estado:** implementado y probado en producción (Design System, tarjetas, miniaturas con `miniatura_check.py`); encuadre de rótulos en mapas **pendiente** (ver 0.2). **Dónde:** `docs/DESIGN_SYSTEM.md`, `fabrica/cards.py`, `docs/MINIATURAS.md`.
## 0.8 · Guion por género, dirección narrativa y sonido

Elegir un tratamiento adecuado al episodio y a cada pasaje: acontecimiento, mecanismo, tesis, investigación, thriller histórico u otro enfoque justificado. Estudiar referentes cuando ayuden a resolver una decisión concreta. La duración responde al contenido y al ritmo.

En historia y política, aplicar la carta editorial vigente de DocuVox. La perspectiva del canal orienta las preguntas, los aspectos investigados y la interpretación. Mantener citas literales, fuentes identificadas y tratamiento explícito de versiones discutidas. Las imágenes de contexto o recreación deben ser reconocibles como tales.

### Voces

ElevenLabs sigue siendo el proveedor principal. Pepe García es la referencia de narración aprobada. Cuando el género lo justifique, una segunda voz puede conducir bloques completos con planteamiento y conclusión. Las lecturas de documentos deben poder identificarse también al escuchar.

Para el siguiente episodio que requiera coprotagonismo vocal, Joaquín elegirá la alternativa tras comparar el mismo pasaje junto a Pepe en una mezcla representativa. La voz femenina usada en EJ20-C le resultó más tenue y con menos fuerza. La percepción de equilibrio entre voces se evalúa escuchando la transición a volumen normal, además de medir la mezcla.

Piper quedó descartado por su resultado percibido. MiniMax permanece como candidato para evaluación futura. Una migración de proveedor constituye una decisión aparte.

### Música, ambientes y efectos

La música se decide con el plan narrativo. Cada intervención debe cumplir una función: identidad de colección, apertura, transición, tensión, contemplación, cierre o silencio.

Albéniz y Granados se pueden reutilizar en la colección histórica española cuando la pieza y su ficha encajen. En *Octubre de 1934* se ensayó el uso de Albéniz en apertura y cierre y de Granados en los capítulos. Es un precedente creativo disponible para el director sonoro.

Revisar la inteligibilidad de la voz, el carácter de la música, el impacto de los efectos y la duración percibida de las pausas. En EJ20-C, Joaquín apenas reconoció los disparos y consideró insuficiente la pausa posterior por el peso dramático de la escena. Para ocasiones similares, valorar el fragmento completo en contexto antes del render cuando exista esa capacidad. Registrar si se escuchó una mezcla, se examinó una forma de onda o solo se midieron niveles.

**Estado:** probado en producción y aceptado por Joaquín (EJ20-C). Nueva voz alterna: **pendiente** de su elección (decisión 3 de `docs/PENDIENTES.md`). **Dónde:** `docs/CARTA_EDITORIAL.md`, `docs/PROMPT_DOCUVOX_FUSIONADO.md`, `docs/PRODUCCION.md` (Audio, Voces), `fabrica/escucha.py`.
## 0.9 · Modelo operativo y elección estratégica del documental

La fábrica admite dos vías igualmente válidas.

**A. Joaquín encarga un tema.** La dirección estratégica estudia cómo darle la mejor oportunidad: enfoque, oportunidad temporal, público, título, promesa, recursos, relación con el catálogo y riesgos. Joaquín puede mantener su elección aunque los datos apunten a otra.

**B. Joaquín delega la elección.** Estrategia recomienda el documental que más conviene al canal, presenta una alternativa razonada y explica el coste de oportunidad. Debe considerar tanto el atractivo individual como la capacidad de arrastrar vídeos anteriores y generar continuidad.

### Procedimiento de investigación con vidIQ y Studio

1. Usar **YouTube Studio y vidIQ Premium en el Chrome externo de Joaquín**, con la sesión correcta de DocuVox. Este requisito responde a un incidente conocido: el conector y el navegador interno han accedido a otra cuenta. Confirmar canal y acceso antes de consumir créditos o sacar conclusiones.
2. Aplicar la receta vigente de `ESTRATEGIA_CANAL.md`. Si reaparece el fallo observado en Studio, entrar en estadísticas desde el panel y trabajar con la pestaña activa. Si no se consigue acceso, declarar la fecha del último dato disponible.
3. Consultar rendimiento de largos a edades comparables, fuentes de tráfico, alcance, CTR, duración y porcentaje vistos, suscriptores por mil vistas y recurrencia cuando haya datos. Estudiar Shorts por separado.
4. Contrastar intención de búsqueda, idioma, competencia reciente, saturación, demanda, comentarios y oportunidad de descubrimiento en Inicio y Sugeridos. Una palabra clave ambigua puede mezclar públicos distintos, como ocurrió con «Calvo Sotelo».
5. Valorar encaje de marca, público nuevo, fidelización, colecciones, continuidad con vídeos publicados, disponibilidad real de archivo, derechos, viabilidad narrativa, presupuesto y fecha de estreno.
6. Presentar recomendación, alternativas, título y concepto de miniatura provisionales, promesa, apertura y recorrido al siguiente vídeo. Identificar qué viene de Studio, qué es una estimación de vidIQ y qué constituye una hipótesis editorial.
7. **Hipótesis de portada:** Estrategia aporta audiencia, intención de búsqueda, contexto de Inicio/Sugeridos y promesa preliminar; Arte propone la oportunidad visual del tema (ángulo y reacción buscada, `docs/MINIATURAS.md`, «Dirección creativa»). Es una hipótesis que puede evolucionar durante la producción.

**Evidencia y límite:** EJ18-A y EJ20-A aplicaron buena parte del procedimiento. El paso de Garbo a Calvo Sotelo se produjo después de que Joaquín pidiera reconsiderar la estrategia del catálogo. La fábrica debe demostrar en el próximo encargo que incorpora por iniciativa propia esa perspectiva.

**Estado:** probado en producción (EJ18-A, EJ20-A); la iniciativa estratégica propia de la fábrica, **pendiente** de demostrar en el próximo encargo. **Dónde:** `docs/ESTRATEGIA_CANAL.md`, `docs/historial/PROPUESTA_EJ20A*.md`, organigrama en `docs/PRODUCCION.md`.
## 0.10 · Validación e integración en producción

Identificar la versión efectiva del motor y distinguir entre documentación, prueba local, rama candidata, integración en `main`, ejecución real y máster aprobado.

Conservar una referencia recuperable. Ejecutar las comprobaciones pertinentes al cambio. Verificar que la protección funciona en la ruta habitual antes de marcarla como demostrada. Reutilizar la prueba histórica mientras conserve su validez.

**Evidencia:** cierre EJ17, integración de EJ18-D y controles posteriores de EJ20. Consultar el repositorio para determinar qué cambios están realmente integrados en cada fecha.

**Estado:** probado en producción (cierre EJ17, EJ18-D, EJ20-C). **Dónde:** `docs/INFORME_EJ17.md`, `docs/historial/CIERRE_EJ18D.md`, workflow `regresion`.
## 0.11 · Documental modelo y entrega para YouTube

**Cada documental se entrega con su máster, subtítulos y paquete de publicación para YouTube aprobado: título, miniatura final y descripción con capítulos, fuentes, créditos y siguiente vídeo cuando proceda.**

**Responsable del paquete completo:** Dirección de estrategia de canal. Arte crea la miniatura. Guion contrasta la promesa con la película. Investigación verifica hechos, procedencia y derechos. Audiovisual valida capítulos. Ingeniería identifica la pareja MP4/SRT. Calidad comprueba el conjunto. Joaquín decide el estreno.

### Entrega editorial

- Cerrar título y descripción con la película terminada delante.
- Revisar portada y título juntos a tamaño móvil.
- Miniatura final con identidad de versión, vista conjunta en móvil (simulación o captura real), idea en una frase, respaldo de la promesa, procedencia y variante B si hay hipótesis distinta. Arte entrega la elegida; Calidad comprueba el archivo exacto junto al título definitivo y, si hay subida autorizada, su aplicación en Studio (`docs/MINIATURAS.md`, apartado E).
- Comprobar que los capítulos y subtítulos corresponden al MP4 exacto. Una reedición puede desplazar escenas y tiempos.
- Revisar atribuciones, fuentes, créditos y enlaces. El siguiente vídeo recomendado debe estar accesible al público cuando se utilice ese enlace.
- Guardar juntos la referencia del máster, el SRT, la portada y los textos finales.
- Identificar pasajes candidatos a Shorts, con su intervalo, interés propio y relación con el largo. Conservar los materiales útiles para reencuadre o edición sonora.
- Registrar qué elementos están preparados y cuáles se han comprobado ya en el destino.

### Último tramo técnico de 0.11: subida privada automatizada

**Estado pendiente de validación.** En una futura ejecución autorizada:

1. Confirmar la cuenta y el canal de destino.
2. Subir el máster en privado y vincular el identificador de YouTube con la huella del archivo entregado.
3. Comprobar en Studio el procesamiento del vídeo, la visibilidad privada, el título, la portada, los subtítulos, la descripción y los capítulos.
4. Probar que una interrupción puede resolverse localizando el borrador o reanudando la transferencia sin crear un segundo vídeo.
5. Registrar enlace, resultado y pasos manuales que hayan sido necesarios.

La subida privada es una capacidad técnica. La programación y publicación requieren la orden de Joaquín. La prueba puede hacerse con el máster aceptado.

### Dictamen sobre el documental modelo

Joaquín aprueba *Calvo Sotelo* EJ20-C como referencia editorial. El rótulo fuera de encuadre, los disparos y la pausa, y la elección de una nueva segunda voz quedan registrados como aprendizajes. Continúa la mejora de la capacidad de detectar defectos antes del render.

### Rutas de trabajo futuras

- **Producción nueva:** tema, investigación, guion, recursos, voces, montaje, revisión, entrega y medición. Permite evaluar autonomía de principio a fin.
- **Reedición:** proteger el original, inventariar material recuperable, fijar qué se conserva y comparar el resultado. EJ19 siguió esta vía. La propuesta de Cortés permanece pendiente hasta que se ejecute.

**Estado:** **aceptado por Joaquín** (7-12-2026): EJ20-C es el documental modelo (máster run 47728864065, sha256 `7b242abe…`, rama protegida `out-calvosotelo-ej20c-aprobado`). Paquete de YouTube de EJ20-C (EJ20-D, 7-12-2026): **aplicado y comprobado en Studio**, aprobado por Joaquín y **publicado** el 7-12-2026 11:56 (mismo vídeo de la subida privada) (antes solo existían piezas sueltas de EJ20-B: título de trabajo y miniaturas; no estaba preparado). Subida privada: **probada en producción por Studio** (una transferencia, huella verificada); recuperación por registro demostrada como localización manual; recuperación automática y reanudación de transferencia: **pendientes**. **Dónde:** `docs/historial/EJ20D_CALVOSOTELO_SUBIDA_PRIVADA.md`, `docs/historial/EJ20C_CALVOSOTELO_RENDER.md`, `docs/LECCIONES_PUBLICACION.md`, `fabrica/publish.py`.

---

# FASE 1 · CRECIMIENTO Y MONETIZACIÓN EN YOUTUBE

**Estado verificado (7-12-2026):** publicación del largo en YouTube, Shorts de YouTube, listas, subtítulos y comentario fijado **probados en producción** (Cortés, Leyenda Negra, República ganadora; `docs/historial/HISTORIAL_ENTRADA_*.md`). Medición a 48 h y 7 días: implementada (`fabrica/metricas.py`) y **pendiente** en los episodios recientes. Monetización: no obtenida (`docs/ESTRATEGIA_CANAL.md`). Procedimientos: `docs/ESTRATEGIA_CANAL.md`, `docs/SHORTS.md`, `fabrica/shorts.py`, `docs/LECCIONES_PUBLICACION.md`.

**Objetivo:** que cada documental ayude a descubrir DocuVox, sostenga el visionado, conduzca a otro vídeo y convierta parte de la audiencia en suscriptores recurrentes.

## 1.1 · Diagnóstico y línea de base

Actualizar Studio antes del lanzamiento. Comparar documentales de género y antigüedad pertinentes. Registrar periodo, fuentes de tráfico, impresiones, CTR por fuente, retención inicial, duración y porcentaje medio vistos, suscriptores por mil vistas y espectadores recurrentes cuando haya datos.

**Entrega:** línea de base breve con comparables y limitaciones. Los datos históricos del canal sirven para formular hipótesis; la decisión actual debe usar la consulta más reciente disponible.

## 1.2 · Estrategia de catálogo y programación

Aplicar 0.9 para decidir qué publicar, en qué orden, a quién va dirigido y hacia qué título accesible conviene conducir al espectador. Comprobar qué documentales están realmente públicos en ese momento.

**Entrega:** propuesta de programación con motivo, público, relación con la colección y continuación prevista.

## 1.3 · Lanzamiento, Shorts y pódcast dentro de YouTube

Tras la autorización, publicar o programar el largo. Verificar fecha, enlace, versión, visibilidad, lista y recorrido al siguiente documental.

Seleccionar, crear, subir y programar los Shorts que mejor conduzcan al largo. Cada pieza necesita:

- Una apertura que se entienda por sí sola.
- Un hecho, una pregunta o una escena que merezca el tiempo del espectador.
- Encuadre vertical y subtítulos legibles.
- Una relación concreta con el documental completo.
- Una vía de continuación realmente disponible para esa cuenta y pieza.

Registrar qué Shorts acompañan a cada largo. La publicación automatizada se dará por validada cuando se compruebe el resultado en destino y se sepa recuperar un intento interrumpido.

Si conviene presentar una colección de episodios completos como pódcast dentro de YouTube, la decisión de programación pertenece a esta subfase. Cuando haga falta una adaptación sonora propia, se coordina con 2.4.

## 1.4 · Descubrimiento y alcance

Analizar Inicio, Sugeridos y Búsqueda por separado. Utilizar Studio para rendimiento observado y vidIQ para contexto de mercado. Si los datos justifican ensayar otro título o portada, formular la hipótesis, guardar la versión y registrar cuándo se produjo el cambio.

**Entrega:** decisión fundada de mantener, cambiar o seguir observando la presentación, con el dato que la motiva y las limitaciones de atribución. Las pruebas de portada se formulan como hipótesis y se leen según su alcance (`docs/MINIATURAS.md`, apartado F); «Octubre de 1934» es una prueba iniciada, sin ganadora demostrada.

## 1.5 · Retención y calidad narrativa

Examinar apertura, primeras caídas relevantes, picos y capítulos. Ver o escuchar el pasaje antes de interpretar una variación. Comparar con referencias razonables y tener en cuenta el tamaño de la muestra.

**Entrega:** dos o tres aprendizajes útiles para el siguiente episodio. Una caída que coincide con una escena permite formular una hipótesis; registra qué evidencia adicional apoyaría esa explicación.

## 1.6 · Conversión, fidelización y segundo visionado

Seguir suscriptores ganados por mil vistas, espectadores recurrentes, clics al siguiente documental y paso de Shorts al largo cuando sea observable. Estudiar qué tema trae público nuevo y cuál hace que el público continúe.

**Entrega:** un recorrido de catálogo evaluado. Cuando la plataforma no permita atribuir una conversión, anotar «atribución desconocida». Al evaluar portadas, no atribuir suscripciones a una variante si Studio solo las da por episodio; trasladar observaciones concretas, no reglas universales (`docs/MINIATURAS.md`, apartado F).

## 1.7 · Monetización y economía del episodio

Consultar el estado real de monetización. Relacionar ingresos disponibles con créditos, euros adicionales, tiempo de producción, reutilización y coste incremental. Indicar cuáles son estimaciones.

**Entrega:** una ficha económica comparable que permita decidir dónde aportó valor invertir en voz, archivo, música, diseño o generación.

## 1.8 · Aprendizaje y siguiente encargo

- **48 horas:** primera lectura de alcance, fuentes y respuesta inicial.
- **7 días:** revisar retención, conversión y continuidad entre vídeos.
- **28 días:** comparar a igual edad con los títulos pertinentes y actualizar la cartera.

**Entrega:** recomendación de qué conservar, qué probar y qué documental debería seguir, explicando qué público podría llegar, por qué podría quedarse y qué otro contenido tendría sentido ofrecerle.

---

# FASE 2 · DISTRIBUCIÓN MULTIPLATAFORMA Y AUDIO

**Estado verificado (7-12-2026):** TikTok (Shorts con etiqueta IA), iVoox y Spotify for Creators **probados en producción** como entregas puntuales (Leyenda Negra, Cortés). Facebook e Instagram: **pendientes** (sin entrega real). La automatización por destino (2.6: recuperación ante interrupción sin duplicar) está **pendiente** en todos. Procedimientos: `docs/LECCIONES_PUBLICACION.md`, `fabrica/publish.py`, `docs/SHORTS.md`.

**Objetivo principal en redes:** atraer audiencia adecuada hacia DocuVox y favorecer el visionado en YouTube. **Objetivo adicional en plataformas de audio:** desarrollar escucha recurrente e ingresos propios. Evaluar ambos resultados con las métricas y vías de atribución realmente disponibles.

## 2.1 · Facebook

Seleccionar un fragmento comprensible fuera del documental, adaptar el texto de presentación y ofrecer una vía accesible al largo. Elegir el formato según el tipo de escena y el comportamiento observado.

**Medición:** reproducciones, compartidos, interacción pertinente y tráfico a YouTube cuando sea atribuible.

## 2.2 · Instagram

Diseñar Reels con una apertura visual fuerte, encuadre vertical y textos legibles. Utilizar perfil o Stories como continuación cuando exista una vía apropiada. Preservar la identidad DocuVox en composición y tono.

**Medición:** alcance, guardados, visitas y clics disponibles. Revisar qué piezas atraen a personas con interés real en el documental.

## 2.3 · TikTok

Abrir con una pregunta, contradicción o detalle concreto. Resolver una parte de la historia dentro del clip. Adaptar ritmo, encuadre, texto y cierre. Dar un motivo comprensible para buscar o continuar con el documental.

**Medición:** retención del clip, interés por continuar y tráfico observable. Un volumen alto de vistas por sí solo no acredita conversión al largo.

## 2.4 · Edición sonora

Escuchar el episodio sin imagen. Resolver referencias como «aquí vemos», explicar la información indispensable de mapas y documentos e identificar al hablante cuando sea necesario. Comprobar que voces, música, efectos y silencios funcionan en una escucha continua.

Revisar derechos de las grabaciones y música para los destinos previstos. Preparar máster de audio, portada, descripción, créditos y referencias de episodio. Reutilizar la mezcla audiovisual cuando la prueba de escucha acredite que funciona.

**Entrega:** episodio comprensible por escucha, con los ajustes y la aprobación registrados.

## 2.5 · Spotify for Creators e iVoox

Verificar cuenta, identidad del programa, catálogo, configuración y forma de distribución. Comprobar si el episodio llega ya por un feed antes de efectuar una subida directa. Confirmar recepción, orden, título, portada, descripción y reproducción en cada destino.

La edición sonora puede alimentar también YouTube cuando encaje en su programación. Evaluar monetización externa según elegibilidad real de cada cuenta.

**Medición:** escuchas, consumo, seguidores e ingresos propios disponibles. Un oyente recurrente o rentable tiene valor aunque no se traslade a YouTube.

## 2.6 · Automatización y evaluación por destino

Validar de forma individual para cada plataforma:

1. Cuenta, permisos y derechos adecuados.
2. Adaptación editorial y técnica de la pieza.
3. Mecanismo disponible de subida o programación.
4. Verificación del resultado y del enlace final.
5. Recuperación ante error sin duplicar la publicación.
6. Pasos que requieren intervención humana.
7. Coste, tiempo, rendimiento y atribución disponible.

Una publicación correcta acredita esa entrega. Una automatización se declara fiable cuando también se conoce su comportamiento ante interrupciones y reintentos. Mantener las plataformas que justifiquen su carga operativa.

---

# FASE 3 · EXPANSIÓN EMPRESARIAL Y DIVERSIFICACIÓN

**Estado:** acordado como horizonte; nada implementado.

## 3.1 · Canales propios

Evaluar una web, archivo de colecciones y relación directa con la audiencia cuando exista demanda recurrente y capacidad de mantenerlos. Definir qué servicio concreto aportan al espectador.

## 3.2 · Patrocinios

Estudiar acuerdos compatibles con la marca y la independencia editorial. Calcular obligaciones, coste comercial y rendimiento real por acuerdo.

## 3.3 · Productos y licencias

Probar ofertas concretas vinculadas al catálogo. Comprobar derechos disponibles, demanda, coste y margen antes de ampliar.

## 3.4 · Escala y cartera de negocio

Decidir qué líneas sostener, ampliar o cerrar según margen, repetibilidad y tiempo que requieren. Preservar la capacidad de producir los documentales que dan valor a DocuVox.

---

## 6. Siguiente paso y reglas para no repetir trabajo

- **Siguiente paso:** medición a 48 h de *Calvo Sotelo* (publicado el 7-12-2026 a las 11:56, https://youtu.be/EyPx38vy68o), Fase 1.8.
- **No repetir:** el máster EJ20-C no se vuelve a renderizar; las pruebas ya acreditadas (regresión R01–R25, pilotos de 0.3) se
  reutilizan mientras sigan vigentes; no se generan voces ni imágenes para cerrar documentación.
- **Discrepancias registradas al integrar este roadmap (7-12-2026):**
  1. *Publicación.* `CLAUDE.md` concedía autorización permanente para publicar; las decisiones de EJ20 y de este roadmap reservan a
     Joaquín la subida privada, la programación y la publicación. Rige la decisión reciente; `CLAUDE.md` remite aquí.
  2. *Fase 2.* El encargo la describe como «pendiente de validación por destino»; el repositorio acredita entregas reales en TikTok,
     iVoox y Spotify (y Shorts de YouTube). Se registran como probadas en producción por entrega; la automatización fiable (2.6)
     sigue pendiente, y Facebook e Instagram no tienen entrega real.
  3. *Hernán Cortés.* Ya está publicado (4-12-2026, `docs/historial/HISTORIAL_ENTRADA_cortes.md`); la reedición desde una
     conversación nueva sigue como prueba de transferencia pendiente, no realizada.
