"""Read a relocated delivery and verify the shot list and dependencies."""
import bpy,os,sys
from pathlib import Path
sc=bpy.context.scene
ims=[i for i in bpy.data.images if i.source=='FILE' and i.type not in ('RENDER_RESULT','COMPOSITING')]
missing=[i.name for i in ims if not i.packed_file or not i.packed_file.size]
assert len(ims)==sc['内嵌图像数'] and not missing,(len(ims),missing)
marks=sorted(sc.timeline_markers,key=lambda m:m.frame)
assert len(marks)==sc.frame_end and len(marks)>=80
bad=[]
for i,m in enumerate(marks,1):
    sc.frame_set(i);obj=sc.camera
    if obj!=m.camera or m.frame!=i or obj['图集编号']!=i or abs(obj['参考曝光']-sc.view_settings.exposure)>.005:
        bad.append((i,m.name,obj.name,obj['参考曝光'],sc.view_settings.exposure))
assert not bad,bad[:8]
assert not any(t.use_module for t in bpy.data.texts)
print('VERIFIED PACKED EDITION',len(ims),'textures',len(marks),'camera cuts',len(sc.objects),'objects',len(bpy.data.meshes),'meshes',flush=True)
# Use a small resolution for inspection only. Cycles and the render graph
# retain all packed inputs, fully independent of the source folder.
if 'TEST_RENDER' in os.environ:
    dst=Path(os.environ['TEST_RENDER']);dst.mkdir(exist_ok=True,parents=True)
    prefs=bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type='OPTIX';prefs.refresh_devices()
    for d in prefs.devices:d.use=d.type=='OPTIX'
    sc.cycles.samples=20;sc.render.resolution_x=1280;sc.render.resolution_y=854
    sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=95
    for c in os.getenv('FRAMES','gate_drone,director,staff_room').split(','):
        m=next(m for m in marks if m.camera.name=='cam.'+c)
        sc.frame_set(m.frame)
        sc.render.filepath=str(dst/(c+'.jpg'))
        bpy.ops.render.render(write_still=True)
