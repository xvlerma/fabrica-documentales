# EJ21 · Prueba de autonomía de la Fase 0 · ESTADO (7-12-2026, 12:4x Madrid)

**Siguiente acción:** cerrar la elección del tema con la tabla de abajo y arrancar el job `jobs/ej21/` (Puerta 0). Nada gastado todavía (0 €, 0 créditos, 0 castings, 0 renders).

## Accesos comprobados
| Acceso | Resultado |
|---|---|
| Repo `xvlerma/fabrica-documentales` | clonado, push OK (proxy de sesión). `GH_TOKEN` del entorno **inválido**: `gh` no sirve. |
| Lanzar workflows | El Chrome externo está logueado en GitHub como `vergellermatube-debug` (sin permiso de escritura): **no aparece «Run workflow»**. Alternativa verificada: workflow con `on: push` en una rama (ver `.github/workflows/ej21_inventario.yml`, rama `ej21-seleccion`, run OK en 41 s). |
| Chrome externo | Conectado. Studio en canal DocuVox (`UCKTktSCfWs-X8rpq-tjFV6A`, 580 subs). vidIQ web con sesión (research/search funciona). |
| ElevenLabs | Creator: 662.993 / 758.322 caracteres usados → quedan ≈95.300 (reset ≈17-12-2026). |
| vidIQ conector | Cuenta equivocada (canal `@undergroundsoldiers`, 0 vídeos): excluido por CLAUDE.md. |
| Weave / Figma | `whoami` OK (plan starter, seat View). **Saldo de créditos NO comprobado.** |
| Carpeta local | `C:\Users\verge\Desktop\CLAUDE\DocuVox` concedida. **No hay shell en el PC** (sin `device_bash`): solo listar/stage/commit de ficheros. |
| Continuidad | Sin tarea programada creada. Las ejecuciones largas viven en Actions; el estado se recupera de este fichero y de `jobs/ej21/`. |

## Datos de selección (observados vs estimados)
- vidIQ (volumen mensual estimado): guerra civil española 112.459 (competencia alta 62); asedio del Alcázar <750 (baja 38); 23-F <750; 18 de julio de 1936 <750 (media 57). La demanda por búsqueda de episodios concretos es baja; el canal vive de exploración (61 % de los largos, Studio nov-dic).
- Studio: 580 subs, 113,9 mil visualizaciones en 28 días; mejor largo = pucherazo del 36 (45 k). Un comentario en ese vídeo pide la quema de conventos como contexto (señal de demanda, n=1).
- Archivo verificado en Commons (`inventario.json`, 91 ficheros, licencias libres):
  - **Quema de conventos 1931: 1 fichero útil → descartada** (sin archivo de la escena decisiva).
  - **Asedio del Alcázar: 75 ficheros, pero casi todos de la reconstrucción de 1948 y dibujos → escena decisiva sin archivo de 1936 verificado → descartada por ahora.**
  - **Sanjurjada (agosto 1932): 9 fotos de dominio público (Gallica/Agence Rol: Dueso, regimiento a Sevilla…)** → viable como capítulo 0 de «El camino a 1936».
  - Casas Viejas 1933: 5 ficheros, escasos.
- Voz: Pepe García como único narrador (sin dependencia de voz alterna).

## Estado de la elección
Favorita provisional: **la Sanjurjada (10-ago-1932) como primer golpe contra la República, capítulo previo de «El camino a 1936»**; alternativa: ampliar archivo de Casas Viejas/1932-33 con Gallica. **No bloqueada**: faltan 2-3 escenas imprescindibles comprobadas una a una (salida de Sanjurjo de Madrid/Sevilla, detención, traslado a Dueso) y el saldo de Weave.

## Recursos · archivo (7-12 · tarde)
- 23 imágenes de Commons/Gallica descargadas al repo con ficha (workflow `ej21_archivo`, push a rama ej21; 0 €, 0 créditos). Revisión de contenido sobre hojas de contacto: 20 revisadas; **excluidas/limitadas**: «Départ d'un régiment… pour Séville» (Gallica la indexa como fuerzas armadas italianas → no se presenta como tropas a Sevilla), Galapagar 1931 (Sanjurjo no identificado). Funeral y Cabanellas = solo 1936 rotulado; Neila/Franco = Rif 1921.
- Faltan para escenas clave: noche del 10-8 en Madrid/Sevilla (solo hay la foto ABC con Justo Sanjurjo), Plaza de España/Tablada, huelga, Huelva. Resto lo cubrirán mapas/tarjetas/documento y imágenes IA (Weave ≤150 créditos).

## Voz (7-12)
- 7 unidades ElevenLabs (Pepe García, eleven_v4, 1 toma cada una, 7.379 caracteres de ≤25.000; 0 € extra). IDs en `voz_plan.json` (flow Bi5AjBnklctenqPoUAcH). Pendiente: traer los MP3 a `jobs/ej21/voces/` (workflow `voces` es solo dispatch → plan: URLs por Chrome/ElevenLabs web → Descargas → stage → commit; si falla, única petición a Joaquín: sesión GitHub xvlerma), transcribir y comprobar pronunciación.

## Parte 7-12 13:30 · Voces bloqueadas por acceso
- MP3 verificados en repo: **0 de 7** (generadas las 7; sin regenerar). Descarga lanzada en Chrome de la sección 0, sin poder confirmarla (sin acceso a Descargas).
- Evidencia de cómo llegaron las de Calvo Sotelo: workflow `voces`, ejecuciones #1–#6 «Manually run by xvlerma»; commits `fabrica` 71ad6b9 / 5a6d60c. Hoy: Chrome = `vergellermatube-debug` (verificado), sin token → sin dispatch. «Guardar como» imposible (gesto + diálogo nativo). Permiso a Descargas denegado una vez.
- Desbloqueo: una sola acción de Joaquín (ver parte). Trabajo independiente continúa: Weave (también necesita ZIP → mismo acceso), build.py.

## Parte 7-12 14:00 · Voces en el repo
- **7 de 7 MP3 verificados** en `jobs/ej21/voces/v00–v06.mp3` (rama ej21): 8,1 min en total (14,5–15,6 car/s coherente con el texto de cada sección; decodifican con ffmpeg). Vía: `gh api` como xvlerma → `voces_ej21.yml` (runs 47824809095 y 47825144198). 0 regeneraciones. Corresponde a sección por construcción (generation_id ↔ prompt devuelto por ElevenLabs); la alineación palabra a palabra se comprobará en el ensayo/casting (whisper).
- Duración 8,1 min < objetivo 9–11 (el rigor no aconsejó alargar sin fuente); ≥ 8 min → mid-rolls aplican.
- Siguiente: cortes por párrafo, build.py/job.json, imágenes (Weave: ZIP aún requiere Descargas o tanda por API), música, ensayo, casting.

## Parte 14:40 (7-12-2026)
- **Terminado:** 7 voces verificadas; 16 imágenes IA generadas (32/150 créditos; e14 rechazada por mujer en escena y sustituida por e14b), 15 aprobadas ≥90; build.py/job.json (52 unidades de voz, 67 planos); ensayo local sin bloqueos.
- **En ejecución:** casting en Actions (fabrica_ej21, run 47831344887, stage `cast`, 0 renders).
- **Pendiente:** abrir TODAS las hojas cast_NN.jpg; revision/coherencia/identidad/licencias; prevuelo y regresión; UN render; revisión cruzada; miniatura; subida privada y paso a público.

## Parte 15:35 (7-12-2026)
- **Terminado:** 19 imágenes IA generadas (38/150 créditos; 3 descartes/sustituciones registrados: e14 y ajustes de reparto), 18 aprobadas; 4 castings (1 detenido por la puerta de orden sin coste, 2 de ajuste de reparto, 1 final); 5/6 hojas cast abiertas y revisadas; mapas andaluces corregidos (etiquetas sin solape, Portugal rotulado); revision.py GLOBAL OK (huella 1270ee581a2e); regresión 24/25 (0 bloqueantes, 1 aviso R17 de jobs antiguos); workflows de EJ21 archivados (R22).
- **En ejecución:** UN render (workflow fabrica, ref ej21).
- **Pendiente:** revisión cruzada y hojas sincronia_NN; miniatura; subida privada y paso a público.
- Reparto medido (perfil editorial, no bloqueante): tarjetas 33,4 %, archivo real 18,2 %, movimiento 45,2 %, metraje real 0 % (sin clips IA de pago por decisión de gasto 0 €).
