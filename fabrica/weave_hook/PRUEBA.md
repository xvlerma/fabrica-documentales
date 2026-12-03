# Prueba hook Weave (4-12-2026)
Estado: hook escrito y probado en local (stdin simulado). En la sesión cloud ACTUAL no se ejecutó
(`~/.docuvox_weave/` no se creó tras 3 llamadas a weave_run_model; la salida llegó sin compactar).
Causa probable: los hooks se cargan al iniciar la sesión; `.claude/settings.json` se creó con la sesión ya abierta.
Pendiente: reiniciar la sesión y consultar estos run ids con weave_get_model_run_output:
076e9aef (u38_0), 3fbb5d68 (u38_1), ca01f07c (u38_2), 42fa748b (u39_0). Ya pagados (1,6 créditos en total).
Manifiesto privado: ~/.docuvox_weave/ (fuera del repo). NO subir URLs firmadas.
