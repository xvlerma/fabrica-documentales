# lorca · ESTADO (actualizado 13-12-2026 04:05 Madrid)
Primer prompt: dom 13-12-2026 02:51 Madrid. Rama de trabajo: `lorca` (no se toca `main`). Job: `jobs/lorca`.

## Hecho (✅ con evidencia)
- ✅ Fábrica recuperada: HEAD 127468310 = origin/main; `gh api user` = xvlerma push/admin; Chrome externo conectado.
- ✅ Estrategia: vidIQ (Chrome externo) y Studio (27 vídeos, ninguno programado) consultados el 13-12. Ver SELECCION.md y fase0.json.
- ✅ Investigación histórica inicial y guion v2 (`guion.md`, 12.398 car. de voz = 13,6 min). Duración revisada a 16-19 min (central 17) ANTES de la voz; `fase0.py voz` = OK.
- ✅ Ruta de recuperación de voces probada con audio existente: workflow `voces` run 49054017052 (success) → MP3 de 39,9 s decodificado con ffprobe en `jobs/prueba_voz_lorca` (job de prueba, borrable).
- ✅ ElevenLabs: 74.566 car. disponibles hasta ~17-12; el guion usa ~12,4K → cubierto sin compra.

## En curso
- Nada ejecutándose en proveedores (0 créditos gastados, 0 renders).
- Mecanismo de continuidad: tarea programada `send_later` (trigger trig_01TTRyyd2VoEfUoC5C1SPdta, 02:27Z) que reanuda ESTA sesión desde este archivo; solo es recordatorio, no ejecuta por sí sola. Sin acceso al Chrome externo fuera de la sesión.

## Pendiente / siguiente acción
1. verificacion.md + plan.md (plan narrativo por bloque) y build.py del job (unidades de voz/planos) a partir de `jobs/calvosotelo/build.py`.
2. Saldo Weave (no comprobado) y 5 escenas de validación IA antes de tandas; archivo real (Commons/Europeana/BNE) con ficha.
3. Voz: Pepe García (7LgubCiTdepr3xQCpZtv) con eleven_v4; SIN segunda voz nueva (decisión reservada de Joaquín); lecturas como tarjetas rotuladas.
4. Casting (abrir TODAS las hojas), UN render, revisión, miniatura (MINIATURAS.md + adenda E), paquete YouTube (adenda F), título puntuado en vidIQ, subida privada, programar 19:00 Madrid, auditoría.
Flow ElevenLabs de la locución: GU9MeMHrACLWkXjEE8Ph (creado 13-12 ~04:30 Madrid). Se lanzan 9 generaciones (unidades 1-9), una por unidad, generations_count=1. NO relanzar: leer generation_id con creative_get_flow / get_flow_run_status.

## 13-12 ~04:45 · VOZ lanzada (9 unidades, generation_id en voz_plan.json) — NO regenerar
Siguiente: esperar a que completen (get_generations del flow GU9MeMHrACLWkXjEE8Ph), URLs frescas → workflow `voces` (id 440830033, ref=lorca, inputs job=lorca, voces="1 url\n2 url…") → ffprobe de cada v0N.mp3 → duración real → ajustar plan de tiempo.

## 13-12 04:20 Madrid · VOZ COMPLETA ✅
9 MP3 en jobs/lorca/voces (v01-v09), 826,0 s = 13,8 min (estimado 13,6). 6.203 créditos ElevenLabs cobrados (≈12.400 car.), 1 toma por unidad, 0 regeneraciones. Workflow voces run 49055030811 OK (el primero, 49054880131, falló solo por falta de job.json; no gastó nada).
Siguiente: RECURSOS (archivo real con ficha, mapas, IA tras 5 escenas de validación y saldo Weave, música, sonidos) → voz_unidades/anclas → build.py → ensayo → casting.

## 13-12 ~07:30 Madrid
Archivo: 16 imágenes con ficha en archivo/fichas.json (revisado). Música/sfx del repo (Albéniz, Granados, Rondeña; ambientes ej18d). Weave: aprobado hasta 120 créditos; weave_run_model (MCP) falló 6 veces con error genérico (no se cobró nada que conste) → siguiente: Weave web en Chrome externo.

## 13-12 ~07:45 Madrid · BLOQUEO Weave
Cloudflare 'Confirm you're human' en app.weavy.ai (Chrome externo). No se elude (regla de seguridad). Conector MCP Weave: error genérico x7, sin cobro. Pendiente de Joaquín: pasar la verificación en su Chrome. Sin ello: opción B (archivo+mapas+tarjetas).
No hecho todavía: build.py/job.json con planos, ensayo, casting, render, miniatura, paquete YouTube, subida, programación. Gasto real hasta ahora: ElevenLabs 6.203 créditos; Weave 0.

## 13-12 ~06:20 Madrid · Weave en MANTENIMIENTO programado (pantalla oficial en app.weavy.ai). Causa de los errores del conector. Reintentar luego por Chrome externo como en documentales anteriores; el tope aprobado de 120 créditos sigue vigente. No se pidió ningún bypass.

## 13-12 06:25 Madrid · Avisos de Joaquín al montaje: pausas del locutor (sin metralleta) + recordatorio de suscripción a mitad de vídeo (ver plan.md). El montaje NO empieza hasta tener Weave. Falta generar audio del recordatorio con Pepe García (~100 car., autorizado en el tope de ElevenLabs).

## 13-12 06:30 Madrid · Audio del recordatorio regenerado con Sophie (XirH81OfTmRrNPuPRQCg): larga ET8cUzjjs4DqcvYWWKwK, corta NxPSi5AWO0IAuuf8euX5 (71 créditos). NO regenerar. Pendiente: traerlos a jobs/lorca/voces/recordatorio_{larga,corta}.mp3 con el workflow voces.
## 13-12 07:10 · Pausas: elegida opción 1 (cortes por párrafo y por punto). cortes_voz.json creado (70 tramos / 76 párrafos). Sin gasto.
## 13-12 ~09:05 · Weave API operativa. Validación 5 escenas GPT Image 2.6: 4 aprobadas, 1 revisable (val3 bandera/rótulo). Gasto 10 créditos (de 120). Descarga vía Chrome externo (Downloads) + device_stage_files porque blobs.figma.com está bloqueado en el shell. Siguiente: tanda (≈24) sin pasar de 120.
## 13-12 11:05 · Tanda 1 (12 escenas) lanzada, 24 créditos; gasto total Weave 34/120. Ids en ~/.docuvox_weave/tanda1_lorca.json (fuera del repo).
## 13-12 11:30 · Tanda 1 QC: 10 aprobadas, 2 revisables (t04 teléfono/bandera, t12 almendros en flor). Gasto Weave total 34/120 (10 validación + 24 tanda 1). Descarga: Chrome (descargas automáticas con JS) + device_stage_files.
## 13-12 11:45 · Tanda 2 (13 escenas) QC: 12 aprobadas, u08 a cuarentena (texto falso SEVILLA 42). t04 y t12 a cuarentena, sustituidas por u01/u02. Gasto Weave total 60/120. Imágenes IA aprobadas: 5 val (4) + t(10) + u(12) = 26. Siguiente: montaje (build.py).
