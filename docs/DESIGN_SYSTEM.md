# Design System de DocuVox (EJ17) · identidad fija, piel por género

Un sistema, no una colección: **identidad de marca fija** + **piel por género** (`fabrica/themes.json`) + **tarjetas** (`fabrica/cards.py`, 20 tipos). Consulta bajo demanda (dirección de arte).

## Identidad fija (no cambia entre episodios)
- Canal @DocuVoxES; documentales sonoros en español; intro estándar del canal; punto de marca amarillo `(242,255,0)` solo como detalle mínimo en rótulos. **Cero tarjetas de título/marca dentro del episodio.**
- Formato 16:9, 1920×1080, 25 fps. Miniaturas: `docs/MINIATURAS.md` (1280×720, siempre a color; dirección creativa y reglas en ese documento). Shorts, TikTok, iVoox (portada 1400×1400) y Spotify heredan paleta y tipografía de la piel del episodio.

## Piel por género (`themes.json`; en el job: `"theme": "<nombre>"` o `{"base": "<nombre>", ...cambios}`)
| Piel | Uso | Tipografía display / cuerpo |
|---|---|---|
| `antiguo` (por defecto) | Egipto, Mesopotamia, Grecia, Roma, Persia | Cinzel / Cormorant |
| `medieval` | Edad Media | IM Fell English SC |
| `guerra_moderna` | guerras y política del siglo XX–XXI | Oswald |
| `crimen` | crimen y sucesos | Playfair Display / Courier Prime |
| `ciencia` | ciencia y tecnología | IBM Plex Sans Condensed |
| `biografia` | biografías | DM Serif Display |
| `oriente` | Asia oriental | Shippori Mincho B1 |
Una piel nueva (economía, naturaleza, etc.) se añade como entrada de `themes.json` (colores RGB + fuentes + `grade`: cálido/frío/neutro/bn/sepia) y entra en regresión (R21) sin tocar código. Libertad creativa: `{"base": ..., "accent": [...]}` por episodio.

## Componentes (`cards.py`)
`title`, `quote`, `ficha`, `list`, `recap`, `kw` (palabra clave, con encabezado y entradas escalonadas), `doc`, `scan`, `board`, `split`, `versus`, `cast` · datos: `counter`, `seats`, `map`, `mapfly`, `timeline` (`layout: plano` para dos hechos de un vistazo), `flow` · EJ18-D: `capitulo`, `ficha_ctx`.
Reglas de uso: un dato = un componente de datos (cifra dicha = cifra en pantalla); un plano de texto solo si la frase no tiene imagen coherente; el texto nunca se sale del encuadre (se mide antes de dibujar); rótulos solo si el nombre suena en ±2 s.

### Evolución EJ18-D: menos tarjeta oscura, más imagen con grafismo integrado
- `capitulo`: apertura de capítulo o cambio de época/lugar sobre una imagen del episodio (acercamiento lento, antetítulo,
  fecha o lugar con apertura de tracking, regla que se dibuja, subtítulo con el dato que la voz no da). No es tarjeta de
  marca: sitúa al espectador. Admite `ai`, `image` o `commons`.
- `ficha_ctx`: presentación de personaje integrada en una imagen de **contexto** (el Congreso, el Consejo de Ministros, el
  lugar del hecho) con degradado lateral, barra del color del bando y etiqueta de procedencia visible
  («Recreación · Congreso de los Diputados»). La imagen nunca se presenta como retrato. Con retrato documentado y con
  licencia, se usa `ficha` con foto (`commons`).
- Rótulo inferior `lt` sobre el propio plano cuando la imagen enseña lo que se nombra (persona, lugar, fecha), con
  «recreación» en el subtítulo si es IA. El motor lo retira si el nombre no suena en ±2 s.
- `map` con `pulse` (anillos: acontecimientos simultáneos) y `links` (distancia o relación entre dos puntos que se traza).
- Orden de preferencia para personajes: retrato o documento con licencia → `ficha_ctx` sobre contexto → `lt` sobre
  reconstrucción identificada → `ficha` tipográfica (solo si es la mejor solución, y nunca tres seguidas).
- **Cierre EJ18-D (escucha y visionado del creador):** el documento es protagonista (`doc` con `"layout": "pleno"` o sin
  `lines`: ocupa la pantalla, con sombra, ampliación al detalle y pie con título y fuente); `versus` rediseñado (paneles a
  pantalla completa con el color de cada lado, nombres grandes, rasgos con marcador, título en caja); `ficha_ctx` siempre
  lleva etiqueta de procedencia (por defecto «Imagen de contexto») y nunca se usa sobre una imagen con una figura
  protagonista que pueda tomarse por el retrato del nombrado. Las fichas oscuras siguen resultando repetitivas: son el
  último recurso.
- **Revisión de dirección de arte de cada composición** (en las hojas de casting y sincronía): jerarquía (qué se lee
  primero), legibilidad (tamaño y tiempo), aprovechamiento del espacio (nada de media pantalla vacía), estética coherente
  con la piel y función narrativa (qué aporta que la voz no da). Ejemplo de lo que no debe pasar: la primera versión de
  «Una situación extraña» (texto pequeño en la mitad superior de un fondo vacío).
- Límite de entorno: el agente no descarga fotografías de personas públicas encontradas en la web; los retratos entran por
  archivo con ficha (Commons/BNE/Biblioteca Virtual de Prensa Histórica) cuando el creador o el flujo de archivo los aportan.

## Legibilidad (criterios comprobables)
- Contraste (WCAG) sobre el fondo de la piel: texto ≥ 4,5:1; acento ≥ 3:1 (se usa en tamaño display); secundario ≥ 4:1. Lo comprueba R21 en cada piel.
- Revisión de legibilidad por tarjeta: `revision.py` exige un tiempo mínimo de lectura por tipo (p. ej. cronología 1,8 s, lista 2,4 s). Se valida a tamaño de móvil (≈390 px de ancho) con un fotograma reducido.
- **Hallazgos abiertos (bajos):** `oriente` queda con acento/fondo 3,3:1 (válido para display grande, no para texto pequeño) y `guerra_moderna` con secundario 4,0:1. No se han tocado: se corrigen al usar esa piel por primera vez en un episodio.

## Dirección artística de imágenes y vídeo IA
Estilo único por episodio (ilustrado, realista o mixto, `estilo.py`); prompts autosuficientes con época, territorio y vestuario; personajes con bloque invariable (`docs/WEAVE_LOTES.md`, reglas permanentes); el estilo del clip lo hereda del fotograma aprobado. Etalonaje según `grade`.

## Cómo evoluciona
Cambios de identidad solo por decisión del creador. Mejoras de componentes: retrocompatibles (sin opciones, mismo dibujo; R06/R07), con regresión de fotogramas antes de integrarse.
