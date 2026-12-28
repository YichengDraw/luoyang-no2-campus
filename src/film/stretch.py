"""Three more photo stations plus supplemental film shots at 24 fps."""
import os
from pathlib import Path
from production import still,sun,cameras,views,queue,film
from supplement import run
from insert import timeline
E=os.environ
def extra_movie(i):
    _,sh,a,b=list(timeline())[i]
    out=Path('film/cutaways');out.mkdir(parents=True,exist_ok=True)
    dim=(3840,2160)
    samples=96 if sh.mode in ('blue','rain') or sh.name in ('circuit','biology') else 88
    params=dict(EXTRA_FILM=1,OUT=str(out),TAKES=i,W=dim[0],H=dim[1],SPP=samples,NOISE=.023 if samples>88 else .025,
                JPG=99,BOUNCE=5,BLUR=1)
    return f'motion-new-{i:02d}-{sh.name}','src/film/run.sh',params,[out/f'{j:06d}.jpg' for j in range(a,b)],dim
def refresh(mode,keys,idx,atlas):
    job=still(mode,keys,idx,atlas)
    job[2]['SKIP']=0
    return job
def additions():
    keys=[v['id'] for v in cameras[86:89]]
    assert keys==['sash','workshop','circuit']
    for m in sun:yield still(m,keys,91,True)
    yield still('day',keys,91,False)
    yield still('gold',['sash','workshop'],91,False)
    yield still('blue',['circuit'],91,False)
    # For a live project whose first rooms were processed during modelling,
    # replace only affected views. These jobs are unnecessary on a clean build.
    if E.get('PICKUPS')=='1':
        for k in sun:
            keys=['motto']
            if k=='day':keys+=['stackcafe','arrival','gate']
            if k in ('day','gold'):keys+=['biology']
            yield refresh(k,keys,92,True)
            yield refresh(k,['motto','arrival'] if k in ('rain','blue') else ['motto'],92,False)

    # Film is edited by frame index, independent of dispatch order.
    for i in (8,0,2,1,7,6,3,5,4):
        yield extra_movie(i)
    if E.get('PICKUPS')=='1':
        arrival=film(2)
        arrival[2]['REPLACE']=1
        yield arrival
if __name__=='__main__':
    if queue.name=='render_state':raise SystemExit('Please use QUEUE=proof/extra_film')
    run(additions())
