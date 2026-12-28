#!/usr/bin/env bash
# Run from the project root, next to src, web and node_modules.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
if [[ -f env && -f rebuild.cjs && ! $(command -v node || true) ]]; then source ./env; fi
export PYTHON="${PYTHON:-$(command -v python || command -v python3)}"
export MOVIE_SRC="${MOVIE_SRC:-src}" PROD="${PROD:-dist}" SNAPSHOT="${SNAPSHOT:-1}"
export ROOTFILM="${ROOTFILM:-build/webcine}"
export HTML="${HTML:-$ROOTFILM/film.html}" OUT="${OUT:-$ROOTFILM/frames}"
export W="${W:-3840}" H="${H:-2160}" Q="${Q:-3}" JPEG="${JPEG:-.98}" SS="${SS:-1}" DOF="${DOF:-1}"
export REPORT="${REPORT:-$ROOTFILM/review.json}" SHEETS="${SHEETS:-$ROOTFILM/boards}"
mkdir -p "$ROOTFILM"
if [[ -z "${VK_ICD_FILENAMES:-}" && -f /usr/share/vulkan/icd.d/nvidia_icd.json ]]; then
  export VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/nvidia_icd.json
fi
pack() { DEV=1 node "$MOVIE_SRC/client/pack.cjs"; }
ready() { [[ -s "$HTML" ]] || pack; }
case "${1:-help}" in
  pack) pack ;;
  sample) ready
          OUT="$ROOTFILM/test" PREVIEW="${PREVIEW:-3}" TAKES="${TAKES:-gate_drone,class_notes,lab_taps,glassfall,track}" node "$here/capture.cjs" ;;
  render) ready
          FULL=1 node "$here/capture.cjs" ;;
  shutter) ready
           export OUT="$ROOTFILM/shutter"
           TAKES=cradle,track EXPOSE=41 SHUTTER=.205 node "$here/capture.cjs"
           TAKES=bridge,biology EXPOSE=29 SHUTTER=.272 node "$here/capture.cjs"
           TAKES=tea,piano,growth KEYS=1 EXPOSE=29 SHUTTER=.272 node "$here/capture.cjs"
           REPORT="$ROOTFILM/review-shutter.json" TAKES=bridge,tea,cradle,biology,piano,growth,track "$PYTHON" "$here/review.py" ;;
  noon) ready
        export OUT="$ROOTFILM/noon" TAKES=class_window
        SUN=winter SUNDATE=2026-12-22 SUN_START=590 SUN_END=933 DAY_EXPOSURE=.943 EXPOSE=25 SHUTTER=.48 node "$here/capture.cjs"
        REPORT="$ROOTFILM/review-noon.json" "$PYTHON" "$here/review.py" ;;
  inside) ready
          export OUT="$ROOTFILM/inside" TAKES=director,sancai,sandplay
          EXPOSE=23 SHUTTER=.28 DETAIL=1 node "$here/capture.cjs"
          REPORT="$ROOTFILM/review-inside.json" "$PYTHON" "$here/review.py" ;;
  check) "$PYTHON" "$here/review.py" ;;
  boards) "$PYTHON" "$here/contact.py" ;;
  video) # Chrome provides full-range, BT.601-coded JPEG. Convert to limited-range HD before encoding.
    ffmpeg -hide_banner -n -framerate 24 -start_number 0 -i "$OUT/%06d.jpg" -frames:v 5760 \
       -vf "scale=w=${AW:-$W}:h=${AH:-$H}:flags=lanczos+accurate_rnd+full_chroma_int:in_range=pc:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p" \
       -c:v libx264 -crf "${CRF:-16}" -preset "${X264:-medium}" -pix_fmt yuv420p \
       -color_primaries bt709 -colorspace bt709 -color_trc bt709 -an -movflags +faststart \
       "${MP4:-$ROOTFILM/campus.mp4}" ;;
  *) echo "bash 实时运镜/movie.sh {pack|sample|render|shutter|noon|inside|check|boards|video}" ;;
esac
