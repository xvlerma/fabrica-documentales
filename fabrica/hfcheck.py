import os, json, urllib.request, urllib.error
tok = os.environ.get('HF_TOKEN')
if not tok: raise SystemExit('HF_TOKEN no llega al workflow')
req = urllib.request.Request('https://huggingface.co/api/whoami-v2', headers={'Authorization': f'Bearer {tok}'})
try:
    d = json.loads(urllib.request.urlopen(req, timeout=30).read())
    print('OK usuario:', d.get('name'), '| email verificado:', d.get('emailVerified'), '| plan:', (d.get('plan') or 'free'))
    print('permisos del token:', json.dumps(d.get('auth', {}).get('accessToken', {}).get('role'), ensure_ascii=False))
except urllib.error.HTTPError as e:
    print('FALLO', e.code, e.read().decode()[:300])
