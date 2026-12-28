"""World-space diffuse lighting probes for the interactive renderer.
Embree traces the architectural shell (no glazing) instead of the display meshes.
Raw data are linear at each probe centre, layout X fastest then Y and Z.
"""
from pathlib import Path
import numpy as np,os,sys,gzip,time,json,math
from embreex import rtcore_scene as EC
from embreex.mesh_construction import TriangleMesh
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree
from prep import rotation
from concurrent.futures import ThreadPoolExecutor
root=Path(os.getenv('PROD','dist'))
t0=time.time()
def log(*q):print('PROBE',round(time.time()-t0,2),*q,flush=True)
S=json.load(gzip.open(root/'scene.gz','rt'))
C=S['mats']
cube=np.array([[u,v,w] for u,v in [(-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)] for w in (-.5,.5)],'f')
faces=np.array([[0,2,6],[2,4,6],[1,3,7],[3,5,7]]+[[a%8,b%8,c%8] for i in [0,2,4,6] for a,b,c in [(i,i+1,i+3),(i,i+3,i+2)]])
triangles=[]
def add(p,A=np.eye(3),b=np.zeros(3)):
    k,m,x,y,z,w,d,h,rz,ry,rx,l,sd,bv=p[:14]
    if m=='collision' or l>1 or abs(x-20)>235 or y<-62 or y>423 or z>29.0:return
    T=A@np.array(rotation(rz,ry,rx)).reshape(3,3)
    o=A@np.array([x,y,z])+b
    if k=='i':
        if m.startswith('inscription-'):return
        for si in S['protos'][m]:add(si,T*w,o)
        return
    if C[m][6]<.91 or C[m][5]>.2 or C[m][3]=='glass' or m=='labels':return
    if k=='c':w,d=w*1.62,w*1.62
    if k in ('b','c'):
        if max(w*d,w*h,d*h)<1.41 or min(w,d,h)<.061 and max(w*d,w*h,d*h)<5.1:return
        vs=(cube*[w,d,h])@T.T+o
        triangles.append(vs[faces].astype('f'))
    if k=='m' and len(p[14])<60:
        v=np.asarray(p[14])*[w,d,h];ext=np.ptp(v,axis=0)
        if np.sort(ext)[1:].prod()<2:return
        f=np.asarray([(i[0],i[j],i[j+1]) for i in p[15] for j in range(1,len(i)-1)])
        if len(f):triangles.append((v@T.T+o)[f].astype('f'))
for k,ps in S['parts'].items():
    if '地貌' in k or '标线' in k or '周边' in k or '桌椅' in k:continue
    for p in ps:add(p)
sc=EC.EmbreeScene()
all_tri=np.concatenate(triangles)
g=TriangleMesh(sc,all_tri)
log(len(all_tri),'triangles')
dims=np.array([288,464,52]);step=np.array([.80,.80,.50],np.float32);origin=np.array([-132.,-10.,-.5],np.float32)
total=tuple(dims[::-1]);n=np.prod(dims)
# Low-discrepancy samples on the upper hemisphere. Nearby occlusion also
# considers the lower hemisphere independently of light type.
dirs=[]
for i in range(38):
    z=(i+.5)/38.;r=math.sqrt(1-z*z)
    dirs.append((r*math.cos(2.39996*i),r*math.sin(2.39996*i),z))
directions=np.float32(dirs)
def trace(p,d,cap=48):
    if d.ndim==1:d=np.broadcast_to(d,p.shape).copy()
    return sc.run(p,d,query='DISTANCE')
# Overhead visibility for the rain layer. 20 cm pixels, softly filtered
# to model sheltered verges and run-off under the covered bridges.
def rain_visibility():
    from PIL import Image
    W,H=1600,2160
    mask=np.empty((H,W),np.float32)
    for y0 in range(0,H,80):
        x,y=np.meshgrid(np.arange(W),np.arange(y0,y0+80))
        pos=np.stack([x*.2-151.9,y*.2-31.9,np.full(x.shape,.68)],-1).astype('f').reshape(-1,3)
        sky=np.zeros(len(pos),'f')
        for dr in [(0,0,1),(.068,.033,1),(-.036,.008,1)]:
            sky+=np.float32(trace(pos,np.float32(dr))>100.)
        mask[y0:y0+80]=sky.reshape(80,W)/3.
    mask=.55*gaussian_filter(mask,2.2)+.45*gaussian_filter(mask,8.2)
    Image.fromarray(np.uint8(mask[::-1]*255+.5)).save(root/'rain.png')
    log('rain exposure',round(float(mask.mean()),3))
rain_visibility()
if os.getenv('MASK_ONLY'):sys.exit(0)
def calculate(start,stop):
    vs=np.arange(start,stop)
    ijk=np.stack((vs%dims[0],(vs//dims[0])%dims[1],vs//(dims[0]*dims[1])),axis=1)
    p=origin+(ijk.astype('f')+.5)*step
    sky=np.zeros(len(p),'f');near=np.zeros_like(sky)
    for direction in directions:
        dist=trace(p,direction)
        # open sky carrying a broad spectrum; nonzero base for indirect bounces
        sky+=np.clip(dist*(1/28),0,1)**.55*(.52+.96*direction[2])
        near+=np.clip(1-dist/3.2,0,1)**2
    sky/=len(dirs);near/=len(dirs)
    occ=np.zeros_like(near)
    for d in directions[1::5]:occ+=np.clip(1-trace(p,-d)/2.6,0,1)**2
    occ/=len(directions[1::5])
    return np.stack((sky,(near+occ)*.5),axis=1)
sky=np.empty((n,2),'f')
def work(a):
    b=min(a+131072,n)
    sky[a:b]=calculate(a,b)
    if a%(131072*12)==0:log(a//1000,'k/',n//1000)
# Build the BVH before worker dispatch.
trace(np.asarray([[0.,0.,1.]],'f'),directions[0])
with ThreadPoolExecutor(int(os.environ.get('RAYTHREADS','6'))) as ex:list(ex.map(work,range(0,n,131072)))
sky=sky.reshape((*total,2))
record=np.zeros((*total,4),'f')
record[...,0]=gaussian_filter(sky[...,0],(.39,.55,.55))
record[...,1]=gaussian_filter(sky[...,1],(.33,.36,.36))
log('sky complete')
if os.getenv('FIXTURES','1')!='0':
    import practicals
    practicals.apply(S)
for li,light in enumerate(S['lights']):
    x,y,z,pwr,hue,sw,sh,cond,rz,group=light
    # The directional field beams use face-based propagation in transfer.py.
    parts=cond.split(':');cond=parts[0]
    if cond in ('field','window'):continue
    if len(parts)>1 and float(parts[1])<0:continue
    c=np.array([x,y,z],'f')
    i=(c-origin)/step
    ext=np.minimum(np.array([40.,40.,27.]),np.array([max(sw,sh)*.7+5,max(sw,sh)*.7+5,max(4.1,min(z+1.,13.5))])/step)
    a=np.maximum(0,np.floor(i-ext).astype(int));b=np.minimum(dims,np.ceil(i+ext*[1,1,1. if cond=='uplight' else .16]).astype(int))
    if np.any(b<=a):continue
    ijk=np.indices(b-a,dtype='f').reshape(3,-1).T+a
    p=np.ascontiguousarray(origin+(ijk.astype('f')+.5)*step,'f')
    d=c-p
    local=np.column_stack([d[:,0]*math.cos(rz)+d[:,1]*math.sin(rz),-d[:,0]*math.sin(rz)+d[:,1]*math.cos(rz),d[:,2]])
    rad=np.linalg.norm(np.column_stack([np.maximum(0,abs(local[:,0])-sw*.37),np.maximum(0,abs(local[:,1])-sh*.37),np.maximum(.52,d[:,2])]),axis=1)
    d0=np.linalg.norm(d,axis=1)
    incoming=d/np.maximum(d0[:,None],.01)
    dist=trace(p,np.ascontiguousarray(incoming,'f'))
    # Screen the luminaires against solid floors and the closed shell.
    vis=np.where(dist>d0-.38,1.,np.where(dist>d0*.67,.24,.012))
    amount=(pwr/(rad*rad+sw*sh*.24+3.71))*.100*np.clip((d[:,2]+1.05)*.5,0,1)*vis
    if cond=='uplight':
        amount=pwr/(d0*d0+2.04)*.384*np.clip(-incoming[:,2]+.58,0,1)*np.clip(.76-incoming[:,1],0,1)*vis
    channel=2 if cond=='always' else 3
    record[a[2]:b[2],a[1]:b[1],a[0]:b[0],channel]+=amount.reshape(tuple(b-a)).transpose(2,1,0)
for i in [2,3]:
    f=record[...,i]
    record[...,i]=np.clip(gaussian_filter(f,(.69,.8,.8)),0,3.)**.5*.575
q=(np.clip(record,0,1)*63).round().astype(np.uint8)*4
out=gzip.compress(q.tobytes(),compresslevel=5,mtime=0)
(root/'probes.bin.gz').write_bytes(out)
(root/'probes.json').write_text(json.dumps({'size':dims.tolist(),'origin':origin.tolist(),'scale':step.tolist()}))
log('complete MB',len(out)*1e-6,'mean',q.mean((0,1,2)))
