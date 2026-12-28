"""Export the 24 fps launch list and camera coordinates from the existing cuts."""
import json, os,sys, math
from pathlib import Path
from math import sin,pi,exp
if os.environ.get("SNAPSHOT")=="1":
    print((Path(__file__).parent / "film" / "camera.json").read_text())
    sys.exit()
src=Path(os.environ.get("MOVIE_SRC","src"))/"film"
sys.path.insert(0,str(src))
from flight import edit,alias,FPS
views={v["id"]:v for v in json.loads((Path(os.environ.get('PROD','run85'))/'views.json').read_text())}
def smooth(t):
    t=min(1.,max(0.,t))
    return t*t*(3.-2.*t)
def lerp(a,b,t):
    return [(1.-t)*x+t*y for x,y in zip(a,b)]
def offset(a,b):
    return [x+y for x,y in zip(a,b)]
def pos(s,v,u):
    t=t2=.71*u+.29*smooth(u)
    lab=s.name=='lab_taps';pane=s.name=='glassfall'
    if lab:
        t=.108*u+.892*smooth((u-.113)/.762)
        t2=.095*u+.905*smooth((u-.245)/.634)
    eye=offset(lerp(s.a,s.b,t),[x*sin(pi*t) for x in s.arch])
    target=lerp(s.c,s.d,t2)
    if not s.absolute:
        eye=offset(eye,v['eye'])
        target=offset(target,v['target'])
    fov=s.fov
    focus=s.focus[0]*(1-t)+s.focus[1]*t if s.focus else 0.
    if s.name=='hoops':
        sec=u*s.duration
        target[2]=2.68+1.01*exp(-((sec-.822)/.71)**2)-1.25*smooth((sec-1.34)/.83)
        target[1]=236.21+2.16*smooth(sec/1.24)-1.25*smooth((sec-2.01)/1.8)
    if lab:
        bowl=smooth((u-.11)/.34)*(1-smooth((u-.417)/.324))
        target[2]-=.245*bowl;target[0]-=.033*bowl
        look=lerp((48.705,73.755,5.213),(48.617,73.787,5.397),smooth((u-.246)/.581))
        look[2]-=.263*bowl;look[0]-=.061*bowl
        focus=sum((k-i)*(j-i) for i,j,k in zip(eye,target,look))/math.dist(eye,target)
        fov+=(24.8-fov)*smooth((u-.365)/.491)
    if pane:
        fov-=4.6*smooth(u)
        focus=(39.20145-eye[1])*math.dist(eye,target)/(target[1]-eye[1])
    return [round(k,7) for k in (*eye,*target,fov,focus)]
cuts=[]
for i,(j,s,a,b,_,_) in enumerate(edit()):
    v=views[alias.get(s.name,s.name)]
    assert a==(cuts[-1]['end'] if len(cuts) else 0)
    cuts.append(dict(slot=i,key=j,name=s.name,start=a,end=b,cue=s.cue,mode=s.mode,ev=s.ev,f=s.aperture,
                     id=v['id'],frames=[pos(s,v,t/(s.count-1)) for t in range(s.count)]))
assert len(cuts)==58 and cuts[-1]['end']==5760
print(json.dumps(dict(fps=FPS,cuts=cuts),separators=(',',':')))
