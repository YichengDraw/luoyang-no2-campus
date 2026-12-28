#!/bin/bash
# Pre-roll the travelling master. The 96 Hz macro and this second angle
# have a common time window; lighting and the shape of the pool stay continuous.
set -euo pipefail
cd "$LY"/cfd
B="$LY/src/fluid"; L="$LY/logs"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 SPRAY_ROOT=partFluid
python -u "$B/pinch.py" low --dest firstDrops --start 60 --end 71 --growth 2.13 --group 3.64 --kick 1.54
for ((i=60;i<72;i++));do f=$(printf '%04d' $i);d=$(printf '%04d' $((i+120)));ln -sfn "../../../firstDrops/low/core/$f.xyz" "partFluid/low/core/$d.xyz";done
for cfg in low:180:192 medium:184:192 high:212:224;do
 IFS=: read -r n a b <<<"$cfg"
 python -u "$B/mesh.py" "$n" --frames "$a:$b" --correct -j 10 --voxel .00225 --level portrait > "$L/establish-$n.log"
 tail -1 "$L/establish-$n.log"
done
python -u "$B/spray.py" --src partFluid --out drop/portrait --start 180 --end 191 --slow 180 191 --wind .69 -.39 .02 >"$L/establish-spray.log"
DISPERSE=drop/portrait python -u "$B/pond.py" --range 180 191 --slow 180 191 --out meshes/portrait/pond --wind .52 -.31
