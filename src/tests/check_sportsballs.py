"""CPU checks for both leather shells, independent of Blender and WebGL."""
from collections import Counter
from math import hypot, pi
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'model'))
import sportsball as ball
from geom import S,add,vec

def check(kind,r):
    vertices=set()
    edges=Counter()
    volume=0
    triangles=0
    face_count=0
    smallest=r
    largest=0
    for row in S['protos']['sp_'+kind]:
        if row[0]!='m':continue  # valve cylinders
        v=[add(row[2:5],p) for p in row[14]]
        uv=row[17]
        assert len(uv)==len(v) and len(set(uv))>10
        rounded=lambda p:tuple(round(x,5) for x in p)
        web=[add(rounded(row[2:5]),rounded(p)) for p in row[14]]
        for f in row[15]:
            face_count+=1
            loop=[tuple(round(x,8) for x in v[j]) for j in f]
            for a,b in zip(loop,loop[1:]+loop[:1]):
                vertices.add(a)
                edges[tuple(sorted((a,b)))]+=1
                smallest=min(smallest,hypot(*a));largest=max(largest,hypot(*a))
            for j in range(1,len(f)-1):
                tri=[f[0],f[j],f[j+1]]
                for points in [v,web]:
                    a,b,c=(points[k] for k in tri)
                    normal=ball.cross(vec(a,b),vec(a,c))
                    measure=ball.dot(normal,a)
                    assert measure>0,(kind,row[1],f)
                    if points is v:volume+=measure/6
                triangles+=1
    assert all(n==2 for n in edges.values())
    assert len(vertices)-len(edges)+face_count==2
    ratio=volume/(4*pi*r**3/3)
    assert .98<ratio<1.01
    assert r-.002<smallest<r-.001
    assert r-.0002<largest<r+.0002
    print(kind,triangles,'triangles, volume fraction',round(ratio,5),'surface radii',round(smallest,6),round(largest,6))

if __name__=='__main__':
    S['actions']=[{'kind':'basketball'},{'kind':'football'},{'kind':'book','proto':'book'}]
    ball.attach()
    assert [a['proto'] for a in S['actions']]==['sp_basketball','sp_football','book']
    check('basketball',.120)
    check('football',.1099)
