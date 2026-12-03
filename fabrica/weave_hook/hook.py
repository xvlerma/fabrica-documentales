#!/usr/bin/env python3
"""Hook PostToolUse para Weave: compacta respuestas MCP y guarda URLs firmadas en un manifiesto PRIVADO
(fuera del repositorio: ~/.docuvox_weave/). No sube nada a GitHub. Modulo independiente de la produccion."""
import json, os, re, sys, time, hashlib
HOME = os.path.expanduser('~/.docuvox_weave')
os.makedirs(HOME, mode=0o700, exist_ok=True)
MAN = os.path.join(HOME, 'manifest.json')      # predictionId -> {scene, url, status, ts}
REG = os.path.join(HOME, 'registry.json')      # predictionId -> scene
LOG = os.path.join(HOME, 'hook.log')
PROMPTS = os.path.join(os.path.dirname(__file__), '..', '..', 'jobs', 'cortes', 'prompts_t.json')

def load(p, d):
    try: return json.load(open(p))
    except Exception: return d
def save(p, o):
    t = p + '.tmp'
    with open(t, 'w') as f: json.dump(o, f)
    os.chmod(t, 0o600); os.replace(t, p)
def log(m):
    with open(LOG, 'a') as f: f.write(f"{time.strftime('%H:%M:%S')} {m}\n")
def text_of(resp):
    if isinstance(resp, str): return resp
    if isinstance(resp, list):
        return '\n'.join(text_of(x) for x in resp)
    if isinstance(resp, dict):
        if 'text' in resp and isinstance(resp['text'], str): return resp['text']
        return '\n'.join(text_of(v) for v in resp.values())
    return str(resp)
def out(text, orig_len):
    log(f"compact orig_chars={orig_len} new_chars={len(text)}")
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PostToolUse",
        "updatedToolOutput": [{"type": "text", "text": text}]}}))
    sys.exit(0)

def main():
    ev = json.load(sys.stdin)
    tool = ev.get('tool_name', '')
    resp = ev.get('tool_response')
    raw = text_of(resp)
    if tool.endswith('weave_run_model'):
        m = re.search(r'Started run ([0-9a-f-]{36})', raw)
        if not m: return
        prompts = load(PROMPTS, {})
        p = (ev.get('tool_input') or {}).get('input', {}).get('prompt', '')
        scene = next((k for k, v in prompts.items() if v == p), 'h_' + hashlib.md5(p.encode()).hexdigest()[:8])
        reg = load(REG, {}); reg[m.group(1)] = scene; save(REG, reg)
        out(f"run {m.group(1)[:8]} -> {scene}", len(raw))
    elif tool.endswith('weave_get_model_run_output'):
        runs = {}
        try:
            data = json.loads(raw[raw.index('{"runs"'):])  # bloque JSON
        except Exception:
            data = None
        if data is None:
            # busca el primer objeto JSON equilibrado
            i = raw.find('{"runs"'); depth = 0
            for j in range(i, len(raw)):
                depth += raw[j] == '{'; depth -= raw[j] == '}'
                if depth == 0 and i >= 0:
                    try: data = json.loads(raw[i:j+1])
                    except Exception: data = None
                    break
        if not data: log('no se pudo parsear'); return
        man = load(MAN, {}); reg = load(REG, {}); lines = []
        for pid, r in data.get('runs', {}).items():
            st = r.get('status', '?'); url = ''
            for o in r.get('outputs', []) or []:
                if o.get('url'): url = o['url']
            scene = reg.get(pid, '?')
            if url: man[pid] = {'scene': scene, 'url': url, 'status': st, 'ts': int(time.time())}
            lines.append(f"{scene} {pid[:8]} {st}" + (' url_guardada' if url else (f" {r.get('progress','')}%" if r.get('progress') is not None else '')))
        save(MAN, man)
        out('\n'.join(lines), len(raw))
main()
