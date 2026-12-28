#!/bin/bash
set -e
source ./env
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export BASILISK=$(readlink -f "${BASILISK:-cfd/tools/cut/basilisk-source/src}")
export PATH="$BASILISK:$PATH"
mkdir -p cfd/impacts
cd cfd/impacts
sed 's/size(.056)/size(.044)/;s/},resolution,5/},resolution,6/;s/if(k%10==0/if(k%5==0/' "$LY/src/fluid/impact.c" > refined.c
qcc -disable-dimensions -Wall -O3 -march=native -o refined refined.c -lm
for row in "${@:-}";do
    IFS=: read -r name D V L time <<< "$row"
    ./refined "$name" "$D" "$V" "$L" "$time" .00025 >"$name.log" 2>&1 &
done
wait
for row in "$@";do
    echo "${row%%:*}"
    tail -4 "${row%%:*}.log" |grep -E 'COMPLETE|Quadtree'
done
