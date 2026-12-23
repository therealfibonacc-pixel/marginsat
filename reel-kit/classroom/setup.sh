#!/usr/bin/env bash
# ./setup.sh          python packages + the renderer
# ./setup.sh engine   just compile the renderer
# ./setup.sh voices   voice models too (about 550 MB, only needed for new lines)
# ./setup.sh scene    Blender as a python package (only needed to rebuild the classroom)
set -euo pipefail
KIT="$(cd "$(dirname "$0")" && pwd)"; cd "$KIT"
if [ "${1:-all}" != engine ]; then pip install -r requirements.txt; fi
F="-O3 -march=native -ffast-math -fopenmp -shared -fPIC"
gcc $F engine/render.c -o engine/render.so -lm
if [ "${1:-}" = scene ]; then pip install bpy; fi
if [ "${1:-}" = voices ]; then
  pip install sherpa-onnx kokoro-onnx librosa soxr speechmos
  mkdir -p models && cd models
  K=https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0
  S=https://github.com/k2-fsa/sherpa-onnx/releases/download
  [ -f kokoro.onnx ] || curl -L -o kokoro.onnx $K/kokoro-v1.0.onnx
  [ -f voices.bin ]  || curl -L -o voices.bin  $K/voices-v1.0.bin
  for u in tts-models/sherpa-onnx-supertonic-tts-int8-2026-03-06 asr-models/sherpa-onnx-whisper-base.en; do [ -d "$(basename $u)" ] || curl -L "$S/$u.tar.bz2" | tar xj; done
fi
