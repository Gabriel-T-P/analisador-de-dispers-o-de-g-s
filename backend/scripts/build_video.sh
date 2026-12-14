#!/usr/bin/env bash
# Monta MP4 a 30 fps a partir dos PNG em data/HoC_Ideal_*.png
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
OUT="${ROOT}/data/HoC_Ideal.mp4"
FPS=30

if ! command -v ffmpeg >/dev/null 2>&1; then
  echo "ffmpeg não encontrado" >&2
  exit 1
fi

ffmpeg -y -framerate "$FPS" -pattern_type glob -i "${ROOT}/data/HoC_Ideal_*.png" \
  -c:v libx264 -pix_fmt yuv420p "$OUT"
echo "gravado: $OUT"