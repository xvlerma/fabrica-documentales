# Fábrica de documentales DocuVox

- **Lee `docs/PRODUCCION.md` antes de empezar un episodio.** Son las puertas de producción, en orden, cada una con su criterio. Ninguna se salta, tampoco si piden prisa.

- Para lanzar un episodio de principio a fin con los tres roles (estratega, guion y retención, producción): prompt de la sección 5.5 de `docs/DOCUMENTO_MAESTRO.md`.
- **Antes de publicar, Fase 4 (revisión cruzada):** `fabrica/revision_cruzada.py prepara out/<id>.mp4 out/edl.json`; los tres roles firman su área; un CAMBIOS bloquea; máximo 2 rondas; `decide` da el veredicto (maestro 5.6).
- Recursos, licencias y créditos: sigue `docs/RECURSOS.md` (lista master). El control está en `fabrica/licencias.py`.
- Modo seguro activado por defecto: no uses fuentes vetadas (Pexels, Coverr, Jamendo, BBC SFX, Pixabay Music, Openverse/ccMixter, música de Internet Archive, Biblioteca de YouTube estándar, licencias NC/ND, y SA en música o en la miniatura). Marca `"revisado": true` solo tras comprobar de verdad la ficha.
- Al preparar un job: elige la música primero (Mixkit Music por defecto; Scott Buckley si hace falta tono cinematográfico) y da a cada recurso manual su `"fuente"`.
- Antes de publicar un episodio: `out/licencias_estado.txt` debe decir `PUBLICAR: SÍ`. Si dice `NO`, corrige los bloqueos y relanza; no publiques.
- Pega `out/creditos_publicos.txt` en la descripción de YouTube y de iVoox. Si existe `out/locucion_cierre.txt`, esa línea va locutada al cierre de la versión de iVoox.
- Los créditos públicos nunca mencionan voces sintéticas ni ElevenLabs.
- CC BY-SA está permitido en imagen y vídeo con crédito (19-11-2026), no en música ni en la miniatura.
- Coherencia imagen-locución: cada plano debe enseñar lo que dice la frase. Después del casting ejecuta `fabrica/coherencia.py` y revisa TODAS las hojas `cast_NN.jpg`. Lo que no tenga material coherente pasa a imagen IA (escenas, sin caras reconocibles) o a mapa/tarjeta (datos y cifras). Nunca relleno genérico ni rótulo de lugar sobre algo que no es ese lugar.
- Tras el render, revisa todas las `sincronia_NN.jpg`: si hay planos que no encajan con la frase, corrige y vuelve a renderizar antes de publicar.
- Navegador: usa SIEMPRE el Chrome externo para las plataformas de IA (Leonardo, Ideogram, Flow, Kling, Dreamina, PixVerse, Grok, Higgsfield, TikTok...). Ahí están las sesiones. El navegador interno de Claude solo para Canva y poco más.
- Destinos de publicación: YouTube, Shorts, TikTok, iVoox y Spotify.
- El documento maestro vigente es `docs/DOCUMENTO_MAESTRO.md` (v20). `docs/PRODUCCION.md` son sus puertas ejecutables.
- Cada job lleva `"perfil"`: `archivo` (historia convencional), `contrafactual` («¿y si…?», donde la mitad del metraje no tiene archivo posible) o `mixto`. El perfil decide el reparto de pantalla exigible.
- ANTES de renderizar ejecuta `fabrica/revision.py jobs/<id> out/edl.json`. Si sale con código 1, NO renderices: corrige el guion visual y relanza el casting. Mínimos: archivo real ≥12 %, material en movimiento ≥25 %, grafismo de datos ≥5 %; máximos: texto sobre fondo ≤30 %, tarjetas de cita ≤10 %, un rótulo de marca cada 7 min como mucho.
