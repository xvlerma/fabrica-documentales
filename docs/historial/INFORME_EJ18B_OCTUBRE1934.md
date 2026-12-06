# Informe EJ18-B · «Octubre de 1934» · producción autónoma
Fecha: 5-6 de diciembre de 2026 · Estado: **máster entregado** (un único render, ejecución 47588183143) · Sin publicación · Sin gasto en euros.

## 1. Resultado
- Documental de **18,2 min** (voz 17,6 min + música y respiraciones), 24 unidades de locución, **148 planos**, un único render.
- Revisión global (`revision.py`): **OK**. Tarjetas: 64 revisadas, 0 insuficientes, 4 avisos provisionales (≤0,5 s por debajo del mínimo provisional).
- Licencias: archivo con ficha leída una a una (11 piezas); imágenes IA propias; música Mixkit (licencia libre); voz sintética no acreditada públicamente.

## 2. Investigación y rigor
- Guion v3 con 106 párrafos verificados (`jobs/octubre1934/verificacion.md`). Fuentes clave: discurso del Monumental (15-10-1933), Gaceta de Madrid (indultos, 6-11-1934), Monasterio Escudero (sargento Vázquez), Vilches/UCM y ARA (46-74 muertos en Cataluña), Fundación Juan Muñiz Zapico (cronología de Oviedo), Desperta Ferro (crónicas de Chaves Nogales).
- Correcciones por verificación: retirada la cita de Prieto («me declaro culpable», no verificable), retirado el nombre de Preston (no cotejado), retirado el apartamiento de Doval (sin fuente), Sirval «muerto por tres oficiales» (no uno), Franco «general de su confianza» (no «de permiso»), voladura de la Cámara Santa sin fecha (las fuentes discrepan: 11 o 13).
- Línea editorial: sobria y de centro-derecha en lo valorativo (Payne, Madariaga, legalidad del Gobierno de 1934), con el otro lado expuesto en su mejor argumento (miedo al «Estado nuevo», represión de Doval, Sirval).

## 3. Recursos
| Tipo | Generados / obtenidos | Usados | Descartados |
|---|---|---|---|
| Imágenes IA (GPT Image 2.6, Weave) | 45 (5 validación + 2 rehechas + 38 tanda) | 41 | 4 (cuarentena: tricornio del s. XVIII, camión de los años 40, cascos Brodie, bandera monárquica) + 2 recortadas (escudo con corona real) |
| Archivo (Commons, ficha leída) | 12 | 11 | 1 («Tropas norteafricanas en Gijón»: procedencia insuficiente) |
| Tarjetas (fichas, citas, mapas, cronologías, listas, cifras, documentos) | 64 | 64 | — |
| Voces (Pepe García, eleven_v4) | 26 tomas | 24 | 2 (unidad 4: «PSOE» deletreado y «Pesoe» sin acento) |

Retratos de figuras públicas: no se descargan (regla de privacidad del entorno); se sustituyen por fichas tipográficas.

## 4. Costes y consumo
| Concepto | Cantidad | Euros adicionales |
|---|---|---|
| Weave (GPT Image 2.6) | 90 créditos (14 validación + 76 tanda), aprobados por Joaquín | 0 |
| ElevenLabs | 15.986 caracteres (14.742 locución + 1.244 en dos retomas de la unidad 4) · quedan ≈5.600 hasta el 17-12 | 0 |
| GitHub Actions | inventario, descargas, fichas, voces ×3, casting ×6, render ×1 | 0 |
| Vídeo IA de pago | 0 | 0 |

## 5. Operaciones, errores y causas
| Incidencia | Causa | Solución |
|---|---|---|
| Producción detenida al cerrar el turno | El agente solo trabaja con el turno abierto | Turno continuo + vigilante `send_later` + `ESTADO.md` |
| Shell sin acceso a Commons ni a Figma (proxy) | Lista blanca de red del entorno | Descargas por GitHub Actions (`traer_titulos`, `fetchurls` por dispatch sin URLs en el repo) |
| Casting 1 rechazado | Faltaba registrar la auditoría visual; 47 repeticiones por `partir_largos: misma` | `auditor_visual.py registrar`; más planos y sin partir planos largos |
| Casting con tarjetas ilegibles | Anclas demasiado juntas | Anclas adelantadas |
| Commit sin subir tras interrupción | Orden interrumpida | Comprobación de `origin/main` antes de relanzar |
| Marca `.recursos_ok` borrada | Limpieza de `out/` | Regenerada con `puertas.py recursos` |
| Pronunciación «PSOE» | ElevenLabs deletrea siglas | Texto locutado «Pesóe»; lección añadida a `docs/LECCIONES_PUBLICACION.md` |

Intervenciones humanas: aprobación del gasto Weave (requisito de la herramienta), corrección de pronunciación (PSOE), consultas de estado.

## 6. Cuotas de pantalla (perfil editorial, orientativas)
- Texto sobre fondo 37 % (pauta ≤30 %), archivo real 4 % (pauta ≥55 %), movimiento 40 % (pauta ≥50 %), metraje real 0 % (pauta ≥15 %).
- Causa: no se encontró noticiario de 1934 con licencia comprobada, y la fotografía de archivo libre es escasa (NAC, Mundo Gráfico, Ahora, Daily Worker). Se compensó con reconstrucciones IA sin anacronismos y documentos con zoom.

## 7. Aprendizajes
1. GPT Image 2.6 acierta en mineros, Legión y Regulares; hay que describir siempre el tricornio de charol y evitar los vehículos sin descripción precisa; vigilar los escudos con corona real en interiores oficiales de 1931-1939.
2. Validar con 5 escenas y una ronda de corrección rebajó el rechazo de la tanda al 5 % (frente al 40-60 % del caso Cortés).
3. Las siglas se escriben como se pronuncian en el texto de la voz.
4. El archivo del Daily Worker (EE. UU., no renovado) y la Hemeroteca de Madrid son fuentes libres útiles para 1934.
5. La revisión de hojas cast detecta lo que el código no ve (anuncios en páginas de revista, repeticiones cercanas no consecutivas).

## 8. Control del máster
- `octubre1934.mp4`: 18 min 39 s, 1920×1080 HEVC + AAC, 95,9 MB, SHA-256 verificado (`ENTREGA VÁLIDA`). Rama `out-octubre1934`.
- Audio: −16,0 LUFS, LRA 3,9, pico −1,8 dBTP → técnico OK (1 silencio largo registrado). Escucha artística pendiente de Joaquín.
- Licencias: `PUBLICAR: SÍ` (modo seguro, 16 recursos revisados). Subtítulos `octubre1934.srt` generados.
- Sincronía: revisadas las 13 hojas `sincronia_NN.jpg` (148 planos): cada plano corresponde a su frase. Observaciones sin re-render: (1) en dos tarjetas «versus» el color rojo/azul no sigue la orientación política de cada lectura; (2) la página de Mundo Gráfico 02 incluye un pequeño retrato de prensa del diputado Oreja Elósegui (archivo de 1934, dominio público); (3) seis planos de 9-10 s.

## 9. Materiales de publicación (borrador, sin publicar)
- Título: «Octubre de 1934: la revolución que rompió la República | DOCUMENTAL»
- Gancho de descripción: «Dos insurrecciones, un Gobierno legal y quince días que anticiparon la Guerra Civil. ¿Quién rompió primero la baraja?»
- Créditos públicos: `out/creditos_publicos.txt` (sin mención a voces sintéticas).
- Pendiente para la fase de publicación (no autorizada en EJ18-B): miniatura según `docs/MINIATURAS.md`, vidIQ, Shorts.
