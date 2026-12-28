"""Repackage delivered photographs and panoramas, or use locally rendered frames."""
import argparse, base64, json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parent
MODES={'day':'晴昼','gold':'斜阳','blue':'暮蓝','rain':'雨后'}
sys.path.insert(0,str(ROOT/'src/portal'))
from markers import draw_points

def link(src,dst):
    if not src.is_file():return
    dst.parent.mkdir(exist_ok=True,parents=True)
    if dst.exists() and dst.samefile(src):return
    new=dst.with_name('.new-'+dst.name)
    new.unlink(missing_ok=True)
    try:os.link(src,new)
    except OSError:shutil.copy2(src,new)
    os.replace(new,dst)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--media',type=Path,help='已交付的校园图集和全景校园所在的目录')
    p.add_argument('--out',type=Path,default=Path('delivery'))
    p.add_argument('--panos',type=Path,default=Path('renders/panos'))
    p.add_argument('--stills',type=Path,default=Path('renders/photos'))
    p.add_argument('--fitted',type=Path,default=Path('renders/fitted'))
    p.add_argument('--types',type=Path,help='自定义图集与全景的渲染来源 JSON')
    p.add_argument('--preview',action='store_true',help='允许只打包部分视点')
    p.add_argument('--ids',help='只导出列出的机位，以英文逗号分开')
    a=p.parse_args()
    out=a.out.resolve()
    out.mkdir(exist_ok=True,parents=True)
    prod=Path(os.environ.get('PROD','dist')).resolve()
    art=ROOT/'assets/portal'
    db=prod/'views.json';views=json.loads(db.read_text())
    env=dict(os.environ,DEST=str(out),PROD=str(prod),VIEWS=str(db),CHAPTERS=str(ROOT/'film/chapters.json'),
             SPLIT='1',PYTHON=sys.executable,HTML=str(out/'全景校园/全景校园.html'),
             PREVIEW=str(int(bool(a.ids or a.preview))))
    env['DROP_ROOT']=str(ROOT/'cfd')
    env['FLOW_GZ']=str(ROOT/'web/assets/air.gz')
    wanted=set(a.ids.split(',')) if a.ids else {v['id'] for v in views}
    if not wanted.issubset({v['id'] for v in views}):raise SystemExit('请用 dist/views.json 中的视点编号。')
    with tempfile.TemporaryDirectory(prefix='.catalog-',dir=out) as work:
        tmp=Path(work);(tmp/'web/assets').mkdir(parents=True)
        for folder in ['photos','panos','fitted']:(tmp/folder).mkdir()
        if a.media:
            media=a.media.resolve()
            if media==out:raise SystemExit('请使用独立的输出目录。')
            album=media/'校园图集'
            for image in (album/'水景').glob('*'):
                if image.suffix in ('.jpg','.js'):link(image,out/'校园图集/水景'/image.name)
            if not album.is_dir():raise SystemExit('找不到已交付的校园图集。')
        for key,*_ in json.loads((ROOT/'src/portal/weather.json').read_text(encoding='utf-8')):
            name='weather-'+key+'.webp'
            source=album/'预览'/name if a.media and (album/'预览'/name).is_file() else art/name
            if not source.is_file():raise SystemExit('缺少天气图 '+name)
            link(source,out/'校园图集/预览'/name)
        sunlight=album/'日照' if a.media and (album/'日照').is_dir() else art/'日照'
        for image in sunlight.glob('*.webp'):
            link(image,out/'校园图集/日照'/image.name)
        for i,v in enumerate(views,1):
            k=v['id']
            if k not in wanted:continue
            for mode,sub in MODES.items():
                idmode=k+'-'+mode
                name=idmode+'.jpg'
                if a.media:
                    clean=re.sub(r'[· /]+','',v['title'])
                    link(album/sub/f'{i:02d}-{clean}.jpg',tmp/'photos'/name)
                    wrapper=media/'全景校园/全景数据'/('view-'+idmode+'.js')
                    if wrapper.is_file():
                        # Load no JavaScript. Only accept the JPEG payload in a known static envelope.
                        parts=wrapper.read_bytes().split(b'"')
                        if len(parts)!=5 or parts[1].decode()!=wrapper.stem:
                            raise ValueError('Unknown panorama file: '+wrapper.name)
                        jpg=base64.b64decode(parts[3],validate=True)
                        if not jpg.startswith(b'\xff\xd8\xff'):raise ValueError(wrapper.name)
                        (tmp/'panos'/name).write_bytes(jpg)
                else:
                    link(a.stills/name,tmp/'photos'/name)
                    link(a.panos/name,tmp/'panos'/name)
        for i,(k,v) in enumerate(draw_points(views).items(),1):
            if k in wanted:
                f=album/'实景对位'/f'{i:02d}-{v["name"]}.jpg' if a.media else a.fitted/(k+'.jpg')
                link(f,tmp/'fitted'/(k+'.jpg'))
        photos=len(list((tmp/'photos').glob('*.jpg')))
        panos=len(list((tmp/'panos').glob('*.jpg')))
        if not (photos or panos):raise SystemExit('没有找到与机位匹配的图片，请检查素材目录。')
        print('照片',photos,'全景',panos,flush=True)
        types=a.types or (art/'types.json' if a.media else None)
        origins=json.loads(types.read_text(encoding='utf-8')) if types else {}
        selected={}
        for group,folder in [('stills','photos'),('spheres','panos')]:
            selected[group]={q.name:origins.get(group,{}).get(q.name,'Cycles')
                             for q in (tmp/folder).glob('*.jpg')}
        (tmp/'types.json').write_text(json.dumps(selected))
        env.update(STILLS=str(tmp/'photos'),FITTED=str(tmp/'fitted'),PANO_DIR=str(tmp/'panos'),TYPES=str(tmp/'types.json'))
        if panos:subprocess.run(['node',str(ROOT/'src/atlas/pack.cjs')],env=env,cwd=tmp,check=True)
        if photos:subprocess.run([sys.executable,str(ROOT/'src/portal/build.py')],env=env,cwd=tmp,check=True)
        if a.media:
            for name in ['丰李校园.mp4','丰李校园·环境声.mp4']:
                link(media/name,out/name)
            if not (out/'自由漫游.html').exists():link(media/'自由漫游.html',out/'自由漫游.html')
    print('输出目录',out)
if __name__=='__main__':main()
