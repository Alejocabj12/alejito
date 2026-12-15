#!/usr/bin/env bash
# Junta todo para Remotion y renderiza el MP4 final de un video.
# Uso (Git Bash, desde milenium-sorteo/):  herramientas/armar.sh tele [premio]
#   1) fondo PNG de Blender → remotion/public/<video>/fondo.mp4 (H.264 casi sin pérdida)
#   2) premio girando → remotion/public/<video>/premio/
#   3) mezcla de audio → remotion/public/<video>/mezcla.wav
#   4) render de Remotion → salida/milenium-sorteo-<n>-<video>.mp4 (1080×1920, 30 fps, 15 Mbps)
set -euo pipefail
VIDEO="$1"
PREMIO="${2:-$VIDEO}"
declare -A NUM=([tele]=1 [aire]=2 [parlante]=3 [lunch]=4)
declare -A COMP=([tele]=Tele [aire]=Aire [parlante]=Parlante [lunch]=Lunch)
PUB="remotion/public/$VIDEO"
mkdir -p "$PUB/premio" salida
ffmpeg -v error -y -framerate 30 -start_number 1 -i "build/$VIDEO/fondo/%04d.png" \
  -c:v libx264 -preset slow -crf 10 -pix_fmt yuv420p -movflags +faststart "$PUB/fondo.mp4"
cp build/premios/"$PREMIO"/*.png "$PUB/premio/"
cp "audio/$VIDEO/mezcla.wav" "$PUB/mezcla.wav"
OUT="salida/milenium-sorteo-${NUM[$VIDEO]}-$VIDEO.mp4"
TMP="build/$VIDEO/remotion.mp4"
(cd remotion && npx remotion render "${COMP[$VIDEO]}" "../$TMP" --codec=h264 --crf=12 \
  --audio-codec=aac --audio-bitrate=256k --pixel-format=yuv420p --concurrency=4)
# pasada final: 15 Mbps parejos (lo que pide Instagram para no recomprimir feo)
ffmpeg -v error -y -i "$TMP" -c:v libx264 -preset slow -b:v 15M -minrate 15M -maxrate 15M -bufsize 15M \
  -x264-params nal-hrd=cbr -pix_fmt yuv420p -r 30 -c:a copy -movflags +faststart "$OUT"
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,bit_rate -show_entries format=duration,bit_rate \
  -of compact "$OUT"
