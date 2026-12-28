"""Restartable photography, film and 360-degree master queue.
Run one process per chosen GPU from the project root. Locks live on this machine.
"""
import fcntl,os,subprocess as sp,json,sys,time,traceback
from pathlib import Path
from datetime import datetime,timezone
from sequence import timeline,shots
sys.path.insert(0,'src/bake')
from picks import shotlist,indoor
from PIL import Image
E=os.environ
GPU=E.get('GPU_ID','1')
PROD=E.get('PROD','dist')
FILE=E.get('FILE','campus.blend')
queue=Path(E.get('QUEUE','proof/render_state'));queue.mkdir(exist_ok=True,parents=True)
cameras=json.loads((Path(PROD)/'views.json').read_text())
views={v['id']:v for v in cameras}
filmDir=Path('film/main')
sphereDir=Path('renders/atlas')
printsDir=Path('renders/photos')
for p in (filmDir,sphereDir,printsDir):p.mkdir(parents=True,exist_ok=True)
def log(*args):
    print(datetime.now(timezone.utc).isoformat(timespec='seconds'),GPU,*args,flush=True)
sun={
    'day':dict(KELVIN=6060,AZ=-33,SKY=1.15,SUN=4.08,HAZE=.000326),
    'gold':dict(KELVIN=5860,AZ=-21,SKY=.668,SUN=4.37,HAZE=.000382),
    'blue':dict(KELVIN=5740,AZ=120,SKY=.101,SUN=0,HAZE=.000389),
    'rain':dict(KELVIN=6300,AZ=-31,SKY=.4,SUN=0,HAZE=.000925)
}
# The first groups cover the entrance, interiors and a moving shot.
def film(i):
    _,sh,first,end=list(timeline())[i]
    key=f'motion-{i:02d}-{sh.name}'
    ims=[filmDir/f'{k:06d}.jpg' for k in range(first,end)]
    dim=(3840,2160)
    params=dict(OUT=str(filmDir),TAKES=i,W=dim[0],H=dim[1],SPP=88 if sh.mode!='blue' else 96,NOISE=.025 if sh.mode!='blue' else .023,JPG=99,BOUNCE=5,BLUR=1)
    return key,'src/film/run.sh',params,ims,dim
def still(mode,keys,idx,atlas):
    directory=sphereDir if atlas else printsDir
    key=('sphere' if atlas else 'photo')+'-'+mode+f'-{idx:02d}'
    ims=[directory/(k+'-'+mode+'.jpg') for k in keys]
    dim=(8192,4096) if atlas else (5760,3840)
    params=dict(PERIOD=mode,PANO=int(atlas),RENDER=str(directory),W=dim[0],H=dim[1],SPP=72 if atlas else 144,
                JPG=95 if atlas else 98,NOISE=.026 if atlas else .0165,BOUNCE=6,SKIP=1,**sun[mode])
    params['SHOT']=shotlist([views[k] for k in keys],mode)
    return key,'src/render.sh',params,ims,dim
def joblist():
    allnames=list(views)
    focus='gate_wide wall gate_drone axis aerial_axis motto teach_match class_front'.split()
    order=focus+[k for k in allnames if k not in focus]
    photos={
        'day':order,
        'gold':'gate_wide wall gate_drone name axis motto aerial_axis gate bridge returning overall roofs teach_open teach_loggia teach_match teach_oblique class_south class_desk class_front class_window lab_entry museum globe reading growth dining dorm love gym arena track field_match football field_wide bike spring'.split(),
        'blue':'gate_wide wall gate_drone axis aerial_axis arrival name motto bridge returning overall roofs teach_oblique teach_corridor class_south class_front lab_entry museum globe growth dining gym hoops arena track football field_match art_court'.split(),
        'rain':'wall gate_drone gate_wide axis aerial_axis motto name arrival bridge teach_match teach_open teach_loggia teach_oblique class_window class_south lab_entry spring dorm field_wide track field_match basket dining gym'.split()
    }
    panorama=[];prints=[]
    for start in range(0,len(order),8):
        for m in sun:
            panorama.append(still(m,order[start:start+8],start//8,True))
            if start<len(photos[m]):prints.append(still(m,photos[m][start:start+8],start//8,False))
    indices=[0,8,2,27,9,1,4,13,29,6,14,3,7,26,31,32]+[i for i in range(len(shots)) if i not in [0,8,2,27,9,1,4,13,29,6,14,3,7,26,31,32]]
    movies=[film(k) for k in indices]
    out=[movies.pop(0),panorama.pop(0),prints.pop(0),movies.pop(0)]
    # Get all 4 main-lighting conditions early for inspection.
    out+=panorama[:3]+prints[:3];panorama=panorama[3:];prints=prints[3:]
    while movies or panorama or prints:
        if movies:out.append(movies.pop(0))
        out.extend(panorama[:2]);panorama=panorama[2:]
        if prints:out.append(prints.pop(0))
        if movies:out.append(movies.pop(0))
        if len(prints)>12:out.append(prints.pop(0))
    assert len(out)==len({o[0] for o in out})
    assert sum(len(o[3]) for o in out)==len({f for o in out for f in o[3]})
    return out
def atomic(dest,d):
    tmp=dest.with_suffix(dest.suffix+'.tmp'+GPU)
    tmp.write_text(json.dumps(d,ensure_ascii=False,indent=1))
    tmp.replace(dest)
def info(job):
    name,script,params,files,dim=job
    return dict(name=name,entry=script,parameters=params,files=list(map(str,files)),size=dim)
def execute(job):
    key,script,arg,files,dim=job
    flag=queue/(key+'.done')
    if flag.exists():return
    with open(queue/(key+'.lock'),'a') as lock:
        try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError:return
        if flag.exists():return
        logpath=queue/(key+'.log')
        progress=queue/('work-'+GPU+'.json')
        r=dict(gpu=GPU,job=key,time=time.time(),number=len(files),log=str(logpath))
        atomic(progress,r);log('START',key,len(files))
        en=dict(E,GPU_ID=GPU,CUDA_VISIBLE_DEVICES=GPU,PROD=PROD,FILE=FILE,**{k:str(v) for k,v in arg.items()})
        with logpath.open('a') as f:
            proc=sp.Popen([script],env=en,stdout=f,stderr=sp.STDOUT);r['pid']=proc.pid
            atomic(progress,r)
            result=proc.wait()
        if result:
            log('ERROR',key,result);return False
        for file in files:
            with file.open('rb') as f:
                f.seek(-2,2)
                if f.read()!=b'\xff\xd9':raise ValueError('truncated '+str(file))
            with Image.open(file) as im:
                if im.size!=dim:raise ValueError(str((file,im.size,dim)))
        r['duration']=time.time()-r['time']
        atomic(flag,r);progress.unlink(missing_ok=True)
        log('DONE',key,len(files),round(r['duration'],2))
        return True
if __name__=='__main__':
    jobs=joblist()
    if '--plan' in sys.argv:
        atomic(queue/'plan.json',[info(job) for job in jobs])
        for typ in ['motion','sphere','photo']:
            print(typ,len([j for j in jobs if j[0].startswith(typ)]),sum(len(j[3]) for j in jobs if j[0].startswith(typ)))
        sys.exit(0)
    only=E.get('ONLY','').split(',')
    for job in jobs:
        if only[0] and not job[0].startswith(tuple(only)):continue
        if execute(job) is False:sys.exit(2)
    log('ALL_ASSIGNED')
