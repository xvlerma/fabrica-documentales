# ESTADO EJ18-B · Octubre de 1934
Registro persistente. Se actualiza en cada avance. Si la sesión se interrumpe, se retoma desde «Siguiente acción».

## Continuidad (Dirección de Ingeniería, Rendimiento y Procesos)
- Claude solo trabaja mientras su turno está abierto. Al cerrarlo no queda nada en marcha (los procesos de fondo se detienen en pocos minutos). Antes se decía «sigo trabajando» y era falso.
- Solución aplicada: 1) no cerrar el turno mientras queden tareas autorizadas; 2) vigilante `send_later` que reactiva esta misma sesión si el turno se corta (interrupción, límite de contexto) y se renueva en cada despertar; 3) este archivo como estado recuperable; 4) los workflows de Actions se esperan con `poll.py` dentro del turno.
- No se crea ningún agente, módulo ni workflow nuevo para esto.

## Completado
- Preproducción EJ18-A (plan, informe, muestra de diseño).
- Muestra de voz: Pepe García aprobada (`voz_plan.json`).
- Guion v2 corregido (`guion.md`, ≈11,6k caracteres); verificación (`verificacion.md`).
- Inventario Commons: 164 entradas (`archivo/inventario.json`).
- Archivo revisado (5): NAC detenidos, NAC Brañosera, Mundo Gráfico 02/05/06 (PD-anon-80).
- Descartada: «Tropas norteafricanas en Gijón» (procedencia insuficiente).

## Pendiente (en orden)
1. ✔ Guion v3 (≈14,4k caracteres, ≈17 min con pausas y música); solo queda cotejar el rótulo de Batet.
2. Archivo: AFCEC Barcelona (comprobar el acontecimiento), Daily Worker, Leviatán y otras fuentes con licencia.
3. Plan audiovisual por escena y prompts 6C.
4. 5 escenas IA de validación (Weave Flux Fast), QC y tanda de 40-60 imágenes.
5. Mapas corregidos y tarjetas (Design System).
6. Música (Mixkit o Scott Buckley) y diseño sonoro.
7. Locución completa con Pepe García, de una sola pasada.
8. Montaje, revisión, coherencia, licencias, pre-vuelo y hojas cast.
9. UN render, sincronía, control del máster e informe con métricas. Sin publicar.

## En ejecución
- (ninguna operación de fondo)

## Bloqueos reales
- Ninguno. Límite conocido: presupuesto de voz ≈21,6k caracteres.

## Siguiente acción
- Plan audiovisual por escena (plan_av.md) y prompts de las 5 escenas IA de validación.
