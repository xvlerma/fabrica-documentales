#!/usr/bin/env python3
"""Mete en el job las ilustraciones generadas fuera de la fábrica.

Para la pasada de navegador: cuando un proveedor con API se queda sin cuota,
las claves que falten se generan en una web (Leonardo, Ideogram, lo que sea),
se descargan y se dejan en una carpeta. Este script las normaliza al estilo
y tamaño del job y las registra, igual que si las hubiera hecho la API.

Uso:
    python3 fabrica/ingesta.py jobs/<id> <carpeta> [--fuente leonardo] [--mover]

El nombre del archivo manda: `u90_1.png` entra como la clave u90_1. Vale
cualquier sufijo detrás de la clave (`u90_1 (3).png`, `u90_1_v2.jpg`).

Escribe jobs/<id>/ai_fuentes.json (clave -> proveedor) para la ficha de
licencias, y deja en pendientes_ai.txt lo que siga faltando.
"""
import json, os, re, shutil, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import estilo

EXT = ('.png', '.jpg', '.jpeg', '.webp')
EXT_V = ('.mp4', '.webm', '.mov', '.m4v')


def main():
    job = sys.argv[1].rstrip('/')
    carpeta = sys.argv[2]
    fuente = sys.argv[sys.argv.index('--fuente') + 1] if '--fuente' in sys.argv else 'ia'
    mover = '--mover' in sys.argv

    rp = os.path.join(job, 'recursos.json')
    R = json.load(open(rp))
    ai = R.setdefault('ai', {})
    P = json.load(open(os.path.join(job, 'aprompts.json')))
    mp = os.path.join(job, 'aprompts_manual.json')
    if os.path.exists(mp): P.update(json.load(open(mp)))

    fp = os.path.join(job, 'ai_fuentes.json')
    F = json.load(open(fp)) if os.path.exists(fp) else {}
    os.makedirs(os.path.join(job, 'ai_free'), exist_ok=True)

    hechas, saltadas = 0, []
    for nom in sorted(os.listdir(carpeta)):
        if not nom.lower().endswith(EXT + EXT_V): continue
        es_video = nom.lower().endswith(EXT_V)
        m = re.match(r'(u\d+_\d+)', nom)
        if not m:
            saltadas.append((nom, 'el nombre no empieza por una clave uNN_N')); continue
        key = m.group(1)
        if key not in P:
            saltadas.append((nom, f'{key} no es una clave de este job')); continue
        src = os.path.join(carpeta, nom)
        if es_video:  # clip de la pasada de navegador
            os.makedirs(os.path.join(job, 'video_ia'), exist_ok=True)
            out = os.path.join(job, 'video_ia', key + '.mp4')
            try:
                estilo.normaliza_video(src, out)
            except Exception as e:
                saltadas.append((nom, f'no se pudo convertir: {e}')); continue
            R.setdefault('video_ia', {})[key] = out.replace(os.sep, '/')
            F[key] = fuente; hechas += 1
            print(f'OK  {key} (clip) <- {nom}')
            if mover: os.remove(src)
            continue
        out = os.path.join(job, 'ai_free', key + '.jpg')
        # El original se guarda tal cual, con sus metadatos de procedencia (C2PA de Canva, por ejemplo):
        # algunos proveedores prohíben quitarlos. La copia de trabajo recortada es otra cosa.
        os.makedirs(os.path.join(job, 'ai_src'), exist_ok=True)
        shutil.copy2(src, os.path.join(job, 'ai_src', key + os.path.splitext(nom)[1].lower()))
        try:
            dims = estilo.normaliza(src, out)
        except Exception as e:
            saltadas.append((nom, f'no se pudo leer: {e}')); continue
        ai[key] = out.replace(os.sep, '/')
        F[key] = fuente
        hechas += 1
        print(f'OK  {key} <- {nom} ({dims[0]}x{dims[1]} -> {estilo.W}x{estilo.H})')
        if mover: os.remove(os.path.join(carpeta, nom))

    json.dump(R, open(rp, 'w'), ensure_ascii=False, indent=1)
    json.dump(F, open(fp, 'w'), ensure_ascii=False, indent=1)
    falt = [k for k in P if k not in ai]
    open(os.path.join(job, 'pendientes_ai.txt'), 'w').write('\n'.join(falt) + ('\n' if falt else ''))
    vp = os.path.join(job, 'video_planos.json')
    if os.path.exists(vp):
        PV = json.load(open(vp)); hechosv = R.get('video_ia', {})
        fv = [k for k in PV if k not in hechosv]
        open(os.path.join(job, 'pendientes_video.txt'), 'w').write('\n'.join(fv) + ('\n' if fv else ''))

    for nom, por in saltadas: print(f'SALTADA {nom}: {por}')
    print(f'\nregistradas {hechas}; pendientes {len(falt)}')
    if falt: print('faltan:', ' '.join(falt))


if __name__ == '__main__':
    main()
