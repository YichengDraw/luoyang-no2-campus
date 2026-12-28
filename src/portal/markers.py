"""Pinhole reprojection, in the pixels of the original source crop."""
import math,json,statistics
from pathlib import Path
def draw_points(views):
    anchors=json.loads((Path(__file__).parent/'markers.json').read_text())
    out={}
    for cam in views:
        if cam['id'] not in anchors:continue
        a=anchors[cam['id']].copy();w,h=a['w'],a['h']
        cam=dict(cam,**a.get('camera',{}))
        norm=lambda p:[x/math.sqrt(sum(u*u for u in p)) for x in p]
        dot=lambda u,v:sum(a*b for a,b in zip(u,v))
        d=norm([x-y for x,y in zip(cam['target'],cam['eye'])])
        r=norm([d[1],-d[0],0])
        up=[r[1]*d[2],-r[0]*d[2],r[0]*d[1]-r[1]*d[0]]
        f=(w/2)/math.tan(math.radians(cam['fov']/2))
        marks=[];dist=[]
        for point,(u,v) in a.pop('pairs'):
            p=[x-y for x,y in zip(point,cam['eye'])]
            x=w/2+f*dot(p,r)/dot(p,d);y=h/2-f*dot(p,up)/dot(p,d)
            dist.append(math.hypot(x-u,y-v))
            marks.append([u,v,round(x,2),round(y,2)])
        a.update(marks=marks,med=round(statistics.median(dist),1),worst=round(max(dist),1),rms=round(math.sqrt(sum(x*x for x in dist)/(2*len(dist))),2))
        out[cam['id']]=a
    return out
if __name__=='__main__':
    import sys
    for k,a in draw_points(json.loads(Path(sys.argv[1]).read_text())).items():print(k,len(a['marks']),a['med'],a['worst'],a['rms'])
