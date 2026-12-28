"""Three individually valved outlets on an injection-moulded PP lab sink.

Luoyang Education Bureau, chemical and biology lab bill, pp. 52–53, 58, 67–68, 74:
https://oss.ly.gov.cn/ueditor/upload/file/20230317/1679045300203036219.pdf#page=58
The fitting is a reconstruction of the stated specification. The controls,
colours, heights and fixture placement were chosen for a legible demonstration.
"""
from geom import *

# The shared action is at the upper valve. Coordinates below are local to
# the sink cabinet. All dimensions in m. Keep the drains and nozzle tips
# identical to the points passed to the real-time flow solver.
MAIN=(.513,0,.965)
DRAIN=(.144,.040,.522)
TIP=(.282,0,1.017)
BRANCHES=((-1,'tapJade','青色侧嘴'),(1,'tapIndigo','蓝色侧嘴'))


def lathe(m,x,y,h,profile,n=16,detail=2):
    mesh_rows(m,[(x,y,h+dz,rad,0) for dz,rad in profile],n,detail)


def mesh_rows(m,rows,n,detail):
    verts=[];faces=[]
    for j,(x,y,z,r,a) in enumerate(rows):
        c,s=cos(a),sin(a)
        for i in range(n):
            u=i*math.tau/n
            verts.append((x+r*cos(u)*c,y+r*sin(u),z+r*cos(u)*s))
            if j:
                lo=(j-1)*n+i;hi=(j-1)*n+(i+1)%n
                faces.append((lo,hi,hi+n,lo+n))
    mesh(m,verts,faces,smooth=True,detail=detail)


def nipple(x,y,z):
    # Raised hose barbs and a visible 10.9 mm bore.
    lathe('tapCoat',x,y,z,[(0,.00545),(.0001,.00679),(.006,.00784),
        (.0063,.00688),(.012,.00811),(.0123,.00736),(.018,.00866),
        (.0184,.00784),(.024,.00927),(.0242,.01198),(.025,.01244),
        (.029,.01248),(.0296,.01184)],14,1)
    lathe('tapChrome',x,y,z,[(.0292,.0115),(.0296,.01216),(.032,.01216),(.0323,.0116)])
    cyl('ink',x,y,z+.00028,.0055,.00062,18,detail=2)
    cyl('tapCoat',x,y,z+.0370,.0112,.010,16,detail=1)


def gooseneck():
    # The swivel is seated above the horizontal stem of the upper tap.
    lathe('tapChrome',.485,0,0,[(.789,.0342),(.793,.0347),(.798,.0344),
        (.802,.0315),(.805,.0218),(.808,.020),(.812,.0199),(.813,.017)])
    # Compression washer over the raised moulded seat of the PP basin.
    cyl('fnCream',.485,0,.7829,.0368,.0158,28,bevel=.0016,detail=1)
    cyl('fnRubber',.485,0,.792,.0358,.003,24,detail=2)
    cyl('tapCoat',.485,0,.897,.0188,.184,22,detail=1)
    lathe('tapCoat',.485,0,0,[(.978,.0186),(.980,.021),(.982,.021),
        (.990,.0205),(.992,.018),(.9925,.0137)])
    cyl('fnRubber',.485,0,.9932,.0165,.0022,20,detail=2)
    rod('tapCoat',(.485,0,.965),(.512,0,.965),.0171,22,detail=1)
    rows=[(.485,0,.994,.014,0),(.485,0,1.052,.014,0)]
    for i in range(1,8):
        a=pi*i/14
        rows.append((.434+.051*cos(a),0,1.052+.051*sin(a),.014,a))
    for i in range(7,15):
        a=pi*i/14
        rows.append((.317+.035*cos(a),0,1.068+.035*sin(a),.014,a))
    rows.append((.282,0,1.056,.014,pi))
    mesh_rows('tapCoat',rows,18,1)
    lathe('tapCoat',.282,0,0,[(1.0535,.0112),(1.055,.0142),(1.058,.0145),(1.059,.0139)])
    nipple(*TIP)
    # Both side taps share the same supply and have their own ceramic stem.
    rod('tapCoat',(.485,-.083,.883),(.485,.083,.883),.014,16,detail=1)
    for s,_,_ in BRANCHES:
        y=s*.103
        # Rounded branch at the back and a smooth downturned end.
        ball('tapCoat',.485,y,.883,.0159,n=16,detail=1)
        rod('tapCoat',(.485,.08*s,.883),(.485,y,.883),.014,18,detail=1)
        r=.019
        bend=[(.485,y,.883,.0125,pi/2)]
        for i in range(6,13):
            a=i*pi/12
            bend.append((.370+r*cos(a),y,.864+r*sin(a),.0125,a))
        mesh_rows('tapCoat',bend,14,1)
        nipple(.351,y,.823)
        cyl('tapCoat',.431,y,.891,.017,.027,20,detail=1)
        cyl('tapChrome',.431,y,.904,.0177,.004,18,detail=2)


def knob(m):
    # The short white inlay turns with the coloured ceramic-stop lever.
    cyl(m,0,0,.004,.022,.022,24,detail=1,bevel=.002)
    cyl('tapChrome',0,0,.0152,.012,.0014,20,detail=2)
    cyl(m,0,0,.0162,.009,.0016,20,detail=2)
    box(m,-.025,0,.005,.047,.018,.018,bevel=.003,detail=1)
    box('white',-.034,0,.0145,.022,.004,.0018,bevel=.00065,detail=2)


def controls():
    with proto('sinkKnob'):
        # Main pivot points out of the counter along X. The other two axes run up Z.
        cyl('tapGold',.003,0,0,.022,.022,24,ry=pi/2,detail=1,bevel=.002)
        cyl('tapChrome',.015,0,0,.011,.002,20,ry=pi/2,detail=2)
        cyl('tapGold',.0163,0,0,.0086,.0014,20,ry=pi/2,detail=2)
        box('tapGold',.004,0,.025,.018,.018,.047,bevel=.003,detail=1)
        box('white',.0136,0,.034,.0018,.004,.022,bevel=.00065,detail=2)
        for s,m,_ in BRANCHES:
            with at(*vec(MAIN,(.431,s*.103,.909))):knob(m)


def strainer():
    x,y,z=DRAIN;r=.023
    lathe('tapChrome',x,y,z,[(0,.036),(.0003,.03575),(.00068,.03455),(.00082,r*1.15),
        (.00058,r*1.067),(.00023,r*1.011),(.00004,r*.992)],36)
    cyl('ink',x,y,z+.00016,.998*r,.00026,32,detail=2)
    verts=[];faces=[];n=48
    radii=[.001,.196,.52,.603,.878,.955,.992]
    for k,u in enumerate(radii):
        for i in range(n):
            a=math.tau*i/n
            verts.append((x+r*u*cos(a),y+r*u*sin(a),z+.00136-(.00041 if k==6 else 0)))
            if not k or (k==2 and i%6>1) or (k==4 and i%4>0):continue
            l=(k-1)*n+i;h=(k-1)*n+(i+1)%n
            faces.append((l,l+n,h+n,h))
    mesh('tapChrome',verts,faces,detail=2)
    cyl('tapChrome',x,y,z+.00136,.0022,.00045,16,detail=2)

def basin():
    # 600 x 500 mm PP drop-in, with a 452 x 362 mm opening and a 272 mm
    # drop to the strainer bed. Raised overflow slot on the upper right.
    u=.234
    box('fnCase',u,0,.276,.580,.478,.485,detail=1)
    for s in (-1,1):
        box('fnCream',u,s*.2155,.625,.6,.069,.302,detail=1,bevel=.00125)
        box('fnCream',u+s*.263,0,.625,.074,.364,.302,detail=1,bevel=.00125)
        box('fnCase',u,s*.235,.778,.60,.030,.032,bevel=.004,detail=2)
        box('fnCase',u+s*.285,0,.778,.030,.460,.032,bevel=.004,detail=2)
    verts=[];faces=[]
    # Same sloping planes as labBowl() in client/tapflow.js.
    for scale,h in [(0,.522),(.92,.5302),(1,.5397),(1.014,.542)]:
        k=len(verts)
        for x,y in [(-.135,-.220),(.315,-.220),(.315,.140),(-.135,.140)]:
            if scale:x,y=x*scale,y*scale
            else:x,y=math.copysign(.0375,x),math.copysign(.0375,y)
            verts.append((.144+x,.040+y,h))
        if k:
            for i in range(4):
                a=k+i;b=k+(i+1)%4
                faces.append((a-4,a,b,b-4))
    faces.append((0,1,2,3))
    mesh('fnCream',verts,faces,detail=1)
    strainer()
    box('tapChrome',.351,.180,.720,.068,.003,.021,bevel=.00125,detail=2)
    for i in range(-3,4):box('ink',.351+i*.008,.17825,.720,.004,.001,.012,detail=2)
    gooseneck()


def build():
    if 'fn_basin' not in S['protos'] or 'sinkKnob' in S['protos']:return
    mat('tapCoat','dce3e3',.216,.048)
    mat('tapChrome','b9c4ca',.194,.852)
    mat('tapGold','da912c',.308,.032)
    mat('tapJade','168675',.333,.037)
    mat('tapIndigo','215f9e',.328,.029)
    with proto('fn_basin'):basin()
    controls()
    ports=[dict(lever=(0,0,0),tip=vec(MAIN,TIP),tag='黄色鹅颈嘴')]
    for s,_,tag in BRANCHES:
        ports.append(dict(lever=vec(MAIN,(.431,s*.103,.909)),tip=vec(MAIN,(.351,s*.103,.823)),tag=tag))
    for area,parts in S['parts'].items():
        for p in parts:
            if p[0]!='i' or p[1]!='fn_basin':continue
            with at(*p[2:5],p[8]):
                S['actions'].append(dict(kind='tap',area=area,p=pt(*MAIN),rz=p[8],proto='sinkKnob',
                   lab=True,sink=vec(MAIN,DRAIN),spout=vec(MAIN,TIP),ports=ports))
    view('lab_taps','三联水嘴',(49.703,73.505,6.011),(48.712,73.777,5.264),fov=43.,
         area='化学实验室 · 二层',
         note='水槽和三联水嘴参考丰李学校采购规格。瞄准三个彩色手柄或对应的水嘴，可分别开关。阀门颜色、位置和流量按演示需要设定。')
