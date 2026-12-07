# Procedimiento maestro de la fábrica (EJ22 · 8-12-2026)

Un único punto de entrada operativo. No duplica: ordena y remite. Jerarquía: `CLAUDE.md` > este archivo y `docs/PRODUCCION.md` (puertas) > `docs/PROMPT_DOCUVOX_FUSIONADO.md` > manuales.
Decisiones editoriales vigentes: `docs/PENDIENTES.md` y `docs/CARTA_EDITORIAL.md`. Estado del episodio: `jobs/<id>/fase0.json` (se lee con `fase0.py hitos|siguiente`).

## 1. Arranque (límite real)
- **Sesión con el repo abierto:** `CLAUDE.md` se carga solo. **Conversación sin proyecto** (sin carpeta ni repo): Claude no ve nada hasta localizar `xvlerma/fabrica-documentales`; el encargo debe nombrar el repo exacto y Claude lo conecta; la memoria personal de Joaquín NO es necesaria una vez localizado el repo (todo lo vigente está en el repo).
- Orden del encargo: «Haz un nuevo documental: <título>» / «busca el mejor próximo vídeo». Primer comando, sin preguntas: `python3 fabrica/fase0.py arranque "<título o idea>"` → `NUEVO` (crea `jobs/<slug>/fase0.json`), `EN_CURSO` (retoma: `fase0.py siguiente`) o `HISTORICO`.
- Trabajo anterior o reedición: ruta compatible explícita `fase0.py iniciar jobs/<id> --historico|--reedicion "<motivo>"` (queda en `jobs/_historicos.json`). Un job sin `fase0.json` y no declarado **no** se trata como histórico: voz, casting y render se detienen (`puertas.exige`).

## 2. Hitos del episodio (registro único)
`python3 fabrica/fase0.py hitos jobs/<id>` (o `--json`) lista 12 hitos: tema · duración · voz · recursos · casting · revisión · render · revisión cruzada · licencias · título · Studio · mediciones. Cada uno: subfase 0.x, direcciones responsables, estado (`pendiente`/`en curso`/`comprobado`/`bloqueado`/`no aplicable` con motivo en `fase0.json › hitos.<id>.motivo`), evidencia y siguiente acción. **«Comprobado» se deriva de evidencia presente** (marcas de `out/`, archivos, validadores), no de una afirmación; un resultado anterior sigue valiendo mientras coincida con la versión vigente (huella de revisión, título validado, sha del máster). Un cambio posterior reabre solo lo que toca: cambiar el título reabre «título» y «Studio», nunca la voz. Capacidades permanentes (motor, tarjetas, controles) viven en `docs/ROADMAP_MAESTRO.md`; tareas por episodio, en `hitos`.

## 3. Las diez direcciones: cuándo intervienen y a quién entregan
Definidas en `fabrica/fase0.py › MOMENTOS` y registradas por episodio en `fase0.json › direcciones` (decisión, evidencia, fecha y `revisor_real`). Estrategia de canal usa Studio y vidIQ Premium en el Chrome externo con la cuenta del canal: valida el **tema** al principio (si delega Joaquín, con alternativa de otro ciclo) y el **título final** antes de publicar (evidencia `titulo_validado`; investigar el tema no vale). Guion justifica la duración ANTES de la voz (historia, fuentes, comparables, audiencia, monetización). Voz/música/sonido separa medición técnica de escucha; la voz alternativa nueva la elige Joaquín. Ingeniería y Calidad declaran quién revisó y sobre qué material: tres roles de una instancia **no** son tres revisores independientes (`atribucion`).

## 4. Gasto y accesos
Antes de cada gasto: `fase0.py operacion jobs/<id> <clave> <proveedor> <coste>` → `CUBIERTA` (seguir, sin preguntar), `YA_HECHA` (reutilizar la generación y verificar el archivo antes de proponer regenerar), `EXCEDE`/`SIN_AUTORIZACION` (parar y pedir solo ese alcance). Tras el gasto: `fase0.py cerrar`. La confirmación de un proveedor es obligatoria; una pregunta de Claude es discrecional y no se hace si la autorización cubre. GitHub: `fase0.py accesos` en ESTA sesión antes de declarar un bloqueo.

## 5. Revisión audiovisual
`revision.py` incluye `fabrica/encuadre.py`: dibuja la tarjeta real y bloquea capas fuera del encuadre (caso EJ20-C plano 95; `ensayo.py` también). **Lo que el código no prueba:** que un plano se entienda, que la escucha sea buena ni la presencia de dos narradores; eso es juicio humano (hojas `cast_NN`/`sincronia_NN`, escucha de la mezcla).

## 6. Publicación en Studio
La ruta real es YouTube Studio en el Chrome externo (no `publish.py`). **Antes de cualquier acción:** `fase0.py studio jobs/<id> privada|programar|publicar`: exige orden registrada de Joaquín para esa acción (`autorizacion.ordenes`), versión aprobada (`version_aprobada.master_sha256`), paquete (licencias `PUBLICAR: SÍ`, créditos, descripción, .srt, miniatura), título validado, render y revisión cruzada que decida publicar, y vídeo identificado (`publicacion/youtube.json`). No sube ni publica. Lo que depende del operador: que el vídeo abierto sea ese ID y ejecutar solo la acción ordenada.

## 7. Procesos largos y reanudación
`fase0.py lanzar` anota proceso, artefacto, sha y siguiente comando; `fase0.py recoger` verifica el artefacto y marca `recogido` una sola vez; `fase0.py reactivar` da el texto de una tarea programada (`create_trigger`/`send_later`). **Límite:** el código no se reactiva solo; solo una tarea programada creada de verdad o una orden manual continúa con Joaquín ausente. Registrar `estado.reactivacion` con el id de la tarea. Nada ya hecho se repite: `operacion` (YA_HECHA), `.render_hecho`, `video_id` registrado.

## 8. Tras el estreno
`fase0.py mediciones jobs/<id>` separa fecha prevista (`publicacion/youtube.json`), tarea programada (`fase0.json › mediciones_programadas`) y medición ejecutada (`mediciones/<ventana>.json`) para base, 48 h, 7 d y 28 d. La Fase 1 empieza con línea de base, programación y lanzamiento **antes** de la primera lectura a 48 h (`docs/ROADMAP_MAESTRO.md` §1.1–1.3).

## 9. Pruebas de aceptación (`tests/regresion.py`)
| Prueba | Test | Ensayada | Demostrada en producción | Solo demostrable en el próximo documental |
|---|---|---|---|---|
| 1 inicio de episodio nuevo | R36 | sí | no | que el agente ejecute `arranque` al recibir el encargo |
| 2 presupuesto delegado | R37 | sí | gasto EJ21 (R27) | — |
| 3 duración y título | R38 | sí | — | contraste real en vidIQ/Studio |
| 4 rótulo fuera de encuadre | R39 | sí (salida real del motor) | defecto real EJ20-C | — |
| 5 puerta Studio | R40 | sí (hasta el límite, sin ejecutar) | subida/publicación EJ20-D | primera publicación con la puerta |
| 6 interrupción | R41 | sí (recogida manual) | — | reanudación autónoma entre sesiones |
| 7 compatibilidad | R42 + resto | sí | — | — |
Una simulación no prueba una publicación real ni una reanudación autónoma entre sesiones.
