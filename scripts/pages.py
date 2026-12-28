"""Build an online edition from the offline distribution. Requires Pillow and FFmpeg."""
from pathlib import Path
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
import base64,io,sys,shutil,subprocess
root,dest=map(Path,sys.argv[1:3])
dest.mkdir(parents=True,exist_ok=True)
release='https://github.com/YichengDraw/luoyang-no2-campus/releases/download/v1.0/'
def scale(f):
    rel=f.relative_to(root)
    if f.name=='建模依据.html' or '实景对位' in rel.parts or '水景' in rel.parts:return
    out=dest/rel
    if out.exists() or rel.parts[0]=='工程' or f.suffix=='.mp4':return
    out.parent.mkdir(parents=True,exist_ok=True)
    if f.name.startswith('view-') and f.suffix=='.js':
        parts=f.read_bytes().split(b'"')
        im=Image.open(io.BytesIO(base64.b64decode(parts[3])))
        im.draft('RGB',(2048,1024))
        buf=io.BytesIO();im.resize((2560,1280),Image.Resampling.LANCZOS).save(buf,'JPEG',quality=81)
        parts[3]=base64.b64encode(buf.getvalue());out.write_bytes(b'"'.join(parts))
    elif f.suffix in ['.jpg','.webp']:
        w=2400 if f.name.startswith("cover-") else 1024 if '水景' in rel.parts else 1600 if f.suffix=='.jpg' else 1000
        im=Image.open(f)
        if im.width<=w:shutil.copyfile(f,out);return
        im.draft('RGB',(w,1));im.thumbnail((w,w),Image.Resampling.LANCZOS)
        im.save(out,quality=85)
    elif f.name in ('打开校园.html','建模依据.html'):
        s=f.read_text()
        for name,new in [('校园源码.zip','campus-source.zip'),('喷泉慢镜.zip','fountain.zip'),('丰李校区.blend','campus.blend')]:
            s=s.replace('工程/'+name,release+new)
        s=s.replace('href="丰李校园.mp4"', 'href="'+release+'campus-4k.mp4"').replace('5760 × 3840','1600 像素宽').replace('8K','2.5K')
        if f.name.startswith('打开'):
            s=s.replace('4K','720p').replace('打开原片','下载 4K 原片').replace('支持切换音轨的播放器可选第二轨','下载 4K 原片后，可在播放器里选第二轨')
            s=s.replace('建模依据与实景出处','建模依据与实景出处').replace('<div class="downloads">','<div class="downloads"><a href="https://github.com/YichengDraw/luoyang-no2-campus">GitHub 开源仓库 ↗</a>')
            (dest/'index.html').write_text(s)
        out.write_text(s)
    else:shutil.copyfile(f,out)
with ThreadPoolExecutor(max_workers=6) as pool:
    list(pool.map(scale,[f for f in root.rglob('*') if f.is_file() and not f.name.startswith('.')]))
(dest/'.nojekyll').touch()
if not (dest/'丰李校园.mp4').exists():
    subprocess.run(['ffmpeg','-loglevel','error','-nostdin','-i',str(root/'丰李校园.mp4'),'-map','0:v:0','-map','0:a:0','-vf','scale=1280:720:flags=lanczos','-c:v','libx264','-threads','8','-preset','fast','-crf','22','-maxrate','2550k','-bufsize','5100k','-c:a','aac','-b:a','128k','-movflags','+faststart',str(dest/'丰李校园.mp4')],check=True)

from identity import style
style(dest)
from loading import prepare
prepare(dest)
atlas=dest/'全景校园/全景校园.html'
atlas.write_text(atlas.read_text().replace("script-src 'unsafe-inline' file:;", "script-src 'unsafe-inline' 'self' file:;"))
from visit import edit
edit(dest)

from insignia import render
render(dest)
