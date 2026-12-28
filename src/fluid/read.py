"""Read the flat particle arrays for NumPy without serialising ASCII tables.
DualSPHysics 6 BI4 format. Works for one file per simulation output frame.
"""
import struct,sys,time
from pathlib import Path
import numpy as np
def arrays(file):
    raw=Path(file).read_bytes()
    head=0
    m={}
    while True:
        head=raw.find(b'\nARRAY',head)
        if head<0:break
        length=struct.unpack_from('<I',raw,head+6)[0]
        p=head+10
        name=raw[p:p+length].decode('ascii')
        col,typ,n,total=struct.unpack_from('<4I',raw,p+length);head=p+length+16
        if n:
            assert head+total<=len(raw)
            if name in ('Idp','Pos','Posd','Vel','Rhop'):
                f={'Idp':'<u4','Posd':'<f8'}.get(name,'<f4')
                arr=np.frombuffer(raw,dtype=f,count=total//np.dtype(f).itemsize,offset=head)
                m[name]=arr if arr.size==n else arr.reshape(n,-1)
        head+=total
    return m
def particles(f):
    columns=arrays(f)
    return columns['Idp'],columns.get('Pos',columns.get('Posd')),columns['Vel'],columns['Rhop']
def summarize(f):
    idx,x,v,rho=particles(f)
    flow=x[:,2]>.069
    a=x[flow];u=v[flow];r=rho[flow]
    if len(a):
        j=a[:,2]>.23
        radius=np.linalg.norm(a[j,:2],axis=1)
        ext=np.percentile(radius,[50,90,99,100]) if len(radius) else np.zeros(4)
        print(f.name,len(rho),len(a),'z',np.round(np.percentile(a[:,2],[98,99.97,100]),4),'radius',np.round(ext,4),'rho',np.round(np.percentile(r,[1,50,99]),2),'vpeak',round(float(np.linalg.norm(u,axis=1).max()),3))
    else:print(f.name,len(rho),'no spray')
if __name__=='__main__':
    files=[]
    for d in sys.argv[1:]:
        p=Path(d)
        if p.is_file():files.append(p)
        else:files.extend(sorted(p.rglob('Part_*.bi4')))
    for i in np.linspace(0,len(files)-1,min(8,len(files))).astype(int):summarize(files[i])
