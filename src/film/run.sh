#!/bin/bash
set -e
source ./env
export CUDA_VISIBLE_DEVICES=${GPU_ID:-1}
export PYTHONNOUSERSITE=1
export W=${W:-3840} H=${H:-2160} JPG=${JPG:-99} SPP=${SPP:-48} NOISE=${NOISE:-.034} BOUNCE=${BOUNCE:-5}
blender -b "${FILE:?a saved Blender scene is needed}" -t "${NCPU:-10}" --python-exit-code 20 --python src/film/camera.py
