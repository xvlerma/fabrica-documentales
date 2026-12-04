---
name: weave-compact
description: Compacta las respuestas de Weave (weave_run_model y weave_get_model_run_output) para ahorrar tokens; guarda las URLs firmadas en un manifiesto privado fuera del repositorio. Invocar antes de generar imágenes con Weave.
hooks:
  PostToolUse:
    - matcher: "mcp__Figma__weave_run_model|mcp__Figma__weave_get_model_run_output"
      hooks:
        - type: command
          command: "python3 /home/claude/fabrica-documentales/fabrica/weave_hook/hook.py"
---
# weave-compact
Mientras esta skill está activa, las respuestas de Weave se sustituyen por una línea por id (escena, id corto, estado).
Las URLs firmadas completas quedan en `~/.docuvox_weave/manifest.json` (permisos 600, fuera del repo). No subir a GitHub.
