# Contraste de la lista autónoma (H1–H12) con las tablas históricas — hecho DESPUÉS de guardar la lista 1
Fuentes de contraste: `jobs/cortes/INCIDENCIAS_VISUALES.json`, historial de A (`docs/historial/HISTORIAL_ENTRADA_cortes.md`), pilotos EJ19/EJ20-C.

| Hallazgo | Categoría |
|---|---|
| Anclaje: reparto uniforme de planos, sin `at` (H1 y relacionados) | Mencionado en el encargo; detectado por la fábrica actual (`anclas.py`) — en B se activa; 104/589 planos anclados en el casting 2 |
| Cifras 11 barcos / 500 soldados repetidas sin sincronía (H1) | Reconocido gracias a un defecto documentado (contadores sin ventana de lectura) |
| Planos tipo «cita» que eran texto del narrador (H2) | Defecto antiguo que sigue escapando: la fábrica actual no lo bloquea; B lo evita con `partir_largos=false` |
| Vídeos de stock genéricos con rótulo «hoy» (H3, H4) | Reconocido gracias a un defecto documentado (modo seguro de licencias / coherencia). Nuevo en el casting 2: los candidatos de «Popocatepetl»/«Cholula pyramid» eran Teide, Tikal, Teotihuacan, lava islandesa y un túnel de neón → identidad fallida que ningún control automático detectó |
| Busto moderno bajo armas y artillería (H5) | Defecto antiguo que escapa (identidad de imagen no comprobada) |
| Rótulos sin ficha (H6, Moctezuma II) | Detectado por la fábrica actual (`rotulos_evidencia.json`) |
| Mapa de noviembre de 1519 reutilizado en mayo de 1520 (H7) | No está en las tablas: defecto antiguo que escapa |
| H8 timeline «Sale de Cuba» (fecha) | No está en las tablas: defecto antiguo que escapa |
| Repeticiones de recurso (H11) | Detectado por la fábrica actual (`revision.py`) |
| Errores factuales de la locución (H12) | Fuera de las tablas; verificado con fuentes (ver `FACTUAL.md`) |
| NUEVO del casting 2 (tramo fuera del piloto): relleno automático por proximidad de unidad metió una imagen «niños en un aula hoy» bajo «Cortés no lo hace. Lo toma preso» | Problema nuevo causado por mi propio build; retirado antes del render |
| NUEVO: consulta «Spanish language Mexico street» devolvía un acordeonista, una prostituta, una cascada, una biblioteca | Problema nuevo; consulta retirada |
| Imágenes IA de Cuauhtémoc/«tlatoani» con túnica blanca y pelo largo (parecen una figura cristológica) en los planos de 3.266 s y 3.306 s (A) | Defecto antiguo que sigue escapando (auditoría IA sin `revisada`); no corregido en B por no poder generar imágenes nuevas: queda como decisión de Joaquín |
