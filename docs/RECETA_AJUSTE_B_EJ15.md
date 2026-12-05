# Receta exacta del ajuste final de B (Ej15 · Lehman, tramo u58–77)

Motor: render único de `ej15b` en Actions (ejecución 47512836219), salida `ej15b.mp4` (HEVC, 284,58 s).
Medido contra A (`fabrica/medir_desfase.py`, correlación de envolvente): la locución de B llegaba **0,18 s antes** que la de A en todo el tramo
(A−B = +0,18 s constante) y B duraba 3,4 s más (cola de música tras la última palabra).

Ajuste (edición de silencio/música; NO es un render del motor):

```
ffmpeg -y -i ej15b.mp4 \
  -vf "tpad=start_duration=0.18:start_mode=clone" \
  -af "adelay=180:all=1,afade=t=out:st=279.9:d=1.3" \
  -t 281.21 -c:v libx264 -preset veryfast -crf 19 -pix_fmt yuv420p -c:a aac -b:a 192k B_tramo.mp4
```
- `tpad ... clone` 0,18 s: repite el primer fotograma (tarjeta «FIN DE MES»).  `adelay=180`: 0,18 s de silencio delante.
- `-t 281.21`: la duración exacta de A (281,21 s de audio; 281,24 s de contenedor).  `afade` 279,9 s, 1,3 s: sustituye la cola de música cortada.
- Resultado: A−B = 0,00 s en inicio, «Era suyo» y final. Duración B 281,24 s. Sonoridad −16,2 LUFS (A −16,0), pico −1,1 dBFS (A −1,3).
- Orígenes: B1 (1.er render, con el silencio de Fuld mal colocado, +0,60 s tras la cita) se conserva como caso de regresión del pre-vuelo de audio.
