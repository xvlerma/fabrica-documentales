# Cierre de EJ18-D · informe ejecutivo

6-12-2026 · Fase 0 del Roadmap Maestro v3.1. Sin créditos nuevos, sin publicar, sin nuevo documental ni render.
Detalle técnico completo: `docs/historial/INFORME_EJ18D.md`.

## Mejoras incorporadas
- **Ritmo:** respiros sin voz, pausas por unidad, pausas naturales sin comprimir, voz partida sin regenerarla y `lead`
  (imagen y música antes de la voz dentro de la misma unidad), para que un título siga en pantalla mientras se dice.
- **Corregido en origen tras tu visionado:** mostrar la misma pregunta o el mismo rótulo en dos planos seguidos ahora
  **bloquea** el render. El motor también **avisa** si un título desaparece y la voz lo repite al momento. El documento
  histórico ocupa ahora la pantalla, con sombra, acercamiento al detalle y pie con título y fuente. La comparativa está
  rediseñada. La ficha de contexto siempre lleva la etiqueta de procedencia.
- **Música y sonido:** la música baja bajo la voz y sube en las pausas; se elige el punto de entrada de cada pista; se
  nivelan las pistas con mucho rango; hay ambientes y efectos, cada uno con su ficha; el motor genera un informe de mezcla
  y `escucha.py` mide cada pista.
- **Grafismo:** aperturas `capitulo`, `ficha_ctx`, mapa de simultaneidad y distancia, `doc` a pantalla completa y `versus`.
- **Operación:** carta editorial, ensayo local antes de Actions, receta de continuidad, investigación de red por Actions
  y revisión de dirección de arte por composición.

## Capacidades verificadas
- Probadas con evidencia (muestra renderizada y aprobada por ti): ritmo, respiros, música dinámica, ambientes, efectos,
  `capitulo`, `ficha_ctx`, mapa, documento y licencias (`PUBLICAR: SÍ`).
- Probadas sin render (no lo autorizaste): `lead`, el bloqueo de la pregunta repetida (prueba unitaria y ensayo de la
  muestra corregida), el aviso de título repetido (detectó también «Noviembre de 1933» y quedó corregido) y el nuevo
  diseño de `doc` y `versus` (fotogramas de prueba).
- Disponibles en el flujo normal: `ensayo.py` avisa si un job no tiene ducking ni respiros, y el ensayo del documental
  original lo detecta.

## Decisiones vocales y musicales
- **Voz:** ElevenLabs sigue siendo el proveedor principal, con Pepe García de narrador y otras voces de la cuenta para
  lecturas dramatizadas, documentos y registros distintos. Piper queda **descartado** en el catálogo; MiniMax queda como
  **candidato** a una evaluación futura. No se ha cambiado nada del sistema de voces.
- **Música:** Albéniz («Leyenda», «Rondeña») y Granados («Intermezzo» de Goyescas) quedan en el repositorio con su ficha,
  disponibles para la colección histórica española cuando la narrativa lo pida. Las capacidades de música y sonido se
  conservan; los efectos se seguirán valorando en producciones reales.

## Regresión
- Batería local: 22/23 pasan, 0 bloqueantes. El único aviso (R17, URLs temporales en jobs antiguos) ya existía antes.
- Compatibilidad:
  - Los montajes ya entregados (ej12b, ej13b, leyenda_negra, octubre1934) dan 0 repeticiones con la regla nueva.
  - Todas las tarjetas de todos los jobs siguen existiendo.
  - El ensayo de «Octubre de 1934» con el motor nuevo reproduce sus 148 planos.
- Regresión en GitHub sobre main (ejecución 47658506974): batería 22/23, 0 bloqueantes; integración con casting real de
  `ej15c`: I01-I05 pasan (mismo número de planos, anclas a ≤0,15 s de la referencia, revisión global OK).

## Commit definitivo de producción
Fusión `8167023` y el commit de este informe encima; el último commit de `main` está copiado en la rama `produccion-ej18d`.

## Procedimiento de recuperación
La rama `produccion-pre-ej18d` (`376b476`) es la producción anterior. Para volver a ella: `git revert -m 1 8167023` (y del commit del informe) en
main, o reconstruir main desde esa rama. Los cambios del motor son opcionales por job: los documentales antiguos se
montan igual.

## Mejoras pendientes de evolución continua
- Retratos y archivo: entrada por flujo de archivo con ficha (prensa histórica de la BNE y Memòria Digital de Catalunya).
- Metraje de 1934: sigue sin fuente segura.
- Más composiciones: cronologías, paneles, mapas animados con capas y motion graphics; `parallax.py` está sin estrenar.
- Validar en un episodio real: carta editorial, `lead`, el nuevo `doc` y `versus`, y los efectos.
- MiniMax: evaluación aislada cuando se decida.

## Dictamen
**La Fase 0 puede cerrarse.** Las deficiencias de «Octubre de 1934» tienen causa identificada, corrección en origen y
evidencia; la muestra fue aprobada por el creador y la versión está integrada en producción con recuperación garantizada.
La siguiente ejecución es la Fase 1 del Roadmap Maestro v3.1.
