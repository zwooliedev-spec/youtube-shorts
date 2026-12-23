#!/bin/bash
# Downloads the voice model and picture set (kept out of git).
set -e
cd "$(dirname "$0")"; mkdir -p .cache
B=https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0
for f in kokoro-v1.0.int8.onnx voices-v1.0.bin; do [ -s .cache/$f ] || { curl -fsSL -o .cache/$f.part $B/$f; mv .cache/$f.part .cache/$f; }; done
pip install --break-system-packages -q kokoro-onnx cairocffi cairosvg soundfile opencv-python-headless numpy 2>/dev/null
[ -d .cache/node_modules/@iconify-json/noto ] || npm install --silent --prefix .cache @iconify-json/noto
fc-list | grep -q "Archivo Black" || echo "WARNING: font Archivo Black is missing"
echo ready
