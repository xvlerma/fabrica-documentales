#!/usr/bin/env python3
"""Estilo visual único de las ilustraciones IA de un documental.

Una sola fuente de verdad para TODAS las plataformas: la API de la fábrica,
una web manejada a mano y cualquier proveedor que se añada después. Si cada
sitio recibe el mismo sufijo de estilo y el resultado se normaliza al mismo
tamaño, los planos encajan entre sí aunque vengan de generadores distintos.

- `W, H`       tamaño final de toda ilustración (16:9).
- `SUFIJO`     lo que se añade al prompt en cualquier plataforma.
- `prompt()`   prompt completo listo para pegar o enviar.
- `normaliza()` recorta a 16:9 y reescala a W x H.

El estilo de un job puede sobreescribirse con jobs/<id>/estilo.json:
    {"sufijo": "...", "epoca": "..."}
"""
import io, json, os

from PIL import Image

W, H = 1344, 768

EPOCA = ('Vintage 1940s-1950s era, no modern objects or vehicles.')

SUFIJO = (' Hand-painted gouache and ink illustration, visible brushwork and paper texture, '
          'flat matte colours, cinematic wide 16:9 composition. ' + EPOCA + ' '
          'Absolutely no text, no letters, no numbers, no signs, no posters, no writing anywhere. '
          'No recognizable faces (figures only from behind or far away).')


def carga(job):
    """Devuelve el sufijo de estilo del job (el general si no tiene propio)."""
    p = os.path.join(job, 'estilo.json')
    if os.path.exists(p):
        return json.load(open(p)).get('sufijo') or SUFIJO
    return SUFIJO


def prompt(base, job=None):
    """Prompt completo. `base` es la descripción visual de la escena."""
    suf = carga(job) if job else SUFIJO
    base = base.rstrip()
    if base.endswith('.'): base = base[:-1]
    return base + '.' + suf


def normaliza(raw_o_ruta, out):
    """Recorta al centro en 16:9 y guarda a W x H. Acepta bytes o una ruta.

    Toda imagen entra por aquí, venga de donde venga, para que no se mezclen
    tamaños ni proporciones en el montaje.
    """
    src = io.BytesIO(raw_o_ruta) if isinstance(raw_o_ruta, (bytes, bytearray)) else raw_o_ruta
    im = Image.open(src).convert('RGB')
    w, h = im.size
    tw, th = w, int(round(w * H / W))
    if th > h:
        th = h; tw = int(round(h * W / H))
    x, y = (w - tw) // 2, (h - th) // 2
    im.crop((x, y, x + tw, y + th)).resize((W, H), Image.LANCZOS).save(out, quality=94)
    return (w, h)


# ---------------------------------------------------------------- vídeo
# Formato de salida de todo clip generado, venga del proveedor que venga.
# Coincide con el del montaje (engine.py: 1920x1080 a 25 fps) para que un clip
# entre en la línea de tiempo sin recodificar dos veces.
VW, VH, VFPS = 1920, 1080, 25
VDUR_MAX = 6.5  # ningún plano del documental pasa de aquí

# Sufijo de movimiento. El estilo visual NO se pide por texto: viene del
# fotograma de arranque, que es una ilustración nuestra ya aprobada. Al prompt
# solo se le pide el movimiento, que es lo único que el modelo tiene que inventar.
SUFIJO_VIDEO = (' Slow, subtle, documentary camera movement only. Keep the original art style, '
                'palette and composition of the first frame unchanged. No new objects appear, '
                'no text, no letters, no numbers, no faces becoming recognizable.')


def prompt_video(movimiento, job=None):
    """Prompt de clip. `movimiento` describe solo la cámara o el elemento que se mueve."""
    m = movimiento.rstrip().rstrip('.')
    return m + '.' + SUFIJO_VIDEO


def normaliza_video(entrada, salida, dur=None):
    """Deja cualquier clip en VW x VH, VFPS, recortado a 16:9 y a VDUR_MAX como mucho.

    El equivalente de normaliza() para vídeo: da igual que el proveedor devuelva
    720p vertical de 10 segundos, sale siempre igual.
    """
    import subprocess
    d = min(float(dur or VDUR_MAX), VDUR_MAX)
    vf = (f'scale={VW}:{VH}:force_original_aspect_ratio=increase,'
          f'crop={VW}:{VH},fps={VFPS},format=yuv420p')
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', entrada, '-t', f'{d:.2f}',
                    '-vf', vf, '-c:v', 'libx264', '-preset', 'medium', '-crf', '23',
                    '-map_metadata', '-1', '-an', salida], check=True)
    return salida
