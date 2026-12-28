"""From the resolved SPH sheet to dispersed spray. SI units.
A reduced ligament model; it is not a second full air–water pressure solve.
Integrate the fastest inviscid capillary growth rate along a particle path.
Once pinched, keep the particle ID retired until the end of the sample.
Save position, velocity and parcel volume for one-way Lagrangian advection.
"""
from pathlib import Path
import math,re,argparse,time
import numpy as np
from read import particles
g=9.80665;rho=998.2;ra=1.204;sigma=.0728;d=.0025;dt=1/96
def name(i):return f'{i:04d}'
def hashf(a):
    h=(a.astype(np.uint32)*np.uint32(747796405)+np.uint32(2891336453))
    word=((h>>((h>>28)+4))^h)*np.uint32(277803737)
    return ((word>>22)^word).astype('f')*(1/4294967296.)
def export(f,data):
    tmp=f.with_suffix('.part');data.tofile(tmp);tmp.replace(f)
def extract(src,dest,start,end,wait,level,group=2.3,kick=2.28):
    dst=Path(dest)/src;dest=dst/'seeds';core=dst/'core'
    for a in (core,dest):a.mkdir(parents=True,exist_ok=True)
    sim=Path(src)/'sim';source=(sim/'Run.out').read_text()
    nb=int(re.search('CaseNbound=([0-9,]+)',source).group(1).replace(',',''))
    h={'low':.63,'medium':.82,'high':1.35}[src]
    # Count inlet sites on one lattice plane. The circular GenCase inlet is
    # discretized, so it has a slightly different area from the continuous disk.
    speed0=math.sqrt(2*g*h)
    Q=177*d*d*speed0
    max_id=5500000
    age=np.zeros(max_id,'f')
    begin=time.monotonic();emitted=retired=total=0
    path=lambda k:sim/'data'/f'Part_{k:04d}.bi4'
    for i in range(0,end+1):
        if wait:
            while not path(min(i+1,720)).exists():
                if re.search('Exception|Aborting',(sim/'Run.out').read_text()[-1800:]):raise RuntimeError('solver stopped')
                time.sleep(23)
            if i==720:time.sleep(3)
        if not path(i).exists():break
        ids,x,u,rho_p=particles(path(i))
        if i<24:
            export(dest/(name(i)+'.bin'),np.zeros((0,7),dtype='f'));continue
        active=(ids>=nb)&(x[:,2]>.018)&(np.abs(x[:,0])<.357)&(np.abs(x[:,1])<.357)
        active&=(x[:,2]>.058)|(np.abs(x[:,0])>.022)|(np.abs(x[:,1])>.022)
        ids=ids[active];x=x[active];u=u[active]
        r2=x[:,0]**2+x[:,1]**2
        # Local film thickness estimate from the flux around a crown
        # H = Q / (2 pi r |u|). Limit it by the remaining flight time scale.
        m=(u[:,2]<.02)&(x[:,2]>.064)&(r2>.028**2)&(age[ids]>=0)
        k=ids[m]
        if len(k):
            vel=u[m];r=np.sqrt(r2[m]);speed=np.linalg.norm(vel,axis=1)
            # Fluctuations are convected with the trajectories. The correlated
            # azimuthal mode allows some ligaments to survive longer than others.
            phi=np.arctan2(x[m,1],x[m,0])
            irregular=1+.22*np.sin(7*phi+.074*i)+.15*np.cos(4*phi-.121*i)+.29*(hashf(k)-.5)
            radius=np.clip(.5*Q/(2*np.pi*r*np.maximum(.3,speed))*irregular*.836,.0008,.009)
            age[k]+=.3433*dt*np.sqrt(sigma/(rho*radius**3))
            threshold=level*(.37+1.23*hashf(k+np.uint32(323571)))
            split=age[k]>=threshold
            if split.any():
                row=np.flatnonzero(m)[split]
                ids0=ids[row];age[ids0]=-1
                retired+=len(row)
                # One representative drop per three lattice parcels, with
                # exact volume over this emission tick. Keep a separate
                # fine tail and a coarser family for a polydisperse spray.
                idx=np.argsort(hashf(ids0+np.uint32(345274)))
                n=max(1,int(np.ceil(len(row)/group)))
                take=row[idx[:n]];srcid=ids[take]
                X=x[take].copy();V=u[take].copy()
                jitter=hashf(srcid+np.uint32(328170))
                mass=(.34+1.41*jitter)**2
                vol=mass*((d**3*len(row))/mass.sum())
                rad=(vol*(3/(4*np.pi)))**(1./3.)
                # A bounded fraction of capillary retraction speed is given
                # to unresolved transverse velocity, with zero net momentum.
                noise=np.stack([hashf(srcid+np.uint32(127+i*13723)) for i in range(3)],1)-.5
                noise*=np.sqrt(sigma/(rho*rad[:,None]))*kick
                V+=noise
                V+=(u[row].mean(0)-np.sum(V*vol[:,None],0)/vol.sum())
                emit=np.column_stack((X,V,rad)).astype('<f4')
            else:emit=np.empty((0,7),dtype='f')
        else:emit=np.empty((0,7),dtype='f')
        emitted+=len(emit)
        export(dest/(name(i)+'.bin'),emit)
        if i>=start and (i%4==0 or (start if start<128 else 160)<=i<=359):
            # Keep the coherent core and unbroken sheet. Falling drops after
            # pinch-off are advanced separately all the way to the pool.
            ok=(age[ids]>=0)&((x[:,2]>.049)|((r2<.345**2)&(u[:,2]>.19)))
            X=x[ok];q=((X+np.array([.5,.5,0],dtype='f'))*40000).round()
            if np.min(q)<0 or np.max(q)>65535:raise RuntimeError('codec range')
            export(core/(name(i)+'.xyz'),q.astype('<u2'));total+=q.size*2
        if i%48==0 or i==end:
            print(src,i,'packets',emitted,'removed',retired,'L/s',round(retired*d**3*1000/(max(1,i-speed0/g*96)*dt),3),'core MB',round(total*1e-6),'seconds',round(time.monotonic()-begin,2),flush=True)
    print('DONE',src,retired,emitted,flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('name')
    p.add_argument('--dest',default='pinch');p.add_argument('--start',type=int,default=128)
    p.add_argument('--end',type=int,default=720);p.add_argument('--growth',type=float,default=1.2)
    p.add_argument('--wait',action='store_true')
    p.add_argument('--group',type=float,default=2.3);p.add_argument('--kick',type=float,default=2.28)
    a=p.parse_args();extract(a.name,a.dest,a.start,a.end,a.wait,a.growth,a.group,a.kick)
