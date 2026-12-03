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
`python3 fabrica/revision.py jobs/<id> out/edl.json`. Si sale con código 1, **no se renderiza**.

| | Límite | Por qué |
|---|---|---|
| Texto sobre fondo | ≤ 30 % | Más que eso parece barato |
| Tarjetas de cita | ≤ 10 % | Condimento, no plato |
| Archivo real | ≥ 12 % | Sin metraje real no hay autoridad documental |
| Material en movimiento | ≥ 25 % | Todo quieto cansa |
| Grafismo de datos | ≥ 5 % | Las cifras habladas se pierden |
| Rótulos de marca | ≤ 1 cada 7 min | Uno por minuto es publicidad de uno mismo |

### Puerta 5 · Marca y legibilidad
- Cartel de marca al principio y al final. Nada más.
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

## Credenciales y SEO (norma fija del usuario, 2-12-2026)
- Todas las credenciales/sesiones están en el Chrome externo. Nunca pidas secretos: entra por Chrome.
- Todo lo publicable va optimizado para máxima viralidad, retención y conversión en seguidores (ver CLAUDE.md).

### Regla añadida 2-12-2026: cero repeticiones consecutivas
Puerta de revisión previa al render: `fabrica/revision.py` debe fallar (código 1) si dos planos contiguos usan el mismo archivo/clip/imagen, incluidas las continuaciones de un plano dividido. Excepción solo si el creador la pide. Lista de otras observaciones del creador: pendiente (las dará el 3-12-2026); anótalas aquí.

**Puerta automática anti-repetición (implementada 2-12-2026).** `fabrica/revision.py` (`repeticiones()`) falla si el mismo clip, imagen IA, foto, tarjeta o animación reaparece en los 3 planos siguientes. `fabrica/engine.py` la ejecuta tras construir el guion visual: escribe `out/repeticiones.txt` y, fuera del casting, ABORTA el render. Solo se salta con `"permitir_repeticion": true` en el job, y solo si lo pide el creador. `partir_largos: "misma"` ya no es válida salvo que el otro movimiento de cámara cuente como plano distinto: usa otro material.

### Línea editorial (2-12-2026)
Puerta de guion y de revisión cruzada (rol «guion y retención»): comprobar que el tono sigue la línea del creador (conservador/centro-derecha, perceptible, sin fanatismo) y que NO hay datos sin fuente ni atribuciones inventadas. Un dato dudoso bloquea, tenga el sesgo que tenga. Ver `CLAUDE.md`.

### Puertas de orden (código, 2-12-2026)
`fabrica/puertas.py` + hooks en `engine.py` y `revision.py`: recursos completos -> casting -> `revision.py` OK -> UN render. Ver `CLAUDE.md`. Estado en cualquier momento: `python3 fabrica/puertas.py estado jobs/<id>`.

### Checklist de publicación y revisión total (2-12-2026)
Ver `CLAUDE.md`: checklist de publicación (YouTube, YouTube Podcast, Shorts con «Vídeo relacionado» y comentario fijado, TikTok, iVoox, Spotify desde Spotify for Creators) y revisión total previa al render en `revision.py`.

### Puerta 9 · Shorts (3-12-2026)
Tras el render y la revisión de sincronía: `python3 fabrica/shorts.py jobs/<id> --dir out` desde `jobs/<id>/shorts.json` (5 Shorts recortados del documental ya renderizado; 0 renders, 0 voces nuevas). Reglas en `docs/SHORTS.md`. Cada Short sale en `_yt` (YouTube) y `_tt` (TikTok, sin «YouTube»), AMBOS con logo DocuVox arriba. Para TikTok se genera además `_tt_720.mp4` (≤3,8 MB) que se sube con `file_upload`. Criterio: mini-historia autónoma, gancho en el primer fotograma, subtítulos en zona segura, cierre con pregunta y CTA. Revisa `out/shorts/fichas.md` y mira cada Short antes de publicar.

### Lecciones de publicación de leyenda_negra (3-12-2026): `docs/LECCIONES_PUBLICACION.md`
Léelo antes de publicar: recetas probadas (TikTok, iVoox, Spotify, YouTube) y errores a no repetir.
