"""Parallel scene shoot, separate frame spans with per-frame atomic writes."""
import os,time,json,sys,fcntl,subprocess as sp
from pathlib import Path
from flight import edit
E=os.environ
dest=Path('proof/film');dest.mkdir(parents=True,exist_ok=True)
ids=[int(x) for x in E['IDS'].split(',')]
cuts={i:(s,d,start,y-x) for i,s,x,y,d,start in edit()}
gpu=E.get('GPU_ID','0')
skip=0
plan=[]
for n in ids:
 s,d,a,l=cuts[n]
 for f in range(a,a+l,58):
    plan.append([n,s.name,str(d),f,min(a+l,f+58)])
(dest/('schema'+gpu+'.json')).write_text(json.dumps(plan))
print('worker',gpu,'shots',ids,'frames',sum(r[-1]-r[-2] for r in plan),flush=True)
for n,name,path,a,b in plan:
 tag=f'{n:03d}-{name}-{a}'
 done=dest/(tag+'.done')
 if done.exists():continue
 with open(dest/(tag+'.lock'),'a') as lock:
  try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except BlockingIOError:continue
  if done.exists():continue
  t=time.time();print('START',gpu,tag,b-a,flush=True)
  light='0.000176' if n in [200,201,215] else ''
  env=dict(E,FINAL_RIG=str(int(n>=200)),EXTRA_FILM=str(int(100<=n<200)),TAKES=str(n%100),
           OUT=path,START=str(a),STOP=str(b),LENS_HAZE=light)
  if n in (208,212):env.update(SPP='33',NOISE='.04')
  if n in (31,32,215):env.update(SPP=E.get('NIGHT',E['SPP']))
  with open(dest/(tag+'.log'),'a') as out:
    r=sp.run(['src/film/run.sh'],env=env,stdout=out,stderr=sp.STDOUT)
  if r.returncode:
    print('ERROR',gpu,tag,r.returncode,flush=True);continue
  images=[Path(path)/f'{k:06d}.jpg' for k in range(a,b)]
  assert all(i.exists() and i.stat().st_size>4000 for i in images)
  done.write_text(json.dumps([gpu,b-a,time.time()-t,str(path),a,b]))
  print('DONE',gpu,tag,b-a,round((time.time()-t)/(b-a),3),flush=True)
print('COMPLETE',gpu,flush=True)
