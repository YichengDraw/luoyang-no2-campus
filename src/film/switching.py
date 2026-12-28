"""Key the real switch, lamps and needle from SeriesCircuit samples."""
from mathutils import Vector,Quaternion
from pathlib import Path
import bpy,json
revert=[]
def energize():
    data=json.loads(Path('src/film/contact.json').read_text())
    blade=bpy.data.objects['circuit']
    dial=next(o for o in bpy.context.scene.objects if o.name.split('.')[0]=='fn_dialPointer')
    for o in (dial,blade):revert.append((o,o.rotation_mode,o.matrix_basis.copy()))
    base=dial.rotation_euler.to_quaternion()
    axis=Quaternion((1,0,0),-data['rig']['tilt'])@Vector((0,1,0))
    hinge=blade.rotation_euler.to_quaternion()
    blade.rotation_mode='QUATERNION';dial.rotation_mode='QUATERNION'
    sockets=[]
    for name,col,scale in [('fnFilament',(1,.595,.269,1),365.),('fnBulb',(1,.411,.135,1),1.31)]:
        material=bpy.data.materials[name]
        graph=material.node_tree
        node=next(n for n in graph.nodes if n.type=='BSDF_PRINCIPLED')
        c=node.inputs['Emission Color'];power=node.inputs['Emission Strength']
        revert.append((graph,c,tuple(c.default_value),power,power.default_value))
        c.default_value=col
        sockets.append((power,scale))
    for frame,(pitch,angle,light) in enumerate(data['frames']):
        blade.rotation_quaternion=hinge@Quaternion((0,1,0),pitch)
        blade.keyframe_insert(data_path='rotation_quaternion',frame=frame)
        dial.rotation_quaternion=base@Quaternion(axis,angle)
        dial.keyframe_insert(data_path='rotation_quaternion',frame=frame)
        for power,scale in sockets:
            power.default_value=light*scale
            power.keyframe_insert(data_path='default_value',frame=frame)
def rest():
    for ob,*args in revert:
        ob.animation_data_clear()
        if len(args)==2:ob.rotation_mode,ob.matrix_basis=args
        else:
            c,col,power,watts=args
            c.default_value=col;power.default_value=watts
    revert.clear()
