# Lista master de recursos DocuVox

Fuentes gratuitas, orden de uso y condición de cada una. El control automático está en `fabrica/licencias.py`.

## Modo seguro (activado por defecto)
La fábrica solo acepta fuentes con licencia comercial explícita del autor o de la institución. En modo seguro:
- **Vetadas**: Pexels, Coverr, Jamendo, BBC SFX, Pixabay Music, Openverse/ccMixter, música y sonido de Internet Archive, Biblioteca de YouTube con licencia estándar, y cualquier licencia NC o ND. **CompartirIgual (CC BY-SA) sí se permite en imagen y vídeo** con su crédito en la descripción (decisión del creador, 19-11-2026; flag `"permitir_sa"`, por defecto `true`); nunca en música ni en la miniatura.
- **Vídeo de Internet Archive** solo con dominio público explícito en la ficha.
- **Cualquier aviso bloquea.** Un recurso manual con aviso (NASA por URL, por ejemplo) solo pasa si añades `"revisado": true` después de comprobar su ficha.
- Incompetech bloquea si el cierre del guion no incluye la línea de `locucion_cierre.txt`.
- Para desactivarlo en un episodio concreto: `"seguro": false` en job.json (no recomendado).

Riesgo que queda: YouTube puede lanzar una reclamación automática de Content ID equivocada incluso sobre material libre. No es un aviso de copyright (strike): se disputa con la ficha del recurso en `out/licencias.json`.

## Reglas fijas
1. **Ficha de cada recurso**: URL de la ficha, autor, licencia, fecha de descarga y crédito exacto. La fábrica la escribe en `out/licencias.json`.
2. **Si un recurso necesita crédito y no lo tiene, el episodio no se publica.** Mira `out/licencias_estado.txt`: debe decir `PUBLICAR: SÍ`.
3. **Un único máster para YouTube e iVoox**: música, efectos y audio de archivo deben valer para los dos destinos. La imagen basta con que valga para YouTube, salvo la **miniatura**, que también va a iVoox en versión cuadrada.
4. **Orden de producción**: música elegida y con licencia verificada → material real → mapa y archivo → stock de apoyo → diseño sonoro y mezcla → subida en privado y revisión de las comprobaciones de Studio.
5. Antes de publicar, pega `out/creditos_publicos.txt` en la descripción de YouTube **y** de iVoox.

## 1. Lugar, persona o hecho real (siempre primero)
| # | Fuente | Condición | En job.json |
|---|---|---|---|
| 1 | Wikimedia Commons | Ficha original: autor, procedencia y licencia | `{"commons": "File:..."}` o `{"photo": "...", "src": "commons"}` |
| 2 | Archivo local o institución de origen | Rige su licencia. Openverse solo para localizar | `{"url": "...", "fuente": "<fuente>", "title": "...", "license": "...", "credit": "..."}` |

## 2. Archivo español
| # | Fuente | Condición | En job.json |
|---|---|---|---|
| 1 | Biblioteca Digital Hispánica (BNE) | CC BY 4.0. Crédito obligatorio: «Imágenes procedentes de los fondos de la Biblioteca Nacional de España» | `{"bne": "URL de la imagen", "title": "...", "page": "ficha"}` |
| 2 | Hemeroteca Digital (BNE) | Mismo crédito. Que el periódico sea antiguo no libera todo su contenido: revisa la ficha y los derechos de terceros | igual |
| 3 | CNIG | Crédito del producto | `{"url": "...", "fuente": "cnig", "title": "..."}` |

## 3. Cine antiguo, propaganda y archivo industrial
| # | Fuente | Condición | En job.json |
|---|---|---|---|
| 1 | National Screening Room (Library of Congress) | Derechos de cada película, incluida la banda sonora, y alcance territorial | `{"url": "...", "fuente": "loc"}` |
| 2 | Prelinger Archives (Internet Archive) | Lo mismo (la fábrica avisa) | `{"video": "...", "old": true}` |
| 3 | US National Archives | Lo mismo | `{"url": "...", "fuente": "nara"}` |

## 4. Arte, grabados, objetos y foto de época
| # | Fuente | Condición | En job.json |
|---|---|---|---|
| 1 | Europeana | Manda la etiqueta de cada objeto (sin NC) | `"src": "europeana"` |
| 2 | The Met Open Access | Solo CC0 o dominio público | `"src": "met"` |
| 3 | Smithsonian Open Access | Solo medios CC0 (la búsqueda filtra) | `"src": "smithsonian"` (clave opcional `SMITHSONIAN_API_KEY`; sin ella, DEMO_KEY) |
| 4 | Rijksmuseum | Solo dominio público y descargable (la búsqueda filtra; títulos a menudo en neerlandés) | `"src": "rijksmuseum"` |
| 5 | Library of Congress Free to Use | Solo «No known restrictions» (la búsqueda filtra) | `"src": "loc"` |
| — | Cleveland Museum of Art | CC0 | `"src": "cleveland"` |

En `{"photo": "...", "src": "europeana,met,smithsonian,rijksmuseum,loc,commons"}` el orden de `src` es el orden de búsqueda.

Fuentes automáticas confirmadas con una prueba real en GitHub (19-11-2026): NASA (foto y vídeo), Library of Congress, Smithsonian, Rijksmuseum y Mixkit Music. Para repetir la prueba o regenerar el catálogo de Mixkit: cambia `pruebas/fuentes.py` y mira la rama `out-pruebas`.

## 5. Mapas y satélite
| # | Fuente | Condición | En job.json |
|---|---|---|---|
| 1 | Natural Earth | Dominio público. Base de los mapas propios | tarjetas `map` / `mapfly` (ya integrado) |
| 2 | Landsat (EarthExplorer, USGS) | Dominio público. Compara fechas solo si el cambio se ve en el vídeo | `{"url": "...", "fuente": "landsat"}` |
| 3 | Copernicus Browser | Reconocimiento del producto | `{"url": "...", "fuente": "copernicus", "title": "Sentinel-2, 2024"}` |
| 4 | Sanborn Maps | Ciudades históricas de EE. UU. | `{"url": "...", "fuente": "loc"}` |

## 6. Espacio, clima y naturaleza
| # | Fuente | Condición | En job.json |
|---|---|---|---|
| 1 | NASA Scientific Visualization Studio | Mayoritariamente dominio público; revisa el material de terceros | `{"url": "...", "fuente": "nasa"}` |
| 2 | NASA Image Library | Lo mismo (la búsqueda descarta lo marcado como de terceros) | `"src": "nasa"` en `photo` o `video` |
| 3 | ESO / ESA-Hubble | Crédito visible según la ficha | `{"url": "...", "fuente": "eso" \| "esahubble", "title": "..."}` |
| 4 | NOAA / USGS Multimedia | Océanos y geología | `{"url": "...", "fuente": "noaa" \| "landsat"}` |

## 7. Planos de apoyo y foto actual (solo relleno)
| # | Fuente | Condición | En job.json |
|---|---|---|---|
| 1 | Pixabay | Sin crédito. Cuidado con marcas y personas identificables | automático |
| 2 | Mixkit Video | Solo Free License | `{"url": "...", "fuente": "mixkit_video"}` |
| 3 | Dareful | CC BY 4.0, con crédito | `{"url": "...", "fuente": "dareful", "title": "..."}` |
| — | Unsplash | Foto fija | `{"url": "...", "fuente": "unsplash"}` |
| ✕ | Pexels y Coverr | **Prohibidos** (documento maestro). Vetados en modo seguro | — |

Orden automático de búsqueda de vídeo: `pixabay,pixabay_must,commons,archive` (cámbialo con `"src"`; añade `nasa` para espacio).

## 8. Música (se elige antes del montaje)
| # | Fuente | Condición | En job.json (`music` / `beds`) |
|---|---|---|---|
| 1 | **Mixkit Music (Free License)** | Por defecto. Sin crédito. No registrarla en Content ID, ni usarla en pistas solo musicales ni en TV/radio. **Búsqueda automática** en `fabrica/mixkit_catalogo.json` (822 pistas, licencia leída de la página de Mixkit) | `{"search": "dramatic suspense"}` (primero Mixkit) o `{"mixkit": "URL del mp3", "title": "..."}` |
| 2 | **Scott Buckley (CC BY 4.0)** | Tono cinematográfico. Crédito en las dos descripciones desde la primera subida | `{"buckley": "URL del mp3", "title": "..."}` |
| 3 | Incompetech (CC BY) | Crédito escrito + línea locutada al cierre de iVoox (`out/locucion_cierre.txt`) | `{"incompetech": "Título exacto"}` |
| 4 | Biblioteca de audio de YouTube, solo pistas CC | Copia el texto del icono CC (va en `credit`) | `{"url": "...", "fuente": "youtube_cc", "credit": "texto completo del icono CC"}` |
| ✕ | Biblioteca de YouTube, licencia estándar | Solo para piezas exclusivas de YouTube: **bloquea** el máster | `"fuente": "youtube_std"` |
| ✕ | Pixabay Music | Último recurso (la fábrica avisa) | `"fuente": "pixabay_music"` |
| — | Commons / Freesound | Dominio público, CC0 o CC BY sin NC/ND/SA. Orden por defecto de `search`: `mixkit,commons,freesound` | `{"search": "...", "src": "mixkit,commons,freesound"}` |

Las pistas sin ficha (`"tema": "https://..."` sin `fuente` ni `license`) bloquean la publicación; las de ElevenLabs no se revisan.

## 9. Ambientes, maquinaria e impactos
| # | Fuente | Condición |
|---|---|---|
| 1 | Sonniss GDC Bundle | Editar e integrar sí; no venderlos ni redistribuirlos sueltos; no usarlos para entrenar IA. Guarda la licencia junto a cada lote (sube los sonidos a `assets/sfx/sonniss/`) |
| 2 | Freesound | Solo CC0 o CC BY (ya integrado en `sfx`) |
| 3 | Mixkit SFX | Free License |
| 4 | 99Sounds | Términos de cada paquete |
| 5 | ZapSplat Basic | Solo si aceptas el crédito «Sound effects obtained from https://www.zapsplat.com» |

## Plantilla de créditos (la genera `creditos_publicos.txt`)
```
Música: [Título] by Scott Buckley – released under CC-BY 4.0. www.scottbuckley.com.au
Música: [Título] Kevin MacLeod (incompetech.com) – Licensed under Creative Commons: By Attribution 4.0
Imágenes procedentes de los fondos de la Biblioteca Nacional de España
Vídeo: [Título] — Dareful (CC BY 4.0)
[Título] — ESO   ·   [Título] — ESA/Hubble
Sound effects obtained from https://www.zapsplat.com
```
Los créditos públicos no mencionan voces sintéticas ni ElevenLabs.

## Sin verificar (reglas prudentes ya aplicadas)
- Si la licencia vigente de Sonniss es la v2.0 de agosto de 2026.
- Si Incompetech exige locutar el crédito en pódcast.

## 10. Ilustración IA (material propio)
No va a los créditos públicos (`PROPIOS` en `fabrica/licencias.py`) y nunca se menciona en la descripción.
El estilo y el tamaño de todas las ilustraciones salen de `fabrica/estilo.py`, sea cual sea el generador:
si se añade una plataforma nueva, hereda el mismo sufijo de prompt y el mismo 1344×768.

| Generador | Uso comercial | Condición | Cómo entra |
|---|---|---|---|
| Cloudflare Workers AI (FLUX.1 schnell) | Sí | Modelo Apache 2.0, sin exigencias sobre metadatos. 10.000 neuronas/día gratis (≈100 imágenes), se renueva a las 00:00 UTC | `fabrica/genfree.py` (API) |
| Figma Weave (Nano Banana) | Sí | 3 créditos por imagen | MCP de Figma |
| Canva (Magic Media) | Sí | Sus AI Product Terms prohíben quitar las etiquetas de procedencia C2PA: el original se guarda intacto en `jobs/<id>/ai_src/` y el episodio declara IA en el destino que lo pida | pasada de navegador + `fabrica/ingesta.py` |
| Leonardo.ai (plan gratuito) | **No** | Plan gratuito de uso no comercial, y publica las generaciones | pasada de navegador + `fabrica/ingesta.py` |
| Ideogram (plan gratuito) | **No** | Plan gratuito de uso no comercial | pasada de navegador + `fabrica/ingesta.py` |

**Pasada de navegador.** Las webs sin API no se pueden automatizar en GitHub Actions: haría falta guardar las cookies
de sesión como secreto, hay detección de bots y la interfaz cambia sin avisar. El reparto es este:

1. `fabrica/genfree.py` genera por API todo lo que puede y deja lo que falta en `jobs/<id>/pendientes_ai.txt`.
2. Esas claves se generan a mano en la web, con el prompt de `aprompts_manual.json` (o el que da `estilo.prompt()`),
   y se descargan a una carpeta con el nombre de la clave: `u90_1.png`.
3. `python3 fabrica/ingesta.py jobs/<id> <carpeta> --fuente leonardo` las normaliza, guarda el original en `ai_src/`,
   las registra en `recursos.json` y apunta el generador en `ai_fuentes.json`.

**Al monetizar.** `out/licencias_estado.txt` lista qué planos salieron de un generador no comercial y da el comando
exacto para rehacerlos con uno que sí lo sea. No hay que repetir el episodio: solo esos planos y volver a renderizar.

**Identidad en el máster.** El MP4 final se escribe con `-map_metadata -1`: no arrastra cuenta, software, autor,
GPS ni fechas de cámara de ningún archivo de origen. Solo lleva el título y `DocuVox`.

## 11. Vídeo IA (material propio)
Misma arquitectura que la ilustración: `fabrica/genvideo.py` encadena proveedores por orden,
lo que no sale queda en `pendientes_video.txt`, y lo generado a mano en una web vuelve por
`fabrica/ingesta.py`. Tampoco va a los créditos públicos.

**Regla de oro: imagen a vídeo, nunca texto a vídeo.** Todo clip arranca del fotograma
`ai_free/<clave>.jpg`, que es una ilustración nuestra ya aprobada, y al modelo solo se le pide
el movimiento. Así el estilo no depende del proveedor y se pueden mezclar plataformas sin que
se note el corte. Los planos que llevan vídeo se marcan en `jobs/<id>/video_planos.json`:

```json
{"u12_0": "slow push in on the flag", "u40_1": "fog drifting slowly left to right"}
```

Todo clip sale a 1920×1080, 25 fps y 6,5 s como mucho (`estilo.normaliza_video`).

**Cuándo usar vídeo IA y cuándo archivo.** Si el plano enseña algo que ocurrió de verdad, va
archivo real: es gratis, ilimitado, históricamente cierto y no gasta cuota. El vídeo IA es para
lo que no tiene archivo posible (un contrafactual, una escena imposible) o para un plano
concreto que el archivo no da. Nunca como relleno.

Todos los de abajo están dados de alta en `CATALOGO` de `genvideo.py`, también los que no
tienen API: esos entran con `via='navegador'` y salen en la hoja `video_pasada/prompts.md`
ordenados por cuota, con el aviso de a cuál saltar cuando la anterior se agota.

### Con API (la fábrica los llama sola)
| Proveedor | Capa gratuita | Comercial | Secreto |
|---|---|---|---|
| **Hugging Face ZeroGPU · Wan 2.2** | 5 min de GPU/día en cuenta gratuita (2 sin autenticar, 40 en PRO); hay además un tope por nº de ejecuciones. Recarga 24 h después del primer uso | Sí (Apache 2.0) | `HF_TOKEN` |
| **Hugging Face ZeroGPU · LTX 2.3** | Comparte los mismos 5 min diarios de la cuenta | Sí, por debajo de 10 M$/año | `HF_TOKEN` |
| **WaveSpeedAI** | 1 $ inicial para cuentas elegibles, de un solo uso | Sí | `WAVESPEED_API_KEY` |
| **Replicate** | Pruebas gratuitas de modelos concretos, luego prepago | Sí | `REPLICATE_API_TOKEN` |
| **Cloudflare AI** | **Ninguna.** Sus modelos de vídeo son de terceros y se facturan aparte de las neuronas gratis: 402 sin saldo (comprobado el 01-12-2026) | Sí | `CLOUDFLARE_*` |

### De navegador (pasada manual, en este orden)
| # | Plataforma | Cuota | Recarga | Comercial |
|---|---|---|---|---|
| 1 | **Google Flow** (Veo 3.1 Lite) | 50 créditos/día en España, no acumulables: hasta 5 clips de 4, 6 u 8 s a 720p | diaria | Revisar; la marca visible se puede quitar, SynthID no |
| 2 | **Adobe Firefly** | Generaciones diarias limitadas de clips de 5 s, sin cifra publicada | diaria | Sí en sus modelos propios |
| 3 | **Leonardo.ai** | 150 tokens/día | diaria | No; las creaciones son públicas |
| 4 | **Dreamina** (Seedance 2.0) | 216 créditos de saldo comprobados en España (01-12-2026); la recarga diaria real está por medir | diaria | No |
| 5 | **Kling AI** | Créditos diarios | 24 h | No |
| 6 | **PixVerse** | 30 créditos/día, hasta 540p | 00:00 UTC | No, y marca de agua |
| 7 | **LoreMotion** | Gratuito sin límite publicado y sin marca de agua, financiado con anuncios | — | Por confirmar |
| 8 | **Magic Hour** | 3 solicitudes/día sin registro, compartidas por red; 3 s a 480p | diaria | No; la cuota va por IP, poco fiable |
| 9 | **Grok Imagine** | xAI no publica cuota gratuita de vídeo para España | — | No |
| 10 | **LTX Studio** | 800 créditos web, una sola vez | — | No |
| 11 | **Runway** | 125 créditos web, una sola vez | — | No, marca de agua |

**Descartados.** HunyuanVideo: su licencia prohíbe el uso en la UE, Reino Unido y Corea del Sur.
Autoalojar Wan 2.2 en local: la variante más ligera pide 8 GB de VRAM y el runner de Actions no
tiene GPU.

**Añadir un proveedor nuevo**: una entrada en `CATALOGO` de `genvideo.py` con su función de
envío, su secreto en el workflow y su ficha en `GENERADORES` de `licencias.py`. Nada más.
La cascada pone primero lo que se renueva solo y deja lo de pago para el final.

## 12. Router de fuentes: quién decide qué lleva cada plano
`fabrica/router.py` lee la frase que se locuta y decide la clase de material, **sin una sola
llamada a un modelo**. Ese es el punto: con 18 generadores dados de alta, decidir plano a plano
conversando son cientos de decisiones y un gasto enorme. Aquí se resuelve con reglas sobre el
texto y solo quedan a mano los planos que el router no ve claros.

Detalle que importa: el guion es para locución, así que **los números van escritos con letra**
(«treinta y ocho por ciento»). Buscar dígitos no detectaría nada.

| Clase | Señal en la frase | A dónde va |
|---|---|---|
| `datos` | «por ciento», «cifras», «coma», números en letra, verbos de medición | Tarjeta o gráfico animado. Máxima prioridad: un número dicho sin imagen es la ocasión perdida más cara |
| `mapa` | Movimiento geográfico: «cruzó el Ebro», «partieron en dos», topónimos | Mapa animado |
| `ia` | Condicional y subjuntivo: «habría», «hubiera», «pudo ser», «imagina» | Ilustración IA + parallax. Lo que no pasó no tiene archivo, por definición |
| `archivo` | Fechas, nombres propios reales, hechos datables | Metraje o foto de archivo. Gratis e ilimitado |

Sale `plan_fuentes.json` con la clase y una confianza de 0 a 1 por unidad. Por debajo de 0,25
se revisa a mano: en el episodio «¿Y si la República hubiera ganado?» fueron 14 de 81.

**Capa de datos y mapas.** El plugin `lemo-opuscar` (lemomo-ai/lemo-opuscar) genera animación
por código, sin modelos de vídeo, con 99 estilos en 15 estaciones de las que la 15 es
«Data & Maps». Salida 1920×1080 a 24 fps. Encaja exactamente en las clases `datos` y `mapa`,
no en la cascada de vídeo. Sin cuota, sin cuenta y sin reloj de recarga.
Licencia verificada el 4-12-2026: «Films you make with the library are yours, commercial films included, and need no credit»; código MIT; docs CC BY-NC (solo se leen, no se redistribuyen). Lo de terceros que se meta en un film conserva su licencia.

## Permanencia de recursos, fuentes y licencias (EJ16)
Un episodio debe poder rehacerse dentro de un año **sin depender de ninguna URL temporal**.
- **Dentro del repositorio** (versionado): voces `jobs/<id>/voces/vNN.mp3`, imágenes IA aprobadas `jobs/<id>/ai_free/`, clips y animaciones, fotos/archivo elegidos con su **ficha** (fuente, página, autor, licencia, fecha de descarga: `licencias.json`/`recursos.json`), música elegida y `job.json`, `align.json`, `rotulos_evidencia.json`.
- **Fuera del repositorio, con huella**: másteres y vídeos grandes (>50 MB) se conservan en la rama `out-<id>` (partidos) con SHA-256 en `entrega.json`; las referencias de regresión, con su huella en `docs/`.
- **Prohibido en `job.json`**: URLs firmadas o caducables (ElevenLabs/Weave/Figma/S3/CDN con `Expires`, `Signature`, `token`). `puertas.py recursos` las bloquea y dice qué descargar. Los generadores devuelven URL temporal: se descarga y se versiona **el mismo día**.
- **Fuentes estables** (Commons, Library of Congress, NARA, Internet Archive imagen/vídeo, Mixkit, Scott Buckley…): se guarda la ficha además del archivo; el enlace es la prueba, no el recurso.
- Estado de los jobs antiguos: 10 jobs (`espana_que_pudo_ser`, `leyenda_negra`, `prueba01/03/04`, `prueba_sync`, `pucherazo36/36v2`, `republica_ganadora_v2`, `termopilas`) conservan URLs caducadas en su `job.json`: **no son reproducibles desde cero**; sus másteres publicados y su ficha de licencias sí se conservan. No se reutilizan como plantilla sin antes pasar sus recursos al repositorio.


## Música de la colección histórica española (EJ18-D)
En el repositorio, con ficha (composición y grabación comprobadas por separado), para usar cuando la narrativa lo justifique:
`assets/musica/albeniz_leyenda_musopen.ogg` (tema de la colección «España 1931-1936»; DP/DP), `granados_goyescas_intermezzo_usmb.ogg`
(capítulos y emoción; DP / obra federal EE. UU.), `albeniz_rondena_iberia.ogg` (DP / CC0). Uso en el job: `{"url": "assets/musica/<pista>",
"fuente": "wikimedia", "title", "credit", "license", "page", "revisado": true}`; elegir la entrada con `fabrica/escucha.py`.
Falla (†1946) no es dominio público en España hasta el 1-1-2027; Turina (†1949), hasta 2030.
Efectos y ambientes aprobados: `assets/sfx/ej18d/` (Freesound CC0, ficha al lado). Para buscar más: Freesound por API desde Actions.

## Recordatorio de suscripción: dónde se enchufa el diseño (11-12-2026)
Clip de la capa (vídeo con alfa .mov/.webm, o fondo croma con `"croma": "00FF00"`), 1920×1080, 25 fps; versión larga ≈6 s y corta ≈4 s. Se sustituye **sin cambiar código** dejando los archivos en
`assets/recordatorio/larga.mov` y `assets/recordatorio/corta.mov` (o con `clip_larga`/`clip_corta` en job.json). Mientras no existan se usa `assets/recordatorio/marcador_provisional.mov` (generado con
`python3 fabrica/recordatorio.py marcador`; no es el diseño y el render lo rechaza salvo `"permitir_marcador": true`). Audio: `assets/recordatorio/larga.mp3` / `corta.mp3` o `jobs/<id>/voces/recordatorio_*.mp3`. Lógica en `docs/PRODUCCION.md`.
