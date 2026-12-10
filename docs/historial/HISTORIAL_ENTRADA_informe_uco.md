
## Segundo render (9-12-2026) — autorizado por Joaquín («dale»)
Motivo: feedback tras el primer render. Gancho nuevo sobre «el one» (folio 137, atribuido a la UCO), explicación para quien no conoce el caso, título tras el prólogo, aviso legal y fuentes al cierre, 13 recreaciones en novela gráfica (rótulo «Recreación»), retirada de la imagen de Begoña Gómez, PSOE visible en subtítulos y tarjetas («Pesóe» solo en voz), fichas de retratos Commons corregidas. Ensayo: sin bloqueos.

## 3er render (9-12-2026) — autorizado por Joaquín
- Motor: los clips reales (k='R') ya no pasan por tempo/trimv/stretch_pauses; el audio conserva la alineación con la boca (desfase ~0,4 s detectado en el clip de Sánchez 2024).
- Nuevo inciso «quién es quién» (Cerdán, Leire Díez «la fontanera», Dolset) con retratos; Sánchez sin presentación. Foto de Dolset aportada por Joaquín (licencia sin verificar: riesgo de publicación).
- Zooms de documentos más anchos (`ancho()`); etiqueta «Recreación» dentro de márgenes; rótulo «UN APODO» en el gancho.

## 4o render (9-12-2026)
- El 3er render salió con job.json sin regenerar (planos antiguos: sin «quién es quién», sin retrato de Dolset, zooms sin ensanchar). Solución: regenerar con `build.py render` antes de lanzar. Conservado: corrección de sincronía de clips reales (medida −0,02 s en los 9 clips).

## 5o render (10-12-2026)
- El 4o render salió con corrupción de vídeo localizada en ~140-150 s (planos 21-22: retrato de Leire + tarjeta «la fontanera»; 107 errores HEVC, parches grises). Se cambia la clave de esos planos (lt_at y subtítulo) para forzar su regeneración. El resto (sincronía −0,02 s, zooms anchos, Dolset, quién es quién) se mantiene.
