"""Open the portable campus .blend, then run this file in Blender's text editor."""
import bpy
import importlib.util
import json
from pathlib import Path
from mathutils import Vector

base=Path(__file__).resolve().parent
if not (base/'cache.json').is_file():
    raise RuntimeError('请完整解压喷泉慢镜.zip，再从解压目录打开喷泉慢镜.py')
cfg=json.loads((base/'cache.json').read_text(encoding='utf-8'))
spec=importlib.util.spec_from_file_location('campus_surface',base/'free_surface.py')
water=importlib.util.module_from_spec(spec)
spec.loader.exec_module(water)
water.root=base/'cfd/meshes'
water.E={'CFD_LEVEL':'portrait','CFD_SPRAY':str(base/'cfd/drop/portrait'),
         'FOAM':'.46','AIR_MIX':'.027','MIST_MIX':'.018'}
assert water.phase==cfg['offset'] and water.names==cfg['levels']
source=bpy.context.scene
label='九股涌泉 · 四倍慢镜'
if not bpy.data.objects.get('cam.spring') or not bpy.data.objects.get('水动力 · 反射池'):
    raise RuntimeError('先打开配套的丰李校区.blend，再运行脚本。')
seq=bpy.data.scenes.get(label)
if seq is None:
    # Keep the original scene datablock active for Blender's background
    # renderer. The unchanged photographic timeline lives in the second copy.
    camera_scene=source.copy()
    name=source.name
    seq=source
    seq.name=label
    camera_scene.name=name
    seq.animation_data_clear()
    seq.timeline_markers.clear()
    seq.frame_start=1
    seq.frame_end=cfg['frames']
    seq.render.fps=cfg['screen']
    seq.render.fps_base=1.
    seq.view_settings.exposure=.72
    seq.sync_mode='NONE'
    seq.render.use_lock_interface=True
    seq.render.use_persistent_data=False
    seq.render.resolution_x=2560
    seq.render.resolution_y=1440
    seq.render.resolution_percentage=100
    seq.render.filepath='//喷泉慢镜出图/水景-'
    seq.render.image_settings.file_format='PNG'
    seq.cycles.samples=48
    seq.camera=bpy.data.objects['cam.spring']
    c=bpy.data.cameras.new('水幕特写')
    macro=bpy.data.objects.new('cam.水幕特写',c)
    seq.collection.objects.link(macro)
    macro.location=(2.08,10.51,.55)
    look=Vector((1.41,11.774,.45))-macro.location
    macro.rotation_euler=look.to_track_quat('-Z','Y').to_euler()
    c.lens=32
    c.dof.use_dof=True
    c.dof.focus_distance=look.length-.055
    c.dof.aperture_fstop=5.6
    seq['说明']='第 1 至 84 帧对应 96 Hz 的水面计算，以每秒 24 帧播放。可自由移动相机。'
window=bpy.context.window
if window:
    window.scene=seq
    for a in window.screen.areas:
        if a.type=='VIEW_3D':
            a.spaces.active.camera=seq.camera
            a.spaces.active.region_3d.view_perspective='CAMERA'
handlers=bpy.app.handlers.frame_change_pre
for fn in list(handlers):
    if getattr(fn,'__name__','')=='ly2_fountain_frame':
        handlers.remove(fn)
state=[-1]
def ly2_fountain_frame(scene,*_):
    # The photographic scene and the film scene share this single large mesh.
    # Re-entering the photographic timeline restores the published snapshot.
    tick=cfg['first']+min(cfg['frames']-1,max(0,scene.frame_current-1)) if scene==seq else 212
    if state[0]==tick:return
    water.refresh(step=tick)
    bpy.data.objects['水动力 · 反射池']['step']=tick
    for j,offset in enumerate(water.phase,1):
        bpy.data.objects[f'水动力 · 细滴 {j:02d}']['step']=tick+offset
    state[0]=tick
handlers.append(ly2_fountain_frame)
seq.frame_set(1)
print('FOUNTAIN. Ready',seq.name,seq.frame_end,seq.render.fps,flush=True)
