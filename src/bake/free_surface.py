"""Import a single optical exposure of the WCSPH and cosine-mode solves."""
import bpy,numpy as np,os
from math import sin,cos,pi
from pathlib import Path
E=os.environ
root=Path(E.get('LIQUID_PATH','cfd/meshes'))
ID='06 · 迎宾广场水景'
sites=np.array([(i*1.41,12.76+j*.986) for i in (-1,0,1) for j in (-1,0,1)])
phase=[8,20,28,12,32,24,0,4,16]
names=['high' if j==4 else 'medium' if j%2 else 'low' for j in range(9)]
def optics(pool=False):
    key='水 · 池面与微泡' if pool else '水 · 喷流与飞滴'
    m=bpy.data.materials.get(key)
    if m:return m
    m=bpy.data.materials.new(key);m.use_nodes=True
    g=m.node_tree
    bsdf=next(n for n in g.nodes if n.type=='BSDF_PRINCIPLED')
    out=next(n for n in g.nodes if n.type=='OUTPUT_MATERIAL')
    def N(t,x,y):
        a=g.nodes.new('ShaderNode'+t);a.location=(x,y);return a
    def link(a,b):g.links.new(a,b)
    bsdf.location=(-30,300)
    bsdf.inputs['Base Color'].default_value=(.984,.997,.999,1) if pool else (.979,.995,.999,1)
    bsdf.inputs['Transmission Weight'].default_value=1.
    bsdf.inputs['IOR'].default_value=1.333
    bsdf.inputs['Roughness'].default_value=float(E.get('WATER_ROUGH','.018' if pool else '.035'))
    if not pool:
        # Unresolved millimetre roughness from the aerated free surface.
        geom=N('NewGeometry',-820,140)
        noise=N('TexNoise',-623,209);noise.inputs['Scale'].default_value=228
        noise.inputs['Detail'].default_value=1.;noise.inputs['Roughness'].default_value=.38
        link(geom.outputs['Position'],noise.inputs['Vector'])
        bump=N('Bump',-305,111);bump.inputs['Distance'].default_value=.00014
        bump.inputs['Strength'].default_value=.25
        link(noise.outputs['Fac'],bump.inputs['Height'])
        link(bump.outputs[0],bsdf.inputs['Normal'])
    soft=N('BsdfDiffuse',136,-100);soft.inputs[0].default_value=(.805,.876,.91,1)
    soft.inputs['Roughness'].default_value=.46
    mist=N('MixShader',389,40)
    link(bsdf.outputs[0],mist.inputs[1]);link(soft.outputs[0],mist.inputs[2])
    if pool:
        density=N('Attribute',-431,-257);density.attribute_name='bubbles'
        scale=N('Math',-114,-234);scale.operation='MULTIPLY'
        scale.inputs[1].default_value=float(E.get('FOAM','.68'))
        link(density.outputs['Fac'],scale.inputs[0]);link(scale.outputs[0],mist.inputs[0])
    else:mist.inputs[0].default_value=float(E.get('AIR_MIX','.081'))
    # Shadow rays approximate transmitted energy without requiring a full
    # caustic solver for every building and every leaf in a panorama.
    rays=N('LightPath',130,593)
    pane=N('BsdfTransparent',359,370)
    pane.inputs[0].default_value=(.913,.952,.961,1) if pool else (.902,.936,.948,1)
    mix=N('MixShader',615,270)
    link(rays.outputs['Is Shadow Ray'],mix.inputs[0])
    link(mist.outputs[0],mix.inputs[1]);link(pane.outputs[0],mix.inputs[2])
    link(mix.outputs[0],out.inputs['Surface']);out.location=(888,307)
    return m
def replace(name,v,f,material,water=False):
    o=bpy.data.objects.get(name)
    if water and o and len(o.data.vertices)==len(v):
        o.data.vertices.foreach_set('co',np.ascontiguousarray(v,dtype='f').ravel())
        o.data.update()
        return o
    me=bpy.data.meshes.new(name)
    me.vertices.add(len(v));me.vertices.foreach_set('co',np.ascontiguousarray(v,dtype='f').ravel())
    me.loops.add(f.size);me.loops.foreach_set('vertex_index',np.ascontiguousarray(f,dtype='i').ravel())
    me.polygons.add(len(f));me.polygons.foreach_set('loop_start',np.arange(0,f.size,4,dtype='i'))
    me.polygons.foreach_set('use_smooth',np.ones(len(f),dtype='?'));me.materials.append(material)
    me.update(calc_edges=True)
    if not o:
        o=bpy.data.objects.new(name,me)
        bpy.data.collections[ID].objects.link(o)
    else:
        old=o.data;o.data=me
        if not old.users:bpy.data.meshes.remove(old)
    o['source']='DualSPHysics · WC2 / 2.5 mm / 96 fps' if not water else 'k tanh(kh) · 96 Hz'
    return o
def read(f):
    with Path(f).open('rb') as h:
        n,m,narrow,tag=map(int,np.fromfile(h,dtype='<u4',count=4))
        assert tag==0x3132594c
        v=np.fromfile(h,dtype='<u2',count=n*3).reshape(-1,3).astype('f')/40000.
        v[:,:2]-=.5
        b=np.empty((m,4),dtype='<i4')
        b[:,0]=np.fromfile(h,dtype='<u4',count=m)
        b[:,1:]=np.fromfile(h,dtype='<i2' if narrow else '<i4',count=m*3).reshape(m,3)
        np.cumsum(b,axis=1,dtype=np.int32,out=b)
        return v,b
def pond(f):
    with np.load(f,allow_pickle=False) as d:
        h=d['level'].astype('f')*1.e-6
        foam=d['bubbles'].astype('f')/255
    ny,nx=h.shape
    u,v=np.meshgrid(np.linspace(-3.035,3.035,nx,dtype='f'),np.linspace(10.545,14.975,ny,dtype='f'))
    v=np.stack((u,v,.0865+h),axis=-1).reshape(-1,3)
    idx=np.arange(nx*ny,dtype='i').reshape(ny,nx)[:-1,:-1]
    f=idx.reshape(-1,1)+np.array([[0,1,nx+1,nx]],dtype='i')
    ob=replace('水动力 · 反射池',v,f,optics(True),True)
    attr=ob.data.attributes.get('bubbles') or ob.data.attributes.new('bubbles','FLOAT','POINT')
    attr.data.foreach_set('value',foam.ravel())
    ob.data.update()
def clouds(f,j,xy,ratio=1.):
    name=f'水动力 · 细滴 {j+1:02d}'
    a=np.fromfile(f,dtype='<f4').reshape(-1,8)
    if not len(a):return
    v=a[:,:3].copy()
    v[:,:2]+=xy
    if ratio!=1.:
        v[:,2]=.0165+(v[:,2]-.0165)*ratio
    v[:,2]+=.070
    drop=bpy.data.objects.get(name)
    if drop is None:
        p=bpy.data.pointclouds.new(name)
        drop=bpy.data.objects.new(name,p);bpy.data.collections[ID].objects.link(drop)
        mat=bpy.data.materials.get('水 · 雾滴')
        if not mat:
            mat=optics().copy();mat.name='水 · 雾滴'
            for n in mat.node_tree.nodes:
                if n.type=='BSDF_PRINCIPLED':
                    n.inputs['Roughness'].default_value=.028
                if n.type=='MIX_SHADER' and not n.inputs[0].is_linked:
                    n.inputs[0].default_value=float(E.get('MIST_MIX','.154'))
                if n.type=='BUMP':n.inputs['Strength'].default_value=.0
        p.materials.append(mat)
    else:p=drop.data
    p.resize(len(v))
    def field(s,k,v):
        b=p.attributes.get(s) or p.attributes.new(s,k,'POINT')
        b.data.foreach_set('vector' if k=='FLOAT_VECTOR' else 'value',np.ascontiguousarray(v,dtype='f').ravel())
    field('position','FLOAT_VECTOR',v)
    field('radius','FLOAT',a[:,6])
    field('velocity','FLOAT_VECTOR',a[:,3:6])
    p.update_tag()
def refresh(t=0,step=None):
    level=E.get('CFD_LEVEL','study')
    if step is None:step=int(E.get('CFD_START','192'))+round(t*96)
    study=level=='study' or E.get('CFD_PREVIEW')=='1'
    levels=E.get('CFD_LODS',level).split(',')
    if len(levels)==1:levels*=9
    for k in ('水池 · 波面','水池 · 涌泉','水池 · 飞沫'):
        ob=bpy.data.objects.get(k)
        if ob:ob.hide_render=True;ob.hide_viewport=True
    surface=root/level/'pond'/f'{step:04d}.npz'
    if E.get('MESH_WAIT') and not surface.is_file():
        # Surface grids are committed atomically, after the droplet caches.
        import time
        deadline=time.monotonic()+float(E['MESH_WAIT'])
        print('Waiting for surface',step,flush=True)
        while not surface.exists() and time.monotonic()<deadline:time.sleep(6.)
    pond(surface)
    for j,xy in enumerate(sites):
        kind='medium' if study else names[j]
        tick=step+phase[j]
        p=root/levels[j]/kind/f'{tick:04d}.bin'
        v,f=read(p)
        if study and names[j]!='medium':
            # A framing preview until the other two inlet speeds are ready.
            ratio=(1.35 if names[j]=='high' else .63)/.82
            v[:,2]=v[:,2]+(ratio-1)*np.maximum(0.,v[:,2]-.065)
        angle=j*2.39996322973+.411
        a=cos(angle);b=sin(angle)
        v[:,:2]=v[:,:2]@np.array([[a,b],[-b,a]],dtype='f')+xy
        v[:,2]+=.070
        o=replace(f'水动力 · {j+1:02d}',v,f,optics())
        o['step']=tick;o['nozzle']=kind
        if E.get('CFD_SPRAY'):
            clouds(Path(E.get('CFD_SPRAY'))/str(j)/'sky'/f'{tick:04d}.drop',j,xy,
                   ratio if study and names[j]!='medium' else 1.)
    print('WCSPH surface',level,step,flush=True)
