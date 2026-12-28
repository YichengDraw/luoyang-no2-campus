"""Compact transfer of moving particles and a separate impact ledger.

A slice at 31 mm estimates vertical momentum flux into the impact zone.
SPH particle spacing is 2.5 mm. Each recorded particle contributes a fraction
of one timestep based on speed, not a count of droplets at the boundary.
"""
import argparse,time,re,os,sys,json
import numpy as np
from pathlib import Path
from read import particles
def slice_file(path,nb,dp=.0025,rate=96):
    idx,x,u,rho=particles(path)
    liquid=idx>=nb
    hits=liquid & (x[:,2]>=.021)&(x[:,2]<.041)&(u[:,2]<-.27)
    speed=-u[hits,2]
    wt=speed*(dp**3/.020/rate)
    t=np.minimum(.036,(x[hits,2]-.0165)/speed)
    hit=x[hits,:2]+t[:,None]*u[hits,:2]
    impulse=np.column_stack((hit,wt,wt*speed)).astype('f')
    spray=liquid & (x[:,2]>.018) & (np.maximum(abs(x[:,0]),abs(x[:,1]))<.357)
    # Leave the diffuser cylinder dark around the inlet. The nozzle begins
    # 65 mm above the model bottom, with 10 mm of inlet particles below the lip.
    spray &= (x[:,2]>.058)| (np.abs(x[:,0])>.022)|(np.abs(x[:,1])>.022)
    return x[spray],u[spray],impulse
def get(name,i,velocity=False):
    path=Path(name)
    pack=path/'sim/sky'/f'{i:04d}.xyz'
    if pack.exists():
        a=np.fromfile(pack,dtype='<u2').reshape(-1,3)
        x=a.astype('f')/40000-np.array([.5,.5,0],dtype='f')
        return x
    sim=path/'sim'
    n=int(re.search('CaseNbound=([0-9,]+)',(sim/'Run.out').read_text()).group(1).replace(',',''))
    return slice_file(sim/'data'/f'Part_{i:04d}.bi4',n)[0]
def ledger(path,i):
    f=Path(path)/'sim/hits'/f'{i:04d}.hit'
    return np.fromfile(f,dtype='<f4').reshape(-1,4)
def dump(src,dst,until,wait,save,gap,slow):
    dst=Path(dst);sim=Path(src)/'sim'
    nb=int(re.search('CaseNbound=([0-9,]+)',(sim/'Run.out').read_text()).group(1).replace(',',''))
    for p in ('sky','hits'):(dst/p).mkdir(exist_ok=True,parents=True)
    begin=time.time();total=0;count=0
    def store(data,f):
        tmp=f.with_suffix('.tmp')
        data.tofile(tmp);os.replace(tmp,f)
    def frame(i):return sim/'data'/f'Part_{i:04d}.bi4'
    for i in range(until+1):
        impact=dst/'hits'/f'{i:04d}.hit';particles=dst/'sky'/f'{i:04d}.xyz'
        output=save and i>=128 and (i%gap==0 or slow[0]<=i<=slow[1])
        if impact.exists() and (not output or particles.exists()):continue
        if wait:
            while not frame(min(i+1,720)).exists():
                if not (sim/'Run.out').exists() or re.search('Exception|Aborting', (sim/'Run.out').read_text()[-1800:]):raise RuntimeError('simulation interrupted')
                time.sleep(19)
            if i==720:time.sleep(4)
        if not frame(i).exists():break
        x,v,hit=slice_file(frame(i),nb)
        if output:
            q=((x+np.array([.5,.5,0],dtype='f'))*40000).round()
            assert np.min(q)>=0 and np.max(q)<65536
            store(q.astype('<u2'),particles);total+=q.size*2
        store(hit,impact)
        count+=1;total+=hit.nbytes
        if i%48==0 or i==until:print('frame',i,'particles',len(x),'marks',len(hit),'milliliters',round(float(hit[:,2].sum()*1e6),2),'MB',round(total*1.e-6),'runtime',round(time.time()-begin,2),flush=True)
    print('complete',count,'frames, bytes',total,flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('src')
    p.add_argument('--out');p.add_argument('--end',type=int,default=720)
    p.add_argument('--gap',type=int,default=4);p.add_argument('--slow',type=int,nargs=2,default=[192,323])
    p.add_argument('--wait',action='store_true');p.add_argument('--sky',action='store_true');a=p.parse_args()
    dump(a.src,a.out or Path(a.src)/'sim',a.end,a.wait,a.sky,a.gap,a.slow)
