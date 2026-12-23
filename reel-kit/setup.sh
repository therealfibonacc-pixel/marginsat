#!/usr/bin/env bash
# One-time setup.   bash setup.sh            -> everything needed to render
#                   bash setup.sh --voices   -> also download the voice engines (about 1 GB)
set -euo pipefail
cd "$(dirname "$0")"
need() { command -v "$1" >/dev/null || { echo "Missing: $1. $2"; exit 1; }; }
need python3 "Install Python 3.11 or newer."
need ffmpeg "Linux: sudo apt install ffmpeg    Mac: brew install ffmpeg"
need cc "Linux: sudo apt install build-essential    Mac: xcode-select --install"
if [ "$(uname)" = Darwin ]; then FD="$HOME/Library/Fonts"; else FD="$HOME/.local/share/fonts/reel-kit"; fi
mkdir -p "$FD" && cp fonts/*.ttf "$FD/"
command -v fc-cache >/dev/null && fc-cache -f "$FD" || true
command -v fc-list >/dev/null && { [ -n "$(fc-list "DejaVu Sans")" ] || echo "Note: DejaVu fonts are missing, so Greek letters may look different (sudo apt install fonts-dejavu)."; } || true
python3 -m pip install -r requirements.txt ${PIP_ARGS:-}
PYTHONPATH=engine python3 -c "import eng, props; print('Drawing engine is ready.')"
if [ "${1:-}" = "--voices" ]; then
  mkdir -p models && cd models
  K=https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0
  S=https://github.com/k2-fsa/sherpa-onnx/releases/download
  for f in kokoro-v1.0.onnx voices-v1.0.bin; do [ -f "$f" ] || curl -fL -o "$f" "$K/$f"; done
  for a in tts-models/sherpa-onnx-pocket-tts-2026-01-26 tts-models/sherpa-onnx-supertonic-tts-int8-2026-03-06 asr-models/sherpa-onnx-whisper-base.en; do
    [ -d "$(basename $a)" ] || curl -fL "$S/$a.tar.bz2" | tar xj
  done
  echo "Voice engines are ready."
fi
