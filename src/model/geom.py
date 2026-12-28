"""Common geometry vocabulary for the Luoyang campus, in metres, Z up.
Data contains only dimensions, materials and placements, independent of the renderer.
See CONTRACT.md for authoring conventions.
"""
import random, math, json, os, sys, time, contextlib
from math import sin,cos,pi,atan2,sqrt,radians,hypot,dist,ceil
from contextlib import contextmanager
S = dict(version=3, mats={},parts={},protos={},views=[],lights=[],actions=[])
P = S['parts'].setdefault('地面',[])
O = (0,0,0,0)
_name='地面'
_proto=False
def mat(name,hex,rough=.65,metal=0,*,kind='plain',scale=1,emit=0,alpha=1):
    if hex[0]!='#': hex='#'+hex
    S['mats'][name]=[hex,rough,metal,kind,scale,emit,alpha]
    return name
def palette():
    for line in """
chalk E7E4DC .82 0 plaster 3
cream E7DDC9 .78 0 plaster 3
white F0EFE9 .62 0 plain 1
panel CBCDD0 .46 .26 metal 1
concrete B9B6AE .84 0 concrete 2.8
cast A3A19C .8 0 concrete 3.0
plinth 868681 .76 0 stone 1.5
roof 9B9B95 .85 0 concrete 3
stair BDBCB5 .59 0 stone 1.2
terrazzo C8C6BC .42 0 terrazzo 1.2
pave B6B3AE .73 0 paving 2.4
darkpave 807F7C .7 0 paving 2.4
granite B8B6B0 .36 0 stone 1.8
asphalt 4B4846 .84 0 asphalt 2.68
brick 865548 .83 0 concrete 1
dirt 63503B .94 0 dirt 2
lawn 668142 .92 0 grass 3
steel C2C6C8 .28 .88 steel 1
alu BABCBD .36 .68 steel 1
frame 868C91 .39 .5 metal 1
rail B9BCC0 .4 .64 metal 1
dark 363B3F .58 .08 plain 1
black 202125 .66 0 plain 1
ink 292420 .42 .25 plain 1
glass B7CFD3 .065 .08 glass 1 0 .18
tint 7E9AAD .11 .16 glass 1 0 .36
shadowglass 354955 .17 .46 glass 1 0 1
blueglass 547993 .14 .38 glass 1 0 .66
mirror E9E9EA .06 1 steel 1
light FFF5E2 .36 0 plain 1 4
lamp FFF9F0 .33 0 plain 1 2
brass 81623A .32 .79 steel 1
gold D6AD62 .3 .74 steel 1
oak BD9568 .54 0 wood 2
wood AC7D54 .56 0 wood 2
walnut 653925 .39 0 wood 2.5
pine D7B986 .56 0 wood 2
ceramic E5E4DF .29 0 plain 1
ivory E9E6DD .82 0 plaster 3
ceiling DEDED8 .84 0 plain 1
tile CCC8C0 .32 0 tile 2.4
fabric 7E8C94 .89 0 textile .6
rubber 27282B .87 0 rubber 1
red B92F2A .55 0 plain 1
blue 295897 .5 .06 plain 1
green 417146 .56 0 plain 1
yellow EABA42 .5 .05 plain 1
line E8E7E0 .73 0 plain 1
collision FF00B4 1 0 plain 1
""".strip().splitlines():
        k,c,r,m,t,d,*o=line.split()
        mat(k,c,float(r),float(m),kind=t,scale=float(d),emit=float(o[0]) if o else 0,alpha=float(o[1]) if len(o)>1 else 1)
palette()
def part(name):
    global P,_name
    assert not _proto
    P=S['parts'].setdefault(name,[])
    _name=name
def pt(x,y,z):
    u,v,w,r=O
    if r==0:return (x+u,y+v,z+w)
    return (x*cos(r)-y*sin(r)+u,y*cos(r)+x*sin(r)+v,z+w)
def vec(a,b):return tuple(j-i for i,j in zip(a,b))
def add(a,b):return tuple(i+j for i,j in zip(a,b))
def lerp(a,b,u):return tuple(i+(j-i)*u for i,j in zip(a,b))
def lin(a,b,n):return [a+(b-a)*i/(n-1) for i in range(n)] if n>1 else ([(a+b)*.5] if n==1 else [])
@contextmanager
def at(x,y,z,rz=0):
    global O
    old=O
    O=(*pt(x,y,z),old[3]+rz)
    try: yield
    finally: O=old
@contextmanager
def proto(name):
    global P,O,_proto
    assert not _proto
    old=P,O
    P=[];O=(0,0,0,0);_proto=True
    try:
        yield
        S['protos'][name]=P
    finally: P,O=old;_proto=False
def inst(name,x,y,z,rz=0,*,scale=1,detail=0):
    if name not in S['protos']:raise KeyError('undefined prototype '+name)
    P.append(['i',name,*pt(x,y,z),scale,scale,scale,rz+O[3],0,0,detail,0,0])
def _store(k,m,x,y,z,sx,sy,sz,rz,ry,rx,d,s,b,*extra):
    if min(sx,sy,sz)<=0: 
        if min(sx,sy,sz) < -1e-5:raise ValueError((_name,m,x,y,z,sx,sy,sz))
        return
    if m not in S['mats']:
        if m.startswith('#'):mat(m,m)
        else:raise KeyError('Unknown material '+m+' in '+_name)
    P.append([k,m,*pt(x,y,z),sx,sy,sz,rz+O[3],ry,rx,d,int(bool(s)),b,*extra])
def box(mat,x,y,z,sx,sy,sz,rz=0,*,ry=0,rx=0,solid=None,bevel=0,detail=0):
    _store('b',mat,x,y,z,sx,sy,sz,rz,ry,rx,detail,solid,bevel)
def cyl(mat,x,y,z,r,h,n=16,*,r2=None,rx=0,ry=0,rz=0,solid=None,detail=0,bevel=0):
    if r2==None:r2=r
    _store('c',mat,x,y,z,max(.00001,r),max(.00001,r2),h,rz,ry,rx,detail,solid,bevel,n)
def ball(mat,x,y,z,r,*,sy=None,sz=None,n=12,solid=None,detail=0,rz=0,ry=0,rx=0):
    _store('s',mat,x,y,z,r,sy or r,sz or r,rz,ry,rx,detail,solid,0,n)
def rod(mat,a,b,r,n=8,*,solid=None,detail=0,r2=None):
    dx,dy,dz=vec(a,b)
    cyl(mat,*lerp(a,b,.5),r,dist(a,b),n,r2=r2,ry=atan2(hypot(dx,dy),dz),rz=atan2(dy,dx),solid=solid,detail=detail)
def beam(mat,a,b,w,h=None,*,solid=None,detail=0,bevel=0):
    dx,dy,dz=vec(a,b)
    box(mat,*lerp(a,b,.5),dist(a,b),w,h if h!=None else w,atan2(dy,dx),ry=-atan2(dz,hypot(dx,dy)),solid=solid,bevel=bevel,detail=detail)
def path(mat,points,r,n=8,*,detail=0,closed=False):
    points=list(points)
    if closed:points.append(points[0])
    for a,b in zip(points,points[1:]):rod(mat,a,b,r,n,detail=detail)
def mesh(mat,verts,faces,*,solid=None,detail=0,smooth=False,uv=None):
    vs=[pt(*v) for v in verts]
    if not vs:return
    x,y,z=(sum(p)/len(p) for p in zip(*vs))
    if mat.startswith('#') and mat not in S['mats']:globals()['mat'](mat,mat)
    if mat not in S['mats']:raise KeyError(mat)
    P.append(['m',mat,x,y,z,1,1,1,0,0,0,detail,int(bool(solid)),0,[[a-x,b-y,c-z] for a,b,c in vs],[list(f) for f in faces],bool(smooth),uv])
def slab(mat,xy,z,h,*,solid=None,detail=0):
    pts=list(xy)
    if pts[0]==pts[-1]:pts.pop()
    if sum(x*v-y*u for (x,y),(u,v) in zip(pts,pts[1:]+pts[:1]))<0:pts.reverse()
    n=len(pts)
    vs=[(x,y,w) for w in [z,z+h] for x,y in pts]
    fs=[[i,(i+1)%n,(i+1)%n+n,i+n] for i in range(n)]+[[0,i+1,i] for i in range(1,n-1)]+[[n,n+i,n+i+1] for i in range(1,n-1)]
    mesh(mat,vs,fs,solid=solid,detail=detail)
def text3d(s,x,y,z,w,h,mat='ink',rz=0,*,font='sans',detail=1,depth=.005,rx=0):
    if str(s).strip():_store('t',mat,x,y,z,w,max(depth,.0001),h,rz,0,rx,detail,0,0,str(s),font)
def rail(a,b,h=1.15,mat='rail',step=.12,*,solid=True,r=.014):
    d=hypot(a[0]-b[0],a[1]-b[1])
    if d<.01:return
    if solid:beam('collision',add(a,(0,0,h/2)),add(b,(0,0,h/2)),.068,(h-.01)*d/dist(a,b),solid=True)
    for z,rr in [(h-.021,.024),(.085,.014)]:rod(mat,add(a,(0,0,z)),add(b,(0,0,z)),rr,n=10)
    c=max(1,round(d/step));q=max(1,round(1.25/step))
    for i in range(c+1):
        x,y,z=lerp(a,b,i/c);major=i%q==0 or i==c
        w=.04 if major else r*1.6
        box(mat,x,y,z+h*.5+(.0 if major else .04),w,w,h-(.02 if major else .10),detail=0 if major else 1)
        if major:box(mat,x,y,z+.02,.082,.082,.04,detail=2)
def stairs(a,b,width,steps,mat='stair',*,thick=.20,rails='both',wall=False):
    dx,dy,dz=vec(a,b);d=hypot(dx,dy);L=dist(a,b);steps=int(steps)
    assert d>0 and dz>0 and steps>0,(a,b)
    with at(*a,atan2(dy,dx)):
        rise=dz/steps; tread=d/steps
        if not wall:beam('concrete',(0,0,-thick*.46),(d,0,dz-thick*.46),width,thick*d/L)
        for i in range(steps):
            h=(i+1)*rise;v=h if wall else rise+.052
            box(mat,(i+.5)*tread,0,h-v/2,tread+.001,width,v)
            box('plinth',i*tread+.04,0,h+.0015,.018,width-.045,.003,detail=2)
        # The walkable plane passes through tread midpoints, with a short
        # overlap at each landing so a round foot clears the top riser.
        lift=min(.078,rise*.47)
        beam('collision',(0,0,lift-thick/2),(d,0,dz+lift-thick/2),width,thick*d/L,solid=True)
        for sign,name in [(1,'left'),(-1,'right')]:
            if rails in ('both',name):
                y=sign*(width*.5-.045);rail((0,y,.09),(d,y,dz+.09),h=1.03)
def view(id,title,eye,target,*,fov=62,area='',mode='walk',note=''):
    if _proto:raise RuntimeError('No views within prototype')
    S['views'].append(dict(id=id,title=title,eye=pt(*eye),target=pt(*target),fov=fov,area=area,mode=mode,note=note))
def light(x,y,z,power,color='#ffecd0',size=1,*,sy=None,when='night'):
    S['lights'].append([*pt(x,y,z),power,color,size,sy or size,when,O[3],_name])
def interact(kind,x,y,z,**kwargs):
    if _proto:raise RuntimeError('No interactions in prototypes')
    if kind=='seat':kwargs['yaw']=kwargs.get('yaw',0)+O[3]
    kwargs['rz']=kwargs.get('rz',0)+O[3]
    S['actions'].append(dict(kind=kind,p=pt(x,y,z),area=_name,**kwargs))
def door(x,y,z,w,h,rz=0,*,style='glass',hinge='left',swing=1,opened=0,label='开门'):
    sign=1 if hinge=='left' else -1
    name='leaf_'+str((round(w,4),round(h,4),style,sign))
    if name not in S['protos']:
        with proto(name):
            x0=sign*w/2; h0=h/2
            m={'wood':'oak','white':'white','blue':'blue','metal':'frame','glass':'alu'}[style]
            for a in [.041,w-.041]:
                box(m,a*sign,0,h0,.078,.054,h-.022,bevel=.003)
            for zz,hh in [(.085,.144),(h-.055,.09)]:box(m,x0,0,zz,w-.16,.054,hh)
            if style=='glass':
                box('glass',x0,0,(h+.057)/2,w-.157,.012,h-.255)
                box('alu',x0,0,.955,w-.156,.05,.085)
                for y0 in [-.077,.077]:
                    rod('steel',(sign*(w-.137),y0,.80),(sign*(w-.137),y0,1.39),.015,n=12,detail=1)
                    for zz in [.83,1.36]:rod('steel',(sign*(w-.137),0,zz),(sign*(w-.137),y0,zz),.011,detail=1)
            else:
                if style=='metal':
                    box(m,x0,0,h0,w-.157,.049,h-.095)
                else:
                    box(m,x0,0,.65,w-.157,.045,1.04)
                    box('tint',x0,0,(h+1.06)*.5,w-.157,.013,h-1.25)
                    box(m,x0,0,1.16,w-.157,.048,.06)
                for side in [-1,1]:
                    box('steel',sign*(w-.114),side*.032,.99,.05,.016,.19,detail=1)
                    rod('steel',(sign*(w-.114),0,1.02),(sign*(w-.114),side*.072,1.02),.018,detail=1)
                    rod('steel',(sign*(w-.114),side*.072,1.02),(sign*(w-.228),side*.072,1.02),.011,detail=1)
            for zz in [.25,h-.25]:cyl('steel',sign*.004,0,zz,.013,.125,detail=1)
    with at(x,y,z,rz):
        interact('door',-sign*w*.5,0,0,proto=name,w=w,h=h,sign=sign,swing=swing,opened=opened,label=label)
def report():
    print('Groups',len(S['parts']),'prototypes',len(S['protos']),'placements',sum(len(p) for p in S['parts'].values()),'prototypes detail',sum(len(p) for p in S['protos'].values()),'views',len(S['views']),'lights',len(S['lights']),'actions',len(S['actions']))
def save(path):
    report()
    with open(path,'w') as f:json.dump(S,f,ensure_ascii=False,separators=(',',':'),allow_nan=False)
