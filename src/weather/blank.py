from pathlib import Path
import struct
p=Path('obstacles.bin')
dx=struct.unpack_from('<f',p.open('rb').read(16),12)[0]
x,y,z=round(384/dx/32)*32,round(96/dx),round(79/dx)
Path('blank.bin').write_bytes(struct.pack('<iii3f',x,y,z,dx,0,0)+bytes(x*y*z))
