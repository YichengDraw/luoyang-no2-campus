#!/bin/bash
set -e
source ./env
export CUDA_VISIBLE_DEVICES=${GPU_ID:-1} PYTHONNOUSERSITE=1 JPG=${JPG:-98}
export SPP=${SPP:-168} NOISE=${NOISE:-.015} BOUNCE=${BOUNCE:-6}
blender -b "${FILE:-campus.blend}" -t "${NCPU:-10}" --python-exit-code 22 --python src/film/fitted.py
