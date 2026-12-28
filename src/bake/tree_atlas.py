from pathlib import Path
import os,sys
sys.path.insert(0,str(Path.cwd()/'src/bake'))
import bpy,flora,math,json,importlib.util
spec=importlib.util.spec_from_file_location('lycycles',Path.cwd()/'src/bake/cycles.py')
lib=importlib.util.module_from_spec(spec)
spec.loader.exec_module(lib)
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene;lib.sc=sc
lib.device()
sc.render.film_transparent=True
sc.render.image_settings.color_mode='RGBA'
sc.render.resolution_x=sc.render.resolution_y=512
sc.view_settings.exposure=.85
sc.view_settings.look='AgX - Medium High Contrast'
sc.cycles.samples=12;sc.cycles.use_adaptive_sampling=True;sc.cycles.adaptive_min_samples=4
world=bpy.data.worlds.new('the light');sc.world=world;world.use_nodes=True
world.node_tree.nodes['Background'].inputs[0].default_value=(.77,.864,1.,1.)
world.node_tree.nodes['Background'].inputs[1].default_value=1.08
def sun(v,e,col):
    d=bpy.data.lights.new('sun','SUN');d.angle=.19;d.energy=e;d.color=col
    obj=lib.obj('sun',d,sc.collection);obj.rotation_euler=Vector(v).to_track_quat('Z','Y').to_euler()
sun((.3,-.56,.89),2.96,(1,.95,.86));sun((-.27,.61,.39),1.39,(.99,1.,.89))
ca=bpy.data.cameras.new('camera');cam=lib.obj('cam',ca,sc.collection);sc.camera=cam
ca.type='ORTHO'
mt={'bark':lib.make_mat('bark',['#60533F',.76,0,'bark',1.45,0,1])}
d=Path('maps/sprites');d.mkdir(exist_ok=True)
meta={}
for s in list(flora.colors)[:12]:
    me,h=flora.make(s,mt);ob=lib.obj(s,me,sc.collection)
    bbox=[Vector(b) for b in ob.bound_box]
    bpy.context.view_layer.update()
    ext=ob.dimensions
    dim=max(ext[0],ext[1],h)*1.13
    meta[s]=[round(h,5),round(dim,5)]
    for j,eye in enumerate([(0,-25.,0),(25.,0,0),(0,-.01,25.)]):
        ca.ortho_scale=dim
        cam.location=Vector(eye)+Vector((0,0,h*.50))
        cam.rotation_euler=(-Vector(eye)).to_track_quat('-Z','Y').to_euler()
        sc.render.filepath=str((d/(s+str(j)+'.png')).resolve())
        bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(ob,do_unlink=True)
(d/'index.json').write_text(json.dumps(meta))
