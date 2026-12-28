"""Construct a self-contained editable Blender scene from the campus catalogue."""
import bpy,sys,os,math,time,mathutils,random,pickle,json
from pathlib import Path
import numpy as np
from mathutils import Vector, Euler, Matrix
from math import pi,sin,cos,atan2,radians
START=time.time()
def log(*a):print('LY2',round(time.time()-START,2),*a,flush=True)
base=Path.cwd();root=base/os.getenv('PROD','dist');maps=base/'maps'
sys.path.insert(0,str(base/'src/bake'))
E=os.environ
def flag(k):return bool(int(E.get(k,0)))
def rgb(h):
    h=h.strip('#')
    if len(h)==3:h=''.join(i+i for i in h)
    return tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 for i in [0,2,4])+(1.,)
def obj(name,data,coll):
    ob=bpy.data.objects.new(name,data);coll.objects.link(ob);return ob
def collection(name,parent=None):
    co=bpy.data.collections.new(name)
    if parent:parent.children.link(co)
    return co
def vec3(x):return tuple(x)[:3]
def node(graph,ntype,x,y,name=''):
    n=graph.nodes.new('ShaderNode'+ntype);n.location=(x,y)
    if name:n.label=name
    return n
def wire(g,a,b):g.links.new(a,b)
def loaded(path,colors='sRGB'):
    img=bpy.data.images.load(str(path.resolve()),check_existing=True)
    if img.colorspace_settings.name!=colors:img.colorspace_settings.name=colors
    return img
def texture(g,path,px,py,uv=None,colors='sRGB'):
    im=node(g,'TexImage',px,py)
    im.image=loaded(path,colors)
    if uv is not None:wire(g,uv,im.inputs[0])
    return im
def mult(g,src,at,v,x,y):
    n=node(g,'Math',x,y);n.operation='MULTIPLY';n.inputs[1].default_value=v
    wire(g,src,n.inputs[0]);wire(g,n.outputs[0],at)
def make_mat(k,t):
    hex,roughness,metal,kind,scale,emit,alpha=t
    col=rgb(hex)
    m=bpy.data.materials.new(k);m.use_nodes=True
    g=m.node_tree;g.nodes.clear()
    p=node(g,'BsdfPrincipled',340,10)
    out=node(g,'OutputMaterial',960,10)
    p.inputs['Base Color'].default_value=col;p.inputs['Roughness'].default_value=roughness;p.inputs['Metallic'].default_value=metal
    p.inputs['IOR'].default_value=1.47
    if k.startswith('ath_turf_') and kind=='grass':
        p.inputs['Specular IOR Level'].default_value=.04;p.inputs['IOR'].default_value=1.12
    m.diffuse_color=col;m.metallic=metal;m.roughness=roughness
    if k=='d_boulder':kind='boulder';scale=4.8
    if k=='panel':kind='panel';scale=.63
    if k=='gateBollard':kind='granite';scale=1.72
    if k in ('gateStone','gateScript'):kind='stone' if k=='gateStone' else 'steel'
    if kind in ('plain','glass','labels'):pass
    elif (maps/(kind+'.jpg')).exists():
        uv=node(g,'UVMap',-1070,65)
        tiler=node(g,'VectorMath',-865,65);tiler.operation='SCALE'
        wire(g,uv.outputs[0],tiler.inputs[0]);tiler.inputs['Scale'].default_value=1./scale
        tx=texture(g,maps/(kind+'.jpg'),-620,330,tiler.outputs[0],'Non-Color')
        mix=node(g,'MixRGB',-217,306);mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1.
        mix.inputs[2].default_value=tuple(i*1.181 for i in col[:3])+(1.,)
        wire(g,tx.outputs[0],mix.inputs[1])
        if kind in ('paving','asphalt','grass','concrete','plaster') or k in ('roof','gateStone'):
            # Break repeating surface patches without changing world-space tile size.
            broad=node(g,'VectorMath',-856,646);broad.operation='SCALE'
            broad.inputs['Scale'].default_value=1./(19.27 if kind in ('paving','asphalt','grass') else 9.831)
            wire(g,uv.outputs[0],broad.inputs[0])
            spots=texture(g,maps/'variety.jpg',-634,746,broad.outputs[0],'Non-Color')
            wid={'asphalt':1.024,'paving':.614,'grass':.832,'concrete':.576,'plaster':.30}.get(kind,.52)
            value=node(g,'Math',-390,768);value.operation='MULTIPLY_ADD'
            value.inputs[1].default_value=wid;value.inputs[2].default_value=1.-.506*wid
            wire(g,spots.outputs[0],value.inputs[0])
            dirt=node(g,'MixRGB',56,551);dirt.blend_type='MULTIPLY';dirt.inputs[0].default_value=1
            wire(g,value.outputs[0],dirt.inputs[2]);wire(g,mix.outputs[0],dirt.inputs[1]);wire(g,dirt.outputs[0],p.inputs['Base Color'])
        else:wire(g,mix.outputs[0],p.inputs['Base Color'])
        nm=texture(g,maps/(kind+'_n.jpg'),-620,-285,tiler.outputs[0],'Non-Color')
        normal=node(g,'NormalMap',-220,-325);wire(g,nm.outputs[0],normal.inputs['Color'])
        normal.inputs['Strength'].default_value={'grass':.95,'boulder':.6,'panel':.38,'concrete':.72,'plaster':.28,'metal':.22,'stone':.56,'wood':.45}.get(kind,.68)
        wire(g,normal.outputs[0],p.inputs['Normal'])
        r=texture(g,maps/(kind+'_r.jpg'),-620,18,tiler.outputs[0],'Non-Color')
        mult(g,r.outputs[0],p.inputs['Roughness'],roughness*1.87,-212,45)
    if k in ('asphalt','lawn','tuftShade'):
        import verge
        surface=p.inputs['Base Color']
        verge.modulate(g,p,'gate_apron' if k=='asphalt' else 'gate_lawn',surface.links[0].from_socket if surface.is_linked else None,wire,node,texture)
    import exposure
    exposure.runoff(k,g,p,node,wire)
    import ballgrain
    ballgrain.brush(k,g,p,node,wire)
    shaded=p.outputs[0]
    if kind=='glass' and alpha<.995:
        if k in ('glass','tint','gateGlass','te-glass'):exposure.glazing(g,p,node,wire)
        # Thin architectural glazing. Reflection is Fresnel-weighted, transmissions
        # are kept straight through for distant windows and multiple curtain walls.
        transp=node(g,'BsdfTransparent',320,490)
        transp.inputs[0].default_value=tuple(1-alpha*(1-q)*.74 for q in col[:3])+(1.,)
        # Parallel thin window panes: the two surfaces are seen through
        # straight rays. The exit interface therefore sees the same external
        # angle. Use the absolute cosine on both sides to avoid spurious TIR.
        geo=node(g,'NewGeometry',-887,865)
        dp=node(g,'VectorMath',-667,855);dp.operation='DOT_PRODUCT'
        wire(g,geo.outputs['Normal'],dp.inputs[0]);wire(g,geo.outputs['Incoming'],dp.inputs[1])
        ang=node(g,'Math',-437,874);ang.operation='ABSOLUTE'
        wire(g,dp.outputs['Value'],ang.inputs[0])
        inv=node(g,'Math',-240,852);inv.operation='SUBTRACT';inv.inputs[0].default_value=1.;inv.use_clamp=True
        wire(g,ang.outputs[0],inv.inputs[1])
        refl=node(g,'Math',-41,834);refl.operation='POWER';refl.inputs[1].default_value=5
        wire(g,inv.outputs[0],refl.inputs[0])
        f=node(g,'Math',286,773);f.operation='MULTIPLY_ADD';f.inputs[1].default_value=.88;f.inputs[2].default_value=.042+alpha*.168
        f.use_clamp=True;wire(g,refl.outputs[0],f.inputs[0])
        p.inputs['Metallic'].default_value=.91;p.inputs['Base Color'].default_value=tuple(.37+.63*q for q in col[:3])+(1.,)
        mix=node(g,'MixShader',710,330);wire(g,f.outputs[0],mix.inputs[0]);wire(g,transp.outputs[0],mix.inputs[1]);wire(g,shaded,mix.inputs[2])
        shaded=mix.outputs[0]
    elif k in ('labels','dinerMesh') or alpha<.9999:
        transp=node(g,'BsdfTransparent',330,420)
        mix=node(g,'MixShader',695,263);mix.inputs[0].default_value=alpha
        if k=='labels':
            im=texture(g,root/'labels.png',-160,395)
            im.extension='CLIP'
            wire(g,im.outputs[0],p.inputs['Base Color']);wire(g,im.outputs['Alpha'],mix.inputs[0])
        if k=='dinerMesh':
            im=texture(g,maps/'perforation.png',-100,395,colors='Non-Color')
            wire(g,im.outputs[0],mix.inputs[0])
        wire(g,transp.outputs[0],mix.inputs[1]);wire(g,shaded,mix.inputs[2]);shaded=mix.outputs[0]
    if emit>0:
        p.inputs['Emission Color'].default_value=col
        p.inputs['Emission Strength'].default_value=emit
        m['base_lux']=emit
    if k in ('bc_teacher','bc_wide','bc_preview'):
        # Offline stills use a reference frame from the two virtual cameras.
        # Each of the three suites faces east, with the same northing.
        offset,h,w,angle={
            'bc_teacher':(-.227,1.768,1.218,'teacher'),
            'bc_wide':(1.247,1.768,1.218,'wide'),
            'bc_preview':(.511,1.107,.531,'teacher')}[k]
        coords=node(g,'NewGeometry',-1170,15)
        axes=node(g,'SeparateXYZ',-950,10)
        wire(g,coords.outputs['Position'],axes.inputs[0])
        combined=node(g,'CombineXYZ',-435,-20)
        for i,(center,scale) in enumerate([(153.465-offset,-1/w),(.18+h,16/(9*w))]):
            mul=node(g,'Math',-740,92-240*i)
            mul.operation='MULTIPLY_ADD'
            mul.inputs[1].default_value=scale
            mul.inputs[2].default_value=.5-center*scale
            wire(g,axes.outputs[i+1],mul.inputs[0])
            wire(g,mul.outputs[0],combined.inputs[i])
        screen=texture(g,maps/('studio_'+angle+'.jpg'),-188,50,combined.outputs[0])
        screen.extension='EXTEND'
        p.inputs['Emission Strength'].default_value=.83
        wire(g,screen.outputs[0],p.inputs['Emission Color'])
    wire(g,shaded,out.inputs['Surface'])
    return m
def objmesh(name,group,D):
    sl,v,starts,indices,matids,smooth,uv=D
    me=bpy.data.meshes.new(name)
    for m in sl:me.materials.append(M[m])
    me.vertices.add(len(v));me.vertices.foreach_set('co',v.ravel())
    me.loops.add(len(indices));me.loops.foreach_set('vertex_index',indices.ravel())
    me.polygons.add(len(starts));me.polygons.foreach_set('loop_start',starts.ravel())
    me.polygons.foreach_set('material_index',matids.ravel());me.polygons.foreach_set('use_smooth',smooth.ravel())
    me.update(calc_edges=True)
    layer=me.uv_layers.new(name='UVMap')
    layer.uv.foreach_set('vector',uv.ravel())
    return obj(name,me,group)
def place(proto,co,xyz,yaw,sc=1,n=''):
    if proto not in Protos:raise KeyError('missing '+proto)
    val=Protos[proto]
    if len(val.objects)==1 and val.objects[0].type=='MESH' and not val.children:
        o=obj(n or proto,val.objects[0].data,co)
    else:
        o=obj(n or proto,None,co);o.instance_type='COLLECTION';o.instance_collection=val;o.empty_display_size=.10
    o.location=xyz;o.rotation_euler.z=yaw;o.scale=(sc,)*3;return o
def parse():
    global S,M,Protos,groups
    f=open(root/'cycles.bin','rb');S=pickle.load(f)
    M={k:make_mat(k,t) for k,t in S['mats'].items()}
    Protos={};groups={};insts=[]
    while True:
        record=pickle.load(f)
        if record is None:break
        typ,name,D,inst=record;g=Protos if typ=='protos' else groups
        if name not in g:g[name]=collection(name,Campus if typ=='parts' else None)
        co=g[name]
        if D:objmesh(name,co,D)
        if inst:insts.append((co,inst))
    log('Geometry',len(groups),len(Protos),len(bpy.data.meshes))
    for co,inst in insts:
        for a in inst:
            place(a[1],co,a[2:5],a[8],a[5])
    random.seed(562)
    for a in S['actions']:
        k=a['kind']
        if k=='tree':continue
        if 'proto' not in a:continue
        rz=a.get('rz',0)
        if k=='door':rz+=a['opened']*a['sign']*a['swing']*pi*.49
        o=place(a['proto'],Props,a['p'],rz,a.get('scale',1),k)
        if k=='fan':
            o.rotation_euler.z+=random.random()*pi
        if k=='door':
            o['铰链']=a['sign'];o['开启角度']=a['swing']*a['sign']*88.2
    for i,(x,y,z,powr,hex,w,h,when,rz,area) in enumerate(S['lights']):
        la=bpy.data.lights.new('灯 · '+area,'AREA');la.shape='RECTANGLE'
        la.size=w;la.size_y=h;la.energy=powr;la.color=rgb(hex)[:3]
        o=obj(la.name,la,Lights);o.location=(x,y,z);o.rotation_euler.z=rz
        if area.startswith('北门 · 平挑檐') or when=='uplight':la.shape='DISK'
        if when=='uplight':
            o.rotation_euler=Vector((0,.84,1.622)).to_track_quat('-Z','Y').to_euler()
            la.spread=radians(118)
        elif when.startswith('field:'):
            # Local forward is -Y. Tilt is measured below the horizon.
            _,tilt,beam=when.split(':')
            o.rotation_euler=(radians(float(tilt))-pi*.5,0.,rz)
            la.spread=radians(float(beam))
            # Leave specular reflections to the luminous glass meshes.
            # A second, analytic source otherwise doubles the glancing glare.
            o.visible_glossy=False
            when='garden'
        la['flux']=powr;la['when']=when
    f.close()
    log('Placed',len(bpy.data.objects),'objects')
def makeworld():
    w=bpy.data.worlds.new('洛阳 · 天光')
    w.use_nodes=True;sc.world=w
    g=w.node_tree;g.nodes.clear()
    out=node(g,'OutputWorld',400,50);bg=node(g,'Background',180,50);bg.name='SkyPower'
    ex=node(g,'TexEnvironment',-100,50);ex.name='Sky'
    rot=node(g,'Mapping',-345,50);rot.name='North'
    tex=node(g,'TexCoord',-580,50)
    wire(g,tex.outputs['Generated'],rot.inputs[0]);wire(g,rot.outputs[0],ex.inputs['Vector'])
    wire(g,ex.outputs[0],bg.inputs[0]);wire(g,bg.outputs[0],out.inputs[0])
    for key in ['day','gold','blue','rain']:
        if (maps/(key+'.hdr')).exists():
            im=loaded(maps/(key+'.hdr'),'Linear Rec.709')
            im.name='Sky_'+key;im.use_fake_user=True
    la=bpy.data.lights.new('Sun','SUN');la.energy=3;la.angle=radians(1.35)
    sun=obj('Sun',la,Lights);sun.location=(-25,4,85)
def daytime(mode):
    practical=E.get("FIXTURES","1")!="0"
    if practical:
        import practicals
        practicals.setup(sc)
    w=sc.world;g=w.node_tree
    power,sunpower,elev,phi,clr={
     'day':(1.14,3.0,42.98,-36.12,'#fff2e0'),
     'rain':(.304,0,23.2,-29.36,'#fff7ee'),
     'gold':(.62,4.15,19.16,-36,'#ffd2a0'),
     'blue':(.086,0.,16,-37,'#f8b89b'),
    }[mode]
    azimuth=float(E.get('AZ',{'day':-43.,'gold':-20.,'blue':120,'rain':-31}[mode]))
    sun=bpy.data.objects['Sun'];sun.data.energy=float(E.get('SUN',sunpower));sun.data.color=rgb(clr)[:3]
    a,b=radians(azimuth),radians(elev)
    sun.rotation_euler=Vector((cos(a)*cos(b),sin(a)*cos(b),sin(b))).to_track_quat('Z','Y').to_euler()
    g.nodes['Sky'].image=bpy.data.images['Sky_'+mode];g.nodes['North'].inputs[2].default_value=(0,0,radians(phi-azimuth))
    g.nodes['SkyPower'].inputs[1].default_value=float(E.get('SKY',power))
    for la in bpy.data.lights:
        if 'flux' in la:
            la.energy=la['flux']*float(E.get('LUX',1))*(1 if la['when']=='always' or mode=='blue' else 0. if la['when'] in ('garden','uplight') else .46 if mode in ('gold','rain') else 0)
    for m in bpy.data.materials:
        if 'base_lux' in m:
            glow=m['base_lux']
            if m.name=='light':glow*=1 if mode=='blue' else .57 if mode in ('gold','rain') else .16
            elif m.name in ('roadLight','ath_flood_glass'):glow*=1 if mode=='blue' else 0
            elif m.name=='gateOpal' or m.name.startswith('ctx_room'):glow*={'blue':1.,'gold':.49,'rain':.63}.get(mode,0.)
            next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Emission Strength'].default_value=glow
    if practical:practicals.tune(sc,mode)
    if float(E.get('HAZE','.00077'))>0:
        import haze
        haze.install(sc,mode,float(E.get('HAZE','.00077')))
    if mode=='rain':
        import showers
        showers.install(sc,root)
    elif sc.get('天色')=='rain':
        import showers
        showers.disable()
    sc['天色']=mode
def cameras():
    for i,v in enumerate(S['views']+json.loads(E.get('EXTRA_CAMERA','[]'))):
        d=bpy.data.cameras.new(v['title']);o=obj('cam.'+v['id'],d,Cameras);o.location=v['eye'];o.rotation_mode='QUATERNION'
        o.rotation_quaternion=(Vector(v['target'])-Vector(v['eye'])).to_track_quat('-Z','Y')
        d.lens=18/math.tan(radians(v['fov'])/2);d.clip_end=4100;d.clip_start=.05;d.display_size=.32
        o['图注']=v.get('note','');o['机位']=v['title'];o['编号']=v['id'];o['目标']=v['target']
        if i==0 or v['id']==E.get('HERO','gate_drone'):sc.camera=o
    sc['公开素材']='依据丰李校区公开平面、洛阳市规划院方案和建成照片。尺寸、室内布局与部分装饰为估计。'
    sc['坐标']='米制，北门中轴原点。入园为 +Y，右侧为 +X，向上为 +Z。'
def device():
    sc.render.engine='CYCLES';prefs=bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type=E.get('GPU','OPTIX');prefs.refresh_devices()
    for d in prefs.devices:d.use=d.type==prefs.compute_device_type
    selected=[d.name for d in prefs.devices if d.use]
    log('compute',selected);sc.cycles.device='GPU'
    if not selected:raise RuntimeError('No GPU on specified backend')
    sc.cycles.samples=int(E.get('SPP',16));sc.cycles.use_denoising=True
    sc.cycles.denoiser=E.get('DENOISER','OPENIMAGEDENOISE')
    sc.cycles.denoising_use_gpu=bool(int(E.get('GPU_DENOISE',1)))
    if flag('COMPGPU'):sc.render.compositor_device='GPU'
    sc.cycles.use_adaptive_sampling=True
    sc.cycles.adaptive_threshold=float(E.get('NOISE',.032))
    sc.cycles.adaptive_min_samples=min(sc.cycles.samples,8)
    sc.cycles.max_bounces=int(E.get('BOUNCE',5));sc.cycles.diffuse_bounces=3
    sc.cycles.glossy_bounces=3;sc.cycles.transparent_max_bounces=16
    sc.cycles.transmission_bounces=4;sc.cycles.volume_bounces=0
    sc.cycles.sample_clamp_indirect=4;sc.cycles.blur_glossy=.4
    sc.cycles.caustics_reflective=False;sc.cycles.caustics_refractive=False
    sc.render.use_persistent_data=True
    sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGB';sc.render.image_settings.compression=10
    if flag('JPG'):
        sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=int(E.get('JPG',96))
    sc.render.resolution_x=int(E.get('W',1280));sc.render.resolution_y=int(E.get('H',720));sc.render.fps=24
    sc.view_settings.view_transform='AgX'
    if E.get('KELVIN'):
        sc.view_settings.use_white_balance=True;sc.view_settings.white_balance_temperature=float(E['KELVIN'])
    sc.view_settings.look=E.get('LOOK','AgX - Medium High Contrast')
    sc.view_settings.exposure=float(E.get('EV',.66));sc.render.film_transparent=False
    sc.render.engine='CYCLES'
def store():
    for screen in bpy.data.screens:
        for a in screen.areas:
            if a.type=='VIEW_3D':
                sp=a.spaces.active;sp.clip_end=3000;sp.clip_start=.05;sp.region_3d.view_perspective='CAMERA';sp.overlay.show_overlays=False
                sp.shading.type='SOLID';sp.shading.color_type='MATERIAL'
    if flag('EDITION'):
        import edition
        edition.prepare(sc,json.loads((root/'views.json').read_text()))
    elif flag('PACK'):bpy.ops.file.pack_all()
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(base/E['SAVE']),compress=flag('COMPRESS'),relative_remap=not flag('EDITION'))
    log('saved',E['SAVE'])
def render():
    picks=E.get('SHOT','').split(',')
    if not picks[0]:return
    path=Path(E.get('RENDER','renders'));path.mkdir(exist_ok=True,parents=True)
    times=E.get('PERIOD','day').split(',')
    for period in times:
        daytime(period)
        for name in picks:
            t0=time.time()
            items=name.split(':');key=items[0]
            c=bpy.data.objects.get('cam.'+key)
            if not c or c.type!='CAMERA':raise KeyError('No camera '+key)
            sc.camera=c
            if len(items)>1:sc.view_settings.exposure=float(items[1])
            else:sc.view_settings.exposure=float(E.get('EV','.20'))
            if flag('PANO'):
                c.data.type='PANO';c.data.panorama_type='EQUIRECTANGULAR'
                sc.render.resolution_y=sc.render.resolution_x//2
                d=Vector(c['目标'])-c.location;d.z=0
                c.rotation_quaternion=d.to_track_quat('-Z','Y')
            sc.render.filepath=str(path/(key+'-'+period+('.jpg' if flag('JPG') else '.png')))
            if flag('SKIP') and Path(sc.render.filepath).exists():continue
            if flag('GLASS_RAIN'):
                import pane_wet
                pane_wet.mount(sc,root,c,period=='rain')
            log('start',key,period)
            final=Path(sc.render.filepath)
            tmp=final.with_name('.wip-'+final.name)
            sc.render.filepath=str(tmp)
            bpy.ops.render.render(write_still=True)
            tmp.replace(final)
            sc.render.filepath=str(final)
            log('rendered',sc.render.filepath,'in',round(time.time()-t0,2))
if __name__=='__main__':
    if not flag('LOAD'):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        sc=bpy.context.scene;sc.name='洛阳市第二高级中学 · 丰李'
        Campus=collection('01 · 校舍与道路',sc.collection)
        Props=collection('02 · 活动构件',sc.collection)
        Green=collection('03 · 绿化',sc.collection)
        Lights=collection('04 · 照明',sc.collection)
        Cameras=collection('05 · 实景复原机位',sc.collection)
        parse()
        if S.get('flora') and not flag('BARE'):
            import flora
            flora.install(S,M,Green)
        makeworld();cameras()
    else:
        sc=bpy.context.scene
        if E.get('EXTRA_CAMERA'):
            # Optional study views on a completed model, without re-compiling.
            extras=json.loads(E['EXTRA_CAMERA'])
            for v in extras:
                name='cam.'+v['id'];o=bpy.data.objects.get(name)
                if not o:
                    o=obj(name,bpy.data.cameras.new(v.get('title',v['id'])),sc.collection)
                o.location=v['eye'];o.rotation_mode='QUATERNION'
                o.rotation_quaternion=(Vector(v['target'])-Vector(v['eye'])).to_track_quat('-Z','Y')
                o.data.lens=18/math.tan(radians(v['fov'])/2);o.data.clip_end=4100
                o.data.clip_start=.017;o.data.display_size=.18
    if not flag('DRY'):
        import water
        water.install(sc)
    device();daytime(E.get('PERIOD','day').split(',')[0])
    if flag('CFD') and E.get('EXPOSURE_SEC'):
        sc.render.fps=24
        sc.render.use_motion_blur=True
        sc.render.motion_blur_shutter=24*float(E['EXPOSURE_SEC'])
    if E.get('SAVE'):store()
    render()
    log('Complete')
