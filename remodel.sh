#!/usr/bin/env bash
# Rebuild geometry and both diffuse lighting fields, using the packaged maps.
set -euo pipefail
cd "$(dirname "$0")"
if [[ ${PROD:-dist} == dist ]]; then export PROD=build/new; fi
source ./env
export OUT="$PROD/model.json"
export NCPU="${NCPU:-8}"
export OMP_NUM_THREADS="$NCPU" OPENBLAS_NUM_THREADS=1
export PYTHONHASHSEED=0
# This sample pitch fits the 24-bit surface index and matches the delivered scene.
export PITCH="${PITCH:-1.136}" RAYS="${RAYS:-204}"
export LIGHT_STEPS="${LIGHT_STEPS:-30}" DIFFUSE="${DIFFUSE:-6}"
mkdir -p "$PROD"
bash src/build.sh
python -u src/bake/probes.py
python -u src/bake/daylight.py
bash src/bake/compile_light.sh
python -u src/bake/transfer.py
if [[ "${NAV:-1}" == 1 ]]; then
    python -u src/bake/bake_navigation.py --check
fi
bash rebuild.sh "${1:-delivery/自由漫游-重算.html}"
