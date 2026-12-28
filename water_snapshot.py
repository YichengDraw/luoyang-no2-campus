"""Inspect the single 96 Hz fountain exposure without loading a Blender scene."""
import json, struct
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
def audit():
    plan=json.loads((ROOT/'manifest.json').read_text(encoding='utf-8'))['water']
    if len(plan['nozzles'])!=9 or plan['output_hz']!=96:
        raise ValueError('喷口数量或输出频率有误')
    with np.load(ROOT/plan['pond'],allow_pickle=False) as pool:
        surface,foam=pool['level'],pool['bubbles']
        if surface.ndim!=2 or foam.shape!=surface.shape or not np.isfinite(surface).all() or min(foam.shape)<2:
            raise ValueError('池面或微泡数据有误')
        print('喷泉快照',plan['step'],'采样频率',plan['output_hz'],'Hz  池面网格',surface.shape)
    nvertices=nfaces=ndrops=0
    for row in plan['nozzles']:
        mesh=ROOT/row['mesh']
        with mesh.open('rb') as f:
            n,m,narrow,tag=struct.unpack('<4I',f.read(16))
            if tag!=0x3132594c or narrow not in (0,1) or not n or not m:
                raise ValueError('网格标记或长度有误 '+row['mesh'])
            expected=16+n*6+m*(10 if narrow else 16)
            if mesh.stat().st_size!=expected:raise ValueError('网格长度不符 '+row['mesh'])
            f.seek(16+n*6)
            indices=np.empty((m,4),dtype='<i4')
            indices[:,0]=np.fromfile(f,dtype='<u4',count=m)
            indices[:,1:]=np.fromfile(f,dtype='<i2' if narrow else '<i4').reshape(m,3)
            np.cumsum(indices,axis=1,dtype=np.int32,out=indices)
            if indices.min()<0 or indices.max()>=n:raise ValueError('索引越界 '+row['mesh'])
        spray=ROOT/row['spray']
        droplets=np.fromfile(spray,dtype='<f4').reshape(-1,8)
        if not len(droplets) or spray.stat().st_size%32 or not np.isfinite(droplets).all() or droplets[:,6].min()<=0:
            raise ValueError('飞滴位置或半径有误 '+row['spray'])
        nvertices+=n;nfaces+=m;ndrops+=len(droplets)
    print('已核对池面、9 组喷流和飞滴',nvertices,'个喷流顶点',nfaces,'个四边面',ndrops,'个飞滴')
    return nvertices,nfaces,ndrops

if __name__=='__main__':audit()

