#!/usr/bin/env bash
# One-time setup. Tested on Ubuntu 24.04 with Python 3.13 (Blender's bpy 5.3 needs 3.13).
set -e
cd "$(dirname "$0")"
sudo -n true 2>/dev/null && S=sudo || S=
$S apt-get update && $S apt-get install -y ffmpeg fluidsynth fluid-soundfont-gm gcc
pip install -r requirements.txt ${PIP_FLAGS:-}
mkdir -p models
for f in kokoro-v1.0.onnx voices-v1.0.bin; do
  [ -s models/$f ] || curl -fL -o models/$f https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/$f
done
