"""Wind loading on shared crowns and net response for the recorded free throw."""
import numpy as np,bpy
from math import sin,cos,exp,pi,sqrt

def coords(me):
    a=np.empty((len(me.vertices),3),dtype=np.float32)
    me.vertices.foreach_get('co',a.ravel())
    return a

class Leaves:
    """Low-frequency branch sway, local leaf flutter and a fixed root."""
    def __init__(self,me,phase):
        self.me=me;self.phase=phase
        self.anchor=coords(me)
        p=self.anchor
        h=max(.023,float(p[:,2].max()))
        grass='grass' in me.name
        if 'bladeShape' in me:
            first=int(me['leafStart'])
            shape=np.asarray(me['bladeShape'],dtype='f')
        else:
            # Older blends have no per-petal metadata.
            shape=(np.array([0.]+[t for t in (.215,.446,.709,.86) for _ in range(3)]+[1.],'f')
                   if 'locust' in me.name else np.array([0.,0.,.61,1.,.61] if
                   any(w in me.name for w in ('tuft','sedge','border','grass')) else
                   [0.,.41,1.,.41,.41],'f'))
            ids=np.empty(len(me.polygons),'i');me.polygons.foreach_get('material_index',ids)
            first=0
            if np.any(ids==0):
                c=np.empty(len(me.loops),'i');me.loops.foreach_get('vertex_index',c)
                first=int(c[:4*int(np.sum(ids==0))].max())+1
        t=np.clip((p[:,2]/h-.029)/.971,0,1)
        self.bend=h*t**1.87
        self.tip=np.zeros(len(p),'f')
        self.tip[first:]=np.tile(shape**1.51,(len(p)-first)//len(shape))
        fine='locust' in me.name
        length=.0031 if fine else .0028 if grass else .0072 if h<1. else .0122
        self.tip*=length
        x,y,z=p.T
        self.flex=t**1.17*(.0031 if grass else .0045 if h<1. else .012)
        self.wave=1.74*x+2.46*y+.674*z+phase
        self.tremor=3.76*x-1.31*y+1.246*z+phase*.51
        self.drift=.041 if grass else .017 if h<1. else .0082
    def move(self,t,scale=1.):
        p=self.anchor.copy()
        phase=self.phase
        b=.52+.43*sin(t*1.19+phase)+.36*cos(t*2.43+phase*.286)+.18*sin(t*3.12+phase)
        flutter=np.sin(self.tremor*1.94-t*7.628)*self.tip
        p[:,0]+=scale*(self.bend*(b*self.drift)+np.sin(self.wave+t*2.76)*self.flex+flutter*.37)
        p[:,1]+=scale*(self.bend*(.427*self.drift*sin(t*1.61+.32*phase))+np.cos(self.tremor-2.82*t)*self.flex*.78+flutter*.47)
        p[:,2]+=scale*(flutter-.233*self.flex*b*b)
        self.me.vertices.foreach_set('co',p.ravel());self.me.update()
    def rest(self):
        self.me.vertices.foreach_set('co',self.anchor.ravel());self.me.update()

class Breeze:
    def __init__(self):
        names=['locust','sap','crown','ash','oak','cloud','column','red','hedge','boxwood','sedge','tuft','border']
        self.species=[Leaves(bpy.data.meshes['植物 · '+name],i*1.682) for i,name in enumerate(names) if '植物 · '+name in bpy.data.meshes]
        self.patches={}
        for o in bpy.context.scene.objects:
            if o.type=='MESH' and o.data.name.startswith('植物 · grass'):
                self.patches.setdefault(o.data,[]).append(tuple(o.location))
        self.patches={k:np.asarray(v,'f') for k,v in self.patches.items()}
        self.active={}
    def update(self,t):
        for o in self.species:o.move(t)
        # A grass patch spans about three metres. No lawn mesh needs a BVH
        # rebuild for the high aerials or when it is well outside the shot.
        pos=np.asarray(bpy.context.scene.camera.matrix_world.translation,'f')
        for me,origins in self.patches.items():
            distance=float(np.sqrt(np.min(np.sum((origins-pos)**2,axis=1))))
            if distance>=6.7:
                if me in self.active:self.active.pop(me).rest()
                continue
            if me not in self.active:self.active[me]=Leaves(me,origins[0,0]*.116+origins[0,1]*.227)
            self.active[me].move(t,min(1.,(6.7-distance)/2.5))
    def rest(self):
        for o in self.species:o.rest()
        for o in self.active.values():o.rest()
        self.active.clear()

class Net:
    def __init__(self,data):
        self.parts=[];self.clock=data['wave']
        ring=np.array(data['hoop'])
        for me in bpy.data.meshes:
            if 'gm_net' not in me.materials.keys(): continue
            p=coords(me)
            matId=me.materials.find('gm_net')
            idx=[v for face in me.polygons if face.material_index==matId for v in face.vertices]
            idx=np.unique(idx)
            idx=idx[np.linalg.norm(p[idx]-ring,axis=1)<.64]
            if not len(idx): continue
            shape=p[idx]-ring
            u=np.clip(-shape[:,2]/.415,0.,1.)
            self.parts.append((me,p,idx,shape,u))
        print('NET',len(self.parts),sum(len(it[2]) for it in self.parts),flush=True)
    def update(self,t):
        q=t-self.clock
        for me,p,idx,shape,u in self.parts:
            if q<-.056 or q>2.45:continue
            d=p.copy()
            # Splash propagates down the cord; support remains pinned to rim.
            age=np.maximum(0.,q+.022-u*.051)
            blow=np.sin(age*16.91)*np.exp(-4.88*age)
            pulse=np.clip(age*24,0,1)*np.exp(-7.6*np.maximum(age-.115,0))
            swell=1.10*pulse+.28*blow
            d[idx,0]+=u*(shape[:,0]*swell+.012*blow)
            d[idx,1]+=u*(shape[:,1]*swell+.201*pulse+.072*blow)
            d[idx,2]+=u*(-.065*blow+.097*pulse)
            me.vertices.foreach_set('co',d.ravel());me.update()
    def rest(self):
        for me,p,idx,shape,u in self.parts:
            me.vertices.foreach_set('co',p.ravel());me.update()
