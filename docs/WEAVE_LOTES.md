# Imagenes IA por lotes con Weave (Fabrica V3) — metodo vigente 4-12-2026
Todo por el Chrome externo. Modelo por defecto para soldados, guerreros, arquitectura, protagonistas y batallas: **GPT Image 2.6** (~2 creditos, 1536x864, calidad medium). Flux Fast (0,4) solo para paisajes/objetos y SOLO si su muestra pasa (ver `fabrica/modelos_imagen.json`). Antes de escalar: validar por categoria (muestra -> evaluar -> corregir prompt o cambiar de modelo -> revalidar -> escalar). Parar la categoria si falla sistematicamente.

## Reglas permanentes de calidad de imagen IA (tolerancia cero a errores históricos · 4-12-2026)
Incidente «Hernán Cortés»: tandas de 50 con Flux Fast salieron con romanos, fusiles, gafas, pagodas y uniformes modernos (40 % rechazado o revisable en la tanda 1; ~60 % en la 2).
1. **Calidad ANTES de generar:** validar con 5 escenas difíciles (soldados de la época, guerreros del otro bando, personaje femenino clave, protagonista, arquitectura clave). Solo se escala el tamaño de tanda si pasan.
2. Cada prompt es autosuficiente: año aproximado, territorio, civilización, vestuario, armamento, arquitectura. Prohibido «ancient soldiers/warriors/empire/royal palace» sin civilización y periodo.
3. Biblioteca de referencias históricas verificadas por documental (`docs/BIBLIA_VISUAL_<id>.md`; modelo en `docs/archivo/BIBLIA_VISUAL_cortes.md`) con bloques de personaje INVARIABLES.
4. QC imagen a imagen (rigor histórico, fidelidad a la escena, identidad, continuidad, anatomía, composición). Las hojas de contacto son la primera pasada. Descargada no es aprobada.
5. Lo RECHAZADO o REVISABLE va a `ai_free_cuarentena/` y vuelve a `pendientes_ai.txt`; no entra en recursos ni en el montaje hasta aprobarse.
6. Modelo según dificultad: Flux Fast para paisajes/ambientes; Flux Fast con validación reforzada para soldados, batallas y arquitectura; modelo superior con referencias SOLO donde el barato falle sistemáticamente, con el coste comunicado antes.
7. Sin duplicados: registrar claves y hashes. 8. Los gastos de pago se comunican antes y no se encadenan tandas sin revisar la anterior.

## Flujo
1. **Preproduccion**: `docs/BIBLIA_VISUAL_<id>.md` + `jobs/<id>/kit_epoca.json` (personajes invariables, categorias con descripciones POSITIVAS de la epoca, estilo, negativos breves).
2. **Prompts**: `python3 fabrica/motor_prompts.py jobs/<id> --claves k1,k2 --salida prompts_v2_todas.json` y reparto en tandas `jobs/<id>/tandas/tanda_NN.json` (<=48 items; el Text Iterator admite 50). Se versionan en el repo (publico: nada de URLs firmadas ni credenciales).
3. **Workflow Weave** (Text Iterator -> GPT Image 2.6 `size 1536x864, quality medium, jpeg` -> Output). La pagina lee la tanda con `fetch('https://raw.githubusercontent.com/<owner>/<repo>/main/jobs/<id>/tandas/tanda_NN.json')`, anade items con "Add another item" (secuencia pointerdown/mousedown/pointerup/mouseup/click) y pone cada valor con el setter nativo + eventos `input`/`change`. Comprobar el coste (Tool view: "Total cost") y comunicar/registrar en `PRESUPUESTO.json` ANTES de ejecutar. Run Model por JS (`button` con texto "Run Model").
4. **Descarga sin dialogos**: `fabrica/weave_batch/descargar_weave.js` (un unico ZIP generado en la pagina; Chrome bloquea descargas multiples y "Download all" abre un "Guardar como" imposible de pulsar sin humano). Vista carrusel (icono de cuadricula del nodo) y `window.__cfg={start:<total-N+1>,name:'x.zip',prefix:'g_'}` para bajar solo la ultima tanda: el carrusel ACUMULA resultados. No devolver nunca URLs firmadas.
5. **Traspaso**: `device_stage_files` de `C:\Users\verge\Downloads\<zip>` -> unzip en carpeta aislada -> copia a `C:\Users\verge\Desktop\CLAUDE\DocuVox\<documental>\imagenes\`.
6. **Importar**: `python3 -I fabrica/weave_batch/importar.py jobs/<id> <dir> --csv <csv orden,clave,prompt>` (por orden solo si el conteo coincide; genera hojas de verificacion).
7. **Auditoria visual**: revisar con `fabrica/auditoria_hojas.py` / superposicion; `fabrica/auditor_visual.py registrar ... --puntuacion N` (>=90 aprobada, 80-89 revisable, <80 cuarentena automatica por `fabrica/cuarentena.py`). `puertas.py recursos` bloquea el montaje si hay imagenes sin auditar, rechazadas o revisables sin segunda revision. Cada incidencia queda en `registro_incidencias.jsonl`.
8. Nunca descargar dos veces ni pagar de nuevo por lo ya aprobado; no fiarse del orden de descarga sin verificar archivo<->escena.

## Lecciones de la tanda 1-3 de Hernan Cortes (4-12-2026) — reglas permanentes
- **Un Run Model, una vez.** Si el JS devuelve `undefined` o falla, NO relanzar: leer antes el contador "k / N" del carrusel y el saldo. Una ejecucion duplicada costo ~96 creditos.
- **Esperar a que el total del carrusel sea estable** antes de descargar (llegan resultados tardios). Si una tanda devuelve menos imagenes que prompts (filtro de contenido), localizar el prompt omitido comparando pares/semantica ANTES de importar; `importar.py` solo mapea por orden con conteo exacto.
- **Refuerzos de ambientacion por ubicacion**, nunca en bloque (el "sin iglesias, Tenochtitlan" provoco pirámides aztecas en escenas de Cuba/Espana/Maya). Mapa por unidad: Espana/Cuba, Yucatan-Tabasco (Maya, sin tocados aguila/jaguar mexicas), Tenochtitlan.
- Anacronismo mas frecuente de GPT Image 2.6: iglesias/catedrales con cupulas al fondo en escenas posteriores a 1521 o en Tenochtitlan. Pedir "no churches, no domes, no bell towers" cuando proceda.
- Personajes indigenas montando a caballo en 1519-1520 = error; vigilar ("messenger" ambiguo).
- Descarga: `descargar_weave.js` exige imagen NUEVA por posicion y aborta por duplicados (el carrusel tarda en refrescar la imagen full-res).
- Importar con `fabrica/weave_batch/importar_tanda.py jobs/<id> <n> <zip>` (mueve lo reemplazado a `ai_free_reemplazadas/`).
