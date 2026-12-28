#!/usr/bin/env bash
# All indices refer to the same 24 Hz master edit.
set -euo pipefail
cd "$(dirname "$0")"
source ./env
export FINAL_RIG=1
export ROOTFILM="${ROOTFILM:-build/webcine}"
export FRAMES4="${FRAMES4:-$ROOTFILM/frames}"
export FULL_WIDTH="${FULL_WIDTH:-3840}" JOBS="${JOBS:-2}" THREADS="${THREADS:-4}"
export MASTER="${MASTER:-delivery/丰李校园.mp4}"
case "${1:-list}" in
  list)
    python src/film/flight.py
    ;;
  audio)
    python src/film/insert.py
    python src/film/soundtrack.py --mix-only
    python src/film/score.py
    ;;
  sample)
    export FILE="${FILE:-build/campus.blend}"
    export W="${W:-960}" H="${H:-540}" SPP="${SPP:-16}" JPG=97
    export TAKES="${TAKES:-8,12}" OUT="${OUT:-film/preview}" PREVIEW="${PREVIEW:-3}"
    bash src/film/run.sh
    ;;
  render)
    # Render complete Cycles shots. The full liquid sequence is optional.
    export FILE="${FILE:-build/campus.blend}"
    export W="${W:-3840}" H="${H:-2160}" SPP="${SPP:-64}" BLUR=1 JPG=99
    export BOUNCE="${BOUNCE:-6}" NOISE="${NOISE:-.025}"
    export PREVIEW=0
    FINAL_RIG=0 EXTRA_FILM=0 OUT=film/main bash src/film/run.sh
    FINAL_RIG=0 EXTRA_FILM=1 OUT=film/cutaways bash src/film/run.sh
    FINAL_RIG=1 EXTRA_FILM=0 OUT=film/finaltakes bash src/film/run.sh
    ;;
  water)
    export FILE="${FILE:-build/campus.blend}"
    export LIQUID_PATH="${WATER:?Set WATER to the extracted fountain directory}/cfd/meshes"
    export CFD_SPRAY="$WATER/cfd/drop/portrait"
    export CFD=1 CFD_LEVEL=portrait CFD_FPS=96 EXPOSURE_SEC=.00235 BLUR=1 JPG=99 BOUNCE=4
    export PREVIEW=0 EXTRA_FILM=0
    FINAL_RIG=0 OUT=film/jetwide TAKES=4 CFD_START=180 W=1920 H=1080 SPP=16 NOISE=.044 FOAM=.33 AIR_MIX=.029 MIST_MIX=.016 SHUTTER=.155 bash src/film/run.sh
    FINAL_RIG=1 OUT=film/solute TAKES=2 CFD_START=192 W=2560 H=1440 SPP=20 BOUNCE=5 NOISE=.04 FOAM=.46 AIR_MIX=.027 MIST_MIX=.018 SHUTTER=.105 bash src/film/run.sh
    ;;
  web)
    shift
    bash 实时运镜/movie.sh "${1:-help}"
    ;;
  proofs|audit)
    action="$1"; shift
    python src/film/master.py "$action" "$@"
    ;;
  encode)
    python src/film/insert.py
    python src/film/master.py encode
    python src/film/master.py mux
    ;;
  *)
    echo '用法  bash cinema.sh  list | audio | sample | render | water | web | proofs | audit | encode' >&2
    exit 2
    ;;
esac

