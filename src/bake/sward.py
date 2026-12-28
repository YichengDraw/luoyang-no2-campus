"""Shared leaf ribbons for the low lawn and the taller border planting."""
import numpy as np

def contour(spec,curves):
    """Interpolate the measured base, shoulder and tip of each blade.
    Vertices in each row run from one edge to the other, then to the tip."""
    field=spec in ('grassd','grassfield')
    q=curves.reshape(-1,5,3)
    centre=(q[:,0]+q[:,1])*.5
    width=(q[:,1]-q[:,0])*.5
    crest=(q[:,2]+q[:,4])*.5
    curve=(crest-.39*centre-.61*q[:,3])/.2379
    a=[];uv=[];ids=[];profile=[]
    samples=(0.,.449,.756) if field else (0.,.238,.479,.692,.862)
    for j,t in enumerate(samples):
        mid=centre*(1.-t)+t*q[:,3]+curve*(t*(1.-t))
        factor=(.856+.137*np.sin(np.pi*(t+.12))-.517*t*t)
        half=width*factor
        a.extend((mid-half,mid+half))
        profile.extend((t,t))
        uv.extend(((.5-.486*factor,t),(.5+.486*factor,t)))
        if j:
            p=2*j
            ids.extend(((p-2,p-1,p+1),(p-2,p+1,p)))
    p=len(a)
    ids.append((p-2,p-1,p))
    a.append(q[:,3]);uv.append((.5,1.));profile.append(1.)
    v=np.stack(a,axis=1).reshape(-1,3).astype('f')
    idx=(np.arange(len(q),dtype='i')[:,None,None]*len(a)+np.array(ids,dtype='i')).reshape(-1,3)
    return v,idx,np.asarray(uv,dtype='f'),profile
