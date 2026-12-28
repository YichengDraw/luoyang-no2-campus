"""Visibility and diffuse irradiance on stationary surfaces for WebGL.
The four channels store separate responses to skylight, solar bounce, indoor
lighting and lamps switched on in the evening. Direct sunlight stays dynamic.
No JPEG quantization. The map is stored alongside the raw metre-scale model.
"""
import os, sys, math, gzip, json, time, struct
from pathlib import Path
import numpy as np
from collections import Counter
from prep import rotation
from scipy.ndimage import gaussian_filter
base=Path.cwd();sys.path.insert(0,str(base/'tools'))
E=os.environ
root=Path(E.get('PROD','dist'))
start=time.time()
log=lambda *a:print('Transport',round(time.time()-start,1),*a,flush=True)
F=np.float32
PI=math.pi
S=json.load(gzip.open(root/'scene.gz','rt'))
if E.get('FIXTURES','1')!='0':
    import practicals
    practicals.apply(S)
mats=S['mats']
cam=np.asarray([v['eye'] for v in json.loads((root/'views.json').read_text())],F)
colors={}
for key,(hx,r,m,kind,*_) in mats.items():
    rgb=np.array([int(hx[i:i+2],16)/255. for i in (1,3,5)])
    colors[key]=np.clip(np.where(rgb<.04045,rgb/12.92,((rgb+.055)/1.055)**2.4)*(1-.7*m),.024,.85)
# A single ordering is shared with geometry.js. Negative face, then positive,
# for x,y,z. UV axes are y/z for x, x/z for y and x/y for z.
axes=[(1,2),(0,2),(0,1)]
corners=[]
for ax,(u,v) in enumerate(axes):
    for k in [-1,1]:
        seq=[]
        for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]:
            co=[0,0,0];co[ax]=k*.5;co[u]=a*.5;co[v]=b*.5
            seq.append(co)
        corners.append(seq)
corners=F(corners)
triangles=[];props=[];boxes=[];faces=[];ordinal=-1;chunks={};ident=0
watched=set(E.get('BAKE_GROUP','').split(','))
density=float(E.get('PITCH','1'))
def put(p,A=F(np.eye(3)),o=F([0,0,0]),detail=0,skip=False):
    global ordinal,ident
    type,key,x,y,z,w,d,h,rz,ry,rx,l=p[:12]
    level=max(l,detail)
    if type=='i':
        B=A@np.asarray(rotation(rz,ry,rx),'f').reshape(3,3)
        origin=A@F((x,y,z))+o
        for q in S['protos'][key]:put(q,B*w,origin,level,skip or key.startswith('inscription-'))
        return
    ordinal+=1
    if skip or key=='collision' or level>2:return
    rgb,r,m,k,scale,em,alpha=mats[key]
    if em>.08 or alpha<.94 or k in ('glass','leaf','labels','branch') or key=='labels':return
    area=max(w*d,w*h,d*h) if type!='m' else 1
    if type=='b' and area<.018:return
    if type=='c' and max(w,d)*h<.045:return
    if type not in ('b','c','m'):return
    b=A@F((x,y,z))+o
    if b[2]>44. or abs(b[0])>249 or b[1]<-70 or b[1]>445 or b[2]<-2:return
    T=A@np.asarray(rotation(rz,ry,rx),'f').reshape(3,3)
    if type=='m':
        if len(p[14])<3 or len(p[14])>1200:return
        v=(F(p[14])*F((w,d,h)))@T.T+b
        if np.sort(np.ptp(v,axis=0))[1:].prod()<.085:return
        idx=[(f[0],f[i],f[i+1]) for f in p[15] for i in range(1,len(f)-1)]
        if not idx:return
        tri=v[idx]
        triangles.append(tri);props.extend([(key,-1)]*len(tri));return
    if type=='c': w=d=1.69*max(w,d)
    edges=(T*F((w,d,h))).T
    dims=np.sqrt((edges**2).sum(axis=1));bound=dims.max()
    if dims.min()<=.00001:return
    pts=corners@edges+b
    triangles.append(pts[:,[0,1,2,2,3,0],:].reshape(-1,3,3))
    if type!='b' or not allow or level>1 or area<.078:
        props.extend([(key,-1)]*12);return
    base=len(boxes);boxes.append(ordinal)
    near2=np.min(((cam-b)**2).sum(axis=1))
    for axis,(u,v) in enumerate(axes):
        U,V=dims[u],dims[v]
        for sign in [-1,1]:
            ix=axis*2+int(sign>0)
            hor=axis==2
            if U*V<(.078 if key=='dr_counter' else .086) or min(U,V)<.094 or (hor and sign<0 and b[2]-.5*dims[2]<.07) or max(U,V)>285:
                props.extend([(key,-1)]*2);continue
            if max(U,V)>30 and min(U,V)<2.4 and b[2]<.13:pitch=.416
            elif U*V>1500:pitch=.59 if near2<3000 else .88
            elif max(U,V)>35:pitch=.334 if near2<1750 else .52
            elif near2<33:pitch=.062 if U*V<6 else .108
            elif near2<145:pitch=.102 if U*V<12 else .169
            elif near2<435:pitch=.187
            else:pitch=.287 if max(U,V)<9 else .369
            if hor and sign<0 and b[2]<1.22:pitch*=1.942
            if key.startswith('gateLime'):pitch=.027
            elif -26<b[0]<16 and -3.1<b[1]<6 and b[2]<5.3 and max(U,V)<16:pitch=min(pitch,.075)
            elif near2<15 and max(U,V)<4.1:pitch=min(pitch,.049)
            if E.get('FOCUS') and near2>float(E['FOCUS']):pitch*=3
            nu=max(2,min(246,int(math.ceil(U/(pitch*density)))))
            nv=max(2,min(246,int(math.ceil(V/(pitch*density)))))
            props.extend([(key,len(faces))]*2)
            n=edges[axis]/dims[axis]*sign
            faces.append([nu,nv,base,ix,b+edges[axis]*(sign*.5),edges[u],edges[v],n])
for name,ps in S['parts'].items():
    allow=not any(k in name for k in ('地貌','周边','交通工具','标线')) and (not E.get('BAKE_GROUP') or any(s in name for s in watched))
    lo=len(faces)
    for p in ps:put(p,skip=any(k in name for k in ('地貌','周边','标线')))
    chunks[name]=sum(f[0]*f[1] for f in faces[lo:])
# Distant diffuse ground.
triangles.append(F([[[-870,-540,-.274],[670,-540,-.274],[670,740,-.274]],[[-870,-540,-.274],[670,740,-.274],[-870,740,-.274]]]))
props.extend([('terrain-default',-1)]*2);colors['terrain-default']=[.22,.215,.201]
tri=np.concatenate(triangles);triangles.clear()
log('flatten',ordinal+1,'boxes',len(boxes),'faces',len(faces),'tris',len(tri),'texels',sum(f[0]*f[1] for f in faces))
log('largest',Counter(chunks).most_common(5))
# Shelf packing: rows may be shared across pages, no mip/edge mixing. Page
# addresses are never sampled past the outer texel centre.
rows=[];last=[];page=512
data=np.zeros((len(faces),20),'f')
lut=np.zeros((len(boxes),6,2),'<u4')
order=sorted(range(len(faces)),key=lambda j:(-faces[j][1],-faces[j][0]))
import bisect
free=np.zeros(513,dtype='i4');bins=[[] for _ in range(513)]
count=0
for j in order:
    nu,nv,it,ix,org,u,v,n=faces[j]
    # Find the fullest available row, reusing narrow gaps.
    r=min((l for l in range(nu,513) if bins[l] and nv>=.61*rows[bins[l][-1]][3]),default=None)
    if r is None:
        p=next((i for i,used in enumerate(last) if page-used>=nv),len(last))
        if p==len(last):last.append(0)
        k=len(rows)
        rows.append([p,0,last[p],nv]);last[p]+=nv
    else:k=bins[r].pop()
    p,x,y,_=rows[k];rows[k][1]+=nu
    width=page-rows[k][1]
    if width>=2:bins[width].append(k)
    data[j]=(p,x,y,nu,nv,*org,*u,*v,*n,count,0,0)
    count+=nu*nv
    lut[it,ix]=[x+512*p+65536*(nu-1),y+512*(nv-1)]
log('pages',len(last),'utilization',round(count/page/page/len(last),5))
if E.get('LAYOUT_ONLY'):sys.exit(0)
if len(last)>126:raise MemoryError('increase PITCH for page budget')
L=[]
for x,y,z,power,hue,w,d,when,rz,grp in S['lights']:
    kind,*angles=when.split(':')
    if kind=='window':continue
    el,wide=map(math.radians,map(float,angles[:2])) if angles else (math.pi/2,PI)
    if kind=='uplight':
        # Rotate the -Y photometric frame towards the limestone lettering.
        rz=PI;el=-math.atan2(1.622,.84);wide=math.radians(118.)
    direction=F([math.sin(rz)*math.cos(el),-math.cos(rz)*math.cos(el),-math.sin(el)])
    tangent=F([math.cos(rz),math.sin(rz),0])
    rgb=np.asarray([int(hue[i:i+2],16)/255. for i in (1,3,5)])
    power*=np.dot(rgb*rgb,F([.213,.715,.072]))
    L.append([x,y,z,power,*direction,math.cos(wide/2),*(tangent*w),w,*(np.cross(tangent,direction)*d),d,kind=='always',int(kind=='uplight'),0,0])
light=F(L)
materials={k:np.dot(F([.213,.715,.072]),v) for k,v in colors.items()}
prop=F([(materials[k],j) for k,j in props]);props.clear()
import radiosity
V=radiosity.bake(tri,prop,data,light,count,int(E.get('RAYS',64)),int(E.get('LIGHT_STEPS',4)),int(E.get('DIFFUSE',4)),int(E.get('NCPU',22)))
assert np.isfinite(V).all()
log('radiance',np.round(np.percentile(V,[10,50,80,95,99,99.9],axis=0),4).tolist())
atlas=np.zeros((len(last),512,512,4),'u1')
# Soft shoulder per channel. Store sRGB-like luminance precision near black.
g=F([1.,.61,1.,1.])
for f in data:
    p,x,y,n,m=map(int,f[:5]);k=int(f[17])
    card=V[k:k+n*m].reshape(m,n,4)
    if max(n,m)>3:
        card=gaussian_filter(card,(.65,.65,0),mode='nearest',truncate=2.)
    comp=np.sqrt(np.maximum(card,0)/(np.maximum(card,0)+g))
    atlas[p,y:y+m,x:x+n]=np.rint(np.clip(comp,0,1)*127).astype('u1')*2
# Mesh-only athletics surfaces use a world-aligned sheet after all box charts.
from fieldlamps import append_field
atlas=append_field(atlas,tri,S['lights'])
header=struct.pack('<6I',0x49524c31,len(atlas),len(boxes),ordinal+1,count,len(faces))
raw=header+np.asarray(boxes,dtype='<u4').tobytes()+lut.tobytes()+atlas.tobytes()
blob=gzip.compress(raw,compresslevel=5,mtime=0)
out=root/E.get('LUX_OUT','indirect.gz')
out.with_suffix('.partial').write_bytes(blob);out.with_suffix('.partial').replace(out)
log('saved',out,len(blob),'bytes')
