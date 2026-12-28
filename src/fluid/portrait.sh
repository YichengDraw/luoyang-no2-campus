#!/bin/bash
# Blend coherent outlet states from three independent DualSPHysics runs.
# The lower inlets start 1.25 seconds later. All clocks run at the same rate.
# No rescaling of the surface coordinates.
set -euo pipefail
: "${LY:?}"
cd "$LY/cfd"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 SPRAY_ROOT=partFluid
mkdir -p compressed/low partFluid/low/{seeds,core} meshes/portrait
ln -sfn ../runSpray/medium partFluid/medium
ln -sfn ../runSpray/high partFluid/high
ln -sfn ../grand/medium meshes/portrait/medium
B="$LY/src/fluid";L="$LY/logs"
python -u "$B"/pinch.py low --dest compressed --start 72 --end 171 --wait --growth 2.13 --group 3.64 --kick 1.54 >"$L/portraitDrops.log" 2>&1 &
proc=$!
python - <<'PY'
from pathlib import Path as P
root=P("partFluid/low")
for i in range(292):
    f=i-120
    for kind,ext in [('seeds','bin'),('core','xyz')]:
        file=root/kind/('%04d.%s'%(i,ext))
        if file.is_symlink() or file.is_file():continue
        if f<0 and kind=='seeds':file.touch()
        if f<0 or (kind=='core' and f<72):continue
        file.symlink_to('../../../compressed/low/'+kind+'/%.4d.%s'%(f,ext))
PY
python -u "$B"/mesh.py high --frames 224:296 --correct -j 13 --voxel .00225 --level portrait >"$L/portraitHigh.log" 2>&1
tail -1 "$L/portraitHigh.log"
# Each period can be staged while the solver advances to the next period.
for last in 208 224 240 256 263;do
 while [ ! -s partFluid/low/core/$(printf "%04d" $((last+28))).xyz ];do
   if ! kill -0 "$proc" 2>/dev/null;then echo "SPH export ended before frame $last";exit 2;fi
   sleep 22
 done
 python -u "$B"/mesh.py low --frames 192:$((last+29)) --correct -j 13 --voxel .00225 --level portrait > "$L/portraitLow$last.log" 2>&1
 tail -1 "$L/portraitLow$last.log"
 python -u "$B"/spray.py --src partFluid --out drop/portrait --start 192 --end $last --slow 192 263 --wind .69 -.39 .02 > "$L/portraitAir$last.log" 2>&1
 DISPERSE=drop/portrait python -u "$B"/pond.py --range 192 $last --slow 192 263 --out meshes/portrait/pond --wind .52 -.31 > "$L/portraitPool$last.log" 2>&1
 echo "solved 192..$last"; date -u
 touch "$L/solved$last"
done
wait "$proc"
