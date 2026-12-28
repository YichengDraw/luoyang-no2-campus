"""Second unit. Use a separate, initially empty output root on each worker."""
from production import film,still,queue
from supplement import run
from final_camera import pickups
import os
def series():
    if os.getenv("JOBS"):yield from pickups()
    for take in os.getenv('RESHOOT','').split(','):
        if not take:continue
        row=film(int(take))
        row[2].update(BOUNCE=6,SPP=96,NOISE=.022)
        if take=='9':row[2].update(EV_ADJUST=-.144)
        if take=='0':row[2].update(LENS_HAZE=.000235)
        yield row
    if os.getenv('LESSON')=='1':
        room=['class_front','class_desk','class_notes','class_teacher','class_window','class_south']
        for m in ['day','blue','gold','rain']:
            yield still(m,room,301,True)
            yield still(m,room if m=='day' else room[:2]+room[4:],301,False)
if __name__=='__main__':
    if queue.name=='render_state':raise SystemExit('Set QUEUE to an independent location')
    run(series())
