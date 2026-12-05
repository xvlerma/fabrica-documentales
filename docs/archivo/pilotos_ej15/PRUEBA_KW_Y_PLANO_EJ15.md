# Ej15c · prueba de `kw` y `timeline layout: plano` (5-12-2026)
## 1. ¿Cambió `kw` sin las opciones nuevas?  No.
Misma tarjeta, mismos ajustes (word «50.000 M€», sub «fondo para comprar activos a los bancos», D 7,84 y 4,32 s), 6 instantes (0,2–5,0 s):
fotograma de `f_kw` del commit 63fb8be (antes) frente al actual: IDÉNTICO píxel a píxel en los 12 casos. `timeline` sin opciones, 4 instantes: idéntico.
Causa de la «diferencia» observada: ruido del códec. Dos renders del MISMO código con render_card dan media 0,8 / máx 49 (x264 con rate-control no determinista); el antiguo y el nuevo renderizados hoy difieren 0,000 (0,27 en 5,5 s). No hay regresión; se documenta.
## 2. `timeline` `layout: plano`
Fechas a la misma altura, hecho bajo su fecha (nombre, y tras « · » el detalle), «dos meses» centrado sobre la línea; comprobado a 390 px de ancho. Sin la opción la cronología conserva su aspecto (idéntica al commit anterior).
## 3. Rerender (una vez) — motivo: Comparar Martinsa-Fadesa y Lehman en una sola línea durante el giro «Era suyo»
Autorizado por el creador 5-12-2026 19:38; rama prueba-ej12-crisis2008; entrega limitada a 2:35–3:15; sin gasto, sin publicación, main intacto.
