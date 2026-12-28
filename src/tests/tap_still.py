"""Run from a built campus with PROD=runNN python3 src/tests/tap_still.py."""
from pathlib import Path
from importlib.util import spec_from_file_location,module_from_spec
from collections import Counter
from math import isfinite
import os
script=Path(__file__).resolve().parents[1]/'bake'/'tap_still.py'
spec=spec_from_file_location('still',script)
app=module_from_spec(spec);spec.loader.exec_module(app)


def meshcheck(part):
    edges=Counter()
    for face in part.faces:
        assert len(set(face))>=3
        for i,j in zip(face,face[1:]+face[:1]):
            assert i!=j
            edges[i,j]+=1
    assert all(count==1 and edges[j,i]==1 for (i,j),count in edges.items())
    assert all(isfinite(v) for p in part.verts for v in p)


for mask,duration in [('111',-1.),('100',.304),('011',.424),('111',2.35)]:
    os.environ.update(TAP_TIME='1.72',TAP_MASK=mask,TAP_AFTER=str(duration))
    state=app.snapshot()
    geometry=app.layers(state)
    for part in geometry:meshcheck(part)
    for j in state['jets']:assert j['error']<1e-7
    counts=[len(part.verts) for part in geometry]
    if duration<0:assert all(counts)
    if duration>2:assert not any(counts)
    if 0<duration<1:assert counts[2]>0
    print(mask,duration,counts,'vertices, all volumes closed')
print('PASS · absolute tap geometry, three active jets, two tail states and a fully drained sink.')
