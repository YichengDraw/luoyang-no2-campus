"""Inspect the wind field and trajectories, then rebuild all three fluid assets on CPU."""
from pathlib import Path
import gzip, json, shutil, struct, subprocess, sys
import numpy as np
root=Path(__file__).resolve().parent
src=root/'src'
out=root/'build/flow'
out.mkdir(exist_ok=True,parents=True)
def read(n):return gzip.decompress((root/'web/assets'/n).read_bytes())
def run(script,*args):
    subprocess.run([sys.executable,str(src/script),*map(str,args)],cwd=out,check=True)
def same(a,b):
    if gzip.decompress((out/a).read_bytes())!=read(b):raise ValueError('数据不一致 '+b)
    print('已核对解压数据',b,flush=True)
def air():
    data=read('air.gz')
    nx,ny,nz,count=struct.unpack_from('<4i',data)
    print('风场网格',nx,ny,nz,'方位数',count,flush=True)
    head=4*(9+nz);block=4*nx*ny*nz
    assert count in (8,16) and len(data)==head+count*block
    h=bytearray(data[:head]);struct.pack_into('<i',h,12,16)
    for j,i in enumerate(range(0,16,16//count)):
        (out/f'angle{i}.dat').write_bytes(h+data[head+j*block:head+(j+1)*block])
    run('weather/collect.py',count)
    same(f'air{count}.gz','air.gz')
def jets():
    data=read('hydro.gz')
    magic,groups,n,columns,hz,scale=struct.unpack_from('<6I',data)
    print('喷头分组',groups,'每组轨迹',n,'采样频率',hz,'Hz',flush=True)
    assert (magic,groups,columns,hz,scale)==(0x33544850,3,64,48,20000)
    # The first two columns hold metadata. The first spatial sample is absolute,
    # followed by signed second differences with int16 modular arithmetic.
    a=np.frombuffer(data,dtype='<i2',offset=24).reshape(groups,n,columns,3).copy()
    for _ in range(2):np.cumsum(a[:,:,2:],axis=2,dtype=np.int16,out=a[:,:,2:])
    files=[]
    rows=json.loads((root/'manifest.json').read_text(encoding='utf-8'))['flow']['banks']
    for k,raw,bank in zip(('low','medium','high'),rows,a):
        source=root/raw['source']
        if not np.array_equal(bank,np.load(source,allow_pickle=False)):raise ValueError('原始轨迹不符 '+source.name)
        print('已对照',source.name,'平均顶高',round(bank[:,0,2].mean()/scale,5),'米')
        name=k+'.npy'
        np.save(out/name,bank,allow_pickle=False)
        files.append(name)
    run('fluid/tracks.py',*files,'-o','hydro.gz')
    same('hydro.gz','hydro.gz')
def crowns():
    rows=json.loads((root/'cfd/crowns.json').read_text())
    dest=out/'impacts'
    for row in rows:
        tag=row['source']
        source=root/'cfd/impacts'/tag
        (dest/tag).mkdir(parents=True,exist_ok=True)
        shutil.copyfile(source.with_suffix('.txt'),(dest/tag).with_suffix('.log'))
        for p in source.glob('*.dat'):shutil.copyfile(p,dest/tag/p.name)
    print('水滴撞击剖面组',len(rows),flush=True)
    run('fluid/crowns.py',*(['--refined'] if len(rows)>7 else []))
    same('crown.gz','crown.gz')
if __name__=='__main__':
    from water_snapshot import audit
    air();jets();crowns();audit()
    print('输出目录', out)

