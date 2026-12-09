@echo off
chcp 65001 >nul
setlocal EnableDelayedExpansion
title DocuVox - Descarga de clips del informe UCO
set "DEST=%USERPROFILE%\Desktop\CLAUDE\DocuVox\Los 22 episodios UCO\clips_origen"
if not exist "%DEST%" mkdir "%DEST%"
cd /d "%DEST%"
echo Carpeta de destino: %CD%
echo.

rem --- yt-dlp (descarga oficial desde GitHub) ---
if not exist yt-dlp.exe (
  echo Descargando yt-dlp...
  curl -L -s -o yt-dlp.exe https://github.com/yt-dlp/yt-dlp/releases/latest/download/yt-dlp.exe
) else (
  yt-dlp.exe -U >nul 2>nul
)

rem --- ffmpeg (para unir imagen y sonido) ---
set "FF=%CD%\ffmpeg\bin"
if not exist "%FF%\ffmpeg.exe" (
  echo Descargando ffmpeg ^(unos 150 MB, solo la primera vez^)...
  curl -L -s -o ffmpeg.zip https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/ffmpeg-master-latest-win64-gpl.zip
  tar -xf ffmpeg.zip
  if exist ffmpeg rmdir /s /q ffmpeg
  ren ffmpeg-master-latest-win64-gpl ffmpeg
  del ffmpeg.zip
)

if exist fallos.txt del fallos.txt
echo.
echo === Descargando los videos (frase a frase se cortan despues en GitHub) ===
call :get piwvaGO7pEY 720 "TRECE 2-12-2026 Aldama"
call :get RpDRfpXQBIo 720 "TRECE El Cascabel 2-12-2026 Aldama"
call :get C9tK8byBGdM 720 "Telemadrid 23-6-2026 Aldama"
call :get wMNqqEGVNls 480 "Aldama Telemadrid octubre 2026 (copia)"
call :get V7cJcuzlogA 720 "Aldama en X noche electoral (copia)"
call :get QYsjiPIlbKY 720 "Aldama Telecinco 22-6-2026 (copia)"
call :get -mA2G2tCaRM 720 "Koldo Garcia desde la carcel"
call :get nv8mW7Olj-I 720 "Sanchez 29-4-2024 (El Espanol)"
call :get LApU5GO6jUE 720 "Marlaska 3-12-2026 (El Espanol)"

echo.
echo === Resultado ===
dir /b v_*.mp4 2>nul
if exist fallos.txt (
  echo.
  echo NO se pudieron descargar:
  type fallos.txt
  echo Si fallan por "confirm you're not a bot": cierra Chrome del todo y vuelve a ejecutar este archivo ^(usa tu sesion de Chrome^).
) else (
  echo.
  echo Todo descargado. Avisa a Claude y los corta por frases.
)
echo.
pause
exit /b

:get
set "ID=%~1"
if exist "v_%ID%.mp4" ( echo ya existe %ID% & goto :eof )
echo.
echo ^>^> %ID%  %~3
yt-dlp.exe --no-playlist --ffmpeg-location "%FF%" -f "bv*[height<=%~2]+ba/b[height<=%~2]/b" --merge-output-format mp4 -o "v_%ID%.%%(ext)s" "https://www.youtube.com/watch?v=%ID%"
if not exist "v_%ID%.mp4" (
  echo Reintento con la sesion de Chrome...
  yt-dlp.exe --no-playlist --cookies-from-browser chrome --ffmpeg-location "%FF%" -f "bv*[height<=%~2]+ba/b[height<=%~2]/b" --merge-output-format mp4 -o "v_%ID%.%%(ext)s" "https://www.youtube.com/watch?v=%ID%"
)
if not exist "v_%ID%.mp4" echo %ID% %~3>>fallos.txt
goto :eof
