"""Build the offline photo edition and its companion notes from the final views."""
import os,json,re,shutil,html,sys,subprocess,base64
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageOps
src=Path(__file__).resolve().parent
ROOT=Path(os.getenv('DEST','delivery'))
DIR=ROOT/'校园图集'
PREV=DIR/'预览'
PREV.mkdir(exist_ok=True,parents=True)
prod=Path(os.getenv('PROD','dist'))
v=json.loads((prod/'views.json').read_text())
photos=Path(os.getenv('STILLS','renders/photos'))
light={'day':'晴昼','gold':'斜阳','blue':'暮蓝','rain':'雨后'}
partial=os.environ.get('PREVIEW')=='1'
tour=ROOT/'全景校园/全景数据'
spheres={x['id']:[k for k in light if (tour/('view-'+x['id']+'-'+k+'.js')).is_file()] for x in v}
scount=sum(map(len,spheres.values()))
typesFile=Path(os.environ.get('TYPES','grading/catalog/types.json'))
types=json.loads(typesFile.read_text()) if typesFile.is_file() else {}
scyc=sum(k=='Cycles' for k in types.get('spheres',{}).values())
pcyc=sum(k=='Cycles' for k in types.get('stills',{}).values())
photo_views=[]
def js(o):return json.dumps(o,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
def make_pair(x):
    f,p,t,cover=x
    p.parent.mkdir(exist_ok=True,parents=True)
    if p.is_symlink() or not p.exists() or not p.samefile(f) and (f.stat().st_size!=p.stat().st_size or f.stat().st_mtime>p.stat().st_mtime):
        tmp=p.with_name('.tmp-'+p.name)
        tmp.unlink(missing_ok=True)
        try:os.link(f,tmp)
        except OSError:shutil.copy2(f,tmp)
        tmp.replace(p)
    todo=[(t,838,84)]
    if cover:todo.append((PREV/('cover-'+t.stem+'.webp'),2680,92))
    for name,width,q in todo:
        if name.exists() and name.stat().st_mtime>=f.stat().st_mtime:continue
        with Image.open(f) as im:
            if im.size!=(5760,3840):raise ValueError(f)
            im.draft('RGB',(width,width*2//3))
            im.thumbnail((width,round(width*2/3)),Image.Resampling.LANCZOS)
            im.save(name,'WEBP',quality=q,method=4)
jobs=[];catalog=[];n=0
for i,c in enumerate(v,1):
    clean=re.sub(r'[· /]+','',c['title'])
    item={k:c[k] for k in ['id','title','area','note','mode']}
    item['n']=i;item['file']={}
    for k,label in light.items():
        code=c['id']+'-'+k
        f=(photos/(code+'.jpg')).resolve()
        if not f.exists():continue
        dest=DIR/label/(f'{i:02d}-'+clean+'.jpg')
        t=PREV/(code+'.webp')
        item['file'][k]=dest.relative_to(ROOT).as_posix()
        jobs.append((f,dest,t,c['id'] in ('gate_wide','wall','aerial_axis','class_front','gate_drone','track','teach_match','museum','field_match','hoops','dine','reading','computer')))
        n+=1
    if item['file']:catalog.append(item)
    photo_views.append(item)
with ThreadPoolExecutor(max_workers=5) as pool:list(pool.map(make_pair,jobs))
for item in catalog:
    if item['id']=='gate_wide' and 'gold' in item['file']:
        cover=PREV/'cover-gate_wide-gold.webp'
        with Image.open(cover) as im:
            im.thumbnail((2360,1573),Image.Resampling.LANCZOS)
            im.save('web/assets/cover.webp',quality=92,method=5)
print('photos',n,'cameras',len(catalog),'all',len(v))
sources=json.loads((src/'credits.json').read_text())
chapters=Path(os.getenv('CHAPTERS','film/chapters.json'))
cuts=json.loads(chapters.read_text()) if chapters.exists() else [
    dict(name='北门',time=0),dict(name='连桥',time=24.5),dict(name='教室',time=38.5),dict(name='科技馆',time=56),dict(name='餐厅',time=94),dict(name='运动场',time=113)]
moments=[row for row in json.loads((src/'weather.json').read_text()) if (PREV/('weather-'+row[0]+'.webp')).is_file()]
cfg=dict(views=catalog,spheres=spheres,moments=moments,total=len(v),nwalk=sum(1 for x in v if x['mode']=='walk'),n=n,lights=light,cuts=cuts,partial=partial)
from water_pair import publish as publish_water
cfg['flow']=publish_water(DIR/'水景')
from sections import publish as publish_sections
cfg['dropSections']=publish_sections(DIR/'水景'/'雨滴.js')
cfg['sunCalendar']=all((DIR/'日照'/f'{place}-{month}-{t}.webp').is_file()
    for place in ('class_teacher','class_window','teach_match')
    for month in ('06','12') for t in range(480,1021,15))
edit_file=chapters.with_name('edits.json')
if edit_file.is_file():
    names={i['id']:i['title'] for i in v}
    places={'cascade':'spring','glassfall':'sash','distant':'overall','class_window':'class_teacher'}
    cfg['shots']=[]
    for item in json.loads(edit_file.read_text()):
        key=places.get(item['name'],item['name'])
        cfg['shots'].append([item['start'],item['stop'],key,names.get(key,key),
                             item['light'],item['index']])
air_data=Path(os.getenv('FLOW_GZ','web/assets/air.gz'))
plan_file=src.parent/'client'/'map.svg'
cfg['anemos']=[]
if air_data.is_file() and plan_file.is_file() and cfg['sunCalendar']:
    key=PREV/'风场.js'
    if not key.is_file() or key.stat().st_mtime<air_data.stat().st_mtime:
        res=base64.b64encode(air_data.read_bytes()).decode('ascii')
        key.write_text('document.currentScript.decodeBreeze("'+res+'");')
    shutil.copy2(plan_file,PREV/'校园平面.svg')
    wind_order=['spring','axis','teach_open','basket','dining','track','houde_plaza','arrival']
    for name in wind_order:
        camera=next((c for c in v if c['id']==name),None)
        if camera:cfg['anemos'].append([name,camera['title'],*camera['eye'][:2]])
def save(template,out,config):
    s=(src/template).read_text()
    for key,filename in [('STYLE','portal.css'),('FLOW','flow.html'),('FLOWJS','flow.js'),('FLOWCSS','flow.css'),('SECTION','section.html'),('SECTIONJS','section.js'),('SECTIONCSS','section.css'),('MAIN','portal.js'),('NOTES','notes.js'),('STAMP','stamp.svg'),('GUIDE','guide.html'),('WSTYLE','weather.css'),('WEATHERJS','weather.js'),('WEATHER','weather.html'),('AIRHTML','breeze.html'),('AIRCSS','breeze.css'),('AIRUI','breeze.js')]:
        if '<!--'+key+'-->' in s:s=s.replace('<!--'+key+'-->',(src/filename).read_text())
    if '/*AIRFIELD*/' in s:
        s=s.replace('/*AIRFIELD*/',(src.parent/'client'/'airfield.mjs').read_text().replace('export ',''))
    if not config.get('dropSections'):s=re.sub(r'<!--DROPBEGIN-->.*?<!--DROPEND-->','',s,flags=re.S)
    if not config.get('flow'):s=re.sub(r'<!--WATERBEGIN-->.*?<!--WATEREND-->','',s,flags=re.S)
    s=s.replace('/*CATALOG*/',js(config))
    for key,value in [('NCAM',len(v)),('NWALK',cfg['nwalk']),('NP',n),('NSRC',len(sources)),('NALL',scount),('CYC',scyc),('WGL',scount-scyc),('PHC',pcyc),('PHW',n-pcyc),('NPRINT',len(catalog)),('FILMW',os.getenv('FILMW','4K'))]:
        s=s.replace('@@'+key+'@@',str(value))
    if '<!--FILM-->' in s:s=s.replace('<!--FILM-->','丰李校园.mp4')
    (ROOT/out).write_text(s)
save('home.html','打开校园.html',cfg)
from markers import draw_points
pairs=draw_points(v)
# Each photograph has its own sensor aspect and camera. Do not fit points to
# a cropped still, even for in-progress previews.
fits=Path(os.environ.get('FITTED','renders/fitted'))
folder=DIR/'实景对位'
folder.mkdir(exist_ok=True,parents=True)
def add_fitted(job):
    i,(k,a)=job
    f=fits/(k+'.jpg')
    if not f.exists() and partial:return None
    target=folder/(f'{i:02d}-'+a['name']+'.jpg')
    preview=PREV/('fit-'+k+'.webp')
    if not target.exists() or not target.samefile(f) and (target.stat().st_mtime!=f.stat().st_mtime or f.stat().st_size!=target.stat().st_size):
        tmp=target.with_name('.tmp-'+target.name)
        tmp.unlink(missing_ok=True)
        try:os.link(f,tmp)
        except OSError:shutil.copy2(f,tmp)
        tmp.replace(target)
    with Image.open(f) as im:
        if abs(im.width*a['h']/a['w']-im.height)>.65:raise ValueError('wrong aspect '+str(f))
        a.update(image=preview.relative_to(ROOT).as_posix(),full=target.relative_to(ROOT).as_posix(),size=list(im.size))
        if not preview.exists() or preview.stat().st_mtime<f.stat().st_mtime:
            im.thumbnail((2304,2304),Image.Resampling.LANCZOS)
            im.save(preview,'WEBP',quality=92,method=5)
    return k,a
with ThreadPoolExecutor(max_workers=4) as pool:
    pairs=dict(r for r in pool.map(add_fitted,enumerate(pairs.items(),1)) if r)
print('matched',len(pairs),'anchors',sum(len(c['marks']) for c in pairs.values()))
save('notes.html','建模依据.html',{**cfg,'views':photo_views,'sources':sources,'projections':pairs})
