from pathlib import Path
import struct,gzip,sys
n=int(sys.argv[1]);order=range(0,16,16//n)
def field(i):return Path(f'angle{i}.dat').read_bytes()
a=field(0)
nx,ny,nz,d=struct.unpack('<4i',a[:16])
h=4*(9+nz);block=4*nx*ny*nz
assert d==16
out=bytearray(a[:h]);out[12:16]=struct.pack('<i',n)
for i in order:
    data=field(i)
    assert data[:h]==a[:h] and len(data)==h+block
    out.extend(data[h:])
dst=Path(f'air{n}.gz')
dst.with_suffix('.part').write_bytes(gzip.compress(out,compresslevel=7,mtime=0))
dst.with_suffix('.part').replace(dst)
print('packed',n,'directions',dst.stat().st_size)
