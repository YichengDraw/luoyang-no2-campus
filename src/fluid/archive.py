"""Pack precisely the water state window used in the two fountain shots.

Call from the root containing cfd, src and the delivery directory.
"""
import os
import json
from pathlib import Path as P
from zipfile import ZipFile, ZIP_STORED, ZIP_DEFLATED
from collections import Counter

def collect():
    phases=[8,20,28,12,32,24,0,4,16]
    levels=['high' if j==4 else 'medium' if j%2 else 'low' for j in range(9)]
    needed=set()
    for i in range(180,264):
        needed.add(P(f'cfd/meshes/portrait/pond/{i:04d}.npz'))
        for k,(phase,part) in enumerate(zip(phases,levels)):
            t=i+phase
            needed.add(P(f'cfd/meshes/portrait/{part}/{t:04d}.bin'))
            needed.add(P(f'cfd/drop/portrait/{k}/sky/{t:04d}.drop'))
    totals=Counter(p.suffix for p in needed)
    assert dict(totals)=={'.npz':84,'.bin':300,'.drop':756}
    missing=[p for p in needed if not p.is_file() or p.stat().st_size<16]
    assert not missing,missing[:3]
    return sorted(needed),dict(first=180,frames=84,frequency=96,screen=24,
              levels=levels,offset=phases,cache=dict(totals))

def main():
    files,meta=collect()
    output=P(os.getenv('STORE','grading/jetArchive'))
    output.mkdir(exist_ok=True,parents=True)
    name=output/'喷泉慢镜.zip'
    folder='喷泉慢镜/'
    tmp=output/'new.zip'
    with ZipFile(tmp,'w',compression=ZIP_DEFLATED,compresslevel=2,allowZip64=True) as z:
        for f in files:
            z.write(f,folder+f.as_posix(),compress_type=ZIP_STORED if f.suffix=='.npz' else ZIP_DEFLATED)
        for f,k in [('src/bake/free_surface.py','free_surface.py'),('src/bake/fountain_replay.py','喷泉慢镜.py'),
                    ('src/fluid/slow_shot.md','使用说明.md')]:
            z.write(f,folder+k)
        z.writestr(folder+'cache.json',json.dumps(meta,indent=2))
    tmp.replace(name)
    print('PACK',len(files),name,name.stat().st_size,flush=True)
if __name__=='__main__':main()
