from materials import *
y,x=np.indices((N,N),dtype=f)/N
q=noise(16)*.02+noise(64)*.008+noise(128)*.004+noise(512)*.002
c=noise(4)*.53+noise(16)*.17+noise(128)*.08+noise(2048)*.21
upper=np.sin(2*math.pi*(x*3+y*2+2*q+noise(4)*.118))
lower=np.sin(2*math.pi*(x*2-y*2+q*4+noise(8)*.081))
vein=np.clip((.22-np.abs(upper))/.21,0,1)*np.clip(c+noise(8)*.45+.27,0,1)+np.clip((.23-np.abs(lower))/.18,0,1)*np.clip(-c+noise(16)*.30+.08,0,1)
col=(1+c[:,:,None]*np.array([.11,.18,.23]))*(1-np.minimum(1,vein[:,:,None])*np.array([.73,.54,.36]))
write('boulder',col,normal(c*.16-vein*.29),.53+c*.09)
