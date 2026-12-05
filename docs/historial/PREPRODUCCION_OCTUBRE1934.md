# EJ18-A.6–A.11 · Preproducción integral de «Octubre de 1934»

Estado: preproducción entregada. Sin gasto, sin generación de pago, sin render, sin publicación. Material reutilizable en `jobs/octubre1934/` (`plan.md`, `muestra_diseno.py`, `muestra/`).
Leyenda: **[dato]** medido en esta ejecución · **[estim]** estimación · **[verificar]** pendiente de comprobar en fuente primaria antes de guion final.

## 1. Mercado (VidIQ Premium vía Chrome externo)
- **[dato]** «revolución de asturias 1934»: búsqueda específica <750/mes, competencia baja (25), puntuación 30/100. «guerra civil española»: 109.827/mes; «mineros asturianos»: 3.474/mes.
- **[dato]** Los vídeos mejor posicionados sobre el tema son sobre todo en inglés (Guerra Civil en general). No apareció un documental en español específico de octubre de 1934 con vistas relevantes. Hueco de contenido real, pero demanda de búsqueda pequeña.
- **[dato]** Canal (Studio, 7 nov–4 dic): el tráfico de vídeos largos es 61,1 % explorar + 30,6 % sugeridos; búsqueda 2,3 %. Conclusión: este vídeo vivirá de la promesa y de la miniatura, no del SEO; el SEO solo sostiene la cola larga («causas de la Guerra Civil», «Asturias 1934»).
- **[dato]** Antecedente: «El pucherazo del 36» 45.352 visualizaciones, retención al 0:30 del 80-86 %; audiencia 99,1 % nueva → una serie con identidad («El camino a 1936») da motivo para suscribirse.
- **No obtenido:** vistas/antigüedad/miniaturas en español de la competencia de TV y de canales pequeños (no se encontraron suficientes para una tabla fiable); preguntas recurrentes de la audiencia solo conocidas por un comentario del propio canal (pide contexto: quema de conventos, etc.). **[estim]** La demanda real del tema crece alrededor de aniversarios (octubre) y de debates de memoria.

## 2. Documentales de referencia
Índice (métodos no verificados, no se atribuye nada a ellos): producciones de TVE y de memoria histórica sobre la Segunda República y la Guerra Civil; documentales de divulgación en inglés sobre la Guerra Civil. **[verificar]** Antes del guion final: ver 2-3 en abierto y anotar ritmo, uso de archivo y tratamiento de víctimas. Por ahora no se declara ninguna referencia analizada a fondo.

## 3. Fuentes principales
- Primarias: Diario de Sesiones de las Cortes (oct 1934–1935); prensa de la época (Hemeroteca Digital BNE); decreto/bando y partes oficiales de Gobernación; proclamación de Companys del 6-X-1934; Gaceta. **[verificar]** transcribir y citar solo lo localizado.
- Archivo gráfico: Wikimedia Commons («1934 in Asturias» y categorías de Oviedo/Barcelona 1934), Biblioteca Regional de Madrid (fotos Keystone; **licencia sin verificar**, no usar hasta comprobarla), carteles y fondos con dominio público. Catálogo registrado como candidata (`archivo_commons_asturias_1934`, `archivo_brm_keystone_1934`).
- Secundarias a contrastar (de oficio, no consultadas en esta sesión): obras de Santos Juliá, Paul Preston, Stanley Payne, Julio Aróstegui, Adrian Shubert, Gabriel Jackson, Ricardo de la Cierva y Pío Moa como polo revisionista citable solo con atribución. **[verificar]** edición y página antes de citar.
- Cita descartada: la supuesta frase de Prieto «me declaro culpable» **no se ha podido verificar** → no se usa.

## 4. Enfoque diferenciador
Contar octubre del 34 como **quiebra de la lealtad al sistema por ambos lados** (izquierda que se alza contra un Gobierno legal; Estado que responde con el Ejército colonial), en vez de «preludio de 1936» o «guerra de buenos y malos». Ritmo de dos tiempos paralelos (Barcelona/Oviedo) y panel «hecho / valoración». Línea editorial sobria, centro-derecha en lo controvertido, con el mejor argumento del otro lado.

## 5. Título
Principal: **Octubre de 1934: la revolución que rompió la República antes de la guerra**. Alternativas: «1934: el ensayo general de la Guerra Civil»; «Asturias 1934: lo que pasó antes del pucherazo». Se valida con vidIQ (`score_title`) y A/B en publicación (fuera de esta ejecución).

## 6. Miniatura (concepto, sin generar)
Formato del canal (texto grande + caja amarilla + foto a la derecha), a color; foto real de dominio público de 1934 (Oviedo/mineros) a la derecha; texto «OCTUBRE 1934» + «La revolución olvidada»; etiqueta DOCUMENTAL. Cumple `docs/MINIATURAS.md`; se pasa `miniatura_check.py` en EJ18-B.

## 7. Promesa narrativa
«Quince días de octubre, con documentos y responsables, para entender cómo la República dejó de discutir y empezó a combatir.»

## 8. Estructura
Siete capítulos (apertura + 6): ver `jobs/octubre1934/plan.md`.

## 9. Duración
**≈24 min [estim]**, fijada por el contenido: los 7 capítulos cubren causas, dos frentes, represión y consecuencias; menos obligaría a suprimir el contexto que el propio canal pide. Se acorta en guion si el material de archivo no alcanza (mejor 20 minutos densos que 25 con relleno).

## 10–11. Guion de muestra y traducción audiovisual
En `jobs/octubre1934/plan.md`. **Corrección detectada:** «a mil kilómetros» → «a setecientos kilómetros» (Barcelona-Oviedo).

## 12. Tecnología y recursos
- Archivo real primero (Commons/PD); mapas, líneas de tiempo, fichas, citas, contadores con los 18 componentes de la fábrica (sin coste).
- Imágenes IA (Weave Flux Fast) solo para reconstrucciones sin caras reconocibles (calles, interiores, objetos), con rótulo de reconstrucción.
- Sin clips de vídeo IA de pago.
- Reutilización: piel y componentes del propio job; tarjetas versionadas en el repo.

## 13. Alternativas investigadas
- **vidIQ `generate_video`/`generate_music`/`image_generate` (conector):** descartadas; cuenta equivocada y 0 créditos, y vídeo IA de pago prohibido sin permiso.
- **ElevenLabs biblioteca de voces (consulta gratuita):** candidatas registradas `voz_pepe_garcia` y `voz_guerrero_deep_warm` (es-peninsular, graves). Alternativas latinoamericanas (Brian, José, Charly) descartadas para este tema por acento. **No se ha generado audio ni se ha escuchado ninguna** → estado «candidata», sin prueba.
- **Mixkit Music:** el catálogo local (822 pistas, licencia leída) permite buscar tono sobrio; no se ha escuchado ninguna.
- Catálogo actualizado solo con entradas «candidata» (sin evidencia de eficacia, no se marca nada como probado).

## 14. Rigor visual y prompts
- Etapa: vestuario obrero y de la Guardia Civil de 1934 (gorra de plato/tricornio según cuerpo), mono de minero y casco de carburo, uniformes del Ejército de 1934 (Legión, Regulares con chilaba y tarbuch), fusil Mauser/Remington, dinamita, camiones blindados improvisados, Oviedo y Barcelona de época. Armas, vehículos y arquitectura se validan con 5 escenas difíciles antes de tandas.
- Categorías en pantalla y en la ficha de cada plano: **archivo auténtico** / **reconstrucción IA (rotulada)** / **ilustración** / **contexto (mapa, panel)**.
- Fuentes decisivas a localizar antes de generar nada: foto de Companys en el balcón; fotos de la Cámara Santa de Oviedo tras la explosión; Universidad de Oviedo incendiada; Franco y López Ochoa en Asturias.

## 15. Muestra del Design System
Hechas con los componentes reales (`ficha`, `quote`, `timeline`, `counter`, `list`, `map`) en `jobs/octubre1934/muestra/` (`hoja_tv.png`, `hoja_movil.png`).
- Revisado a tamaño móvil: ficha, cita, contador y panel legibles; línea de tiempo corregida a `scale 1.3`, `x0 330 / x1 1590` para que no se corten los rótulos extremos.
- **Pendiente:** el mapa no se ha revisado a tamaño final (probable ajuste de `bbox` y rótulos), y no se han hecho transiciones ni identidad de capítulo.
- **Aviso de rigor:** el contador «1.137» y la cita de Companys de la muestra son **marcadores de diseño no verificados** y no deben pasar al episodio hasta cotejar fuente.

## 16. Voz, música y sonido
- Narrador: varón, grave y sobrio, acento peninsular, ritmo lento, respiración marcada con N/R/P; evolución emocional contenida: seco en hechos, más lento en víctimas.
- Música (Mixkit primero; Scott Buckley si hace falta tono cinematográfico con crédito): una capa por sección, baja bajo la voz, silencio en cifras de víctimas.
- Técnico automatizable: LUFS/pico/silencios (`metricas.py audio`), integridad MP3. **Requiere escucha humana de Joaquín:** naturalidad, pronunciación («Companys», «Batet», «López Ochoa»), emoción de la pista. No se ha escuchado nada; no se afirma calidad.

## 17. Plan de producción optimizado
1. Verificar fuentes y cifras (razonamiento avanzado) → 2. guion y `plan.md` (avanzado) → 3. localizar archivo PD y fichas de licencia (código + revisión) → 4. 5 escenas difíciles IA → 5. tanda IA por lote → 6. voces con `voz_plan.json` → 7. casting, `revision.py`/`coherencia.py`/`licencias.py` → 8. un render → 9. revisión cruzada → 10. publicación. Se agrupa lectura de fuentes en un solo pase y se evita releer hojas; pre-vuelo bloquea fallos antes del render.

## 18. Tiempo, costes, créditos
| Concepto | Estimación | Tipo |
|---|---|---|
| Duración | ≈24 min | — |
| Imágenes IA | 40-60 (≈0,4 créditos c/u → ≈16-24 créditos) | créditos ya contratados |
| Vídeo IA | 0 | — |
| Voz ElevenLabs | ≈25-30 k caracteres base; ≈45-50 k con repeticiones | créditos ya contratados |
| Música/SFX | 0 (Mixkit/Commons) | gratis |
| Archivo y diseño | 0 | gratis |
| Gasto extra (€) | **0 €** | — |
| Tiempo de producción | varias sesiones largas; render único | **[estim]** |
| Tokens | no estimables con fiabilidad | — |

## 19. Riesgos
1. Archivo fotográfico real escaso y con licencia dudosa (Keystone): mitigación, mapas/paneles y reconstrucciones rotuladas.
2. Cifras de víctimas disputadas: siempre con origen y rango.
3. Acusación de sesgo: panel hecho/valoración, mejor argumento del otro lado.
4. Contenido violento/religioso: sobriedad y atribución.
5. Búsqueda baja: depende de miniatura y del tirón de la serie.
6. Pronunciación y entonación de nombres catalanes/asturianos.
7. Contraste de la piel `guerra_moderna` (corregido solo en esta muestra).
8. Un solo render permitido.

## 20. Estado de capacidades (sin declarar validado lo no demostrado)
| Capacidad | Estado |
|---|---|
| Acceso a VidIQ y Studio por Chrome externo | Demostrado (datos reales obtenidos) |
| Muestra de componentes `cards.py` con piel adaptada | Demostrada (imágenes generadas); mapa y transiciones pendientes |
| Catálogo de recursos / métricas | Demostrado (registro funcional); sin prueba de eficacia de las candidatas |
| Voces ElevenLabs candidatas | **No validada**: sin audio generado ni escucha |
| Música Mixkit adecuada | **No validada**: sin escucha |
| Archivo PD suficiente | **No validado** |
| Caché de planos, subfases 0.5–0.8 en producción real | **Pendientes** hasta EJ18-B |
| Licencia de fotos Keystone | **Sin verificar** |

## Dictamen
La preproducción es viable y tiene diferenciación editorial y coste extra 0 €, pero **no está lista para generar**: faltan verificación de fuentes primarias y cifras, localización/licencias del archivo, escucha humana de voz y música, y revisión final del mapa. Recomendación: pasar a EJ18-B.

## Autorización agrupada solicitada para EJ18-B
1. Verificar fuentes y escribir guion completo (sin gasto).
2. Localizar y descargar a repositorio el archivo PD con ficha de licencia.
3. Validar 5 escenas IA difíciles y, si pasan, lanzar la tanda (≈16-24 créditos Weave ya contratados).
4. Generar la voz con ElevenLabs (≈25-50 k caracteres, créditos ya contratados) y entregarte una muestra para escucha.
5. Un render completo con la revisión de la fábrica. **Sin publicar** hasta que lo ordenes.
No autorizo vídeo IA de pago ni ningún gasto en €.
