"""Two adjacent mechanical exhibits in the Chen Dong museum.

School visit, https://www.rmfzw.org.cn/article/0/267718, image 5. The orange
collars, clear enclosures, steel ball, gears, small blue crank and cream
instruction plates follow the picture. The tooth count, dimensions, hidden
magnetic drive and 3:1 curve are functional interpretations.
"""
from geom import *
from math import acos, tan

TAU=2*pi
TEETH=90
PINION=30
R=.213
r=R*PINION/TEETH
DIST=R-r
TOP=.838
CY=.058
OFFSET=.392
RZ=-.548
CX,CY0=39.50,56.63
Z0=.780
BALL=.025
DISH=.211
DISH_Z=.0295
DISH_K=1.66
PEN=.1755
PHASE=.226

def _palette():
    for name,rgb,rough,metal,kind in [
       ('Porcelain','F6F5EA',.36,.04,'plain'), ('Edge','D6D9D8',.47,.14,'metal'),
       ('Seal','24282E',.55,.02,'rubber'),('Bank','E84D1D',.31,.11,'plain'),
       ('Drive','F66A24',.34,.04,'plain'),('Amber','FF9B39',.35,.10,'plain'),
       ('Groove','AB3817',.49,.11,'plain'),('Spoke','EE6A2A',.35,.06,'plain'),
       ('Blue','2858A9',.29,.15,'plain'),('Navy','253E77',.38,.17,'plain'),
       ('Dish','787881',.22,.88,'steel'),('Ball','C5CBD0',.108,.96,'steel'),
       ('Chrome','D7D6D4',.181,.89,'steel'),('Bearing','756856',.23,.81,'steel'),
       ('Sticker','F6EDC6',.56,.02,'plain'),('Paper','FFFBEA',.54,.01,'plain'),
       ('Corner','F6D66A',.51,.08,'plain'),('Ink','2B313B',.72,.03,'plain'),
       ('Heading','9A6219',.49,.11,'plain'),('Guide','142961',.53,.13,'plain')]:
        mat('sc'+name,rgb,rough,metal,kind=kind,scale=.275)
    # The flat guard faces the atrium skylight. A low-reflection clear sheet
    # keeps the pinion visible under it. The cut edge retains its brighter line.
    mat('scSheet','9AB1BD',.31,.06,kind='plain',alpha=.019)
    mat('scPMMA','E9F4FA',.072,.025,kind='glass',alpha=.113)
    mat('scCut','C8D6E1',.168,.12,kind='glass',alpha=.411)
    mat('scHandle','B9D5DD',.118,.13,kind='glass',alpha=.266)

def _lathe(m,points,n=64,*,wrap=False,level=1,smooth=True):
    # Run from the inner lip down the bore, up the outside, then in on top.
    verts=[(d*cos(a),d*sin(a),h) for d,h in points for a in lin(0,TAU,n+1)[:-1]]
    faces=[]
    for k in range(len(points) if wrap else len(points)-1):
        j=(k+1)%len(points)
        faces.extend((k*n+i,k*n+(i+1)%n,j*n+(i+1)%n,j*n+i) for i in range(n))
    mesh(m,verts,faces,detail=level,smooth=smooth)

def _ring(m,ri,ro,base,height,n=64,level=1):
    _lathe(m,[(ri,base+height),(ri,base),(ro,base),(ro,base+height)],n,wrap=True,level=level,smooth=False)

def _roundrect(m,x,y,z,w,d,h,corner,level=1):
    pts=[]
    for p in range(4):
        for a in lin(p*pi/2,(p+1)*pi/2,6):
            pts.append((x+(w*.5-corner)*(1 if p in (0,3) else -1)+corner*cos(a),
                        y+(d*.5-corner)*(1 if p<2 else -1)+corner*sin(a)))
    slab(m,pts,z,h,detail=level)

def _bolt(x,y,z,radius=.006):
    cyl('scChrome',x,y,z+.0012,radius,.0024,12,bevel=.0007,detail=2)
    for a in (pi/4,3*pi/4):
        box('scSeal',x,y,z+.00242,1.21*radius,.245*radius,.00023,rz=a,detail=3)

def _case():
    # Seamed pair of wheeled exhibit bases with a rounded rim and shadow line.
    for u in (-.304,.304):
        for v in (-.281,.281):
            cyl('scChrome',u,v,.069,.022,.048,10,detail=2)
            cyl('scSeal',u,v,.042,.042,.031,14,rx=pi/2,detail=2)
            cyl('scEdge',u,v,.042,.022,.037,12,rx=pi/2,detail=2)
    box('scSeal',0,0,.109,.704,.711,.072,bevel=.016,detail=1)
    box('scEdge',0,0,.449,.726,.727,.647,bevel=.018)
    box('scPorcelain',0,-.370,.456,.683,.017,.596,bevel=.011,detail=1)
    box('scPorcelain',0,.370,.456,.681,.016,.594,bevel=.01,detail=1)
    for side in (-1,1):
        box('scPorcelain',.364*side,0,.45,.012,.686,.59,bevel=.005,detail=1)
    box('scSeal',0,.0,.776,.765,.779,.042,bevel=.014,detail=1)
    _roundrect('scPorcelain',0,0,TOP-.052,.778,.805,.052,.027,level=0)
    cyl('scChrome',.265,-.383,.692,.011,.008,14,rx=pi/2,detail=2)
    box('scSeal',.265,-.388,.692,.002,.001,.012,detail=2)
    box('collision',0,0,TOP/2,.778,.805,TOP,solid=True)

def _plate(title,first,second,sub):
    box('scBlue',0,-.381,.440,.465,.010,.206,bevel=.005,detail=1)
    text3d(title,0,-.387,.461,.259,.071,'scPorcelain',font='bold',detail=1,depth=.001)
    text3d(sub,0,-.387,.393,.249,.021,'scPorcelain',font='mono',detail=2,depth=.001)
    y=-.322
    _roundrect('scSticker',0,y,TOP+.00007,.680,.135,.00168,.010)
    _roundrect('scPaper',0,y,TOP+.00188,.671,.127,.00053,.009)
    for sign in (-1,1):
        verts=[(.334*sign,y-.049,TOP+.00257),(.277*sign,y-.057,TOP+.00257),
               (.334*sign,y+.053,TOP+.00257)]
        mesh('scCorner',verts,[(0,1,2) if sign<0 else (0,2,1)],detail=2)
    for j,(left,right) in enumerate([('试一试',first),('想一想',second)]):
        v=y+.0228-.0456*j
        cyl('scCorner',-.278,v,TOP+.0027,.0089,.0006,12,detail=2)
        text3d(left,-.229,v,TOP+.0032,.063,.019,'scHeading',font='bold',depth=.00045,rx=-pi/2,detail=2)
        text3d(right,.006,v,TOP+.0032,min(.38,len(right)*.020),.0195,'scInk',font='bold',depth=.00045,rx=-pi/2,detail=1)
    # Printed curved arrow and three dark marks, visible through the cover.
    path('scInk',[(.253+.033*cos(t),y+.023*sin(t),TOP+.0035) for t in lin(.67,5.76,23)],.0018,n=5,detail=2)
    mesh('scInk',[(.287,y+.008,TOP+.0036),(.27,y-.011,TOP+.0036),(.289,y-.017,TOP+.0036)],[(0,1,2)],detail=2)
    text3d(title,.245,y-.037,TOP+.0032,.082,.012,'scInk',font='bold',depth=.00046,rx=-pi/2,detail=2)

def _gear_materials(radius,count,internal,z,h,base,m):
    """20-degree involute flanks with tip/root relief and a small running clearance."""
    module=2*radius/count
    pressure=pi/9
    pitch=TAU/count
    nominal=tan(pressure)-pressure
    root=radius+(1.25 if internal else -1.25)*module
    tip=radius+(-1 if internal else 1)*module
    def half(u):
        t=acos(min(1,radius*cos(pressure)/u))
        return pi/(2*count)+(1 if internal else -1)*(tan(t)-t-nominal)-.00012/radius
    contour=[]
    for j in range(count):
        t=(j+(0 if internal else .5))*pitch
        for d in lin(root,tip,5):
            contour.append((t-half(d),d))
        for d in lin(tip,root,5):
            contour.append((t+half(d),d))
    verts=[];faces=[]
    for a,d in contour:
        ri,ro=(d,base) if internal else (base,d)
        verts.extend([(rad*cos(a),rad*sin(a),level) for rad,level in
                      ((ri,z+h),(ri,z),(ro,z),(ro,z+h))])
    for j in range(0,len(verts),4):
        k=(j+4)%len(verts)
        for p in range(4):
            q=(p+1)%4
            faces.append((j+p,k+p,k+q,j+q))
    mesh(m,verts,faces,detail=1)

def _line(m,pts,width,z,level=1):
    verts=[]
    for i,(x,y) in enumerate(pts):
        ax,ay=pts[(i-1)%len(pts)]
        bx,by=pts[(i+1)%len(pts)]
        dx,dy=bx-ax,by-ay
        f=width*.5/max(1.e-10,hypot(dx,dy))
        verts.extend([(x+f*dy,y-f*dx,z),(x-f*dy,y+f*dx,z)])
    mesh(m,verts,[(j,(j+2)%len(verts),(j+3)%len(verts),j+1) for j in range(0,len(verts),2)],detail=level)

def path_point(t):
    b=t*(1-TEETH/PINION)
    return DIST*cos(t)+r*cos(b),DIST*sin(t)+r*sin(b)


def _gear_drive():
    # The axle couples the orange arm below the pinion to the hand crank above.
    cyl('scChrome',0,0,.102,.014,.187,28,detail=1)
    for z in (.029,.194):
        cyl('scGroove',0,0,z,.033,.013,26,bevel=.002,detail=1)
        cyl('scChrome',0,0,z+.007,.022,.004,24,bevel=.001,detail=2)
    _roundrect('scDrive',DIST/2,0,.026,DIST+.045,.043,.015,.019)
    cyl('scChrome',DIST,0,.052,.012,.048,20,detail=1)
    # Narrow slotted handle, counterbalanced on the opposite side of the axle.
    for y in (-.012,.012):
        box('scBank',-.137,y,.193,.243,.008,.013,bevel=.003,detail=1)
    for x in (-.253,-.023):
        cyl('scDrive',x,0,.193,.018,.014,24,bevel=.003,detail=1)
    cyl('scChrome',-.251,0,.223,.009,.061,20,detail=1)
    cyl('scBlue',-.251,0,.204,.025,.008,30,bevel=.0021,detail=1)
    cyl('scHandle',-.251,0,.226,.028,.036,30,bevel=.004,detail=1)
    cyl('scChrome',-.251,0,.246,.01,.0045,18,detail=2)
    box('scInk',-.251,0,.248,.012,.0018,.0007,detail=2)
    _bolt(0,0,.205,.009)
    # White alignment mark on the grip.
    box('scPorcelain',-.27,0,.245,.007,.004,.002,detail=2)

def _pinion():
    _gear_materials(r,PINION,False,.049,.025,.0125,'scBank')
    cyl('scChrome',0,0,.076,.018,.006,20,bevel=.002,detail=2)
    _bolt(0,0,.079,.008)
    for j in range(5):
        t=TAU*j/5
        cyl('scGroove',.043*cos(t),.043*sin(t),.0742,.0097,.0005,16,detail=2)
        cyl('scAmber',.043*cos(t),.043*sin(t),.0746,.0066,.0005,16,detail=2)
    _roundrect('scSpoke',.038,0,.0845,.090,.019,.009,.008)
    cyl('scChrome',0,0,.083,.008,.022,20,detail=1)
    cyl('scDrive',r,0,.116,.0092,.062,20,bevel=.002,detail=1)
    cyl('scBlue',r,0,.150,.0066,.025,16,r2=.0033,detail=1)
    ball('scNavy',r,0,.162,.00343,n=14,detail=2)

def _gear():
    cyl('scEdge',0,0,.006,.297,.012,72,bevel=.003,detail=1)
    cyl('scPaper',0,0,.013,.290,.0036,72,detail=1)
    cyl('scBearing',0,0,.020,.031,.010,24,detail=1)
    _ring('scGroove',R+.01,R+.033,.015,.032,80)
    _gear_materials(R,TEETH,True,.047,.031,R+.033,'scDrive')
    _ring('scBank',R+.018,R+.031,.078,.0035,72,2)
    for j in range(9):
        angle=j*TAU/9
        _bolt((R+.023)*cos(angle),(R+.023)*sin(angle),.0815)
    for j in range(5):
        t=TAU*(j+.41)/5
        x,y=.272*cos(t),.272*sin(t)
        cyl('scChrome',x,y,.09,.008,.154,16,detail=1)
        cyl('scBearing',x,y,.019,.013,.011,16,detail=2)
        cyl('scBearing',x,y,.162,.011,.008,16,detail=2)
        _bolt(x,y,.174,.0084)
    _ring('scSheet',.016,.296,.166,.008,96)
    _ring('scCut',.294,.2962,.166,.008,96,2)
    _ring('scChrome',.015,.021,.174,.0038,32,2)
    # Fine printed curve under the live pen. Both are the locus of the same point.
    path_pts=[path_point(i*TAU/360) for i in range(360)]
    _line('scGuide',path_pts,.0035,.17444)
    _line('scGuide',[(x*.928,y*.928) for x,y in path_pts],.00276,.17451,2)
    for j in range(3):
        x,y=path_point(j*TAU/3)
        cyl('scBlue',x,y,.17471,.0038,.0005,16,detail=2)
    _turn_arrow(.245,.0017,.1748,.2,.99)
    interact('exhibitPiece',DIST*cos(PHASE),DIST*sin(PHASE),0,rz=PHASE*(1-TEETH/PINION),
             proto='scPinion',piece='planet',group='hypocycloid')
    interact('hypocycloid',0,0,0,rz=PHASE,proto='scHandle',phase=PHASE,
             teeth=TEETH,pinion=PINION,radius=R,pen=PEN,aim=.151)

def _turn_arrow(R,w,h,start,end):
    p=[(R*cos(t),R*sin(t),h) for t in lin(start,end,27)]
    path('scNavy',p,w,6,detail=2)
    x,y,_=p[-1]
    a,b=cos(end),sin(end)
    mesh('scNavy',[(x+.008*a,y+.008*b,h),(x-.024*b,y+.024*a,h),(x-.008*a,y-.008*b,h)],[(0,1,2)],detail=2)

def _drive_ring():
    # Recessed turntable at the outside of the protective hemisphere.
    _lathe('scBank',[(.244,.127),(.244,.093),(.280,.093),(.291,.096),
                     (.291,.111),(.285,.118),(.260,.121),(.255,.127)],76,wrap=True)
    _ring('scDrive',.255,.276,.121,.0014,80,2)
    for j in range(40):
        a=j*TAU/40
        with at(0,0,0,a):
            box('scGroove',.2917,0,.103,.002,.012,.013,bevel=.001,detail=2)
    _turn_arrow(.266,.0023,.125,.016,.903)
    for j in range(3):
        with at(0,0,0,j*TAU/3):
            cyl('scPorcelain',.269,0,.123,.007,.0023,14,detail=1)
            box('scPorcelain',.269,0,.124,.012,.009,.0021,detail=2)
    # The top ring is linked to three buried magnets on the lower disc.
    cyl('scGroove',0,0,.012,.216,.008,56,detail=2)
    for x,y in ((.116,0),(-.031,.079),(-.063,-.076)):
        cyl('scBearing',x,y,.018,.019,.006,18,detail=2)

def _magnet():
    _lathe('scBank',[(.219,.092),(.219,.003),(.292,.003),(.301,.009),
                        (.301,.032),(.282,.084),(.268,.088)],80,wrap=True)
    _ring('scGroove',.219,.243,.087,.009,80)
    _ring('scDrive',.211,.243,.102,.020,80)
    _ring('scGroove',.211,.235,.121,.0045,80,2)
    # Parabolic metal pan. A transparent dome sits on the orange shoulder.
    _lathe('scDish',[(u,DISH_Z+DISH_K*u*u) for u in lin(DISH,.0055,22)],80)
    cyl('scDish',0,0,DISH_Z-.00012,.0056,.00045,20,detail=1)
    _lathe('scChrome',[(.219,.120),(.213,.122),(.211,.111),(.211,.103)],80)
    _lathe('scPMMA',[(.241*cos(t),.124+.212*sin(t)) for t in lin(0,pi/2-.025,24)],72)
    _ring('scCut',.239,.2415,.122,.008,80,2)
    cyl('scChrome',0,0,.336,.014,.0039,24,bevel=.001,detail=1)
    _bolt(0,0,.338,.0076)
    x,y=.0802,-.0071
    # Offset the sphere's centre along the normal of the dish at rest.
    rho=hypot(x,y);u=rho
    for _ in range(6):
        u=rho+BALL*(2*DISH_K*u)/hypot(1,2*DISH_K*u)
    height=DISH_Z+DISH_K*u*u+BALL/hypot(1,2*DISH_K*u)
    interact('exhibitPiece',x,y,height,proto='scSphere',piece='ball',group='magnet')
    interact('magnet',0,0,0,proto='scRotor',phase=0,aim=.154,ball=BALL,
             initial=[x,y],floor=DISH_Z+BALL,cap=.1858,slope=DISH_K)

def build():
    _palette()
    part('陈冬科技馆 · 展台')
    with proto('scPinion'):_pinion()
    with proto('scHandle'):_gear_drive()
    with proto('scRotor'):_drive_ring()
    with proto('scSphere'):ball('scBall',0,0,0,BALL,n=30,detail=1)
    with at(CX,CY0,Z0,RZ):
        with at(-OFFSET,0,0):
            _case()
            _plate('磁力钢球','转动橙色转盘，观察钢球。','停住转盘，钢球会立即静止吗？','MAGNETIC FORCE')
            with at(0,CY,TOP):_magnet()
        with at(OFFSET,0,0):
            _case()
            _plate('内摆线','转动摇柄，跟随小齿轮上的蓝点。','转一圈，蓝点会几次碰到大圆？','HYPOCYCLOID')
            with at(0,CY,TOP):_gear()
        view('gear','内摆线齿轮',(.119,-1.111,1.62),(.125,.036,.936),fov=71.0,area='陈冬科技馆 · 中庭',
             note='橙色齿轮、透明罩和蓝色轨迹参照研学照片。模型采用 90 齿内圈和 30 齿小轮，传动比与尺寸为推测。')
        view('magnet','磁力钢球',(-.647,-.804,1.62),(-.395,.012,.922),fov=55.7,area='陈冬科技馆 · 中庭',
             note='钢球、橙色转盘和半球罩依据现场照片。内部磁铁的位置、强度和滚动阻力采用简化模型。')

