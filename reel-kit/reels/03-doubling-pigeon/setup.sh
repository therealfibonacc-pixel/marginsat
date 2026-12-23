#!/usr/bin/env bash
# One-time setup. Tested on Ubuntu 24.04 with Python 3.13 (Blender's bpy 5.3 needs 3.13).
set -e
cd "$(dirname "$0")"
sudo -n true 2>/dev/null && S=sudo || S=
$S apt-get update && $S apt-get install -y ffmpeg fluidsynth fluid-soundfont-gm gcc
pip install -r requirements.txt ${PIP_FLAGS:-}
echo 'Ready. Run ./build.sh preview'
