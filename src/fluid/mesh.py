"""Reconstruct, calibrate against particle volume and cache the airborne phase.
One source frame may occur in multiple jets with independent phase/rotation.
Coordinates use a local origin on the tank floor. 25 micrometre quantisation.
"""
from __future__ import annotations
from pathlib import Path
import numpy as np
import multiprocessing as mp
import argparse,sys,time,os
from capture import get
import surface
DP=.0025
def volume(y,b):
    # Signed tetrahedral volumes; untriangulated, consistently wound grid quads.
    a,b,c,d=y[b].astype(np.float64).transpose(1,0,2)
    return (np.einsum('ij,ij->',a,np.cross(b,c)+np.cross(c,d)))/6
def tofile(f,y,b):
    p=Path(f);p.parent.mkdir(parents=True,exist_ok=True)
    tmp=p.with_suffix('.tmp')
    xyz=((y+np.array([.5,.5,0],dtype='f'))*40000).round()
    if xyz.min()<0 or xyz.max()>65535:raise ValueError(str(p)+' coordinates out of bounds')
    # Vertex ids follow blocks of the surface. Near-neighbour deltas above
    # 32767 use the wide index layout (compression is optional).
    diff=np.diff(b,axis=1)
    narrow=diff.min()>=-32767 and diff.max()<32768
    with tmp.open('wb') as h:
        np.array([len(y),len(b),int(narrow),0x3132594c],dtype='<u4').tofile(h)
        xyz.astype('<u2').tofile(h)
        b[:,0].astype('<u4').tofile(h)
        diff.astype('<i2' if narrow else '<i4').tofile(h)
    os.replace(tmp,p)
def run(job):
    name,i,level,voxel,out,threshold,correction,force=job
    begin=time.monotonic()
    p=Path(out)/level/name/f'{i:04d}.bin'
    if p.exists() and not force:return None
    core=os.getenv('SPRAY_ROOT')
    if core:
        q=np.fromfile(Path(core)/name/'core'/f'{i:04d}.xyz',dtype='<u2').reshape(-1,3)
        x=q.astype('f')/40000-np.array([.5,.5,0],dtype='f')
    else:x=get(name,i)
    # Exclude the last few cm of spill over the outer weir at tank edges.
    spray=(x[:,0]**2+x[:,1]**2<.352**2)|(x[:,2]>.045)
    x=x[spray]
    m=len(x)*DP**3
    if not len(x):raise ValueError('Empty frame '+str(p))
    if core and threshold==.094:threshold=.265
    y,b=surface.mesh(x,DP,voxel,threshold,2)
    raw=volume(y,b)/m
    # Empirical interpolation through two neighbouring isovalues, preserving
    # the small-scale structure by changing the scalar level (no xyz scaling).
    if correction and abs(raw-1)>.009:
        iso=float(np.clip(threshold+(1.88 if core else .86)*(raw-1),.042,.467))
        y,b=surface.mesh(x,DP,voxel,iso,2)
        calibrated=volume(y,b)/m
        if abs(calibrated-1)>.009 and abs(raw-calibrated)>.0001:
            iso=float(np.clip(iso+(iso-threshold)*(calibrated-1)/(raw-calibrated),.034,.522))
            y,b=surface.mesh(x,DP,voxel,iso,2)
            calibrated=volume(y,b)/m
    else:calibrated=raw;iso=threshold
    assert b.min()>=0 and b.max()<len(y) and np.isfinite(y).all()
    tofile(p,y,b)
    return (name,i,len(x),len(y),len(b),raw,iso,calibrated,time.monotonic()-begin)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('names',nargs='+')
    p.add_argument('--frames',default='188,196,204')
    p.add_argument('--level',default='normal');p.add_argument('--out',default='meshes')
    p.add_argument('--voxel',type=float,default=.0025);p.add_argument('--iso',type=float,default=.094)
    p.add_argument('-j',type=int,default=6);p.add_argument('--force',action='store_true')
    p.add_argument('--correct',action='store_true');a=p.parse_args()
    files=[]
    for b in a.frames.split(','):
        if ':' in b:files.extend(list(range(*map(int,b.split(':')))))
        else:files.append(int(b))
    tasks=[(n,i,a.level,a.voxel,a.out,a.iso,a.correct,a.force) for i in sorted(set(files)) for n in a.names]
    rows=[];begin=time.monotonic()
    with mp.Pool(min(len(tasks),a.j)) as pool:
        for row in pool.imap_unordered(run,tasks):
            if row is None:continue
            rows.append(row)
            print('%s %04d input=%d V=%d F=%d raw=%.5f iso=%.4f V/m=%.5f time=%.2fs'%row,flush=True)
    if rows:
        ratios=np.array([k[-2] for k in rows])
        print('RATIO count',len(rows),'min/mean/max',np.round([ratios.min(),ratios.mean(),ratios.max()],5),'elapsed',round(time.monotonic()-begin,2),flush=True)
