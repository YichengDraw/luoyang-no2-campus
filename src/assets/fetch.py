"""Collect the relevant public CC0 PBR originals for a local render."""
import json,os,subprocess,sys,pathlib,concurrent.futures,time,zipfile
from pathlib import Path
dest=Path('assets'); dest.mkdir(exist_ok=True)
ref=Path('reference');ref.mkdir(exist_ok=True)
def grab(url,file):
    if file.exists() and file.stat().st_size>0:return file
    temp=file.with_suffix(file.suffix+'.partial')
    temp.parent.mkdir(exist_ok=True,parents=True)
    rc=subprocess.run(['curl','--noproxy','*','-fSLs','--retry','2','--max-time','120','-A','LuoyangCampus/1.0 (local personal scene reconstruction)',url,'-o',str(temp)])
    if rc.returncode:raise IOError((url,rc.returncode))
    os.replace(temp,file);return file
def data(k):return json.loads(grab('https://api.polyhaven.com/files/'+k,ref/(k+'.json')).read_text())
def task(k):
    try:
        if k.startswith('ambient:'):
            name=k.split(':')[-1]
            fn=name+'_2K-JPG.zip'
            zipfile.ZipFile(grab('https://ambientcg.com/get?file='+fn,ref/fn)).extractall(dest/name)
        elif k.endswith('puresky'):
            url=data(k)['hdri']['4k']['hdr']['url']
            grab(url,dest/(k+'.hdr'))
        elif k.startswith('model:'):
            name=k.split(':')[-1];d=data(name)['gltf']['1k']['gltf']
            p=dest/name
            for fn,inf in [(name+'.gltf',d)]+list(d['include'].items()):
                if '..' not in fn:grab(inf['url'],p/fn)
        else:
            d=data(k)
            for a in ('Diffuse','nor_gl','Rough'):
                if a in d:grab(d[a]['2k']['jpg']['url'],dest/k/(a+'.jpg'))
        print('done',k,flush=True)
    except Exception as e:
        print('issue',k,str(e),flush=True)
items='''kloofendal_43d_clear_puresky kloofendal_overcast_puresky qwantani_dusk_2_puresky qwantani_late_afternoon_puresky concrete_wall_004 wood_textured_concrete white_plaster_02 concrete_pavement_02 terrazzo_tiles granite_tile white_maple_veneer asphalt_02 chinese_hackberry_bark clean_asphalt rectangular_paving concrete_floor_02 ambient:Grass004 model:tree_small_02 model:shrub_02 model:shrub_04'''.split()
with concurrent.futures.ThreadPoolExecutor(5) as pool:
    list(pool.map(task,sys.argv[1:] or items))
