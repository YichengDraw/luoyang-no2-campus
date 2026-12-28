"""Advect separated water parcels with one-way drag, gravity and spin-off spray.

The main columns and changing crown are reconstructed from SPH. Position and
velocity at detachment are measured in pinch.py. Radii, transverse disturbance
and the residual spray law are a sub-grid model; air entrainment is not resolved.
One parcel's volume can become water delivered to the pool or new droplets,
never both. Pool coordinates are local to the corresponding outlet.
"""
import numpy as np
from pathlib import Path
from math import pi,sin,cos
import argparse,os,time,multiprocessing as mp
from pinch import export
rho=998.2;rhoAir=1.204;sigma=.0728;mu=1.825e-5;g=9.80665;dt=1./96.
surface=.0165
levels=['low','medium','low','medium','high','medium','low','medium','low']
phase=[8,20,28,12,32,24,0,4,16]
def parcel_step(shower,U,f=dt):
    # Drag from the instantaneous relative speed. Treat drag implicitly for
    # the smallest, most rapidly relaxing droplets. Substep only for collisions.
    X=shower[:,:3];u=shower[:,3:6];r=shower[:,6]
    du=U-u
    q=np.sqrt((du*du).sum(axis=1))
    Re=(2*rhoAir/mu)*r*q
    Cd=np.where(Re>1000,.44,24./np.maximum(Re,.05)*(1+.15*Re**.687))
    k=(.375*rhoAir/rho)*Cd*q/r
    ratio=f*k/(1.+f*k)
    dv=du*ratio[:,None]
    dv[:,2]-=g*f*(1.-.5*ratio)
    x0=X[:,2].copy()
    X+=f*(u+.5*dv);u+=dv
    return x0
def turn(raw,t):
    c,s=cos(t),sin(t)
    R=np.array([[c,s],[-s,c]],dtype='f')
    raw[:,0:2]=raw[:,0:2]@R;raw[:,3:5]=raw[:,3:5]@R
def drizzle(incoming,rng):
    """An energy-limited secondary spray population, born at the impact."""
    n=len(incoming)
    if not n:return np.zeros((0,8),'f'),np.empty(0,'f')
    u=incoming[:,3:6];r=incoming[:,6];normal=-u[:,2]
    we=(2*rho/sigma)*r*normal*normal
    available=np.clip((we-72.)*.00139,0.,1.)
    mask=(rng.random(n)<.58*available)&(incoming[:,7]<.5)
    idx=np.flatnonzero(mask);count=len(idx)
    retained=np.ones(n,'f')
    if not count:return np.zeros((0,8),'f'),retained
    samples=2
    part=np.repeat(incoming[mask],samples,axis=0)
    speed=np.repeat(normal[mask],samples)
    fraction=rng.uniform(.006,.045,count)*available[mask]
    retained[idx]-=fraction
    part[:,6]*=np.repeat(np.cbrt(fraction/samples),samples)
    theta=rng.uniform(-pi,pi,len(part));height=rng.uniform(.25,1.35,len(part))
    mag=speed*rng.uniform(.085,.389,len(part));radial=mag*np.cos(height)
    part[:,0]+=.0022*np.cos(theta);part[:,1]+=.0022*np.sin(theta)
    part[:,3]=.17*part[:,3]+radial*np.cos(theta)
    part[:,4]=.17*part[:,4]+radial*np.sin(theta)
    part[:,5]=mag*np.sin(height)
    part[:,2]=surface+.00012
    part[:,7]=1
    return part,retained
def process(job):
    cfg,j=job
    kind='medium' if cfg.study else levels[j]
    seeds=Path(cfg.src)/kind/'seeds'
    base=Path(cfg.out)/str(j);hits=base/'hits';aerial=base/'sky'
    hits.mkdir(exist_ok=True,parents=True);aerial.mkdir(exist_ok=True)
    rng=np.random.default_rng(73230+841*j)
    s=np.zeros((0,8),'f');tot=0.;land=0.;radmax=0;nis=0
    origin=np.array([1.41*(j//3-1),.986*(j%3-1)])
    volume=lambda r:np.sum(r.astype('d')**3)*(4.*pi/3.)
    a=j*2.39996322973+.411
    wind=np.array(cfg.wind,dtype='f')
    speed=np.linalg.norm(wind)
    t0=time.monotonic()
    for i in range(cfg.end+phase[j]+1):
        source=np.fromfile(seeds/f'{i:04d}.bin',dtype='<f4').reshape(-1,7)
        impulse=np.empty((0,4),'f')
        t=(i-phase[j])*dt
        U=wind*(1.+.142*sin(2.98*t+origin[0]*.48)+.038*cos(5.28*t+origin[1]*.681))
        if len(s):
            z=parcel_step(s,U)
            wet=s[:,2]<=surface
            if np.any(wet):
                drops=s[wet]
                z0=z[wet]
                ratio=(surface-drops[:,2])/np.maximum(.000001,z0-drops[:,2])
                drops[:,:2]-=dt*ratio[:,None]*drops[:,3:5]
                mist,kept=drizzle(drops,rng)
                volume_l=kept*((4.*pi/3.)*drops[:,6]**3)
                momentum=volume_l*np.maximum(0,-drops[:,5])
                land+=volume_l.sum(dtype='d');nis+=len(mist)
                r0=drops[:,:2]+origin
                inside=(np.abs(r0[:,0])<3.01)&(np.abs(r0[:,1])<2.195)
                impulse=np.column_stack((drops[:,:2],volume_l,momentum))[inside]
                s=np.concatenate((s[~wet],mist))
        if len(source):
            added=np.zeros((len(source),8),'f');added[:,:7]=source
            turn(added,a)
            # Horizontal momentum built up while still in the liquid sheet.
            age=np.sqrt(np.maximum(.002,added[:,2]-.065)*2/g)
            tau=age+np.maximum(0,-added[:,5])*.077
            c=.017*speed*tau
            added[:,:2]+=wind[None,:2]*(tau*(c*.5-c*c/3.))[:,None]
            added[:,3:5]+=wind[None,:2]*(c/(1.+c))[:,None]
            tot+=volume(added[:,6])
            s=np.concatenate((s,added))
        export(hits/f'{i:04d}.hit',impulse)
        if i>=cfg.start+phase[j] and (i%cfg.gap==0 or cfg.slow[0]<=i-phase[j]<=cfg.slow[1]):
            export(aerial/f'{i:04d}.drop',s)
            if len(s):radmax=max(radmax,float(np.max(np.linalg.norm(s[:,:2],axis=1))))
    balance=(tot-land-volume(s[:,6]))/max(1.e-14,tot)
    assert abs(balance)<5.e-6
    print('outlet',j,'steps',i+1,'spray',len(s),'secondary',nis,'L in',round(tot*1.e3,3),'deposited',round(land*1.e3,3),'rMax',round(radmax,2),'imbalance',round(balance,10),'s',round(time.monotonic()-t0,2),flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--src',default='pinch');p.add_argument('--out',default='disperse')
    p.add_argument('--study',action='store_true')
    p.add_argument('--wind',type=float,nargs=3,default=[.69,-.39,.02])
    p.add_argument('--start',type=int,default=192);p.add_argument('--end',type=int,default=548)
    p.add_argument('--gap',type=int,default=4);p.add_argument('--slow',nargs=2,type=int,default=[192,303])
    p.add_argument('--jets',nargs='+',type=int,default=list(range(9)))
    p.add_argument('-j',type=int,default=9)
    cfg=p.parse_args()
    with mp.Pool(min(cfg.j,len(cfg.jets))) as pool:
        pool.map(process,[(cfg,j) for j in cfg.jets])
