# EJ19 · Reedición de «Octubre de 1934» · informe

6-12-2026 · validación final de la subfase 0.11. Mismo guion y misma locución (Pepe García), realización nueva con las
capacidades de EJ18-D. Un único render adicional, con el motivo autorizado en `permitir_rerender`. Sin publicar.
Coste: **0 €**, 0 créditos de imagen, 0 caracteres de voz.

## Entrega
- Máster: `octubre1934.mp4`, **20:16**, 1920×1080 HEVC + AAC, 108 MB. Ejecución 47667086487: «ENTREGA VÁLIDA» con
  SHA-256 `9b17110a…`. Está en la rama `out-octubre1934`.
- Máster original intacto en la rama `out-octubre1934-original-ej18b` (18:39). La realización anterior sigue en
  `jobs/octubre1934/build_ej18b.py`.
- Capítulos para YouTube (`capitulos.txt`): 0:00 Introducción · 1:02 El partido que ganó y no gobernó · 3:41 La línea roja
  · 5:54 Madrid y Barcelona · 8:44 La Alianza Obrera · 12:04 Las tropas de África · 16:19 Castigo y política · 18:34 Lo que
  dicen los documentos.

## Comparación objetiva (los dos másteres medidos con el mismo método)

| | Original (EJ18-B) | EJ19 |
|---|---|---|
| Duración | 18:39 | 20:16 (+8,7 %) |
| Sonoridad / rango / pico | −16,0 LUFS / LRA 3,9 / ≈ −1,8 dBTP | −16,0 LUFS / LRA 4,1 / −1,4 dBTP |
| Música | nivel fijo, unos 17 dB por debajo de la voz | presente el 97 % del tiempo, unos 10 dB por debajo de la voz; sube en pausas |
| Nivel de los huecos entre frases | −17,5 dB respecto a la mediana | −15,0 dB (la música llena las pausas) |
| Pausas | comprimidas (factor 0,45) | naturales + 95 tramos por párrafo con pausas diseñadas; 9 espacios sin voz (28,6 s) |
| Música | 4 pistas de Mixkit | tema de colección (Albéniz), capítulos (Granados), tensión (Albéniz, Rondeña) y 2 de Mixkit para la acción y la represión |
| Efectos y ambientes | 0 | 9 efectos y 4 ambientes, todos con ficha |
| Aperturas de capítulo | 0 | 8 (prólogo + 7 capítulos), con el título en pantalla mientras la voz arranca |
| Fichas sobre fondo negro | 24 | 8 |
| Personajes sobre imagen de contexto | 0 | 10 (todas con etiqueta de procedencia) |
| Documentos a pantalla completa | 5 (en media pantalla) | 7 |
| Comparativas | 3 sin contenido, 2 con los colores políticos invertidos | 4 con argumentos y colores correctos |
| Mapas | 8 | 9 (anillos de simultaneidad, distancia y ruta Gijón-Oviedo) |
| Planos | 148 | 146 |

## Mejoras aplicadas
- **Ritmo:**
  - `fabrica/cortes.py` (nuevo) parte cada locución por párrafos en su silencio real, sin regenerar voz: 76 de 82 fronteras
    cortadas; en las otras 6 no había silencio claro y no se cortó.
  - Las pausas varían según la intención: 2,2 s tras la cita de Companys y tras la muerte de Sirval, 2,5 s tras Madariaga
    y 2,6 s tras la pregunta final.
- **Transiciones:** prólogo con fecha («Barcelona · 6 de octubre de 1934») y siete capítulos con número, título y dato de
  situación sobre imágenes del episodio. El capítulo 3 abre sobre la foto real del blindado en Barcelona.
- **Personajes:** Gil-Robles, Lerroux, Alcalá-Zamora, Largo Caballero, Companys, Dencàs, Batet, Doval, Sirval y López Ochoa
  aparecen sobre imágenes de contexto, todas etiquetadas («Recreación · …» o «Archivo · …»). Hidalgo y Franco, y Gil-Robles
  y Franco en 1935, pasan a paneles. La ficha de Belarmino Tomás sigue tipográfica a propósito: el único contexto
  disponible muestra a un hombre en un balcón y podría tomarse por su retrato.
- **Documentos:** *Ahora*, *Mundo Gráfico*, *Daily Worker* y la nueva foto de archivo se presentan a pantalla completa, con
  acercamiento y pie con fuente.
- **Sonido:**
  - Multitud en la plaza de Sant Jaume y murmullo en la proclamación.
  - Disparos lejanos en los asaltos de Asturias; explosiones en la artillería ante la Generalitat, la dinamita de Oviedo,
    el bombardeo y la Cámara Santa.
  - Imprenta en las dos apariciones de *Ahora* y río de montaña en el respiro tras la primera pregunta.
- **Lecciones del prólogo aplicadas:** la pregunta sale una sola vez cada vez que suena; los títulos siguen en pantalla
  mientras la voz arranca; ningún tramo de voz queda sin plano propio (si quedara, el motor pondría una tarjeta del canal);
  los planos largos de tarjetas se partieron con material existente.

## Recursos adicionales
- Fotografía de archivo nueva: auto blindado del Ejército en Barcelona, 14-10-1934 (Centre Excursionista de Catalunya, vía
  Commons, dominio público), con ficha en `archivo/img/`.
- Música de la colección: Albéniz «Leyenda» y «Rondeña», y el «Intermezzo» de Goyescas de Granados. Efectos de Freesound
  CC0. Todo ya estaba en el repositorio desde EJ18-D.
- **Propuesta de gasto no ejecutada** (por si la quieres para una próxima versión): 4 imágenes nuevas (Ministerio de la Guerra
  con Hidalgo, Parlament de Catalunya, columnas saliendo de Gijón y el pasillo de interrogatorios con mesa) a 2 créditos de
  Weave cada una, **8 créditos en total**. No las he generado: con el material existente la realización se sostiene.

## Controles técnicos y editoriales
- Ensayo local: limpio (auditoría completa: repeticiones, usos por recurso, huecos y planos cortos o largos).
- Casting en GitHub (ejecución 47666099272): revisé las 12 hojas y cambié 1 plano (ruinas de Oviedo en vez de repetir el
  asalto al cuartel).
- Revisión global en el render: OK, 146 planos, 74 tarjetas revisadas, 0 insuficientes y 5 avisos provisionales de
  legibilidad, que no bloquean. Rótulos: 1 mostrado con evidencia, 0 retirados.
- Revisé las 12 hojas de sincronía tras el render: cada plano enseña lo que se oye.
- Licencias: `PUBLICAR: SÍ` (modo seguro). Créditos públicos: no hace falta atribución.
- Rigor: el texto narrado no ha cambiado. Los textos nuevos en pantalla salen del guion verificado: subtítulos de capítulo,
  argumentos de las comparativas y pies de los documentos.
- Mezcla: técnica correcta. La valoración artística queda pendiente de tu escucha.

## Costes y tiempos
0 € · 0 créditos · 0 caracteres. GitHub Actions: 1 casting y 1 render (4 partes en paralelo + montaje). La ejecución duró
alrededor de 1 h 20 min, de la que el render ocupó unos 40 min.

## Limitaciones pendientes
- **Mapas de Asturias:** a esa escala, la costa sale como una silueta plana. Hace falta una base cartográfica con más detalle;
  es la primera mejora de mapas que propongo.
- **Duración de planos:** quedan 22 planos de más de 12 s, casi todos tarjetas con animación progresiva, citas largas y
  fichas de historiadores.
- **Mundo Gráfico 02:** la página completa sigue mostrando el pequeño retrato de un diputado de la época, que ya estaba
  en el máster original.
- **Archivo real:** sigue siendo escaso y no hay metraje en vídeo de 1934 con licencia segura.
- **Escucha:** la naturalidad de las pausas por párrafo y la mezcla con la música clásica requieren tu escucha.
