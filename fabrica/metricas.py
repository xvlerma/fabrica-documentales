#!/usr/bin/env python3
"""Métricas de calidad, coste, tokens y rendimiento por episodio (EJ17). Una línea JSON por episodio en docs/metricas/historial.jsonl.

    python3 fabrica/metricas.py registra jobs/<id> [--out jobs/<id>/out] [--mp4 ruta] [--creditos N] [--tokens N] [--minutos "casting=3,render=9"] [--notas "..."]
    python3 fabrica/metricas.py audio <mp4|wav>          # comprobación TÉCNICA de audio (la valoración artística requiere escucha)
    python3 fabrica/metricas.py resumen                  # tabla de todos los episodios registrados

Qué se mide solo (código): duración, planos, reparto de pantalla, indicadores de la revisión, caché de planos (reutilizados/regenerados), licencias, entrega (bytes, SHA),
sonoridad/pico/silencios del máster. Qué NO puede medir el código y se anota (`--creditos`, `--tokens`, `--minutos`): créditos de generación gastados, tokens de la sesión
(los estima el agente con el uso que ve; se marca `estimado`), minutos de cada fase (de la API de Actions). Nada de eso se inventa: si falta, queda null."""
import json, os, re, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
SALIDA = os.path.join(os.path.dirname(HERE), 'docs', 'metricas', 'historial.jsonl')
LUFS_OK = (-18.0, -14.0); PICO_MAX = -1.0     # referencia técnica (YouTube normaliza a −14 LUFS; pauta del canal −16 ± 2); sin valoración artística


def audio(path):
    """Sonoridad integrada (LUFS), rango (LRA), pico real (dBTP) y silencios largos (>2 s) con ffmpeg. Devuelve dict + veredicto técnico."""
    p = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', path, '-af', 'ebur128=peak=true,silencedetect=n=-45dB:d=2', '-f', 'null', '-'], capture_output=True, text=True).stderr
    def last(rx):
        m = re.findall(rx, p); return float(m[-1]) if m else None
    d = dict(lufs=last(r'\n\s*I:\s+(-?[\d.]+) LUFS'), lra=last(r'LRA:\s+(-?[\d.]+) LU'), pico_dbtp=last(r'Peak:\s+(-?[\d.]+) dBFS'), silencios_largos=len(re.findall(r'silence_end', p)))
    ok = d['lufs'] is not None and LUFS_OK[0] <= d['lufs'] <= LUFS_OK[1] and (d['pico_dbtp'] is None or d['pico_dbtp'] <= PICO_MAX)
    d['tecnico'] = 'OK' if ok else 'REVISAR'; d['nota'] = 'comprobación técnica; voz, música y mezcla se valoran escuchando'
    return d


def _j(p):
    try: return json.load(open(p, encoding='utf-8'))
    except Exception: return None


def registra(job, out=None, mp4=None, creditos=None, tokens=None, minutos=None, notas=None):
    import revision
    out = out or f'{job}/out'; jid = os.path.basename(job.rstrip('/')); R = {'id': jid, 'fecha': time.strftime('%Y-%m-%dT%H:%M:%S')}
    e = f'{out}/edl.json'
    if os.path.exists(e):
        acc, tot = revision.analiza(e); E = _j(e)
        R.update(duracion_s=round(tot, 1), planos=len(E), reparto={k: round(acc[k] / tot, 3) for k in ('tarjetas', 'citas', 'archivo', 'movimiento', 'metraje', 'grafismo')}, marcas=acc['marca'])
    rg = _j(f'{out}/revision_global.json')
    if rg: R['revision'] = dict(resultado=rg.get('resultado'), indicadores=len(rg.get('indicadores') or []), fallos=len(rg.get('fallos') or []))
    c = _j(f'{out}/cache_planos.json')
    if c: R['cache_planos'] = dict(reutilizados=len(c.get('reutilizados', [])), regenerados=len(c.get('regenerados', [])))
    try: R['licencias'] = open(f'{out}/licencias_estado.txt', encoding='utf-8').readline().strip()
    except OSError: pass
    en = _j(f'{out}/entrega.json')
    if en: R['entrega'] = dict(estado=en.get('estado'), bytes=en.get('bytes'), sha256=(en.get('sha256') or '')[:16])
    if mp4 and os.path.exists(mp4): R['audio'] = audio(mp4)
    R['costes'] = dict(creditos=creditos, tokens=tokens, tokens_estimado=tokens is not None, minutos_por_fase=dict(kv.split('=') for kv in minutos.split(',')) if minutos else None)
    if notas: R['notas'] = notas
    os.makedirs(os.path.dirname(SALIDA), exist_ok=True); open(SALIDA, 'a', encoding='utf-8').write(json.dumps(R, ensure_ascii=False) + '\n'); return R


def main():
    a = sys.argv[1:]
    if not a: sys.exit(__doc__)
    def flag(n, conv=str):
        if n in a: i = a.index(n); v = conv(a[i + 1]); del a[i:i + 2]; return v
    if a[0] == 'audio': print(json.dumps(audio(a[1]), ensure_ascii=False, indent=1))
    elif a[0] == 'registra':
        o, m, cr, tk, mi, no = flag('--out'), flag('--mp4'), flag('--creditos', float), flag('--tokens', int), flag('--minutos'), flag('--notas')
        print(json.dumps(registra(a[1].rstrip('/'), o, m, cr, tk, mi, no), ensure_ascii=False, indent=1))
    elif a[0] == 'resumen':
        for l in open(SALIDA, encoding='utf-8'):
            r = json.loads(l); print(f"{r['id']:16} {r.get('duracion_s', '?')}s planos={r.get('planos', '?')} mov={r.get('reparto', {}).get('movimiento', '?')} caché={r.get('cache_planos')} licencias={r.get('licencias')} créditos={r['costes']['creditos']} tokens≈{r['costes']['tokens']}")
    else: sys.exit(__doc__)


if __name__ == '__main__': main()
