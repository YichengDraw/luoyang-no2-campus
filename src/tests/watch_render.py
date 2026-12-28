"""Use one GPU snapshot for all production queues on the local render worker."""
import os,time,sys,argparse,importlib.util
from pathlib import Path
def load(folder,owner):
    os.environ['QUEUE']='proof/'+folder
    spec=importlib.util.spec_from_file_location(folder,Path(__file__).parent/'progress.py')
    p=importlib.util.module_from_spec(spec);spec.loader.exec_module(p)
    p.host=owner;return p
ap=argparse.ArgumentParser()
ap.add_argument('--queues',type=str,default='render_state:ly2prod*,extra_stills:ly2addon34')
ap.add_argument('--wait',type=float,default=0)
ap.add_argument('--for-job',default='')
args=ap.parse_args()
ps=[load(*a.split(':')) for a in args.queues.split(',')]
gpu=ps[0].gpu
end=time.monotonic()+args.wait
hist=None
def survey(show):
    snap=gpu();bad=[];done=set()
    for p in ps:
        os.environ['OWNER']=p.host
        p.gpu=lambda:snap
        cnt,errors=p.survey(show)
        if errors:bad.extend(errors)
        if sum(cnt.values())==p.full:done.add(p.host)
    return bad,done
while args.wait:
    errors,done=survey(False)
    if errors or len(done)==len(ps) or (hist is not None and done-hist):break
    if hist is None:hist=done
    if time.monotonic()>=end:break
    if args.for_job and all(any((p.q/(key+'.done')).exists() for p in ps) for key in args.for_job.split(',')):break
    time.sleep(min(24.,max(0,end-time.monotonic())))
survey(True)
