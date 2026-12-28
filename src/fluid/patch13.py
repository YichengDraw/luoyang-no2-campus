"""CUDA 13 SDK device-query compatibility only; run in DualSPHysics src/source."""
from pathlib import Path
p=Path('FunctionsCuda.cpp')
s=p.read_bytes()
s=s.replace(b'g.clockrate=deviceProp.clockRate;',b'int gpuAttr=0; cudaDeviceGetAttribute(&gpuAttr,cudaDevAttrClockRate,gid);g.clockrate=gpuAttr;')
s=s.replace(b'g.clockratemem=deviceProp.memoryClockRate;',b'cudaDeviceGetAttribute(&gpuAttr,cudaDevAttrMemoryClockRate,gid);g.clockratemem=gpuAttr;')
s=s.replace(b'g.overlap=deviceProp.deviceOverlap;',b'g.overlap=(deviceProp.asyncEngineCount>0);')
s=s.replace(b'g.limitrun=deviceProp.kernelExecTimeoutEnabled;',b'cudaDeviceGetAttribute(&gpuAttr,cudaDevAttrKernelExecTimeout,gid);g.limitrun=(gpuAttr!=0);')
p.write_bytes(s)
