# Fase 0 en la ruta real (EJ21, 7-12-2026)

Principio: **cada decisión se comprueba cuando todavía puede cambiar el resultado.** Registro por episodio en `jobs/<id>/fase0.json` (`python3 fabrica/fase0.py iniciar jobs/<id>`). Un episodio NUEVO sin ese archivo se detiene antes de la voz y del casting (EJ22); solo los trabajos declarados en `jobs/_historicos.json` (`iniciar --historico|--reedicion "<motivo>"`) conservan el comportamiento anterior. Procedimiento maestro: `docs/OPERATIVA.md`.

| Momento | Comando / puerta | Qué debe estar resuelto |
|---|---|---|
| Antes de comprometer el tema | `fase0.json › tema` | Si Joaquín delega: comparar atractivo y beneficio para el canal, incluir una alternativa de otro ciclo y explicar el ganador. Si impone el tema, respetarlo y optimizar el enfoque. Studio y vidIQ Premium en el Chrome externo; fuentes verificadas y contenido real de los recursos decisivos. |
| Antes de gastar o generar voz | `fase0.py voz jobs/<id>` | Duración con fundamento (promesa, material, formato, comparables, voz estimada vs final estimado, monetización real), presupuesto vigente por proveedor, `fase0.py accesos` en ESTA sesión y prueba con un audio existente. `voces.yml` no lanza render salvo `lanzar_fabrica=true`. |
| Cada gasto | `fase0.py gasto jobs/<id> <proveedor> <coste>` | CUBIERTA → seguir sin preguntar; EXCEDE o SIN_AUTORIZACION → pedir solo ese alcance. Registrar si la intervención fue por alcance excedido o por consentimiento técnico del usuario. |
| Antes del render | `fase0.py render` (lo exige `puertas.exige`) | Atribución real de la revisión (`misma_instancia`, `segunda_instancia`, `persona`) y alcance de la escucha (`escuchado_en_contexto` o `solo_medido`). Medir no es escuchar. |
| Antes de publicar | `fase0.py publicar` (lo exige `publish.py`) | Título + miniatura FINALES con evidencia fechada de vidIQ o Studio. Investigar el tema no vale como contraste del título. |
| Antes de actuar en Studio (EJ22) | `fase0.py studio jobs/<id> privada\|programar\|publicar` | Orden de Joaquín para ESA acción, versión aprobada, paquete, título validado, revisión y vídeo identificado. No ejecuta nada. |
| Procesos largos (EJ22) | `lanzar`, `recoger`, `reactivar`, `operacion`/`cerrar` | Operaciones idempotentes y recogida verificada; el código no se reactiva solo. |
| Tras el estreno (EJ22) | `fase0.py mediciones` | Fecha prevista ≠ tarea programada ≠ medición ejecutada (base, 48 h, 7 d, 28 d). |
| Siempre | `fase0.py hitos`, `fase0.py cobertura`, `fase0.py siguiente` | Subfases 0.1–0.11 y diez direcciones con responsable, decisión y evidencia; última acción, siguiente acción y situación (`proceso_ejecutandose`, `tarea_preparada`, `detenida_por_plataforma`, `accion_humana_imprescindible`). |

Estados de subfase: `ejecutada_en_el_episodio`, `cubierta_por_evidencia_previa_vigente` (explicar por qué sigue vigente), `parcial`, `pendiente`. Las tareas históricas (reconstrucción, consolidación, pilotos) no se repiten por rutina: se revisa su aplicabilidad.

**Diez direcciones** (1 Ejecutiva · 2 Estrategia de canal · 3 Guion y retención · 4 Investigación, rigor y derechos · 5 Audiovisual · 6 Arte · 7 Tecnología creativa e IA · 8 Vocal, musical y sonora · 9 Ingeniería y rendimiento · 10 Calidad y aprendizaje): cada una deja decisión, evidencia, fecha y `revisor_real`. No se atribuye una revisión a quien no participó.

**Continuidad:** guardar `estado` en `fase0.json` tras cada hito. Una conversación nueva ejecuta `fase0.py siguiente jobs/<id>`. Un informe guardado permite retomar; solo un mecanismo de reanudación comprobado permite afirmar que continuará con Joaquín ausente.

**Monetización (decisión de 7-12-2026):** DocuVox sí busca monetizar; registrar su disponibilidad real y no añadir relleno para alcanzar un umbral.

## Qué está automatizado y qué no
- Automatizado (pruebas R26–R32): duración sin criterio, presupuesto cubierto/excedido, comprobación actual de acceso a GitHub, título sin evidencia, atribución de la revisión y escucha, episodio correcto sin bloqueos, recuperación de un job.
- Revisión editorial asistida: que el fundamento de la duración sea bueno, que el contraste del título sea relevante, que la decisión de cada dirección sea real.
- Dependen de la plataforma: sesión de vidIQ/Studio, monetización disponible, reanudación sin supervisión.
- Límite de R28: prueba la comprobación efectiva con una sesión simulada; no puede demostrar por sí sola que un agente la ejecute antes de declarar un bloqueo (eso lo comprobará el próximo documental).
