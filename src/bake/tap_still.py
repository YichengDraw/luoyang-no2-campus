"""Optional Cycles close-up of the laboratory water station.

Open a model built with lab_taps.py. Run this file before cycles.py, with
LOAD=1 and PROD pointing to the matching scene.gz. No changes are saved to
the .blend. Set TAP_MASK=111 (upper, jade, indigo), TAP_TIME=1.72 in
seconds, and optionally TAP_AFTER=seconds since closing all selected taps.
"""
from pathlib import Path
import math,os,subprocess,json
from math import sin,cos,sqrt,pi,tau
E=os.environ


def snapshot():
    req=dict(root=E.get('PROD','dist'),mask=E.get('TAP_MASK','111'),
             time=float(E.get('TAP_TIME','1.72')),after=float(E.get('TAP_AFTER','-1')))
    node=E.get('NODE','node')
    run=subprocess.run([node,str(Path(__file__).with_name('tap_snapshot.mjs'))],
                       input=json.dumps(req).encode(),stdout=subprocess.PIPE,check=True)
    return json.loads(run.stdout)


class Layer:
    def __init__(self):
        self.verts=[];self.faces=[]

    def join(self,prev,cur,n):
        for i in range(n):
            j=(i+1)%n
            self.faces.append((prev+i,cur+i,cur+j,prev+j))

    def round_drop(self,x,y,z,r,stretch,n=14,m=9):
        # The polar and radial scales preserve the packet's volume.
        a,b=r/sqrt(stretch),r*stretch
        top=len(self.verts)
        self.verts.append((x,y,z+b))
        for j in range(1,m):
            rr=a*sin(pi*j/m);h=z+b*cos(pi*j/m);k=len(self.verts)
            for i in range(n):
                u=tau*i/n
                self.verts.append((x+rr*cos(u),y+rr*sin(u),h))
            if j==1:
                for i in range(n):self.faces.append((top,k+i,k+(i+1)%n))
            else:self.join(k-n,k,n)
        bottom=len(self.verts)
        self.verts.append((x,y,z-b))
        for i in range(n):self.faces.append((bottom,k+(i+1)%n,k+i))

    def column(self,profile,n=36,m=6):
        # Interpolate in flight time. The capillary surface moves with the
        # source pulse rather than sliding along a static cylinder.
        prev=None
        for step in range((len(profile)-1)*m+1):
            j=min(len(profile)-2,step//m)
            u=step/m-j
            x,y,z,r,t=(p+u*(q-p) for p,q in zip(profile[j],profile[j+1]))
            k=len(self.verts)
            if r<.000045:
                if prev is not None:self.faces.append(tuple(range(prev+n-1,prev-1,-1)))
                prev=None
                continue
            for i in range(n):
                ang=tau*i/n
                bead=.021*sin(3*ang+68*t)+.012*cos(7*ang+13*t)
                threads=.007*cos(11*ang+211*t)*sin(293*t-ang)+.006*cos(381*t+5*ang)
                rr=r*(1+bead+threads)
                self.verts.append((x+rr*cos(ang),y+rr*sin(ang),z))
            if prev is None:self.faces.append(tuple(range(k,k+n)))
            else:self.join(prev,k,n)
            prev=k
        if prev is not None:self.faces.append(tuple(range(prev+n-1,prev-1,-1)))


def water_film(bed):
    # Clip each cell at the moving wet/dry boundary. Key crossings by their
    # source edge, then seal the lower face and rim for consistent refraction.
    layer=Layer()
    x0,y0,d,n=bed['x'],bed['y'],bed['dx'],bed['width']
    nodes=[]
    layer.optics=[]
    for i,(h,base,cov,air,*extra) in enumerate(bed['cells']):
        x=x0+d*(i%n);y=y0+d*(i//n)
        r=math.hypot(x,y)
        cov*=min(1,max(0,(r-.021)/.0035))
        base=max(base,.00136*min(1,max(0,(.033-r)/.006)))
        light=extra[0] if extra else 0.
        nodes.append((x,y,max(h,base+.000028),base-.000065,light,air,cov-.058))
    def add(key,q):
        if key not in lookup:
            x,y,z,b,light,air,c=q;k=len(layer.verts)
            depth=min(1.,(z-b)/.0048)
            edge=1-min(1.,3.4*c)
            # RGB carries the straight-through spectrum. The alpha channel
            # carries light redirected towards the opaque, white substrate.
            path=.951-.063*depth+.511*min(0.,light)-.145*edge
            gain=max(0.,light)*.61+.202*air+.012*edge
            layer.optics.extend((path*.971,path*.992,path,min(.89,gain),1.,1.,1.,0.))
            layer.verts.extend([(x,y,z),(x,y,b)])
            lookup[key]=k
        return lookup[key]
    def face(corners):
        poly=[]
        for i,j in zip(corners,corners[1:]+corners[:1]):
            a,b=nodes[i],nodes[j]
            if a[-1]>0:poly.append(add(i,a))
            if (a[-1]>0)!=(b[-1]>0):
                t=a[-1]/(a[-1]-b[-1])
                poly.append(add((min(i,j),max(i,j)),[p+t*(q-p) for p,q in zip(a,b)]))
        if len(poly)<3:return
        layer.faces.append(tuple(poly))
        layer.faces.append(tuple(k+1 for k in reversed(poly)))
        for i,j in zip(poly,poly[1:]+poly[:1]):
            if (j,i) in rim:rim.remove((j,i))
            else:rim.add((i,j))
    lookup={};rim=set()
    for j in range(n-1):
        for i in range(n-1):
            k=j*n+i
            a,b,c,e=k,k+1,k+n+1,k+n
            states=tuple(nodes[q][-1]>0 for q in (a,b,c,e))
            if not any(states):continue
            if states in ((1,0,1,0),(0,1,0,1)):
                face((a,b,c));face((a,c,e))
            else:face((a,b,c,e))
    for i,j in rim:layer.faces.append((j,i,i+1,j+1))
    return layer


def layers(state):
    liquid=Layer();bubbles=Layer();spray=Layer()
    for j in state['jets']:
        liquid.column(j['surf'])
        for p in j['beads']:spray.round_drop(*p,n=22,m=14)
        for p in j['foam']:bubbles.round_drop(*p,n=10,m=7)
    return [liquid,water_film(state['bed']),spray,bubbles]

def coating(mesh,layer):
    # Keep the optical field on the same moving vertices as the film,
    # including the newly cut edges of the advancing water front.
    import numpy as np
    name='WaterContact'
    attr=mesh.color_attributes.get(name)
    if attr is None:
        attr=mesh.color_attributes.new(name=name,type='FLOAT_COLOR',domain='POINT')
    attr.data.foreach_set('color',np.asarray(layer.optics,dtype=np.float32))


def material(bpy,key,rough,airy=False):
    m=bpy.data.materials.new(key)
    if bpy.app.version<(5,0,0):m.use_nodes=True
    tree=m.node_tree;tree.nodes.clear()
    out=tree.nodes.new('ShaderNodeOutputMaterial');out.location=(200,0)
    if key=='水槽薄膜':
        # A single refracting film attached to an opaque bed. Use the
        # curvature field to modulate incident irradiance under the waves.
        # Only the front carries Fresnel reflection, avoiding a second dark
        # boundary at the interface with the white polypropylene.
        def node(name,x,y):
            a=tree.nodes.new('ShaderNode'+name);a.location=(x,y);return a
        wire=tree.links.new
        water=node('VertexColor',-1030,0);water.layer_name='WaterContact'
        direct=node('BsdfTransparent',-740,115)
        wire(water.outputs['Color'],direct.inputs['Color'])
        pool=node('BsdfDiffuse',-740,-127)
        wire(water.outputs['Alpha'],pool.inputs['Color'])
        pool.inputs['Roughness'].default_value=.21
        scatter=node('AddShader',-510,10)
        wire(direct.outputs[0],scatter.inputs[0]);wire(pool.outputs[0],scatter.inputs[1])
        f=node('Fresnel',-970,442);f.inputs['IOR'].default_value=1.333
        power=node('Math',-724,444);power.operation='MULTIPLY_ADD';power.use_clamp=True
        power.inputs[1].default_value=.975;power.inputs[2].default_value=.047
        wire(f.outputs[0],power.inputs[0])
        g=node('BsdfAnisotropic',-497,-170);g.inputs['Roughness'].default_value=rough
        outer=node('MixShader',-267,30)
        wire(power.outputs[0],outer.inputs[0]);wire(scatter.outputs[0],outer.inputs[1])
        wire(g.outputs[0],outer.inputs[2])
        geom=node('NewGeometry',-452,478)
        empty=node('BsdfTransparent',-217,-145)
        mix=node('MixShader',28,140);out.location=(272,140)
        wire(geom.outputs['Backfacing'],mix.inputs[0])
        wire(outer.outputs[0],mix.inputs[1]);wire(empty.outputs[0],mix.inputs[2])
        wire(mix.outputs[0],out.inputs['Surface'])
        return m
    if airy:
        s=tree.nodes.new('ShaderNodeBsdfPrincipled')
        s.inputs['Base Color'].default_value=(.945,.978,.995,1)
        s.inputs['Transmission Weight'].default_value=.29
        s.inputs['Coat Weight'].default_value=.57
        s.inputs['Coat Roughness'].default_value=.064
    else:
        s=tree.nodes.new('ShaderNodeBsdfGlass')
        s.inputs['Color'].default_value=(.991,.998,1.,1.)
    s.inputs['IOR'].default_value=1.333
    s.inputs['Roughness'].default_value=rough
    s.location=(-160,0);tree.links.new(s.outputs[0],out.inputs['Surface'])
    return m


def apply_handles(bpy,data):
    from mathutils import Vector,Matrix
    a=data['a'];p=Vector(a['p'])
    controls=next((o for o in bpy.context.scene.objects if o.type=='MESH' and
                   (o.location-p).length<.00045 and len(o.data.vertices)>40),None)
    if controls is None:raise ValueError('No handle group in this .blend for the chosen tap')
    # The mesh block is linked to the other sinks. Only this fitting moves.
    controls.data=controls.data.copy()
    pivots=[Vector(b['lever']) for b in a['ports']]
    transform=[Matrix.Rotation(j['angle'],3,'X' if i==0 else 'Z') for i,j in enumerate(data['jets'])]
    for v in controls.data.vertices:
        i=0 if abs(v.co.y)<.053 else 1 if v.co.y<0 else 2
        v.co=pivots[i]+transform[i]@(v.co-pivots[i])
    controls.data.update()
    print('Tap levers',controls.name,len(controls.data.vertices),'vertices',
          [round(math.degrees(j['angle']),3) for j in data['jets']],flush=True)


def camera(bpy,name,eye,target,fov,translate,stop):
    co=bpy.data.cameras.new(name);cam=bpy.data.objects.new('cam.'+name,co)
    bpy.context.scene.collection.objects.link(cam)
    cam.location=translate(eye);cam.rotation_mode='QUATERNION'
    axis=translate(target)-cam.location
    cam.rotation_quaternion=axis.to_track_quat('-Z','Y')
    co.lens=18/math.tan(math.radians(fov)/2)
    co.clip_end=4100;co.clip_start=.004
    co.dof.use_dof=stop>0;co.dof.aperture_fstop=max(.1,stop)
    co.dof.focus_distance=axis.length;co.dof.aperture_blades=9
    cam['目标']=translate(target);cam['编号']=name
    return cam


def install(data):
    import bpy
    from mathutils import Vector,Matrix
    scene=bpy.context.scene
    a=data['a']
    u=Vector(a['p']);R=Matrix.Rotation(a['rz'],3,'Z')
    def global_pos(p):return u+R@Vector(p)
    apply_handles(bpy,data)
    col=bpy.data.collections.new('三联水嘴 · 流水近景')
    scene.collection.children.link(col)
    labels=['重力射流','水槽薄膜','飞溅微滴','卷入空气']
    for i,layer in enumerate(layers(data)):
        if not layer.verts:continue
        mesh=bpy.data.meshes.new(labels[i])
        mesh.from_pydata(layer.verts,[],layer.faces)
        if i==1:coating(mesh,layer)
        mesh.update(calc_edges=True)
        mesh.polygons.foreach_set('use_smooth',[True]*len(layer.faces))
        mesh.materials.append(material(bpy,labels[i],[.017,.027,.012,.123][i],i==3))
        ob=bpy.data.objects.new(labels[i],mesh)
        col.objects.link(ob);ob.location=global_pos(a['sink']);ob.rotation_euler.z=a['rz']
        ob.visible_shadow=False
        if i==1:
            smooth=ob.modifiers.new('薄膜曲面','SUBSURF')
            smooth.levels=1;smooth.render_levels=2
        print('Tap layer',labels[i],len(layer.verts),'vertices',len(layer.faces),'faces',flush=True)
    stop=float(E.get('TAP_FSTOP','14'))
    camera(bpy,'tap_close',(.066,-.757,.410),(-.135,.003,-.077),54,global_pos,stop)
    camera(bpy,'tap_impact',(-.240,-.244,.177),(-.249,-.012,-.426),42,global_pos,stop)
    camera(bpy,'tap_lip',(-.081,-.287,-.026),(-.231,.0,.048),24,global_pos,stop)
    print('Tap still preset',E.get('TAP_MASK','111'),
          [round(j['volume'],3) for j in data['jets']],'mL in the common bowl',flush=True)


if __name__=='__main__':install(snapshot())
