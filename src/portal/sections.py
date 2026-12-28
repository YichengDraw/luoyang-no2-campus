"""Encode the original two-phase interface facets for an inspectable axial cut."""
from pathlib import Path
import os, base64, json

def publish(dest):
    folder=Path(os.environ.get('DROP_ROOT','cfd'))
    index=folder/'crowns.json'
    if not index.is_file():return dest.exists()
    rows=json.loads(index.read_text())
    if dest.is_file() and dest.stat().st_mtime>max(index.stat().st_mtime,Path(__file__).stat().st_mtime):return True
    import numpy as np
    combined=[]
    for row in rows:
        src=folder/'impacts'/row['source']
        payloads=[]
        for fr in range(row['last']+1):
            file=src/f'{fr:05}.dat'
            if not file.exists():return dest.exists()
            # Each pair is a short segment on the air/water boundary, in (z,r).
            pts=np.fromstring(file.read_text(),sep=' ').reshape(-1,2,2)*1e6
            pts=pts[pts[:,:,1].min(1)<row['radius_mm']*1010]
            if not np.isfinite(pts).all():raise ValueError(file)
            pts=np.clip(np.rint(pts),-32767,32767).astype('<i2')
            payloads.append(base64.b64encode(pts.tobytes()).decode('ascii'))
        combined.append(dict(**row,facets=payloads))
    combined.sort(key=lambda a:(a['diameter_mm'],a['speed']))
    dest.parent.mkdir(exist_ok=True,parents=True)
    tmp=dest.with_suffix('.tmp')
    tmp.write_text('document.currentScript.impactData('+json.dumps(combined,separators=(',',':'))+');')
    os.replace(tmp,dest)
    print('Impact interface',len(combined),sum(len(i['facets']) for i in combined),dest.stat().st_size)
    return True
