# EJ18-D · Evaluación integral y consolidación creativa · informe

6-12-2026 · Roadmap Maestro v3.1 · subfase 0.11 · rama candidata `ej18d-candidata` (main sin tocar).
Coste: **0 €**, 0 créditos Weave, 0 caracteres de ElevenLabs. Sin publicación. Sin render del documental completo.

## Resumen ejecutivo

El diagnóstico principal es incómodo y útil: buena parte de lo que Joaquín echó en falta **ya estaba escrito en el manual,
pero el motor no lo hacía o el plan del episodio no lo usaba**. `PRODUCCION.md` decía «la música baja bajo la voz y respira
en los silencios», pero el motor ponía la música a un nivel fijo de −37 dB (17 dB por debajo de la voz: inaudible) y no
había ninguna pausa diseñada; además el motor *comprimía* las pausas naturales de la locución (`pause_stretch` 0,45). Las
unidades de interludio, título, efecto y rótulo existían y «Octubre de 1934» no usó ninguna. De ahí el efecto metralleta,
la música invisible y la ausencia de sonido.

EJ18-D convierte esas intenciones en capacidades del motor con controles medibles, añade la carta editorial, evoluciona el
grafismo y lo demuestra rehaciendo el prólogo de «Octubre de 1934» con el mismo texto y la misma locución.

## 1. Carta editorial definitiva

`docs/CARTA_EDITORIAL.md` (enlazada desde `CLAUDE.md` y `PRODUCCION.md`). Contiene la identidad (generalista, democrática,
liberal-conservadora, con independencia también frente a la derecha), lo que se defiende y lo que se examina con lupa, y
sobre todo **cómo se nota en un documental**: cinco decisiones obligatorias del plan narrativo (pregunta del episodio,
ángulo, tesis provisional, mejor argumento contrario, conclusión sostenida), voz del narrador (valora, pero la valoración
se reconoce como tal) y una tabla de siete categorías de afirmación (hecho, testimonio, interpretación, valoración, dato
discutido, hipótesis, contrafactual) con la fórmula verbal de cada una. La revisión cruzada añade «editorial» a los bloqueos
duros.

## 2. Cambios incorporados a la fábrica (rama candidata)

| Área | Cambio | Archivo |
|---|---|---|
| Ritmo | Unidad `M` sin pista = respiro sin voz; pausas por unidad; partir una voz en dos con `clip` (sin voz nueva) | `engine.py` |
| Música | Ducking por envolvente (baja bajo voz, sube en pausas), entrada elegida de cada pista (`offset`), nivelación de pistas con mucho rango (clásica) | `engine.py` |
| Sonido | Ambiente por unidad (`amb`), efectos locales con ficha al lado (`<archivo>.json`) que entran en licencias | `engine.py` |
| Medición | `out/mezcla.json` (música presente, nivel bajo la voz y en pausas, respiros) y su línea en la revisión cruzada | `engine.py`, `revision_cruzada.py` |
| Escucha técnica | Curva de energía, LUFS, LRA, tempo, tramos de calma y subida, muestra de 30 s para el creador | `fabrica/escucha.py` (nuevo) |
| Grafismo | `capitulo` (apertura sobre imagen), `ficha_ctx` (personaje sobre contexto), mapa con `pulse` y `links`, tarjetas que aceptan imagen IA | `cards.py` |
| Rendimiento | Ensayo local del montaje antes de Actions | `fabrica/ensayo.py` (nuevo) |
| Investigación | Script de red que corre en Actions (Commons, Freesound, Piper) por el workflow `pruebas-fuentes` (ahora acepta otro script y entrega audio) | `pruebas/ej18d_red.py`, `pruebas.yml` |
| Documentación | Carta editorial; Puerta 6 reescrita; plan de tiempo audiovisual; arquitectura vocal; continuidad; Design System | `docs/*`, `CLAUDE.md` |

Todo es retrocompatible: un job sin `duck`, `amb`, `offset` o las tarjetas nuevas se monta igual que antes. Regresión:
22/23 pasan, 0 bloqueantes; el aviso R17 (URLs temporales en jobs antiguos) ya existía en main.

## 3. Mejoras narrativas y de ritmo

**Plan de tiempo audiovisual** (en `PRODUCCION.md`): la pausa se decide en el guion por su intención (pregunta, revelación,
cita, cambio de época, descanso tras explicación compleja, arranque en frío, presentación de documento) y `build.py` la
traduce a unidades. Sin intervalos fijos.

**Pasaje de referencia, ya resuelto en la muestra:**
- «…¿quién rompió primero la baraja?» → la voz se corta ahí (misma grabación, partida con `clip`), la pregunta se queda en
  pantalla y pasan 3,6 s de imagen del valle minero con río y música que sube, antes de «Esta es la historia de quince días
  de octubre».
- Después, 5,4 s de apertura gráfica «Un año antes · Noviembre de 1933 · Las primeras elecciones generales con voto
  femenino» sobre la recreación de la votación, con cambio de pista (entra Granados) antes de «Para entender octubre hay
  que volver…».
- Arranque en frío de 4,2 s («Barcelona · 6 de octubre de 1934») con ambiente de multitud antes de la primera palabra, y
  2,2 s de silencio de voz tras la cita de Companys.
- Pausas naturales de la locución sin comprimir (`pause_stretch` 1,0 en lugar de 0,45).

Resultado: el mismo texto pasa de 99 s a unos 119 s (+20 %), con 3 respiros sin voz (13,2 s) y pausas mayores tras
pregunta y cita. El sistema no impone esa proporción: la deciden el contenido y la emoción.

## 4. Arquitectura vocal propuesta y demostrada

- **Narrador** con autoridad: Pepe García se mantiene.
- **Lectores** para documentos, proclamas, cartas y discursos cuando aporten contraste. Reglas escritas: rótulo
  «Lectura dramatizada»; nunca se procesa una voz sintética para que parezca grabación de época; no se inventan
  testimonios ni declaraciones de expertos; grabación auténtica solo con ficha.
- **Coste cero verificado:** Piper (código abierto) funciona en Actions con seis voces en español. Licencias de modelo
  leídas: `davefx` CC0, `sharvard` CC BY 3.0 (con crédito), `carlfm` dominio público, `mls_*` CC BY 4.0, `ald` (México)
  Unlicense. Alternativa sin euros: otras voces de la cuenta ElevenLabs ya contratada (gastan caracteres del plan; no usadas).
- **Demostrado:** muestra de narrador + lectura de la frase de Companys con Piper `davefx`, y comparativa de las tres voces
  (en este orden: davefx, sharvard, carlfm). **No he podido valorar su naturalidad**: es la primera escucha que pido. Mi
  expectativa, por la calidad media de estos modelos, es que sirvan para lecturas breves y no para sostener escenas largas.
- Pronunciaciones: no hubo incidencias nuevas; la regla de «Pesóe» sigue en `LECCIONES_PUBLICACION.md`.

## 5. Investigación musical y recursos identificados

**Por qué gustó Albéniz en «El pucherazo del 36»:** tensión rítmica, identidad española, adecuación a la época y personalidad.
Equivalentes con derechos limpios (composición y grabación comprobadas **por separado**):

| Pista | Composición | Grabación | Medición (`escucha.py`) | Uso propuesto |
|---|---|---|---|---|
| Albéniz, *Asturias (Leyenda)* | DP (†1909) | Musopen, DP | −24,8 LUFS, tempo 108, pulso continuo 0–100 s, remanso lírico 102–116 s | **Tema de la colección «España 1931-1936»** (ya sonó en el Pucherazo): prólogos, tensión |
| Granados, *Intermezzo de Goyescas* | DP (†1916) | U.S. Marine Band; transcripción de su director J. R. Bourgeois: obra federal, DP | LRA 21,9 (muy dinámica), calma 15–32 s, crescendos 33 s y 93 s | Aperturas de capítulo, emoción, cierre |
| Albéniz, *Rondeña* (Iberia) | DP | CC0 | −19,5 LUFS, muy contrastada | Tensión y transiciones |
| Albéniz, *Rumores de la Caleta* · Granados, *Arabesca* | DP | DP | descargadas, sin analizar a fondo | Reserva |

Las tres primeras están en `assets/musica/` con su ficha. **Descartado por ahora:** Manuel de Falla (†1946): su obra entra en
dominio público en España el 1-1-2027 (ley de 80 años para autores muertos antes de 1987); hasta entonces, no.
Joaquín Turina (†1949) tampoco (2030). Biblioteca de Commons con NC/ND/SA: excluida (modo seguro).

**Metodología:** el agente no oye; mide. `escucha.py` da la curva de energía, sonoridad, rango, pulso y brillo, marca los
tramos de calma (bajo voz) y de subida (revelaciones) y recorta una muestra de 30 s para la escucha humana, que decide.
Ejemplo real: la primera pasada de la muestra metió Goyescas desde el segundo 0; la medición posterior mostró que su
pasaje tranquilo dejaba la música a −40 dB bajo la voz (otra vez inaudible). Se corrigió entrando en su subida (30 s) y
nivelando la pista.

## 6. Diseño sonoro

- Fuentes de coste cero verificadas: **Freesound CC0/CC BY** por API (la clave ya estaba en los secretos del repo) y
  Wikimedia Commons (poco material de efectos útil y con muchas SA). Mixkit SFX está permitido pero no es accesible desde
  este entorno.
- Seleccionados (todos CC0, en `assets/sfx/ej18d/` con ficha): multitud exterior (grabación española), murmullo de hombres
  (grabación vintage de óptico), disparo lejano, explosión lejana, río de montaña, imprenta antigua.
- Reglas: sonido solo si aporta lugar, información o tensión; nada genérico ni anacrónico (descartados tráfico moderno,
  maquinaria de mina actual, multitudes de estadio); un ambiente recreado se anota como recreación en su ficha.
- Mezcla coordinada: la voz manda (−20 dB RMS), música −29,5 bajo voz y −21 en pausas, ambientes −30/−36, efectos
  −30/−33; normalización final −16 LUFS / −1,5 dBTP.

## 7. Evolución del Design System

- `capitulo`: apertura de capítulo o de lugar/fecha sobre imagen, con acercamiento lento, antetítulo, fecha en grande con
  apertura de tracking, regla dibujada y subtítulo con el dato que la voz no da.
- `ficha_ctx`: el personaje sobre una imagen de **contexto** (Congreso, Consejo de Ministros) con degradado, barra de color
  del bando y etiqueta visible «Recreación · …». Sustituye a la ficha oscura; la imagen nunca se presenta como su retrato.
- Rótulo inferior sobre el plano cuando la imagen enseña lo nombrado (en la muestra: «Palau de la Generalitat · recreación»).
  Lo probé primero con el nombre de Companys y lo cambié: la imagen muestra el palacio y la multitud, no a él.
- Mapa con anillos de simultaneidad y distancia que se traza («Dos insurrecciones · 700 km»).
- Documento real de 1934 (portada de *Ahora*, 17-10-1934) presentado cuando la voz dice «con documentos».
- Orden de preferencia para personajes documentado (retrato con licencia → contexto → rótulo sobre reconstrucción → ficha
  tipográfica, nunca tres seguidas). Límite: no descargo fotografías de personas públicas de la web; los retratos tienen
  que entrar por el flujo de archivo con ficha.

## 8. Investigación tecnológica realizada

Hecha con pruebas reales, no con un listado: 4 rondas en GitHub Actions (la única salida a Internet general del entorno;
desde la sesión solo hay acceso a GitHub y a los registros de paquetes).

| Necesidad | Probado | Resultado |
|---|---|---|
| Música española con derechos limpios | API de Commons | 5 pistas DP/CC0 descargadas y fichadas |
| Efectos y ambientes | API de Freesound, Commons | 6 efectos CC0 elegidos de unos 200 candidatos |
| Voces adicionales gratis | Piper en Actions | funciona; 6 voces con licencia comercial verificada |
| Archivo en vídeo de 1934 | Commons (varias búsquedas) | **nada utilizable**; confirma el hallazgo de EJ18-B |
| Archivo fotográfico de octubre de 1934 | Commons | nueva pieza: «Auto blindat», Barcelona, 14-10-1934, dominio público, del archivo del Centre Excursionista de Catalunya (descargada; baja resolución) |
| Medir la mezcla sin oír | librosa + ebur128 | `escucha.py` y `mezcla.json` |

Siguientes candidatas, sin probar todavía: Biblioteca Virtual de Prensa Histórica y Hemeroteca Digital de la BNE (prensa
de 1934 con fotografía; hay que leer la licencia por título), Memòria Digital de Catalunya (origen de la foto del
blindado), y animación 2,5D de fotografía fija con `parallax.py` (ya existe en la fábrica y no se usó). Generación de vídeo
de coste cero: no encontré ninguna opción con calidad y licencia comercial suficientes que no sea de pago.

## 9. Herramientas y recursos seleccionados

Adoptados: ducking y nivelación en el motor; `escucha.py`; `ensayo.py`; Freesound CC0 para efectos; Albéniz/Granados de
Commons para la colección; Piper como lector candidato (pendiente de tu escucha). En reserva: Rondeña, Rumores, Arabesca,
campanas de la Almudena (CC0), foto del blindado. Descartados: Falla y Turina (derechos en España), multitudes modernas
reconocibles, maquinaria actual, efectos de Commons con SA.

## 10. Rendimiento y autonomía

**Causas de mayor impacto en EJ18-B:**
1. *Seis castings:* cada ejecución en Actions descubría un defecto distinto. Solución: `ensayo.py` corre en local, en
   segundos y sin red, las mismas comprobaciones deterministas; en EJ18-D bastó un casting.
2. *Interrupciones y supervisión:* el trabajo solo avanza durante un turno; si el turno se cierra mientras Actions trabaja,
   nadie recoge el resultado. Receta (en `PRODUCCION.md`): mantener el turno vivo con esperas en primer plano, avanzar en
   local mientras Actions trabaja, `ESTADO.md` en cada hito y aviso programado solo si la espera supera la sesión. En
   EJ18-D todo el trabajo, incluidas 8 ejecuciones de Actions, se hizo en un solo turno sin que tuvieras que escribir «sigue».
3. *90 créditos de Weave:* justificados; la validación previa evitó gastar en las imágenes descartadas. No se repite gasto.
4. *Pronunciación:* resuelta con regla escrita; 2 tomas extra en EJ18-B (≈ 600 caracteres).
5. *Acceso a archivo:* el entorno no llega a Commons directamente; la vía es Actions. Commons limita las peticiones
   (error 429): el script ya espera y reintenta.

Consumo de tokens: no lo puedo medir desde dentro de la sesión.

## 11. Resultados de las pruebas

**Muestra del prólogo** (motor habitual, `jobs/octubre1934_d10`, rama `out-octubre1934_d10`): 119,2 s, 19 planos,
revisión global OK (0 tarjetas insuficientes, 3 avisos provisionales), licencias `PUBLICAR: SÍ`, entrega válida con SHA,
−15,9 LUFS integrados, LRA 4,0. `mezcla.json`: música presente el 98 % del tiempo, 8,9 dB por debajo de la voz, 3 respiros
(13,2 s). Rótulos: 1 mostrado con evidencia, 0 retirados. Revisé las 2 hojas de casting y las 2 de sincronía. La primera
pasada dejó tres defectos que corregí antes de la definitiva: «Ocho de la tarde» sobre una imagen de luz de día,
cronologías con poco tiempo legible y Goyescas demasiado baja en su pasaje tranquilo.

**Comparación medida con el mismo método** (ventanas de 0,4 s):

| | Original (máster EJ18-B) | Muestra nueva |
|---|---|---|
| Duración del mismo texto | 99,2 s | ≈ 119 s |
| Respiros sin voz | 0 | 3 (13,2 s) |
| Música bajo la voz | ≈ −17 dB (nivel fijo) | −8,9 dB; en los respiros sube casi al nivel de la voz |
| Nivel de los huecos (mismo método en ambos) | −17,7 dB respecto a la mediana | −14,3 dB |
| Efectos y ambientes | 0 | 4 ambientes y 3 efectos |
| Fichas sobre fondo oscuro | 4 (3 seguidas) | 1 |
| Documentos reales de 1934 | 0 | 1 |

## 12. Costes, tiempos y recursos consumidos

0 €; 0 créditos Weave; 0 caracteres ElevenLabs. GitHub Actions: 4 ejecuciones de investigación (+1 cancelada por un
error mío de configuración), 1 casting y 3 pasadas de render de la muestra (1 cancelada al detectar la música de Goyescas
demasiado baja). Las pasadas extra son de la **muestra**, no del documental, y van anotadas con `permitir_rerender`.
Duración de la ejecución: algo menos de una hora.

## 13. Capacidades: definida → implementada → probada → validada

| Capacidad | Definida | Implementada | Probada | Validada (tu escucha) |
|---|---|---|---|---|
| Carta editorial | sí | sí (docs + revisión cruzada) | — | pendiente en el próximo guion |
| Respiros y pausas | sí | sí | sí (muestra) | pendiente |
| Ducking, entrada de pista y nivelación | sí | sí | sí (medido) | pendiente |
| Ambientes y efectos con ficha | sí | sí | sí | pendiente |
| Escucha técnica | sí | sí | sí | — |
| `capitulo`, `ficha_ctx`, mapa de simultaneidad | sí | sí | sí (hojas) | pendiente |
| Voces de lectura Piper | sí | fuera del motor salvo como voz `R` | sí (muestra sonora) | pendiente |
| Ensayo local | sí | sí | sí | — |
| Receta de continuidad | sí | sí (docs + `ESTADO.md`) | sí (este turno) | — |

## 14. Limitaciones pendientes

- Lo artístico (voz, mezcla, música, efectos) sigue exigiendo tu escucha: yo mido, no oigo.
- Metraje real de 1934 en vídeo: sigue sin aparecer con licencia segura.
- Retratos de personajes: tienen que entrar por archivo con ficha; yo no los descargo de la web.
- Las mediciones de legibilidad de tarjetas animadas son provisionales (avisan, no bloquean).
- Dos planos de la muestra duran más de 9,5 s (balcón, 10,2 s; plano final, cola de 3 s incluida).

## 15. Versión candidata y recuperación

- Todo está en la rama `ej18d-candidata`. `main` no se ha tocado.
- Adoptar: fusionar `ej18d-candidata` en `main` (un PR o `git merge`).
- Recuperar la versión anterior: seguir en `main` (último commit de EJ18-B, `376b476`) o, tras fusionar, `git revert` del
  merge. Los jobs antiguos funcionan igual porque los cambios son opcionales por job.

## Estado de las subfases

| Subfase | Estado |
|---|---|
| 0.5 Innovación tecnológica | **Implementada y probada** (método de investigación por Actions, recursos nuevos); falta archivo en vídeo |
| 0.6 Rendimiento y optimización | **Implementada y probada** (ensayo local, receta de continuidad) |
| 0.7 Dirección de arte y Design System | **Implementada y probada**; validación visual tuya pendiente |
| 0.8 Guion, narrativa, retención y conversión | **Definida e implementada** (carta, plan de tiempo); se valida con el próximo episodio |
| 0.9 Modelo operativo | **Implementado** (un flujo, documentos actualizados, sin agentes ni workflows nuevos) |
| 0.11 Validación integral | **Probada**; validación final pendiente de tu escucha de las tres muestras |

## Dictamen ejecutivo

DocuVox está **preparada para cerrar la Fase 0 con una condición**: tu escucha de la muestra del prólogo y de las dos
muestras de voz. Las causas de las deficiencias de «Octubre de 1934» están identificadas, corregidas en el motor y
medidas con evidencia, sin gasto. Si la escucha confirma que la muestra respira, que la música se oye sin tapar la voz y
que el sonido suma, propongo fusionar la rama candidata y producir el siguiente episodio completo con estas capacidades
desde el guion. Si algo no convence, se ajusta en los parámetros (niveles, duraciones, pistas) sin tocar la arquitectura.
