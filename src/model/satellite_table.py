"""Classroom equipment in the Chen Dong Space Science Gallery.

The first group of models follows the school visit photographs 3–4 at
https://www.rmfzw.org.cn/article/0/267718. The photovoltaic teaching model
combines the displays in https://www.hnkxsz.org.cn/countywork/9726.html
and https://www.orgcc.cn/news/2775.html. Outer cases and controls are generic.
Dimensions and the grouping of demonstrations are interpretations.
"""
from geom import *
TAU=2*pi

def _palette():
    for name,color,rough,metal,kind in [
       ('Oak','CA8C29',.385,.02,'wood'),('Birch','C69842',.49,.01,'wood'),
       ('Fin','A47238',.498,.018,'wood'),('Cut','805327',.56,.02,'wood'),
       ('Body','ECE9D8',.47,.02,'plain'),('Nose','F2EFE3',.41,.02,'plain'),
       ('Band','173E9C',.53,.03,'plain'),('Shell','202227',.58,.13,'rubber'),
       ('Edges','363A3E',.34,.27,'metal'),('Cable','19191E',.61,.03,'rubber'),
       ('Wire','BC3320',.42,.018,'rubber'),('Grommet','ADA492',.44,.32,'steel'),
       ('Alu','AEB3B4',.335,.72,'steel'),('Screw','CECCBC',.237,.8,'steel'),
       ('Poles','CAA35F',.303,.76,'steel'),('Board','153F79',.39,.10,'plain'),
       ('Trace','579099',.32,.31,'metal'),('Screen','4166A5',.297,.08,'plain'),
       ('PCB','1B4650',.43,.09,'plain'),('Chip','27272D',.47,.13,'plain'),
       ('Cell','161A25',.239,.27,'plain'),('Tie','47454A',.58,.04,'plain'),
       ('Spring','D2C9BF',.31,.69,'steel'),('Soft','8E9696',.429,.32,'panel')]:
        mat('sat'+name,color,rough,metal,kind=kind,scale=.49 if kind=='wood' else .19)
    mat('satEdge','ACBFC7',.191,.06,kind='glass',alpha=.381)
    mat('satGlass','E2EDF4',.12,.01,kind='glass',alpha=.101)
    mat('satLED','82BED7',.41,emit=.44)
    mat('satRed','EF4223',.41,emit=.46)
    mat('satAmber','F69B49',.41,emit=.29)

def _lead(material,points,r,n,detail=2):
    """Sweep a small round cable over a continuous bend, with crimped ends."""
    # Two corner-cutting passes round the free sections; leave sockets fixed.
    pts=list(points)
    passes=0 if len(pts)>26 else 2
    for _ in range(passes):
        pts=[pts[0]]+[lerp(a,b,t) for a,b in zip(pts,pts[1:]) for t in (.25,.75)]+[pts[-1]]
    def unit(v):
        q=hypot(*v)
        return tuple(vv/q for vv in v)
    def cross(a,b):
        return a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]
    verts=[];faces=[]
    axis=(0.,0.,1.)
    for i,p in enumerate(pts):
        t=unit(vec(pts[max(0,i-1)],pts[min(len(pts)-1,i+1)]))
        if abs(sum(a*b for a,b in zip(t,axis)))>.9999:
            axis=(0.,1.,0.) if abs(t[1])<.9 else (1.,0.,0.)
        b=unit(cross(t,axis));axis=cross(b,t)
        for j in range(n):
            phi=TAU*j/n
            verts.append(tuple(p[k]+r*(axis[k]*cos(phi)+b[k]*sin(phi)) for k in range(3)))
            if i:
                u,v=(i-1)*n+j,(i-1)*n+(j+1)%n
                faces.append((u,v,v+n,u+n))
    faces.extend([(0,j+1,j) for j in range(1,n-1)])
    o=(len(pts)-1)*n
    faces.extend([(o,o+j,o+j+1) for j in range(1,n-1)])
    mesh(material,verts,faces,smooth=True,detail=detail)


def _screw(x,y,z,r=.0039):
    cyl('satScrew',x,y,z+.0011,r,.0022,10,detail=2)
    for theta in (.57,.57+pi/2):
        box('satShell',x,y,z+.00227,1.32*r,.25*r,.00028,rz=theta,detail=3)

def _rocket():
    # The demonstration rockets have narrow paper tubes and timber fins
    # resting directly on the desk, unlike the display rockets in the foyer.
    cyl('satBody',0,0,.602,.068,1.204,40,bevel=.0013,detail=1)
    cyl('satNose',0,0,1.328,.068,.251,40,r2=.014,detail=1)
    cyl('satNose',0,0,1.473,.014,.041,22,r2=.0031,detail=1)
    ball('satNose',0,0,1.494,.0031,n=14,detail=2)
    for z,h,matl in [(.006,.012,'satEdge'),(.719,.004,'satGrommet'),
                     (1.054,.055,'satBand'),(1.198,.007,'satBody')]:
        cyl(matl,0,0,z,.06839,h,40,detail=1)
    for i in range(4):
        with at(0,0,0,.435+i*pi/2):
            profile=[(.067,0),(.161,0),(.161,.111),(.067,.222)]
            vs=[(u,d,z) for d in (-.003,.003) for u,z in profile]
            top=[(0,1,2,3),(7,6,5,4)]
            sides=[(j,j+4,(j+1)%4+4,(j+1)%4) for j in range(4)]
            mesh('satFin',vs,top+sides,detail=1)
            beam('satCut',(.068,0,.222),(.161,0,.111),.006,.0014,detail=2)
            box('satCut',.161,0,.055,.001,.0061,.111,detail=2)
            box('satGrommet',.068,0,.083,.0035,.010,.166,bevel=.001,detail=3)
    # Narrow seam and a small piece of warm tape on the lowest tube.
    box('satNose',.0,.0681,.481,.005,.00065,.937,detail=3)
    cyl('satBody',0,0,.308,.0686,.044,40,detail=2)

def _placard(title,sub):
    # Folded clear acrylic holder with a detachable white card.
    tilt=-.126
    box('satGlass',0,.033,.003,.292,.118,.006,bevel=.0024,detail=2)
    for sx in (-.14,.14):
        box('satEdge',sx,.033,.004,.003,.115,.006,detail=2)
    box('satGlass',0,0,.11,.291,.01,.209,rx=tilt,bevel=.002,detail=2)
    for x in (-.144,.144):
        box('satEdge',x,0,.11,.003,.010,.207,rx=tilt,detail=2)
    box('satEdge',0,.013,.213,.291,.01,.0038,detail=2)
    box('satBody',0,-.001,.109,.264,.0014,.183,rx=tilt,detail=1)
    def y(z):return .1265*(z-.11)-.005
    text3d(title,0,y(.161),.161,.212,.031,'satBoard',rx=tilt,font='bold',depth=.0005,detail=1)
    box('satBand',0,y(.135),.135,.228,.001,.0026,rx=tilt,detail=2)
    text3d(sub,0,y(.1),.1,.221,.014,'satShell',rx=tilt,depth=.0005,detail=2)
    text3d('洛阳市第二高级中学',0,y(.051),.051,.129,.012,'satBoard',rx=tilt,font='kai',depth=.0005,detail=2)

def _chip_board(n):
    matl='satBoard' if n%2 else 'satPCB'
    for x in (-.034,.034):
        for y in (-.025,.025):
            cyl('satPoles',x,y,.009,.0035,.018,6,detail=2)
            _screw(x,y,.020,.0028)
    box(matl,0,0,.018,.078,.059,.003,bevel=.001,detail=1)
    for i in range(6):
        x=-.018+i*.007
        for s in (-1,1):
            box('satSpring',x,s*.015,.0201,.0026,.011,.0011,detail=3)
            box('satTrace',x,s*.022,.0197,.001,.011,.00032,detail=3)
    box('satChip',0,0,.024,.041,.026,.009,bevel=.001,detail=2)
    cyl('satBody',-.014,-.008,.0288,.0016,.00065,10,detail=3)
    for side in (-1,1):
        x=side*.031
        box('satGrommet',x,0,.026,.011,.029,.013,bevel=.001,detail=2)
        for y in (-.008,0,.008):
            cyl('satScrew',x,y,.033,.0034,.004,10,detail=3)
        ball('satLED' if side==1 else 'satAmber',x,.017,.0234,.0025,n=8,detail=2)

def _anchor_board(red):
    box('satGlass',0,0,.004,.320,.240,.008,bevel=.003,detail=1)
    for i in range(13):
        box('satGrommet',(i-6)*.024,0,.0081,.00074,.218,.00034,detail=2)
    for j in range(9):
        box('satGrommet',0,(j-4)*.024,.0083,.295,.00073,.00034,detail=2)
    for j,(x,y) in enumerate([(-.096,-.067),(.091,-.067),(.091,.068),(-.096,.068)]):
        with at(x,y,.0086):_chip_board(j)
    for i,c in enumerate(('satCable','satWire')):
        y=-.063-.012*i
        _lead(c,[(-.064,y,.032),(-.056,y-.012,.042),(-.021,y-.019,.039),
                (.029,y-.01,.034),(.059,y,.037)],.0021,7,detail=2)
        x=.132+.009*i
        _lead(c,[(.122,-.06,.041),(x,-.036,.039),(x,.026,.032),(.122,.061,.037)],.0019,7,detail=2)
    cyl('satAlu',-.096,-.067,.066,.017,.062,24,bevel=.002,detail=1)
    cyl('satScrew',-.096,-.067,.098,.0045,.013,14,detail=2)
    if red:
        for i in range(3):
            with at(-.096,-.067,.107,i*TAU/3):
                box('satWire',.03,0,0,.063,.008,.004,detail=2)
        _lead('satWire',[(-.096+.061*cos(t),-.067+.061*sin(t),.108) for t in lin(0,TAU,28)],.0045,8,detail=1)
        cyl('satShell',-.096,-.067,.109,.008,.008,12,detail=1)

def _blade():
    for i in (0,1):
        with at(0,0,0,pi*i+.28):
            outline=[(.0,-.006),(.037,-.019),(.053,-.017),(.063,-.012),
                     (.067,-.003),(.062,.011),(.049,.018),(.031,.019),(.0,.006)]
            slab('satBand',outline,-.0019,.0038,detail=1)
    cyl('satAlu',0,0,.002,.006,.008,18,detail=2)
    cyl('satBoard',0,0,.006,.0048,.004,12,detail=2)



def _torch():
    # Local +Y points out of the lens. At rest the ridged head and the
    # tail ring touch the oak; the exposed electronics are demonstration props.
    for y,r,h,m in [(-.082,.022,.014,'satShell'),(-.062,.019,.033,'satEdges'),
                    (.001,.016,.102,'satCable'),(.057,.022,.023,'satShell'),
                    (.082,.026,.031,'satShell'),(.098,.026,.005,'satEdges')]:
        cyl(m,0,y,0,r,h,28,rx=pi/2,bevel=.001,detail=1)
    for y in lin(-.041,.038,21):
        cyl('satEdges',0,y,0,.0167,.0016,20,rx=pi/2,detail=2)
    for y in (.056,.065,.074,.083):
        cyl('satEdges',0,y,0,.0265,.0024,24,rx=pi/2,detail=2)
    cyl('satAmber',0,-.0901,0,.013,.0024,20,rx=pi/2,detail=2)
    cyl('satGrommet',0,.101,0,.022,.0035,26,rx=pi/2,detail=2)
    cyl('satScrew',0,.1033,0,.018,.002,26,rx=pi/2,detail=1)
    cyl('satBody',0,.1045,0,.007,.0018,18,rx=pi/2,detail=1)
    cyl('satScrew',0,-.063,.019,.009,.002,16,detail=2)
    cyl('satShell',0,-.063,.021,.006,.003,16,detail=2)
    _lead('satCable',[(-.008,-.083,-.01),(-.033,-.121,-.017),(-.046,-.179,-.020),
                     (-.026,-.197,-.017),(-.004,-.191,-.018),(.013,-.137,-.017),(.006,-.084,-.01)],
         .0018,7,detail=2)

def _cells():
    # Three columns, two rows, backed by the aluminium controller.
    box('satSoft',0,.075,.13,.151,.132,.256,bevel=.006,detail=1)
    box('satAlu',0,.077,.256,.151,.135,.005,bevel=.001,detail=2)
    for x in (-.052,.052):
        for y in (.029,.121):_screw(x,y,.259)
    for y in lin(.046,.09,7):
        box('satEdges',0,y,.259,.073,.0021,.0011,detail=2)
    box('satBody',0,.006,.130,.32,.009,.243,bevel=.002,detail=1)
    for i in (-1,0,1):
        for j in (0,1):
            x=i*.105;z=.071+.117*j
            box('satGrommet',x,.0001,z,.103,.004,.115,bevel=.0006,detail=2)
            box('satCell',x,-.0021,z,.095,.0034,.107,bevel=.0012,detail=1)
            for v in lin(-.046,.046,13):
                box('satBoard',x,-.00394,z+v,.092,.00032,.00053,detail=3)
            for u in (-.022,.022):
                box('satSoft',x+u,-.0041,z,.00081,.0004,.104,detail=3)
    for x in (-.13,.13):
        box('satEdges',x,.011,.012,.006,.09,.008,bevel=.0016,detail=2)

def _solar(active):
    with at(-.394,.117,0):_cells()
    with at(-.281,-.244,0):_anchor_board(False)
    for i,c in enumerate(('satWire','satCable')):
        x=.020*i
        _lead(c,[(-.318+x,.195,.042),(-.285+x,.157,.009),(-.252+x,.089,.006),
                (-.253+x,.011,.019),(-.245+x,-.066,.012),(-.217+x,-.131,.019),(-.19+x,-.176,.043)],.0024,7,detail=2)
    _placard_pose=(-.829,.387,.0,.119)
    with at(*_placard_pose):_placard('太阳能电池板','让光照到电池片上，观察叶片。')
    if active:
        interact('exhibitPiece',-.377,-.311,.106,proto='satBlade',piece='blade',group='sunTrainer')
        theta=-.31
        interact('solar',-.615,-.241,.0265,rz=theta,proto='satTorch',rest=theta,
                 panel=[.221,.358,.1035],size=[.32,.243],tip=.106)
    else:
        inst('satBlade',-.377,-.311,.106,detail=1)
        inst('satTorch',-.615,-.241,.0265,-.31,detail=1)

def _receiver():
    # A plain black box, antenna, strain reliefs, flat card and coiled lead.
    for x in (-.124,.124):
        for y in (-.069,.069):cyl('satCable',x,y,.003,.008,.006,12,detail=2)
    box('satShell',0,0,.030,.294,.178,.051,bevel=.006,detail=1)
    box('satEdges',0,0,.056,.292,.176,.004,bevel=.002,detail=2)
    for x in (-.137,.137):
        for y in (-.078,.078):_screw(x,y,.058,.0031)
    for y in lin(-.064,.038,14):
        box('satShell',.079,y,.0581,.056,.0026,.0008,detail=2)
    for j in range(3):
        x=-.099+.018*j
        cyl(('satAmber','satLED','satRed')[j],x,-.089,.034,.004,.003,12,rx=pi/2,detail=2)
    for y in (-.051,.052):
        cyl('satPoles',-.152,y,.028,.009,.014,8,ry=pi/2,detail=2)
        cyl('satCable',-.17,y,.028,.006,.026,12,ry=pi/2,detail=2)
    with at(-.035,0,.059,pi):
        cyl('satBody',0,.017,0,.018,.002,18,detail=2)
        cyl('satEdges',0,.017,.002,.014,.002,18,detail=2)
        text3d('立方星演示套件',0,-.015,.002,.086,.009,'satBody',font='bold',rx=-pi/2,depth=.0002,detail=2)
    cyl('satPoles',.112,.042,.063,.011,.018,6,detail=1)
    cyl('satCable',.112,.042,.088,.012,.044,16,detail=1)
    rod('satShell',(.112,.042,.098),(.124,.048,.337),.0074,14,r2=.0036,detail=1)
    ball('satEdges',.124,.048,.337,.0037,n=12,detail=2)

def _coil():
    # A translucent pouch with a stacked cable winding above the folded metal plate.
    box('satGrommet',0,0,.009,.249,.194,.018,bevel=.006,detail=1)
    box('satGlass',0,.0,.019,.255,.202,.008,bevel=.003,detail=2)
    points=[]
    for j in range(110):
        t=TAU*j/24
        points.append((.092*cos(t),.069*sin(t),.028+.00884*t/TAU))
    _lead('satCable',points,.00429,7,detail=2)
    for i in (-1,1):
        x=i*.091
        box('satTie',x,0,.047,.016,.017,.052,bevel=.002,detail=2)
        box('satGrommet',x,0,.072,.016,.018,.003,detail=3)

def _desk_units(variant):
    with at(.773,.049,0,-.092):_receiver()
    with at(.36,.061,0,.090):_coil()
    with at(.315,.363,0,.058):_placard('立方星结构','观察太阳电池片和卫星天线。')
    # Cable relieves into the two side sockets with plugs at either end.
    _lead('satCable',[(.271,.035,.068),(.179,.107,.082),(.176,.177,.113),(.275,.209,.12),
                     (.393,.217,.107),(.491,.201,.072),(.51,.137,.055),(.565,.117,.028),(.603,.114,.028)],.0048,8,detail=2)
    _lead('satWire',[(.602,.013,.028),(.539,.015,.012),(.519,-.046,.008),(.489,-.077,.008),
                    (.388,-.101,.024),(.257,-.132,.017),(.211,-.201,.031)],.00234,7,detail=2)
    with at(.297,-.261,.0,-.081):
        box('satAlu',0,0,.014,.309,.203,.009,bevel=.002,detail=1)
        for x in (-.146,.146):
            for y in (-.091,.091):
                cyl('satPoles',x,y,.01,.0048,.019,6,detail=2)
                _screw(x,y,.019)
        for x in (-.087,.086):
            with at(x,.031,.0187):_chip_board(0 if x<0 else 1)
        box('satChip',0,-.049,.035,.20,.037,.033,bevel=.005,detail=2)
        box('satWire',-.064,-.05,.057,.041,.027,.013,rx=.21,bevel=.003,detail=2)
        cyl('satSpring',.073,-.049,.054,.008,.009,12,detail=2)
    # A separate pair of black/red leads with insulated strain reliefs.
    for side in (-1,1):
        y=-.257+.014*side
        _lead('satWire' if side==1 else 'satCable',
            [(.413,y,.058),(.486,y+.032,.064),(.506,y+.023,.017),(.579,y+.003,.006),(.636,y,.008)],
            .0024,7,detail=2)
        rod('satEdges',(.625,y,.009),(.674,y,.009),.0066,9,detail=2)
        rod('satScrew',(.671,y,.009),(.687,y,.009),.0029,8,detail=2)

def _telemetry():
    box('satSoft',0,.168,.135,.167,.117,.27,bevel=.007,detail=1)
    box('satBody',0,.107,.136,.159,.003,.264,detail=2)
    box('satChip',0,.104,.119,.111,.0045,.066,bevel=.004,detail=1)
    box('satScreen',0,.101,.119,.104,.003,.059,detail=1)
    for j in range(3):
        box('satLED',-.015,.099,.104+j*.013,.043+j*.009,.001,.002,detail=2)
    cyl('satCable',0,.102,.215,.019,.021,22,rx=pi/2,detail=2)
    cyl('satCell',0,.091,.215,.013,.0028,16,rx=pi/2,detail=2)
    box('satLED',-.041,.104,.048,.014,.006,.005,detail=2)
    with at(.046,-.119,0):_anchor_board(True)
    for i,c in enumerate(('satWire','satCable')):
        x=-.098-i*.014
        _lead(c,[(-.08,.18,.104),(x,.13,.092),(x,.109,.047),(x,.066,.006),
                (x,.019,.004),(-.046,-.051,.04)],.0021,7,detail=2)

def prepare(work_table,front_chair):
    _palette()
    with proto('satRocket'):_rocket()
    with proto('satChair'):front_chair('satBirch','satBirch','white')
    with proto('satDesk'):
        work_table(2.35,1.14,top='satOak',frame='satSoft')
        for side in (-1,1):
            box('satSoft',0,side*.483,.571,2.184,.036,.117,bevel=.004,detail=1)
    with proto('satReceiver'):_desk_units(0)
    with proto('satData'):_telemetry()
    with proto('satBlade'):_blade()
    with proto('satTorch'):_torch()

def dress(i):
    with at(0,0,.760):
        inst('satRocket',-.964,-.052,0,scale=1.015,detail=1)
        inst('satRocket',1.33,.045,0,.163,scale=.918,detail=1)
        inst('satData',-1.831,-.031,0,.174,detail=1)
        with at(-1.526,.372,0,.183):_placard('卫星信息','观察显示屏和实验器件。')
        _solar(i==0)
        inst('satReceiver',0,0,0,detail=1)
        inst('rc_case',1.953,.306,.002,-.121,scale=.75,detail=1)
        inst('rc_book',-1.438,-.157,.0,-.124,scale=.79,detail=1)

def add_view():
    view('satellite','卫星课堂',(63.118,47.861,2.40),(62.646,49.437,1.670),fov=71.4,
         area='陈冬科技馆 · 创客教室',
         note='手电、六片电池板、天线、木尾翼和套装箱参考参访照片。不同课堂的设备合并陈列，受光后带动电机为模拟演示。')

