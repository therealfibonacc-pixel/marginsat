#!/usr/bin/env bash
# Render one Reel start to finish:  ./render.sh ../reels/04-one-plus-one
# Output: <reel folder>/out.mp4 (1080x1920, 30 fps). WORKERS=2 by default.
# FRAMES=60 ./render.sh ... renders just the first 60 frames as a quick test.
set -euo pipefail
KIT="$(cd "$(dirname "$0")" && pwd)"; R="$(cd "$1" && pwd)"; W="${WORKERS:-2}"
[ -f "$KIT/engine/render.so" ] || "$KIT/setup.sh" engine
cd "$R"; mkdir -p parts; N="${FRAMES:-$(python3 -c "from timeline import N;print(N)")}"
echo "$N frames on $W workers"; export OMP_NUM_THREADS="${OMP_NUM_THREADS:-1}"
pids=()
for ((i=0;i<W;i++)); do a=$((N*i/W)); b=$((N*(i+1)/W)); python3 film.py "parts/p$i" "$a" "$b" > "parts/p$i.log" 2>&1 & pids+=($!); done
for p in "${pids[@]}"; do wait "$p" || { echo "A worker failed. See $R/parts/*.log"; exit 1; }; done
: > parts/list.txt; for ((i=0;i<W;i++)); do echo "file p$i.mp4" >> parts/list.txt; done
ffmpeg -y -loglevel error -f concat -safe 0 -i parts/list.txt -c copy parts/silent.mp4
python3 mix.py
if [ -n "${FRAMES:-}" ]; then ffmpeg -y -loglevel error -i mix.wav -t "$(python3 -c "print($N/30)")" parts/cut.wav && mv parts/cut.wav mix.wav; fi
"$KIT/engine/master.sh" mix.wav parts/silent.mp4 out.mp4
echo "Done: $R/out.mp4"
