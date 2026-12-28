"""Mapzen Terrarium. Radial mesh for distant terrain viewed from the campus.
Distances compressed logarithmically after 740 m. Height angles, including the
horizon between samples, referenced to the mean elevation of the campus.
"""
import os,struct,zlib
os.environ['TERRAIN_Z']='12'
from terrain import sample,math,L,np,Path
from scipy.ndimage import gaussian_filter1d
# Preserve the skyline in each fan while suppressing subpixel noise.
angles=1280
levels=57
alpha=np.arange(angles)*math.tau/angles
sin,cos=np.sin(alpha)[None,:],np.cos(alpha)[None,:]
base=np.median(sample(*np.meshgrid(np.arange(-95,96,19),np.arange(0,270,19))))
bound=np.geomspace(741.,28410.,levels+1)
display=np.linspace(740.,3320.,levels)
out=[]
for i,(s,t,d) in enumerate(zip(bound,bound[1:],display)):
    r=np.linspace(s,t,max(3,int((t-s)/(L/512))))[:,None]
    h=sample(r*cos,r*sin)-base-r*r/12742000
    a=h/r
    value=a.max(axis=0)*.65+a.mean(axis=0)*.35
    elev=gaussian_filter1d(value, max(.45,min(1.7,1800/s)),mode='wrap')
    if i<4:elev*=.2+.2*i
    out.append(np.int16(np.rint(elev*d*100)))
print('relief',round(float(base),1),len(out),len(alpha),'degrees',np.rad2deg(np.max(np.array(out)*.01/display[:,None],axis=0)).round(2)[::80])
b=struct.pack('<HHff',levels,angles,display[0],display[-1])+np.array(out,dtype='<i2').tobytes()
Path('src/model/relief.bin').write_bytes(zlib.compress(b,9))
