"""Subtle vertical run-off and splash marks on the exterior envelope.
Uses world position in metres, independent of the facade subdivision."""
def runoff(name,graph,principled,make,link):
    widths={'gateStone':.55,'gateMetal':.24,'gateTrim':.32,'chalk':.255,
            'cast':.37,'concrete':.29,'rcPorch':.21,'te-terrace':.14,
            'te-endcoat':.105,'te-suncoat':.12,'te-band':.111,
            'hdBlade':.147,'hdFacadeStone':.171,'hdCourse':.206,'gateBed':.139,
            'rawbeam':.35,'soffit':.27,'whiteTrim':.24,'plinth':.37,
            'stair':.278,'granite':.22,'rcCloud':.20,'panel':.24}
    if name in ('ctx_grass','ctx_verge','ctx_ditch','ctx_earth') or (name.startswith('ctx_f') and name[5:6].isdigit()):
        # Broad changes in loam and grass along the slope. These stay fixed in
        # metres as the camera flies from field height to the skyline.
        surface=principled.inputs['Base Color']
        if not surface.is_linked:return
        principled.inputs['Specular IOR Level'].default_value=.161
        pos=make(graph,'NewGeometry',-1341,1250,'地表')
        scale=make(graph,'VectorMath',-1105,1250)
        scale.operation='MULTIPLY'
        scale.inputs[1].default_value=(.038,.075,.10) if name.endswith('_0') or name.endswith('_1') else (.046,.027,.14)
        link(graph,pos.outputs['Position'],scale.inputs[0])
        grain=make(graph,'TexNoise',-896,1250,'垄间色差')
        link(graph,scale.outputs[0],grain.inputs[0])
        grain.inputs['Scale'].default_value=1.
        grain.inputs['Detail'].default_value=5.6
        grain.inputs['Roughness'].default_value=.655
        grain.inputs['Distortion'].default_value=.338
        patch=make(graph,'ValToRGB',-573,1250)
        ramp=patch.color_ramp
        ramp.elements[0].position=.262
        ramp.elements[0].color=(.22,.29,.19,1.)
        ramp.elements[1].position=.781
        ramp.elements[1].color=(1.33,1.296,.99,1.)
        mis=ramp.elements.new(.501)
        mis.color=(.608,.83,.68,1.)
        link(graph,grain.outputs['Fac'],patch.inputs[0])
        out=make(graph,'MixRGB',-153,1010,'地块')
        out.blend_type='MULTIPLY';out.inputs[0].default_value=1.
        link(graph,surface.links[0].from_socket,out.inputs[1])
        link(graph,patch.outputs[0],out.inputs[2])
        link(graph,out.outputs[0],surface)
        return
    if name=='te-plaster':
        # The interior white emulsion has a much quieter finish than the exterior plaster.
        surface=principled.inputs['Base Color']
        if not surface.is_linked:return
        coat=make(graph,'MixRGB',-64,796,'室内乳胶漆')
        coat.inputs[0].default_value=.245
        coat.inputs[1].default_value=surface.default_value
        link(graph,surface.links[0].from_socket,coat.inputs[2])
        link(graph,coat.outputs[0],surface)
        normal=principled.inputs['Normal']
        if normal.is_linked and normal.links[0].from_node.type=='NORMAL_MAP':
            normal.links[0].from_node.inputs['Strength'].default_value=.11
        return
    if name=='te-lightglass':
        glazing(graph,principled,make,link)
        return
    stone=name.startswith('gateLime')
    sock=name.startswith('hdBase')
    if stone:widths[name]=.139
    elif sock:widths[name]=.65
    if name not in widths:return
    surf=principled.inputs['Base Color']
    if not surf.is_linked:return
    src=surf.links[0].from_socket
    def n(typ,x,y,label=''):return make(graph,typ,x,y,label)
    def wire(a,b):link(graph,a,b)
    geo=n('NewGeometry',-1430,1430)
    sc=n('VectorMath',-1240,1490);sc.operation='MULTIPLY'
    sc.inputs[1].default_value=(5.323,5.263,.498)
    if stone:sc.inputs[1].default_value=(26.4,26.4,.40)
    elif sock:sc.inputs[1].default_value=(6.8,6.82,4.44)
    elif name in ('te-endcoat','te-suncoat','hdFacadeStone','hdCourse','hdBlade'):
        sc.inputs[1].default_value=(2.82,2.85,.853)
    wire(geo.outputs['Position'],sc.inputs[0])
    tex=n('TexNoise',-987,1475,'雨痕')
    wire(sc.outputs[0],tex.inputs[0])
    tex.inputs['Scale'].default_value=1.
    tex.inputs['Detail'].default_value=4.6
    tex.inputs['Roughness'].default_value=.63
    nw=n('Math',-778,1490)
    nw.operation='MULTIPLY_ADD'
    nw.inputs[1].default_value=4.4;nw.inputs[2].default_value=-2.07
    nw.use_clamp=True
    wire(tex.outputs['Fac'],nw.inputs[0])
    mask=n('Math',-550,1360);mask.operation='MULTIPLY_ADD'
    mask.inputs[1].default_value=-widths[name]*.695
    if stone:
        # Fine near-vertical water tracks below a joint in the gate photo.
        sep=n('SeparateXYZ',-1210,1035)
        wire(geo.outputs['Position'],sep.inputs[0])
        offset=n('Math',-992,1035);offset.operation='ADD'
        offset.inputs[1].default_value=23.418
        wire(sep.outputs['X'],offset.inputs[0])
        gap=n('Math',-799,1035);gap.operation='ABSOLUTE'
        wire(offset.outputs[0],gap.inputs[0])
        band=n('MapRange',-633,1035,'局部水痕')
        band.interpolation_type='SMOOTHERSTEP';band.clamp=True
        wire(gap.outputs[0],band.inputs[0])
        for j,a in enumerate([.022,.214,-.376,-.063]):band.inputs[j+1].default_value=a
        wire(band.outputs[0],mask.inputs[1])
    mask.inputs[2].default_value=1.024
    wire(nw.outputs[0],mask.inputs[0])
    if name in ('gateStone','plinth','concrete','chalk'):
        sep=n('SeparateXYZ',-1190,1150)
        wire(geo.outputs['Position'],sep.inputs[0])
        z=n('MapRange',-937,1100)
        z.interpolation_type='SMOOTHERSTEP';z.clamp=True
        wire(sep.outputs['Z'],z.inputs[0])
        for j,a in enumerate([.094,.675,.72 if name=='gateStone' else .844,1.]):z.inputs[j+1].default_value=a
        q=n('Math',-315,1365);q.operation='MULTIPLY'
        wire(z.outputs[0],q.inputs[1]);wire(mask.outputs[0],q.inputs[0]);mask=q
    mx=n('MixRGB',12,1040,'立面风化')
    mx.blend_type='MULTIPLY';mx.inputs[0].default_value=1.
    wire(src,mx.inputs[1]);wire(mask.outputs[0],mx.inputs[2]);wire(mx.outputs[0],surf)

def glazing(graph,principled,make,link):
    # Very shallow distortion from imperfect, large panes of glass.
    geo=make(graph,'NewGeometry',-924,-370)
    tex=make(graph,'TexNoise',-628,-325,'玻璃微弯')
    link(graph,geo.outputs['Position'],tex.inputs[0])
    tex.inputs['Scale'].default_value=.816
    tex.inputs['Detail'].default_value=2.162
    tex.inputs['Roughness'].default_value=.48
    bump=make(graph,'Bump',-196,-310)
    bump.inputs['Strength'].default_value=.25;bump.inputs['Distance'].default_value=.0033
    link(graph,tex.outputs['Fac'],bump.inputs['Height'])
    link(graph,bump.outputs[0],principled.inputs['Normal'])
