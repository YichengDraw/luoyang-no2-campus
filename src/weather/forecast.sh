#!/usr/bin/env bash
# Offline directional fields. GROUND, BODY and FOLDER are in the same working directory.
set -euo pipefail
bin="$(cd "$(dirname "$0")"; pwd)"
export CUDA_VISIBLE_DEVICES=${DEVICE:-0}
n=16
run=0
trap 'echo $? > forecast.exit' EXIT
echo $$ > forecast.pid
"$bin/stress" blank.bin flat.f32 61.7 15800 2200 20
# 8 primary directions in compass order, then 8 intermediate directions.
for i in 0 2 4 6 8 10 12 14 1 3 5 7 9 11 13 15; do
    if [[ ! -f "angle$i.dat" ]];then
        d=$((i*225))
        if ((d % 10));then d=$((d/10)).5;else d=$((d/10));fi
        date -u
        "$bin/stress" obstacles.bin q$d.bin "$d" 30000 9000 45
        "$bin/pack" . angle$i.dat "$n" "$i"
        if [[ -s angle$i.dat ]];then rm -f q$d.bin;fi
    fi
    run=$((run+1))
    if [[ "$run" = 8 || "$run" = "$n" ]];then
        python3 "$bin/collect.py" "$run"
    fi
done
