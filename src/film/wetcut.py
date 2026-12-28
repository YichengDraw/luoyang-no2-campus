"""Deterministic water close-ups for the lab and classroom window.
Use only between shot setup and teardown. Physical state is local to the scene;
run chunks at any starting offset with the same station, climate and seed.
"""
import os,json,subprocess
from pathlib import Path
from math import sin,pi,radians,tan
from mathutils import Matrix,Vector
import bpy
import numpy as np

def ease(t):
    t=min(1.,max(0.,t))
    return t*t*(3.-2.*t)
def aim(start,end,t):
    return Vector(start).lerp(Vector(end),t)

def shielding(p,tops):
    """Sample the real roof volumes above a 4 by 8 grid on the selected pane."""
    base=np.array(p['start']);n=np.array(p['n']);u=np.array(p['u']);d=np.array(p['down'])
    radii=np.array([.142+s*(.091+.0061*s) for s in range(20)])
    X,Y,Z,H,D,C,S=tops.T
    near=(Z>base[2]-p['height'])&(abs(X-base[0])<H+D+6.5)&(abs(Y-base[1])<H+D+6.5)
    X,Y,Z,H,D,C,S=tops[near].T
    limit=[]
    for row in range(8):
        for col in range(4):
            center=base+u*((col+.5)*p['width']/4)+d*((row+.5)*p['height']/8)
            pts=center+n*radii[:,None]
            dx=pts[:,0,None]-X;dy=pts[:,1,None]-Y
            hit=(abs(dx*C+dy*S)<H)&(abs(-dx*S+dy*C)<D)&(Z>center[2]+.091)
            required=0.
            for r,mask in zip(radii,hit):
                if not np.any(mask):break
                required=max(required,float(r/(np.max(Z[mask])-center[2])))
            else:required=100.
            limit.append(required)
    return limit

class WetCut:
    def __init__(self,sc,root,shot):
        self.sc=sc;self.shot=shot;self.root=root;self.lab=shot.name=='lab_taps'
        self.name='TAP' if self.lab else 'GLASS'
        self.shutter=sc.render.motion_blur_shutter
        sc.render.motion_blur_shutter=self.option('SHUTTER',.128 if self.lab else .065)
        self.layers=[];self.mat=[];self.control=None;self.server=None
        self.fill=[]
        if not self.lab:
            # A proxy for indirect daylight is inside the window, between
            # the focus plane and lens. Avoid a false white fill reflection.
            for ob in sc.objects:
                if ob.type=='LIGHT' and ob.data.get('when')=='window' and (ob.location-Vector(shot.a)).length<8.:
                    self.fill.append((ob,ob.visible_glossy,ob.visible_transmission))
                    ob.visible_glossy=False;ob.visible_transmission=False
        # All per-frame meshes live in one temporary collection.
        self.col=bpy.data.collections.new('微距 · '+shot.name)
        sc.collection.children.link(self.col)
    def option(self,key,default):
        return float(os.environ.get(self.name+'_CUT_'+key,default))
    def frame(self,u,lens):
        s=self.shot
        if self.lab:
            # Show the whole basin first. The camera then travels towards
            # the lip and shifts focus from the splash to the hanging bead.
            t=.108*u+.892*ease((u-.113)/.762)
            t2=.095*u+.905*ease((u-.245)/.634)
            eye=aim(s.a,s.b,t)+Vector(s.arch)*sin(pi*t)
            target=aim(s.c,s.d,t2)
            bowl=ease((u-.11)/.34)*(1.-ease((u-.417)/.324))
            target.z-=.245*bowl;target.x-=.033*bowl
            reach=ease((u-.246)/.581)
            look=aim((48.705,73.755,5.213),(48.617,73.787,5.397),reach)
            look.z-=.263*bowl;look.x-=.061*bowl
            focus=(look-eye).dot((target-eye).normalized())
            fov=s.fov+(24.8-s.fov)*ease((u-.365)/.491)
        else:
            t=.71*u+.29*ease(u)
            eye=aim(s.a,s.b,t)+Vector(s.arch)*sin(pi*t)
            target=aim(s.c,s.d,t)
            fov=s.fov-4.6*ease(u)
            # The drops lie on the exterior face. The glass is 12 mm
            # thick and follows the track, independent of the dolly.
            axis=(target-eye).normalized()
            focus=(39.20145-eye.y)/axis.y
        lens.lens=18/tan(radians(self.option('FOV',fov))*.5)
        stop=self.option('FSTOP',s.aperture)
        lens.dof.use_dof=stop>0
        lens.dof.aperture_fstop=max(.1,stop)
        focus=max(.05,self.option('FOCUS',focus)+self.option('TRIM',0))
        return eye,target,focus
    def exchange(self,payload):
        proc=self.server
        proc.stdin.write((json.dumps(payload)+'\n').encode());proc.stdin.flush()
        b=proc.stdout.readline()
        if not b:raise RuntimeError('Water solver stopped: '+str(proc.poll()))
        return json.loads(b)
    def start(self):
        req=dict(shot=self.shot.name,root=str(self.root))
        if not self.lab:
            import pane_wet
            view=pane_wet.camera_params(self.sc,self.sc.camera)
            self.panels=pane_wet.visible(self.root,*view,far=1.27)
            if not self.panels:raise ValueError('No exterior glass in the opening frame')
            _,_,tops=pane_wet.index(self.root)
            for p in self.panels:p['shield']=shielding(p,tops)
            req.update(panels=self.panels,rain=self.option('RATE',29),grade=round(self.option('GRADE',5)),
                          bearing=self.option('BEARING',152),spinup=self.option('SPINUP',1.2833333333))
        self.server=subprocess.Popen([os.getenv('NODE','node'),str(Path(__file__).with_suffix('.mjs'))],
                                     stdin=subprocess.PIPE,stdout=subprocess.PIPE)
        info=self.exchange(req)
        if self.lab:self.station(info['a'])
        else:
            import pane_wet
            cached=bpy.data.materials.get('水 · 窗面凝珠')
            m=pane_wet.material(bpy)
            if cached is None:self.mat.append(m)
            self.layer('窗外 · 斜雨',m)
    def layer(self,label,material):
        mesh=bpy.data.meshes.new(label);o=bpy.data.objects.new(label,mesh)
        self.col.objects.link(o);o.visible_shadow=False
        mesh.materials.append(material)
        self.layers.append(o)
        return o
    def station(self,a):
        import tap_still
        p=Vector(a['p'])
        ctrl=next((o for o in self.sc.objects if o.type=='MESH' and o.name.startswith('tap') and
              (o.location-p).length<.00045 and len(o.data.vertices)>40),None)
        if ctrl is None:raise ValueError('Missing laboratory controls')
        self.control=ctrl;self.original=ctrl.data;ctrl.data=ctrl.data.copy()
        self.pivots=[Vector(b['lever']) for b in a['ports']]
        self.parts=[]
        for v in self.original.vertices:
            i=0 if abs(v.co.y)<.053 else 1 if v.co.y<0 else 2
            self.parts.append((i,v.co-self.pivots[i]))
        self.spot=p+Matrix.Rotation(a['rz'],3,'Z')@Vector(a['sink'])
        for i,k in enumerate(('重力射流','水槽薄膜','飞溅微滴','卷入空气','喷嘴悬滴')):
            mat=tap_still.material(bpy,k,[.016,.028,.013,.105,.008][i],i==3)
            self.mat.append(mat)
            o=self.layer(k,mat)
            o.location=self.spot;o.rotation_euler.z=a['rz']
            if i==1:
                smooth=o.modifiers.new('流动水膜','SUBSURF')
                smooth.levels=1;smooth.render_levels=2
    def taps(self,frame,data):
        import tap_still as tap
        jets=data['jets']
        spin=[Matrix.Rotation(j['angle'],3,'X' if i==0 else 'Z') for i,j in enumerate(jets)]
        for v,(i,r) in zip(self.control.data.vertices,self.parts):
            v.co=self.pivots[i]+spin[i]@r
        self.control.data.update()
        liquid,spray,air,pendant=(tap.Layer() for _ in range(4))
        film=tap.water_film(data['bed']) if data['bed'] else tap.Layer()
        for j in jets:
            liquid.column(j['surf'],n=46,m=6)
            for x,y,z,r,stretch,last in j['beads']:
                spray.round_drop(x,y,z,r,stretch,n=36 if last else 16,m=20 if last else 9)
            for b in j['foam']:air.round_drop(*b,n=9,m=6)
            if j['cap']:
                x,y,z,r=j['cap']
                # Elongating cap, attached to the nozzle by a thinning neck.
                t=min(1.,(r/.00318)**3)
                length=1.02+.30*t
                first=len(pendant.verts)
                pendant.round_drop(x,y,z-r*.83,r,length,n=52,m=31)
                for k in range(first,len(pendant.verts)):
                    a,b,c=pendant.verts[k]
                    u=(c-z+r*.83)/(r*length)
                    q=1.-t*(.073*u+.215*max(0.,u)**2)
                    pendant.verts[k]=(x+(a-x)*q,y+(b-y)*q,c)
        for obj,layer in zip(self.layers,(liquid,film,spray,air,pendant)):
            ob=obj.data
            obj.hide_render=not layer.verts
            if not layer.verts:continue
            ob.clear_geometry()
            ob.from_pydata(layer.verts,[],layer.faces)
            if layer is film:tap.coating(ob,layer)
            ob.polygons.foreach_set('use_smooth',np.ones(len(layer.faces),'?'));ob.update(calc_edges=True)
        print('WetCut taps',frame,[round(j['angle']*180/pi) for j in jets],
              [round(j['top']*1000,3) for j in jets],sum(j['spray'] for j in jets),
              round(sum(j['held'] for j in jets)*1000,1),'uL',flush=True)
    def glass(self,frame,data):
        import pane_wet
        view=pane_wet.camera_params(self.sc,self.sc.camera)
        mesh=pane_wet.build(self.panels,data,*view,max(3072,self.sc.render.resolution_x))
        o=self.layers[0]
        o.hide_render=not mesh
        if mesh is None:return
        coords,faces,flags,anchor,caps,films=mesh
        me=o.data;me.clear_geometry()
        me.vertices.add(len(coords));me.vertices.foreach_set('co',coords.ravel())
        me.loops.add(faces.size);me.loops.foreach_set('vertex_index',faces.ravel())
        me.polygons.add(len(faces));me.polygons.foreach_set('loop_start',np.arange(0,faces.size,3,dtype=np.int32))
        me.polygons.foreach_set('use_smooth',flags);me.update(calc_edges=True)
        o.location=anchor
        print('WetCut glass',frame,caps,films,'beads / trails',round(data[0]['flux'],3),
              'mm/h',data[0]['stats']['joins'],'merges',flush=True)
    def update(self,frame,fps):
        state=self.exchange(dict(time=(frame-1)/fps))
        (self.taps if self.lab else self.glass)(frame,state)
    def close(self):
        for ob,g,t in self.fill:ob.visible_glossy=g;ob.visible_transmission=t
        if self.server:
            self.server.stdin.close();self.server.stdout.close()
            self.server.wait()
        if self.control is not None:
            transient=self.control.data;self.control.data=self.original
            bpy.data.meshes.remove(transient)
        for ob in self.layers:
            mesh=ob.data;bpy.data.objects.remove(ob,do_unlink=True)
            bpy.data.meshes.remove(mesh)
        for mat in self.mat:
            if not mat.users:bpy.data.materials.remove(mat)
        bpy.data.collections.remove(self.col)
        self.sc.render.motion_blur_shutter=self.shutter

