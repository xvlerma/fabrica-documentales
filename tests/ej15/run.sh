#!/bin/sh
# Regresión del pre-vuelo (Ej15). Desde la raíz del repo.
set -e; T=$(mktemp -d); cp -r fabrica $T/motor_viejo; cp tests/ej15/cards_sin_kw.py $T/motor_viejo/cards.py
python3 $T/motor_viejo/prevuelo.py tarjetas jobs/ej15b && echo "FALLO: debía fallar" && exit 1 || echo "OK: falla con el motor sin kw"
python3 fabrica/prevuelo.py tarjetas jobs/ej15b
mkdir -p $T/v1 && python3 - "$T" <<'PY'
import json,sys,os
j=json.load(open('tests/ej15/job_ej15b_v1_silencio_mal_colocado.json')); j['locucion_fija']={'ref':'jobs/ej15b/ref_crisis2008_job.json','tol':0.15}
json.dump(j,open(sys.argv[1]+'/v1/job.json','w'))
PY
python3 fabrica/prevuelo.py audio $T/v1 && echo "FALLO: debía fallar" && exit 1 || echo "OK: detecta el desfase"
