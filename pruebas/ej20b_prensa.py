#!/usr/bin/env python3
"""EJ20-B · descarga de prensa de julio de 1936 (UCM CC BY 4.0; prensa histórica MCU, dominio público) a /tmp/pc."""
import os, time, urllib.request
OUT = '/tmp/pc/prensa'; os.makedirs(OUT, exist_ok=True)
UA = {'User-Agent': 'Mozilla/5.0 (DocuVox fabrica; investigacion historica)'}
F = {
 'ahora_19360714.pdf': 'https://patrimoniodigital.ucm.es/files/original/245e380e0e6a965e06f4a278a3092b7462752ec1.pdf',
 'ahora_19360714_p1.jpg': 'https://patrimoniodigital.ucm.es/files/large/245e380e0e6a965e06f4a278a3092b7462752ec1.jpg',
 'politica_19360714.pdf': 'https://www.mcu.es/ccbae/catalogo_imagenes/grupo.do?path=43829',
 'politica_19360716.pdf': 'https://www.mcu.es/ccbae/catalogo_imagenes/grupo.do?path=43831',
 'almudaina_19360719.pdf': 'https://prensahistorica.mcu.es/es/catalogo_imagenes/grupo.do?path=74608',
 'almudaina_19360718.pdf': 'https://prensahistorica.mcu.es/es/catalogo_imagenes/grupo.do?path=74607',
}
log = []
for n, u in F.items():
    for k in range(4):
        try:
            r = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=120); b = r.read()
            open(f'{OUT}/{n}', 'wb').write(b); log.append(f'{n} ok {len(b)} {r.headers.get("Content-Type")}'); break
        except Exception as e:
            log.append(f'{n} intento {k}: {e}'); time.sleep(30 * (k + 1))
    time.sleep(20)
open(f'{OUT}/log.txt', 'w').write('\n'.join(log)); print('\n'.join(log))
