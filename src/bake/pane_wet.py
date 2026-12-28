"""Cycles close-ups of rain on glass. Metres, Z up. Optional GLASS_RAIN=1.
Only stills near a window create geometry. The JS model is shared with WebGL.
"""
import os,json,gzip,math,subprocess
from pathlib import Path
from functools import lru_cache
import numpy as np

NAME='窗外雨珠 · 近景'
GLASS=set('glass tint blueglass shadowglass gateGlass te-lightglass gm_glass dinerGlass dinerTint d_window_glass d_gallery_glass bc_glass'.split())
def rotation(z,y=0,x=0):
    a,b,c,d,e,f=math.cos(z),math.sin(z),math.cos(y),math.sin(y),math.cos(x),math.sin(x)
    return np.array(((a*c,a*d*f-b*e,a*d*e+b*f),(b*c,b*d*f+a*e,b*d*e-a*f),(-d,c*f,c*e)))

@lru_cache(maxsize=1)
def index(root):
    # Flatten glass-only prototypes once per shot batch. No dependency on the
    # grouping or tessellation of the meshes in a loaded .blend file.
    data=json.loads(gzip.decompress((root/'scene.gz').read_bytes()))
    meta=json.loads((root/'probes.json').read_text())
    nx,ny,nz=meta['size']
    probe=np.frombuffer(gzip.decompress((root/'probes.bin.gz').read_bytes()),np.uint8).reshape(nz,ny,nx,4)
    origin=np.asarray(meta['origin']);step=np.asarray(meta['scale'])
    def sky(pos):
        i,j,k=np.floor((pos-origin)/step).astype(int)
        return probe[k,j,i,0]/255 if 0<=i<nx and 0<=j<ny and 0<=k<nz else 1.
    @lru_cache(None)
    def proto(name):
        return list(walk(data['protos'].get(name,())))
    def walk(parts):
        for p in parts:
            if p[11]>1:continue
            kind,mat=p[:2]
            if kind=='i':
                nested=proto(mat)
                if not nested:continue
                tr=np.asarray(p[2:5]);matrix=rotation(*p[8:11]);scale=p[5]
                for c,U,D,width,height,depth in nested:
                    yield (tr+scale*(matrix@c),matrix@U,matrix@D,width*scale,height*scale,depth*scale)
            elif kind=='b' and mat in GLASS:
                width,depth=max(p[5:7]),min(p[5:7]);height=p[7]
                if width<.396 or depth>.242 or height<.34:continue
                t=rotation(*p[8:11]);u=t[:,0 if p[5]>=p[6] else 1];d=-t[:,2]
                if d[2]>-.86 or abs(u[2])>.18:continue
                c=np.asarray(p[2:5])
                if mat=='te-lightglass' and abs(width-7.42)<.005 and abs(height-2.298)<.005:
                    # Match the three bays, centre runners and upper fixed
                    # light in client/windows.js before starting each solver.
                    half=width/18+.022;stepX=width/3;h=1.71
                    for i in (-1,0,1):
                        x=i*stepX
                        for a,b in ((-.5*stepX,-half),(-half,half),(half,.5*stepX)):
                            yield (c+u*(x+.5*(a+b))+d*(height-h)*.5,u,d,b-a,h,depth)
                    yield (c-d*h*.5,u,d,width,height-h,depth)
                else:yield (c,u,d,width,height,depth)
    out=[];tops=[]
    for group in data['parts'].values():
        for p in group:
            if p[0]!='b' or p[1]=='collision' or p[11]>3 or abs(p[9])+abs(p[10])>.001:continue
            x,y,z,w,d,h,a=p[2:9]
            if min(w,d)<.26 or w*d<.65 or z+.5*h<1.75:continue
            tops.append([x,y,z+.5*h,.5*w,.5*d,math.cos(a),math.sin(a)])
        for c,u,d,width,h,depth in walk(group):
            cols=math.ceil(width/2.45);w=width/cols
            for j in range(cols):
                o=c+u*((j+.5)*w-.5*width)
                seed=(int(c[0]*1000)*182533+int(c[1]*1000)*3943+int(c[2]*1000)*2791+j*767)&0xffffffff
                out.append((o,u,d,w,h,depth,seed))
    proto.cache_clear()
    return out,sky,np.asarray(tops,dtype=float).reshape(-1,7)

def visible(root,eye,look,right,up,span,far=4.25):
    allpanes,sky,tops=index(root)
    chosen=[]
    for o,u,d,w,h,t,seed in allpanes:
        q=o-eye
        if abs(q[2])>far+.5*h or min(abs(q[0]),abs(q[1]))>far+.5*(h+w):continue
        if abs(q[0])+abs(q[1])>2*far+w+h:continue
        dist2=max(0,abs(q@u)-w*.5)**2+max(0,abs(q@d)-h*.5)**2
        if dist2>far**2:continue
        n=np.cross(u,d);front=q@n
        if abs(front)<.03 or dist2+front*front>=far**2:continue
        if span:
            z=q@look
            # Reject only when all four corners lie outside a frustum half-space.
            if any(q@plane>abs(u@plane)*w*.5+abs(d@plane)*h*.5+.003
                   for base,f in zip((right,up),span) for plane in (base-look*f,-base-look*f)):continue
        def light(s):
            return max((sky(o+s*r*n)*.64+sky(o+s*r*n-d*min(.49,h*.28))*.36)*(.84 if r>1.5 else 1.) for r in (.44,1.13,1.97))
        a,b=light(1),light(-1)
        if b>a:n=-n
        f=min(1.,max(0.,(max(a,b)-.315)/.343))
        if f<.01:continue
        start=o+n*(t*.5+.000028)-u*w*.5-d*h*.5
        # Inverse projected slopes required to get under the overhead eave.
        radii=np.asarray([.16+s*(.089+.006*s) for s in range(20)])
        slopes=[]
        X,Y,Z,H,D,C,S=tops.T
        nearby=(Z>o[2]+min(.18,.16*h))&(abs(X-o[0])<H+D+6.5)&(abs(Y-o[1])<H+D+6.5)
        X,Y,Z,H,D,C,S=tops[nearby].T
        for i in (-1,0,1):
            pts=o+u*i*w*.29+radii[:,None]*n
            dx=pts[:,0,None]-X
            dy=pts[:,1,None]-Y
            hits=(abs(dx*C+dy*S)<H)&(abs(-dx*S+dy*C)<D)
            limit=0.
            for r,hit in zip(radii,hits):
                if not np.any(hit):break
                limit=max(limit,r/max(.04,np.max(Z[hit])-o[2]))
            else:limit=100.
            slopes.append(float(limit))
        chosen.append((dist2+front*front,dict(start=start.tolist(),center=o.tolist(),n=n.tolist(),u=u.tolist(),down=d.tolist(),slopes=slopes,
            width=w,height=h,sky=f*f*(3-2*f),seed=seed)))
    return [p for _,p in sorted(chosen,key=lambda pair:pair[0])[:8]]

def snapshot(panels):
    if not panels:return []
    air=[float(v) for v in os.environ['RAIN_AIR'].split(',')] if os.getenv('RAIN_AIR') else None
    request=dict(panels=panels,rain=float(os.getenv('RAIN_MM_H','10')),air=air,
        grade=int(os.getenv('RAIN_GRADE',4)),bearing=float(os.getenv('RAIN_BEARING',342)),
        frames=max(1,int(os.getenv('RAIN_STEP','46'))))
    child=subprocess.run([os.getenv('NODE','node'),str(Path(__file__).with_name('pane_snapshot.mjs'))],
        check=True,input=json.dumps(request).encode(),stdout=subprocess.PIPE)
    return json.loads(child.stdout)

@lru_cache(None)
def profile(n,m):
    # z=0 flat reverse face and z=1 tip. The same unit cap is scaled
    # independently along the contact patch and the outward normal.
    phi=np.linspace(0,math.radians(54),m+1)[1:]
    azi=np.arange(n)*math.tau/n
    radius=np.sin(phi)/math.sin(math.radians(54))
    z=(np.cos(phi)-math.cos(math.radians(54)))/(1-math.cos(math.radians(54)))
    rings=np.stack((np.outer(radius,np.cos(azi)),np.outer(radius,np.sin(azi)),np.outer(z,np.ones(n))),axis=-1)
    v=np.vstack(((0.,0.,1.),rings.reshape(-1,3),(0.,0.,0.)))
    triangles=[]
    for j in range(n):triangles.append((0,1+j,1+(j+1)%n))
    for i in range(m-1):
        for j in range(n):
            a,b=1+i*n+j,1+i*n+(j+1)%n
            triangles.extend(((a,a+n,b+n),(a,b+n,b)))
    for j in range(n):
        a,b=1+(m-1)*n+j,1+(m-1)*n+(j+1)%n
        triangles.append((len(v)-1,b,a))
    smooth=np.ones(len(triangles),'?');smooth[-n:]=False
    return v,np.int32(triangles),smooth


def build(panels,flow,eye,look,right,up,span,pixels):
    coords=[];faces=[];smooth=[];count=0;caps=0;films=0
    anchor=np.round(eye,1)
    for panel,liquid in zip(panels,flow):
        origin=np.asarray(panel['start']);n=np.asarray(panel['n'])
        u=np.asarray(panel['u']);d=np.asarray(panel['down'])
        sign=1 if np.cross(u,d)@n>0 else -1
        for kind in ('caps','films'):
            a=np.asarray(liquid[kind])
            if not len(a):continue
            pos=origin+.001*(a[:,0,None]*u+a[:,1,None]*d)
            q=pos-eye
            if span:
                depth=q@look
                keep=(depth>.042)&(np.abs(q@right)<span[0]*depth+.014)&(np.abs(q@up)<span[1]*depth+.014)
                projected=a[:,2]*(.0005*pixels/span[0])/np.maximum(.045,depth)
            else:
                keep=np.ones(len(q),bool)
                projected=a[:,2]*(.001*pixels/math.tau)/np.maximum(.045,np.linalg.norm(q,axis=-1))
            keep&=projected>.31
            if kind=='caps':
                caps+=int(np.count_nonzero(keep))
                levels=((.31,2.,9,3),(2.,5.,14,4),(5.,10.,18,6),(10.,24.,26,8),(24.,np.inf,36,12))
            else:
                films+=int(np.count_nonzero(keep))
                levels=((.31,6.,8,2),(6.,np.inf,12,3))
            A=sign*(u*a[:,6,None]-d*a[:,5,None])*(a[:,2,None]*.001)
            B=(u*a[:,5,None]+d*a[:,6,None])*(a[:,3,None]*.001)
            Z=n*(a[:,4,None]*.001)
            for lo,hi,sectors,arcs in levels:
                mask=keep&(projected>lo)&(projected<=hi)
                size=np.count_nonzero(mask)
                if not size:continue
                v,t,s=profile(sectors,arcs)
                basis=np.stack((A[mask],B[mask],Z[mask]),axis=1)
                pts=(pos[mask,None]-anchor)+np.einsum('vi,mij->mvj',v,basis)
                coords.append(np.asarray(pts.reshape(-1,3),'f'))
                tri=t[None]+(count+np.arange(size,dtype=np.int32)[:,None,None]*len(v))
                faces.append(tri.reshape(-1,3));smooth.append(np.tile(s,size))
                count+=len(v)*size
    if not count:return
    return np.vstack(coords),np.vstack(faces),np.concatenate(smooth),anchor,caps,films

def camera_params(scene,camera):
    eye=np.asarray(camera.location)
    rot=np.asarray(camera.rotation_quaternion.to_matrix())
    look=-rot[:,2];right=rot[:,0];up=rot[:,1]
    span=None
    if camera.data.type!='PANO':
        tang=.5*camera.data.sensor_width/camera.data.lens
        span=(tang,tang*scene.render.resolution_y/scene.render.resolution_x)
    return eye,look,right,up,span

def material(bpy):
    name='水 · 窗面凝珠'
    if name in bpy.data.materials:return bpy.data.materials[name]
    m=bpy.data.materials.new(name);m.use_nodes=True
    g=m.node_tree;g.nodes.clear()
    p=g.nodes.new('ShaderNodeBsdfGlass');p.location=(-230,35)
    p.inputs['Color'].default_value=(.997,.999,1.,1.)
    p.inputs['Roughness'].default_value=.013
    p.inputs['IOR'].default_value=1.333
    surf=g.nodes.new('ShaderNodeOutputMaterial');surf.location=(100,35)
    g.links.new(p.outputs[0],surf.inputs['Surface'])
    return m

def mount(scene,root,camera,wet):
    import bpy
    old=bpy.data.objects.get(NAME)
    if old:
        mesh=old.data;bpy.data.objects.remove(old,do_unlink=True)
        if not mesh.users:bpy.data.meshes.remove(mesh)
    focus=float(os.getenv('GLASS_FOCUS','0'))
    if focus>0 and 'rain_focus' in camera:
        was,fstop,distance=camera['rain_focus']
        camera.data.dof.use_dof=bool(was)
        camera.data.dof.aperture_fstop=fstop
        camera.data.dof.focus_distance=distance
        del camera['rain_focus']
    if not wet:return
    view=camera_params(scene,camera)
    panels=visible(root,*view)
    if not panels:return
    model=build(panels,snapshot(panels),*view,scene.render.resolution_x)
    if not model:return
    if focus>0:
        lens=camera.data.dof
        camera['rain_focus']=[float(lens.use_dof),float(lens.aperture_fstop),float(lens.focus_distance)]
        lens.use_dof=True;lens.focus_distance=focus
        lens.aperture_fstop=float(os.getenv('GLASS_FSTOP','8.0'))
    coords,faces,flags,anchor,caps,films=model
    me=bpy.data.meshes.new(NAME)
    me.vertices.add(len(coords));me.vertices.foreach_set('co',coords.ravel())
    me.loops.add(faces.size);me.loops.foreach_set('vertex_index',faces.ravel())
    me.polygons.add(len(faces))
    me.polygons.foreach_set('loop_start',np.arange(0,faces.size,3,dtype=np.int32))
    me.polygons.foreach_set('use_smooth',flags)
    me.materials.append(material(bpy));me.update(calc_edges=True)
    ob=bpy.data.objects.new(NAME,me);scene.collection.objects.link(ob)
    ob.location=anchor;ob.visible_shadow=False
    ob['水珠']=caps;ob['水痕片段']=films
    print('LY2 · rain glass',camera.name,caps,'caps,',films,'films,',len(coords),'vertices',flush=True)

