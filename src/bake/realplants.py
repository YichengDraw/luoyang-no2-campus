"""Compact tree meshes. Keep structural limbs, thin paired leaves and short grass."""
import numpy as np, ast,json,gzip
from pathlib import Path
from collections import OrderedDict
dst=Path('web/assets')
base=Path('maps/trees')
tree=ast.parse(Path('src/bake/flora.py').read_text())
palette=next(ast.literal_eval(x.value) for x in tree.body if isinstance(x,ast.Assign) and isinstance(x.targets[0],ast.Name) and x.targets[0].id=='colors')
# The two entrance trees use paired leaflets and their own branch network.
palette['locust']='303B22 485426 667032 77863D'
records={};blob=bytearray()
for name,colors in palette.items():
    m=np.load(base/(name+'.npz'))
    v,n,c,id=[m[t] for t in 'vncm']
    h=float(np.max(v[:,2]))
    parts=[];idx=[];cols=[];shape=None
    if name=='locust':
        f=int(np.sum(id==0));rods=c[:4*f].reshape(-1,4)
        end=int(rods.max())+1
        # Keep the branch tubes. The smallest paired shoots use a two-sided
        # face each instead of a tube eight samples around.
        width=np.linalg.norm(v[rods[:,0]]-v[rods[:,1]],axis=1)
        keep=(width>.00364)
        slim=np.flatnonzero(~keep)
        keep[slim[::4]]=True
        nodes,ii=np.unique(rods[keep].ravel(),return_inverse=True)
        ii=ii.reshape(-1,4);parts.append(v[nodes]);cols.append(np.zeros(len(nodes),int))
        idx.append(np.concatenate([ii[:,[0,1,2]],ii[:,[0,2,3]]]))
        # Reuse the actual midrib, tips and colour indices of the film model.
        leaf=v[end:].reshape(-1,14,3)
        use=np.random.default_rng(314).random(len(leaf))<.82
        blades=leaf[use][:,[0,4,13,6,5]].copy()
        blades+=.064*(blades-blades[:,:1])
        parts.append(blades.reshape(-1,3))
        idx.append(len(nodes)+(np.arange(len(blades),dtype='i')[:,None,None]*5+np.array([[[0,3,4],[3,2,4],[2,1,4],[1,0,4]]])).reshape(-1,3))
        cols.append(np.repeat(id[f::16][use],5))
    elif name in ['tuft','sedge','border','grassfield','grassd']:
        from sward import contour
        step=1 if 'grass' not in name else 6
        leaves=v.reshape(-1,5,3)[::step].copy()
        if step>1:
            # Widen the blade, but keep its root and centreline fixed.
            for a,b in ((0,1),(2,4)):
                width=.197*(leaves[:,b]-leaves[:,a])
                leaves[:,a]-=width;leaves[:,b]+=width
        points,tri,uv,profile=contour(name,leaves)
        parts.append(points);idx.append(tri)
        cols.append(np.repeat(id[::2][::step],len(profile)))
        shape=[round(float(a),5) for a in ((uv-(.5,0))*(2.,1.)).ravel()]
    else:
        f=int(np.sum(id==0));rods=c[:4*f].reshape(-1,4)
        end=int(rods.max())+1
        # Radius at the branch base identifies the twig level.
        take=np.linalg.norm(v[rods[:,0]]-v[rods[:,1]],axis=1)>(.0092 if h>2 else .0034)
        keep=rods[take]
        b,ii=np.unique(keep.ravel(),return_inverse=True)
        parts.append(v[b]);cols.append(np.zeros(len(b),int));ii=ii.reshape(-1,4)
        idx.append(np.concatenate([ii[:,[0,1,2]],ii[:,[0,2,3]]]))
        leaf=v[end:].reshape(-1,5,3)
        # Matched to the silhouettes baked from the same source mesh.
        thinning=1 if h<2 else (2 if name=='sap' else 4)
        keep=np.random.default_rng(619).random(len(leaf))<(1/thinning)
        leaves=leaf[keep]
        center=(leaves[:,0]*.59+leaves[:,2]*.41)[:,None,:]
        leaves=center+(leaves-center)*thinning**.428
        parts.append(leaves.reshape(-1,3))
        idx.append(len(b)+(np.arange(len(leaves),dtype='i')[:,None,None]*5+np.array([[[0,3,4],[3,2,4],[2,1,4],[1,0,4]]])).reshape(-1,3))
        cols.append(np.repeat(id[f::4][keep],5))
    xyz=np.vstack(parts)/h;mats=np.concatenate(cols);faces=np.vstack(idx)
    assert name=='locust' or len(xyz)<65535
    unit=32760/max(1.,float(abs(xyz).max()))
    # Interleaved Int16 position, Int16 material index, Uint16 or Uint32 faces.
    desc=[len(blob),len(xyz),len(faces),round(unit,5),colors.split()]
    if shape:desc.append(shape)
    packed=np.column_stack([np.rint(xyz*unit),mats]).astype('<i2')
    blob+=packed.tobytes()+faces.astype('<u4' if len(xyz)>65535 else '<u2').tobytes()
    records[name]=desc
    print(name,len(xyz),len(faces))
(dst/'branches.json').write_text(json.dumps(records))
(dst/'branches.gz').write_bytes(gzip.compress(bytes(blob),6))
