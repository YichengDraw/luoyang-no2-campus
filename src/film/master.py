"""Finish the campus film one continuous shot at a time.
Run at the source root after FINAL_RIG=1 python3 src/film/insert.py.
python3 src/film/master.py proofs | encode | mux | audit.
All sources are rendered frames, in the original 24 Hz time base.
"""
import os,sys,math,subprocess as sp,time,json,shutil,concurrent.futures as futures
from pathlib import Path as P
import numpy as np
import cv2 as cv
from PIL import Image, ImageDraw, ImageFont
cv.setNumThreads(1)
cv.ocl.setUseOpenCL(False)
e=os.environ
W=int(e.get('FULL_WIDTH','1920'));H=W*9//16
end=5760;fps=24
folder=P(e.get('FINISH','grading/ed'+str(W)));folder.mkdir(parents=True,exist_ok=True)
units=json.loads(P('film/edits.json').read_text())
version=e.get('GRADE','3')
web4=P(e.get('FRAMES4','build/webcine/frames'))
web2=P(e.get('FRAMES2','build/webcine-2k/frames'))
film=P(e.get('MASTER','delivery/丰李校园.mp4'))
def log(*args):print(*args,flush=True)
def movies(s):
    i=s['index']; k=s['first']
    if i==10:yield 'web-winter',web4.parent/'noon',s['start']
    if i in (206,17,211):yield 'web-interior',web4.parent/'inside',s['start']
    if i==4:yield 'liquid-wide',P('film/jetwide'),k
    if i==202:yield 'liquid',P('film/solute'),k
    if i>=200:yield 'model-2k',P('film/hero'),k
    if i<100:yield 'model-2k',P('film/rest'),k
    yield 'model-4k',P(s['source']),k
    if i in (11,207,15,101,209,210,28):yield 'web-shutter',web4.parent/'shutter',s['start']
    yield 'web-4k',web4,s['start']
    yield 'web-2k',web2,s['start']
def select(s):
    for mode,d,f in movies(s):
        if e.get('ONLYWEB') and not mode.startswith('web'):continue
        pics=[d/('%06d.jpg'%(f+j)) for j in range(s['stop']-s['start'])]
        if not d.exists() or not pics[-1].exists():continue
        if not all(p.is_file() and p.stat().st_size>5000 for p in pics):continue
        times=[p.stat().st_mtime_ns for p in pics]
        return mode,pics,[s['index'],s['name'],s['start'],s['stop'],mode,str(pics[0]),max(times),version,W]
    raise FileNotFoundError(str(s))
def path(s):return folder/('%04d-%s.mp4'%(s['start'],s['name']))
def smooth(x):
    x=min(1,max(0,x));return x*x*(3-2*x)
def caption(opening):
    # A separate alpha plane keeps the title independent of camera exposure.
    sc=2; w=W*sc;h=H*sc;k=w/1920
    a=Image.new('RGBA',(w,h));pen=ImageDraw.Draw(a)
    main='assets/fonts/opentype/noto/NotoSerifCJK-Regular.ttc'
    plain='assets/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
    brush='assets/MaShanZheng.ttf'
    def title(t,x,y,px,tracking,font,color,index=2):
        f=ImageFont.truetype(font,round(px*k),index=index)
        length=sum(f.getlength(l) for l in t)+tracking*k*(len(t)-1)
        left=x*k-length/2
        for l in t:
            span=f.getlength(l)
            pen.text((left+span/2,y*k),l,font=f,fill=color,anchor='mm')
            left+=span+tracking*k
    ivory=(255,249,230,255)
    if opening:
        title('风过丰李',953,484,139,20,brush,ivory,0)
        pen.rounded_rectangle(tuple(round(i*k) for i in (1274,441,1314,524)),radius=round(5*k),fill=(160,50,35,248))
        for i,l in enumerate('二高'):title(l,1294,461+38*i,31,0,brush,ivory,0)
        title('洛阳市第二高级中学　丰李校区',960,615,28,8,main,ivory)
        for x in (616,1236):
            pen.line((x*k,615*k,(x+68)*k,615*k),fill=(241,222,179,199),width=max(1,round(.95*k)))
    else:
        title('洛阳市第二高级中学',960,499,50,12,main,ivory)
        title('丰李校区　 /　 公开资料三维重建',960,589,21,6,plain,(242,230,209,225))
    a=a.resize((W,H),Image.Resampling.LANCZOS)
    box=a.getbbox(); rgb=np.asarray(a.crop(box))
    return box,rgb[:,:,:3][:,:,::-1].astype(np.float32),rgb[:,:,3:].astype(np.float32)/255.
titles={}
def matte(im,t):
    t/=fps
    if t>8.5 and t<234.8:return im
    intro=t<10
    al=smooth((t-.92)/1.16)*smooth((7.82-t)/1.28) if intro else smooth((t-235.30)/1.03)*smooth((239.85-t)/1.12)
    lum=(.37+.63*smooth((t-5.5)/2.82)) if intro else 1.-.988*smooth((t-234.95)/2.63)
    lum*=smooth((t+.02)/1.26) if intro else smooth((240-t)/1.25)
    img=cv.convertScaleAbs(im,alpha=lum)
    if al>.00001:
        if intro not in titles:titles[intro]=caption(intro)
        (x,y,X,Y),color,mask=titles[intro]
        area=img[y:Y,x:X]
        area[:]=np.clip(area+(color-area)*(al*mask)+.5,0,255).astype('uint8')
    return img
# Tone curves for the four times of day. OpenCV works in BGR order.
def curve(mode,ray):
    x=np.arange(256,dtype=np.float32);r=x/255
    contrast={'day':.089,'gold':.107,'rain':.073,'blue':.06}.get(mode,.08)
    if not ray:contrast+=.034
    base=x+contrast*(x-119)*4*r*(1-r)
    low=(1-r)**3;hi=r**2
    lift=5.5 if mode=='blue' else 3.1
    warm={'day':2.25,'gold':3.45,'rain':1.2,'blue':.45}.get(mode,2.3)
    if not ray and mode=='day':warm+=2.4
    mid=4*r*(1-r)
    b=base+lift*low+1.75*low-warm*mid-2.25*hi
    g=base+(lift+1)*low+mid*.54-1.5*hi
    a=base+(lift-.42)*low+warm*mid-.34*hi
    return np.rint(np.clip(np.stack((b,g,a),axis=1),0,255)).astype('uint8').reshape((256,1,3))
def makevignette():
    y,x=np.ogrid[-1:1:complex(H),-1:1:complex(W)]
    r=(x*x*.58+y*y*.42)
    return np.float32(1.011-.029*r-.115*r**2)
vig=makevignette()
def grade(im,s,mode,lut,frame):
    big=im.shape[1]
    if big!=W:im=cv.resize(im,(W,H),interpolation=cv.INTER_AREA if big>W else cv.INTER_LANCZOS4)
    im=cv.LUT(im,lut)
    # Small halation around bright windows and lamps, in linearised highlights.
    small=cv.resize(im,(W//8,H//8),interpolation=cv.INTER_AREA)
    y=cv.cvtColor(small,cv.COLOR_BGR2GRAY)
    threshold=152 if s['light']=='blue' else 193
    bright=np.clip((y.astype('f')-threshold)/(248-threshold),0,1)**1.7
    halo=bright[:,:,None]*small
    glow=cv.GaussianBlur(halo,(0,0),1.45*W/1920.)*.55+cv.GaussianBlur(halo,(0,0),6.35*W/1920.)*.45
    glow*=np.float32([.048,.060,.071] if s['light']=='blue' else [.037,.043,.049])
    if mode.endswith('2k') and W>1920:im=cv.addWeighted(im,1.22,cv.GaussianBlur(im,(5,5),1.35),-.22,0)
    elif mode.startswith('web'):im=cv.addWeighted(im,1.073,cv.GaussianBlur(im,(3,3),.85),-.073,0)
    planes=cv.split(im)
    for p in planes:cv.multiply(p,vig,dst=p,dtype=cv.CV_8U)
    im=cv.merge(planes)
    haze=cv.resize(np.uint8(glow+.5),(W,H),interpolation=cv.INTER_LINEAR)
    im=cv.add(im,haze)
    return matte(im,frame)
def process_job(s):
    tick=time.monotonic();mode,pics,description=select(s)
    dst=path(s);meta=dst.with_suffix('.json')
    if dst.is_file() and meta.is_file() and json.loads(meta.read_text())==description and not e.get('FORCE'):return
    lut=curve(s['light'],not mode.startswith('web'))
    tmp=dst.with_suffix('.part.mp4')
    params=['ffmpeg','-hide_banner','-nostdin','-loglevel','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-framerate','24','-i','-',
       '-an','-vf','scale=in_range=pc:out_range=tv:out_color_matrix=bt709:flags=bicubic+accurate_rnd,format=yuv420p',
       '-c:v','libx264','-profile:v','high','-level:v','5.1' if W>1920 else '4.1','-pix_fmt','yuv420p','-color_primaries','bt709','-colorspace','bt709','-color_trc','bt709','-color_range','tv',
       '-preset',e.get('SPEED','medium'),'-threads',e.get('THREADS','5'),'-filter_threads','1','-crf',e.get('CRF','16.3'),'-g','48','-keyint_min','24','-sc_threshold','0','-x264-params','aq-mode=3:aq-strength=0.76:bframes=3:open-gop=0:ref=3',
       '-video_track_timescale','24000',str(tmp)]
    log('start',s['name'],mode,len(pics))
    pr=sp.Popen(params,stdin=sp.PIPE)
    try:
        for j,p in enumerate(pics):
            im=cv.imread(str(p),cv.IMREAD_COLOR)
            if im is None or im.shape[0]*16!=im.shape[1]*9:raise ValueError(str(p))
            a=grade(im,s,mode,lut,s['start']+j)
            pr.stdin.write(memoryview(a))
    finally:
        pr.stdin.close(); ret=pr.wait()
    if ret:raise RuntimeError(str(dst))
    tmp.replace(dst);meta.write_text(json.dumps(description))
    log('done',s['index'],s['name'],mode,len(pics),'seconds',round(time.monotonic()-tick,2),round(dst.stat().st_size/1e6,2),'MB')
def proof(steps):
    for t in steps:
        s=next(z for z in units if z['start']<=t<z['stop']);mode,pics,desc=select(s)
        i=t-s['start'];p=pics[i]
        if e.get('PICK'):
            for k,d,f in movies(s):
                a=d/('%06d.jpg'%(i+f))
                if k==e['PICK'] and a.exists():p=a;mode=k;break
        im=cv.imread(str(p),1)
        pic=grade(im,s,mode,curve(s['light'],not mode.startswith('web')),t)
        cv.imwrite(str(folder/('review-%04d.jpg'%t)),pic,[cv.IMWRITE_JPEG_QUALITY,97]);log(t,s['name'],mode)
def mux():
    listing=[];manifest=[];source_totals={}
    for s in units:
        dst=path(s);data=json.loads(dst.with_suffix('.json').read_text())
        assert data[0:4]==[s['index'],s['name'],s['start'],s['stop']] and data[-1]==W and dst.is_file(),(s,dst)
        n=s['stop']-s['start'];mode=data[4]
        manifest.append(data);source_totals[mode]=n+source_totals.get(mode,0)
        listing.append("file '"+str(dst.resolve())+"'\nduration %.09f\n"%(n/fps))
    (folder/'shots.txt').write_text(''.join(listing))
    (folder/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=1));log('sources',source_totals)
    assert sum(source_totals.values())==end
    film.parent.mkdir(exist_ok=True,parents=True)
    tmp=film.with_suffix('.part.mp4')
    cmd=['ffmpeg','-hide_banner','-loglevel','warning','-nostdin','-y','-f','concat','-safe','0','-i',str(folder/'shots.txt'),'-i','film/audio/cinema.wav','-i','film/audio/location.wav','-f','ffmetadata','-i','film/chapters.txt',
        '-map','0:v:0','-map','1:a:0','-map','2:a:0','-map_metadata','3','-map_chapters','3','-c:v','copy','-video_track_timescale','24000','-c:a','aac','-ar','48000','-ac','2','-b:a:0','288k','-b:a:1','224k',
        '-metadata','title=风过丰李 · 洛阳市第二高级中学','-metadata:s:a:0','language=zho','-metadata:s:a:0','handler_name=配乐与环境声','-metadata:s:a:1','language=zho','-metadata:s:a:1','handler_name=环境声','-disposition:a:0','default','-disposition:a:1','0',
        '-movflags','+faststart',str(tmp)]
    sp.run(cmd,check=True)
    info=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_chapters','-of','json',str(tmp)]))
    vid=info['streams'][0];assert int(vid['nb_frames'])==end and abs(float(vid['duration'])-240)<.005,vid
    assert len(info['chapters'])==len(json.load(open('film/chapters.json')))
    assert sum(q['codec_type']=='audio' and abs(float(q['duration'])-240)<.005 for q in info['streams'])==2
    tmp.replace(film)
    log('final',film,vid['width'],vid['height'],vid['nb_frames'],vid['duration'],len(info['chapters']),film.stat().st_size)
def audit():
    for s in units:
        p=path(s);mode,arr,desc=select(s)
        ok=p.exists() and p.with_suffix('.json').exists() and json.loads(p.with_suffix('.json').read_text())==desc
        if e.get('ALL') or not ok:log('done' if ok else 'want',s['index'],s['name'],mode,len(arr))
if __name__=='__main__':
    start=time.monotonic()
    what=sys.argv[1]
    if what=='proofs':proof([int(x) for x in sys.argv[2:]] or [111,254,398,534,777,861,957,1615,1780,1909,2110,3220,4339,5121,5365,5617,5698])
    elif what=='encode':
        keys=set(int(i) for i in sys.argv[2:])
        jobs=[s for s in units if not keys or s['index'] in keys]
        with futures.ThreadPoolExecutor(int(e.get('JOBS','5'))) as pool:list(pool.map(process_job,jobs))
    elif what=='mux':mux()
    elif what=='audit':audit()
    else:raise ValueError(what)
    log('elapsed',round(time.monotonic()-start,3))
