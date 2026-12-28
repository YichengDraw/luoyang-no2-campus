"""Fine leather grain for the two movable sports props, in panel UV metres."""
def brush(key,graph,bsdf,node,wire):
    is_basket=key.startswith('sp_hide')
    if not is_basket and not (key.startswith('sp_chalk') or key=='sp_navy'):return
    def make(typ,x,y,title=''):return node(graph,typ,x,y,title)
    def link(a,b):wire(graph,a,b)
    uv=make('UVMap',-1420,40)
    spacing=.00238 if is_basket else .00138
    grain=make('TexVoronoi',-1200,318,'皮革凸点' if is_basket else '合成革纹理')
    grain.voronoi_dimensions='2D';grain.feature='F1';grain.distance='EUCLIDEAN'
    grain.inputs['Scale'].default_value=1/spacing
    grain.inputs['Randomness'].default_value=.14 if is_basket else .43
    link(uv.outputs[0],grain.inputs['Vector'])
    wear=make('TexNoise',-1200,-130,'面片磨痕')
    wear.noise_dimensions='2D'
    wear.inputs['Scale'].default_value=39
    wear.inputs['Detail'].default_value=4.3
    wear.inputs['Roughness'].default_value=.67
    link(uv.outputs[0],wear.inputs['Vector'])
    relief=make('MapRange',-926,350)
    relief.interpolation_type='SMOOTHSTEP';relief.clamp=True
    for i,v in enumerate((.07,.49,1.,0.),1):relief.inputs[i].default_value=v
    link(grain.outputs['Distance'],relief.inputs[0])
    bump=make('Bump',-330,-106,'皮面压纹')
    bump.inputs['Strength'].default_value=.83
    bump.inputs['Distance'].default_value=.000255 if is_basket else .000072
    link(relief.outputs[0],bump.inputs['Height'])
    link(bump.outputs[0],bsdf.inputs['Normal'])
    def tone(src,amp,offset,height):
        stage=make('Math',-629,height);stage.operation='MULTIPLY_ADD'
        stage.inputs[1].default_value=amp;stage.inputs[2].default_value=offset
        link(src,stage.inputs[0]);return stage.outputs[0]
    weight=make('Math',-328,310);weight.operation='ADD'
    link(tone(relief.outputs[0],.18 if is_basket else .089,.81 if is_basket else .874,460),weight.inputs[0])
    link(tone(wear.outputs['Fac'],.219 if is_basket else .172,0.,245),weight.inputs[1])
    blend=make('MixRGB',-40,276);blend.blend_type='MULTIPLY'
    blend.inputs[0].default_value=1
    blend.inputs[1].default_value=bsdf.inputs['Base Color'].default_value
    link(weight.outputs[0],blend.inputs[2]);link(blend.outputs[0],bsdf.inputs['Base Color'])
