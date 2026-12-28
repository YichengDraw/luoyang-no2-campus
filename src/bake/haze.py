"""Post process distant terrain in linear scene space. No added fog on nearby objects."""
import bpy
def install(sc,mode,amount):
    g=sc.compositing_node_group
    if not g or g.name!='伊洛 · 空气透视':
        sc.view_layers[0].use_pass_z=True
        sc.view_layers[0].pass_alpha_threshold=.0
        sc.world.mist_settings.start=18;sc.world.mist_settings.depth=3400
        sc.world.mist_settings.falloff='LINEAR'
        g=bpy.data.node_groups.new('伊洛 · 空气透视','CompositorNodeTree')
        sc.compositing_node_group=g
        g.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
        connect=g.links.new
        def node(kind,x,y):
            n=g.nodes.new(kind);n.location=(x,y);return n
        def op(name,x,y,A,B):
            n=node('ShaderNodeMath',x,y);n.operation=name
            for k,v in enumerate([A,B]):
                if isinstance(v,(int,float)):n.inputs[k].default_value=v
                else:connect(v,n.inputs[k])
            return n
        layers=node('CompositorNodeRLayers',-1090,40);layers.scene=sc;layers.layer=sc.view_layers[0].name
        sock=layers.outputs
        print('MIST outputs',[(p.name,p.enabled) for p in sock][:12],flush=True)
        dist=op('SUBTRACT',-1070,-93,sock['Depth'],30.)
        dist=op('MAXIMUM',-940,-124,dist.outputs[0],0.)
        atten=op('MULTIPLY',-812,55,dist.outputs[0],-.001)
        atten.name='Attenuation'
        tr=op('POWER',-598,55,2.718282,atten.outputs[0])
        haze=op('SUBTRACT',-400,55,1,tr.outputs[0])
        wp=op('LESS_THAN',-624,-142,sock['Depth'],3980.)
        fac=op('MULTIPLY',-201,50,haze.outputs[0],wp.outputs[0])
        mix=node('ShaderNodeMix',54,274);mix.data_type='RGBA'
        connect(fac.outputs[0],mix.inputs[0]);connect(sock[0],mix.inputs[6]);mix.name='Horizon'
        out=node('NodeGroupOutput',311,244);connect(mix.outputs[2],out.inputs[0])
    g.nodes['Attenuation'].inputs[1].default_value=-amount
    g.nodes['Horizon'].inputs[7].default_value={'day':(.367,.522,.731,1.),'rain':(.414,.457,.515,1.),'gold':(.482,.325,.221,1.),'blue':(.042,.074,.14,1.)}[mode]
