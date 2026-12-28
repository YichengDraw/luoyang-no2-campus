#!/usr/bin/env bash
# Optional, GPU intensive. Work in a new folder when changing obstacle geometry.
set -euo pipefail
cd "$(dirname "$0")"
source ./env
b="$LY/src/weather"
export CELL="${CELL:-0.8}"
export OUT_WIND="${OUT_WIND:-$LY/build/wind}"
mkdir -p "$OUT_WIND"
nvcc -O3 --use_fast_math -std=c++17 -arch=native "$b/wind.cu" -o "$b/stress"
g++ -O3 -march=native -std=c++17 "$b/pack.cpp" -o "$b/pack"
python "$b/mask.py"
cd "$OUT_WIND"
python "$b/blank.py"
bash "$b/forecast.sh"
cp air16.gz "$LY/web/assets/air.gz"
