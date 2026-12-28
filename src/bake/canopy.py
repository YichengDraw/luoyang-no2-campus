"""Leaf surfaces, local blade coordinates and instanced bark for the film."""
import bpy
import numpy as np
from math import pi

GRASS=('sedge','border','tuft','grassd','grassfield')

def geometry(spec,v,n,c,m,smooth):
    """Keep existing stems, leaf bases, terminal points and plant origins.
    Smooth leaf outlines between these samples, with a midrib at the fold."""
    branches=int(np.sum(m==0))
    first=1+int(c[:4*branches].max()) if branches else 0
    seed=12731+sum(ord(k) for k in spec)
    rng=np.random.default_rng(seed)
    grass=spec in GRASS
    if grass:
        from sward import contour
        v,ids,blade,profile=contour(spec,v)
        c=ids.ravel();m=np.repeat(m[::2],len(profile)-2)
        n=np.full(len(m),3,dtype='i')
        smooth=np.ones_like(m,dtype='?')
    elif spec=='locust':
        # The two gate trees have fourteen samples per leaflet.
        profile=[0.];uv=[(.5,0.)]
        for t in (.215,.446,.709,.86):
            profile.extend((t,)*3); w=.49*np.sin(pi*t)**.583
            uv.extend(((.5+w,t),(.5,t),(.5-w,t)))
        profile.append(1.);uv.append((.5,1.))
        blade=np.array(uv,dtype='f')
        smooth[branches:]=True
    else:
        q=v[first:].reshape(-1,5,3)
        base,tip=q[:,0],q[:,2]
        old=(q[:,1]+q[:,3])*.5
        delta=old-(base*.59+tip*.41)
        across=(q[:,1]-q[:,3])*.5
        roll=(q[:,4]-old)
        # Slight individual asymmetry and a downturned tip. Wind follows
        # the same longitudinal coordinate on both halves of a blade.
        bias=rng.uniform(-.098,.098,(len(q),1)).astype('f')
        radial=rng.uniform(.85,1.045,(len(q),1)).astype('f')
        def sample(t):
            p=base*(1.-t)+tip*t+delta*(t*(1-t)/.2419)
            w=(np.sin(pi*t)**.706)*(1.09-.274*t)
            return p,across*w*radial,w
        a,x,u=sample(.22); b,y,w=sample(.457); d,z,r=sample(.769)
        ring=(base,a+x*(1.+bias),b+y*(1.+bias),d+z*(1.-bias),tip,
              d-z*(1.+bias),b-y*(1.-bias),a-x*(1.-bias),b+roll*.47)
        profile=[0.,.22,.457,.769,1.,.769,.457,.22,.457]
        blade=np.array([(.5+x*.47,t) for x,t in zip((0.,u,w,r,0.,-r,-w,-u,0.),profile)],dtype='f')
        leafverts=np.stack(ring,axis=1).reshape(-1,3).astype('f')
        tri=np.array([((j+1)%8,j,8) for j in range(8)],dtype='i')
        faces=(np.arange(len(q),dtype='i')[:,None,None]*9+tri+first).ravel()
        v=np.concatenate((v[:first],leafverts))
        c=np.concatenate((c[:branches*4],faces))
        m=np.concatenate((m[:branches],np.repeat(m[branches::4],8)))
        n=np.concatenate((n[:branches],np.full(len(q)*8,3,dtype='i')))
        smooth=np.ones_like(m,dtype='?')
    count=(len(v)-first)//len(profile)
    # Store variation at the plant, branch and individual blade scales.
    uv=np.empty((len(v),2),'f')
    age=np.ones(len(v),'f')
    u=uv[first:].reshape(count,len(profile),2)
    u[:]=blade[None,:,:]*.99+.005
    flipped=rng.random(count)<.5
    u[flipped,:,0]=1.-u[flipped,:,0]
    roots=v[first::len(profile)]
    x,y,z=roots.T
    if grass:
        cloud=.136*np.sin(x*6.21+y*2.47)+.081*np.cos(y*13.61-x*5.23)
        t=np.array(profile,dtype='f')
        mult=.418+.813*t**.704
    else:
        cloud=.112*np.sin(x*4.36+y*2.92+1.4*z)+.073*np.cos(y*3.89-z*3.27)
        mult=.827+.277*np.array(profile,dtype='f')
    dye=(1.+cloud+rng.normal(0,.08,count)).clip(.608,1.35).astype('f')
    age[first:]=(dye[:,None]*mult[None,:]).ravel()
    uv[:first,0]=v[:first,0]+v[:first,1]*.731
    uv[:first,1]=v[:first,2]
    loops=uv[c]
    if branches:
        trunk=v[c[:branches*4]].reshape(-1,4,3)
        a=np.arctan2(trunk[:,:,1],trunk[:,:,0])
        k=np.mean(trunk[:,:,0]**2+trunk[:,:,1]**2,axis=1)<.042
        loops[:branches*4,0].reshape(-1,4)[k]=np.unwrap(a[k],axis=1)*.218
    return v,n,c,m,smooth,loops,age,first,profile

def atlas(grass):
    """Leaf pigment, veins, edge chlorosis and fine longitudinal fibres.
    A small packed, linear RGB lookup is shared by all four plant shades."""
    name='植物 · 草叶' if grass else '植物 · 叶脉'
    im=bpy.data.images.get(name)
    if im:return im
    W,H=128 if grass else 256,320
    u=(np.arange(W,dtype='f')+.5)[None,:]/W*2.-1.
    v=(np.arange(H,dtype='f')+.5)[:,None]/H
    rng=np.random.default_rng(66412 if grass else 14810)
    speckle=rng.normal(0,.022,(H,W))
    if grass:
        f=u*.5+.5+.009*np.sin(11.*v)
        fib=.047*np.sin(53.*f)+.03*np.cos(135.*f)+.021*np.cos(223.*f)
        dry=.235*v**7+.12*np.maximum(0.,abs(u)-.8)*5.
        green=1.+fib+speckle
        channels=(green+dry*.81,green-dry*.19,green-dry*.42)
    else:
        d=abs(u+.019*np.sin(v*10.4))
        mid=np.exp(-(d/(.027*(1.09-v)+.016))**2)
        angle=v*8.27-1.11*d-.61*d*d+.14*np.sin(v*7.)+.195*np.sign(u)
        sec=np.exp(-((angle-np.rint(angle))/(.038+.043*(1.-d)))**2)*np.clip(1.1-d,0,1)
        tertiary=.023*np.sin(24.61*angle+22.*d)+.016*np.cos(d*31.+angle*37.)
        veins=.416*mid+.29*sec+tertiary
        edge=np.abs(u)/np.maximum(.1,np.sin(pi*v)**.64)
        glow=np.clip((edge-.71)*4.,0,1)
        base=1.+speckle+.065*np.sin(u*8.67+v*9.44)+.041*np.cos(v*15.73+u*15.)
        channels=(base+veins+.188*glow,base+.613*veins+.079*glow,base-.153*veins-.079*glow)
    buf=np.ones((H,W,4),'f')
    for i,k in enumerate(channels):buf[:,:,i]=np.clip(k*.604,0.,1.)
    im=bpy.data.images.new(name,width=W,height=H,alpha=False,float_buffer=False,is_data=True)
    im.pixels.foreach_set(buf.ravel());im.update();im.pack()
    return im

def leaf_nodes(graph,p,trans,c,grass):
    g=graph
    def n(kind,x,y):
        q=g.nodes.new('ShaderNode'+kind);q.location=(x,y)
        return q
    def con(a,b):g.links.new(a,b)
    uv=n('UVMap',-1520,473)
    shade=n('TexImage',-1316,491);shade.image=atlas(grass)
    shade.extension='EXTEND';con(uv.outputs[0],shade.inputs[0])
    pigment=n('Attribute',-1261,137);pigment.attribute_name='leafTint'
    gain=n('VectorMath',-846,370);gain.operation='SCALE'
    con(shade.outputs[0],gain.inputs[0]);con(pigment.outputs['Fac'],gain.inputs['Scale'])
    surf=p.inputs['Base Color']
    coat=n('VectorMath',-820,91);coat.operation='MULTIPLY'
    if surf.is_linked:con(surf.links[0].from_socket,coat.inputs[0])
    else:coat.inputs[0].default_value=c[:3]
    con(gain.outputs[0],coat.inputs[1])
    tint=n('VectorMath',-552,164);tint.operation='MULTIPLY'
    tint.inputs[1].default_value=(1.706,1.784,1.739) if grass else (1.94,1.90,1.84)
    if c[0]>1.3*c[1]:
        tint.inputs[1].default_value=(2.517,2.21,2.09)
    con(coat.outputs[0],tint.inputs[0]);con(tint.outputs[0],surf)
    thin=n('VectorMath',-555,461);thin.operation='MULTIPLY'
    thin.inputs[1].default_value=(2.88,3.11,2.097) if grass else (3.71,3.45,2.241)
    con(coat.outputs[0],thin.inputs[0]);con(thin.outputs[0],trans.inputs[0])
    p.inputs['Specular IOR Level'].default_value=.36
    p.inputs['Roughness'].default_value=.632 if grass else .568

def bark(source):
    m=bpy.data.materials.get('树干 · 纵裂树皮')
    if m:return m
    m=source.copy();m.name='树干 · 纵裂树皮'
    g=m.node_tree
    p=next(n for n in g.nodes if n.type=='BSDF_PRINCIPLED')
    def n(kind,x,y):
        q=g.nodes.new('ShaderNode'+kind);q.location=(x,y)
        return q
    def con(a,b):g.links.new(a,b)
    co=n('TexCoord',-1410,1468)
    scale=n('VectorMath',-1208,1468);scale.operation='MULTIPLY'
    scale.inputs[1].default_value=(49.8,49.8,6.73)
    con(co.outputs['Object'],scale.inputs[0])
    noise=n('TexNoise',-942,1468)
    con(scale.outputs[0],noise.inputs[0])
    for key,value in [('Scale',1.73),('Roughness',.681),('Detail',5.1),('Distortion',.283)]:
        noise.inputs[key].default_value=value
    sc=n('ValToRGB',-715,1473)
    con(noise.outputs['Fac'],sc.inputs[0])
    ramp=sc.color_ramp
    ramp.elements[0].position=.302;ramp.elements[0].color=(.297,.284,.263,1.)
    ramp.elements[1].position=.692;ramp.elements[1].color=(1.215,1.326,1.452,1.)
    low=ramp.elements.new(.431);low.color=(.619,.616,.595,1.)
    hi=ramp.elements.new(.474);hi.color=(.843,.917,1.036,1.)
    surf=p.inputs['Base Color']
    base=n('MixRGB',-288,1242);base.blend_type='MULTIPLY'
    base.inputs[0].default_value=1.
    if surf.is_linked:con(surf.links[0].from_socket,base.inputs[1])
    else:base.inputs[1].default_value=surf.default_value
    con(sc.outputs[0],base.inputs[2]);con(base.outputs[0],surf)
    norm=p.inputs['Normal'];b=n('Bump',-205,790)
    b.inputs['Strength'].default_value=.37;b.inputs['Distance'].default_value=.0039
    if norm.is_linked:con(norm.links[0].from_socket,b.inputs['Normal'])
    con(sc.outputs[0],b.inputs['Height']);con(b.outputs[0],norm)
    return m
