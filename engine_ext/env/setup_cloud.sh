#!/bin/bash
# Headless Linux (no GPU) setup used for the 3D shorts. Run once per fresh container.
set -e
# Blender as a Python module + software OpenGL (EGL / Mesa llvmpipe)
apt-get install -y libegl1 libegl-mesa0 libgl1-mesa-dri libgbm1 libvulkan1 mesa-vulkan-drivers
python3.13 -m venv /tmp/bvenv && /tmp/bvenv/bin/pip install bpy==5.3.1 numpy pillow soundfile sherpa-onnx==2.0.4
cp "$(dirname "$0")/blender_shim.py" /tmp/bvenv/
printf '#!/bin/sh\nexec /tmp/bvenv/bin/python /tmp/bvenv/blender_shim.py "$@"\n' > /usr/local/bin/blender
chmod +x /usr/local/bin/blender
# Korean TTS (Supertonic 3, OpenRAIL-M) and Korean ASR for pronunciation checks: k2-fsa/sherpa-onnx GitHub releases
mkdir -p /tmp/tts && cd /tmp/tts
curl -L -o m.tar.bz2 https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/sherpa-onnx-supertonic-3-tts-int8-2026-05-11.tar.bz2 && tar xf m.tar.bz2
curl -L -o asr.tar.bz2 https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-zipformer-korean-2024-06-24.tar.bz2 && tar xf asr.tar.bz2
# Fonts (SIL OFL): Black Han Sans, Nanum Pen Script from github.com/google/fonts (ofl/) -> /tmp/fonts
