#!/bin/bash
# Refined axisymmetric library. Use 21.5 micron cells near the moving interface.
set -e
source ./env
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export BASILISK=$(readlink -f "${BASILISK:-cfd/tools/cut/basilisk-source/src}")
export PATH="$BASILISK:$PATH"
mkdir -p cfd/impacts
cd cfd/impacts
sed 's/size(.056)/size(.044)/;s/},resolution,5/},resolution,6/;s/if(k%10==0/if(k%5==0/;s/TOLERANCE=1.e-7/TOLERANCE=3.e-9/;s/\.00175,\.041,\.041/.0001,.03,.03/;s/\.00074\&\&y<.008/.000152\&\&y<.005/' "$LY/src/fluid/impact.c" > capillary.c
qcc -disable-dimensions -Wall -O3 -march=native -o capillary capillary.c -lm
for row in "${@:-}";do
    IFS=: read -r name D V L time <<< "$row"
    ./capillary "$name" "$D" "$V" "$L" "$time" .000125 >"$name.log" 2>&1 &
done
wait
for row in "$@";do
    echo "${row%%:*}"
    tail -4 "${row%%:*}.log" |grep -E 'COMPLETE|Quadtree'
done
