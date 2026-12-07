#!/usr/bin/env python3
"""Fase 4 · Revisión cruzada antes de publicar.

Con el render terminado, genera el material que revisan los tres roles
(fotogramas, transcripción con tiempos, pista de audio y comprobaciones de audio
y repeticiones) y, con --decide, aplica la regla de decisión a las firmas.

    python3 fabrica/revision_cruzada.py prepara out/<id>.mp4 out/edl.json [--paso 3] [--salida out/revision_cruzada]
    python3 fabrica/revision_cruzada.py decide  out/revision_cruzada/firmas.json [--licencias out/licencias_estado.txt]

Reglas (maestro 5.6): un solo CAMBIOS bloquea; máximo 2 rondas; tras la ronda 2,
un bloqueo DURO (licencia, veracidad, coherencia, créditos, declaración, repetición,
audio) impide publicar y se avisa; si solo quedan bloqueos BLANDOS (ritmo, relleno,
estética) se publica la mejor versión y se anota lo pendiente. `PUBLICAR: SÍ` de
licencias_estado.txt no se negocia nunca.
"""
import json, os, re, subprocess, sys

DUROS = {'licencia', 'veracidad', 'coherencia', 'creditos', 'declaracion', 'repeticion', 'audio', 'editorial'}  # editorial: docs/CARTA_EDITORIAL.md §5
BLANDOS = {'ritmo', 'relleno', 'estetica', 'humor', 'artefacto', 'otro'}
ROLES = ('rol1', 'rol2', 'rol3')
LUFS_OBJ, LUFS_TOL, PICO_MAX, SILENCIO_MAX = -16.0, 1.5, -1.0, 2.0


def sh(cmd, capture=False):
    r = subprocess.run(cmd, capture_output=capture, text=True)
    return (r.stdout or '') + (r.stderr or '') if capture else r.returncode


def mmss(t):
    t = max(0, int(round(t)))
    return f'{t // 60:02d}:{t % 60:02d}'


def duracion(mp4):
    out = sh(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', mp4], True)
    try: return float(out.strip().splitlines()[0])
    except Exception: return 0.0


def hojas(mp4, instantes, salida, prefijo, por_hoja=20):
    """Hojas de contacto de 5x4 fotogramas con su minuto:segundo."""
    from PIL import Image, ImageDraw, ImageFont
    os.makedirs(salida, exist_ok=True)
    try: F = ImageFont.truetype(os.path.join(os.path.dirname(__file__), 'fonts', 'corm600.ttf'), 22)
    except Exception: F = ImageFont.load_default()
    W, H, n = 384, 216, 0
    for k in range(0, len(instantes), por_hoja):
        lote = instantes[k:k + por_hoja]
        hoja = Image.new('RGB', (5 * (W + 8), ((len(lote) + 4) // 5) * (H + 8)), (12, 12, 12))
        d = ImageDraw.Draw(hoja)
        for j, t in enumerate(lote):
            tmp = os.path.join(salida, '_f.jpg')
            sh(['ffmpeg', '-loglevel', 'error', '-y', '-ss', f'{t:.2f}', '-i', mp4, '-frames:v', '1', '-vf', f'scale={W}:{H}', tmp])
            x, y = (j % 5) * (W + 8), (j // 5) * (H + 8)
            try: hoja.paste(Image.open(tmp), (x + 4, y + 4))
            except Exception: d.text((x + 20, y + 90), 'sin fotograma', font=F, fill=(255, 80, 80))
            d.rectangle((x + 4, y + 4, x + 84, y + 30), fill=(0, 0, 0)); d.text((x + 8, y + 5), mmss(t), font=F, fill=(240, 200, 120))
        hoja.save(os.path.join(salida, f'{prefijo}_{n:02d}.jpg'), quality=72); n += 1
    tmp = os.path.join(salida, '_f.jpg')
    if os.path.exists(tmp): os.remove(tmp)
    return n


def audio_informe(mp4, dur):
    avisos = []
    txt = sh(['ffmpeg', '-hide_banner', '-nostats', '-i', mp4, '-vn', '-af', 'ebur128=peak=true,silencedetect=n=-50dB:d=%s' % SILENCIO_MAX, '-f', 'null', '-'], True)
    li = re.findall(r'I:\s+(-?[\d.]+) LUFS', txt)
    pk = re.findall(r'Peak:\s+(-?[\d.]+) dBFS', txt)
    lufs = float(li[-1]) if li else None
    pico = float(pk[-1]) if pk else None
    sil = re.findall(r'silence_start: ([\d.]+)', txt)
    if lufs is None: avisos.append('No se pudo medir el volumen integrado.')
    elif abs(lufs - LUFS_OBJ) > LUFS_TOL: avisos.append(f'Volumen integrado {lufs:.1f} LUFS (objetivo {LUFS_OBJ:.0f} ±{LUFS_TOL}).')
    if pico is not None and pico > PICO_MAX: avisos.append(f'Pico {pico:.1f} dBFS por encima de {PICO_MAX:.1f}: posible saturación.')
    for s in sil: avisos.append(f'Silencio de más de {SILENCIO_MAX:.0f} s desde {mmss(float(s))}: ¿corte o hueco intencionado?')
    return lufs, pico, avisos


def repeticiones(edl):
    vistos, rep = {}, []
    for s in edl:
        sp = s['spec']
        for k in ('photo', 'commons', 'video', 'video_ia', 'img', 'ai'):
            v = sp.get(k)
            if isinstance(v, str) and v:
                if v in vistos and not sp.get('reuse'):
                    rep.append(f'{v} en #{vistos[v][0]} ({mmss(vistos[v][1])}) y #{s["n"]} ({mmss(s["t"])})')
                vistos.setdefault(v, (s['n'], s['t']))
    return rep


def prepara(mp4, edl_path, paso=3.0, salida='out/revision_cruzada'):
    edl = json.load(open(edl_path))
    os.makedirs(salida, exist_ok=True)
    dur = duracion(mp4) or (edl[-1]['t'] + edl[-1]['d'] if edl else 0)
    cadencia = [i * paso for i in range(int(dur // paso) + 1)]
    cambios = [min(s['t'] + 0.3, max(dur - 0.1, 0)) for s in edl]
    n1 = hojas(mp4, cadencia, salida, 'cadencia')
    n2 = hojas(mp4, cambios, salida, 'cambios')
    with open(os.path.join(salida, 'transcripcion.txt'), 'w', encoding='utf-8') as f:
        for s in edl:
            if s.get('heard'): f.write(f'{mmss(s["t"])}–{mmss(s["t"] + s["d"])} [#{s["n"]}] {s["heard"]}\n')
    sh(['ffmpeg', '-loglevel', 'error', '-y', '-i', mp4, '-vn', '-ac', '1', '-b:a', '64k', os.path.join(salida, 'audio.mp3')])
    lufs, pico, avisos_a = audio_informe(mp4, dur)
    rep = repeticiones(edl)
    with open(os.path.join(salida, 'comprobaciones.txt'), 'w', encoding='utf-8') as f:
        f.write(f'Duración: {mmss(dur)} · planos: {len(edl)}\n')
        f.write(f'Audio: {lufs} LUFS integrado · pico {pico} dBFS\n')
        f.write('\n'.join('AVISO ' + a for a in avisos_a) + ('\n' if avisos_a else 'Audio: sin avisos\n'))
        f.write('\n'.join('REPETIDO ' + r for r in rep) + ('\n' if rep else 'Repeticiones: ninguna\n'))
        mz = os.path.join(os.path.dirname(edl_path), 'mezcla.json')  # EJ18-D: ¿se oye la música?, ¿hay respiros?
        if os.path.exists(mz):
            m = json.load(open(mz)); f.write(f"Mezcla: música presente {m.get('musica_presente_pct')} % · bajo la voz {m.get('musica_bajo_voz_db')} dB · "
                                            f"en pausas {m.get('musica_en_pausas_db')} dB RMS · respiros {m.get('respiros')} ({m.get('respiros_s')} s)\n")
        f.write('Editorial (CARTA_EDITORIAL.md §4-5): pregunta del episodio, mejor argumento contrario, valoraciones reconocibles, contrafactuales anunciados.\n')
    if not os.path.exists(os.path.join(salida, 'firmas.json')):
        json.dump({'ronda': 1, **{r: {'estado': None, 'cambios': []} for r in ROLES}},
                  open(os.path.join(salida, 'firmas.json'), 'w'), ensure_ascii=False, indent=1)
    print(f'Material en {salida}: {n1} hojas de cadencia, {n2} hojas de cambios de plano, transcripción, audio.mp3 y comprobaciones.txt')
    for a in avisos_a + ['REPETIDO ' + r for r in rep]: print(' ', a)
    return avisos_a, rep


def decide(firmas_path, licencias='out/licencias_estado.txt'):
    F = json.load(open(firmas_path))
    ronda = int(F.get('ronda', 1))
    lic_no = os.path.exists(licencias) and 'PUBLICAR: SÍ' not in open(licencias, encoding='utf-8').read()
    pendientes = [r for r in ROLES if F[r].get('estado') not in ('APROBADO', 'CAMBIOS')]
    if pendientes:
        return 'INCOMPLETO', f'Faltan firmas de {", ".join(pendientes)}. Nadie aprueba su propio trabajo sin pasar por la fase.'
    atr = F.get('atribucion')
    if atr not in ('misma_instancia', 'segunda_instancia', 'persona'):
        return 'INCOMPLETO', 'Falta "atribucion" en firmas.json: misma_instancia | segunda_instancia | persona (quién revisó de verdad; EJ21).'
    nota = ' (revisión de UNA sola instancia con tres perspectivas: no es revisión independiente)' if atr == 'misma_instancia' else ''
    cambios = [(r, c) for r in ROLES for c in F[r].get('cambios', [])]
    if any(F[r]['estado'] == 'CAMBIOS' for r in ROLES) and not cambios:
        return 'INCOMPLETO', 'Un rol marca CAMBIOS sin lista numerada (minuto + problema + arreglo).'
    if lic_no:
        return 'NO PUBLICAR', f'{licencias} no dice PUBLICAR: SÍ. Se corrigen los bloqueos y se relanza.'
    if all(F[r]['estado'] == 'APROBADO' for r in ROLES):
        return 'PUBLICAR', 'Los tres roles aprueban: pasar a thumb.py y publish.py.' + nota
    duros = [(r, c) for r, c in cambios if c.get('tipo', 'otro') in DUROS]
    if ronda < 2:
        return 'CORREGIR', f'Ronda {ronda}: corrige solo lo señalado ({len(cambios)} cambios), vuelve a renderizar y repite la revisión (ronda {ronda + 1}).'
    if duros:
        return 'NO PUBLICAR', 'Tras 2 rondas sigue habiendo bloqueo duro: ' + '; '.join(f'{r} {c.get("t", "?")} {c.get("problema", "")}' for r, c in duros) + '. Avisar a Joaquin con el motivo.'
    return 'PUBLICAR MEJOR VERSIÓN', 'Tras 2 rondas solo quedan bloqueos blandos: publicar la mejor versión y anotar lo pendiente: ' + '; '.join(f'{r} {c.get("t", "?")} {c.get("problema", "")}' for r, c in cambios)


if __name__ == '__main__':
    a = sys.argv[1:]
    if len(a) >= 3 and a[0] == 'prepara':
        paso = float(a[a.index('--paso') + 1]) if '--paso' in a else 3.0
        sal = a[a.index('--salida') + 1] if '--salida' in a else 'out/revision_cruzada'
        prepara(a[1], a[2], paso, sal)
    elif len(a) >= 2 and a[0] == 'decide':
        lic = a[a.index('--licencias') + 1] if '--licencias' in a else 'out/licencias_estado.txt'
        veredicto, motivo = decide(a[1], lic)
        print(f'{veredicto}: {motivo}')
        sys.exit(0 if veredicto.startswith('PUBLICAR') else 1)
    else:
        sys.exit(__doc__)
