#!/bin/bash
# uso: entregar.sh <id> <carpeta_out> <destino> <identificador_de_la_ejecución>
# Prepara en <destino> lo que se publicará. Comprueba ANTES de partir el vídeo que el MP4 es el que declara el entrega.json de ESTA ejecución.
# Si no lo es: no hay MP4 en la entrega (solo diagnóstico) y se usa la rama «-fallo», así el último máster válido no se toca. Última línea de salida: la rama.
J=$1; O=$2; D=$3; RUN=$4; HERE=$(dirname "$(readlink -f "$0")")
mkdir -p "$D"; cp -a "$O"/. "$D"/ 2>/dev/null
cd "$D" || exit 2
if python3 "$HERE/verifica_entrega.py" . "$J" --run "$RUN" > verificacion_entrega.txt 2>&1; then R=out-$J
else
  R=out-$J-fallo
  rm -f "$J.mp4" "$J.srt" capitulos.txt creditos.txt creditos_publicos.txt licencias.json licencias_estado.txt locucion_cierre.txt control.jpg
fi
cat verificacion_entrega.txt >&2
if [ -f "$J.mp4" ]; then sha256sum "$J.mp4" > "$J.mp4.sha256"; split -b 90M -d "$J.mp4" "$J.mp4.part"; rm "$J.mp4"; fi
echo "$R"
