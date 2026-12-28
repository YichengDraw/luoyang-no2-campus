"""Pack capillary impact interfaces for both render paths.

Read axial (z,r) PLIC facets recorded by the adaptive two-phase solver.
Trace the connected water boundary from the undisturbed far surface. The
top-visible profile excludes detached drops and air pockets; where the liquid
folds, we keep the view from above and store the fold width for highlights.
"""
import os,sys,re,gzip,struct,json,argparse
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter1d as smooth,median_filter
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
p=argparse.ArgumentParser()
p.add_argument('--source',type=Path,default=Path('impacts'))
p.add_argument('--out',type=Path,default=Path('crown.gz'))
p.add_argument('--refined',action='store_true')
p.add_argument('--audit',type=Path,default=Path('crowns.json'))
a=p.parse_args()
# name, time step [ms], retained time [ms], radius [mm], entering the rain layer
series=[('thin1',.125,16.25,11.,0),('small1',.125,14.25,11.,1),
        ('leaf3',.25,35.,21.5,0),('leaf4',.25,14.5,24.,0),('leaf5',.25,12.,26.,0),
        ('beam2',.25,9.,17.,1),('beam3',.25,9.,23.,1)]
if a.refined:
    series=series[:2]+[('capFall',.125,35.,21.5,0),('capMid',.125,27.,24.,0),('capBig',.125,22.,26.,0),
      ('capJet',.125,17.,28.,0),('cap2',.125,22.,17.,1),('cap3',.125,15.,23.,1),('cap4',.125,13.,26.,1)]
nr,nt=192,80
def profile(path,last_r,dx):
    e=np.loadtxt(path,dtype='f').reshape(-1,2,2)*1000
    z,r=e.mean(axis=1).T
    lens=np.linalg.norm(e[:,1]-e[:,0],axis=-1)
    # Isolated microscopic bubbles can be advected below the cavity. Cluster by
    # end-to-end distance, keeping the interface connected to undisturbed water.
    points=e.reshape(-1,2)
    pairs=cKDTree(points).query_pairs(max(dx*2.6,.051),output_type='ndarray')//2
    g=coo_matrix((np.ones(len(pairs),'i1'),pairs.T),shape=(len(e),len(e)))
    _,group=connected_components(g,directed=False)
    count=np.bincount(group,weights=lens)
    core=group==np.argmax(count)
    if r[core].max()<.15*last_r and abs(z[core]).min()>.2:
        return np.zeros((nr,3))
    # Include a detached inner front only at contact or a broken PLIC link.
    low,r0=np.percentile(z[core],7),r[core].min()
    use=core|((r<r0)&(count[group]>.11)&(z<.25)&(z>low-1.25))
    # Integrate along facets projected onto radius. This keeps nearly vertical
    # walls and the rim where a height-only nearest-neighbour pass misses peaks.
    e=e[use];v=e[:,0];d=e[:,1]-v
    step=last_r/(nr-1)
    span=np.minimum(128,np.maximum(1,np.ceil(abs(d[:,1])/(.44*step)).astype('i')))
    row=np.repeat(np.arange(len(e)),span)
    along=(np.arange(len(row))-np.repeat(np.cumsum(span)-span,span)+.5)/span[row]
    h,r=(v[row]+d[row]*along[:,None]).T
    ix=np.maximum(0,np.round(r/step).astype('i'))
    ok=ix<nr;ix,h=ix[ok],h[ok]
    hp=np.full(nr,-1.e4);hm=np.full(nr,1.e4)
    np.maximum.at(hp,ix,h);np.minimum.at(hm,ix,h)
    full=np.arange(nr);valid=np.where(hp>-1e3)[0]
    if len(valid)<2:return np.zeros((nr,3))
    high=np.interp(full,valid,hp[valid],right=0)
    low=np.interp(full,valid,hm[valid],right=0)
    # Suppress single-cell interface noise, then taper gradually down to
    # the depth averaged field at the outer edge of the local calculation.
    H=.76*median_filter(high,size=3)+.24*high
    u=np.clip((full/(nr-1)-.72)/.28,0,1)
    H=smooth(H,1.24)*(1-u*u*(3-2*u))
    slope=-np.gradient(H,step);slope[0]=0
    fold=np.maximum(high-low,0)*(1.-u)
    return np.stack((H,slope,fold),-1)
frames=[];cfg=[];audit=[]
for name,dt,end,rad,rain in series:
    log=(a.source/(name+'.log')).read_text()
    D,V,dx=map(float,re.search(r'drop ([\d.]+) mm at ([\d.]+).*?voxel ([\d.]+) um',log).groups())
    t0=.90/V
    samples=[(float(t)*1.e3,abs(float(err))) for t,err in re.findall(r'^t=([.\d]+).*?drift/drop=([-+.\deE]+)',log,re.M)]
    # Exclude any interval after measurable loss through the local open top.
    bad=[t for t,x in samples if x>.032]
    if bad:end=min(end,min(bad)-dt*5)
    stop=int(end/dt);start=int(np.ceil(t0/dt))
    if stop-start<12:raise ValueError((name,start,stop))
    seq=np.array([profile(a.source/name/f'{i:05d}.dat',rad,dx*.001) for i in range(start,stop+1)])
    seq=smooth(seq,.61,axis=0)
    ts=np.linspace(0,len(seq)-1,nt)
    j=np.minimum(ts.astype('i'),len(seq)-2)
    tab=seq[j]+(seq[j+1]-seq[j])*(ts-j)[:,None,None]
    signed=tab[:,:,:2]
    pack=np.empty((nt,nr,4),'u1')
    # Two-byte sub-micron height, non-linear slope and a measure of multivaluedness.
    h=np.clip(np.rint(tab[:,:,0]*1638.4+32768),0,65535).astype('<u2')
    pack[:,:,0]=h>>8;pack[:,:,1]=h&255
    pack[:,:,2]=np.rint(128+80.*np.arctan(tab[:,:,1])).astype('u1')
    pack[:,:,3]=np.rint(255.*np.minimum(1,tab[:,:,2]*.67)).astype('u1')
    cfg.append([D*.001,V,rad*.001,dt*(stop-start)*.001,rain,dx*1.e-6])
    info=dict(source=name,samples=len(seq),first=start,last=stop,timestep_ms=dt,radius_mm=rad,voxel_um=dx,
        diameter_mm=D,speed=V,peak_mm=round(float(signed[:,:,0].max()),4),pit_mm=round(float(signed[:,:,0].min()),4),
        volume_drift=max(x for t,x in samples if t<=end+.0000001),max_slope=float(abs(signed[:,:,1]).max()))
    print(name,'z [mm]',info['pit_mm'],info['peak_mm'],'drift',round(info['volume_drift'],5),'frames',start,stop,flush=True)
    assert np.isfinite(tab).all() and info['pit_mm']<-.15 and info['peak_mm']>.05
    frames.append(pack);audit.append(info)
header=struct.pack('<4I',0x43524F31,len(series),nr,nt)
payload=header+np.array(cfg,'<f4').tobytes()+np.asarray(frames).tobytes()
tmp=a.out.with_suffix('.part');tmp.write_bytes(gzip.compress(payload,compresslevel=8,mtime=0));tmp.replace(a.out)
a.audit.write_text(json.dumps(audit,indent=2))
print('CREST',a.out,a.out.stat().st_size)
