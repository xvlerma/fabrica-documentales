#!/usr/bin/env python3
"""Importa una tanda GPT de Weave: importar_tanda.py jobs/<id> <n_tanda> <zip>
Descomprime en carpeta aislada, comprueba que no hay duplicados, mueve a ai_free_reemplazadas las imagenes previas de
esas claves (nunca se pierden), importa con importar.py (por orden, conteo verificado) y deja hojas en verificacion_weave/."""
import sys,os,json,csv,zipfile,hashlib,shutil,subprocess,tempfile
J,n,z=sys.argv[1],int(sys.argv[2]),sys.argv[3]
T=json.load(open(f'{J}/tandas/tanda_{n:02d}.json'))
d=tempfile.mkdtemp(prefix=f'tanda{n}_'); zipfile.ZipFile(z).extractall(d)
fs=sorted(os.listdir(d))
h={hashlib.md5(open(f'{d}/{x}','rb').read()).hexdigest() for x in fs}
if len(fs)!=len(T['claves']) or len(h)!=len(fs): sys.exit(f'ABORTA: {len(fs)} archivos, {len(h)} unicos, esperados {len(T["claves"])}')
rec=json.load(open(f'{J}/recursos.json'))['ai']; os.makedirs(f'{J}/ai_free_reemplazadas',exist_ok=True); mv=0
for k in T['claves']:
    p=f'{J}/ai_free/{k}.jpg'
    if os.path.exists(p): shutil.move(p,f'{J}/ai_free_reemplazadas/{k}.jpg'); mv+=1
c=f'{d}.csv'
with open(c,'w',newline='') as f:
    w=csv.writer(f); w.writerow(['orden','clave','prompt'])
    for i,(k,p) in enumerate(zip(T['claves'],T['prompts'])): w.writerow([i+1,k,p])
print('reemplazadas movidas:',mv)
r=subprocess.run([sys.executable,'-I',os.path.join(os.path.dirname(os.path.abspath(__file__)),'importar.py'),J,d,'--csv',c],capture_output=True,text=True); print(r.stdout[-300:],r.stderr[-300:])
