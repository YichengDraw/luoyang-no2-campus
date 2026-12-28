"""Bake 2D accessibility masks from the model's collision primitives.
Run 'python3 src/bake/bake_navigation.py' after changes to the model.
Requires Python, NumPy, OpenCV. Use --check for the 2-D clearance test.
All dimensions are in scene metres.
Only the 2D intervals and the authored stair connections ship with the app.
"""
import sys, math, json, importlib, base64
from pathlib import Path
import cv2
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'model'))
import geom
from geom import S

# Keep collision footprints only. Rendering is independent of this baker.
store=geom._store
def obstacle(k,m,x,y,z,sx,sy,sz,rz,ry,rx,d,s,b,*extra):
    if s:store(k,m,x,y,z,sx,sy,sz,rz,ry,rx,d,s,b,*extra)
geom._store=obstacle
geom.mesh=lambda *a,**kw:None
flights=[]
stairs=geom.stairs
def log_stair(a,b,width,*args,**kw):
    flights.append((geom._name,geom.pt(*a),geom.pt(*b),width))
    return stairs(a,b,width,*args,**kw)
geom.stairs=log_stair
import build
build.props()
modules='campus teaching resource gym canteen dorm sports garden bikes experience'.split()
# Optional additions may be absent from older scene sources. Build these
# after the main rooms so each contributes both its colliders and viewpoints.
modules.extend(n for n in ('computer','furnishings','closeups','seminar','study_rooms','studio','observations') if (ROOT/'model'/f'{n}.py').is_file())
for name in modules:
    mod=importlib.import_module(name)
    for k in ('mesh','text3d','light'):setattr(mod,k,lambda *a,**kw:None)
    mod.stairs=log_stair
    mod.build()

def rot(x,y,a):
    return math.cos(a)*x-math.sin(a)*y,math.sin(a)*x+math.cos(a)*y

def rectangle(x,y,w,d,a=0):
    return [(x+u,y+v) for u,v in [rot(i*w/2,j*d/2,a) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]]

def bounds(a):
    l,b,r,t=a
    return [(l,b),(r,b),(r,t),(l,t)]

footprints=[]
def flatten(a,label,x=0,y=0,z=0,ang=0,s=1):
    k,m,X,Y,Z,w,d,h,rz,ry,rx=a[:11]
    if k!='i' and not a[12]:return
    xx,yy=rot(s*X,s*Y,ang)
    x+=xx;y+=yy;z+=s*Z;ang+=rz
    if k=='i':
        for item in S['protos'][m]:flatten(item,label,x,y,z,ang,s*w)
        return
    if k in ('c','s'):
        if k=='s': h*=2
        w,d=2*w,2*w
    if abs(ry)+abs(rx)>.000001:
        w,h=(abs(w*math.cos(ry))+abs(h*math.sin(ry)),abs(h*math.cos(ry))+abs(w*math.sin(ry)))
        d,h=(abs(d*math.cos(rx))+abs(h*math.sin(rx)),abs(h*math.cos(rx))+abs(d*math.sin(rx)))
    w*=s;d*=s;h*=s
    footprints.append((label,m,rectangle(x,y,w,d,ang),z-h/2,z+h/2,x,y,w,d,abs(ry)+abs(rx)>.001))
for name,ls in S['parts'].items():
    for a in ls:flatten(a,name)

# Both the as-built hold-open angle and the fully open pose are physical
# obstacles. Closed leaves can be opened by the user.
doors=[]
for a in S['actions']:
    if a['kind'] not in ('door','slide'):continue
    x,y,z=a['p'];ang=a['rz'];w=a['w'];h=a['h'];sgn=a.get('sign',1)
    if a['kind']=='slide':
        if a.get("dx"): doors.append((x,y,z,ang,w,True))
        footprints.append((a["area"],"gate",rectangle(x+a["dx"],y,w,.11,ang),z,z+h,x+a["dx"],y,w,.11,False))
        continue
    offset=rot(sgn*w/2,0,ang)
    doors.append((x+offset[0],y+offset[1],z,ang,w,False))
    initial=float(a.get('opened',0))
    poses=(1.,initial) if .46<initial<.999 else (1.,)
    for fraction in poses:
        r=ang+sgn*a.get('swing',1)*math.pi*.49*fraction
        off=rot(sgn*w*.5,0,r)
        footprints.append((a['area'],'door',rectangle(x+off[0],y+off[1],w,.064,r),z,z+h,x+off[0],y+off[1],w,.064,False))

def numeric_level(x,y,z):
    if 19<x<77 and 264<y<344 and 4.9<z<6.9:return 1
    if 23<x<70 and 177<y<251 and 4.9<z<6.9:return 1
    return max(0,min(4,round((z-.18)/4.2)))

U=8
projected=[[] for _ in range(5)]
has_room_view=any(v['id'] in ('chalk','sash') and v['mode']!='fly' for v in S['views'])

def room_aisles(free,seen,obs,x0,y0,boxes):
    # Narrow gaps at the lectern and along the classroom window wall
    # disappear after grid rounding. Recheck candidate cell centres
    # against the exact oriented obstacles here, retaining the original
    # 1/8 m index, floor coverage and 0.273 m controller clearance.
    xs=slice(round((-50.5-x0)*U),round((-41.75-x0)*U)+1)
    ys=slice(round((34.125-y0)*U),round((38.875-y0)*U)+1)
    jj,ii=np.mgrid[ys,xs]
    xx,yy=x0+ii/U,y0+jj/U
    ok=(seen[ys,xs]!=0)&(obs[ys,xs]==0)
    for x,y,w,d,c,s in boxes:
        dx,dy=xx-x,yy-y
        u=np.maximum(0,np.abs(dx*c+dy*s)-w/2)
        v=np.maximum(0,np.abs(dy*c-dx*s)-d/2)
        # The two safe columns at x=-42.000 and -41.875 keep the route
        # centred between desk and board. Allow 18 mm beyond the player.
        ok&=u*u+v*v>=(.273+.018)**2
    # The continuous row at y=38.75 leads to the middle sash. Stay clear
    # of the larger desk near the front, which interrupts the aisle.
    lectern=(xx>=-43.25)&(yy<=37.25)
    window=(yy>=38.5)&(xx< -43.25)
    free[ys,xs]|=ok & (lectern|window)

def makefloor(level):
    # Pixel centre at a multiple of 1/U metre. A fixed cell pitch permits
    # sub-metre doors without triangulating around all individual desks.
    x0,y0,x1,y1=[(-129,-18,201,374),(-116,13,82,345),(-116,14,73,163),
                 (-116,14,-13,153),(-116,14,-13,153)][level]
    shape=(round((y1-y0)*U)+1,round((x1-x0)*U)+1)
    seen=np.zeros(shape,'uint8');obs=np.zeros_like(seen)
    room_boxes=[] if level==2 and has_room_view else None
    def fill(arr,pts,val=1):
        vec=np.int32([((x-x0)*U*8,(y-y0)*U*8) for x,y in pts])
        cv2.fillPoly(arr,[vec],val,shift=3)
    if not level:
        fill(seen,S['outline'])
        fill(seen,bounds((-31.5,-15.3,21.1,1.94)))
        for p in [(-110,223,-64,237.3),(-110,241,-64,254),(-107,290.9,-44,299),
                  (-99,329,-50,342),(-32,221,-22,238),(-32,249,-22,296),
                  (11,261,17.91,298),(79,20,96,62),(101,20,118,62),(76,83,85,112),
                  (111,302,124,339),(-105,168,-73.7,179.31),(-61,168,-28.4,179.32),
                  (-17,168,-1.3,179.31),(3.91,168,17.31,179.3),(37.42,169.42,66.73,180.77),
                  (-25,315,-14.4,345),(1.413,315,12.84,345),(111.9,345.34,124.21,355.62),
                  (19,180.9,31.5,185.55),(-5.5,8.21,5.5,10.31),(-2.55,10.4,2.55,14.65),
                  (-31.25,-.27,-7.87,.31),(11.05,-.12,21.09,.24),
                  (-119,-10.6,-29.99,.11),(19.44,-11.0,117.,-3.71)]:
            fill(obs,bounds(p))
        for x in (-5.85,5.85):
            for a,b in ((21.4,49.85),(54,76),(86,107),(111,125.1),(135,154)):
                fill(obs,bounds((x-1.53,a,x+1.53,b)))
        for yy in (56.5,105.5):
            for l,r in ((-94.32,-67.54),(-61.56,-43.46)):
                for a,b in ((yy-11.83,yy-2.41),(yy+2.41,yy+11.83)):
                    fill(obs,bounds((l,a,r,b)))
        for a in S['actions']:
            if a['kind']=='bicycle':
                fill(obs,rectangle(*a['p'][:2],.49,1.77,a['rz']))
    for label,m,p,lo,hi,x,y,w,d,sloping in footprints:
        if x<x0-max(w,d) or y<y0-max(w,d) or x>x1+max(w,d) or y>y1+max(w,d):continue
        z=.18+4.2*level
        if '餐厅' in label:
            z=(.45,5.88,11.31,16.74,22.17)[level] if 23.58<x<72.42 and 268.43<y<340.57 else (0,5.88,11.31,16.74,22.17)[level]
        if '教工公寓' in label and level==1:z=4.23
        if '体育馆' in label and level==1:z=4.68 if '主看台' in label else 5.7
        if not level and '陈冬科技馆' in label:z=.78
        if level and abs(hi-z)<.09 and not sloping and hspan(w,d):
            fill(seen,p)
            continue
        if not level:
            # Outdoor slabs, raised museum/cafeteria floors and the three
            # sets of four shallow entrance steps are all passable at grade.
            low=.255 if z<=.2 else z+.172
            if '陈冬科技馆' in label and sloping and hi<1.:continue
            if '餐厅' in label and hi<=.47:continue
            # One 168 mm riser. The piano, bench and back wall still obstruct walking.
            if label=='艺术楼 · 琴台' and hi<=z+.170:continue
        else: low=z+.189
        if hi<=low or lo>=z+1.76:continue
        # A small pad offsets rounding at both cell boundaries. This leaves
        # room beside an open door without removing narrow classroom aisles.
        # Use a finer allowance in the fifth-floor aisle between the desks.
        pad=.023 if level==4 else .078
        angle=math.atan2(p[1][1]-p[0][1],p[1][0]-p[0][0])
        padded=rectangle(x,y,w+pad,d+pad,angle)
        fill(obs,padded)
        if room_boxes is not None and abs(x+46.)<max(w,d)+5 and abs(y-36.6)<max(w,d)+3:
            room_boxes.append((x,y,w,d,math.cos(angle),math.sin(angle)))
        if '--check' in sys.argv:
            ax,ay=p[1][0]-p[0][0],p[1][1]-p[0][1]
            projected[level].append([round(x,5),round(y,5),round(w/2,5),round(d/2,5),round(ax/w,6),round(ay/w,6),label+' '+m])
    if not level:
        # Keep the route on the three stairs to the raised museum plinth.
        for rec in [(24.85,46.04,28.45,46.21),(24.85,58.05,28.45,58.21),
                    (28.52,34.9,39.27,35.13),(43.45,34.9,69,35.13),
                    (28.52,71.9,39.27,72.12),(43.45,71.9,69,72.12)]:
            fill(obs,bounds(rec))
    clear=cv2.distanceTransform(seen*(1-obs),cv2.DIST_L2,cv2.DIST_MASK_5)/U
    free=(clear>.282).astype('uint8')
    if room_boxes is not None:room_aisles(free,seen,obs,x0,y0,room_boxes)
    n,colors,stats,_=cv2.connectedComponentsWithStats(free,connectivity=4)
    return x0,y0,clear,colors,stats

def hspan(w,d):return min(w,d)>.19
levels=[makefloor(i) for i in range(5)]
if '--check' in sys.argv:
    import subprocess
    test=ROOT/'tests/check_clearance.mjs'
    result=subprocess.run(['node',str(test)],input=json.dumps(projected).encode())
    sys.exit(result.returncode)
def sample(l,x,y):
    x0,y0,D,K,B=levels[l]
    i=round((x-x0)*U);j=round((y-y0)*U)
    if 0<=i<D.shape[1] and 0<=j<D.shape[0]:return round(float(D[j,i]),2),int(K[j,i])
    return 0,0
def closest(l,x,y,r=2.3):
    x0,y0,D,K,B=levels[l]
    i=round((x-x0)*U);j=round((y-y0)*U)
    m=math.ceil(r*U)
    x0p=max(0,i-m);x1p=min(D.shape[1],i+m+1);y0p=max(0,j-m);y1p=min(D.shape[0],j+m+1)
    if x1p<=x0p or y1p<=y0p:return None
    s,t=np.where(K[y0p:y1p,x0p:x1p]>0)
    if len(s)==0:return None
    s+=y0p;t+=x0p;b=(s-j)**2+(t-i)**2;v=np.argmin(b)
    return (x0+t[v]/U,y0+s[v]/U,int(K[s[v],t[v]]),round(float(np.sqrt(b[v])/U),3))


def extend(a,b,d):
    x,y,z=b;dx=x-a[0];dy=y-a[1];l=math.hypot(dx,dy)
    return (x+d*dx/l,y+d*dy/l,z)
def paths():
    entries=[]
    for j,(name,a,b,w) in enumerate(flights):
        if b[2]-a[2]<1.:continue
        if '主看台' in name:
            knots=[extend(b,a,.81),a,b,extend(a,b,.382)]
            entries.append((name,0,1,knots))
            continue
        if j+1>=len(flights):continue
        nameB,c,d,_=flights[j+1]
        if not(name==nameB and abs(c[2]-b[2])<.01):continue
        l=numeric_level(*a);m=numeric_level(*d)
        if m==l or abs(a[2]-.18-4.2*l)>1.:continue
        if '餐厅' in name:
            knots=[extend(b,a,.83),a,b,c,d,extend(c,d,1.046)]
        else:
            knots=[extend(b,a,.93),a,b,extend(a,b,.855),extend(d,c,.855),c,d,extend(c,d,.94)]
        entries.append((name,l,m,knots))
    return entries

def rects(l):
    x0,y0,D,K,B=levels[l]
    live={};rs=[]
    free=(K>0).astype('uint8')
    for j,row in enumerate(free):
        new={}
        for a,b in np.flatnonzero(np.diff(np.r_[0,row,0])).reshape(-1,2):
            ab=(int(a+x0*U),int(b+x0*U))
            new[ab]=live.get(ab,int(j+y0*U))
        for k in live.keys()-new.keys():
            rs.append((k[0],live[k],k[1],int(j+y0*U)))
        live=new
    return rs


edges=paths()
reachable={k:set() for k in range(len(levels))}
reachable[0].add(sample(0,0,0)[1])
for _ in range(5):
    for name,l,m,q in edges:
        left=sample(l,*q[0][:2])[1];right=sample(m,*q[-1][:2])[1]
        assert left*right,(name,q[0],q[-1],left,right)
        if left in reachable[l]: reachable[m].add(right)
        if right in reachable[m]: reachable[l].add(left)
for k,(_,_,_,K,_) in enumerate(levels):
    K[~np.isin(K,list(reachable[k]))]=0

# In the auditoria the raked seats have different foot heights from the
# lobby. Stop at the labelled upper doors instead of crossing the rows.
hall={
    'lectern':(-9.87,236.,'二号报告厅门口 · 入厅后沿侧廊走到讲台'),
    'lecture':(-9.87,236.,'二号报告厅门口 · 按 E 开门'),
    'lecture_one':(-10.87,268.,'一号报告厅门口 · 按 E 开门'),
    'field_wide':(69.62,241.22,'沿看台上层平台看向球场')
}
destinations={}
for v in S['views']:
    if v['mode']=='fly':continue
    id=v['id']; x,y,z=v['eye']; z-=1.62
    # Camera eye minus 1.62 m puts computer on floor index 1 (4.38 m)
    # and chalk on index 2 (8.58 m), using their real room coordinates.
    l=numeric_level(x,y,z);hint=''
    if id=='laboratory' and not sample(l,x,y)[1]:
        hall[id]=(45.48,79.55,'实验教室门口 · 按 E 开门')
    if id in hall: x,y,hint=hall[id]
    if not sample(l,x,y)[1]:
        p=closest(l,x,y,2)
        if not p:
            if id in ('computer','chalk','chemistry','biology','stackstair','stackcafe','sash','workshop','circuit','seminar','recording','director','scope','staff_room'):
                raise ValueError(f'No connected aisle at {id}: {(x,y,z)}')
            print('no walkable position near',v['id'],x,y,z)
            continue
        x,y,_,_=p
    if id in hall and id!='laboratory': z=4.68 if id=='field_wide' else 4.38
    if z<.14: z=0
    level='室外' if z<.14 else '一二三四五'[l]+'层'
    if id=='field_wide':level='看台上层'
    d=dict(id=id,title=v['title'],floor=l,level=level,p=[round(float(a),3) for a in (x,y,z)])
    if hint: d['hint']=hint
    destinations[id]=d

def vector(q):
    return [[round(f,4) for f in xyz] for xyz in q]
stairs_data=[[l,m,vector(q),name.split(' ·')[0]] for name,l,m,q in edges]
doors_data=[]
for x,y,z,a,w,slide in doors:
    l=numeric_level(x,y,z)
    if sample(l,x,y)[1] or closest(l,x,y,.4):
        doors_data.append([l,round(x,3),round(y,3),round(math.cos(a),4),round(math.sin(a),4),round(w*.5,3)]+([1] if slide else []))

def encode(l):
    # Axis-aligned, half-open rectangles [x0,y0,x1,y1], 1/8m.
    b=np.array(rects(l),dtype='<i2').tobytes()
    return base64.b64encode(b).decode('ascii')
arrays=[encode(i) for i in range(len(levels))]
def js(obj):return json.dumps(obj,separators=(',',':'),ensure_ascii=False)
target=ROOT/'client/navigation.js'
marker='// WALK DATA'
head=target.read_text().split(marker)[0].rstrip() if target.exists() else ''
with target.open('w') as f:
    f.write(head+'\n\n'+marker+' · generated from the model colliders by bake_navigation.py\n')
    f.write('export const NAV_DESTINATIONS = {\n')
    for name,d in destinations.items():
        f.write('    '+js(name)+':'+js(d)+',\n')
    f.write('};\nconst STAIRS = [\n')
    for row in stairs_data:f.write('    '+js(row)+',\n')
    f.write('];\nconst DOORS = [\n')
    for j in range(0,len(doors_data),4):
        f.write('    '+js(doors_data[j:j+4])[1:-1]+',\n')
    f.write('];\nconst BANDS = [\n')
    for row in arrays:
        f.write('    '+js(row)+',\n')
    f.write('];\n')
print(len(destinations),'walks,',len(stairs_data),'flights,',len(doors_data),'door leaves,',sum(len(row) for row in arrays),'encoded bytes')

