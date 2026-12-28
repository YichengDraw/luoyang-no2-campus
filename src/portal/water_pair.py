"""Publish the overlapping shutters of both fountain takes and the measured pond grid."""
from pathlib import Path
import base64,json,os,shutil
from PIL import Image
def publish(folder):
    folder=Path(folder)
    cases=[('池畔','jetwide',516,(1920,1080)),('水幕','solute',324,(2560,1440))]
    pairs=[(Path('film')/shot/f'{base+j:06}.jpg',folder/f'{name}-{j:02}.jpg',size)
           for name,shot,base,size in cases for j in range(72)]
    if all(f.is_file() for f,_,_ in pairs):
        folder.mkdir(parents=True,exist_ok=True)
        for f,g,size in pairs:
            if g.exists() and g.samefile(f):continue
            with Image.open(f) as i:
                if i.size!=size:raise ValueError(f)
            tmp=g.with_suffix('.tmp')
            tmp.unlink(missing_ok=True)
            try:os.link(f,tmp)
            except OSError:shutil.copy2(f,tmp)
            os.replace(tmp,g)
    elif not all(g.is_file() for _,g,_ in pairs):
        return None
    # Decoding the two originals continuously costs over 130 MP/s at 24 fps.
    # Smaller preview frames are used only during playback, with full-res links.
    from concurrent.futures import ThreadPoolExecutor
    def small(row):
        _,image,size=row
        dest=image.with_name('速览-'+image.name)
        if dest.is_file() and dest.stat().st_mtime>=image.stat().st_mtime:return
        with Image.open(image) as a:
            a.draft('RGB',(896,504))
            a.thumbnail((896,504),Image.Resampling.LANCZOS)
            temp=dest.with_suffix('.tmp')
            a.save(temp,format='JPEG',quality=93,subsampling=0)
            os.replace(temp,dest)
    with ThreadPoolExecutor(max_workers=5) as jobs:
        list(jobs.map(small,pairs))
    fields=folder/'池面.js'
    src=Path('cfd/meshes/portrait/pond')
    times=range(192,264)
    planes=[src/f'{i:04d}.npz' for i in times]
    if all(p.is_file() for p in planes) and (not fields.exists() or max(p.stat().st_mtime for p in planes)>fields.stat().st_mtime):
        import numpy as np
        tmp=fields.with_suffix('.tmp')
        with tmp.open('w') as out:
            out.write('document.currentScript.acceptPond([\n')
            for p in planes:
                with np.load(p,allow_pickle=False) as a:
                    q=a['level']
                    if q.shape!=(525,720) or q.min() < -32768 or q.max() > 32767:raise ValueError(p)
                    # Flip so that the view from the gate reads from bottom to top.
                    plane=q[::-2,::2].astype('<i2').tobytes(order='C')
                    out.write('"'+base64.b64encode(plane).decode('ascii')+'",\n')
            out.write(']);\n')
        os.replace(tmp,fields)
    print('Water frames',len(pairs),'height maps',len(planes) if fields.is_file() else 0)
    return dict(maps=fields.is_file(),count=72,rate=96,start=192)
