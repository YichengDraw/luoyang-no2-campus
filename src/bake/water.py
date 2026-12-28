"""Campus fountain. Real surface geometry for the reflected scene.
Ballistic droplets travel independently of the central turbulent jets.
"""
import bpy,os
import numpy as np
from math import pi
from functools import lru_cache

jets=np.array([(x,y,.135,h) for i,x in enumerate((-1.41,0,1.41)) for j,y in enumerate((11.774,12.76,13.746))
    for h in (1.35 if i==j==1 else .82 if (i+j)%2 else .63,)])
R=np.random.default_rng(1891)
phase=np.arange(9)*1.863
def material(name,kind):
    m=bpy.data.materials.get(name)
    if m:return m
    m=bpy.data.materials.new(name);m.use_nodes=True;g=m.node_tree
    p=next(n for n in g.nodes if n.type=='BSDF_PRINCIPLED')
    p.inputs['IOR'].default_value=1.333
    p.inputs['Base Color'].default_value=(.78,.899,.941,1) if kind==0 else (.778,.882,.946,1)
    p.inputs['Roughness'].default_value=[.069,.078,.115][kind]
    p.inputs['Transmission Weight'].default_value=[.94,.81,.61][kind]
    p.inputs['Coat Weight'].default_value=[.085,.265,.32][kind]
    p.inputs['Coat Roughness'].default_value=.026
    if kind>=1:
        p.inputs['Emission Color'].default_value=(.75,.86,.94,1)
        p.inputs['Emission Strength'].default_value=.065 if kind==1 else .112
    return m

def obj(parent,name,v,faces,mat):
    if name in bpy.data.objects:return bpy.data.objects[name]
    me=bpy.data.meshes.new(name);me.from_pydata(v.reshape(-1,3).tolist(),[],faces.tolist());me.materials.append(mat)
    me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),np.bool_))
    me.update();o=bpy.data.objects.new(name,me);parent.objects.link(o)
    return o

def mutate(o,xyz):
    o.data.vertices.foreach_set('co',np.ascontiguousarray(xyz,dtype='f').ravel())
    o.data.update()
@lru_cache(maxsize=1)
def grid():
    nx,ny=330,240
    x,y=np.meshgrid(np.linspace(-3.034,3.034,nx),np.linspace(10.546,14.974,ny))
    q=np.arange(nx*ny).reshape(ny,nx)[:-1,:-1].reshape(-1,1)
    faces=q+np.array([[0,1,nx+1,nx]])
    x=x.ravel();y=y.ravel()
    d=np.hypot(x[:,None]-jets[None,:,0],y[:,None]-jets[None,:,1])
    fac=np.exp(-d*3.12)*.00318
    phase=d*66+np.arange(9)*.879
    return x,y,fac,phase,faces
def surface(t,parent=None):
    x,y,fac,ph,f=grid()
    z=np.sum((np.cos(ph-10.42*t)+.68*np.sin(ph*.51-6.94*t)+.23*np.sin(ph*2.03-13.47*t))*fac,axis=1)
    z+=.000453*np.sin(x*14.12+y*6.3+t*4.34)*np.sin(y*29.77-4.63*t)
    v=np.stack((x,y,.0865+z),axis=1)
    if parent:return obj(parent,'水池 · 波面',v,f,material('水 · 波光',0))
    mutate(bpy.data.objects['水池 · 波面'],v)
@lru_cache(maxsize=1)
def tubes():
    n,k=70,13
    u=np.linspace(0.,1.,n)[None,:,None];a=np.arange(k)[None,None,:]*(2*pi/k)
    p=phase[:,None,None];h=jets[:,3,None,None]
    idx=np.arange(9*n*k).reshape(9,n,k)[:,:-1,:]
    nx=np.roll(idx,-1,axis=2)
    f=np.stack((idx,nx,nx+k,idx+k),axis=3).reshape(-1,4)
    return u,a,p,h,f
def columns(t,parent=None):
    u,a,p,h,f=tubes()
    z=h*(.932+.047*np.sin(p+5.4*t)+.027*np.sin(p*3.2+3.1*t))*u
    r=(.017+.017*u*u+.031*u**12)*np.sqrt(np.maximum(0.,1.-u**34))
    r=r*(1+(.06+.22*u)*(np.sin(39*u+3*a-12*t+p)+np.sin(76*u-2*a-19*t+p)))
    x=r*np.cos(a)+jets[:,0,None,None]+u**1.54*(.015*np.cos(u*13+3*p-7*t)+.007*np.sin(45*u+6*p-18*t))
    y=r*np.sin(a)+jets[:,1,None,None]+u**1.65*(.013*np.sin(u*8+2*p-5*t)+.006*np.cos(39*u-23*t+8*p))
    v=np.stack((x,y,.133+z+.012*np.sin(3*a+11*t+p)*u**8),axis=-1)
    if parent:return obj(parent,'水池 · 涌泉',v,f,material('水 · 涌流',1))
    mutate(bpy.data.objects['水池 · 涌泉'],v)

@lru_cache(maxsize=1)
def patterns():
    # Shape-preserving lobes and aerated spray. Dense where jets break up.
    count=237;R=np.random.default_rng(7264);n=count*9
    i=np.repeat(np.arange(9),count)
    h=jets[i,3]
    lobe=R.random(n)
    foam=lobe<.28
    guide=lobe>.842
    amp=R.uniform(.64,1.081,n)*h
    amp[foam]=R.uniform(.012,.131,foam.sum())
    amp[guide]=R.uniform(.88,1.067,guide.sum())*h[guide]
    r=R.uniform(.0022,.0093,n)
    r[guide]*=1.47
    speed=np.sqrt(2*9.80665*amp)
    span=(speed+np.sqrt(speed*speed+2*9.80665*.047))/9.80665
    radius=R.uniform(.013,.249,n)*np.clip(h,.52,1.34)**.55
    radius[guide]*=.47;radius[foam]=R.uniform(.111,.345,foam.sum())
    theta=R.uniform(0.,2*pi,n)
    offs=R.random(n)
    vertices=np.array([(0,0,1),(0,0,-1),(.851,0,.392),(0,.851,.392),(-.851,0,.392),(0,-.851,.392),
                        (.851,0,-.392),(0,.851,-.392),(-.851,0,-.392),(0,-.851,-.392)])
    faces=[]
    for j in range(4):
        a=2+j;b=2+(j+1)%4
        faces.extend([(a,b,0),(a+4,1,b+4),(a+4,b+4,a),(b+4,b,a)])
    f=(np.array(faces)[None,:,:]+10*np.arange(n)[:,None,None]).reshape(-1,3)
    return i,foam,guide,speed,span,radius,theta,offs,r,vertices,f
def drops(t,parent=None):
    i,foam,g,speed,span,radius,a,offs,r,vertices,f=patterns()
    u=(offs+t/span)%1
    dt=u*span
    z=.135+speed*dt-4.903325*dt*dt
    vel=speed-9.80665*dt
    spread=(.077+u**1.49)*radius
    spread[foam]=radius[foam]*(.63+.62*u[foam])
    x=jets[i,0]+np.cos(a)*spread+.028*dt**2
    y=jets[i,1]+np.sin(a)*spread-.017*dt**2
    pos=np.stack((x,y,z),axis=1)
    size=r*(.76+.31*np.sin(3.14*u))
    scale=np.stack((size,size,size*(1+np.abs(vel)*.71)),axis=1)
    v=pos[:,None,:]+scale[:,None,:]*vertices[None,:,:]
    if parent:return obj(parent,'水池 · 飞沫',v,f,material('水 · 飞沫',2))
    mutate(bpy.data.objects['水池 · 飞沫'],v)

def install(sc):
    if '水池 · 飞沫' in bpy.data.objects:
        if os.getenv('CFD')=='1':
            import free_surface
            free_surface.refresh()
        return
    c=bpy.data.collections.new('06 · 迎宾广场水景')
    sc.collection.children.link(c)
    for o in sc.objects:
        if o.name.split('.')[0]=='jetSpray':
            o.hide_render=True;o.hide_viewport=True
    # The realtime film is replaced by a displaced water interface in Cycles.
    m=bpy.data.materials.get('poolwater')
    if m:
        g=m.node_tree
        p=g.nodes.new('ShaderNodeBsdfTransparent')
        out=next(n for n in g.nodes if n.type=='OUTPUT_MATERIAL')
        g.links.new(p.outputs[0],out.inputs['Surface'])
    surface(.42,c);columns(.42,c);drops(.42,c)
    if os.getenv('CFD')=='1':
        import free_surface
        free_surface.refresh()
def update(t):
    if os.getenv('CFD')=='1':
        import free_surface
        free_surface.refresh(t);return
    if '水池 · 飞沫' not in bpy.data.objects:return
    surface(t);columns(t);drops(t)
