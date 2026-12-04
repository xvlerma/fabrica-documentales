# REANUDAR — Hernán Cortés (leer primero tras compactación o reinicio)
Estado vivo: `ESTADO_PRODUCCION.json` / `CHECKLIST_MAESTRA.md` (`python3 fabrica/estado.py ver jobs/cortes`). Presupuesto: `PRESUPUESTO.json`. Incidencias: `INCIDENCIAS_VISUALES.json` + `registro_incidencias.jsonl`.
Reglas: CLAUDE.md (orden lineal, tolerancia cero a anacronismos, línea editorial, carpeta local `C:\Users\verge\Desktop\CLAUDE\DocuVox\Hernan Cortés`, Chrome externo salvo Canva).

## Autorizaciones vigentes (4-12-2026)
Mandato total: generar/regenerar imágenes, usar créditos de las suscripciones actuales (sin nuevas suscripciones ni cargos extra), scripts, Actions, commits (sin credenciales ni URLs firmadas), render, miniaturas, Shorts, publicar en YouTube/TikTok/iVoox/Spotify sin pedir confirmación rutinaria.

## Siguiente paso exacto
1. F03: enriquecer `docs/BIBLIA_VISUAL_cortes.md` (catálogo vestuario/armas/arquitectura/anacronismos).
2. F05/F06: reescribir prompts con descripciones POSITIVAS específicas (morrión, coraza, arcabuz, ballesta, ichcahuipilli, macuahuitl, chimalli, tlahuiztli, penacho; Tenochtitlan de piedra y estuco) y validar 5 escenas difíciles (2 créditos) en Weave (pestaña del flujo `qIaC1fDPYQKzyOEPzyQquJ`, iterator a 5 ítems). Si Flux Fast falla de forma sistemática en soldados/guerreros → modelo superior dentro de las suscripciones actuales.
3. F07/F08: tandas escalonadas solo tras validar; descarga con ZIP en página (`descargar_weave.js`) → Descargas → traspaso → `importar.py` → hojas → `cuarentena.py` para lo rechazado.
4. Resto de fases en orden (ver checklist). Nada se marca 'validada' sin evidencia.

## Límites técnicos reales (no prometer lo imposible)
- La sesión de Cowork solo trabaja mientras responde; los procesos en segundo plano se paran poco después. Weave/Flux, ElevenLabs y las plataformas requieren sesiones del Chrome del usuario: GitHub Actions NO puede usarlas (no hay credenciales en el repo, y no deben ponerse).
- Delegable a ejecutores persistentes (Actions/Python): render con ffmpeg, validaciones (`revision.py`, `puertas.py`, `licencias.py`), recorte de Shorts, hojas de contacto, comprobaciones de hashes. Pendiente de implementar en F27 (`.github/workflows/`), verificando permisos reales.
- Pasos que pueden exigir al usuario: casilla de términos de iVoox, autenticaciones o diálogos del sistema. Se registran como 'bloqueada' y se sigue con lo demás.

## Declaración de IA (nota)
CLAUDE.md exige declaración veraz. La orden «YouTube: IA NO» choca con eso: el documental usa imágenes y voz sintéticas de escenas históricas realistas, por lo que en el formulario de contenido alterado/sintético de YouTube se declarará según la verdad, salvo que el creador confirme que no procede. Registrar en el historial.

## Incidente de seguridad
`jobs/cortes/weave_urls.json` (URLs firmadas de Weave, caducan ~10-12-2026) estuvo versionado en commits antiguos. Ya sacado del seguimiento y en .gitignore; el historial lo conserva hasta que caduquen. No reescribir historia sin orden del creador.

## Estado 2026-12-04 (tras tanda 11)
- Imagenes IA COMPLETAS: pendientes_ai.txt vacio, auditor_visual verificar OK (F07-F09 validadas). Saldo Weave ~993 (1017 - 24 de prueba de clip).
- F10 clips (23): prueba con Weave "Wan Video" (24 cr, 832x480, id jI2d0iV6d31kakRAx1XV, entrada image=URL raw de ai_free + prompt) funciona, pero (a) baja resolucion, (b) la shell NO alcanza blobs.figma.com (403) y (c) la descarga por Chrome (a.click con blob) del mp4 NO llega a Descargas (si funciono con el zip de imagenes). Veo 3.1 = 90 cr c/u (23 = 2070, no cabe). Opciones: Hailuo/PixVerse/Dreamina/Kling en el Chrome externo (sesiones de suscripcion) con su boton de descarga; o investigar por que falla la descarga del blob mp4.
- Lo demas sigue pendiente: F11 mapas, F12 licencias, F13 locucion, F14 musica, casting, revision, render unico, publicacion.
