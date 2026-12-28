"""Assemble only finished stills and panoramas. Preserve the Cycles version of a view when both renders exist."""
from pathlib import Path
import json,os,sys,subprocess,collections
from PIL import Image
E=os.environ
root=Path(E.get('DEST','delivery'))
prod=Path(E.get('PROD','run86'))
sphere=Path(E.get('SPHERES','renders/atlas'))
realtime=Path(E['DOMES']) if E.get('DOMES') else None
pictures=Path(E.get('STILLS','renders/photos'))
live=Path(E['PLATES']) if E.get('PLATES') else None
ready=Path(E.get('PUBLICATION','grading/catalog'))
ready.mkdir(parents=True,exist_ok=True)
cameras=json.loads((prod/'views.json').read_text())
results={}
def merge(code,offline,web,expected):
    where=ready/code;where.mkdir(exist_ok=True)
    authors={};rows=collections.Counter();available=set()
    for i,v in enumerate(cameras):
        for period in ['day','gold','blue','rain']:
            base=v['id']+'-'+period+'.jpg'
            for folder,engine in [(offline,'Cycles'),(web,'WebGL')]:
                if folder is None:continue
                p=folder/base
                if not p.is_file():continue
                out=where/base
                if not out.exists() or not out.samefile(p):
                    with p.open('rb') as f:
                        if f.seek(-2,2)<2500 or f.read()!=b'\xff\xd9':continue
                    with Image.open(p) as im:
                        if im.size!=expected:raise ValueError((str(p),im.size))
                    tmp=out.with_suffix('.tmp')
                    tmp.unlink(missing_ok=True);tmp.symlink_to(p.resolve());tmp.replace(out)
                authors[base]=engine;available.add(v['id']);rows[engine]+=1;rows[period]+=1
                break
    results[code]=authors
    print(code,len(available),'locations',len(authors),'images',dict(rows),flush=True)
    return where
sph=merge('spheres',sphere,realtime,(8192,4096))
art=merge('stills',pictures,live,(5760,3840))
(ready/'types.json').write_text(json.dumps(results,sort_keys=True))
env=dict(E,PROD=str(prod),STILLS=str(art),PANO_DIR=str(sph),TYPES=str(ready/'types.json'),DEST=str(root),VIEWS=str(prod/'views.json'),HTML=str(root/'全景校园/全景校园.html'),SPLIT='1')
if 'atlas' in sys.argv or 'all' in sys.argv:subprocess.run(['node','src/atlas/pack.cjs'],env=env,check=True)
if 'portal' in sys.argv or 'all' in sys.argv:subprocess.run([sys.executable,'src/portal/build.py'],env=env,check=True)
