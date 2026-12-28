"""A second set of stills composed for the reference photographs.
Renders are produced entirely in the 3D scene. Reference pixels are not embedded.
All coordinates, including the separate low wall camera, live in markers.json.
"""
import os,math,json,sys,time,importlib.util
from pathlib import Path
import bpy
from mathutils import Vector
P=Path.cwd()
spec=importlib.util.spec_from_file_location('ly_stills',P/'src/bake/cycles.py')
lib=importlib.util.module_from_spec(spec);spec.loader.exec_module(lib)
sc=bpy.context.scene;lib.sc=sc
from picks import exposure
e=os.environ
dir=Path(e.get('RENDER','renders/fitted'));dir.mkdir(exist_ok=True,parents=True)
v={v['id']:v for v in json.loads((Path(e.get('PROD','dist'))/'views.json').read_text())}
anchors=json.loads((P/'src/portal/markers.json').read_text())
lib.device()
import water
water.install(sc)
w=int(e.get('LONG_EDGE','4200'))
# Direction, elevation, diffuse skylight, solar energy, air extinction, white point and exposure.
lighting={
    'field_match':(-76.,44.,.801,2.31,.000786,6340,.837),
    'stand_match':(-42.,44.,.353,0.,.000825,6380,1.005),
    'houde_plaza':(-175.,38.,.974,.26,.000613,6860,.647),
    'gate_drone':(69.,60.,.996,6.32,.000131,6000,1.05),
    'wall':(-189.,53.,.971,.26,.000615,6890,.594),
    'aerial_axis':(76.,53.,1.04,6.30,.000134,6020,1.085),
    'teach_match':(122.,19.,.56,4.69,.000776,6660,.686),
    'class_front':(-54.,49.,3.24,5.48,.00032,6530,1.45),
    'computer':(-34.,44.,1.67,5.45,.00032,6050,1.044),
    'reading':(-42.,51.,3.01,5.17,.00035,5760,.408),
    'meeting':(-15.,38.,1.03,3.52,.00031,5920,.863),
    'lecture':(-33.,43.,1.15,4.08,.00032,6010,1.176)
}
# The photographed skies have different overcast and smoke conditions. A
# camera-ray transform adjusts the visible sky separately from the skylight.
g=sc.world.node_tree
rays=lib.node(g,'LightPath',-703,365)
tint=lib.node(g,'MixRGB',-152,365);tint.blend_type='MULTIPLY'
lib.wire(g,rays.outputs['Is Camera Ray'],tint.inputs[0])
lib.wire(g,g.nodes['Sky'].outputs[0],tint.inputs[1])
lib.wire(g,tint.outputs[0],g.nodes['SkyPower'].inputs[0])
cloud={'gate_drone':(.425,.795,1.09),'aerial_axis':(.438,.812,1.08),
 'wall':(1.07,1.06,1.264),'houde_plaza':(1.385,1.36,1.608),
 'teach_match':(2.14,1.81,1.71),'class_front':(1.725,1.78,2.04),
 'computer':(1.21,1.853,3.21),'reading':(1.43,1.43,1.4)}
if e.get('RHILL','1')=='1':
    for m in bpy.data.materials:
        if (m.name.startswith('ctx_ridge') or m.name in ('copse','groves','middleRidge','skyRidge')) and m.node_tree:
            for node in m.node_tree.nodes:
                if node.type=='BSDF_PRINCIPLED':
                    node.inputs['Specular IOR Level'].default_value=.04
                    node.inputs['IOR'].default_value=1.12
                if node.type=='NORMAL_MAP':node.inputs['Strength'].default_value=.16
visible=[('北门外 · 红色汽车','wall'),('校外 · 龙山大道东侧住宅组团','teach_match'),('校外 · 住宅院内停车带','teach_match')]
for key in (e.get('MATCHES') or ','.join(anchors)).split(','):
    if not key or key not in anchors:continue
    start=time.time()
    fn=dir/(key+'.jpg');tmp=dir/('.temp-'+key+'.jpg')
    if fn.exists() and e.get('SKIP')=='1':continue
    a=anchors[key];t=a.get('camera',v[key])
    cam=bpy.data.objects['cam.'+key];sc.camera=cam
    cam.location=t['eye'];cam.rotation_mode='QUATERNION'
    cam.rotation_quaternion=(Vector(t['target'])-Vector(t['eye'])).to_track_quat('-Z','Y')
    cam.data.type='PERSP';cam.data.sensor_fit='HORIZONTAL'
    cam.data.lens=cam.data.sensor_width*.5/math.tan(math.radians(t['fov']*.5))
    cam.data.dof.use_dof=False
    scale=max(1,round(w/a['w']))
    sc.render.resolution_x=a['w']*scale;sc.render.resolution_y=a['h']*scale
    if w<2400:sc.render.resolution_x=w;sc.render.resolution_y=round(w*a['h']/a['w'])
    az,el,sky,sun,haze,temp,ev=lighting[key]
    if e.get('RELIGHT'):
        for name,val in json.loads(e.get('RELIGHT')).get(key,{}).items():
            if name=='az':az=val
            if name=='el':el=val
            if name=='sky':sky=val
            if name=='sun':sun=val
            if name=='haze':haze=val
            if name=='temp':temp=val
            if name=='ev':ev=val
    for name,tag in visible:
        group=bpy.data.collections.get(name)
        if group:group.hide_render=(tag==key)
    e.update(AZ=str(az),SUN=str(sun),SKY=str(sky),HAZE=str(haze))
    lib.daytime('rain' if key=='stand_match' else 'day')
    tint.inputs[2].default_value=(*cloud.get(key,(1.,1.,1.)),1.)
    light=bpy.data.objects['Sun']
    theta,beta=math.radians(az),math.radians(el)
    light.rotation_euler=Vector((math.cos(theta)*math.cos(beta),math.sin(theta)*math.cos(beta),math.sin(beta))).to_track_quat('Z','Y').to_euler()
    if key in ('wall','houde_plaza'):
        # The wall photograph is overcast, photographed from closer to the verge.
        tree=sc.world.node_tree;tree.nodes['Sky'].image=bpy.data.images['Sky_rain']
        light.data.angle=math.radians(19)
    else:light.data.angle=math.radians(1.16)
    sc.view_settings.use_white_balance=True
    sc.view_settings.white_balance_temperature=temp
    sc.view_settings.exposure=ev
    sc.render.filepath=str(tmp)
    lib.log('reference',key,sc.render.resolution_x,sc.render.resolution_y,lighting[key])
    bpy.ops.render.render(write_still=True)
    tmp.replace(fn);lib.log('completed',key,round(time.time()-start,2))
