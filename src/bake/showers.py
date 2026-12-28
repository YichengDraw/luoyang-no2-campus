"""Post-rain water film and shallow standing water.
The wetting map is baked in metres by probes.py, including the bridges.
All material changes are reversible so that all times share the same scene.
"""
from pathlib import Path
import bpy
COATED=set('pave darkpave asphalt warmSlab plazaDark pathDark shade te-terrace d_apron ath_track ath_track_b ath_track_c ath_track_edge ath_track_ivory ath_sector ath_hard_blue ath_hard_tan ath_hard_key ath_paint campusWalk road2 ctx_shoulder ctx_rural seam whiteTrim plinth granite roof graniteSeat gateMetal gateStone ironWear ironRim ironDark'.split())
def disable():
    for m in bpy.data.materials:
        if m.node_tree and m.node_tree.nodes.get('雨后'):
            m.node_tree.nodes['雨后'].outputs[0].default_value=0.
def install(scene,root):
    root=Path(root)
    if bpy.data.images.get('校舍遮雨'):
        im=bpy.data.images['校舍遮雨']
    else:
        im=bpy.data.images.load(str(root/'rain.png'));im.name='校舍遮雨';im.colorspace_settings.name='Non-Color'
    for m in bpy.data.materials:
        if (m.name not in COATED and not m.name.startswith('hdPave')) or not m.node_tree:continue
        g=m.node_tree
        if g.nodes.get('雨后'):
            g.nodes['雨后'].outputs[0].default_value=1
            continue
        p=next((n for n in g.nodes if n.type=='BSDF_PRINCIPLED'),None)
        if not p:continue
        base=p.inputs['Base Color']
        if not base.is_linked:continue
        src=base.links[0].from_socket
        k=m.name
        def node(t,x,y):
            a=g.nodes.new('ShaderNode'+t);a.location=(x,y);return a
        def plug(a,b):
            if isinstance(a,(int,float,list,tuple)):b.default_value=a
            else:g.links.new(a,b)
        def op(t,x,y,*inputs,clamp=False):
            a=node('Math',x,y);a.operation=t;a.use_clamp=clamp
            for i,v in enumerate(inputs):plug(v,a.inputs[i])
            return a.outputs[0]
        def mix(a,b,f,x,y):
            m=node('MixRGB',x,y)
            plug(f,m.inputs[0]);plug(a,m.inputs[1]);plug(b,m.inputs[2]);return m.outputs[0]
        pos=node('NewGeometry',-2440,-845)
        toMask=node('VectorMath',-2240,-1170);toMask.operation='MULTIPLY_ADD'
        plug(pos.outputs['Position'],toMask.inputs[0])
        plug((1/320,1/432,1.),toMask.inputs[1]);plug((152/320,32/432,0),toMask.inputs[2])
        tex=node('TexImage',-1950,-1140);tex.image=im;tex.extension='EXTEND'
        plug(toMask.outputs[0],tex.inputs[0])
        geom=node('SeparateXYZ',-1960,-628);plug(pos.outputs['Normal'],geom.inputs[0])
        upper=op('MULTIPLY_ADD',-1716,-667,geom.outputs[2],1.93,-.886,clamp=True)
        level=node('SeparateXYZ',-2240,-1510);plug(pos.outputs['Position'],level.inputs[0])
        tall=op('MULTIPLY_ADD',-1971,-1550,level.outputs[2],1.35,-1.,clamp=True)
        factor=node('Value',-1730,-1636);factor.name='雨后';factor.label='雨后';factor.outputs[0].default_value=1.
        vis=op('MAXIMUM',-1580,-1189,tall,tex.outputs[0])
        wet=op('MULTIPLY',-1400,-1002,upper,vis)
        wet=op('MULTIPLY',-1175,-1130,wet,factor.outputs[0])
        noise=node('TexNoise',-1540,-1710);plug(pos.outputs['Position'],noise.inputs[0])
        noise.inputs['Scale'].default_value=.519
        noise.inputs['Roughness'].default_value=.558
        noise.inputs['Detail'].default_value=6.
        pool=node('MapRange',-1210,-1690)
        pool.interpolation_type='SMOOTHERSTEP';pool.clamp=True
        plug(noise.outputs['Fac'],pool.inputs[0])
        for j,v in enumerate([.472,.573,0.,1.]):pool.inputs[j+1].default_value=v
        f=op('MULTIPLY_ADD',-893,-1357,pool.outputs[0],.48,.52)
        allwet=op('MULTIPLY',-683,-1220,wet,f)
        wt=.95 if k.startswith('ath_') else 1.
        plug(op('MULTIPLY',-409,-1146,allwet,wt),p.inputs['Coat Weight'])
        p.inputs['Coat IOR'].default_value=1.334
        gloss=op('MULTIPLY_ADD',-650,-1525,pool.outputs[0],-.172,.204 if not k.startswith('ath_') else .24)
        plug(gloss,p.inputs['Coat Roughness'])
        n=node('TexNoise',-859,-1917);plug(pos.outputs['Position'],n.inputs[0])
        n.inputs['Scale'].default_value=10.72;n.inputs['Detail'].default_value=4.
        grid=node('Bump',-370,-1788)
        grid.inputs['Distance'].default_value=.0012;grid.inputs['Strength'].default_value=.185
        plug(n.outputs[0],grid.inputs['Height'])
        plug(grid.outputs[0],p.inputs['Coat Normal'])
        darkness=.51 if k in ('asphalt','road2','pave','pathDark') else .39 if k.startswith('ath_') else .291
        q=op('MULTIPLY_ADD',-420,-902,allwet,-darkness,1.)
        mul=node('MixRGB',-199,-935);mul.blend_type='MULTIPLY';plug(1.,mul.inputs[0])
        plug(src,mul.inputs[1]);plug(q,mul.inputs[2]);plug(mul.outputs[0],base)
