#!/usr/bin/env python3
"""Shorts verticales a partir del documental YA renderizado (0 renders nuevos, 0 voces nuevas).

Uso: python3 fabrica/shorts.py jobs/<id> [--dir out] [--solo id1,id2]
Entrada: jobs/<id>/shorts.json (tramos en segundos del documental, gancho, cierre_q, textos)
Salida por Short: out/shorts/<id>_yt.mp4 (con logo y «documental completo en el canal»)
                  out/shorts/<id>_tt.mp4 (sin logo ni la palabra YouTube; cierre «busca/sigue DocuVox»)
                  out/shorts/fichas.md y shorts_meta.json (títulos, descripciones, riesgos)
Reglas (docs/SHORTS.md): cortes en frases completas (se ajustan a las marcas del .srt), primer
fotograma con gancho (sin fundido desde negro), subtítulos grandes en zona segura, cierre con pregunta.
"""
import json, re, subprocess, sys, os, argparse

W, H = 1080, 1920
YEL = '00F2FF'  # ASS usa BGR: F2FF00 -> 00F2FF
FONT_DIR = os.path.join(os.path.dirname(__file__), '..', 'assets', 'brand')
LOGO = os.path.join(FONT_DIR, 'DocuVox_Logo_Horizontal_Amarillo-Blanco.png')


def ts(t):
    h, m, s = int(t // 3600), int(t % 3600 // 60), t % 60
    return f'{h}:{m:02d}:{s:05.2f}'


def leer_srt(p):
    out = []
    for b in open(p, encoding='utf8').read().strip().split('\n\n'):
        l = b.split('\n')
        m = re.findall(r'(\d+):(\d+):(\d+),(\d+)', l[1])
        a, z = [int(x[0]) * 3600 + int(x[1]) * 60 + int(x[2]) + int(x[3]) / 1000 for x in m]
        out.append((a, z, ' '.join(l[2:]).strip()))
    return out


def ajusta(cues, s, e):
    """Ajusta el tramo a cue completos: inicio en el cue más cercano a s, fin en el más cercano a e."""
    ini = min(cues, key=lambda c: abs(c[0] - s))[0]
    fin = min(cues, key=lambda c: abs(c[1] - e))[1]
    return ini, fin + 0.15


def ass(cues_rel, dur, gancho, cierre, tt, q):
    esc = lambda t: t.replace('\n', '\\N')
    hd = ('[Script Info]\nScriptType: v4.00+\nPlayResX: %d\nPlayResY: %d\nWrapStyle: 0\n\n[V4+ Styles]\n'
          'Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding\n'
          'Style: Sub,Barlow Condensed Black,96,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,0,0,0,0,100,100,0,0,1,7,2,2,70,70,%d,1\n'
          'Style: Hook,Barlow Condensed Black,92,&H00000000,&H00000000,&H%s,&H%s,0,0,0,0,100,100,0,0,3,20,0,8,70,70,330,1\n'
          'Style: Close,Barlow Condensed Black,84,&H00000000,&H00000000,&H%s,&H%s,0,0,0,0,100,100,0,0,3,20,0,8,70,70,330,1\n'
          '\n[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n') % (W, H, 440, YEL, YEL, YEL, YEL)
    ev = []
    fin_hook = min(5.0, dur * 0.18)
    ev.append(f'Dialogue: 0,{ts(0)},{ts(fin_hook)},Hook,,0,0,0,,{esc(gancho)}')
    t0 = max(dur - 6.0, fin_hook + 1)
    ev.append(f'Dialogue: 0,{ts(t0)},{ts(dur)},Close,,0,0,0,,{esc(q)}\\N{esc(cierre)}')
    for a, z, t in cues_rel:
        ev.append(f'Dialogue: 1,{ts(a)},{ts(z)},Sub,,0,0,0,,{esc(t.upper())}')
    return hd + '\n'.join(ev) + '\n'


def construye(spec, short, outdir, version, cues):
    tt = version == 'tt'
    tr = [ajusta(cues, a, b) for a, b in short['tramos']]
    dur = sum(z - a for a, z in tr)
    rel, off = [], 0.0
    for a, z in tr:
        for ca, cz, t in cues:
            if ca >= a - 0.01 and cz <= z + 0.2:
                rel.append((ca - a + off, min(cz - a + off, off + z - a), t))
        off += z - a
    cierre = 'SÍGUEME · BUSCA DOCUVOX' if tt else 'DOCUMENTAL COMPLETO EN EL CANAL'
    assf = f'{outdir}/{short["id"]}_{version}.ass'
    open(assf, 'w', encoding='utf8').write(ass(rel, dur, short['gancho'], cierre, tt, short['cierre_q']))
    # 1) cortar cada tramo con búsqueda rápida (sin decodificar todo el documental)
    parts = []
    for i, (a, z) in enumerate(tr):
        pf = f'{outdir}/_{short["id"]}_{i}.mp4'
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', f'{a:.3f}', '-i', spec['doc'], '-t', f'{z - a:.3f}',
                        '-vf', 'scale=1080:-2,fps=30', '-af', f'afade=t=in:d=0.03,afade=t=out:st={z - a - 0.05:.3f}:d=0.05',
                        '-c:v', 'libx264', '-preset', 'ultrafast', '-crf', '16', '-c:a', 'aac', '-b:a', '192k', pf], check=True)
        parts.append(pf)
    lst = f'{outdir}/_{short["id"]}.txt'
    open(lst, 'w').write(''.join(f"file '{os.path.abspath(p)}'\n" for p in parts))
    cat = f'{outdir}/_{short["id"]}_cat.mp4'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', cat], check=True)
    # 2) vertical: fondo = el propio plano desenfocado y oscurecido; primer plano 16:9 a ancho completo
    f = [f'[0:v]split[b][p];[b]scale=270:480:force_original_aspect_ratio=increase,crop=270:480,boxblur=12:3,eq=brightness=-0.25,scale={W}:{H}[bg];'
         f'[p]scale={W}:-2[fg];[bg][fg]overlay=0:(H-h)/2-80[o1]']
    last = 'o1'
    f.append('[1:v]scale=420:-1[lg];[o1][lg]overlay=(W-w)/2:150[o2]')  # logo propio en ambas versiones
    last = 'o2'
    f.append(f'[{last}]ass={assf}:fontsdir={FONT_DIR}[vout]')
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-i', cat, '-i', LOGO]
    cmd += ['-filter_complex', ';'.join(f), '-map', '[vout]', '-map', '0:a', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '24',
            '-pix_fmt', 'yuv420p', '-r', '30', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', f'{outdir}/{short["id"]}_{version}.mp4']
    subprocess.run(cmd, check=True)
    if tt:  # copia ligera 720p (<3,8 MB) para subir con file_upload
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{outdir}/{short["id"]}_tt.mp4', '-vf', 'scale=720:-2', '-c:v', 'libx264', '-preset', 'veryfast', '-b:v', '520k', '-maxrate', '600k', '-bufsize', '1200k', '-c:a', 'aac', '-b:a', '64k', '-ac', '1', '-movflags', '+faststart', f'{outdir}/{short["id"]}_tt_720.mp4'], check=True)
    for p in parts + [lst, cat]:
        os.remove(p)
    return dur


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('job'); ap.add_argument('--dir', default='out'); ap.add_argument('--solo', default='')
    a = ap.parse_args()
    spec = json.load(open(f'{a.job}/shorts.json'))
    base = os.path.dirname(os.path.abspath(a.job.rstrip('/')))
    root = os.path.dirname(base)
    for k in ('doc', 'srt'):
        if not os.path.isabs(spec[k]) and not os.path.exists(spec[k]):
            spec[k] = os.path.join(a.dir, os.path.basename(spec[k]))
    cues = leer_srt(spec['srt'])
    od = f'{a.dir}/shorts'; os.makedirs(od, exist_ok=True)
    solo = set(filter(None, a.solo.split(',')))
    meta, md = [], ['# Fichas de Shorts\n']
    for s in spec['shorts']:
        if solo and s['id'] not in solo:
            continue
        d = None
        for v in ('yt', 'tt'):
            d = construye(spec, s, od, v, cues)
        print(f'{s["id"]}: {d:.1f}s')
        desc = f'{s["gancho"].capitalize()}\n\nDocumental completo: {spec["url"]}\n\n' + spec.get('hashtags', '#Historia #Documental #shorts')
        meta.append({'id': s['id'], 'titulo': s['yt_titulo'], 'descripcion_yt': desc, 'texto_tiktok': s['tt_texto'], 'duracion': round(d, 1)})
        md.append(f'## {s["id"]} ({d:.0f} s)\n- Gancho: {s["gancho"]}\n- Cierre: {s["cierre_q"]}\n- Título YT: {s["yt_titulo"]}\n- TikTok: {s["tt_texto"]}\n- Riesgos: {s["riesgos"]}\n')
    json.dump(meta, open(f'{od}/shorts_meta.json', 'w'), ensure_ascii=False, indent=1)
    open(f'{od}/fichas.md', 'w', encoding='utf8').write('\n'.join(md))


if __name__ == '__main__':
    main()
