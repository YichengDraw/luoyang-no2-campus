"""Batch meshes for Cycles and build a compact real-time scene from the same metric model."""
from pathlib import Path
from functools import lru_cache
from collections import defaultdict,Counter
import sys,time,os,math,json,numpy as np, pickle, gzip
from lettering import apply
from math import sin,cos,pi,sqrt
start=time.time()
def log(*args):print(round(time.time()-start,2),*args,flush=True)
def rotation(z,y,x):
    a,b,c,d,e,f=cos(z),sin(z),cos(y),sin(y),cos(x),sin(x)
    return (a*c,a*d*f-b*e,a*d*e+b*f,b*c,b*d*f+a*e,b*d*e-a*f,-d,c*f,c*e)
@lru_cache(maxsize=1024)
def geo(k,n=0):
    sm=[];uv=[]
    if k=='b':
        base=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
        v=[(-.5,-.5,-.5),(.5,-.5,-.5),(.5,.5,-.5),(-.5,.5,-.5),(-.5,-.5,.5),(.5,-.5,.5),(.5,.5,.5),(-.5,.5,.5)]
        if not n:return (v,base,[False]*6)
        # A small bevel around edges, with 24 vertices and connected corners.
        u=[];f=[];lookup=defaultdict(list)
        for face in base:
            inds=[]
            ax=next(j for j in range(3) if v[face[0]][j]==v[face[1]][j]==v[face[2]][j])
            for a in face:
                lookup[a].append((len(u),ax))
                u.append((v[a],ax));inds.append(len(u)-1)
            f.append(tuple(inds))
        for i,face in enumerate(base):
            for j,nb in enumerate(base[:i]):
                common=set(face)&set(nb)
                if len(common)!=2:continue
                t=next(t for t in range(4) if face[t] in common and face[(t+1)%4] in common)
                a,b=face[t],face[(t+1)%4]
                f.append((4*i+t,4*j+nb.index(a),4*j+nb.index(b),4*i+(t+1)%4))
        for a in range(8):
            s=sorted(lookup[a],key=lambda x:x[1])
            ids=[i[0] for i in s]
            if v[a][0]*v[a][1]*v[a][2]<0:ids.reverse()
            f.append(ids)
        return u,f,[False]*len(f)
    if k=='c':
        xy=[(cos(math.tau*i/n),sin(math.tau*i/n)) for i in range(n)]
        v=[(x,y,h) for h in (-.5,.5) for x,y in xy]
        f=[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
        f.extend((tuple(reversed(range(n))),tuple(range(n,n+n))))
        return v,f,[n>6]*n+[False,False]
    if k=='s':
        m=max(3,n//2)
        v=[(0,0,-1)]+[(sin(j*pi/m)*cos(i*math.tau/n),sin(j*pi/m)*sin(i*math.tau/n),-cos(j*pi/m)) for j in range(1,m) for i in range(n)]+[(0,0,1)]
        f=[(0,1+(i+1)%n,1+i) for i in range(n)]
        for j in range(m-2):
            for i in range(n):
                a=1+j*n+i;b=1+j*n+(i+1)%n;f.append((a,b,b+n,a+n))
        f.extend([(len(v)-1,len(v)-n-1+i,len(v)-n-1+(i+1)%n) for i in range(n)])
        return v,f,[True]*len(f)
    raise KeyError(k)
def meshdata(data,kind,mats):
    idx={};verts=[];faces=[];mt=[];sm=[];uvis=[]
    for p in data:
        k,m,x,y,z,sx,sy,sz,rz,ry,rx,det,sol,bevel=p[:14]
        matidx=idx.setdefault(m,len(idx));o=len(verts)
        sc=sx,sy,sz
        if k=='m':
            v,f,s,uv=p[14:18];s=[s]*len(f)
            if uv:uvis.append((len(faces),len(faces)+len(f),o,uv))
        elif k=='b':
            bv=min(min(sc)*.29,bevel)
            if bv>.00035 and not os.getenv('NOEDGE'):
                t,f,s=geo('b',1)
                v=[(a*(sx-(0 if j==0 else 2*bv)),b*(sy-(0 if j==1 else 2*bv)),c*(sz-(0 if j==2 else 2*bv))) for (a,b,c),j in t]
            else:
                t,f,s=geo('b');v=[(a*sx,b*sy,c*sz) for a,b,c in t]
        elif k=='s':
            t,f,s=geo('s',p[14]);v=[(a*sx,b*sy,c*sz) for a,b,c in t]
        elif k=='c':
            t,f,s=geo('c',p[14]);v=[(a*(sx if c<0 else sy),b*(sx if c<0 else sy),c*sz) for a,b,c in t]
        else:raise ValueError((k,m))
        if rx or ry or rz:
            a,b,c,d,e,g,h,j,l=rotation(rz,ry,rx)
            verts.extend([(x+a*u+b*v+c*w,y+d*u+e*v+g*w,z+h*u+j*v+l*w) for u,v,w in v])
        else:verts.extend([(x+u,y+v,z+w) for u,v,w in v])
        faces.extend([tuple(i+o for i in q) for q in f])
        sm.extend(s);mt.extend([matidx]*len(f))
    if not verts:return None
    v=np.asarray(verts,np.float32);offsets=np.array([0]+[len(f) for f in faces],np.int32).cumsum(dtype='i')
    co=np.fromiter((i for f in faces for i in f),dtype='i',count=int(offsets[-1]))
    m=np.array(mt,'i')
    p0,p1,p2=[v[co[offsets[:-1]+i]] for i in range(3)]
    norm=np.cross(p1-p0,p2-p0)
    major=np.argmax(np.abs(norm),axis=1)
    major=np.repeat(major,np.diff(offsets))
    # Local metre UVs. Texture scales remain consistent across buildings.
    points=v[co]
    uv=np.stack([np.where(major==0,points[:,1],points[:,0]),np.where(major==2,points[:,1],points[:,2])],-1)
    for a,b,o,t in uvis:
        l=slice(offsets[a],offsets[b])
        uv[l]=np.array(t,dtype='f')[co[l]-o]
    return list(idx),v,offsets[:-1],co,m,np.array(sm,'?'),uv
def clean(obj):
    if isinstance(obj,float):return round(obj,5)
    if isinstance(obj,list) or isinstance(obj,tuple):return [clean(o) for o in obj]
    if isinstance(obj,dict):return {k:clean(v) for k,v in obj.items()}
    return obj
def web_primitive(group,p):
    # The client already applies a metric transform to mesh vertices.
    # Express the distant, non-solid scenery in 1/64 m units. A shared
    # binary grid keeps seams between different materials closed exactly.
    scenery=(group.startswith('地貌 · ') and p[1].startswith('ctx_') or
             group.startswith('校外 · ') and p[1].startswith('ctx_leaf'))
    if not (scenery and p[0]=='m' and not p[12] and p[5:11]==[1,1,1,0,0,0]):
        return clean(p)
    x,y,z=(v*64 for v in p[2:5])
    item=clean(p[:14])
    i,j,k=(math.floor(v*64) for v in item[2:5])
    item[2:8]=[i/64,j/64,k/64,1/64,1/64,1/64]
    item.append([[round(64*a+x)-i,round(64*b+y)-j,round(64*c+z)-k] for a,b,c in p[14]])
    item.extend(p[15:18])
    return item

def make_web(S,path):
    out={k:v for k,v in S.items() if k not in ('parts','protos')}
    for k in ['parts','protos']:
        out[k]={}
        for name,ls in S[k].items():
            visible=[p for p in ls if p[11]<4 or p[12]]
            out[k][name]=[web_primitive(name,p) for p in visible]
    buf=json.dumps(out,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode()
    (path/'scene.gz').write_bytes(gzip.compress(buf,compresslevel=6,mtime=0))
    log('web',len(buf)//1000,'kB, gzip',(path/'scene.gz').stat().st_size//1000)
def make_pickle(S,path):
    f=open(path/'cycles.bin','wb')
    base={k:v for k,v in S.items() if k not in ['parts','protos']}
    pickle.dump(base,f,protocol=5)
    counts=[0,0,0]
    for typ in ('protos','parts'):
        for name,ls in S[typ].items():
            inst=[];sub=[];n=0;chunks=[]
            for p in ls:
                if p[1]=='collision':continue
                if p[0]=='i':inst.append(p);continue
                sub.append(p)
                n+=len(p[14]) if p[0]=='m' else p[14]**2//2 if p[0]=='s' else p[14]*2 if p[0]=='c' else 8
                if n>=145000:chunks.append(sub);sub=[];n=0
            if sub:chunks.append(sub)
            if not chunks:chunks=[[]]
            for j,chunk in enumerate(chunks):
                data=meshdata(chunk,typ,S['mats'])
                if data:
                    counts[0]+=len(data[1]);counts[1]+=len(data[2])
                if j==0:counts[2]+=len(inst)
                pickle.dump((typ,name,data,inst if j==0 else []),f,protocol=5)
    pickle.dump(None,f);f.close()
    log('Blender: vertices,faces,instances',counts,'disk MB',(path/'cycles.bin').stat().st_size//1000000)
if __name__=='__main__':
    path=Path(os.getenv('PROD','dist'));path.mkdir(exist_ok=True,parents=True)
    S=json.load(open(sys.argv[1] if len(sys.argv)>1 else 'model.json'))
    log('loaded')
    apply(S,path)
    (path/'views.json').write_text(json.dumps(S['views'],ensure_ascii=False,indent=1))
    if '--skipweb' not in sys.argv:make_web(S,path)
    if '--skipblend' not in sys.argv:make_pickle(S,path)
    log('done')
