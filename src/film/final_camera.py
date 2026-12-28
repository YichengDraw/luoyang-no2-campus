"""Distribute the 16 final camera moves, keeping the original 42 take clocks."""
from pathlib import Path
import os
from flight import timeline
from production import queue
from supplement import run
def pickups():
    out=Path('film/finaltakes');out.mkdir(parents=True,exist_ok=True)
    dim=3840,2160
    all_entries=list(timeline())
    ids=os.getenv('JOBS','0,1,3,4,5,6,7,9,10,11,13,14,15,8,12,2').split(',')
    for j in ids:
        i,sh,a,b=all_entries[int(j)]
        n=112 if i in (2,8,12) else 96 if i in (0,1,6,9,11,15) else 88
        settings=dict(FINAL_RIG=1,OUT=str(out),TAKES=i,SPP=n,W=dim[0],H=dim[1],
                      NOISE=.022 if n>=96 else .024,JPG=99,BOUNCE=6,BLUR=1)
        if i in (0,1,15):settings.update(LENS_HAZE=.000176)
        if i==2:settings.update(CFD=1,CFD_LEVEL='grand',CFD_SPRAY='cfd/drop/grand',CFD_START=192,
                                SHUTTER=.106,EXPOSURE_SEC=.00235,FOAM=.46,AIR_MIX=.027,MIST_MIX=.018)
        yield f'motion-rig-{i:02d}-{sh.name}','src/film/run.sh',settings,[out/f'{j:06d}.jpg' for j in range(a,b)],dim
if __name__=='__main__':
    if queue.name=='render_state':raise SystemExit('Use QUEUE=proof/final_camera')
    run(pickups())
