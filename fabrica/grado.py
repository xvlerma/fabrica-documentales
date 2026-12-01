#!/usr/bin/env python3
"""Grado de color único para todo el episodio.

El problema: un documental junta archivo real en blanco y negro, ilustración
gouache, clips de IA de varias plataformas y tarjetas de datos. Si cada cosa
entra con el color de su origen, el resultado parece un collage. Con un grado
común parece una obra. Es lo que más separa «documental» de «vídeo con fotos»,
y no cuesta ni un crédito: son filtros en el render.

DOS PALETAS, que son las del plan de animación:
  calida  ocre y sepia  -> la España real, lo que pasó
  fria    azul y grafito -> la España que pudo ser, lo que no pasó

El espectador aprende el código en el primer minuto sin que nadie se lo explique.
Mezclar fuentes deja de ser un riesgo y pasa a ser gramática.

Uso:
    python3 fabrica/grado.py entrada.mp4 salida.mp4 --paleta calida
    python3 fabrica/grado.py foto.jpg salida.jpg --paleta fria
"""
import os, subprocess, sys

# curves: desplaza los canales. eq: contraste y saturación. unsharp: micro-nitidez.
# Valores suaves a propósito: un grado que se nota es un grado mal puesto.
PALETAS = {
    # Mano media: suficiente para teñir un archivo en blanco y negro y que case
    # con una ilustración gouache, sin virar lo que ya viene en su paleta.
    'calida': ('curves=r=0/0.06 0.5/0.60 1/1:'
               'g=0/0.03 0.5/0.50 1/0.97:'
               'b=0/0.00 0.5/0.38 1/0.88,'
               'eq=contrast=1.10:saturation=0.90:gamma=1.02'),
    'fria':   ('curves=r=0/0.00 0.5/0.39 1/0.88:'
               'g=0/0.02 0.5/0.48 1/0.96:'
               'b=0/0.07 0.5/0.61 1/1,'
               'eq=contrast=1.12:saturation=0.86:gamma=0.98'),
    'neutro': 'eq=contrast=1.03:saturation=0.97',
}
# Grano fino y viñeteado leve: pegan entre sí materiales de origen distinto,
# porque les dan una textura común que ninguno tenía.
UNIFICA = 'noise=alls=4:allf=t+u,vignette=PI/5'


def filtro(paleta, unificar=True):
    f = PALETAS.get(paleta, PALETAS['neutro'])
    return f + (',' + UNIFICA if unificar else '')


def aplica(entrada, salida, paleta='neutro', unificar=True):
    es_video = os.path.splitext(entrada)[1].lower() in ('.mp4', '.mov', '.webm', '.mkv')
    vf = filtro(paleta, unificar and es_video)   # el grano solo en vídeo
    cmd = ['ffmpeg', '-loglevel', 'error', '-y', '-i', entrada, '-vf', vf]
    if es_video:
        cmd += ['-c:v', 'libx264', '-preset', 'medium', '-crf', '23',
                '-map_metadata', '-1', '-c:a', 'copy']
    else:
        cmd += ['-q:v', '2']
    cmd.append(salida)
    subprocess.run(cmd, check=True)
    return salida


def paleta_de(clase_o_intencion):
    """La paleta sale de la clase del plano que decidió el router."""
    return 'fria' if clase_o_intencion in ('ia', 'datos') else 'calida'


def main():
    ent, sal = sys.argv[1], sys.argv[2]
    pal = sys.argv[sys.argv.index('--paleta') + 1] if '--paleta' in sys.argv else 'neutro'
    aplica(ent, sal, pal, '--sin-grano' not in sys.argv)
    print(f'{ent} -> {sal} ({pal})')


if __name__ == '__main__':
    main()
