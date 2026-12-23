#!/usr/bin/env bash
# ./build.sh            full 1080x1920 render, about 25 to 60 minutes on 2 cores
# ./build.sh preview    small, fast version of the whole Reel for checking timing (about 4 minutes)
set -e
cd "$(dirname "$0")"
MODE=${1:-full}; N=$(nproc)
gcc -O3 -march=native -ffast-math sim.c -o sim -lm
gcc -O3 -march=native -ffast-math -mprefer-vector-width=512 -shared -fPIC rend.c -o rend.so -lm
./sim 560 1.9 17.1 sim.bin                       # frames, first doubling (s), glass breaks (s)
[ -s voice/v_d.wav ] || python3 voice.py
python3 score.py && python3 sfx.py               # score.wav, then mix.wav + cnt.npy + vt.json
if [ "$MODE" = preview ]; then D=frames_preview; A=".3334 3"; else D=frames; A="1 0"; fi
for i in $(seq 0 $((N-1))); do python3 drive.py r $i $N $A $D & done; wait
python3 comp.py v $D "out_$MODE.mp4"             # counter, captions, grade, sound
echo "done: out_$MODE.mp4"
