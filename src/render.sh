#!/bin/bash
set -e
source ./env
export CUDA_VISIBLE_DEVICES=${CUDA_VISIBLE_DEVICES:-1}
export PYTHONNOUSERSITE=1
if [ -n "$FILE" ]; then
  export LOAD=1
  blender -b "$FILE" -t 12 --python-exit-code 20 --python src/bake/cycles.py
else
  blender -b -t 12 --python-exit-code 20 --python src/bake/cycles.py
fi
