"""Create the wind solver's volumetric building and canopy mask in campus metres.
Cells marked 255 are solids. Lower nonzero values are the porous canopy drag.
"""
import numpy as np
from scipy import ndimage as ndi
import json,math,os,cv2,sys,gzip,struct
from pathlib import Path
from math import sin,cos,ceil,floor,hypot,atan2
p=Path(os.environ.get('OUT_WIND','cfd/wind'));p.mkdir(exist_ok=True,parents=True)
dp=float(os.environ.get('CELL',1.20))
x0,y0=-210.,-90.
X,Y,Z=ceil(532/dp/32)*32,ceil(544/dp/8)*8,ceil(98/dp/4)*4
with gzip.open(Path(os.environ.get('PROD','dist'))/'scene.gz') as f:s=json.load(f)
mask=np.zeros((Z,Y,X),dtype=np.uint8)
def item(a,cx=0,cy=0,cz=0,angle=0,r=1.):
    k,m,x,y,z,w,d,h,rz,ry,rx,l,solid=a[:13]
    if k not in ('b','c','i') or l>1 or (m=='collision' and (w>280 or d>280 or h<1.8)):return
    bx=cx+r*(cos(angle)*x-sin(angle)*y)
    by=cy+r*(cos(angle)*y+sin(angle)*x)
    bz=cz+z*r;rot=angle+rz
    if k=='i':
        if not m.startswith(('ctx_','compound','village','street','apt','housing','vlg','panel_','school_','window_')):return
        for v in s['protos'][m]:item(v,bx,by,bz,rot,r*w)
        return
    if k=='b' and s['mats'][m][3]=='glass' and max(w,d)>.46 and h>.34:
        if w>=d:d=max(d,dp*.96)
        else:w=max(w,dp*.96)
    if k=='c':w=d=max(w,d)*2
    if abs(ry)+abs(rx)>.001:
        w,h=(abs(w*cos(ry))+abs(h*sin(ry)),abs(h*cos(ry))+abs(w*sin(ry)))
        d,h=(abs(d*cos(rx))+abs(h*sin(rx)),abs(h*cos(rx))+abs(d*sin(rx)))
    w,d,h=r*w,r*d,r*h
    if bz+h*.5<.64 or bx+max(w,d)*.75<x0 or by+max(w,d)*.75<y0:return
    if m in ('collision','fence','rail') and h<1.74: return
    if h<.065 and (min(w,d)<.65 or w*d<2.2):return
    if min(w,d)<.047 and (h<.54 or max(w,d)<.56):return
    if max(w,d)<.41 and (min(w,d)<.21 or h<2.4):return
    if h<.50 and min(w,d)<.42 and not solid:return
    if h<1.5 and w*d<.57:return
    z1=max(0,round((bz-h*.5)/dp));z2=min(Z,round((bz+h*.5)/dp))
    if z1==z2 and h>.109 and w*d>1.85:z1,z2=floor(bz/dp),floor(bz/dp)+1
    if z1>=z2:return
    r0=.5*max(d,dp*.97);r1=.5*max(w,dp*.97)
    c,t=cos(rot),sin(rot)
    if abs(c*t)<.001:
        if abs(t)>.5:r0,r1=r1,r0
        xmin,xmax=round((bx-r1-x0)/dp),round((bx+r1-x0)/dp)
        ymin,ymax=round((by-r0-y0)/dp),round((by+r0-y0)/dp)
        if xmax<=0 or ymax<=0:return
        mask[z1:z2,max(0,ymin):max(ymin+1,ymax),max(0,xmin):max(xmin+1,xmax)]=255
    else:
        q=np.array([[(bx-x0+c*i-t*j)/dp-.5,(by-y0+t*i+c*j)/dp-.5] for i,j in ((-r1,-r0),(r1,-r0),(r1,r0),(-r1,r0))])
        q=np.round(q).astype('i')
        if q[:,0].max()<0 or q[:,0].min()>=X or q[:,1].max()<0 or q[:,1].min()>=Y:return
        for z in range(z1,z2):cv2.fillConvexPoly(mask[z],q,255)
for k,v in s['parts'].items():
    for a in v:item(a)
# Doors use their initial angle. Major outdoor corridors remain open.
for a in s['actions']:
    if a['kind']!='door' or 'w' not in a:continue
    x,y,z=a['p'];angle=a.get('rz',0);w=a['w'];h=a.get('h',2.2)
    dx=w*.5*a.get('sign',1)
    angle+=a.get('swing',1)*a.get('opened',0)*a.get('sign',1)*math.pi*.5
    item(['b','panel',x+cos(angle)*dx,y+sin(angle)*dx,z+h*.5,w,dp,.99*h,angle,0,0,1,True])
# Exclude pockets inside closed volumes. The sky and exterior are linked.
mask[:,:,:6]=0;mask[:,:,-6:]=0;mask[:,:6]=0;mask[:,-6:]=0
q=np.zeros_like(mask,dtype=bool);q[-1]=True
mask[~ndi.binary_propagation(q,mask=mask==0)]=255
for a in s['flora']:
    kind,x,y,z,h,az,lean,spread=a[:8]
    if h<2.4:continue
    x=(x-x0)/dp;y=(y-y0)/dp;z=(z+h*.65)/dp
    r=max(.72,h*.235*spread/dp);u=max(1.1,h*.35/dp)
    i,j,k=max(0,int(x-r)),max(0,int(y-r)),max(0,int(z-u))
    if i>=X or j>=Y or k>=Z or x+r<0 or y+r<0:continue
    region=mask[k:ceil(z+u),j:ceil(y+r),i:ceil(x+r)]
    a,b,c=np.ogrid[:region.shape[0],:region.shape[1],:region.shape[2]]
    pos=((a+k+.5-z)/u)**2+((b+j+.5-y)**2+(c+i+.5-x)**2)/r**2
    np.maximum(region,(np.clip(1-pos,0.,1.)**.35*103).astype(np.uint8),out=region)
with (p/'obstacles.bin').open('wb') as f:
    f.write(struct.pack('<iii3f',X,Y,Z,dp,x0,y0))
    mask.tofile(f)
print('Mask',X,Y,Z,round(dp,2),'metres', 'volume',float((mask==255).sum())*dp**3,'canopy cells',int(np.sum((mask!=0)&(mask!=255))))
for k in [0,1,5,10,20,60]:
    if k<Z:cv2.imwrite(str(p/f'obstacles-{k}.png'),mask[k,::-1].copy())
