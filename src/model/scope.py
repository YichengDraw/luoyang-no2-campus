"""One working station on the near aisle of the biology classroom.

The catalogue-style school instrument is defined in microscope.py. Split
only the selected student's instance so the filmed station across the aisle
and every other instrument keep their original mesh. Examples are printed
paper and an invented thread weave, not recordings or measurements.
"""
from math import radians,cos,sin,pi
from geom import S,part,proto,at,view,interact,mat
import microscope as instrument

STATION=(30.608,74.083,.961)
SCALE=.83
ORIGIN=(0.,0.,0.)
def _mm(*v):return [x*.001 for x in v]

def _station():
    for parts in S['parts'].values():
        for i,a in enumerate(parts):
            if a[0]=='i' and a[1]=='rc_microscope' and all(abs(m-u)<.0001 for m,u in zip(STATION,a[2:5])):
                assert abs(a[5]-SCALE)<1e-6 and cos(a[8])<-.999
                return parts,i
    raise ValueError('Biology station missing. Register scope after resource and furnishings.')

def _samples():
    # Two neighbours under the same cover slip, centred 5.40 mm apart.
    # Their positions also drive the live stage and eyepiece in scope.js.
    p=instrument.plate
    y=instrument.AXIS
    p('mlSlip',(0,y,133.107),(5.16,4.08,.11),.05,3)
    instrument.word('二高',(0,y,133.171),1.39,.64,'mlInk',pitch=-pi/2,level=3)
    for s in (-1,1):
        p('mlRed',(0,y+s*1.138,133.169),(3.1,.038,.01),level=3)
    mat('mlThreadBlue','216475',.78,kind='plain')
    mat('mlThreadOat','d6ab72',.83,kind='plain')
    for i in range(15):
        u=(i-7)*.31
        p('mlThreadBlue',(5.4+u,y,133.110),(.257,4.67,.081),level=3)
        p('mlThreadOat',(5.4,y+u,133.142),(4.67,.246,.076),level=3)
        for j in range(i%2,15,2):
            p('mlThreadBlue',(5.4+u,y+.31*(j-7),133.188),(.238,.345,.035),level=3)

def _split():
    with proto('scope_stand'):
        instrument.base()
        instrument.arm()
        instrument.head()
    with proto('scope_turret'):instrument.turret()
    with proto('scope_coarse'):instrument.focus_wheels()
    with proto('scope_stage'):instrument.platform()
    with proto('scope_slide'):_samples()
    pro=S['protos']
    coarse=pro['scope_coarse']
    pro['scope_fine']=[p for p in coarse if p[4]<121*instrument.UNIT]
    coarse[:]=[p for p in coarse if p[4]>=121*instrument.UNIT]
    # Retain the original glass slide, label, edge, and cover. The decorative
    # stain on the generic instrument is replaced on this one slide only.
    stage=pro['scope_stage']
    for p in stage[:]:
        if p[1] in ('mlStain','mlDye'):
            stage.remove(p)
        elif (p[1] in ('mlSlip','mlEdge','mlGlass') or
              (p[1]=='mlTrim' and abs(p[4]/instrument.UNIT-133.26)<.01) or
              (p[0]=='t' and p[14]=='01')):
            pro['scope_slide'].append(p)
            stage.remove(p)
    # A single close instrument retains knurling, colour rings, tick marks
    # and the original objective markings at runtime as well as offline.
    for name in ('stand','coarse','fine','turret','stage','slide'):
        for p in pro['scope_'+name]:
            if p[11]==4:p[11]=3

def add_view():
    parts,i=_station()
    a=parts.pop(i)
    _split()
    part('生物实验室 · 显微观察')
    c=cos(radians(25));s=sin(radians(25))
    pivot=_mm(0,instrument.AXIS+20.7*c,178.55+20.7*s)
    with at(*a[2:5],a[8]):
        for key,center,axis in (
            ('stand',ORIGIN,ORIGIN),('coarse',_mm(0,63,151),(1,0,0)),
            ('fine',_mm(0,55,91),(1,0,0)),('turret',pivot,(0,-s,c)),
            ('stage',ORIGIN,ORIGIN),('slide',ORIGIN,ORIGIN)):
            interact('scope',0,0,0,proto='scope_'+key,scale=a[5],
                     member=key,pivot=center,axis=axis)
    view('scope','显微观察',(30.84,75.265,1.80),(30.608,74.11,1.129),
         area='生物实验室 · 一层',fov=58.5,
         note='在门边的学生实验台观察“二高”印刷字与织物。显微镜参考通用教学仪器，标本和目镜图像由程序绘制。')
