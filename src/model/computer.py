"""Luoyang No. 2 High School, computer classroom.

2025-09 room, published by Luoyang Net on 2025-10-13:
https://finance.sina.com.cn/tjhz/2025-10-13/doc-infttsyh8290995.shtml
Equipment scale: https://oss.ly.gov.cn/ueditor/upload/file/20230302/1677745145266069286.pdf#page=41
The arrangement, fixtures and camera follow the school photograph. Room number,
floor and entrance lobby are estimates. See research/interior/review.md.
Load after resource.py with research/interior/computer_room.patch applied.
"""
from geom import *

R = pi/2
AREA = '资源中心 · 二层计算机教室'
# Looking at the board, local +X is right (toward the hall), +Y is forward.
Z0 = 4.38
CENTRE = 1.180
PITCH = .600
FIRST = 1.249
TOP = .750
MARGIN = .300
TRANSOM = 2.835


def materials():
    for name,col,rough,metal,kind,scale,emit in [
        ('pcOak','d68e34',.40,0,'wood',1.38,0),
        ('pcBand','be7928',.48,0,'wood',1.06,0),
        ('pcLectern','eacc98',.49,0,'wood',1.12,0),
        ('pcFloor','e2dcd0',.34,0,'plain',1,0),
        ('pcBeam','948f89',.85,0,'concrete',2.4,0),
        ('pcSlab','a49a8f',.86,0,'concrete',2.6,0),
        ('pcDado','bdbbb3',.59,0,'plain',1.,0),
        ('pcCasement','687173',.42,.35,'metal',.60,0),
        ('pcCloth','707f9c',.88,0,'textile',.50,0),
        ('pcShade','52617d',.86,0,'textile',.47,0),
        ('pcSeat','35282c',.55,.02,'plain',.35,0),
        ('pcABS','222329',.44,.04,'plain',.30,0),
        ('pcEdge','393b40',.37,.09,'plain',.30,0),
        ('pcWire','1a1920',.70,.00,'rubber',.15,0),
        ('pcPad','231f22',.86,0,'textile',.28,0),
        ('pcInkboard','0b1420',.90,0,'plain',1,0),
        ('pcDisplay','327ba4',.41,.02,'plain',1,.19),
        ('pcPage','afd7e6',.52,.0,'plain',1,.18),
        ('pcCyan','0096af',.76,0,'plain',1,.15),
        ('pcMint','58d5c1',.72,0,'plain',1,.14),
        ('pcLED','65e9ae',.26,0,'plain',1,1.6),
        ('pcLight','fffef6',.30,0,'plain',1,4.5)
    ]:
        mat(name,col,rough,metal,kind=kind,scale=scale,emit=emit)


def stool():
    # The photo shows square section white tube frames with dark seats.
    box('pcSeat',0,0,.395,.340,.240,.010,bevel=.003,detail=1)
    box('pcOak',0,0,.380,.340,.240,.020,detail=2)
    for s in (-1,1):
        v=s*.145
        for t in (-1,1):
            box('white',v,t*.095,.191,.023,.023,.358,detail=1)
            box('rubber',v,t*.095,.009,.025,.025,.018,detail=2)
        for z in (.121,.357):
            box('white',v,0,z,.021,.189,.020,detail=2)
            box('white',0,s*.095,z+.002,.286,.021,.020,detail=2)
    box('collision',0,0,.200,.340,.240,.400,solid=True)


def keys():
    # Each keycap has a dark sloped front edge. The regular alphanumeric,
    # navigation and number blocks share one low-poly mesh.
    box('pcABS',0,0,.009,.438,.149,.018,bevel=.005,detail=2)
    tops=[];front=[];faces=[]
    def key(x,y,w):
        i=len(tops)
        for a,b in ((-1,-1),(1,-1),(1,1),(-1,1)):
            tops.append((x+a*w*.5,y+b*.008,.0235))
        front.extend([(x-w*.5,y-.008,.0235),(x-w*.5-.0007,y-.009,.018),
                      (x+w*.5+.0007,y-.009,.018),(x+w*.5,y-.008,.0235)])
        faces.append((i,i+1,i+2,i+3))
    for j,widths in enumerate(((1.4,1.25,1.25,6.22,1.31,1.31,1.25,1.01),
                               (2.21,1,1,1,1,1,1,1,1,1,1,2.79),
                               (1.81,1,1,1,1,1,1,1,1,1,1,1,2.19),
                               (1.44,1,1,1,1,1,1,1,1,1,1,1,1,1.56),
                               (1,1,1,1,1,1,1,1,1,1,1,1,1,2))):
        offset=-.212;y=-.052+j*.020
        for size in widths:
            key(offset+size*.0093,y,size*.0186-.0022)
            offset+=.0186*size
        for k in range(3):
            if j not in (1,2) or (j==1 and k==1):
                key(.085+k*.0185,y,.016)
        for k in range(4):
            if j or k>1:key(.148+k*.0185,y,.016)
        if j==0:key(.15725,y,.0345)
    for i in range(13):
        key(-.203+.019*i+.01*((i+3)//4),.052,.016)
    mesh('pcEdge',tops,faces,detail=3)
    mesh('black',front,faces,detail=3)
    for i in range(3):
        box('pcLED' if i==0 else 'black',.149+.016*i,.053,.0189,.005,.002,.001,detail=3)


def monitor():
    # Front faces -Y, screen top rear edge at local Z=.451.
    # Slim rear housing, low triangular V stand and bundled power/data leads.
    box('pcABS',0,0,.302,.512,.024,.298,bevel=.004,detail=1,solid=True)
    box('pcEdge',0,.024,.249,.461,.032,.164,bevel=.010,detail=2)
    box('pcABS',0,.044,.245,.418,.018,.134,bevel=.009,detail=2)
    box('black',0,-.0128,.162,.51,.004,.016,detail=2)
    box('pcDisplay',0,-.013,.308,.497,.002,.276,detail=1)
    box('pcLED',.229,-.0155,.162,.006,.001,.002,detail=3)
    box('alu',0,-.0156,.162,.028,.001,.002,detail=3)
    box('pcEdge',0,.009,.448,.505,.012,.005,detail=3)
    box('pcEdge',0,.061,.221,.074,.029,.068,bevel=.008,detail=2)
    box('pcABS',0,.068,.119,.043,.028,.217,rx=.06,detail=1)
    for i in (-1,1):
        beam('pcABS',(0,.071,.021),(.164*i,-.079,-.007),.024,.014,detail=1)
        beam('pcEdge',(0,.072,.025),(.155*i,-.071,.000),.016,.006,detail=2)
        box('rubber',i*.148,-.067,-.011,.03,.026,.008,detail=2)
        for j in range(8):
            box('black',i*(.084+j*.012),.0534,.285,.004,.0015,.021,detail=3)
    box('pcABS',0,.099,-.002,.042,.101,.023,detail=2)
    box('panel',-.140,.0538,.207,.067,.0018,.022,detail=3)
    for j in range(3):
        box('frame',-.147,.0549,.202+.005*j,.044-.007*j,.0006,.002,detail=3)
    for i in (-1,1):
        path('pcWire',[(.078*i,.04,.19),(.06*i,.058,.083),(.039*i,.084,.015),
                       (.016*i,.113,-.011),(.06*i,.076,-.012)],.0025,5,detail=3)


def desktop(style):
    """Anonymous session screens. Only shapes and progress bars, no pupil data."""
    y=-.0146
    box('#235b89',0,y,.176,.496,.0008,.011,detail=2)
    for j in range(4):
        box('pcPage',-.236+.012*j,y-.0006,.176,.007,.0006,.006,detail=3)
    ox=(style-1)*.027
    box('pcPage',ox,y,.313,.392,.0008,.199,detail=2)
    box('#3986be',ox,y-.0006,.402,.391,.0006,.020,detail=2)
    box('#ecf5f7',ox-.113,y-.001,.402,.127,.0003,.005,detail=3)
    if style==0:
        box('#e3f4fa',ox-.114,y-.0006,.304,.140,.0006,.174,detail=2)
        for i in range(6):
            box('#618ca7',ox-.12,y-.0011,.355-.019*i,.088-.014*(i%3),.0005,.004,detail=3)
        box('#59a2b9',ox+.03,y-.0008,.311,.076,.0006,.079,detail=2)
        for j in range(3):
            box('#86b0b9',ox+.117,y-.0008,.331-.018*j,.079,.0006,.005,detail=3)
    else:
        for i in range(3):
            x=ox-.114+i*.112
            box('#629eae',x,y-.0008,.328,.091,.0006,.072,detail=2)
            box('#5f8b99',x,y-.0008,.275,.058,.0006,.005,detail=3)
        box('#188cb5',ox+.124,y-.0008,.235,.085,.0006,.022,detail=2)

def workstation():
    # A cut-out with a rolled rim, wired keyboard and mouse.
    cyl('alu',-.262,.058,.0015,.034,.003,16,detail=2)
    cyl('pcWire',-.262,.058,.0035,.027,.0016,16,detail=2)
    cyl('pcEdge',-.255,.055,.0046,.021,.0012,12,detail=3)
    box('pcPad',.228,-.221,.0018,.131,.169,.0036,bevel=.0015,detail=2)
    ball('pcABS',.228,-.217,.015,.032,sy=.055,sz=.022,n=10,detail=2)
    box('pcEdge',.228,-.202,.035,.002,.046,.003,detail=3)
    cyl('pcEdge',.228,-.199,.036,.007,.004,8,ry=R,detail=3)
    for points in [
        [(-.006,-.172),(.007,-.166),(-.059,-.193),(-.184,-.185),(-.237,-.160),
         (-.250,-.111),(-.217,-.089),(-.209,-.020),(-.252,.058)],
        [(.228,-.175),(.235,-.142),(.263,-.103),(.213,-.041),(.219,.058),
         (.105,.082),(.083,.124),(-.043,.122),(-.158,.082),(-.262,.064)],
        [(-.037,.070),(-.176,.036),(-.199,-.012),(-.151,-.026),(-.146,.008),
         (-.196,.026),(-.213,.072),(-.267,.070)]]:
        path('pcWire',[(x,y,.006-.003*(j%2)) for j,(x,y) in enumerate(points)],.002,5,detail=3)


def worksheet():
    box('#ede9db',0,0,.001,.195,.259,.002,detail=2)
    box('#79766d',0,.103,.0024,.087,.006,.0006,detail=3)
    for i in range(12):
        w=.134+.017*cos(i*2.413)
        box('#a5a196',-.078+w*.5,.078-.013*i,.0024,w,.002,.0006,detail=3)
    rod('rcCloud',(.113,-.062,.005),(.121,.083,.005),.0046,8,detail=3)
    rod('steel',(.121,.083,.005),(.121,.091,.005),.0037,8,r2=.0006,detail=3)
    box('ivory',.126,-.088,.006,.025,.029,.012,rz=.18,detail=3)


def bank(x0,x1,n,first=FIRST):
    a=first-MARGIN
    b=a+n*PITCH
    x=.5*(x0+x1);w=x1-x0;v=.5*(a+b)
    box('collision',x,v,TOP*.5,w,b-a,TOP,solid=True)
    for i in range(0,n,2):
        thick=min(2,n-i)*PITCH
        y=a+PITCH*i+thick*.5
        box('pcOak',x,y,TOP-.0185,w,thick-.002,.037,bevel=.003,detail=1)
        for xx in (x0+.005,x1-.005):
            box('pcBand',xx,y,TOP-.024,.012,thick-.002,.019,detail=2)
            box('white',xx+.057*(1 if xx<x else -1),y,.671,.039,thick,.074,detail=2)
    for i in [*range(0,n,2),n]:
        y=a+PITCH*i if 0<i<n else (a+.025 if not i else b-.025)
        for xx in (x0+.059,x1-.059):
            box('white',xx,y,.358,.043,.042,.711,detail=1)
            box('pcEdge',xx,y,.012,.048,.046,.024,detail=2)
        for z in (.113,.654):
            box('white',x,y,z,w-.119,.034,.045,detail=2)
    box('pcCasement',x,v,.546,.127,b-a-.044,.112,detail=2)
    box('alu',x,v,.553,.147,b-a-.045,.029,detail=2)
    for y in (a+.268,b-.289):
        path('pcWire',[(x-.028,y,.516),(x-.071,y+.107,.354),(x-.041,y+.187,.175),
                       (x+.024,y+.176,.09),(x+.073,y+.110,.073)],.007,6,detail=3)


def bench(u,s,n,first_id,first=FIRST,desktop='pc_desktop'):
    r=s*R
    for i in range(n):
        v=first+i*PITCH
        inst('pc_screen',u,v,TOP+.015,r,detail=1)
        inst(desktop+str((i+first_id)%2),u,v,TOP+.015,r,detail=2)
        inst('pc_input',u,v,TOP,r,detail=2)
        with at(u,v,TOP,r):
            inst('pc_keys',-.068,-.241,.0003,.022*sin(i*2+.35),detail=2)
            # Machine tags sit on the display lower trim. Silkscreen-style
            # circular number stickers lie either side of the cable run.
            box('pcPage',-.220,-.0158,.177,.045,.0015,.012,detail=3)
            text3d(str(first_id+i),-.220,-.0169,.177,.039,.010,'pcABS',
                   font='mono',detail=3,depth=.0003)
            cyl('pcPage',.262,.041,.0013,.024,.0026,18,detail=2)
            cyl('pcCasement',.262,.041,.003,.021,.001,18,detail=2)
            text3d(str(first_id+i),.262,.041,.0045,.036,.023,'white',
                   font='bold',detail=2,depth=.0007,rx=-R)
            if (i+first_id)%5==2:
                inst('pc_page',-.067,-.184,.028,.077*sin(i),scale=.93,detail=2)
        seat=u+s*.673
        inst('pc_stool',seat,v,0,r,detail=1)
        interact('seat',seat,v,1.143,yaw=r)


def desks(desktop='pc_desktop'):
    # 1,568 pupil stations for 28 classrooms in the municipal schedule.
    # The right bench is staggered to leave the entrance clear.
    bank(CENTRE-.500,CENTRE,14)
    bank(CENTRE,CENTRE+.500,14)
    bank(-3.547,-3.047,14)
    bank(3.984,4.484,14,.506)
    bench(CENTRE-.174,-1,14,29,desktop=desktop)
    bench(CENTRE+.174,1,14,43,desktop=desktop)
    bench(-3.373,1,14,1,desktop=desktop)
    bench(4.310,-1,14,15,.506,desktop=desktop)
    for y in (FIRST-MARGIN+.002,FIRST+PITCH*13+MARGIN-.002):
        box('pcBand',CENTRE,y,.672,.987,.025,.116,detail=2)


def prototypes():
    for name,fn in [('stool',stool),('keys',keys),('screen',monitor),('input',workstation),
                    ('page',worksheet)]:
        with proto('pc_'+name):fn()
    for s in (0,1):
        with proto('pc_desktop'+str(s)):desktop(s)

def curtains(lo,hi,phase=0):
    n=max(12,round((hi-lo)/.024))
    verts=[];faces=[];folds=[]
    count=max(2,round((hi-lo)/.136))
    for i in range(n+1):
        q=i/n
        a=q*count*2*pi+phase
        bow=.015*sin(q*4.54)+.004*cos(q*15.)
        for j,z in enumerate((.302,.370,1.883,3.150,3.218)):
            y=lo+(hi-lo)*q+.009*sin(q*pi*3)*(3.22-z)
            u=-3.901+.056*cos(a)+bow+.012*sin(2*a+z)
            verts.append((u,y,z+(.019*cos(a) if j<2 else 0)))
        if i:
            for j in range(4):
                r=(i-1)*5+j
                (folds if cos(a)<-.67 else faces).append((r,r+5,r+6,r+1))
    for m,ff in (('pcCloth',faces),('pcShade',folds)):
        mesh(m,verts,ff,detail=1,smooth=True)
    for y in lin(lo+.03,hi-.03,count):
        rod('alu',(-3.90,y,3.21),(-3.925,y,3.252),.005,n=5,detail=3)


def window_side():
    # The existing continuous ribbon and exterior mullions stay in place.
    rod('alu',(-3.927,.117,3.243),(-3.927,8.96,3.243),.021,detail=2)
    for i,(a,b) in enumerate(((.153,1.43),(3.341,3.985),(5.09,6.698),(7.906,8.993))):
        curtains(a,b,i*.21)
    box('ivory',-3.980,10.013,1.560,.105,2.209,3.120,detail=1)
    box('pcBeam',-3.694,10.886,1.581,.674,.447,3.162,solid=True,detail=1)
    inst('rc_ac',-3.789,9.673,2.880,R,scale=.975,detail=1)
    # Insulated refrigerant tubing follows the edge of the front pier.
    path('ivory',[(-3.780,10.11,2.759),(-3.794,10.338,2.673),
                  (-3.81,10.490,2.521),(-3.826,10.536,2.364),(-3.826,10.536,.171)],
         .033,10,detail=2)
    for h in (.32,1.24,2.0,2.41):
        cyl('alu',-3.826,10.536,h,.037,.021,10,detail=2)
    cyl('white',-3.921,10.595,1.65,.045,3.30,12,detail=1)
    for z in (1.09,2.04,2.84):
        cyl('pcCasement',-3.921,10.595,z,.052,.021,12,detail=2)


def high_window(u,v0,v1,z0,z1):
    width=v1-v0;h=z1-z0
    with at(u,(v0+v1)/2,(z0+z1)/2,-R):
        box('tint',0,0,0,width,.018,h,solid=True,detail=1)
        for k in (-1,1):
            box('pcCasement',k*(width/2-.026),0,0,.052,.111,h,detail=1)
            box('pcCasement',0,0,k*(h/2-.027),width-.104,.110,.054,detail=1)
        box('rail',0,-.056,-h*.5+.008,width+.046,.056,.023,detail=2)
        n=ceil(width/.984)
        for i in range(1,n):
            box('pcCasement',(i/n-.5)*width,0,0,.035,.092,h-.093,detail=2)


def hall_wall():
    def partition(u,a,b,z0,z1,th=.16):
        box('ivory',u,(a+b)/2,(z0+z1)/2,th,b-a,z1-z0,solid=True)
        if z0==0:
            box('pcDado',u-th/2-.006,(a+b)/2,.611,.012,b-a,1.222,detail=1)
            box('plinth',u-th/2-.015,(a+b)/2,.044,.013,b-a,.088,detail=2)
    partition(4.6,.081,8.661,0,1.991)
    partition(4.6,.081,8.661,TRANSOM,3.925)
    a=.081
    for start,end in ((.687,2.571),(3.48,5.499),(6.402,8.553)):
        partition(4.6,a,start,1.991,TRANSOM)
        high_window(4.61,start,end,1.991,TRANSOM)
        a=end
    partition(4.6,a,8.661,1.991,TRANSOM)
    partition(4.391,8.661,9.141,0,3.925,.580)
    partition(4.391,10.519,11.118,0,3.925,.580)
    partition(4.391,9.141,10.519,TRANSOM,3.925,.580)
    high_window(4.170,9.141,10.519,2.259,TRANSOM)
    with at(4.17,9.83,0,-R):
        for s in (-1,1):
            box('pcCasement',s*.6545,0,1.099,.069,.174,2.20,solid=True,detail=1)
            box('alu',s*.6545,-.090,1.099,.073,.011,2.20,detail=2)
        box('pcCasement',0,0,2.227,1.378,.175,.064,detail=1)
        door(0,0,0,1.24,2.195,style='white',opened=.86,swing=1,label='教室门')
    box('pcBeam',4.272,4.37,3.575,.512,8.58,.705,detail=1)
    box('ivory',4.249,4.37,3.035,.542,8.58,.375,detail=1)
    # Leftover wall length forms the shallow entrance lobby. Its existing
    # exterior glazed partition, wooden door and sign belong to resource.py.
    # One 22U, 600 x 1000 x 1200 mm equipment enclosure per room.
    # Its exact location is inferred, away from both door arcs.
    with at(5.020,.733,0,R):
        box('pcABS',0,0,.60,.600,1.,1.2,solid=True,detail=1)
        box('pcEdge',0,-.504,.61,.530,.015,1.128,detail=1)
        for j in range(11):
            z=.144+j*.0889
            box('black',0,-.517,z,.484,.017,.085,detail=2)
            box('pcCasement',0,-.530,z,.404,.008,.039,detail=3)
            for x in (-.224,.224):
                cyl('alu',x,-.529,z,.005,.004,6,rx=R,detail=3)
            if j>6:
                for x in (-.133,-.091,-.051):
                    box('pcLED',x,-.538,z,.009,.006,.005,detail=3)
        box('tint',0,-.548,.611,.487,.005,1.093,detail=2)
        box('alu',.237,-.560,.604,.021,.021,.121,detail=2)
    y=1.766
    box('panel',5.016,y,.984,.664,.762,1.969,solid=True,detail=1)
    for s in (-1,1):
        box('white',5.359,y+.183*s,.996,.024,.359,1.889,detail=2)
        box('frame',5.379,y+.043*s,1.048,.020,.021,.147,detail=2)
        for j in range(4):
            box('frame',5.374,y+.183*s,1.719+.025*j,.004,.193,.009,detail=3)
    for y in (1.838,5.634,9.397):
        inst('rc_panel',5.611,y,3.534,R,detail=1)
    inst('rc_waste',5.052,2.87,0,detail=1)
    box('collision',5.052,2.87,.251,.30,.30,.502,solid=True)
    light(5.565,5.847,3.299,89,size=1.20,sy=4.25,when='always')
    box('white',4.084,8.918,1.321,.034,.103,.103,detail=2)
    for y in (8.899,8.938):
        box('ivory',4.061,y,1.321,.017,.034,.075,detail=2)


def floor():
    box('pcFloor',1.198,5.601,.002,10.466,11.026,.004,detail=1)
    for i in range(-7,10):
        box('#8e897f',.441+i*.607,5.601,.0047,.004,11.026,.0014,detail=2)
    for i in range(18):
        box('#8e897f',1.198,.437+.607*i,.0046,10.466,.004,.0011,detail=2)
    for v,s in [(.080,1),(11.12,-1)]:
        box('pcDado',.219,v+s*.008,.609,8.490,.016,1.218,detail=1)
        box('plinth',.219,v+s*.019,.045,8.491,.015,.09,detail=2)
        box('alu',.219,v+s*.018,1.215,8.491,.008,.011,detail=2)
    for x in (.562,2.781,3.076):
        box('ivory',x,11.088,.979,.085,.032,.085,detail=2)
        for s in (-1,1):
            box('dark',x+.011*s,11.069,.979,.005,.006,.014,detail=3)

def ceiling():
    # Board-marked concrete, construction seams, two perpendicular ribs.
    box('pcSlab',.298,5.60,3.905,8.640,11.02,.037,detail=1)
    for i in range(9):
        box('pcBeam',-3.797+1.0*i,5.6,3.884,.007,10.99,.005,detail=2)
    for j in range(7):
        box('pcBeam',.298,.745+1.73*j,3.883,8.64,.008,.005,detail=2)
    for y in (.282,6.569,10.921):
        box('pcBeam',.304,y,3.526,8.651,.396,.754,detail=1)
        for v in (y-.157,y+.157):
            box('concrete',.304,v,3.148,8.651,.006,.004,detail=2)
    for x in (-3.821,1.867):
        w=.42 if x<0 else .304
        box('pcBeam',x,5.590,3.511,w,10.994,.751,detail=1)
        for y in (1.632,3.756,5.473,7.561,9.249):
            box('concrete',x,y,3.134,w,.008,.005,detail=2)
    # Galvanized cable trays and threaded drops seen in front of the ribs.
    for v in (2.441,6.133,9.139):
        box('pcCasement',.023,v,3.118,7.989,.073,.037,detail=2)
        box('alu',.023,v-.038,3.115,7.988,.007,.033,detail=2)
        for x in (-3.604,-.032,3.901):
            cyl('pcCasement',x,v,3.494,.022,.727,10,detail=2)
            for h in (3.162,3.797):
                cyl('alu',x,v,h,.031,.037,10,detail=2)
    for x in (-2.581,1.698,3.809):
        box('pcWire',x,5.598,3.084,.035,10.982,.033,detail=2)
        for v in (.712,6.514,10.85):
            cyl('pcWire',x,v,3.149,.015,.118,8,detail=2)
    for i,v in enumerate((4.078,6.989,9.667)):
        for j in (-1,0,1):
            x=CENTRE+j*2.015
            h=2.999
            box('panel',x,v,h+.042,.105,1.186,.052,bevel=.004,detail=1)
            box('pcLight',x,v,h+.009,.093,1.161,.018,bevel=.004,detail=1)
            for t in (-1,1):
                y=v+t*.447
                H=3.148 if abs(y-6.569)<.196 else 3.88
                rod('pcCasement',(x,y,h+.064),(x,y,H),.0048,6,detail=2)
                box('alu',x,y,H-.010,.035,.051,.020,detail=3)
            path('pcWire',[(x,v-.453,3.046),(x,v-.453,3.104),
                           (x,6.133 if i==1 else 9.139 if i==2 else 2.441,3.106)],.0045,6,detail=2)
    for s in (-1,1):
        x=.129+s*1.441
        y=10.472
        box('white',x,y,2.546,1.150,.102,.105,bevel=.009,detail=1)
        box('pcLight',x,y+.036,2.497,1.095,.087,.021,rx=-.32,detail=1)
        for t in (-1,1):
            cyl('steel',x+t*.429,y,3.242,.004,1.305,6,detail=2)
    # Detector, sprinkler collars, and a high pipe along the entrance wall.
    for y in (4.855,8.263):
        for z,r,m in [(3.876,.061,'white'),(3.853,.053,'red'),(3.839,.036,'red')]:
            cyl(m,-.291,y,z,r,.021,12,detail=2)
    v=10.644
    path('white',[(3.976,.219,2.982),(3.976,v,2.982),(3.930,v+.134,2.936),
                  (3.914,v+.174,2.832),(3.914,v+.174,.038)],.055,12,detail=1)
    for y in (1.13,4.14,7.44,9.01,10.456):
        cyl('pcCasement',3.976,y,2.982,.061,.046,12,rx=R,detail=2)
        cyl('red',3.976,y+.033,2.982,.059,.023,12,rx=R,detail=2)
    for z in (1.145,2.879):
        cyl('pcCasement',3.914,10.818,z,.068,.036,12,detail=2)
    for y in (2.762,6.774,9.479):
        light(.330,y,2.950,112 if y<7 else 89,'#f8f7ef',size=5.85,sy=2.14,when='always')
    light(-.155,10.419,2.435,19,'#fff9ed',size=2.76,sy=.46,when='always')


def speaker(u):
    with at(u,10.954,2.738):
        box('pcABS',0,0,0,.194,.163,.265,bevel=.010,detail=1)
        box('pcEdge',0,-.083,0,.171,.012,.246,bevel=.005,detail=2)
        for z,r in ((.065,.031),(-.035,.061)):
            cyl('pcABS',0,-.088,z,r,.008,16,rx=R,detail=2)
            cyl('black',0,-.094,z,r*.53,.004,16,rx=R,detail=3)
        box('rail',0,-.09,-.109,.042,.006,.009,detail=3)
        box('pcCasement',0,.121,.029,.066,.086,.063,detail=2)
        path('black',[(.024,.047,.119),(.041,.107,.281),(.041,.107,.421)],.0065,6,detail=2)


def front_wall():
    speaker(-2.069)
    speaker(3.309)
    # White pan-tilt camera on a wall bracket.
    box('white',-2.500,11.048,2.561,.141,.113,.055,detail=2)
    box('panel',-2.500,10.977,2.536,.117,.091,.047,detail=2)
    ball('white',-2.500,10.978,2.514,.051,sz=.043,n=12,detail=2)
    ball('pcABS',-2.497,10.939,2.508,.023,sz=.024,n=10,detail=2)
    box('panel',-2.364,11.094,2.542,.118,.033,.066,detail=2)
    # Flush utility panel and horizontal return grille on the right.
    box('ivory',3.020,11.077,1.887,.477,.046,.181,detail=1)
    box('pcCasement',3.020,11.047,1.887,.405,.018,.116,detail=2)
    for i in range(5):
        box('pcABS',3.020,11.034,1.842+.021*i,.394,.010,.011,detail=2)
    box('pcCasement',1.426,11.099,.809,.498,.015,.326,detail=2)
    box('ivory',1.426,11.088,.809,.475,.012,.309,detail=2)
    box('frame',1.627,11.077,.798,.013,.015,.057,detail=3)
    # Black control box and two separate surface-mounted conduits.
    box('pcEdge',-1.882,11.031,1.431,.133,.124,.339,bevel=.008,detail=1)
    box('pcABS',-1.882,10.964,1.431,.106,.014,.323,detail=2)
    path('pcWire',[(-1.873,11.045,1.552),(-1.827,11.064,1.629),(-1.679,11.074,1.629)],.007,6,detail=2)
    path('rail',[(-2.298,11.075,1.812),(-2.237,11.069,1.773),(-1.716,11.071,1.773)],.009,6,detail=2)
    cyl('pcABS',-2.298,11.075,1.813,.026,.031,10,rx=R,detail=2)
    path('pcWire',[(-1.595,11.029,1.312),(-1.591,11.030,1.134),(-1.543,11.039,1.088)],.012,6,detail=2)
    box('panel',-1.496,11.059,1.084,.119,.058,.069,detail=2)
    box('pcLED',-1.487,11.027,1.093,.023,.007,.005,detail=3)

def leaves(x,z,scale,tilt,y,color):
    # Shallow, folded leaves on a flat, newly drawn title card.
    verts=[]
    for u,v in ((0,0),(-.036,.054),(-.017,.105),(0,.159),
                (.028,.097),(.035,.043),(0,.074)):
        verts.append((x+scale*(u*cos(tilt)+v*sin(tilt)),y-(.0004 if len(verts)==6 else 0),
                      z+scale*(-u*sin(tilt)+v*cos(tilt))))
    mesh(color,verts,[(6,(j+1)%6,j) for j in range(6)],detail=2)


def title_card():
    # The original announcement is represented by a generic activity title.
    w,h=1.706,.962
    box('pcCyan',0,0,0,w,.006,h,detail=1)
    box('pcMint',0,-.0039,.369,w-.006,.0012,.217,detail=1)
    box('pcMint',0,-.0039,-.267,w-.006,.0012,.422,detail=1)
    rng=random.Random(202509)
    colors=('#71c362','#1f966b','#318b56','#53bd87','#8fce51','#197c65')
    for i,u in enumerate(lin(-.703,.697,28)):
        for s in (-1,1):
            z=-.458+rng.random()*.015
            size=(.64+.51*abs(u))*rng.uniform(.75,1.53)
            leaves(u,z,size,s*rng.uniform(.05,1.22),-.0052-.0004*(i%4)-.0001*s,
                   rng.choice(colors))
    for s in (-1,1):
        branch=[(.839*s,-.0068,.303),(.692*s,-.0068,.404),(.501*s,-.0068,.445),(.424*s,-.0068,.472)]
        path('#307c58',branch,.005,5,detail=2)
        for j,(x,y,z) in enumerate(branch[1:-1]):
            leaves(x,z,.542,pi-.62*s,y-.0006,colors[2*j])
            leaves(x,z,.491,-s*1.293,y-.0009,colors[2*j+1])
    text3d('2025 年秋季',-.279,-.0079,.330,.478,.065,'#216e78',font='bold',detail=2,depth=.0009)
    text3d('心理健康测评',.058,-.0088,.104,1.134,.114,'#effbf5',font='bold',detail=1,depth=.0012)
    text3d('洛阳市第二高级中学',0,-.0084,-.116,.632,.050,'#236574',font='bold',detail=2,depth=.001)
    interact('screen',0,-.011,0,w=w+.003,h=h+.003,slide='lesson')


def board(card=title_card):
    with at(.129,10.997,1.774):
        w,h=3.764,1.090
        box('pcEdge',0,.043,0,w,.080,h,solid=True,detail=1)
        box('pcInkboard',0,.002,.002,w-.032,.012,h-.066,detail=1)
        for s in (-1,1):
            box('alu',0,-.006,s*(h/2-.016),w,.030,.032,detail=1)
            box('pcCasement',0,-.024,s*(h/2-.021),w,.013,.012,detail=2)
            box('pcCasement',s*(w/2-.008),-.006,0,.017,.025,h-.053,detail=2)
            box('black',s*.883,-.016,0,.036,.031,h-.043,detail=1)
            box('alu',s*.913,-.016,0,.013,.022,h-.066,detail=2)
        box('pcABS',0,-.015,.026,1.765,.026,1.013,bevel=.004,detail=1)
        with at(0,-.031,.026):card()
        box('rail',0,-.048,-.517,w,.096,.017,detail=2)
        box('pcCasement',0,-.098,-.516,w,.007,.027,detail=2)
        box('white',-1.412,-.081,-.499,.070,.009,.010,rz=.134,detail=3)
        box('pcEdge',-.053,-.096,-.502,.284,.030,.023,detail=2)
        box('pcLED',.826,-.029,-.464,.017,.004,.006,detail=2)
        for i,line in enumerate(('1. 阅读操作提示','2. 核对后提交','3. 完成后退出')):
            text3d(line,-1.396,-.007,.141-i*.114,.654,.065,'#c8ccc5',font='kai',detail=2,depth=.002)
    # Teacher's maple control desk, left of centre.
    with at(-.225,10.532,0):
        box('collision',0,0,.647,.845,.539,1.294,solid=True)
        box('pcBand',0,0,.046,.787,.481,.092,bevel=.008,detail=1)
        box('pcLectern',0,0,.652,.804,.493,1.153,bevel=.009,detail=1)
        box('pcOak',0,-.004,1.239,.863,.546,.056,bevel=.008,detail=1)
        box('pcLectern',0,-.258,1.267,.864,.039,.099,bevel=.007,detail=1)
        for k in (-1,1):
            box('pcLectern',k*.415,0,1.262,.031,.487,.101,bevel=.005,detail=1)
            box('pcBand',k*.370,-.248,.637,.024,.008,1.12,detail=2)
        box('pcEdge',0,.018,1.275,.654,.366,.014,bevel=.003,detail=2)
        box('pcABS',0,.018,1.284,.607,.318,.007,detail=2)
        for i in range(5):
            box('#c6c3b7',-.225+.083*i,.149,1.289,.053,.035,.005,detail=3)
        box('pcLED',.238,.153,1.289,.042,.013,.006,detail=3)


def teacher_desk():
    # Separate teacher's workstation beside the lectern. Procurement item 10.
    with at(-2.347,10.109,0):
        box('collision',0,0,.355,1.400,.600,.710,solid=True)
        box('pcOak',0,0,.6975,1.400,.600,.025,bevel=.006,detail=1)
        for x in (-.651,.651):
            box('pcBand',x,0,.343,.016,.556,.686,detail=1)
            box('pcABS',x,0,.014,.018,.563,.019,detail=2)
        box('pcLectern',0,-.228,.371,1.299,.022,.464,detail=1)
        box('pcCasement',0,-.148,.589,1.261,.082,.101,detail=2)
        box('pcBand',.48,.031,.373,.310,.423,.615,detail=2)
        for i in range(3):
            z=.171+.201*i
            box('pcOak',.48,.251,z,.287,.021,.182,detail=1)
            box('steel',.48,.27,z+.039,.131,.021,.012,detail=2)
        inst('pc_screen',-.195,-.115,.725,pi,detail=1)
        inst('pc_desktop1',-.195,-.115,.725,pi,detail=2)
        inst('pc_keys',-.127,.177,.7106,pi,detail=2)
        inst('pc_input',-.195,-.115,.71,pi,detail=2)
        with at(-.176,.621,0,pi):
            box('collision',0,0,.510,.517,.493,1.020,solid=True)
            for i in range(5):
                a=i*2*pi/5
                beam('pcEdge',(0,0,.134),(.287*cos(a),.287*sin(a),.061),.032,.028,detail=2)
                cyl('pcABS',.287*cos(a),.287*sin(a),.039,.034,.033,10,rx=R,rz=a,detail=2)
            cyl('pcABS',0,0,.228,.041,.303,detail=2)
            cyl('steel',0,0,.371,.027,.138,detail=2)
            box('pcABS',0,0,.464,.476,.452,.056,bevel=.017,detail=1)
            box('pcABS',0,-.213,.755,.434,.031,.501,rx=.106,bevel=.014,detail=1)
            for s in (-1,1):
                box('pcEdge',s*.225,-.214,.755,.027,.033,.501,rx=.106,detail=2)
                box('pcABS',s*.239,-.078,.546,.027,.042,.228,detail=2)
                box('pcEdge',s*.239,-.032,.661,.036,.243,.029,bevel=.006,detail=2)
            for j in range(16):
                z=.556+j*.026
                box('pcEdge',0,-.232-.106*(z-.756),z,.403,.004,.009,detail=3)


def tools_by_entry():
    # Blue dustpan and a bundle of cleaning handles. The door swings away.
    with at(3.846,10.408,0,.234):
        box('collision',0,0,.172,.386,.283,.344,solid=True)
        box('#1d90ba',0,0,.026,.336,.276,.042,bevel=.014,detail=2)
        box('#207ba5',0,.123,.106,.333,.049,.142,bevel=.009,detail=2)
        for s in (-1,1):
            beam('#2289b6',(.154*s,-.114,.042),(.154*s,.113,.134),.021,.056,detail=2)
        rod('alu',(0,.124,.140),(.020,.187,1.065),.010,8,detail=2)
        rod('blue',(.020,.187,1.065),(.024,.196,1.163),.015,8,detail=2)
    for i in range(2):
        u=3.965-.141*i;v=10.661
        path('yellow',[(u,v,.096),(u+.037,v+.091,.838),(u+.038,v+.12,1.212)],.014,8,detail=2)
        for t in (.622,.703,.788,.87,.96,1.042,1.128):
            cyl('red',u+.038,v+.11*t,t,.015,.043,8,rx=-.101,detail=2)
        for j in range(12):
            a=j*pi/6
            rod('ivory' if j%2 else 'pcLectern',(u,v,.185),
                (u+.104*cos(a),v+.098*sin(a),.019),.016,6,detail=2)


def build():
    # Standalone checks may call build() before the resource wing has run.
    if 'rc_ac' not in S['protos']:
        import resource
        resource.materials()
        resource.standard_prototypes()
    materials()
    prototypes()
    part(AREA)
    with at(19.80,138.84,Z0,-R):
        floor()
        hall_wall()
        window_side()
        ceiling()
        front_wall()
        board()
        tools_by_entry()
        teacher_desk()
        desks()
        view('computer','计算机教室',(1.605,.521,1.620),(-.453,10.304,1.392),
             fov=66.497,area='资源中心',
             note='电脑长桌、方凳、窗帘、吊灯和前墙依照洛阳二高 2025 年秋季活动照片重建。电脑数量参考采购清单，楼层与入口按空间估计。')


if __name__=='__main__':
    build()
    report()
