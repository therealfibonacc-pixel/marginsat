#!/usr/bin/env bash
# master.sh mix.wav picture.mp4 out.mp4   -> evens loudness to about -14 LUFS with a clean limiter
set -euo pipefail
I=$(ffmpeg -hide_banner -i "$1" -af ebur128 -f null - 2>&1 | grep -E "^ +I:" | tail -1 | awk '{print $2}')
G=$(python3 -c "print(round(-14-($I),2))")
ffmpeg -y -loglevel error -i "$2" -i "$1" -map 0:v -map 1:a -c:v libx264 -crf 17 -preset veryfast -maxrate 20M -bufsize 30M -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 \
  -af "volume=${G}dB,aresample=192000,alimiter=limit=0.79:attack=4:release=80:level=false,aresample=48000" -c:a aac -b:a 256k -movflags +faststart "$3"
