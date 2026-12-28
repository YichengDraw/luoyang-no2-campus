#!/bin/bash
set -e
source ./env
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export BASILISK=$(readlink -f "${BASILISK:-cfd/tools/cut/basilisk-source/src}")
export PATH="$BASILISK:$PATH"
mkdir -p cfd/impacts
cd cfd/impacts
cp "$LY/src/fluid/impact.c" ./
qcc -disable-dimensions -Wall -O3 -march=native -o crown impact.c -lm
if [ "$#" -gt 0 ]; then
    ./crown "$@"
else
    for row in rain1:1.05:4.05 rain2:1.82:6.05 rain3:2.80:7.74 rain4:4.13:8.78 fall3:3.48:3.64 fall4:4.65:4.16 fall5:5.38:4.68 rel8:3.50:4.05;do
        IFS=: read -r name D V <<< "$row"
        ./crown "b_${name}" "$D" "$V" 9 0.102 .0005 >"$name.log" 2>&1 &
    done
    wait
    grep '^COMPLETE' rain*.log fall*.log rel8.log
fi
