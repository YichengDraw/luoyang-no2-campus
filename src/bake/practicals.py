"""Campus indoor luminaires. Model and Blender share metres, radians and watts.
At each existing pendant's diffuser add a measured-size luminous rectangle.
Direction is the bearing of local -Y, then depression and beam angle in degrees.
All powers and white points are photographic estimates for this scene.
"""
from math import radians
from pathlib import Path
import json,struct
HERE=Path(__file__).resolve().parent
LIGHT_ID='实景灯 · '
def key(x,y,z):return struct.pack('<fff',x,y,z)
def read():
    return json.loads((HERE/'practicals.json').read_text())
def apply(S):
    """For runtime baking, update S['lights'] without changing action order."""
    if any(a[9].startswith(LIGHT_ID) for a in S['lights']):return
    changed,new=read();lu={key(*v[:3]):v for v in changed}
    S['lights']=[lu.get(key(*v[:3]),v) for v in S['lights']]+new
def rgb(h):
    return tuple(((int(h[j:j+2],16)/255+.055)/1.055)**2.4 for j in [1,3,5])

def setup(sc):
    import bpy
    if '实景布灯版本' in sc:return
    changed,rows=read()
    lookup={key(*v[:3]):v for v in changed}
    seen=0
    packed={}
    for ob in sc.objects:
        if ob.type!='LIGHT' or ob.data.type!='AREA':continue
        if LIGHT_ID in ob.name:
            packed[key(*ob.location)]=ob
            continue
        v=lookup.get(key(*ob.location))
        if v is not None:
            ob.data['flux']=v[3]
            ob.data.color=rgb(v[4]);seen+=1
    coll=bpy.data.collections.new('04b · 室内灯具')
    sc.collection.children.link(coll)
    for x,y,z,power,hex,w,d,period,rz,label in rows:
        mode,pitch,angle=period.split(':')
        o=packed.get(key(x,y,z))
        if o is None:
            la=bpy.data.lights.new(label,'AREA')
            o=bpy.data.objects.new(label,la);coll.objects.link(o)
        else:
            la=o.data
        la.shape='DISK' if '高棚灯' in label else 'RECTANGLE'
        la.size=w;la.size_y=d;la.spread=radians(float(angle))
        la.energy=power;la.color=rgb(hex)
        la['flux']=power;la['when']=mode
        o.location=(x,y,z);o.rotation_euler=(radians(float(pitch)-90),0,rz)
    sc['实景布灯版本']=1
    print('Light calibration',seen,'soft fills,',len(rows),'luminaires',flush=True)

def tune(sc,mode):
    import bpy
    specs={'lamp':(4.25,'#fcfafa'),'fnGlow':(3.91,'#f7faff'),
        'pcLight':(6.38,'#fff9f1'),'rcDay':(3.75,'#fafbff')}
    for key,(value,h) in specs.items():
        m=bpy.data.materials.get(key)
        if m is None:continue
        n=next((n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
        if n:
            n.inputs['Emission Color'].default_value=(*rgb(h),1.)
            n.inputs['Emission Strength'].default_value=value
    # A window fill replaces off-camera sky in the diffuse integration.
    # Keep the visible sky and the actual reflected room in glass and chrome.
    for obj in sc.objects:
        if obj.type=='LIGHT' and obj.data.get('when')=='window':
            obj.visible_glossy=False
            obj.visible_transmission=False
    for ob in bpy.data.lights:
        if ob.get('when')=='window':
            ob.energy=ob['flux']*{'day':1.,'blue':0.,'gold':.43,'rain':.48}[mode]
    sc.cycles.diffuse_bounces=max(sc.cycles.diffuse_bounces,4)
    if 0<sc.cycles.sample_clamp_indirect<7.:sc.cycles.sample_clamp_indirect=7.

