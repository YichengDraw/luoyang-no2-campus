"""One planar light page for the running track, turf, lines and small props.
These surfaces are meshes, while the room transport charts are on box faces.
Area light spread uses the same cone law as the field rig in Cycles. No lux
measurement was available. The result is a relative direct-light estimate.
"""
from math import sin,cos,tan,radians
import numpy as np
from scipy.ndimage import gaussian_filter

_SIZE=512
_F=np.float32


def _field_page(triangles,lights):
    from embreex import rtcore_scene as EC
    from embreex.mesh_construction import TriangleMesh
    # All possible occluders between the surface and the four cross arms.
    lo,hi=_F((67.,71.,.074)),_F((197.,329.,15.82))
    keep=np.logical_and(triangles.max(axis=1)>=lo,triangles.min(axis=1)<=hi).all(axis=1)
    tri=np.ascontiguousarray(triangles[keep],dtype='f')
    scene=EC.EmbreeScene()
    geo=TriangleMesh(scene,tri)
    x,y=np.meshgrid(68.+(np.arange(_SIZE)+.5)*.25,72.+(np.arange(_SIZE)+.5)*.5)
    points=_F(np.column_stack([x.ravel(),y.ravel(),np.full(x.size,.101)]))
    moment=np.zeros((len(points),4),'f')
    for x,y,z,q,_,_,_,period,rz,_ in lights:
        _,a,b=period.split(':')
        tilt=radians(float(a));angle=radians(float(b)*.5);edge=tan(angle)
        direction=_F((sin(rz)*cos(tilt),-cos(rz)*cos(tilt),-sin(tilt)))
        rays=_F([x,y,z])-points
        d2=(rays*rays).sum(axis=1)
        d=np.sqrt(d2)
        rays/=d[:,None]
        c=-(rays*direction).sum(axis=1)
        choose=c>cos(angle)
        ci=c[choose]
        spread=np.maximum(0.,edge*ci-np.sqrt(np.maximum(0.,1.-ci*ci)))/(edge-angle)
        # Use the real frame, seats, trees' supports, goals and railings from
        # the assembled scene. The light and the grass have a small origin bias.
        vis=scene.run(points[choose],rays[choose],query='DISTANCE')>d[choose]-.035
        watt=q*spread*vis/d2[choose]
        moment[choose,:3]+=watt[:,None]*rays[choose]
        moment[choose,3]+=watt
    # First moment preserves the direction of the light on rounded surfaces.
    moment=gaussian_filter(moment.reshape(_SIZE,_SIZE,4),(.42,.73,0.),mode='nearest',truncate=2.3)
    total=np.maximum(moment[...,3],1.e-6)
    t=np.empty_like(moment)
    t[...,0]=np.sqrt(np.maximum(moment[...,2],0.)/12.)
    t[...,1:3]=.5+.5*moment[...,:2]/total[...,None]
    t[...,3]=np.sqrt(total/36.)
    if not np.isfinite(t).all():raise ValueError('Non-finite pitch illumination')
    page=np.rint(np.clip(t,0.,1.)*255).astype('u1')
    # Outside the fade of the playing area. Existing charts use even bytes.
    page[-1,-1]=[70,76,68,49]   # FLD1
    return page


def append_field(atlas,triangles,lights):
    bank=[row for row in lights if row[7].startswith('field:')]
    if not bank:return atlas
    field=_field_page(triangles,bank)
    print('Pitch lights:',len(bank),'fixtures, 1 page, previous sheets',len(atlas),flush=True)
    return np.concatenate((atlas,field[None,:,:,:]))

