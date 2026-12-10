# checas_madrid · historial

- 10-12-2026 17:35Z · Render 1 (run 48606058284): 12,4 min, licencias PUBLICAR: SÍ. Al abrir las hojas de sincronía se detecta que del segundo 8,9 al 12,9 el vídeo está corrupto (45 paquetes HEVC con NAL inválidos, imagen gris). El fallo está dentro del plano 0, que el motor marcó como «reutilizado: clave idéntica» de la caché (restore-keys).
- 10-12-2026 · Segundo render autorizado con motivo (`permitir_rerender`): se invalida la caché de planos (cambia CODIGO_RENDER) para regenerar todos los planos. Sin cambios de montaje ni de recursos; la huella de revisión se mantiene.
- Lección: comprobar la decodificación completa del MP4 (`ffmpeg -v error -i x.mp4 -f null -`) antes de dar un render por bueno; las hojas de sincronía deben salir de fotogramas del vídeo final, no del casting.
