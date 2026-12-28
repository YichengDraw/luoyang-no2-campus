"""Bake directional skylight and a first diffuse solar bounce for the WebGL scene.
Run with PROD=<output directory> python src/bake/daylight.py after prep.py.
The web packer accepts scenes both with and without this optional file.
"""
import os, json, gzip, math, time, concurrent.futures
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter
from embreex import rtcore_scene
from embreex.mesh_construction import TriangleMesh

root=Path(os.getenv('PROD','dist'))
start=time.monotonic()
def report(*items): print('Daylight',round(time.monotonic()-start,2),*items,flush=True)
S=json.load(gzip.open(root/'scene.gz','rt'))
mats=S['mats']
f32=np.float32
points=f32([[u,v,w] for u,v in [(-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)] for w in (-.5,.5)])
faces=np.array([[0,2,6],[2,4,6],[1,3,7],[3,5,7]]+[[a%8,b%8,c%8] for i in [0,2,4,6] for a,b,c in [(i,i+1,i+3),(i,i+3,i+2)]])
tris=[];albedos=[]
def albedo(kind):
    col,rough,m,typ,*_=mats[kind]
    try:
        gray=sum((int(col[1+i*2:3+i*2],16)/255)**2.2*v for i,v in enumerate((.213,.715,.072)))
    except ValueError:gray=.43
    return max(.024,min(.88,gray*(1-.57*m)))
luma={k:albedo(k) for k in mats}
def place(rec,A=np.eye(3),pos=np.zeros(3)):
    typ,key,x,y,z,w,d,h,rz,ry,rx,detail=rec[:12]
    if detail>1 or key=='collision': return
    if typ!='i':
        mat=mats[key]
        if mat[6]<.84 or mat[5]>.24 or mat[3] in ('glass','labels','leaf') or key=='labels':return
        if typ in ('b','c'):
            if typ=='c':w=d=1.69*max(w,d)
            if max(w*h,w*d,h*d)<.79 or (min(w,d,h)<.026 and max(w*d,w*h,d*h)<2.55):return
        elif typ!='m' or len(rec[14])>135:return
    o=A@np.array([x,y,z])+pos
    if abs(o[0])>199 or o[1]<-58 or o[1]>431 or o[2]>45:return
    a,b,c,s,e,f=math.cos(rz),math.sin(rz),math.cos(ry),math.sin(ry),math.cos(rx),math.sin(rx)
    R=A@np.array([[a*c,a*s*f-b*e,a*s*e+b*f],[b*c,b*s*f+a*e,b*s*e-a*f],[-s,c*f,c*e]])
    if typ=='i':
        if key.startswith('inscription-'):return
        for p in S['protos'][key]:place(p,R*w,o)
        return
    if typ=='m':
        v=f32(rec[14])*f32((w,d,h))
        if np.prod(np.sort(np.ptp(v,axis=0))[1:])<1.1:return
        idx=[(row[0],row[i],row[i+1]) for row in rec[15] for i in range(1,len(row)-1)]
        if not idx:return
        tr=(v@R.T+o)[idx]
    else:
        tr=((points*[w,d,h])@R.T+o)[faces]
    tris.append(f32(tr));albedos.extend([luma[key]]*len(tr))
for name,rows in S['parts'].items():
    if any(i in name for i in ('地貌','标线','周边','桌椅')):continue
    for row in rows:place(row)
# Probe rays leaving the campus downwards see unlit surroundings rather than sky.
tris.append(f32([[[-530,-530,-.19],[650,-530,-.19],[650,650,-.19]],[[-530,-530,-.19],[650,650,-.19],[-530,650,-.19]]]))
albedos.extend([.18]*2)
sc=rtcore_scene.EmbreeScene()
mesh=TriangleMesh(sc,np.concatenate(tris));rho=f32(albedos)
sc.run(f32([[1,1,1]]),f32([[0,0,1]]))
# Fractional probe coordinates are shared with probes.py. Two RGBA fields,
# stacked on Z, keep the sampler count low on integrated GPUs.
extent=f32([230.4,371.2,26.]);origin=f32([-132.,-10.,-.5])
dims=np.array([192,288,36]);stride=extent/dims;shape=tuple(dims[::-1])
count=int(os.getenv('SKY_RAYS','64'))
def sun(az,el):
    a,b=np.deg2rad([az,el]);return f32([math.cos(a)*math.cos(b),math.sin(a)*math.cos(b),math.sin(b)])
sunlight=[sun(-31,44),sun(-17,15)]
def sceneTrace(p,d):return sc.run(p,d,output=1)
def dot(a,b):return np.einsum('ij,ij->i',a,b)
def skyChunk(index):
    x=index%dims[0];y=index//dims[0]%dims[1];z=index//(dims[0]*dims[1])
    p=f32(origin+(np.stack([x,y,z],-1)+.5)*stride)
    phase=f32((x*.754877666+y*.569840296+z*.27698144)%1*(2*math.pi))
    accum=np.zeros((len(p),8),'f')
    for i in range(count):
        vz=(i+.5)*2/count-1;rad=math.sqrt(1-vz*vz);phi=i*2.39996323+phase
        direction=np.stack((rad*np.cos(phi),rad*np.sin(phi),np.full_like(phase,vz)),axis=-1)
        hit=sceneTrace(p,direction);ids=hit['primID'];dist=hit['tfar']
        if vz>0:
            # Direct daylight arriving from the unoccluded solid angle.
            level=f32((ids<0)*(.73+.54*vz))
            accum[:,0]+=level
            accum[:,1:4]+=level[:,None]*direction
        idx=np.flatnonzero((ids>=0)&(dist>.035)&(dist<37))
        if not len(idx):continue
        n=hit['Ng'][idx];d=direction[idx]
        n*=np.where(dot(n,d)<0.,1.,-1.)[:,None]/np.sqrt(np.maximum(dot(n,n)[:,None],1.e-20))
        q=p[idx]+d*dist[idx,None]+n*.017
        refl=rho[ids[idx]]
        for j,src in enumerate(sunlight):
            nl=n@src
            k=np.flatnonzero(nl>0.)
            if not len(k):continue
            light=sc.run(q[k],np.broadcast_to(src,(len(k),3)).copy(),query='DISTANCE')
            gain=nl[k]*refl[k]*(light>110.)
            accum[idx[k],4+j]+=gain
            accum[idx[k],6:]+=d[k,:2]*gain[:,None]
    return accum*(2/count)
size=int(dims.prod());batch=32768
chunks=[np.arange(i,min(size,i+batch)) for i in range(0,size,batch)]
report('triangles',len(rho),'samples',size,'rays per sample',count)
with concurrent.futures.ThreadPoolExecutor(int(os.getenv('BOUNCE_WORKERS','5'))) as pool:
    field=[]
    for j,result in enumerate(pool.map(skyChunk,chunks)):
        field.append(result)
        if j in (3,17,34,53):report(j+1,'of',len(chunks),'chunks')
field=np.concatenate(field).reshape(*shape,8)
for i in range(8):
    field[...,i]=gaussian_filter(field[...,i],(.46,.54,.54))
# Precision is concentrated in low irradiance regions. Encode signed moments
# about mid-grey and reduce visually insignificant entropy before compression.
field[...,0]=np.sqrt(np.clip(field[...,0],0,1))
field[...,1:4]=field[...,1:4]*.846+.5
field[...,4:6]=np.sqrt(np.clip(field[...,4:6]*1.42,0,1))
field[...,6:8]=field[...,6:8]*1.58+.5
output=np.concatenate([field[...,:4],field[...,4:]],axis=0)
raw=np.rint(np.clip(output,0,1)*62).astype('u1')*4
payload=gzip.compress(raw.tobytes(),compresslevel=5,mtime=0)
dest=root/'daylight.gz'
dest.with_suffix('.temp').write_bytes(payload)
dest.with_suffix('.temp').replace(dest)
report('complete',len(payload),'bytes')
