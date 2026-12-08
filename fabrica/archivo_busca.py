#!/usr/bin/env python3
"""Busca candidatos de archivo en Wikimedia Commons (fotos con ficha) y lista vídeos de YouTube con yt-dlp.
Uso: archivo_busca.py commons <jobdir> "<q1>|<q2>|..."   -> jobdir/archivo/cands/<slug>/NN.jpg + cands.json (autor, licencia, página)
     archivo_busca.py ytlist <jobdir> "<q1>|<q2>"        -> jobdir/archivo/yt_lista.json (id, título, canal, duración, fecha)
     archivo_busca.py ytget  <jobdir> "<id>:<ini>:<dur>:<nombre>|..." -> jobdir/archivo/video/<nombre>.mp4 + ficha .json (medio, URL, fecha)"""
import sys, os, json, re, subprocess, urllib.request, urllib.parse
mode, job, arg = sys.argv[1], sys.argv[2], sys.argv[3]
base = os.path.join(job, 'archivo'); os.makedirs(base, exist_ok=True)
UA = {'User-Agent': 'DocuVoxFabrica/1.0 (https://github.com/xvlerma/fabrica-documentales)'}
def slug(s): return re.sub(r'[^a-z0-9]+', '_', s.lower()).strip('_')[:40]
def get(u):
    return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60).read()
if mode == 'commons':
    out = {}
    for q in arg.split('|'):
        u = ('https://commons.wikimedia.org/w/api.php?action=query&format=json&generator=search&gsrnamespace=6&gsrlimit=12&gsrsearch='
             + urllib.parse.quote(q) + '&prop=imageinfo&iiprop=url|extmetadata|size|mime&iiurlwidth=1600')
        try: d = json.loads(get(u))
        except Exception as e: print('ERR', q, e); continue
        pages = sorted(d.get('query', {}).get('pages', {}).values(), key=lambda p: p.get('index', 0))
        lst = []; sd = os.path.join(base, 'cands', slug(q)); os.makedirs(sd, exist_ok=True)
        for p in pages:
            ii = (p.get('imageinfo') or [{}])[0]; m = ii.get('extmetadata', {})
            if ii.get('mime', '') not in ('image/jpeg', 'image/png'): continue
            f = lambda k: re.sub('<[^>]+>', '', (m.get(k) or {}).get('value', '')).strip()
            n = len(lst); fn = f'{sd}/{n:02d}.jpg'
            try: open(fn, 'wb').write(get(ii.get('thumburl') or ii['url']))
            except Exception as e: print('dl', p['title'], e); continue
            lst.append(dict(file=fn, title=p['title'], page=ii.get('descriptionurl'), author=f('Artist'), license=f('LicenseShortName'),
                            date=f('DateTimeOriginal') or f('DateTime'), desc=f('ImageDescription')[:200], w=ii.get('width'), h=ii.get('height')))
        out[q] = lst; print(q, len(lst))
    json.dump(out, open(os.path.join(base, 'cands.json'), 'w'), ensure_ascii=False, indent=1)
elif mode == 'vidsearch':
    out = {}
    for q in arg.split('|'):
        r = {}
        try:
            u = ('https://commons.wikimedia.org/w/api.php?action=query&format=json&generator=search&gsrnamespace=6&gsrlimit=10&gsrsearch='
                 + urllib.parse.quote(q + ' filetype:video') + '&prop=imageinfo&iiprop=url|extmetadata|mime|size')
            d = json.loads(get(u)); r['commons'] = [dict(t=p['title'], mime=(p.get('imageinfo') or [{}])[0].get('mime'), url=(p.get('imageinfo') or [{}])[0].get('descriptionurl')) for p in d.get('query', {}).get('pages', {}).values()]
        except Exception as e: r['commons'] = str(e)
        try:
            u = 'https://archive.org/advancedsearch.php?q=' + urllib.parse.quote(q + ' AND mediatype:movies') + '&fl[]=identifier&fl[]=title&fl[]=licenseurl&rows=10&output=json'
            r['ia'] = [dict(id=x['identifier'], t=x.get('title'), lic=x.get('licenseurl')) for x in json.loads(get(u))['response']['docs']]
        except Exception as e: r['ia'] = str(e)
        try:
            r['rtve'] = json.loads(get('https://www.rtve.es/api/buscador?q=' + urllib.parse.quote(q) + '&type=video&size=10'))
        except Exception as e: r['rtve'] = str(e)[:200]
        out[q] = r; print(q, {k: (len(v) if isinstance(v, list) else str(v)[:80]) for k, v in r.items()})
    json.dump(out, open(os.path.join(base, 'vid_lista.json'), 'w'), ensure_ascii=False, indent=1)
elif mode == 'iameta':
    out = {}
    for i in arg.split('|'):
        try:
            m = json.loads(get('https://archive.org/metadata/' + i))
            out[i] = dict(titulo=m.get('metadata', {}).get('title'), lic=m.get('metadata', {}).get('licenseurl'), desc=(m.get('metadata', {}).get('description') or '')[:600],
                          files=[(f['name'], f.get('size'), f.get('length')) for f in m.get('files', []) if f['name'].lower().endswith(('.mp4', '.mpg', '.ogv', '.webm', '.mp3', '.srt', '.vtt'))][:8])
        except Exception as e: out[i] = str(e)[:100]
        print(i, str(out[i])[:150])
    json.dump(out, open(os.path.join(base, 'ia_meta.json'), 'w'), ensure_ascii=False, indent=1)
elif mode == 'ytlist':
    out = {}
    for q in arg.split('|'):
        r = subprocess.run(['yt-dlp', '--flat-playlist', '-J', f'ytsearch8:{q}'], capture_output=True, text=True)
        try:
            d = json.loads(r.stdout)
            out[q] = [dict(id=e['id'], title=e.get('title'), canal=e.get('channel') or e.get('uploader'), dur=e.get('duration'), views=e.get('view_count')) for e in d.get('entries', [])]
        except Exception: out[q] = dict(error=r.stderr[-400:])
        print(q, len(out[q]) if isinstance(out[q], list) else out[q])
    json.dump(out, open(os.path.join(base, 'yt_lista.json'), 'w'), ensure_ascii=False, indent=1)
else:
    vd = os.path.join(base, 'video'); os.makedirs(vd, exist_ok=True)
    for it in arg.split('|'):
        vid, ini, dur, name = it.split(':')
        meta = subprocess.run(['yt-dlp', '-J', '--no-playlist', f'https://www.youtube.com/watch?v={vid}'], capture_output=True, text=True)
        try: m = json.loads(meta.stdout)
        except Exception: print('ERR meta', vid, meta.stderr[-300:]); continue
        tmp = f'/tmp/{vid}.mp4'
        r = subprocess.run(['yt-dlp', '--no-playlist', '-f', 'bv*[height<=720]+ba/b[height<=720]', '--merge-output-format', 'mp4', '-o', tmp, f'https://www.youtube.com/watch?v={vid}'], capture_output=True, text=True)
        if not os.path.exists(tmp): print('ERR dl', vid, r.stderr[-300:]); continue
        out = f'{vd}/{name}.mp4'
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', ini, '-t', dur, '-i', tmp, '-an', '-vf', 'scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2,fps=25,format=yuv420p', '-c:v', 'libx264', '-crf', '20', out], check=True)
        json.dump(dict(video_id=vid, url=f'https://www.youtube.com/watch?v={vid}', titulo=m.get('title'), canal=m.get('channel') or m.get('uploader'),
                       fecha=m.get('upload_date'), licencia_youtube=m.get('license'), ini=ini, dur=dur, autorizacion='uso autorizado por el creador (Joaquín), 8-12-2026, bajo su responsabilidad'),
                  open(f'{vd}/{name}.json', 'w'), ensure_ascii=False, indent=1)
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', str(float(dur) / 2), '-i', out, '-frames:v', '1', '-vf', 'scale=640:-2', f'{vd}/{name}.jpg'])
        print('ok', name, m.get('title'))
