"""Shared instanced plants, detailed leaves in Cycles, true alpha silhouettes for distant LODs."""
from pathlib import Path
import canopy
import bpy,mathutils,math,random,os,numpy as np
from math import sin,cos,pi
def rgb(h):
    return tuple(((int(h[j:j+2],16)/255+.055)/1.055)**2.4 for j in [0,2,4])+(1.,)
def leaf(c,field=False,grass=False):
    name='叶 · '+c
    m=bpy.data.materials.get(name)
    if m:return m
    m=bpy.data.materials.new(name)
    m.diffuse_color=rgb(c);m.roughness=.63;m.use_nodes=True
    g=m.node_tree;p=next(n for n in g.nodes if n.type=='BSDF_PRINCIPLED');out=next(n for n in g.nodes if n.type=='OUTPUT_MATERIAL')
    p.inputs['Base Color'].default_value=rgb(c)
    if field:
        from verge import modulate
        # The low sward and its ground texture use the same wear pattern.
        def wire(g,a,b):g.links.new(a,b)
        def node(g,n,x,y,label=''):
            q=g.nodes.new('ShaderNode'+n);q.location=(x,y);q.label=label;return q
        def texture(g,path,x,y,uv,space):
            q=node(g,'TexImage',x,y)
            q.image=bpy.data.images.load(str(path.resolve()),check_existing=True)
            q.image.colorspace_settings.name=space
            wire(g,uv,q.inputs[0]);return q
        modulate(g,p,'gate_lawn',None,wire,node,texture)
    p.inputs['Roughness'].default_value=.68
    p.inputs['IOR'].default_value=1.387
    trans=g.nodes.new('ShaderNodeBsdfTranslucent')
    trans.inputs[0].default_value=tuple(min(1,v*1.69) for v in rgb(c)[:3])+(1.,)
    canopy.leaf_nodes(g,p,trans,rgb(c),grass)
    trans.location=(-300,450);p.location=(-290,70)
    mix=g.nodes.new('ShaderNodeMixShader');mix.location=(120,265)
    mix.inputs[0].default_value=.32
    g.links.new(p.outputs[0],mix.inputs[1]);g.links.new(trans.outputs[0],mix.inputs[2]);g.links.new(mix.outputs[0],out.inputs[0]);out.location=(395,265)
    return m
colors={
    'sap':'344927 4B6A30 718B3A 8E9D42',
    'column':'233D23 466333 6A873F 829645',
    'crown':'213E25 3B5B27 5A7733 8A943A',
    'oak':'344D2C 495F2E 657838 838940',
    'ash':'2A4224 42632C 607F39 8C983E',
    'cloud':'29432E 405A2F 506E3B 627944',
    'hedge':'264124 3B602C 546E32 85963A',
    'red':'442427 663438 8A4043 A95246',
    'boxwood':'233C24 30522A 476732 79863B',
    'tuft':'31452A 4A662B 577138 838F48',
    'sedge':'324032 415730 556831 756F37',
    'border':'293928 324631 485A32 6B7749',
    'grassfield':'415D27 5B732B 728337 889748',
    'grassd':'425B29 587027 6C813D 879540'
}
def make(s,M):
    d=np.load('maps/trees/'+s+'.npz')
    v,n,c,m,sms=[d[k] for k in 'vncms']
    v,n,c,m,sms,uvs,dye,first,profile=canopy.geometry(s,v,n,c,m,sms)
    me=bpy.data.meshes.new('植物 · '+s)
    me['leafStart']=first
    me['bladeShape']=profile
    me.materials.append(canopy.bark(M['bark']))
    for h in ('303B22 485426 667032 77863D' if s=='locust' else colors[s]).split():me.materials.append(leaf(h,s in ('grassfield','grassd'),s in canopy.GRASS))
    me.vertices.add(len(v));me.vertices.foreach_set('co',v.ravel())
    me.loops.add(len(c));me.loops.foreach_set('vertex_index',c)
    me.polygons.add(len(n));starts=np.asarray(n.cumsum()-n,'i')
    me.polygons.foreach_set('loop_start',starts)
    me.polygons.foreach_set('material_index',m);me.polygons.foreach_set('use_smooth',sms)
    me.update(calc_edges=True)
    uv=me.uv_layers.new(name='UVMap')
    uv.uv.foreach_set('vector',uvs.astype('f').ravel())
    tint=me.attributes.new(name='leafTint',type='FLOAT',domain='POINT')
    tint.data.foreach_set('value',dye)
    return me,max(.01,float(np.max(v[:,2])))
def install(S,M,co):
    lib={}
    scenes={}
    for a in S['flora']:
        s,x,y,z,height,rz,t,wide,d,*override=a
        deep=override[0] if override else wide
        if d>2 and os.environ.get('LIGHTPLANTS'):continue
        if s=='crown' and -32<x<-25 and -11<y<.5:s='locust'
        if s not in lib:lib[s]=make(s,M)
        if s not in scenes:
            q=bpy.data.collections.new(s)
            co.children.link(q);scenes[s]=q
        me,h=lib[s]
        o=bpy.data.objects.new(s,me);scenes[s].objects.link(o);o.location=(x,y,z)
        o.rotation_euler=(t*.63,-t,rz)
        a=height/h
        o.scale=(a*wide,a*deep,a)
        if s in ('grassfield','grassd') and (-33.4<x< -24 or 18<x<26) and -13<y<1:
            # Close-cut grass beside the gate. The stone edges and
            # dry soil have fewer blades, the interior has longer tufts.
            o.data=verge_patch(o,x,y,rz,a,wide,deep)

    print('LY2 greenery',len(S['flora']),len(lib),'species',flush=True)

def verge_patch(o,x,y,rz,a,w,d):
    me=o.data.copy()
    v=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',v)
    v=v.reshape(-1,len(me['bladeShape']),3)
    roots=(v[:,0]+v[:,1])*.5
    u=roots[:,0]*w*a;v1=roots[:,1]*d*a
    X=x+cos(rz)*u-sin(rz)*v1;Y=y+sin(rz)*u+cos(rz)*v1
    edge=np.minimum(np.abs(X+25.),np.abs(X-19.44))
    wave=.146*np.sin(8.31*X+1.24*Y)*np.cos(5.34*Y)+.11*np.sin(4.44*X-3.26*Y)
    lip=np.clip(1-(edge-.023)/.312,0,1)
    rng=np.random.default_rng(int(10872+31*x+7*y))
    cut=(.551+wave*.81+rng.normal(0,.068,len(X)))*np.clip(1-.663*lip,0,1)
    cut=np.clip(cut,.04,.84)
    v[:,:,2]*=cut[:,None]
    # Remove isolated blades from worn areas, keep the nodes at their roots.
    v[np.where(rng.random(len(cut))<.95*lip**1.22)[0],:,2]-=.118
    v[:,:,:2]=roots[:,None,:2]+(v[:,:,:2]-roots[:,None,:2])*.833
    me.vertices.foreach_set('co',v.ravel());me.update()
    return me
