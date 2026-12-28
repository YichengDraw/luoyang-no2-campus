"""Generate repeating material maps in linear dimensions from CC0 sampled material data.
The shared maps are neutral, actual colours are specified by the architectural palette."""
import cv2,numpy as np, json, math, re
from pathlib import Path
from PIL import Image
from scipy.ndimage import gaussian_filter
rng=np.random.default_rng(1955)
N=2048; f=np.float32
out=Path('maps');out.mkdir(exist_ok=True)
def noise(freq):
    a=rng.normal(size=(freq,freq)).astype(f)
    return cv2.resize(np.pad(a,2,mode='wrap'),(N+4*(N//freq),)*2,interpolation=cv2.INTER_CUBIC)[2*(N//freq):2*(N//freq)+N,2*(N//freq):2*(N//freq)+N]
def gray(im):
    return im.mean(2) if im.ndim==3 else im
def source(k,variant='Diffuse'):
    if k=='Grass004':
        a={'Diffuse':'Color','nor_gl':'NormalGL','Rough':'Roughness'}[variant]
        p=Path('assets')/k/(k+'_2K-JPG_'+a+'.jpg')
    else:p=Path('assets')/k/(variant+'.jpg')
    im=cv2.imread(str(p))
    return cv2.resize(im[:,:,::-1],(N,N)).astype(f)/255
def norm(m):return (m-m.mean())/max(m.std(),.0001)
def normal(z,gain=1):
    dx=np.roll(z,-1,axis=1)-np.roll(z,1,axis=1);dy=np.roll(z,-1,axis=0)-np.roll(z,1,axis=0)
    dr=np.stack([-dx*gain/2,dy*gain/2,np.ones_like(z)],axis=2);return dr/np.linalg.norm(dr,axis=2)[:,:,None]*.5+.5
def write(k,col,nm,r,baseline=.84):
    if col.ndim==2:col=np.repeat(col[:,:,None],3,axis=2)
    col=col*baseline
    # Tone around common multiplier so the same material tint survives both engines
    for suffix,q,a in [('',93,col),('_n',94,nm),('_r',84,r)]:
        if a is None:continue
        img=Image.fromarray(np.uint8(np.clip(a*255,0,255)))
        img.save(out/(k+suffix+'.jpg'),quality=q,subsampling=0 if suffix=='_n' else 2)
    print(k,'mean %.3f spread %.3f'%(col.mean(),col.std()),flush=True)
def samples(k,kind,contrast,bump=.5,chrom=.24):
    a=source(k)
    g=gray(a)
    ta=np.clip((a-g[:,:,None])*chrom,-.1,.1)
    low=noise(8)*.016+noise(32)*.008
    col=(1+norm(g)*contrast+low)[:,:,None]+ta
    nm=(source(k,'nor_gl')-.5)*np.array([bump,bump,1])+0.5
    r=.5+norm(gray(source(k,'Rough')))*.09
    write(kind,col,nm,r)
def tiles(kind,nx,ny,edge,variance,texture,texScale,bevel,offset):
    src=source(texture)
    g=norm(gray(src))
    y,x=np.indices((N,N),dtype=f);x/=N;y/=N
    y=y*ny;row=np.int32(y);x=x*nx+offset*(row%2)
    tile=rng.normal(size=(ny,nx)).astype(f)[row%ny,np.int32(x)%nx]
    dist=np.minimum((.5-np.abs((x%1)-.5))*N/nx,(.5-np.abs((y%1)-.5))*N/ny)
    d=dist+g*edge*.026+noise(512)*edge*.05
    joint=np.clip(d/(edge/2),0,1);h=np.clip(d/edge-.25,0,1)
    col=(1+g*texScale+tile*variance+noise(8)*.015)*(.71+.29*joint)
    z=h*bevel+g*texScale*2.4
    r=.48+noise(4)*.052+tile*.04+g*.045+(1-joint)*.32
    write(kind,col,normal(z),r)
def other():
    y,x=np.indices((N,N),dtype=f);x/=N;y/=N
    n=noise(32)*.08+noise(8)*.25+noise(1024)*.5+noise(2048)*.32
    a=norm(gray(source('wood_textured_concrete')));b=norm(gray(source('white_plaster_02')))
    stain=noise(8)*.017+noise(32)*.016
    form=np.minimum(np.abs(x%(.5)-.25),np.abs(y%(.5)-.25)) *N
    line=np.clip(1-form/2,0,1)
    pit=np.clip(-n-1.45,0,.8)
    write('concrete',1+stain+a*.051+b*.037+n*.024-line*.064-pit*.29,normal(a*.27+b*.083+n*.095-line*.34-pit*.72),.58+n*.09)
    write('plaster',1+b*.019+n*.017+stain*.52,normal(b*.13+n*.15),.5+n*.043)
    # Fine folded aluminium seams; the width of the rib is on the order of centimetres
    s=x*10%1
    u=np.clip((.075-np.minimum(s,1-s))*30,0,1)
    write('panel',1-.065*u+stain*.22+n*.008,normal(-u*6.6+n*.025),.48+n*.06)
    write('metal',1+n*.009+stain*.18,normal(n*.025),.46+stain*1.6+n*.035)
    write('steel',1+n*.016+stain*.33,normal(n*.077),.51+n*.052)
    flecks=rng.choice([.15,-.1,0],p=[.025,.037,.938],size=x.shape)
    write('rubber',1+n*.07+flecks,normal(n*.32+flecks),.54+n*.085)
    write('stone',1+n*.085+np.sign(n)*np.maximum(np.abs(n)-.76,0)*.12+stain,normal(n*.14),.53+n*.071)
    weave=.5*(np.sin(640*math.pi*x)*np.sin(512*math.pi*y))
    write('textile',1+n*.033+weave*.22+stain*.51,normal(weave*.94+n*.22),.62+n*.08)
    soil=gray(source('concrete_floor_02'))
    write('dirt',1+norm(soil)*.13+n*.11+stain,normal(soil*2+n*.23),.66+n*.1)
    for k,d in [('grass','Grass004'),('bark','chinese_hackberry_bark')]:
        p=source(d);avg=np.mean(p,axis=(0,1))
        write(k,1+(p-avg)*1.8+stain[:,:,None],source(d,'nor_gl'),gray(source(d,'Rough')))
    alpha=((np.floor(x*60)+np.floor(y*60))%2)
    hole=((x*60)%1-.5)**2+((y*60)%1-.5)**2
    Image.fromarray(np.uint8(np.clip((hole-.118)*65+.5,0,1)*255)).save(out/'perforation.png')
def sky():
    for name,k in [('day','kloofendal_43d_clear_puresky'),('rain','kloofendal_overcast_puresky'),('gold','qwantani_late_afternoon_puresky'),('blue','qwantani_dusk_2_puresky')]:
        a=cv2.imread('assets/'+k+'.hdr',-1)[:,:,::-1];g=gray(a);h,w=g.shape
        i,j=np.unravel_index(g.argmax(),g.shape)
        elevation=math.pi*(.5-i/h);azimuth=(.5-j/w)*math.tau
        safe=a*(np.minimum(g,10)/np.maximum(g,1e-5))[:,:,None]
        cv2.imwrite(str(out/(name+'.hdr')),safe[:,:,::-1])
        print(k,'elevation',math.degrees(elevation),'phi',math.degrees(azimuth),'sun power isolated',np.sum(np.maximum(g-10,0))*math.tau*math.pi*math.cos(elevation)/w/h)
        v=cv2.resize(safe,(2048,1024),interpolation=cv2.INTER_AREA)
        exposure=dict(day=1.72,rain=.52,gold=1.38,blue=.65)[name]
        v*=exposure;v=v/(.65+v)
        img=Image.fromarray(np.uint8((v**(1/2.2))*255))
        img.save(out/(name+'.jpg'),quality=94)
if __name__=='__main__':
    import sys
    if len(sys.argv)>1:sky();exit()
    sky()
    samples('white_maple_veneer','wood',.059,.62,.3)
    samples('clean_asphalt','asphalt',.051,.95,.1)
    samples('terrazzo_tiles','terrazzo',.079,.65,.27)
    tiles('paving',4,8,3.2,.045,'concrete_floor_02',.027,1.45,.5)
    tiles('tile',3,3,2.7,.018,'white_plaster_02',.012,.74,0)
    other()
