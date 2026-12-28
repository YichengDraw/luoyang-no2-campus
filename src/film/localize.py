"""Resolve a rendered scene with a relocated texture directory."""
from pathlib import Path
import bpy,os
root=Path.cwd()
absent=[];n=0
for im in bpy.data.images:
    if im.source!='FILE' or im.packed_file or not im.filepath:continue
    original=Path(bpy.path.abspath(im.filepath))
    if original.exists():continue
    newpath=None
    for k in ('maps','assets',os.environ['PROD']):
        if k in original.parts:
            newpath=root/k/Path(*original.parts[original.parts.index(k)+1:])
            if not newpath.is_file():newpath=None
            break
    if newpath is None:
        found=[p for k in ('maps','assets',os.environ['PROD']) for p in (root/k).rglob(original.name)]
        if len(found)==1:newpath=found[0]
    if newpath is None:absent.append(str(original));continue
    im.filepath=str(newpath)
    im.reload();n+=1
print('Relocated',n,'missing',len(absent),absent[:10],flush=True)
if absent:raise FileNotFoundError(absent[0])
if os.environ.get('LOCALSAVE'):
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=os.environ['LOCALSAVE'],compress=False,relative_remap=True)
