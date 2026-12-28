"""Render distributed, restartable ranges using Blender/Cycles in background.
The hero tracking shots use physical cameras, focus interpolation and motion blur.
"""
from pathlib import Path
import os,sys,math,bpy,time,json
import numpy as np
from math import sin,cos,exp,radians,pi
from mathutils import Vector,Quaternion
sys.path[:0]=[str(Path(__file__).resolve().parent),str(Path.cwd()/'src/bake')]
alias={}
if os.environ.get('FINAL_RIG')=='1':from flight import shots,timeline,FPS,alias
elif os.environ.get('EXTRA_FILM')=='1':from insert import shots,timeline,FPS
else:from sequence import shots,timeline,FPS
import importlib.util
spec=importlib.util.spec_from_file_location('campus_cycles',Path.cwd()/'src/bake/cycles.py')
lib=importlib.util.module_from_spec(spec);spec.loader.exec_module(lib)
e=os.environ
get=e.get
sc=bpy.context.scene;lib.sc=sc
lib.device()
import water
water.install(sc)
dir=Path(get('OUT','film/main'))
dir.mkdir(exist_ok=True,parents=True)
prev=int(get('PREVIEW','0'))
blur=bool(int(get('BLUR',str(int(not prev)))))
sc.render.use_motion_blur=blur
sc.render.motion_blur_shutter=float(get('SHUTTER','.437'))
sc.cycles.use_animated_seed=False;sc.cycles.seed=436
sc.render.fps=FPS;sc.render.resolution_percentage=100
sc.render.use_persistent_data=True
sc.render.dither_intensity=.82
sc.cycles.pixel_filter_type='BLACKMAN_HARRIS'
sc.cycles.filter_width=float(get('FILTER','1.292'))
sc.render.use_file_extension=True
l=bpy.data.cameras.new('画幅 · 主镜')
l.sensor_width=36;l.sensor_fit='HORIZONTAL';l.clip_start=.045;l.clip_end=4100
cam=lib.obj('Film.Camera',l,sc.collection);cam.rotation_mode='QUATERNION'
sc.camera=cam
l.dof.aperture_blades=8
l.dof.aperture_rotation=.15
things={}
for o in sc.objects:
    if o.name.split('.')[0] in ('slide','globe','fan','pendulum','basketball','jetSpray'):
        things.setdefault(o.name.split('.')[0],[]).append(o)
for k in things:things[k].sort(key=lambda o:o.name)
def setsun(period):
    for k in ('SKY','SUN','AZ'):e.pop(k,None)
    if period=='day':e.update(AZ='-32',SKY='1.15',SUN='4.09',HAZE='.000338')
    if period=='gold':e.update(AZ='-21',SKY='.675',SUN='4.42',HAZE='.000418')
    if period=='blue':e.update(AZ='120',SKY='.101',HAZE='.000391')
    if period=='rain':e.update(AZ='-31',SKY='.4',SUN='0',HAZE='.000925')
    if get('LENS_SKY'):e['SKY']=get('LENS_SKY')
    if get('LENS_HAZE'):e['HAZE']=get('LENS_HAZE')
    if get('LENS_SUN'):e['SUN']=get('LENS_SUN')
    lib.daytime(period)
    sc.view_settings.use_white_balance=True
    sc.view_settings.white_balance_temperature={'day':6180,'blue':5740,'gold':5850,'rain':6300}[period]
def keys(o,*properties):
    for path in properties:o.keyframe_insert(data_path=path,frame=frame)
def smooth(t):
    return t*t*(3-2*t)
def clamp(t):return min(max(t,0.),1.)
def lens(shot,u):
    eye0=ref.location if not shot.absolute else Vector()
    target0=Vector(ref['目标']) if not shot.absolute else Vector()
    # Ease gently near the cut, keeping 71% speed through both ends.
    t=u*.71+.29*smooth(u)
    eye=eye0+Vector(shot.a).lerp(Vector(shot.b),t)+Vector(shot.arch)*sin(pi*t)
    target=target0+Vector(shot.c).lerp(Vector(shot.d),t)
    if shot.name=='hoops':
        sec=u*shot.duration
        target.z=2.68+1.01*exp(-((sec-.822)/.71)**2)-1.25*smooth(clamp((sec-1.34)/.83))
        target.y=236.21+2.16*smooth(clamp(sec/1.24))-1.25*smooth(clamp((sec-2.01)/1.8))
    if wet is not None:
        eye,target,pull=wet.frame(u,l)
        keys(l,'lens')
    cam.location=eye;cam.rotation_quaternion=(target-eye).to_track_quat('-Z','Y')
    keys(cam,'location','rotation_quaternion')
    if shot.focus:
        l.dof.focus_distance=pull if wet is not None else shot.focus[0]*(1-t)+shot.focus[1]*t
        keys(l,'dof.focus_distance')
def ballistic(t):
    T=1.18;z0=1.89;g=9.80665;v=(3.256-z0)/T+.5*g*T
    vy=(239.024-234.3)/T;y0=234.30
    z=z0+v*t-.5*g*t*t
    floor=.326;xc=46.1
    if z>=floor:return (xc,y0+vy*t,z)
    f=(v+(v*v+2*g*(z0-floor))**.5)/g
    y0+=vy*f
    t-=f;v=(g*f-v)*.71;vy=-.58
    for i in range(12):
        dt=2*v/g
        if dt>t:return (xc,y0+vy*t,floor+v*t-.5*g*t*t)
        y0+=vy*dt;t-=dt;v*=.726;vy*=.982
    return (xc,y0,floor)
motionfile=Path('src/film/basket.json')
trajectory=json.loads(motionfile.read_text()) if motionfile.exists() else None
def actors(name,t):
    if name=='arrival':
        op=smooth(clamp((t-.21)/2.91))
        for o,x,dx in zip(things['slide'],[-10.58,-5.26,.06,5.38],[0.,-5.32,5.32,0]):
            if dx:
                o.location.x=x+dx*op;keys(o,'location')
    if name in ['globe','museum','cradle']:
        o=things['globe'][0]
        o.rotation_mode='QUATERNION'
        rot=Quaternion((0,0,1),-pi*.5)
        q=Quaternion((sin(radians(23.44)),0,cos(radians(23.44))),.62*t-.81)
        o.rotation_quaternion=rot@q;keys(o,'rotation_quaternion')
    if name=='cradle':
        phase=(9.80665/.381)**.5*t
        for i in (0,5):
            o=things['pendulum'][i]
            a=(max(0.,cos(phase)) if i==0 else min(0.,cos(phase)))*.767*exp(-.096*t)
            o.rotation_euler.y=a;keys(o,'rotation_euler')
    if name=='food':
        for i,o in enumerate(things.get('fan',[])):
            if o.location.z>5.8:continue
            o.rotation_euler.z=i*2.39+t*(8.2+sin(i*.7)*1.05);keys(o,'rotation_euler')
    if name=='hoops':
        o=things['basketball'][0]
        if trajectory:
            s=min(t*trajectory['fps'],len(trajectory['frames'])-1.0001)
            s=max(s,0);j=int(s)
            a,b=trajectory['frames'][j:j+2];u=s-j
            o.location=Vector(a[:3]).lerp(Vector(b[:3]),u)
            o.rotation_mode='QUATERNION'
            o.rotation_quaternion=Quaternion(a[3:]).slerp(Quaternion(b[3:]),u)
            keys(o,'location','rotation_quaternion')
        else:
            o.location=ballistic(t)
            o.rotation_euler.x=t*8.94;keys(o,'location','rotation_euler')
    if name in ('spring','motto','arrival','axis'):
        for i,o in enumerate(things['jetSpray']):
            h=1.29 if i==4 else .79 if i%2 else .63
            o.scale=(h,h,h*(.98+.063*sin(6.9*t+1.13*i)+.028*sin(19.31*t+i)))
            o.rotation_euler.z=t*1.864+i*4.23;keys(o,'rotation_euler','scale')

def animate(shot):
    global ref,frame
    ref=bpy.data.objects['cam.'+alias.get(shot.name,shot.name)]
    sc.frame_start=1;sc.frame_end=shot.count
    sc.view_settings.exposure=(wet.option('EV',shot.ev) if wet else shot.ev)+float(get('EV_ADJUST','0'))
    l.lens=18/math.tan(radians(shot.fov/2))
    l.dof.use_dof=bool(shot.aperture)
    if shot.aperture:l.dof.aperture_fstop=shot.aperture
    for frame in range(0,shot.count+2):
        lens(shot,(frame-1)/(shot.count-1))
        actors(shot.name,(frame-1)/FPS)
    if shot.name=='circuit':
        import switching
        switching.energize()
    sc.frame_set(1)
def clear():
    for o in backup:
        if o.animation_data:o.animation_data_clear()
        mode,mat=backup[o];o.rotation_mode=mode;o.matrix_basis=mat
    for o in (cam,l):
        if o.animation_data:o.animation_data_clear()
    for action in list(bpy.data.actions):
        if not action.users:bpy.data.actions.remove(action)
def selected(i,shot):
    select=get('TAKES','')
    return not select or shot.name in select.split(',') or str(i) in select.split(',')
def actual_frames(i,shot,st,en):
    if prev:
        return sorted(set(round(1+j*(shot.count-1)/max(1,prev-1)) for j in range(prev)))
    return range(max(st,int(get('START','0')))-st+1,min(en,int(get('STOP','100000')))-st+1,int(get('STRIDE','1')))
backup={o:(o.rotation_mode,o.matrix_basis.copy()) for a in things.values() for o in a}
import air
wind=None;net=None
period=None
for i,shot,st,en in timeline():
    if not selected(i,shot):continue
    work=[]
    for j,f in enumerate(actual_frames(i,shot,st,en)):
        output=dir/((f'{i:02d}-{shot.name}-{j:02d}' if prev else f'{st+f-1:06d}')+('.jpg' if lib.flag('JPG') else '.png'))
        if not lib.flag('REPLACE') and output.exists() and output.stat().st_size>1024:continue
        work.append((f,output))
    if not work:continue
    if period!=shot.mode:period=shot.mode;setsun(period)
    lib.log('TAKE',i,shot.name,len(work),period)
    wet=None
    if get('FINAL_RIG')=='1' and shot.name in ('lab_taps','glassfall') and int(get('WET_CUT','1')):
        from wetcut import WetCut
        wet=WetCut(sc,lib.root,shot)
    animate(shot)
    if wet is not None:wet.start()
    outdoors=shot.cue in ('sky','entry','gate','court','water','springfar','gallery','field','evening','rain') and int(get('WIND','1'))
    if outdoors and wind is None:wind=air.Breeze()
    if shot.name=='hoops' and trajectory and net is None:net=air.Net(trajectory)
    for f,out in work:
        t0=time.time()
        sc.frame_set(f)
        if wet is not None:wet.update(f,FPS)
        if outdoors:wind.update((st+f-1)/FPS)
        if shot.name=='hoops' and net is not None:net.update((f-1)/FPS)
        if shot.name in ('motto','spring','cascade','arrival','axis','gate_drone','aerial_axis','distant'):
            import water
            water.update(((f-1)/float(get('CFD_FPS',96 if shot.name=='cascade' else FPS))) if lib.flag('CFD') else (st+f-1)/FPS)

        tmp=out.with_name('.wip-'+out.name)
        sc.render.filepath=str(tmp)
        bpy.ops.render.render(write_still=True)
        tmp.replace(out)
        lib.log('FRAME',i,shot.name,f,str(out),round(time.time()-t0,2))
    if shot.name=='circuit':
        import switching
        switching.rest()
    if wet is not None:wet.close()
    if outdoors:wind.rest()
    if shot.name=='hoops' and net is not None:net.rest()
    clear()
lib.log('FILM_COMPLETE')
