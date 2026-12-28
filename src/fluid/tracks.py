"""Extract resolved Lagrangian paths by particle ID, no fitting to parabolas.
One row spans the first exit through a measured plane and return to the pool.
Quantization < 0.05 mm; up to 62 samples at 48 Hz + two metadata texels.
"""
import numpy as np
import argparse,time,sys,gzip,re
from pathlib import Path
from read import particles
rate=96;sample=48;length=62;floor=.0165;exit_z=.065;g=9.80665
scale=20000
def extract(src,dest,start,end,count,seed=4729):
    t0=time.time()
    rng=np.random.default_rng(seed)
    path=Path(src)/'sim/data'
    if not path.exists():path=Path(src)
    files=sorted(path.glob('Part_*.bi4'))
    if not end:end=len(files)-1
    elif end>=len(files):raise FileNotFoundError(f'{path} {end} > {len(files)-1}')
    assert end-start>=87
    low=Path(src).name=='low'
    spawn_stop=max(start+2,end-(91 if low else 119))
    # The fast jet can lose more particles to the outlet rim. Sample extra
    # candidate IDs before selecting completed flights without replacement.
    ratio=1.95 if Path(src).name=='high' or low else 1.4
    pool=int(count*(ratio+.01))+spawn_stop-start
    centres=np.full((pool,145,3),np.nan,dtype=np.float32)
    spawned=np.full(pool,-1,dtype=np.int32)
    offset=np.zeros(pool,dtype=np.float32)
    origin=np.zeros((pool,3),dtype=np.float32)
    # Idp for new inlet particles grows monotonically in this InOut setup.
    first_id=None;table=None;nextrow=0
    for j in range(start,end+1):
        ids,p,v,rho=particles(files[j])
        if first_id is None:
            first_id=int(ids.max())-12000
            table=np.full(int(12000+(spawn_stop-start+1)*6000),-1,dtype=np.int32)
        if j<spawn_stop:
            m=(p[:,2]>exit_z)&(p[:,2]<(exit_z+.064))&(v[:,2]>2.5)&(ids>=first_id)
            which=np.flatnonzero(m)
            k=ids[which]-first_id
            assert k.size and int(k.max())<len(table)
            batch=which[table[k]==-1]
            table[ids[batch]-first_id]=-2
            ns=min(len(batch),int(np.ceil(count*ratio/(spawn_stop-start))))
            if not ns:continue
            ii=rng.choice(batch,size=ns,replace=False)
            row=np.arange(nextrow,nextrow+ns);nextrow+=ns
            table[ids[ii]-first_id]=row
            spawned[row]=j
            ds=(np.sqrt(v[ii,2]**2+2*g*(p[ii,2]-exit_z))-v[ii,2])/g
            origin[row]=p[ii]-ds[:,None]*v[ii]
            origin[row,2]=exit_z
            offset[row]=ds
        active=(ids>=first_id)&(ids<first_id+len(table))
        t=table[ids[active]-first_id];ii=np.flatnonzero(active)[t>=0];row=t[t>=0]
        if not row.size:continue
        index=j-spawned[row]
        centres[row,index]=p[ii]
        over=(index>=144)|((p[ii,2]<=.038)&(index>9)&(v[ii,2]<-.45))
        table[ids[ii[over]]-first_id]=-2
    # Preserve the measured last segment: for the last particle that crosses
    # the splash zone, extend the last airborne segment to the mean surface.
    # The local aerated impact surface can be above the mean by one output step.
    samples=[];wants=np.arange(length,dtype=float)/sample
    for i,c in enumerate(centres[:nextrow]):
        n=int(np.isfinite(c[:,2]).sum())
        if n<22:continue
        c=c[:n];height=c[-1,2]
        if height>floor+.063 or c[-1,2]>=c[-2,2]:continue
        frac=(floor-c[-2,2])/(c[-1,2]-c[-2,2])
        if not 0<=frac<=4.8:continue
        tau=np.r_[0.,offset[i]+np.arange(n,dtype=float)/rate]
        pos=np.vstack((origin[i],c));tau[-1]=tau[-2]+frac/rate
        pos[-1]=pos[-2]+frac*(pos[-1]-pos[-2])
        if tau[-1]>=wants[-1] or np.isnan(pos).any():continue
        flight=np.stack([np.interp(wants,tau,a) for a in pos.T],axis=1)
        meta=np.array([[tau[-1],(spawned[i]-start)/rate-offset[i],c[:,2].max()],pos[-1]])
        samples.append(np.vstack((meta,flight)))
    if len(samples)<count:raise ValueError(f'only {len(samples)} valid paths, wanted {count}, first={start} last={end}')
    data=np.asarray(samples)[rng.choice(len(samples),count,replace=False)]
    data[:,0,1]-=data[:,0,1].min()
    data[:,0,1]/=max(.001,data[:,0,1].max())
    z=(data*scale).round()
    if abs(z).max()>32767:raise OverflowError('Coordinates exceed codec')
    buf=z.astype('<i2')
    dest=Path(dest)
    dest.parent.mkdir(parents=True,exist_ok=True)
    with dest.open('wb') as f:np.save(f,buf,allow_pickle=False)
    print(dest,'n',count,'usable',len(samples),'of',nextrow,'exit',np.round(np.percentile(np.linalg.norm(data[:,2,:2],axis=1),[50,99,100]),5),
        'life/crest m+Z0/radial',np.round(np.percentile(np.c_[data[:,0,0],data[:,0,2],np.linalg.norm(data[:,1,:2],axis=1)],[5,50,95],axis=0),4),
        'elapsed',round(time.time()-t0,2),flush=True)
def pack(dest,sources):
    groups=[np.load(x,allow_pickle=False) for x in sources]
    heights=np.array([.63,.82,1.35])
    if len(groups)!=3:raise ValueError('Expected low, medium, high')
    bank=np.stack(groups)
    assert bank.shape[2:]==(64,3)
    n=len(bank[0])
    # Delta code twice along each trajectory. Metadata stays absolute.
    for _ in range(2):
        bank[:,:,3:]-=bank[:,:,2:-1]
    h=np.array([0x33544850,len(groups),n,64,sample,scale],dtype='<i4')
    payload=gzip.compress(h.tobytes()+bank.astype('<i2').tobytes(),compresslevel=7,mtime=0)
    Path(dest).write_bytes(payload)
    print(dest,len(payload),'bytes',bank.shape)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('src',nargs='+')
    p.add_argument('-o','--output',required=True)
    p.add_argument('--range',nargs=2,type=int,default=[139,524])
    p.add_argument('-n',type=int,default=4096)
    p.add_argument('--seed',type=int,default=4729)
    args=p.parse_args()
    if len(args.src)==1:extract(args.src[0],args.output,*args.range,args.n,args.seed)
    else:pack(args.output,args.src)
