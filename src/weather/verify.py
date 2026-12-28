"""Decode the portable lookup volume, check a vertical profile and show flow at model heights."""
import numpy as np,gzip,struct,sys,cv2,math
def read(file):
    with gzip.open(file,'rb') as f:
        x,y,z,n,dx,x0,y0,q,t=struct.unpack('<4i5f',f.read(36))
        h=struct.unpack('<%df'%z,f.read(4*z))
        a=np.frombuffer(f.read(),dtype='u1').reshape(n,4,z,y,x)
        a=np.moveaxis(np.cumsum(a,axis=4,dtype='u1').view('i1'),1,-1)/np.array([q,q,q,t],'f')
        return a,h,x0,y0,dx
if __name__=='__main__':
    a,h,x0,y0,dx=read(sys.argv[1])
    idx=int(sys.argv[3]) if len(sys.argv)>=4 else 0
    n=len(a);a=a[idx];m=np.linalg.norm(a[...,:3],axis=-1)
    print('Direction',360*idx/n,'mean/min/max speeds by slice',np.mean(m,axis=(1,2)).round(3),m.min(),m.max())
    print('outdoor points ratio at air levels')
    for p in [(0,12.76),(0,-11),(76,220),(108,280),(-78,198),(-101,37),(106,12),(-119,335),(175,284)]:
        i,j=round((p[0]-x0)/dx),round((p[1]-y0)/dx)
        print('%4.0f %4.0f'%p,m[:,j,i].round(2))
    all=[]
    for k in [1,4,6]:
        r=cv2.applyColorMap(np.minimum(m[k]*178,255).astype('u1'),cv2.COLORMAP_TURBO)
        r[m[k]<.009]=[32,32,32]
        d=2; r=cv2.resize(r,None,fx=d,fy=d,interpolation=cv2.INTER_NEAREST)
        for j in range(4,a.shape[1]-3,7):
            for i in range(5,a.shape[2]-3,7):
                v=a[k,j,i,:2]
                if np.linalg.norm(v)<.07:continue
                end=tuple(np.rint((i*d,j*d)+v*d*4.6).astype(int))
                cv2.arrowedLine(r,(i*d,j*d),end,(255,255,255),1,cv2.LINE_AA,tipLength=.3)
        all.append(r[::-1])
    cv2.imwrite(sys.argv[2],np.hstack(all))
