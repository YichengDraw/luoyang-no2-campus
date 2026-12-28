"""Extra 360 views, photographs and final cutaways. Run after selecting the final scene.
Keep this queue independent from the original 80-camera shoot for resumability.
"""
import os,sys
from pathlib import Path
from production import cameras,still,execute,sun,queue,atomic,info,views,log
def added():
    # New IDs are appended so that book links and print numbers are stable.
    core=[v['id'] for v in cameras[80:86]]
    for mode in sun:yield still(mode,core,90,True)
    yield still('day',core,90,False)
    yield still('gold',['computer','stackstair','biology','stackcafe'],90,False)
    yield still('blue',['chalk','chemistry'],90,False)
def run(jobs,title='plan'):
    jobs=list(jobs)
    atomic(queue/(title+'.json'),[info(job) for job in jobs])
    if '--plan' in sys.argv:return
    for j in jobs:
        if execute(j) is False:raise SystemExit(2)
    log('COMPLETE',title)
if __name__=='__main__':run(added())
