#!/usr/bin/env python3
"""Lee el wikitexto de fichas de Commons y devuelve plantillas de licencia/autor/fuente. Uso: licencia_ficha.py salida.json 'File:A' 'File:B'..."""
import sys, os, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sources as S
out=sys.argv[1]; res={}
for t in sys.argv[2:]:
    j=S._json('https://commons.wikimedia.org/w/api.php?action=query&prop=revisions&rvprop=content&rvslots=main&format=json&titles='+S.urllib.parse.quote(t))
    pg=list(j['query']['pages'].values())[0]; txt=pg['revisions'][0]['slots']['main']['*']
    res[t]=txt[:2500]; print(t,'\n',txt[:1500],'\n-----')
json.dump(res,open(out,'w'),ensure_ascii=False,indent=1)
