# ESTADO EJ18-B · Octubre de 1934
Registro persistente. Se actualiza en cada avance. Si la sesión se interrumpe, se retoma desde «Siguiente acción».

## Continuidad (Dirección de Ingeniería, Rendimiento y Procesos)
- Claude solo trabaja mientras su turno está abierto. Al cerrarlo no queda nada en marcha (los procesos de fondo se detienen en pocos minutos). Antes se decía «sigo trabajando» y era falso.
- Solución aplicada: 1) no cerrar el turno mientras queden tareas autorizadas; 2) vigilante `send_later` que reactiva esta misma sesión si el turno se corta (interrupción, límite de contexto) y se renueva en cada despertar; 3) este archivo como estado recuperable; 4) los workflows de Actions se esperan con `poll.py` dentro del turno.
- No se crea ningún agente, módulo ni workflow nuevo para esto.

## Completado
- Guion v3 verificado (verificacion.md); 106 párrafos, 24 unidades de locución.
- Archivo con licencia revisada: 5 imágenes (NAC ×2, Mundo Gráfico ×3). Descartada «Tropas norteafricanas en Gijón».
- IA: validación 5/5 (tras corregir tricornio y vehículos) + tanda de 38 → 36 utilizables (2 recortadas, 2 en cuarentena). Weave: 90 créditos.
- Biblia visual (docs/BIBLIA_VISUAL_octubre1934.md), build.py y job.json (118 planos, 0 repeticiones consecutivas).
- Locución completa con Pepe García, una sola toma: 24 voces, 14.742 créditos de ElevenLabs, 15,3 min. MP3 versionados en voces/.

## Pendiente (en orden)
1. Casting (fabrica, etapa cast) → revisión: revision.py, coherencia.py, licencias.py, todas las hojas cast_NN.jpg.
2. Correcciones del casting.
3. Pre-vuelo y UN render (stage render).
4. Sincronía (todas las sincronia_NN.jpg), control del máster e informe con métricas. Sin publicar.

## En ejecución
- Workflow fabrica (casting) lanzado automáticamente por el workflow voces.

## Bloqueos reales
- Ninguno. Margen de voz para correcciones: ≈6.800 créditos.

## Siguiente acción
- Esperar el casting y revisar las hojas cast_NN.jpg.
