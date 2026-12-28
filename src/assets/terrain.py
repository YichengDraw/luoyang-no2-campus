"""Distance-compressed skyline in campus coordinates. Terrain Tiles, Mapzen/AWS.
Derived from public Mapzen terrain tiles, which include SRTM elevation data.
See https://github.com/tilezen/joerd/blob/master/docs/attribution.md.
"""
from pathlib import Path
import math,json,io,sys,os,concurrent.futures,urllib.request
import numpy as np
from PIL import Image
lat=34.55921;lon=112.36548
root=Path('assets/terrain');root.mkdir(parents=True,exist_ok=True)
Z=int(os.environ.get("TERRAIN_Z","10"));N=1<<Z
a=N*(lon+180)/360;b=N*(1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2
L=math.tau*6378137*math.cos(math.radians(lat))/N
x0=math.floor(a-29000/L);x1=math.floor(a+29000/L);y0=math.floor(b-29000/L);y1=math.floor(b+29000/L)
print('tiles',x0,x1,y0,y1,'size',round(L,2))
def one(q):
    i,j=q;dest=root/f't_{Z}_{i}_{j}.png'
    if not dest.exists():
        url=f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{Z}/{i}/{j}.png'
        opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
        try:
            for attempt in range(3):
                try:
                    buf=opener.open(url,timeout=12).read()
                    break
                except Exception:
                    if attempt==2:raise
        except Exception as e: 
            print(url,str(e),flush=True)
            if not os.getenv('TILE_PROXY'):raise
            buf=urllib.request.urlopen(url,timeout=16).read()
        Image.open(io.BytesIO(buf)).verify()
        dest.write_bytes(buf)
    p=np.array(Image.open(dest),np.float32)
    H[256*(j-y0):256*(j+1-y0),256*(i-x0):256*(i+1-x0)]=p[:,:,0]*256+p[:,:,1]+p[:,:,2]/256-32768
H=np.empty((256*(y1-y0+1),256*(x1-x0+1)),np.float32)
with concurrent.futures.ThreadPoolExecutor(6) as pool:
    list(pool.map(one,[(x,y) for y in range(y0,y1+1) for x in range(x0,x1+1)]))
def sample(px,py):
    az=math.radians(-151.7)
    u=(a-x0+(px*math.cos(az)-py*math.sin(az))/L)*256-.5
    v=(b-y0-(px*math.sin(az)+py*math.cos(az))/L)*256-.5
    x=np.floor(u).astype(int);y=np.floor(v).astype(int);du=u-x;dv=v-y
    return H[y,x]*(1-du)*(1-dv)+H[y,x+1]*du*(1-dv)+H[y+1,x+1]*du*dv+H[y+1,x]*(1-du)*dv
elev=sample(0.,0.)
if __name__=='__main__':
    out=dict(source='Mapzen Terrain Tiles, z10 Terrarium, See sources.md',elev=round(float(elev),2),rings=[])
    for s,t,show in [(850,3000,1260),(2750,7200,1910),(7100,15300,2520),(15100,28200,3150)]:
        # Each ring preserves the largest apparent angular elevation above the horizon.
        ang=np.arange(1024)*math.tau/1024
        r=np.arange(s,t,65.)[:,None]
        z=sample(r*np.cos(ang),r*np.sin(ang))-elev-r*r/12742000
        high=(z/r).max(axis=0)
        print(s,t,round(float(elev),1),'high degrees',np.rad2deg([high.min(),high.mean(),high.max(),high[256]]).round(2))
        out['rings'].append([show,np.rint((high*show)*100).astype(int).tolist()])
    Path('src/model/terrain.json').write_text(json.dumps(out,separators=(',',':')))
