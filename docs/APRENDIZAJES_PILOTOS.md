# Aprendizajes de los pilotos (Ej12–Ej15) · lo universal y lo que NO lo es

Los pilotos (Lehman/crisis2008, «El helicóptero», A/B de montaje, prueba visual 2:35–3:15) sirven de **referencia y regresión**. Lo que sigue es lo
que se convirtió en regla de fábrica; las soluciones propias de Lehman no se generalizan.

## Universal (ya en código o en el flujo)
- **Anclas**: cada plano se coloca en la frase que lo justifica (`fabrica/anclas.py`). Los planos sin ancla se informan, no se esconden.
- **Revisión global previa al render** con aprobación **ligada a la huella** del montaje y de sus recursos; cualquier cambio la invalida (`revision.py`, `puertas.py`).
- **Pre-vuelo** (`prevuelo.py`): (1) tarjetas que pide el job frente a las que tiene el motor de Actions; falla pronto con unidad/toma/frase; (2) si el encargo
  conserva una locución (`locucion_fija`), compara las pausas de audio con la referencia y da el primer punto de desfase. Mide, no decodifica audio.
- **Entrega**: manifiesto + SHA-256 + identificador de ejecución (`verifica_entrega.py`); el último máster válido se aparta, no se pierde; caché de planos por contenido.
- **Perfil editorial por defecto**: las cuotas de pantalla se miden y se registran; bloquean los defectos objetivos (repetición, huecos, planos fuera de rango,
  archivos inexistentes, recursos sobreusados, más de una tarjeta de título/marca, rótulos sin evidencia, legibilidad) y un suelo anti-tostón (texto >60 % o
  movimiento <10 %). `"perfil": "estricto"` devuelve las cuotas como bloqueo.
- **Grafismo**: `kw` admite encabezado y entradas escalonadas (`head`, `h_in`, `w_in`, `s_in`); `timeline` admite `scale`, `draw`, `x0/x1`, `between` y
  `layout: "plano"` (dos hechos en horizontal para leerse de un vistazo). Sin opciones, todo se dibuja exactamente como antes (probado).
- **Pregunta para giros y cierres** (plan visual): «¿Qué entiende o descubre el espectador gracias a esta imagen que la voz por sí sola no le da?».
  Salidas válidas: mostrar algo concreto, **sostener** la imagen y dejar hablar a la voz, o silencio. Una tarjeta que repite lo que dice la voz es relleno.
- Un casting con tarjetas que dependen de la versión del motor se comprueba **antes** de gastar render. Un render, una vez; el segundo exige `permitir_rerender` con motivo.
- El ruido de códec NO es una regresión: dos renders del mismo código difieren (media ~0,8/255). Las pruebas de tarjetas comparan fotogramas sin codificar.

## Específico (no regla universal)
- La secuencia causal «cómo cayó Lehman» y las fechas Martinsa-Fadesa/Lehman: decisiones de contenido de ese episodio.
- El ajuste final de B (`tpad`/`adelay`, 0,18 s) es una receta de edición de silencio para comparar A/B, no parte del motor.
- Los giros «Era suyo» (1:16 / 2:58 / 4:33): ejemplos de la pregunta de giros. El cierre de las obras (4:33) sigue **pendiente de decisión** del creador.
- Referencias de regresión (vídeos, fuera del repo; huella en `docs/archivo/pilotos_ej15/REGRESION_EJ15.md`): A, B y B con desfase. Receta: `docs/archivo/pilotos_ej15/RECETA_AJUSTE_B_EJ15.md`.


## EJ18-D · observaciones del creador sobre la muestra del prólogo de «Octubre de 1934» (6-12-2026)
- Aprobado: ritmo con pausas, respiros sin voz, música dinámica, sonido y grafismo nuevos; la muestra supera al original.
- Redundancia: la pregunta destacada salió dos veces seguidas → ahora bloquea (`revision.repeticiones`, `kw`/`lt`).
- Títulos de fecha que se van y la voz repite → `lead` en la unidad de voz + aviso del motor.
- El periódico *Ahora* desaprovechaba la pantalla → `doc` a pantalla completa.
- Fichas sobre negro: repetitivas → último recurso; preferir retrato documentado, documento o contexto identificado.
- «Una situación extraña»: composición pobre → `versus` rediseñado; revisión de arte por composición.
- Voces Piper: descartadas por naturalidad. ElevenLabs sigue de proveedor; MiniMax, candidato.
- Efectos: se seguirán valorando en producciones reales.
