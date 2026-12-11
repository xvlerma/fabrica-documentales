"""Fábrica de documentales: del manifiesto (job.json) al MP4 final.
# caché de planos invalidada el 10-12-2026 (plano reutilizado corrupto en checas_madrid; ver docs/historial/CHECAS_MADRID.md)
Uso: python fabrica/engine.py jobs/<id>"""
import copy
import os, sys, json, glob, math, random, re, subprocess, shutil, traceback, hashlib, threading, time
from concurrent.futures import ThreadPoolExecutor
import numpy as np, librosa, soundfile as sf
from PIL import Image, ImageFilter, ImageEnhance
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import puertas as PU, sources as SRC, cards as CARDS, parallax as PX, align as AL, licencias as LIC, recordatorio as REC

SR, FPS, W, H = 44100, 25, 1920, 1080
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOG = []
def log(*a):
    s = ' '.join(str(x) for x in a); print(s, flush=True); LOG.append(s)

def sh(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode: raise RuntimeError(' '.join(cmd[:6]) + ' :: ' + r.stderr[-600:])
    return r.stdout

def _ficha_local(rel, credits):
    """EJ20: un archivo de imagen del repositorio con su ficha al lado (<archivo>.json: title, credit, license, page, fuente,
    revisado) entra en licencias y créditos igual que uno de Commons. Sin ficha no se registra (lo vigila licencias/ensayo)."""
    if str(rel).startswith('http'): return
    p = rel if os.path.isabs(rel) else os.path.join(ROOT, rel)
    f = os.path.splitext(p)[0] + '.json'
    if os.path.exists(f):
        c = json.load(open(f)); c.setdefault('id', rel); c.setdefault('url', rel); credits.append(('archivo', c))

def fetch(path_or_url, ext=None):
    if path_or_url.startswith('http'): return SRC.download(path_or_url, ext)
    p = path_or_url if os.path.isabs(path_or_url) else os.path.join(ROOT, path_or_url)
    return p

# ================= AUDIO =================
def load(path):
    y, _ = librosa.load(path, sr=SR, mono=False)
    if y.ndim == 1: y = np.stack([y, y])
    return y.astype(np.float32)
def rms_db(y): return 20 * np.log10(np.sqrt(np.mean(y ** 2)) + 1e-9)
def gain_to(y, db): return y * 10 ** ((db - rms_db(y)) / 20)
def fade(y, fi, fo):
    y = y.copy(); n = y.shape[1]; a = min(n, int(fi * SR)); b = min(n, int(fo * SR))
    if a: y[:, :a] *= np.linspace(0, 1, a)
    if b: y[:, n - b:] *= np.linspace(1, 0, b)
    return y
def trimv(y):
    _, (s, e) = librosa.effects.trim(y.mean(0), top_db=42)
    return y[:, max(0, s - int(.08 * SR)):min(y.shape[1], e + int(.15 * SR))]
PAUSE = dict(k=0.65, cap=0.75)
def stretch_pauses(y):
    if PAUSE['k'] <= 0: return y
    iv = librosa.effects.split(y.mean(0), top_db=38, frame_length=2048, hop_length=256); parts = []; prev = 0
    for a, b in iv:
        g = (a - prev) / SR; parts.append(y[:, prev:a])
        if prev > 0 and g >= 0.22: parts.append(np.zeros((2, int(min(PAUSE['cap'], g * PAUSE['k']) * SR)), y.dtype))
        parts.append(y[:, a:b]); prev = b
    parts.append(y[:, prev:]); return np.concatenate(parts, 1)
def loop_to(y, n, xf=2.0):
    out = y.copy(); x = int(xf * SR)
    while out.shape[1] < n:
        out = np.concatenate([out[:, :-x], out[:, -x:] * np.linspace(1, 0, x) + y[:, :x] * np.linspace(0, 1, x), y[:, x:]], 1)
    return out[:, :n]
def tempo(path, factor):
    if abs(factor - 1) < 1e-3: return path
    out = path + f'.t{factor}.wav'
    if not os.path.exists(out): sh(['ffmpeg', '-loglevel', 'error', '-y', '-i', path, '-af', f'atempo={factor}', '-ar', str(SR), out])
    return out

def sfx_file(q, credits):
    if q.startswith('http') or q.startswith('assets/') or q.startswith('jobs/'):
        p = fetch(q)
        if os.path.exists(p + '.json'):  # EJ18-D: efecto permanente en el repo con su ficha al lado (<archivo>.json)
            c = json.load(open(p + '.json')); c.setdefault('id', q); c.setdefault('url', q); credits.append(('sonido', c))
        return p
    c = SRC.freesound(q)
    if not c: raise RuntimeError(f'sin efecto para "{q}"')
    c = c[0]; credits.append(('sonido', c)); return SRC.download(c['url'], '.mp3')

MUSIC_PATHS = {}
def music_file(v, credits, name=''):
    """Pista de música: URL o ruta, {"url", "credit", "license", "page"}, {"incompetech": "Título"},
    {"mixkit": url, "title"}, {"buckley": url, "title"}, {"url", "fuente": "<fuente de licencias.py>", "title"}
    o {"search": "...", "src": "archive,commons,openverse,freesound", "pick": n}."""
    if isinstance(v, str):
        p = fetch(v, '.mp3')
        if 'elevenlabs' not in v:  # pista sin ficha: el control de licencias la marca (usa la forma {"url", "fuente"})
            credits.append(('música', dict(id=v, url=v, page=v, credit='', license='' if v.startswith('http') else 'pista local sin ficha')))
    elif 'mixkit' in v or 'buckley' in v or ('url' in v and v.get('fuente')):
        c = SRC.mixkit_music(v['mixkit'], v.get('title', '')) if 'mixkit' in v else SRC.buckley(v['buckley'], v.get('title', '')) if 'buckley' in v else SRC.manual(v, 'audio')
        if v.get('page'): c['page'] = v['page']
        credits.append(('música', c)); p = fetch(c['url'], '.mp3')
    elif 'incompetech' in v: c = SRC.incompetech(v['incompetech']); credits.append(('música', c)); p = SRC.download(c['url'], '.mp3')
    elif 'search' in v:
        cs = SRC.music_search(v['search'], v.get('src', 'mixkit,commons,freesound' if SRC.SEGURO else 'mixkit,archive,commons,openverse,freesound'), n=8)
        cs = [c for c in cs if not c.get('dur') or c['dur'] >= v.get('min_secs', 50)] or cs
        if not cs: raise LookupError(f'sin música libre para "{v["search"]}"')
        c = cs[min(v.get('pick', 0), len(cs) - 1)]; credits.append(('música', c)); p = SRC.download(c['url'], os.path.splitext(c['url'].split('?')[0])[1] or '.mp3')
    else:
        p = fetch(v['url'], '.mp3')
        if 'elevenlabs' not in v['url']:
            credits.append(('música', dict(id=v['url'], url=v['url'], title=v.get('title', ''), credit=v.get('credit', ''), license=v.get('license', ''), page=v.get('page', v['url']))))
    if v.__class__ is dict and v.get('start'):  # recorte de una pieza larga (segundos)
        q = p + f'.{v["start"]}_{v.get("secs", 0)}.wav'
        if not os.path.exists(q): sh(['ffmpeg', '-loglevel', 'error', '-y', '-ss', str(v['start']), *(['-t', str(v['secs'])] if v.get('secs') else []), '-i', p, '-ar', str(SR), q])
        p = q
    MUSIC_PATHS[name] = p; return p

def build_audio(job, U):
    """Coloca voces, interludios, camas y efectos. Devuelve timeline de unidades y lista de eventos de audio."""
    A = job.get('audio', {}); credits = []
    PAUSE.update(k=A.get('pause_stretch', 0.65), cap=A.get('pause_cap', 0.75)); GAP_N = A.get('gap_n', 1.6); GAP_Q = A.get('gap_q', 1.1)
    VOICE = A.get('voice_db', -20); BED = A.get('bed_db', {'tension': -35, 'batalla': -31, 'noche': -37}); INTER = A.get('inter_db', -23)
    def ld(k, v):
        try: return load(music_file(v, credits, k))
        except Exception as e:
            if job.get('stage') != 'cast': raise
            log(f'  aviso música {k}: {e} (silencio en el casting)'); return np.zeros((2, SR * 90), np.float32)
    music = {k: ld(k, v) for k, v in job['music'].items()}
    beds = {k: ld(k, v) for k, v in job.get('beds', {}).items()}; beds.update({k: v for k, v in music.items() if k not in beds})
    events, tl, bedspans = [], [], []; VY = {}
    def voice(u):
        if not u.get('url'):  # casting sin voz todavía: silencio estimado por longitud del texto
            return np.zeros((2, int(SR * max(2, len(re.sub(r'\[[^\]]*\]', '', u.get('text', ''))) / 14.5))), np.float32) + 1e-6, False
        src = fetch(u['url'], '.mp3')
        if u.get('clip'):  # v3.1: voz empaquetada en un solo archivo; cada unidad es un tramo [inicio, duración]
            a_, d_ = u['clip']; cp = f"{src}.c{a_:.3f}_{d_:.3f}.wav"
            if not os.path.exists(cp): sh(['ffmpeg', '-loglevel', 'error', '-y', '-ss', f'{a_:.3f}', '-t', f'{d_:.3f}', '-i', src, '-ar', str(SR), cp])
            src = cp
        if u['k'] == 'R':  # clip hablado real: el audio es el del propio vídeo; sin tempo, sin recorte de silencios y sin compresión de pausas (si no, la voz se desfasa de la boca)
            return gain_to(load(src), VOICE - 1), True
        return gain_to(stretch_pauses(trimv(load(tempo(src, u.get('tempo', job.get('tempo', 0.96)))))), VOICE - (0 if u['k'] in ('N', 'T') else 1)), True
    _bad = []
    for _i, _u in enumerate(U):
        if _u.get('url', '').startswith('http'):
            try: fetch(_u['url'], '.mp3')
            except Exception as _e: _bad.append((_i, _u.get('text', '')[:40], str(_e)))
    if _bad:
        for _b in _bad: log('  VOZ CON ERROR:', _b)
        raise SystemExit(f'{len(_bad)} voces no se descargan: revisar firmas')
    t = 0.0; bed = None; bedstart = 0; bedoff = None; used = {}; words = 0; vsec = 0; vspans = []; respiros = []; ambs = []
    for i, u in enumerate(U):
        k = u['k']; t0_ = t
        if k in ('N', 'P', 'R'):
            y, real = voice(u); VY[i] = (y, real); ld_ = float(u.get('lead', 0))  # EJ18-D: lead = segundos de imagen y música antes de la voz, dentro de la unidad
            events.append((int((t + ld_) * SR), y)); d = y.shape[1] / SR; vsec += d; vspans.append((t + ld_, d))
            tl.append(dict(i=i, k=k, t=round(t, 3), d=round(d + ld_, 3), **({'va': ld_} if ld_ else {}))); d += ld_
            if ld_: respiros.append((t, ld_))
            if k == 'N': words += len(re.sub(r'\[[^\]]*\]', '', u.get('text', '')).split())
            nxt = U[i + 1]['k'] if i + 1 < len(U) else None
            gap = u.get('gap', GAP_N if k == 'N' else GAP_Q)
            if nxt in ('R', 'P'): gap = 0.9
            t += d + gap
        elif k == 'B':
            if bed is not None: bedspans.append((bed, bedstart, t + 0.8, bedoff))
            bed = u.get('track'); bedstart = max(0, t - 0.6); bedoff = u.get('offset')  # EJ18-D: entrada en un punto elegido de la pista
        elif k == 'M' and not u.get('track'):  # EJ18-D: respiro sin locución; la cama musical sube sola (ducking) y suena el ambiente
            secs = u['secs']; tl.append(dict(i=i, k='M', t=round(t, 3), d=secs)); respiros.append((t, secs)); t += secs
        elif k == 'M':
            tr, secs = u['track'], u['secs']; src = music[tr]; L = src.shape[1] / SR
            if u.get('end'): o = max(0, L - secs)
            else:
                o = u.get('offset', (used.get(tr, 0) * 13.7) % max(1, L - secs - 1)); used[tr] = used.get(tr, 0) + 1
            seg = src[:, int(o * SR):int((o + secs + 1.5) * SR)]
            seg = fade(gain_to(seg, INTER), 0.05 if t == 0 else 0.8, 2.5 if u.get('end') else 1.5)
            events.append((int(max(0, t - 0.5) * SR), seg)); tl.append(dict(i=i, k='M', t=round(t, 3), d=secs)); t += secs
        elif k == 'T':  # título o capítulo con pausa propia: golpe de música, tarjeta y (opcional) el narrador diciéndolo
            secs = u.get('secs', 4.5); va = u.get('voice_at', 0.7)
            if u.get('url') or u.get('text'):
                y, real = voice(u); VY[i] = (y, real); events.append((int((t + va) * SR), y)); secs = max(secs, va + y.shape[1] / SR + 1.0); vspans.append((t + va, y.shape[1] / SR))
            if u.get('sting') and u['sting'] in music:
                src = music[u['sting']]; o = u.get('offset', 0); seg = src[:, int(o * SR):int((o + secs + 1.5) * SR)]
                events.append((int(t * SR), fade(gain_to(seg, INTER + u.get('sting_db', 0)), 0.05, 1.6)))
            tl.append(dict(i=i, k='T', t=round(t, 3), d=secs, va=va)); t += secs
        elif k == 'S':
            y = fade(gain_to(load(sfx_file(u['sfx'], credits)), u.get('db', -29)), 0.3, 1.0)
            events.append((int(t * SR), y)); tl.append(dict(i=i, k='S', t=round(t, 3), d=1.2)); t += 1.2
        if u.get('amb'):  # EJ18-D: ambiente de la escena (archivo local o URL con ficha), en bucle bajo toda la unidad
            am = u['amb'] if isinstance(u['amb'], dict) else dict(file=u['amb'])
            ambs.append((t0_ - am.get('pre', 0.4), t + am.get('post', 0.6), am))
    if bed is not None: bedspans.append((bed, bedstart, t, bedoff))
    for a0, a1, am in ambs:
        try:
            y = load(sfx_file(am['file'], credits)) if not isinstance(am['file'], dict) else load(music_file(am['file'], credits, 'amb'))
            n = int((a1 - max(0, a0)) * SR); y = fade(gain_to(loop_to(y, n, xf=1.0), am.get('db', -34)), am.get('fi', 1.2), am.get('fo', 1.5))
            events.append((int(max(0, a0) * SR), y))
        except Exception as e:
            if job.get('stage') != 'cast': raise
            log(f'  aviso ambiente {am}: {e}')
    log(f'voz: {vsec/60:.1f} min, {words} palabras narrador, total {t/60:.1f} min · respiros sin voz: {len(respiros)} ({sum(d for _, d in respiros):.1f} s) · ambientes: {len(ambs)}')
    return dict(events=events, bedspans=bedspans, beds=beds, BED=BED, end=t, tl=tl, credits=credits, VY=VY, vspans=vspans, duck=A.get('duck'), respiros=respiros)

def align_audio(job, U, A, job_dir, out_dir):
    """Marca de tiempo de cada palabra del guion (absoluta en la línea de tiempo). Se guarda en align.json."""
    pre = {}
    if os.path.exists(f'{job_dir}/align.json'): pre = json.load(open(f'{job_dir}/align.json'))
    words = {}; model = job.get('align_model', 'base'); n_wh = 0
    for e in A['tl']:
        i = e['i']; u = U[i]
        if i not in A['VY'] or not u.get('text'): continue
        y, real = A['VY'][i]; off = e['t'] + e.get('va', 0)
        key = f"{i}:{u.get('url', '')[-40:]}"
        if str(i) in pre and pre[str(i)].get('key') == key: ws = pre[str(i)]['words']
        elif real and job.get('align', False): ws = AL.align_unit(u['text'], y, SR, model, SRC.CACHE); n_wh += 1
        else: ws = AL.proportional(u['text'], y.shape[1] / SR)
        words[i] = dict(key=key, off=off, words=ws)
    json.dump({str(k): dict(key=v['key'], words=v['words']) for k, v in words.items()}, open(f'{out_dir}/align.json', 'w'), ensure_ascii=False)
    log(f'   alineación: {len(words)} unidades ({n_wh} con whisper, resto en caché o proporcional)')
    A['words'] = words
    A['allw'] = [x[1:] for x in sorted([((v['off'] + w['t'], q), v['off'] + w['t'], w['w'], w['n']) for v in words.values() for q, w in enumerate(v['words'])])]

MEZCLA = {}
def mix_audio(A, extra, out):
    N = int((A['end'] + 3) * SR); mix = np.zeros((2, N), np.float32)
    for s, y in A['events'] + extra:
        e = min(N, s + y.shape[1]);
        if e > s: mix[:, s:e] += y[:, :e - s]
    dk = A.get('duck'); gcurve = None
    if dk:  # EJ18-D: la música baja bajo la voz y sube en pausas y respiros (envolvente suavizada a 100 Hz)
        R = 100; m_ = np.zeros(int(N / SR * R) + 2, np.float32)
        for a, d in A.get('vspans', []): m_[int(a * R):int((a + d) * R) + 1] = 1
        hold = int(dk.get('hold', 0.6) * R)  # pausas cortas entre frases no disparan la subida
        if hold: m_ = np.maximum.reduce([np.roll(m_, k) for k in range(0, hold + 1, 5)])
        att, rel = 1 - np.exp(-1 / (dk.get('attack', .25) * R)), 1 - np.exp(-1 / (dk.get('release', 1.2) * R))
        env = np.zeros_like(m_); v = 1.0
        for k in range(len(m_)): v += (m_[k] - v) * (att if m_[k] > v else rel); env[k] = v
        gdb = dk.get('up', -22) * (1 - env) + dk.get('down', -30) * env
        gcurve = np.interp(np.arange(N) / SR, np.arange(len(gdb)) / R, gdb).astype(np.float32)
    bedmix = np.zeros((2, N), np.float32)
    for b, s, e, *o_ in A['bedspans']:
        if not b: continue
        src = A['beds'][b]; n = int((e - s) * SR)
        off = int(o_[0] * SR) if o_ and o_[0] is not None else np.random.RandomState(int(s)).randint(0, max(1, src.shape[1] - SR * 5))
        src = np.concatenate([src[:, off:], src[:, :off]], 1); a = int(s * SR); m = min(n, N - a)
        if gcurve is not None:  # nivel por pista relativo a 0 dB de referencia + curva de ducking
            y = fade(gain_to(loop_to(src, n), dk.get('trim', {}).get(b, 0)), 2.0, 2.5)  # 0 dB RMS de referencia; la curva fija el nivel real
            if dk.get('nivelar', True):  # EJ18-D: pistas con mucho rango (clásica) se nivelan para que no desaparezcan en los pasajes suaves
                R2 = 10; env_ = np.sqrt(np.convolve((y.mean(0)[:n - n % (SR // R2)].reshape(-1, SR // R2) ** 2).mean(1), np.ones(30) / 30, mode='same')) + 1e-6
                ref = np.median(env_); gn = np.clip(ref / env_, 10 ** (-6 / 20), 10 ** (dk.get('max_boost', 12) / 20)) ** dk.get('nivelar_k', 0.7)
                y = y * np.interp(np.arange(y.shape[1]) / SR, (np.arange(len(gn)) + .5) / R2, gn).astype(np.float32)
            y = y[:, :m] * (10 ** (gcurve[a:a + m] / 20))
        else: y = fade(gain_to(loop_to(src, n), A['BED'].get(b, -35)), 1.5, 2.0)[:, :m]
        bedmix[:, a:a + m] += y
    mix += bedmix
    try:  # informe de mezcla: ¿se oye la música? (diferencia RMS voz/música por ventanas de 1 s)
        vm = mix - bedmix; w = SR; nw = N // w
        vr = 20 * np.log10(np.sqrt((vm[:, :nw * w].reshape(2, nw, w) ** 2).mean((0, 2))) + 1e-9)
        br_ = 20 * np.log10(np.sqrt((bedmix[:, :nw * w].reshape(2, nw, w) ** 2).mean((0, 2))) + 1e-9)
        hab = vr > -45; sil = ~hab
        rep = dict(segundos=int(nw), musica_presente_pct=round(100 * float((br_ > -50).mean()), 1),
                   musica_bajo_voz_db=round(float(np.median((br_ - vr)[hab & (br_ > -60)])), 1) if (hab & (br_ > -60)).any() else None,
                   musica_en_pausas_db=round(float(np.median(br_[sil & (br_ > -60)])) if (sil & (br_ > -60)).any() else -99, 1),
                   respiros=len(A.get('respiros', [])), respiros_s=round(sum(d for _, d in A.get('respiros', [])), 1),
                   ducking=bool(dk))
        if A.get('recordatorios') is not None: rep['recordatorio_suscripcion'] = [dict(id=x['id'], version=x['version'], t=x['t'], d=x['d'], locucion=x['locucion'], clip=x['clip'], provisional=x['provisional']) for x in A['recordatorios']]
        json.dump(rep, open(os.path.join(os.path.dirname(out), 'mezcla.json'), 'w'), indent=1)
        MEZCLA.update(rep); log('   mezcla:', rep)
    except Exception as e: log('  aviso informe de mezcla:', e)
    mix /= max(1, np.abs(mix).max() / 0.95)
    sf.write(out + '.raw.wav', mix.T, SR, subtype='PCM_16')
    sh(['ffmpeg', '-loglevel', 'error', '-y', '-i', out + '.raw.wav', '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11', '-ar', '48000', '-ac', '2', out])

# ================= MATERIAL VISUAL =================
USED = set()
MUST = []
def candidates(spec, n=8, use_used=True):
    """Candidatos para un plano de vídeo o foto, filtrados por relevancia (job['must'])."""
    out = []
    def add(lst):
        for c in lst:
            if (use_used and c['id'] in USED) or any(c['id'] == x['id'] for x in out): continue
            if SRC.relevant(c, MUST if ('video' in spec and not spec.get('free')) else []): out.append(c)
    if 'video' in spec:
        q = spec['video']
        # orden por defecto: Pixabay → Commons → archivo; NASA si spec "src" la pide. Pexels está prohibido (documento maestro)
        V = dict(pixabay=lambda: SRC.pixabay_videos(q),
                 pixabay_must=lambda: SRC.pixabay_videos(q.split()[0] + ' ' + MUST[0]) if MUST and not spec.get('free') else [],
                 commons=lambda: SRC.commons_search(q, video=True), archive=lambda: SRC.archive_videos(q) if spec.get('old') else [],
                 nasa=lambda: SRC.nasa(q, video=True))
        for fn in [V[s_.strip()] for s_ in spec.get('src', 'pixabay,pixabay_must,commons,archive').split(',') if s_.strip() in V]:
            try: add(fn())
            except Exception as e: log('  aviso fuente:', q, e)
            if len(out) >= n: break
    elif 'photo' in spec:
        q = spec['photo']; order = spec.get('src', 'cleveland,met,commons,europeana').split(',')
        F = dict(cleveland=lambda: SRC.cleveland(q), met=lambda: SRC.met(q), commons=lambda: SRC.commons_search(q), europeana=lambda: SRC.europeana(q),
                 nasa=lambda: SRC.nasa(q), loc=lambda: SRC.loc_photos(q), smithsonian=lambda: SRC.smithsonian(q), rijksmuseum=lambda: SRC.rijksmuseum(q),
                 openverse=lambda: SRC.openverse_images(q))
        for s_ in order:
            try: add(F[s_.strip()]())
            except Exception as e: log('  aviso fuente:', s_, q, e)
            if len(out) >= n: break
    return out[:n]

def qkey(spec): return ('video:' + spec['video']) if 'video' in spec else ('photo:' + spec['photo'])

def use(c, credits, spec=None):
    USED.add(c['id']); credits.append(('vídeo' if c['kind'] == 'video' else 'archivo', c))
    if c['kind'] == 'video': return dict(kind='video', path=SRC.download(c['url'], '.mp4'), dur=c.get('dur', 0), old=(spec or {}).get('old'))
    return dict(kind='image', path=SRC.download(c['url'], '.jpg'), move=(spec or {}).get('move'))

USES = {}; REUSE = dict(max=2, gap=600)
def resolve(spec, need, credits, pick=None, t=0.0):
    """Convierte una especificación de plano en un recurso local: dict(kind, path, credit...)"""
    if pick:
        if 'spec' in pick: spec = pick['spec']
        else: return use(pick, credits, spec)
    if 'card' in spec:
        c = json.loads(json.dumps(spec['card']))
        def walk(o):
            if isinstance(o, dict):
                if o.get('commons'):
                    m = SRC.commons_file(o['commons']); credits.append(('archivo', m)); o['_path'] = SRC.download(m['url'], '.jpg')
                elif o.get('image'): o['_path'] = fetch(o['image'], '.jpg'); _ficha_local(o['image'], credits)  # EJ20: archivo local con ficha al lado
                elif o.get('ai') and isinstance(o['ai'], str): o['_path'] = fetch(o['ai'], '.jpg')  # EJ18-D: tarjeta sobre imagen IA aprobada
                for v in o.values(): walk(v)
            elif isinstance(o, list):
                for v in o: walk(v)
        walk(c)
        return dict(kind='card', card=c)
    if 'ai' in spec: return dict(kind='image', path=fetch(spec['ai'], '.jpg'), ai=True, move=spec.get('move'))
    if 'image' in spec: _ficha_local(spec['image'], credits); return dict(kind='image', path=fetch(spec['image'], '.jpg'), move=spec.get('move'))
    if 'file' in spec: p = fetch(spec['file']); return dict(kind='video' if p.endswith(('.mp4', '.webm', '.mov')) else 'image', path=p)
    if 'bne' in spec or ('url' in spec and spec.get('fuente')):
        v = dict(spec, url=spec['bne'], fuente='bne') if 'bne' in spec else spec
        kind = 'video' if v['url'].split('?')[0].lower().endswith(('.mp4', '.webm', '.mov')) else 'image'
        c = SRC.manual(v, kind); credits.append(('vídeo' if kind == 'video' else 'archivo', c))
        return dict(kind=kind, path=fetch(c['url'], '.mp4' if kind == 'video' else '.jpg'), dur=0, move=spec.get('move'))
    if 'commons' in spec:
        c = SRC.commons_file(spec['commons']); credits.append(('archivo', c))
        return dict(kind=c['kind'], path=SRC.download(c['url']), dur=c['dur'], move=spec.get('move'))
    if 'video' in spec or 'photo' in spec:
        key = qkey(spec)
        if QPICKS.get(key):
            lst = QPICKS[key]; i = QPOS.get(key, 0); QPOS[key] = i + 1
            order = [lst[(i + o) % len(lst)] for o in range(len(lst))]
            ok = [c for c in order if len(USES.get(c.get('id'), [])) < REUSE['max'] and all(abs(t - x) >= REUSE['gap'] for x in USES.get(c.get('id'), []))]
            c = ok[0] if ok else min(order, key=lambda c: len(USES.get(c.get('id'), [])))
            if not ok: log(f'  aviso repetición: "{key}" en t={t:.0f}s reutiliza un recurso ({len(USES.get(c.get("id"), [])) + 1}.ª vez); añade candidatos')
            USES.setdefault(c.get('id'), []).append(t)
            return use(c, credits, spec)
        cands = candidates(spec, n=4)
        if not cands: raise LookupError(f'sin material relevante para "{spec.get("video") or spec.get("photo")}"')
        if 'video' in spec: cands.sort(key=lambda c: (c['dur'] < need, -min(c['w'], 1920), -c['dur']))
        return use(cands[0], credits, spec)
    raise ValueError(f'plano no reconocido: {spec}')

# ================= MONTAJE =================
def build_edl(job, U, A):
    shots = []; tl = A['tl']; pend = None
    for j, e in enumerate(tl):
        nxt = tl[j + 1]['t'] if j + 1 < len(tl) else A['end'] + 3
        t, d, i = e['t'], nxt - e['t'], e['i']
        if U[i].get('recordatorio'):  # recordatorio de suscripción: la imagen no se corta, el plano anterior continúa (la capa se pega después)
            if shots: shots[-1]['d'] += d
            continue
        if e['k'] == 'S': pend = (t, d); continue
        if pend: t, d = pend[0], d + pend[1]; pend = None
        specs = U[i].get('shots') or [{'card': {'type': 'title', 'title': job.get('channel', ''), 'sub': job.get('title', '')}}]
        n = len(specs)
        rep = [x for x in specs if not ('card' in x or 'ai' in x or 'commons' in x or 'image' in x or 'file' in x)]
        while not job.get('no_pad') and d / n > (3.4 if t < job.get('cold_secs', 60) else 6.0) and rep: specs = specs + [dict(x, lt=None) for x in rep[:max(1, len(rep) // 2)]]; n = len(specs)
        while n > 1 and d / n < (1.6 if t < job.get('cold_secs', 60) else 2.6): specs = specs[:-1]; n -= 1
        # reparto: tarjetas y vídeo algo más largos que las imágenes IA
        wts = [1.25 if ('card' in s or 'video' in s) else (0.8 if 'ai' in s else 1.0) for s in specs]; ws = sum(wts); acc = t
        for m, (s, w) in enumerate(zip(specs, wts)):
            dd = d * w / ws
            shots.append(dict(spec=s, t=acc, d=dd, unit=i, k=e['k'], lt=s.get('lt'), tr_in=s.get('tr'),
                              fadein=.8 if (e['k'] == 'M' and m == 0) else 0, fadeout=1.2 if (e['k'] == 'M' and m == n - 1) else 0))
            acc += dd
    shots[-1]['fadeout'] = 3.0
    for a_, b_ in zip(shots, shots[1:]):
        if b_.get('tr_in'): a_['tr_out'] = b_['tr_in']
    for s in shots:
        if s['t'] < job.get('cold_secs', 60) and not ('video' in s['spec'] or 'commons' in s['spec']):
            log(f'  aviso: plano no real en el primer minuto (t={s["t"]:.0f}s): {list(s["spec"])[0]}')
    # control de la regla "nunca más de 2 IA seguidas"
    run = 0
    for s in shots:
        run = run + 1 if 'ai' in s['spec'] else 0
        if run > 2: log(f'  aviso: 3 imágenes IA seguidas en t={s["t"]:.0f}s')
    return shots

def build_edl_sync(job, U, A):
    """Montaje anclado a la palabra: cada plano con "at" empieza 0,3 s antes de esa palabra; los demás se reparten
    entre anclas. Sin relleno por repetición (no_pad). Los títulos van en unidades T con pausa propia."""
    tl = A['tl']; W_ = A.get('words', {}); lead = job.get('anchor_lead', 0.1); items = []; pend = None
    for j, e in enumerate(tl):
        nxt = tl[j + 1]['t'] if j + 1 < len(tl) else A['end'] + 3
        t, d, i = e['t'], nxt - e['t'], e['i']
        if U[i].get('recordatorio'): continue  # recordatorio de suscripción: sin plano propio; el anterior continúa y la capa se pega abajo (REC.capas)
        if e['k'] == 'S': pend = (t, d); continue
        if pend: t, d = pend[0], d + pend[1]; pend = None
        u = U[i]
        if e['k'] == 'T': specs = u.get('shots') or [dict(card=u.get('card') or {'type': 'title', 'title': job.get('title', '')}, tr=u.get('tr'))]
        else: specs = u.get('shots') or [{'card': {'type': 'title', 'title': job.get('channel', ''), 'sub': job.get('title', '')}}]
        wu = W_.get(i); pos = 0
        for m, s in enumerate(specs):
            at = None
            if s.get('at') and wu:
                k_ = AL.find(wu['words'], s['at'], pos)
                if k_ is None: log(f'  aviso ancla no encontrada (unidad {i}): "{s["at"]}"')
                else: pos = k_ + 1; at = max(t, wu['off'] + wu['words'][k_]['t'] - lead)
            if m == 0 and at is None: at = t
            items.append(dict(spec=s, t=at, unit=i, k=e['k'], ustart=t, uend=t + d, m=m, n_in=len(specs)))
    if items: items[0]['t'] = 0.0
    # reparte los planos sin ancla entre las anclas conocidas
    known = [k for k, it in enumerate(items) if it['t'] is not None] + [len(items)]
    for a_, b_ in zip(known, known[1:]):
        ta = items[a_]['t']; tb = items[b_]['t'] if b_ < len(items) else A['end'] + 3
        free = list(range(a_ + 1, b_))
        if not free: continue
        # los planos sin ancla no cruzan su unidad: reparte dentro de [ta, min(tb, fin de unidad)]
        for q, k in enumerate(free):
            items[k]['t'] = ta + (min(tb, items[k]['uend']) - ta) * (q + 1) / (len(free) + 1) if items[k]['m'] > 0 else items[k]['ustart']
    MIN = job.get('min_shot', 1.2)
    for k in range(1, len(items)):
        if items[k]['t'] < items[k - 1]['t'] + MIN:
            if items[k]['spec'].get('at'): log(f'  aviso anclas muy juntas en t={items[k]["t"]:.1f}s: se retrasa "{items[k]["spec"]["at"]}"')
            items[k]['t'] = items[k - 1]['t'] + MIN
    shots = []
    for k, it in enumerate(items):
        end = items[k + 1]['t'] if k + 1 < len(items) else A['end'] + 3
        s = it['spec']; d = end - it['t']
        if d <= 0.2: log(f'  aviso plano descartado por falta de hueco: {list(s)[0]}'); continue
        shots.append(dict(spec=s, t=it['t'], d=d, unit=it['unit'], k=it['k'], lt=s.get('lt'), tr_in=s.get('tr'),
                          fadein=.8 if (it['k'] == 'M' and it['m'] == 0) else 0, fadeout=1.2 if (it['k'] == 'M' and it['m'] == it['n_in'] - 1) else 0))
    shots[-1]['fadeout'] = 3.0
    for a_, b_ in zip(shots, shots[1:]):
        if b_.get('tr_in'): a_['tr_out'] = b_['tr_in']
    allw = A.get('allw', [])
    for s in shots:
        g = s['spec'].get('gloss_on')
        if g:
            q = [n for _, n in AL.tokens(g)]
            hit = next((tw for k_, (tw, _, n_) in enumerate(allw) if s['t'] - 0.3 <= tw < s['t'] + s['d'] and [x[2] for x in allw[k_:k_ + len(q)]] == q), None)
            if hit is not None: s['spec'] = dict(s['spec'], gloss_at=round(max(0.2, hit - s['t'] - 0.1), 2))
    # glosario del episodio: la primera vez que se nombra cada término, su chip aparece en el plano que está en pantalla
    for gl in job.get('glossary', []):
        q = [n for _, n in AL.tokens(gl.get('on', gl['term']))]
        hit = next((allw[k_][0] for k_ in range(len(allw)) if [x[2] for x in allw[k_:k_ + len(q)]] == q), None)
        if hit is None: log(f'  aviso glosario: no se nombra "{gl["term"]}"'); continue
        k_ = next((k for k, s in enumerate(shots) if s['t'] <= hit < s['t'] + s['d']), None)
        if k_ is None: continue
        if shots[k_]['t'] + shots[k_]['d'] - hit < 2.2 and k_ + 1 < len(shots): k_ += 1; at = 0.2
        else: at = max(0.2, hit - shots[k_]['t'] - 0.1)
        if shots[k_]['spec'].get('gloss') or 'card' in shots[k_]['spec']: log(f'  aviso glosario: "{gl["term"]}" cae en una tarjeta u otro glosario'); continue
        shots[k_]['spec'] = dict(shots[k_]['spec'], gloss=[gl['term'], gl['def']] + ([gl['bando']] if gl.get('bando') else []), gloss_at=round(at, 2),
                                 gloss_dur=min(4.5, shots[k_]['d'] - at - 0.3))
    for s in shots:
        s['heard'] = ' '.join(w for (tw, w, _) in allw if s['t'] - 0.2 <= tw < s['t'] + s['d'])
    REC.capas(job, U, A, shots, job.get('dir'))  # antes de partir planos largos: el plano bajo un recordatorio no se parte (la imagen no se corta)
    shots = parte_largos(shots, job)
    sync_report(job, shots, allw)
    return shots

def parte_largos(shots, job):
    """Parte en dos los planos de imagen fija que pasan de max_shot, metiendo una
    tarjeta de cita en la segunda mitad.

    Por qué: un plano de nueve segundos sobre una imagen quieta cansa, y la regla de
    la casa son 6,5 s. No hay cuota de imagen para generar una segunda, pero una
    tarjeta se dibuja por código y es gratis. Además es buen oficio: sacar a pantalla
    la frase clave mientras se oye es recurso clásico de documental.
    """
    maxd = job.get('max_shot', 8.0)
    if not job.get('partir_largos', True): return shots
    out = []; hechas = 0
    for s_ in shots:
        sp = s_['spec']
        if s_['d'] <= maxd or 'card' in sp or not s_.get('heard') or sp.get('recordatorio'):
            out.append(s_); continue
        frase = ' '.join(str(s_['heard']).split())
        if len(frase) < 28: out.append(s_); continue
        if len(frase) > 120: frase = frase[:117].rsplit(' ', 1)[0] + '...'
        if job.get('partir_largos') == 'misma':
            # varias partes iguales (ninguna pasa de max_shot): mismo recurso, otro movimiento de cámara
            import math
            n = max(2, math.ceil(s_['d'] / maxd)); dd = s_['d'] / n
            if dd < 1.6: out.append(s_); continue
            sp2 = {k: v for k, v in sp.items() if not k.startswith('gloss') and k not in ('lt', 'brand')}
            for i in range(n):
                if i == 0: a = dict(s_); a['d'] = dd; a['fadeout'] = 0 if n > 1 else s_.get('fadeout', 0); out.append(a)
                else:
                    b = dict(s_, spec=sp2, t=s_['t'] + dd * i, d=dd, lt=None, tr_in=None, fadein=0)
                    if i < n - 1: b['fadeout'] = 0
                    out.append(b)
            hechas += 1; continue
        d1 = max(maxd * .55, s_['d'] - maxd * .55)       # la imagen se queda con la mayor parte
        d2 = s_['d'] - d1
        if d2 < 1.6: out.append(s_); continue
        a = dict(s_); a['d'] = d1; a['fadeout'] = 0
        if job.get('partir_largos') == 'misma':
            # misma imagen, otro movimiento de cámara: no se llena el montaje de tarjetas de texto
            sp2 = {k: v for k, v in sp.items() if not k.startswith('gloss') and k not in ('lt', 'brand')}
            b = dict(s_, spec=sp2, t=s_['t'] + d1, d=d2, lt=None, tr_in=None, fadein=0)
        else:
            b = dict(s_, spec={'card': {'type': 'quote', 'text': frase}}, t=s_['t'] + d1, d=d2,
                     lt=None, tr_in=None, fadein=0)
        out += [a, b]; hechas += 1
    if hechas: log('  %d planos largos partidos (%s)' % (hechas, 'misma imagen' if job.get('partir_largos') == 'misma' else 'con tarjeta de cita'))
    return out


SYNC = []
def sync_report(job, shots, allw):
    """Avisos de sincronía: persona o lugar sin mención cerca, títulos con voz debajo, planos demasiado largos."""
    SYNC.clear(); maxd = job.get('max_shot', 8.0)
    for n, s in enumerate(shots):
        sp = s['spec']; near = {nn for (tw, _, nn) in allw if s['t'] - 2 <= tw <= s['t'] + s['d'] + 2}
        if s.get('lt') and not sp.get('lt_fijo'):  # lt_fijo: rótulo de un clip real (el medio y la fecha no se pronuncian)
            toks = [AL.norm(x) for x in re.split(r'[\s\-]+', s['lt'][0]) if len(AL.norm(x)) > 3]
            if toks and not any(tk in near or any(tk in w for w in near if len(w) > len(tk)) for tk in toks):  # EJ20: «Gil-Robles» se oye como una palabra
                SYNC.append(f'plano {n} t={s["t"]:.1f}s: rótulo "{s["lt"][0]}" sin mención: retirado' + (f' [sub="{s["lt"][1]}"]' if len(s["lt"]) > 1 else ''))
                s['lt'] = None; s['spec'] = dict(s['spec'], lt=None)
        if 'card' in sp and sp['card'].get('type') == 'title' and s['k'] not in ('T', 'M') and not sp.get('at'):
            SYNC.append(f'plano {n} t={s["t"]:.1f}s: título dentro de una unidad de voz (usa una unidad T)')
        if s['d'] > maxd and 'card' not in sp and not sp.get('recordatorio'): SYNC.append(f'plano {n} t={s["t"]:.1f}s: dura {s["d"]:.1f} s; añade un plano o una tarjeta')
        c_ = sp.get('card') or {}
        if c_.get('type') == 'capitulo' and c_.get('title'):  # EJ18-D: el título desaparece y la voz lo repite enseguida
            e_ = s['t'] + s['d']; tk = [AL.norm(x) for x in re.split(r'[\s\-]+', c_['title']) if len(AL.norm(x)) > 3]
            dich = {nn for (tw, _, nn) in allw if e_ - 0.2 <= tw <= e_ + 4}
            if tk and sum(x in dich for x in tk) >= max(1, len(tk) // 2):
                SYNC.append(f'plano {n} t={s["t"]:.1f}s: el título «{c_["title"]}» se va y la voz lo repite al momento: '
                            'pon la tarjeta como primer plano de la unidad de voz con "lead" para que siga en pantalla mientras se dice')
    for x in SYNC: log('  sincronía:', x)

def escribe_sincronia(out_dir, shots, evaluada=True):
    """Registro de sincronía SIEMPRE (también sin avisos): sin él la revisión no puede saber qué rótulos retiró el motor y
    declara 'no evaluable'. La primera línea liga el registro al reparto de tiempos y rótulos del montaje al que pertenece."""
    import revision as REV
    # sin alineación por palabra (align:false) el motor no decide qué rótulos se muestran: el registro NO puede declararse evaluado
    cab = (f"# SINCRONIA EVALUADA planos={len(shots)} huella_sync={REV.huella_sync(shots)}" if evaluada
           else f"# SINCRONIA NO EVALUADA planos={len(shots)} (job sin align: no hay tiempos por palabra)")
    os.makedirs(out_dir, exist_ok=True)
    open(f'{out_dir}/sincronia.txt', 'w', encoding='utf-8').write('\n'.join([cab] + SYNC) + '\n')


MOVES = [(1.00, 1.12, .5, .5, .5, .5), (1.12, 1.00, .5, .5, .5, .5), (1.10, 1.10, 0., 1., .5, .5), (1.10, 1.10, 1., 0., .5, .5),
         (1.04, 1.14, .2, .7, .7, .3), (1.14, 1.04, .8, .3, .3, .6), (1.0, 1.03, .5, .5, .5, .5), (1.06, 1.06, .5, .5, .9, .1)]
GRADES = dict(
    calido='eq=contrast=1.06:saturation=0.88:gamma=0.97,colorbalance=rs=.04:gs=.01:bs=-.04:rh=.03:bh=-.03,vignette=PI/4.4',
    frio='eq=contrast=1.08:saturation=0.78:gamma=0.97,colorbalance=rs=-.03:gs=0:bs=.04:rh=-.01:bh=.02,vignette=PI/4.4',
    neutro='eq=contrast=1.05:saturation=0.86:gamma=0.98,vignette=PI/4.6',
    bn='hue=s=0,eq=contrast=1.14:gamma=0.96,vignette=PI/4.2',
    sepia='hue=s=0,eq=contrast=1.08:gamma=0.97,colorchannelmixer=.95:.05:0:0:.85:.1:0:0:.7:.1:.05:0,vignette=PI/4.4')
GRADE = GRADES['calido']
GRADE_PLANO = {}   # n de unidad -> nombre de etalonaje, lo llena el router


def grade_de(sh_):
    """Etalonaje de este plano. Cae al global si la unidad no está mapeada."""
    g = GRADE_PLANO.get(str(sh_.get('unit') if isinstance(sh_, dict) else ''))
    return GRADES.get(g, GRADE) if g else GRADE
BRAND = {}
BANDO = {}
ENC_H264 = ['-c:v', 'libx264', '-preset', 'medium', '-crf', '24', '-maxrate', '1.6M', '-bufsize', '3.2M', '-g', '50', '-pix_fmt', 'yuv420p', '-an']
def enc_hevc(kbps): return ['-c:v', 'libx265', '-preset', 'fast', '-crf', '25', '-x265-params', f'vbv-maxrate={kbps}:vbv-bufsize={kbps * 2}:keyint=50:log-level=error', '-tag:v', 'hvc1', '-pix_fmt', 'yuv420p', '-an']
ENC = list(ENC_H264); ABR = '128k'
QPICKS = {}; QPOS = {}

def prep_still(path, out, BW=2880, BH=1620):
    im = Image.open(path).convert('RGB'); w, h = im.size; ar = w / h
    if 1.55 <= ar <= 2.0:
        s = max(BW / w, BH / h); im2 = im.resize((math.ceil(w * s), math.ceil(h * s)), Image.LANCZOS)
        x = (im2.width - BW) // 2; y = (im2.height - BH) // 2; c = im2.crop((x, y, x + BW, y + BH))
    else:
        s = max(BW / w, BH / h); b = im.resize((math.ceil(w * s), math.ceil(h * s)), Image.BILINEAR)
        x = (b.width - BW) // 2; y = (b.height - BH) // 2
        c = ImageEnhance.Brightness(b.crop((x, y, x + BW, y + BH)).filter(ImageFilter.GaussianBlur(50))).enhance(0.35)
        s2 = min(BW * .92 / w, BH * .92 / h); fg = im.resize((int(w * s2), int(h * s2)), Image.LANCZOS)
        c.paste(fg, ((BW - fg.width) // 2, (BH - fg.height) // 2))
    c.save(out, quality=94)

OVERLAYS = {}

# ===== CACHÉ POR CONTENIDO (Ejecución 10) =====
# Un plano renderizado o una imagen preparada solo se reutiliza si su CLAVE coincide: contenido de los archivos que usa (no su nombre),
# parámetros del plano (rótulos, tarjetas, movimiento, transiciones…), ajustes de render y el código que lo dibuja.
# La clave viaja DENTRO del propio MP4 del plano (etiqueta comment), así que también se comprueba en planos descargados de otras partes.
_SHA = {}; _CL_LOCK = threading.Lock(); CACHE_LOG = {}; THEME_KEY = ''
def sha_archivo(p):
    try: st = os.stat(p)
    except OSError: return 'sin_archivo'
    k = (p, st.st_mtime_ns, st.st_size)
    if k not in _SHA:
        h = hashlib.sha256()
        with open(p, 'rb') as f:
            for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
        _SHA[k] = h.hexdigest()
    return _SHA[k]
def _codigo_render():
    h = hashlib.sha256(); d = os.path.dirname(os.path.abspath(__file__))
    for n in ('engine.py', 'cards.py', 'parallax.py', 'recordatorio.py', 'themes.json'):
        try: h.update(open(os.path.join(d, n), 'rb').read())
        except OSError: pass
    return h.hexdigest()
CODIGO_RENDER = _codigo_render()
def _norm(o):
    if isinstance(o, dict): return {k: ('sha:' + sha_archivo(v) if k in ('path', '_path') and isinstance(v, str) else _norm(v)) for k, v in o.items()}
    if isinstance(o, (list, tuple)): return [_norm(v) for v in o]
    return o
def clave_plano(sh_):
    R = sh_['res']; sp = sh_['spec']; ov = sp.get('ov', 'dust' if R.get('ai') else None)
    try: gr = grade_de(sh_) if R['kind'] != 'card' else ''
    except Exception: gr = 'grade?'
    d = dict(plano={k: v for k, v in sh_.items() if k not in ('res', 'heard')}, res=_norm(R), W=W, H=H, FPS=FPS, ENC=ENC, grade=gr, tema=THEME_KEY,
             mosca=sha_archivo(BRAND['mosca']) if BRAND.get('mosca') and R['kind'] != 'card' else None, bando=BANDO,
             ov=sha_archivo(OVERLAYS[ov]) if ov and OVERLAYS.get(ov) else None, p25=os.environ.get('FABRICA_25D', '1'), codigo=CODIGO_RENDER)
    return hashlib.sha256(json.dumps(d, sort_keys=True, default=str).encode()).hexdigest()
def clave_de_mp4(p):
    try: o = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format_tags=comment', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout.strip()
    except Exception: return None
    return o.split('fabrica_key:', 1)[1] if 'fabrica_key:' in o else None
def _anota(n, estado, motivo, key): 
    with _CL_LOCK: CACHE_LOG[n] = dict(plano=n, estado=estado, motivo=motivo, clave=key[:16])
def escribe_cache_log(path):
    with _CL_LOCK: L = [CACHE_LOG[k] for k in sorted(CACHE_LOG)]
    json.dump(dict(reutilizados=[x['plano'] for x in L if x['estado'] == 'reutilizado'], regenerados=[x['plano'] for x in L if x['estado'] == 'regenerado'],
                   detalle=L), open(path, 'w'), ensure_ascii=False, indent=1)

def render_shot(sh_, out, workdir):
    key = clave_plano(sh_)
    if os.path.exists(out):
        kv = clave_de_mp4(out)
        if kv == key:
            # un plano restaurado de la caché solo se reutiliza si decodifica entero sin errores (causa de los paquetes HEVC corruptos de checas_madrid)
            _chk = subprocess.run(['ffmpeg', '-v', 'error', '-i', out, '-f', 'null', '-'], capture_output=True, text=True)
            if _chk.returncode == 0 and not _chk.stderr.strip(): _anota(sh_['n'], 'reutilizado', 'clave idéntica', key); return out
            _anota(sh_['n'], 'regenerado', 'el plano en caché no decodifica limpio (corrupto)', key); os.remove(out)
        else:
            _anota(sh_['n'], 'regenerado', 'el plano existente no trae clave (versión antigua o ajena)' if kv is None else 'la clave del plano existente es de otro contenido o parámetros', key)
            os.remove(out)
    else: _anota(sh_['n'], 'regenerado', 'no existía', key)
    f0 = round(sh_['t'] * FPS); f1 = round((sh_['t'] + sh_['d']) * FPS); N = max(1, f1 - f0); dur = N / FPS
    R = sh_['res']; sp = sh_['spec']; fx = []
    # transiciones: destello (salto en el tiempo) o negro (cliffhanger); fundidos de entrada/salida
    if sh_.get('tr_in') == 'flash': fx.append('fade=t=in:st=0:d=0.35:color=white')
    elif sh_.get('tr_in') == 'black': fx.append('fade=t=in:st=0:d=0.3')
    elif sh_.get('fadein'): fx.append(f'fade=t=in:st=0:d={sh_["fadein"]}')
    if sh_.get('tr_out') == 'flash': fx.append(f'fade=t=out:st={dur - .18:.3f}:d=0.18:color=white')
    elif sh_.get('tr_out') == 'black': fx.append(f'fade=t=out:st={dur - .45:.3f}:d=0.45')
    elif sh_.get('fadeout'): fx.append(f'fade=t=out:st={dur - sh_["fadeout"]:.3f}:d={sh_["fadeout"]}')
    gen = None
    if R['kind'] == 'card':
        tmp = f'{workdir}/card_{key[:24]}.mp4'
        if not os.path.exists(tmp): CARDS.render_card(R['card'], dur, tmp, fade_in=0, fade_out=0)
        base = ['-i', tmp]; vf = 'null'
    elif R['kind'] == 'video':
        L = R.get('dur') or float(sh(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', R['path']]).strip() or 0)
        slow = min(1.6, max(1.0, dur / max(.5, L - 1.5))) if L else 1.0
        start = max(0, min(L - dur / slow - .2, 1.0 + (L - dur / slow) * random.random() * .5)) if L else 0
        if sp.get('sync'):  # clip hablado real: a velocidad 1.0, desde el principio, sin bucle (la voz es el audio del propio clip); congela el último fotograma si sobra
            slow = 1.0; start = 0
            base = ['-i', R['path']]
        else:
            base = ['-ss', f'{start:.2f}', '-stream_loop', '-1', '-i', R['path']]
        crop = sp.get('crop')  # recorte de franjas negras de origen: [x, y, w, h] relativos
        cf = f'crop=iw*{crop[2]}:ih*{crop[3]}:iw*{crop[0]}:ih*{crop[1]},' if crop else 'cropdetect=limit=24:round=2:reset=0,' if False else ''
        vf = f'setpts={slow:.3f}*PTS,{cf}scale={W}:{H}:force_original_aspect_ratio=decrease:flags=lanczos,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2,fps={FPS},tpad=stop_mode=clone:stop_duration=30,' + ('eq=contrast=1.0' if sp.get('sync') else (grade_de(sh_) if not R.get('old') else 'eq=contrast=1.05')) if sp.get('sync') else f'setpts={slow:.3f}*PTS,{cf}scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},fps={FPS},' + (grade_de(sh_) if not R.get('old') else 'eq=contrast=1.05')
    else:
        p = f'{workdir}/prep_{sha_archivo(R["path"])[:20]}_{CODIGO_RENDER[:8]}.jpg'
        if not os.path.exists(p): prep_still(R['path'], p)
        rgb = np.asarray(Image.open(p).convert('RGB'))
        if R.get('ai'):
            rgb = PX.film_treatment(rgb, dark=sp.get('dark', .9), soften=.45, seed=sh_['n'])
            pfx = dict(shake=1, flicker=sp.get('fire', 1), focus=sp.get('focus', (.85, .25)), seed=sh_['n'])
        else:
            pfx = dict(shake=sp.get('shake', .35), flicker=sp.get('fire', 0), focus=sp.get('focus'), seed=sh_['n'])
        if R.get('move') != 'flat' and os.environ.get('FABRICA_25D', '1') == '1':
            gen = PX.frames(rgb, W, H, N, sh_['move'], FPS, pfx)
        if gen is not None:
            base = ['-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-']; vf = grade_de(sh_)
        else:
            if R.get('ai'): Image.fromarray(rgb).save(p + '.ai.jpg', quality=94); p = p + '.ai.jpg'
            z0, z1, x0, x1, y0, y1 = MOVES[sh_['move'] % len(MOVES)]
            e = f'(0.5-0.5*cos(PI*(on/{max(1, N - 1)})))'
            base = ['-loop', '1', '-framerate', str(FPS), '-i', p]
            vf = (f"zoompan=z='({z0}+({z1}-{z0})*{e})':x='(iw-iw/zoom)*({x0}+({x1}-{x0})*{e})':y='(ih-ih/zoom)*({y0}+({y1}-{y0})*{e})':d={N}:s={W}x{H}:fps={FPS}," + grade_de(sh_))
    # capas superpuestas: humo/polvo real (pantalla), rótulo inferior, palabra clave
    ins = []; chain = f'[0:v]{vf},format=yuv420p[b0]'; last = 'b0'; k = 1
    ov = sp.get('ov', 'dust' if R.get('ai') else None)
    if ov and OVERLAYS.get(ov):
        ins += ['-stream_loop', '-1', '-i', OVERLAYS[ov]]
        chain += f';[{k}:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},hue=s=0,curves=all=0/0 0.35/0 1/0.9,format=gbrp[o{k}];[{last}]format=gbrp[g{k}];[g{k}][o{k}]blend=all_mode=screen:all_opacity={sp.get("ov_op", .4)}:shortest=1,format=yuv420p[b{k}]'
        last = f'b{k}'; k += 1
    if sh_.get('lt'):
        lt = f'{workdir}/lt_{hashlib.sha1(repr((sh_["lt"], BANDO, THEME_KEY, CODIGO_RENDER)).encode()).hexdigest()[:20]}.png'
        col = BANDO.get(sh_['lt'][2]) if len(sh_['lt']) > 2 else None
        if not os.path.exists(lt): CARDS.lower_third(sh_['lt'][0], sh_['lt'][1] if len(sh_['lt']) > 1 else None, lt, color=col)
        ins += ['-loop', '1', '-framerate', str(FPS), '-i', lt]; la = sp.get('lt_at', 0.35)
        chain += f';[{k}:v]format=rgba,fade=t=in:st={la}:d=0.45:alpha=1,fade=t=out:st={max(la + 1, min(la + 4.8, dur - .6)):.2f}:d=0.5:alpha=1[o{k}];[{last}][o{k}]overlay=0:0:shortest=1[b{k}]'
        last = f'b{k}'; k += 1
    if sp.get('gloss'):  # glosario: chip arriba a la izquierda con la sigla y su traducción a lenguaje de hoy
        g = sp['gloss']; gp = f'{workdir}/gl_{hashlib.sha1(repr((g, BANDO, THEME_KEY, CODIGO_RENDER)).encode()).hexdigest()[:20]}.png'
        if not os.path.exists(gp): CARDS.gloss(g[0], g[1] if len(g) > 1 else '', gp, color=BANDO.get(g[2]) if len(g) > 2 else None)
        g0 = sp.get('gloss_at', 0.3); g1 = min(dur - .3, g0 + sp.get('gloss_dur', 4.5))
        ins += ['-loop', '1', '-framerate', str(FPS), '-i', gp]
        chain += f';[{k}:v]format=rgba,fade=t=in:st={g0}:d=0.35:alpha=1,fade=t=out:st={max(g0 + .5, g1 - .4):.2f}:d=0.4:alpha=1[o{k}];[{last}][o{k}]overlay=0:0:shortest=1[b{k}]'
        last = f'b{k}'; k += 1
    if sp.get('kw'):
        kp = f'{workdir}/kw_{hashlib.sha1(repr((sp["kw"], THEME_KEY, CODIGO_RENDER)).encode()).hexdigest()[:20]}.png'
        if not os.path.exists(kp): CARDS.keyword(sp['kw'], kp)
        a0 = sp.get('kw_at', .3); a1 = min(dur - .2, a0 + sp.get('kw_dur', 1.8))
        ins += ['-loop', '1', '-framerate', str(FPS), '-i', kp]
        chain += f';[{k}:v]format=rgba,fade=t=in:st={a0}:d=0.12:alpha=1,fade=t=out:st={a1 - .3:.2f}:d=0.3:alpha=1[o{k}];[{last}][o{k}]overlay=0:0:shortest=1[b{k}]'
        last = f'b{k}'; k += 1
    if sp.get('rec'):  # etiqueta «Recreación» visible durante todo el plano (escena reconstruida, no archivo)
        rp = f'{workdir}/rec_{hashlib.sha1(repr((sp["rec"], THEME_KEY, CODIGO_RENDER)).encode()).hexdigest()[:20]}.png'
        if not os.path.exists(rp): CARDS.rec_tag(sp['rec'], rp)
        ins += ['-loop', '1', '-framerate', str(FPS), '-i', rp]
        chain += f';[{k}:v]format=rgba,fade=t=in:st=0.3:d=0.4:alpha=1[o{k}];[{last}][o{k}]overlay=0:0:shortest=1[b{k}]'
        last = f'b{k}'; k += 1
    if BRAND.get('mosca') and R['kind'] != 'card':
        ins += ['-loop', '1', '-framerate', str(FPS), '-i', BRAND['mosca']]
        chain += f';[{last}][{k}:v]overlay=0:0:shortest=1[b{k}]'; last = f'b{k}'; k += 1
    if sp.get('recordatorio'):  # capa del recordatorio de suscripción (diseño enchufado por ruta, ver recordatorio.py)
        _ch, last, _in = REC.filtro(sp['recordatorio'], k, W, H, FPS, last); ins += _in; chain += _ch; k += 1
    chain += f';[{last}]' + (','.join(fx) if fx else 'null') + '[v]'
    cmd = ['ffmpeg', '-loglevel', 'error', '-y', *base, *ins, '-filter_complex', chain, '-map', '[v]', '-frames:v', str(N), '-r', str(FPS), *ENC, '-metadata', 'comment=fabrica_key:' + key, out + '.tmp.mp4']
    if gen is None: sh(cmd)
    else:
        pr = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
        try:
            for fr in gen: pr.stdin.write(fr.tobytes())
        except BrokenPipeError: pass
        pr.stdin.close(); err = pr.stderr.read().decode(errors='ignore')
        if pr.wait(): raise RuntimeError('ffmpeg 2.5D :: ' + err[-600:])
    os.rename(out + '.tmp.mp4', out); return out

def outro(job, shots, wd):
    """Pantalla final DocuVox (fondo para elementos de YouTube) con la cola de la música del episodio."""
    secs = job.get('brand', {}).get('outro_secs', 15)
    bgp = next((s['res']['path'] for s in reversed(shots) if s['res']['kind'] == 'image' and not s['res'].get('ai')), None)
    png = f'{wd}/outro.png'; CARDS.end_screen(png, bgp)
    tr = job.get('brand', {}).get('outro_track') or next(iter(job['music']))
    src = MUSIC_PATHS.get(tr); out = f'{wd}/outro.mp4'
    a = (['-sseof', f'-{secs + 2}', '-i', src] if src else ['-f', 'lavfi', '-t', str(secs), '-i', 'anullsrc=r=48000:cl=stereo'])
    sh(['ffmpeg', '-loglevel', 'error', '-y', '-loop', '1', '-framerate', str(FPS), '-i', png, *a, '-t', str(secs),
        '-vf', f'fade=t=in:st=0:d=0.8,fade=t=out:st={secs - 1.2}:d=1.2,format=yuv420p',
        '-af', f'loudnorm=I=-24:TP=-3,afade=t=in:st=0:d=1.5,afade=t=out:st={secs - 3}:d=3', '-map', '0:v', '-map', '1:a',
        *[x for x in ENC if x != '-an'], '-r', str(FPS), '-c:a', 'aac', '-b:a', ABR, '-ar', '48000', '-ac', '2', out])
    return out

def sync_sheets(shots, wd, out_dir):
    """Control de concordancia: cada plano de persona, lugar o documento junto a lo que se oye mientras sale."""
    from PIL import ImageDraw, ImageFont
    F = ImageFont.truetype(os.path.join(os.path.dirname(__file__), 'fonts', 'corm600.ttf'), 20)
    sel = [s for s in shots if s['spec'].get('at') or s.get('lt') or 'photo' in s['spec'] or 'commons' in s['spec'] or s['spec'].get('gloss')]
    per = 12
    for k in range(0, len(sel), per):
        ch = sel[k:k + per]; sheet = Image.new('RGB', (3 * 640, ((len(ch) + 2) // 3) * 440), (12, 12, 12)); d = ImageDraw.Draw(sheet)
        for j, s in enumerate(ch):
            x, y = (j % 3) * 640, (j // 3) * 440; p = f'{wd}/shots/{s["n"]:04d}.mp4'; im = f'{wd}/sy_{s["n"]}.jpg'
            try:
                sh(['ffmpeg', '-loglevel', 'error', '-y', '-ss', f'{min(1.6, s["d"] / 2):.2f}', '-i', p, '-frames:v', '1', '-vf', 'scale=620:-1', im])
                sheet.paste(Image.open(im), (x + 10, y + 10))
            except Exception: d.text((x + 20, y + 120), 'sin fotograma', font=F, fill=(255, 80, 80))
            tag = s['spec'].get('at') or (s.get('lt') or [''])[0] or s['spec'].get('photo') or s['spec'].get('commons') or ''
            d.text((x + 12, y + 360), f'#{s["n"]} {s["t"]:.1f}s · {tag}'[:60], font=F, fill=(240, 200, 120))
            hd = s.get('heard', '')
            d.text((x + 12, y + 386), ('«' + hd[:58]), font=F, fill=(200, 230, 255)); d.text((x + 12, y + 410), (hd[58:116] + '»'), font=F, fill=(200, 230, 255))
        sheet.save(f'{out_dir}/sincronia_{k // per:02d}.jpg', quality=78)
    log(f'   hojas de sincronía: {(len(sel) + per - 1) // per}')

def srt_time(x):
    h = int(x // 3600); m = int(x % 3600 // 60); s = x % 60; return f'{h:02d}:{m:02d}:{int(s):02d},{int((s % 1) * 1000):03d}'

# ================= CASTING =================
def _thumb(c, wd):
    from PIL import ImageOps
    try:
        if c.get('kind') == 'image' and os.path.exists(str(c.get('url', ''))): p = c['url']
        elif c.get('thumb'): p = SRC.download(c['thumb'], '.jpg')
        elif c['kind'] == 'image': p = SRC.download(c['url'], '.jpg')
        else:
            p = f"{wd}/th_{c['id']}.jpg"
            if not os.path.exists(p): sh(['ffmpeg', '-loglevel', 'error', '-y', '-ss', '3', '-i', c['url'], '-frames:v', '1', '-vf', 'scale=640:-1', p])
        return ImageOps.fit(Image.open(p).convert('RGB'), (384, 216))
    except Exception as e:
        log('  aviso miniatura:', c.get('id'), e); return Image.new('RGB', (384, 216), (40, 0, 0))

def cast(job, U, shots, out_dir, wd):
    """Primera pasada: candidatos por plano en hojas de miniaturas para elegir antes del render."""
    from PIL import ImageDraw, ImageFont
    log('== casting: buscando candidatos')
    F = ImageFont.truetype(os.path.join(os.path.dirname(__file__), 'fonts', 'corm600.ttf'), 22)
    rows = []; table = {}; seenq = {}; qtab = {}
    for n, s in enumerate(shots):
        sp = s['spec']
        if not any(k in sp for k in ('video', 'photo', 'commons', 'ai', 'image')): continue
        if 'commons' in sp:
            try: c = SRC.commons_file(sp['commons']); c['thumb'] = c['url'] if c['kind'] == 'image' else None; cs = [c]
            except Exception as e: cs = []; log('  aviso commons:', e)
        elif 'ai' in sp or 'image' in sp: cs = [dict(kind='image', url=sp.get('ai') or sp.get('image'), id=f'ai{n}', credit='IA')]
        else:
            key = qkey(sp)
            if key in seenq: seenq[key] += 1; continue
            seenq[key] = 1; pre = [dict(c, elegido=True) for c in QPICKS.get(key, [])]
            cs = (pre + [c for c in (candidates(sp, n=8 - len(pre), use_used=False) if len(pre) < 8 else []) if c['id'] not in {x.get('id') for x in pre}])[:8]; qtab[key] = cs
        table[str(n)] = cs
        txt = (s.get('heard') or re.sub(r'\[[^\]]*\]', '', U[s['unit']].get('text', '') or '')).strip()[:120]
        rows.append((n, s, cs, txt))
        log(f'   plano {n} t={s["t"]:.0f}s {list(sp)[0]}="{list(sp.values())[0] if isinstance(list(sp.values())[0], str) else ""}" -> {len(cs)} candidatos')
    per = 6; k = 0
    for i in range(0, len(rows), per):
        chunk = rows[i:i + per]; sheet = Image.new('RGB', (8 * 392 + 8, len(chunk) * 292 + 8), (12, 12, 12)); d = ImageDraw.Draw(sheet)
        for r, (n, s, cs, txt) in enumerate(chunk):
            y = 8 + r * 292; sp = s['spec']; q = sp.get('video') or sp.get('photo') or sp.get('commons') or 'IA'
            kq = qkey(sp) if ('video' in sp or 'photo' in sp) else None
            d.text((10, y), (f'#{n} {s["t"]:.0f}s  {kq}  ·  usado {seenq.get(kq, 1)} veces' if kq else f'#{n}  {s["t"]:.0f}s  [{q}]')[:150], font=F, fill=(240, 200, 120))
            d.text((10, y + 236), ('«' + txt + '»')[:170], font=F, fill=(200, 230, 255))
            for j, c in enumerate(cs[:8]):
                x = 8 + j * 392; sheet.paste(_thumb(c, wd), (x, y + 34))
                d.rectangle([x, y + 34, x + 30, y + 62], fill=(0, 0, 0)); d.text((x + 8, y + 36), str(j), font=F, fill=(255, 255, 255))
                if c.get('elegido'): d.rectangle([x, y + 34, x + 383, y + 249], outline=(242, 255, 0), width=4)
            if not cs: d.text((10, y + 120), 'SIN CANDIDATOS', font=F, fill=(255, 80, 80))
        sheet.save(f'{out_dir}/cast_{k:02d}.jpg', quality=82); k += 1
    json.dump(table, open(f'{out_dir}/cast.json', 'w'), ensure_ascii=False, indent=0)
    json.dump(qtab, open(f'{out_dir}/castq.json', 'w'), ensure_ascii=False, indent=0)
    open(f'{out_dir}/castq_uso.txt', 'w').write('\n'.join(f'{v}x  {k}' for k, v in seenq.items()))
    json.dump([dict(n=s['n'] if 'n' in s else i, t=round(s['t'], 2), d=round(s['d'], 2), unit=s['unit'], heard=s.get('heard', ''), spec=s['spec']) for i, s in enumerate(shots)],
              open(f'{out_dir}/edl.json', 'w'), ensure_ascii=False, indent=0)
    cast_music(job, out_dir, F)
    log(f'FIN CASTING: {k} hojas, {len(rows)} planos con material')
    open(f'{out_dir}/informe.txt', 'w').write('\n'.join(LOG) + '\n')

def cast_music(job, out_dir, F):
    """Candidatos de música libre por pista con búsqueda: espectrograma + energía para elegir "pick" a ojo."""
    from PIL import ImageDraw
    tab = {}; rows = []
    for name, v in list(job.get('music', {}).items()) + list(job.get('beds', {}).items()):
        if not (isinstance(v, dict) and 'search' in v): continue
        cs = SRC.music_search(v['search'], v.get('src', 'mixkit,commons,freesound' if SRC.SEGURO else 'mixkit,archive,commons,openverse,freesound'), n=8)
        cs = [c for c in cs if not c.get('dur') or c['dur'] >= v.get('min_secs', 50)] or cs
        tab[name] = cs[:12]
        for j, c in enumerate(cs[:12]):
            try:
                pth = SRC.download(c['url'], os.path.splitext(c['url'].split('?')[0])[1] or '.mp3')
                y, sr_ = librosa.load(pth, sr=22050, mono=True, duration=150)
                S = librosa.amplitude_to_db(np.abs(librosa.stft(y, n_fft=1024, hop_length=512)), ref=np.max)
                im = Image.fromarray((np.clip((S[:300][::-1] + 80) / 80, 0, 1) * 255).astype('uint8')).resize((900, 110))
                rms = librosa.feature.rms(y=y)[0]; c['dur'] = c.get('dur') or len(y) / sr_
                c['energia'] = [round(float(x), 3) for x in np.interp(np.linspace(0, len(rms) - 1, 30), np.arange(len(rms)), rms)]
                c['tempo'] = float(np.atleast_1d(librosa.beat.beat_track(y=y, sr=sr_)[0])[0])
                rows.append((name, j, c, im))
            except Exception as e: log('  aviso música candidata', c.get('id'), e)
    if not tab: return
    json.dump(tab, open(f'{out_dir}/musica.json', 'w'), ensure_ascii=False, indent=0)
    sheet = Image.new('RGB', (1400, 40 + 150 * len(rows)), (12, 12, 12)); d = ImageDraw.Draw(sheet)
    for i, (name, j, c, im) in enumerate(rows):
        y0 = 20 + i * 150
        d.text((10, y0), f'{name} · pick {j} · {c.get("dur", 0):.0f}s · ~{c.get("tempo", 0):.0f} bpm · {c.get("license","")}', font=F, fill=(240, 200, 120))
        d.text((10, y0 + 26), f'{c.get("title","")[:90]} — {c.get("credit","")[:40]}', font=F, fill=(200, 200, 200))
        sheet.paste(im.convert('RGB'), (10, y0 + 52))
        e = c.get('energia', []); mx = max(e or [1]) or 1
        for q in range(len(e) - 1): d.line([(930 + q * 15, y0 + 150 - 90 * e[q] / mx), (930 + (q + 1) * 15, y0 + 150 - 90 * e[q + 1] / mx)], fill=(120, 220, 235), width=2)
    sheet.save(f'{out_dir}/musica.jpg', quality=82); log(f'   música: {len(rows)} candidatas en musica.jpg / musica.json')

def make_thumbs(job, out_dir):
    """v3.1: miniaturas A/B con fabrica/thumb.py a partir de fotos de Commons ("thumbs" en el job)."""
    import thumb as TH
    for t in job.get('thumbs', []):
        try:
            c = SRC.commons_file(t['commons']); p = SRC.download(c['url'], '.jpg')
            out = f"{out_dir}/{job['id']}_miniatura_{t['name']}.jpg"
            TH.make(out, p, t['grande'], t['caja'], t.get('sub', ''), None, tuple(t['recorte']) if t.get('recorte') else None)
            log(f'   miniatura {t["name"]}: {c.get("credit", "")} · {c.get("license", "")}')
        except Exception as e: log('  aviso miniatura', t.get('name'), e)

# ================= ENTREGA (Ejecución 10) =================
# out/entrega.json dice si ESTA ejecución entregó algo. Solo un MP4 con estado OK y SHA-256 coincidente es una entrega válida.
# Al empezar una ejecución completa, el máster anterior (y sus archivos de entrega) se APARTA a jobs/<id>/master_valido/ (no se borra nada más de out/):
# así una ejecución que falla no deja a la vista un MP4 anterior como si fuera nuevo, y el último máster válido se conserva.
def sha256_archivo(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return h.hexdigest()
def archivos_entrega(jid, out_dir=None):
    # la entrega de una ejecución = el MP4 y todo lo que describe esa entrega (incluye hojas de control/sincronía y el registro de caché de ESA ejecución)
    fijos = [f'{jid}.mp4', f'{jid}.srt', 'capitulos.txt', 'creditos.txt', 'creditos_publicos.txt', 'licencias.json', 'licencias_estado.txt', 'locucion_cierre.txt', 'control.jpg', 'cache_planos.json', 'entrega.json']
    return fijos + (sorted(os.path.basename(x) for x in glob.glob(f'{out_dir}/sincronia_*.jpg')) if out_dir else [])
def sha256_mdat(p):
    """SHA-256 de la carga de audio/vídeo (caja mdat). No cambia si algo re-escribe el contenedor (p. ej. añade credenciales de contenido)."""
    with open(p, 'rb') as f:
        pos = 0; tam = os.path.getsize(p)
        while pos < tam:
            f.seek(pos); h = f.read(16)
            if len(h) < 8: break
            sz = int.from_bytes(h[:4], 'big'); t = h[4:8]; hd = 8
            if sz == 1: sz = int.from_bytes(h[8:16], 'big'); hd = 16
            if sz == 0: sz = tam - pos
            if t == b'mdat':
                f.seek(pos + hd); d = hashlib.sha256(); rest = sz - hd
                while rest > 0:
                    b = f.read(min(1 << 20, rest)); d.update(b); rest -= len(b)
                return d.hexdigest()
            pos += sz
    return None
# identificador de la ejecución: en Actions «<run_id>.<intento>» (un reintento es otra ejecución); en local, marca de tiempo
RUN_ID = (os.environ['GITHUB_RUN_ID'] + '.' + os.environ.get('GITHUB_RUN_ATTEMPT', '1')) if os.environ.get('GITHUB_RUN_ID') else time.strftime('local-%Y%m%d-%H%M%S')
def protege_entrega_previa(job_dir, jid, out_dir):
    man_p = f'{out_dir}/entrega.json'; mp4 = f'{out_dir}/{jid}.mp4'
    if not os.path.exists(mp4): return   # nada que apartar: no hay MP4 previo (un manifiesto de fallo anterior se sobrescribe)
    man = json.load(open(man_p)) if os.path.exists(man_p) else {}
    valido = bool(man.get('estado') == 'OK' and os.path.exists(mp4) and man.get('sha256') == sha256_archivo(mp4))
    dst = f'{job_dir}/master_valido' if valido else f'{job_dir}/master_sin_verificar'
    os.makedirs(dst, exist_ok=True)
    for n in archivos_entrega(jid, out_dir):
        src = f'{out_dir}/{n}'
        if os.path.exists(src): shutil.move(src, f'{dst}/{n}')
    log(f'  entrega previa apartada a {dst} ({"máster válido, SHA-256 coincide" if valido else "sin manifiesto válido"})')
def escribe_entrega(out_dir, **kw):
    d = dict(run=RUN_ID, **kw); json.dump(d, open(f'{out_dir}/entrega.json', 'w'), ensure_ascii=False, indent=1)
def cierra_entrega_ok(job_dir, jid, out_dir):
    final = f'{out_dir}/{jid}.mp4'; m = PU.lee_marca(job_dir, 'revision_ok') or {}
    lic = ''
    try: lic = open(f'{out_dir}/licencias_estado.txt', encoding='utf-8').readline().strip()
    except OSError: pass
    escribe_entrega(out_dir, id=jid, estado='OK', mp4=f'{jid}.mp4', sha256=sha256_archivo(final), bytes=os.path.getsize(final), sha256_carga_mdat=sha256_mdat(final), huella_revision=m.get('huella'),
                    alcance_revision=m.get('alcance'), cache_planos='cache_planos.json', licencias=lic, fecha=time.strftime('%Y-%m-%dT%H:%M:%S'))
def entrega_fallida(job_dir, motivo):
    """Una ejecución completa que no llega al final: no ofrece MP4. Si ya había creado uno, se aparta fuera de out/ (descartado)."""
    if os.environ.get('FABRICA_PART'): return
    try:
        job = json.load(open(f'{job_dir}/job.json')); jid = job['id']
        if job.get('stage') == 'cast': return
        out_dir = f'{job_dir}/out'; man_p = f'{out_dir}/entrega.json'
        if not os.path.exists(man_p) or json.load(open(man_p)).get('estado') != 'EN CURSO': return
        mp4 = f'{out_dir}/{jid}.mp4'; desc = None
        if os.path.exists(mp4):
            os.makedirs(f'{job_dir}/descartado', exist_ok=True); desc = f'{job_dir}/descartado/{jid}_{RUN_ID}.mp4'; shutil.move(mp4, desc)
        diag = [n for n in ('revision_global.json', 'sincronia.txt', 'edl.json', 'informe.txt', 'repeticiones.txt', 'cache_planos.json') if os.path.exists(f'{out_dir}/{n}')]
        escribe_entrega(out_dir, id=jid, estado='FALLIDA', mp4=None, motivo=str(motivo)[:600], diagnostico=diag, descartado=desc, fecha=time.strftime('%Y-%m-%dT%H:%M:%S'))
    except Exception as e: print('aviso: no se pudo escribir entrega.json:', e)

# ================= PRINCIPAL =================
def run(job_dir):
    job = json.load(open(f'{job_dir}/job.json')); U = job['units']
    job.setdefault('dir', job_dir)  # para el informe de generadores IA en licencias_estado.txt
    out_dir = f'{job_dir}/out'; wd = '/tmp/fabrica_work'; os.makedirs(out_dir, exist_ok=True); os.makedirs(f'{wd}/shots', exist_ok=True)
    U, _rec_ap, _rec_av = REC.insertar(job, U, job_dir); job['units'] = U; REC.reindexa(job, _rec_ap)  # recordatorio de suscripción: bloques de voz en su sitio (si el job lo activa)
    for _a in _rec_av: log('  aviso recordatorio:', _a)
    import prevuelo; prevuelo.exige(job_dir, job, audio_tambien=job.get('stage') != 'cast')  # pre-vuelo: tarjetas y locución fija, antes de gastar render
    if not os.environ.get('FABRICA_PART') and job.get('stage') != 'cast':
        protege_entrega_previa(job_dir, job['id'], out_dir); escribe_entrega(out_dir, id=job['id'], estado='EN CURSO', mp4=None, inicio=time.strftime('%Y-%m-%dT%H:%M:%S'))
    random.seed(job.get('seed', 7)); credits = []; MUST[:] = job.get('must', [])
    SRC.SEGURO = job.get('seguro', True)  # modo seguro por defecto (docs/RECURSOS.md)
    global GRADE, GRADE_PLANO
    th = CARDS.set_theme(job.get('theme', 'antiguo')); g = th.get('grade', 'calido'); GRADE = GRADES.get(g, g)
    global THEME_KEY; THEME_KEY = json.dumps(job.get('theme', 'antiguo'), sort_keys=True, default=str)
    gp = f'{job_dir}/grado_planos.json'
    if os.path.exists(gp):
        GRADE_PLANO = json.load(open(gp))
        log(f'  etalonaje por plano: {len(GRADE_PLANO)} unidades mapeadas')
    log(f'== piel: {th.get("uso", job.get("theme"))} · etalonaje {g}')
    br = job.get('brand', {}); BRAND.clear()
    if br.get('mosca', True): BRAND['mosca'] = os.path.join(ROOT, 'assets/brand/DocuVox_Mosca_1920x1080_alfa.png')
    log('== 1/5 audio: colocando voces, música y efectos')
    A = build_audio(job, U); credits += A['credits']
    _, bq, _ = LIC.revisa(A['credits'], job)
    for b in bq: log('  ! licencia música:', b)
    if bq and job.get('licencias') == 'estricto' and job.get('stage') != 'cast': raise RuntimeError('licencias: ' + '; '.join(bq))
    align_audio(job, U, A, job_dir, out_dir)
    BANDO.clear(); BANDO.update({k: tuple(v) for k, v in job.get('bando', {}).items()}); REUSE.update(job.get('reuse', {}))
    if job.get('anclas') and job.get('align'):
        import anclas as ANC; U = copy.deepcopy(U); ANC.planifica(job, U, A, out_dir, AL, log)
    log('== 2/5 guion visual'); shots = build_edl_sync(job, U, A) if job.get('align') else build_edl(job, U, A)
    if job.get('anclas') and job.get('align'): ANC.ajusta_contadores(job, shots, CARDS, out_dir, log)
    escribe_sincronia(out_dir, shots, evaluada=bool(job.get('align')))
    log(f'   {len(shots)} planos')
    _rb = REC.escribe(out_dir, A, job, A['end'] + 3)  # out/recordatorio.json: lo lee la revisión global
    if _rb:
        for _x in _rb[0]: log('  ✗ recordatorio:', _x)
        for _x in _rb[1]: log('  · recordatorio:', _x)
    # PUERTA ANTI-REPETICIÓN (regla del creador, 2-12-2026): nunca el mismo clip o imagen dos veces seguidas.
    import revision as REV
    rep = REV.repeticiones([dict(t=x['t'], spec=x['spec']) for x in shots])
    if rep:
        txt = '\n'.join(f'plano {i} repite el {j} (t={t:.0f}s): {m}' for j, i, t, m in rep)
        open(f'{out_dir}/repeticiones.txt', 'w').write(txt + '\n')
        log(f'  ✗ {len(rep)} planos repiten material de los {REV.VENTANA_REPETICION} anteriores (ver out/repeticiones.txt)')
        if job.get('stage') != 'cast' and not job.get('permitir_repeticion'):
            open(f'{out_dir}/informe.txt', 'w').write('\n'.join(LOG) + '\n')
            raise SystemExit('NO RENDERIZAR: hay planos que repiten el mismo clip/imagen. Corrige el casting (picks/reuse/partir_largos) y relanza.')
    qp = job.get('qpicks', {}); qsrc = {}
    if os.path.exists(f'{job_dir}/castq.json'): qsrc = json.load(open(f'{job_dir}/castq.json'))
    for k_, v_ in qp.items():
        QPICKS[k_] = [qsrc[k_][x] if isinstance(x, int) else x for x in v_ if not isinstance(x, int) or (k_ in qsrc and x < len(qsrc[k_]))]
    if job.get('stage') != 'cast':
        # REVISIÓN GLOBAL en la ruta real (engine.py jobs/<id>, la que lanza fabrica.yml): ya hay montaje, sincronía y recursos locales; todavía no se ha
        # buscado material, ni renderizado, ni exportado nada. Si falta evidencia o falla, el motor se detiene aquí explicando por qué.
        REV.puerta_global(job_dir, job, shots, out_dir)
    PU.exige(job_dir, job, 'casting' if job.get('stage') == 'cast' else 'render', edl=None if job.get('stage') == 'cast' else shots)
    if job.get('stage') == 'cast':
        r_ = cast(job, U, shots, out_dir, wd); PU.marca(job_dir, 'casting_ok'); PU.marca(job_dir, 'revision_ok', False); return r_
    picks = job.get('picks', {})
    global ENC, ABR
    if job.get('codec') == 'hevc': ENC = enc_hevc(job.get('max_kbps', 750)); ABR = job.get('audio_kbps', '112k')
    PART = os.environ.get('FABRICA_PART')
    log('== 3/5 buscando y descargando material')
    last = -1
    for n, s in enumerate(shots):
        try: s['res'] = resolve(s['spec'], s['d'], credits, picks.get(str(n)), t=s['t'])
        except Exception as e:
            log(f'  ! plano {n} ({s["spec"]}) -> {e}; uso alternativa')
            # Nunca una tarjeta de marca como relleno (regla del creador): otra imagen de la MISMA unidad que no sea vecina,
            # y si no hay, la frase que se oye en tarjeta de cita.
            vec = {json.dumps(shots[k]['spec'], sort_keys=True) for k in (n - 2, n - 1, n + 1, n + 2) if 0 <= k < len(shots)}
            alts = [x['spec'] for x in shots if x.get('unit') == s.get('unit') and x is not s and ('ai' in x['spec'] or 'file' in x['spec'])
                    and json.dumps(x['spec'], sort_keys=True) not in vec]
            alt = job.get('fallback') or alts or [{'card': {'type': 'quote', 'text': ' '.join(str(s.get('heard') or '').split())[:117] or '…'}}]
            s['res'] = resolve(alt[n % len(alt)], s['d'], credits)
        mv = random.choice([m for m in range(len(MOVES)) if m != last]); s['move'] = last = mv; s['n'] = n
    for name, q in job.get('overlays', {}).items():
        try:
            c = q if isinstance(q, dict) else candidates({'video': q, 'free': True}, n=1)[0]
            OVERLAYS[name] = use(c, credits)['path']
        except Exception as e: log('  aviso capa', name, e)
    # efectos automáticos: golpe de aire al entrar cada tarjeta, impacto en títulos
    extra = []
    # (por defecto, ninguno: el golpe de aire en cada tarjeta resultó chirriante y repetitivo en el episodio 2)
    auto = job.get('auto_sfx', {}); cap = job.get('sfx_max', 5)
    cache = {}; count = {}
    def sfx(q, db):
        count[q] = count.get(q, 0) + 1
        if count[q] > cap: raise RuntimeError(f'"{q}" ya sonó {cap} veces (sfx_max)')
        if q not in cache: cache[q] = gain_to(load(sfx_file(q, credits)), db)
        return cache[q]
    for s in shots:
        if s['res']['kind'] == 'card' and s['t'] > 1:
            q = auto.get('title') if s['res']['card']['type'] == 'title' else auto.get('card')
            if not q: continue
            try: y = sfx(q, -27 if 'boom' in q else -31); extra.append((int(max(0, s['t'] - 0.25) * SR), fade(y[:, :int(3 * SR)], 0.02, 0.8)))
            except Exception as e: log('  aviso sfx auto:', e)
    trs = job.get('tr_sfx', {'black': 'cinematic hit deep'})
    for s in shots:
        q = s['spec'].get('sfx')
        if q:
            q, db = (q, -30) if isinstance(q, str) else q
            try: y = sfx(q, db); extra.append((int(max(0, s['t'] - s['spec'].get('sfx_pre', .4)) * SR), fade(y[:, :int(s['d'] * SR + SR)], .05, .6)))
            except Exception as e: log('  aviso sfx plano:', e)
        if s.get('tr_in') in trs:
            try:
                y = sfx(trs[s['tr_in']], -28); pre = 0.6 if s['tr_in'] == 'flash' else 0.02
                extra.append((int(max(0, s['t'] - pre) * SR), fade(y[:, :int(2.5 * SR)], .02, .6)))
            except Exception as e: log('  aviso sfx transición:', e)
    if PART:
        k_, N_ = map(int, PART.split('/')); mine = [s for s in shots if s['n'] % N_ == k_]
        log(f'== parte {k_ + 1}/{N_}: {len(mine)} planos')
        with ThreadPoolExecutor(int(os.environ.get('FABRICA_THREADS', '2'))) as ex:
            for i_, f in enumerate([ex.submit(render_shot, s, f'{wd}/shots/{s["n"]:04d}.mp4', wd) for s in mine]):
                f.result()
                if i_ % 20 == 0: log(f'   plano {i_}/{len(mine)}')
        escribe_cache_log(f'{out_dir}/cache_planos_parte{k_}.json')
        log('FIN PARTE'); open(f'{out_dir}/informe_parte{k_}.txt', 'w').write('\n'.join(LOG) + '\n'); return
    log('== 4/5 mezcla final de audio'); mix_audio(A, extra, f'{wd}/doc.wav')
    if MEZCLA: json.dump(MEZCLA, open(f'{out_dir}/mezcla.json', 'w'), indent=1)
    log('== 4/5 renderizando planos')
    with ThreadPoolExecutor(int(os.environ.get('FABRICA_THREADS', '2'))) as ex:
        futs = [ex.submit(render_shot, s, f'{wd}/shots/{s["n"]:04d}.mp4', wd) for s in shots]
        for k, f in enumerate(futs):
            f.result()
            if k % 20 == 0: log(f'   plano {k}/{len(shots)}')
    escribe_cache_log(f'{out_dir}/cache_planos.json')
    log('== 5/5 montaje final')
    # trozos: [intro] + doc partido por inserciones
    inserts = sorted(job.get('inserts', []), key=lambda x: x['after_unit'])
    cuts = []
    for ins in inserts:
        e = next(x for x in A['tl'] if x['i'] == ins['after_unit']); cuts.append((e['t'] + e['d'], fetch(ins['file'])))
    bounds = [0] + [c[0] for c in cuts] + [A['end'] + 3]
    pieces = [fetch(p) for p in job.get('intro', ['assets/intro/docuvox.mp4'])]
    for k in range(len(bounds) - 1):
        a, b = bounds[k], bounds[k + 1]; fa, fb = round(a * FPS), round(b * FPS)
        lst = f'{wd}/part{k}.txt'
        open(lst, 'w').write(''.join(f"file '{wd}/shots/{s['n']:04d}.mp4'\n" for s in shots if fa <= round(s['t'] * FPS) < fb))
        sh(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', f'{wd}/v{k}.mp4'])
        sh(['ffmpeg', '-loglevel', 'error', '-y', '-i', f'{wd}/v{k}.mp4', '-ss', f'{fa / FPS:.3f}', '-t', f'{(fb - fa) / FPS:.3f}', '-i', f'{wd}/doc.wav',
            '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', ABR, '-ar', '48000', '-ac', '2', '-shortest', f'{wd}/m{k}.mp4'])
        pieces.append(f'{wd}/m{k}.mp4')
        if k < len(cuts): pieces.append(cuts[k][1])
    if job.get('brand', {}).get('outro', True):
        try: pieces.append(outro(job, shots, wd))
        except Exception as e: log('  aviso pantalla final:', e)
    norm = []
    for k, p in enumerate(pieces):  # piezas externas: mismas características que el doc
        if p.startswith(wd): norm.append(p); continue
        q = f'{wd}/ext{k}.mp4'
        sh(['ffmpeg', '-loglevel', 'error', '-y', '-i', p, '-vf', f'scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},format=yuv420p',
            *[x for x in ENC if x != '-an'], '-c:a', 'aac', '-b:a', ABR, '-ar', '48000', '-ac', '2', q]); norm.append(q)
    open(f'{wd}/final.txt', 'w').write(''.join(f"file '{p}'\n" for p in norm))
    final = f'{out_dir}/{job["id"]}.mp4'
    # -map_metadata -1 borra lo que arrastran los archivos de origen (cuenta, software, autor, GPS, fecha de cámara).
    # El máster que se sube no lleva más identificación que el nombre del canal.
    sh(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{wd}/final.txt', '-c', 'copy',
        '-map_metadata', '-1', '-metadata', 'title=' + str(job.get('titulo') or job['id']), '-metadata', 'artist=DocuVox',
        '-fflags', '+bitexact', '-movflags', '+faststart', final])
    # desplazamientos de tiempo por intro e inserciones (para subtítulos y capítulos)
    def dur(p): return float(sh(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p]).strip())
    intro_d = sum(dur(fetch(p)) for p in job.get('intro', ['assets/intro/docuvox.mp4'])); ins_d = [dur(c[1]) for c in cuts]
    def T(x): return x + intro_d + sum(d for (c, _), d in zip(cuts, ins_d) if x >= c)
    # subtítulos
    srt = []; n = 1
    for e in A['tl']:
        u = U[e['i']]
        if e['k'] not in ('N', 'P', 'R', 'T') or not u.get('text'): continue
        wu = A.get('words', {}).get(e['i'])
        if wu and wu['words']:  # subtítulos a la palabra: cada frase empieza cuando se dice
            ws = wu['words']; chunks = []; cur = []
            for w in ws:
                cur.append(w)
                if re.search(r'[.!?…:;]$', w['w']) or len(' '.join(x['w'] for x in cur)) > 78: chunks.append(cur); cur = []
            if cur: chunks.append(cur)
            vend = wu['off'] + e['d'] - e.get('va', 0)
            for c_, ch_ in enumerate(chunks):
                a = wu['off'] + ch_[0]['t']; b = (wu['off'] + chunks[c_ + 1][0]['t'] - 0.05) if c_ + 1 < len(chunks) else min(vend, a + 6)
                srt.append(f"{n}\n{srt_time(T(a))} --> {srt_time(T(max(b, a + 0.8)))}\n{' '.join(x['w'] for x in ch_)}\n"); n += 1
            continue
        txt = re.sub(r'\[[^\]]*\]', '', u['text']); sents = [s.strip() for s in re.split(r'(?<=[.!?…])\s+', txt.replace('\n', ' ')) if s.strip()]
        tot = sum(len(s) for s in sents); a = e['t']
        for s_ in sents:
            b = a + e['d'] * len(s_) / tot
            for chunk in [s_[i:i + 84] for i in range(0, len(s_), 84)] if len(s_) > 84 else [s_]:
                srt.append(f'{n}\n{srt_time(T(a))} --> {srt_time(T(b))}\n{chunk}\n'); n += 1
            a = b
    open(f'{out_dir}/{job["id"]}.srt', 'w').write('\n'.join(srt).replace('Pesóe', 'PSOE'))   # «Pesóe» solo para la voz; el texto visible dice PSOE
    chs = list(job.get('chapters', [])) + [dict(unit=i, title=(u.get('card') or {}).get('title', '')) for i, u in enumerate(U) if u['k'] == 'T' and u.get('chapter')]
    chs.sort(key=lambda c: c['unit'])
    ch = ['0:00 Introducción'] + [f"{int(T(next(x for x in A['tl'] if x['i'] == c['unit'])['t']) // 60)}:{int(T(next(x for x in A['tl'] if x['i'] == c['unit'])['t']) % 60):02d} {c['title']}" for c in chs]
    open(f'{out_dir}/capitulos.txt', 'w').write('\n'.join(ch) + '\n')
    seen = set(); cr = []
    for kind, c in credits:
        if c['id'] in seen: continue
        seen.add(c['id']); cr.append(f"- [{kind}] {c.get('credit','')} · {c.get('license','')} · {c.get('page','')}")
    open(f'{out_dir}/creditos.txt', 'w').write('Material de archivo y sonido (licencias abiertas):\n' + '\n'.join(cr) + '\n')
    ok, bq, av = LIC.escribe(out_dir, credits, job)
    log(f"== licencias: PUBLICAR {'SÍ' if ok else 'NO'} · {len(bq)} bloqueos · {len(av)} avisos (licencias_estado.txt)")
    for b in bq: log('  ! bloqueo:', b)
    # hoja de control: un fotograma cada ~25 s
    D = dur(final); k = 0
    for x in np.linspace(3, D - 3, 24):
        sh(['ffmpeg', '-loglevel', 'error', '-y', '-ss', f'{x:.1f}', '-i', final, '-frames:v', '1', '-vf', 'scale=480:-1', f'{wd}/c{k:02d}.jpg']); k += 1
    ims = [Image.open(f'{wd}/c{i:02d}.jpg') for i in range(k)]; w_, h_ = ims[0].size
    sheet = Image.new('RGB', (w_ * 4, h_ * 6))
    for i, im in enumerate(ims): sheet.paste(im, ((i % 4) * w_, (i // 4) * h_))
    sheet.save(f'{out_dir}/control.jpg', quality=80)
    json.dump([dict(n=s['n'], t=round(s['t'], 2), d=round(s['d'], 2), unit=s['unit'], heard=s.get('heard', ''), spec=s['spec']) for s in shots], open(f'{out_dir}/edl.json', 'w'), ensure_ascii=False, indent=0)
    try: sync_sheets(shots, wd, out_dir)
    except Exception as e: log('  aviso hoja de sincronía:', e)
    make_thumbs(job, out_dir)
    log(f'FIN: {final} · {D/60:.1f} min · {os.path.getsize(final)/1e6:.0f} MB')
    cierra_entrega_ok(job_dir, job['id'], out_dir)
    PU.marca(job_dir, 'render_hecho')
    open(f'{out_dir}/informe.txt', 'w').write('\n'.join(LOG) + '\n')

if __name__ == '__main__':
    try: run(sys.argv[1])
    except SystemExit as e:
        if e.code not in (0, None): entrega_fallida(sys.argv[1], e.code)
        raise
    except Exception:
        entrega_fallida(sys.argv[1], traceback.format_exc()[-400:]); traceback.print_exc(); os.makedirs(f'{sys.argv[1]}/out', exist_ok=True)
        open(f'{sys.argv[1]}/out/informe.txt', 'w').write('\n'.join(LOG) + '\n\nERROR:\n' + traceback.format_exc()); sys.exit(1)
