"""Luoyang Fengli school furniture and suspended lab fittings.

Load resource.py with research/interior/furnishings.patch. Its room builders
call the furniture functions below. build() appends the extra bookmarks
so the existing route order can be preserved.

Procurement: https://oss.ly.gov.cn/ueditor/upload/file/20230823/1692774695592098097.pdf#page=86
Lab bill:    https://oss.ly.gov.cn/ueditor/upload/file/20230317/1679045300203036219.pdf#page=32
Meeting:     http://jyj.jiyuan.gov.cn/news/xygj/t995491.html
Object arrangement, particularly the laboratory layouts, is estimated.
"""
from geom import *

R=pi/2


def palette_local():
    for m,rgb,rough,metal,t,scale in [
        ('fnAsh','d9b886',.51,0,'wood',1.64),
        ('fnEdge','c6a573',.50,0,'wood',.99),
        ('fnBack','c29e67',.61,0,'wood',.85),
        ('fnCream','edece4',.42,0,'plain',1.),
        ('fnInk','28292b',.59,0,'plain',1.),
        ('fnDenim','71833a',.91,0,'textile',.43),
        ('fnLime','909c49',.89,0,'textile',.42),
        ('fnSeat','2e3035',.76,.02,'textile',.22),
        ('fnCeramic','21242a',.27,.03,'plain',.60),
        ('fnCeramicEdge','12171a',.46,0,'plain',.35),
        ('fnAluminium','adb6bc',.39,.51,'metal',.96),
        ('fnBlue','335f80',.54,.05,'plain',1.),
        ('fnSea','377985',.56,.02,'plain',1.),
        ('fnStraw','c48950',.47,0,'plain',1.),
        ('fnPaper','e9e4d6',.79,0,'plain',.71),
        ('fnRubber','343435',.64,0,'rubber',.34),
        ('fnCase','e1e3df',.51,.01,'plain',1.),
        ('fnLEDwall','ebece6',.42,.09,'metal',.64),
    ]:
        mat(m,rgb,rough,metal,kind=t,scale=scale)
    mat('fnGlow','#e5f1f7',.42,emit=2.1)
    mat('fnMeter','#83dcd8',.43,emit=.48)
    mat('fnGlass','#a9cbcc',.13,.03,kind='glass',alpha=.30)
    mat('fnBottle','#a87737',.25,.01,kind='glass',alpha=.74)


def round_plate(m,u,v,z,w,d,h,r,n=4,level=1):
    """Rounded rectangular panel with actual curved corners."""
    contour=[]
    for k,(i,j) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        for a in lin(k*R,(k+1)*R,n+1):
            contour.append((u+i*(w/2-r)+r*cos(a),v+j*(d/2-r)+r*sin(a)))
    slab(m,contour,z-h/2,h,detail=level)


def bookrow(seed):
    """A row of separate spines. Unit width, bottom centre origin."""
    rng=random.Random(582+seed)
    colours=('#c4b59b','#c7cfc8','#7b9e9a','#e1dbbc','#50818a','#415769',
             '#a9684b','#b24638','#715046','#99a6a7','#858b59','#c99656')
    x=-.49
    while x<.45:
        w=min(.488-x,rng.uniform(.024,.060))
        h=rng.uniform(.201,.264)
        d=rng.uniform(.157,.197)
        if rng.random()<.06:
            x+=w
            continue
        color=rng.choice(colours)
        u=x+w/2
        box(color,u,0,h/2,w-.002,d,h,detail=2)
        if rng.random()<.82:
            box('fnPaper',u,-d/2-.001,.032,w-.005,.003,.022,detail=3)
        if rng.random()<.62:
            box(rng.choice(('fnPaper','gold','fnInk')),u,-d/2-.002,h*.72,.009,.003,h*.35,detail=3)
        x+=w


def bookcase(kind,seed):
    w,d,h,rows,color={
        'serial':(.90,.40,2.40,6,'white'),
        'low':(1.20,.45,1.10,3,'fnAsh'),
        'high':(1.20,.45,1.80,5,'white')}[kind]
    box('collision',0,0,h*.5,w,d,h,solid=True)
    box('fnBack' if kind=='low' else 'fnCase',0,d*.5-.0125,h*.5,w-.021,.025,h,detail=1)
    box(color,0,-.023,.05,w-.030,d-.058,.096,detail=1)
    for s in (-1,1):
        box(color,(w-.025)*s/2,0,h*.5,.025,d,h,detail=1)
    gap=(h-.091-.025)/rows
    for i in range(rows+1):
        z=.091+gap*i
        box(color,0,0,z+.0125,w-.049,d-.004,.025,detail=1)
        if i==rows:break
        if kind=='serial':
            # Separate shallow sloping magazine ledges and illustrated covers.
            box('fnCream',0,-.059,z+.176,w-.057,.022,.308,rx=-.287,detail=1)
            box('fnEdge',0,-.127,z+.055,w-.056,.025,.038,detail=2)
            for j in range(3):
                x=(j-1)*.254
                m=('fnBlue','fnSea','fnStraw','rcCherry','rcWater')[(i+j+seed)%5]
                box(m,x,-.091,z+.183,.209,.022,.265,rx=-.28,detail=2)
                box('fnPaper',x,-.131,z+.108,.180,.009,.070,rx=-.28,detail=2)
                box('white',x,-.082,z+.269,.164,.010,.017,rx=-.28,detail=2)
                cyl('fnPaper',x,-.109,z+.201,.044,.009,12,rx=1.28,detail=3)
        else:
            for p in (-1,1):
                box(color,p*.194,0,z+.5*gap,.025,d-.017,gap,detail=2)
            # Shelf partitions can be seen through occasional empty compartments.
            for k in range(3):
                if (k+i*3+seed)%11==4:continue
                u=.387*(k-1)
                for j in range(6):
                    a=(seed*23+i*11+k*7+j*3)
                    hh=.216+.039*cos(a*.531)
                    m=('rcCherry','rcPale','fnBlue','fnAsh','fnSea','fnCream','rcWater','rcSpruce')[a%8]
                    x=u+(j-2.5)*.054
                    box(m,x,-.103,z+.025+hh/2,.051,.178,hh,detail=2)
                    box('fnPaper',x,-.194,z+.073,.045,.003,.024,detail=3)


def study_chair(m):
    """White/black moulded shell, four splayed grey tubular legs."""
    # Curved sweep over the seat and up the back, facing +Y.
    strips=[(.198,.437,.187),(.185,.454,.199),(.160,.463,.206),
            (.020,.451,.209),(-.101,.450,.195),(-.163,.470,.188),
            (-.186,.513,.186),(-.199,.590,.188),(-.222,.791,.194),
            (-.219,.812,.189),(-.215,.822,.173)]
    verts=[];faces=[]
    for i,(y,z,w) in enumerate(strips):
        for u in (-1,-.63,0,.63,1):
            offset=.012*u*u
            d=.015*u*u if i>5 else 0
            verts.append((w*u,y+d,z+(offset if i<6 else 0)))
    n=len(verts)
    for i,v in enumerate(verts[:]):
        x,y,z=v
        verts.append((x,y-(.013 if i//5>=5 else 0),z-(.013 if i//5<6 else 0)))
    for i in range(len(strips)-1):
        for j in range(4):
            a=i*5+j
            faces.append((a,a+5,a+6,a+1))
            faces.append((n+a,n+a+1,n+a+6,n+a+5))
        a=i*5;b=a+4
        faces.extend([(a,n+a,n+a+5,a+5),(b,b+5,n+b+5,n+b)])
    for i in range(4):
        a=n-5+i
        faces.extend([(i,i+1,n+i+1,n+i),(a,n+a,n+a+1,a+1)])
    mesh(m,verts,faces,detail=1,smooth=True)
    for s in (-1,1):
        u=s*.202
        path('frame',[(u*1.099,-.222,.018),(u,-.041,.411),
             (u,-.013,.436),(u,.035,.438),(u*1.081,.208,.019)],.012,8,detail=1)
        for t in (-1,1):
            cyl('fnRubber',u*1.091,t*.214,.011,.016,.022,8,detail=2)
        box('frame',s*.122,.009,.423,.168,.091,.021,detail=2)
    box('collision',0,-.012,.339,.435,.416,.679,solid=True)


def study_long():
    round_plate('fnAsh',0,0,.745,1.800,.700,.030,.059)
    box('collision',0,0,.38,1.80,.70,.76,solid=True)
    for s in (-1,1):
        for t in (-1,1):
            beam('fnEdge',(.839*s,.295*t,.025),(.773*s,.216*t,.732),.070,.070,detail=1)
            box('fnAsh',.839*s,.295*t,.013,.069,.069,.026,detail=2)
        box('fnEdge',0,s*.209,.692,1.522,.042,.072,detail=2)
        box('fnEdge',s*.764,0,.692,.049,.433,.073,detail=2)


def study_round():
    cyl('fnCream',0,0,.741,.400,.029,32,bevel=.006,detail=1)
    cyl('alu',0,0,.756,.038,.003,18,detail=2)
    # Trumpet-shaped central pedestal, as in item 76 on p. 98.
    profile=((.004,.243),(.019,.248),(.029,.229),(.044,.163),(.068,.117),
             (.110,.082),(.189,.062),(.326,.047),(.609,.040),(.709,.081),(.730,.159))
    for (z0,r),(z1,r1) in zip(profile,profile[1:]):
        cyl('white',0,0,(z0+z1)*.5,r,z1-z0,20,r2=r1,detail=1)
    cyl('collision',0,0,.378,.40,.756,12,solid=True)


def chair_at(u,v,z,r,idx):
    inst('fn_reader'+str(idx%2),u,v,z,r,detail=1)
    interact('seat',u,v,z+1.175,yaw=r)

def reading_steps(z):
    # Furniture schedule 81 has a low book niche under each of three light
    # timber steps. Dimensions are set by the selected window bay.
    lo=32.206
    span=9.24
    x=lo+.5*span
    y=140.397
    rise=.396
    d=.781
    for i in range(3):
        a=y+i*d
        h=rise*(i+1)
        box('collision',x,a+d/2,z+h*.5,span,d,h,solid=True)
        box('fnAsh',x,a+d/2-.008,z+h-.023,span,d+.016,.046,bevel=.005,detail=1)
        box('fnBack',x,a+d/2+.107,z+(h-.045)/2,span,d-.215,h-.045,detail=1)
        box('fnEdge',x,a+.128,z+h-.366,span,.256,.055,detail=1)
        for j in range(10):
            box('fnAsh',lo+.018+(span-.036)*j/9,a+.119,z+h-.197,.036,.237,.346,detail=1)
        for j in range(9):
            u=lo+span*(j+.5)/9
            inst('fn_spines'+str((i*7+j)%4),u,a+.117,z+h-.338,scale=.969,detail=2)
            if (j+i)%2:continue
            m='fnLime' if j%3==0 else 'fnDenim'
            box(m,u,a+.292,z+h+.033,.51,.443,.066,bevel=.020,detail=1)
            box('fnDenim',u,a+.292,z+h+.013,.516,.449,.009,bevel=.003,detail=2)
            interact('seat',u,a+.282,z+h+.786,yaw=pi)
    # Walking stair beside the tiered seats. Every second tread meets a seat.
    sx=lo+span+.532
    stairs((sx,y,z),(sx,y+3*d,z+rise*3),1.06,6,'fnAsh',rails='none',wall=True)
    for i in range(6):
        box('fnBack',sx,y+d*i*.5+.019,z+.5*rise*(i+1)+.002,1.047,.012,.004,detail=2)


def library(z,panel_grid,door_button):
    ensure_assets()
    part('资源中心 · 图书阅览室')
    # Five white magazine shelves along the end wall. Floor, clock, book
    # interaction, main aisle, both glass entrances and switches stay in use.
    for j in range(5):
        inst('fn_serial'+str(j%2),31.314,134.013+j*.908,z,R,detail=1)
    text3d('期 刊 阅 览',31.107,135.866,z+2.796,2.739,.224,'rcWalnut',R,font='bold',depth=.013)
    inst('rc_clock',64.214,137.369,z+2.901,-R,detail=1)
    for j,x in enumerate((33.212,35.579,39.201,41.711)):
        for i,y in enumerate((135.271,138.419)):
            inst('fn_long',x,y,z,detail=1)
            for side in (-1,1):
                for q in range(3):
                    chair_at(x+(q-1)*.574,y+side*.618,z,pi if side>0 else 0,
                             q+j+i+(1 if side<0 else 0))
            if (i+j)%3!=1:
                inst('rc_book',x+.291,y-.063,z+.762,.052-.063*j,scale=.864,detail=2)
            if (j*2+i)%3==2:
                inst('rc_hotcup',x+.689,y-.163,z+.761,detail=2)
            for n in range((j+i)%3):
                box('fnBlue' if n else 'rcCherry',x-.261,y+.082,z+.772+n*.024,
                    .226,.274,.024,rz=n*.193-.09,bevel=.003,detail=2)
                box('fnPaper',x-.261,y+.082,z+.774+n*.024,
                    .231,.277,.013,rz=n*.193-.09,detail=2)
    reading_steps(z)
    for j,x in enumerate((44.909,47.232,49.676,52.021)):
        n=4 if j<2 else 3
        k='high' if j<2 else 'low'
        for i in range(n):
            y=137.552+(i-.5*(n-1))*1.205
            inst('fn_'+k+str((i+j)%2),x,y,z,R if j%2 else -R,detail=1)
    for j,x in enumerate((54.947,59.105,62.515)):
        for i,y in enumerate((135.097,138.008,140.905)):
            inst('fn_round',x,y,z,detail=1)
            for k in range(4):
                t=k*R
                chair_at(x+sin(t)*.652,y-cos(t)*.652,z,t,i+j+k)
            if (i+j)%2:
                inst('rc_book',x-.060,y+.019,z+.759,.28*i+.51,scale=.746,detail=2)
            else:
                inst('rc_hotcup',x+.097,y+.117,z+.757,detail=2)
    for x,y in [(31.772,133.036),(43.237,133.018),(52.418,133.047),
                (51.684,141.296),(63.887,133.158),(63.858,141.928)]:
        inst('rc_plant',x,y,z,detail=1)
    for x in (37.37,57.27):
        inst('rc_ac',x,132.55,z+3.037,pi,detail=1)
    panel_grid(32.74,134.54,62.48,140.947,z,9,3,power=320)
    for x in (39.15,56.765):light(x,138,z+3.212,211,'#fff5e3',5.81,sy=4.307,when='always')
    interact('book',34.948,135.271,z+.782,rz=-.188)
    door_button(38.76,132.516,z,pi,radius=10.4)
    view('stacks','阅览室书库',(43.45,133.86,z+1.62),(37.86,138.292,z+1.14),fov=78,area='资源中心',
         note='白橡木长桌、白圆桌、黑白椅、书柜和带坐垫的阅读台阶依据丰李学校采购文件。房间位置与摆法为推测。')


def meeting_chair(observer=False):
    w=.560 if observer else .58
    box('rcBlackCloth',0,0,.456,w-.073,.478,.087,bevel=.025,detail=1)
    box('fnInk',0,-.222,.734,w-.068,.042,.534,rx=.141,bevel=.015,detail=1)
    box('rcWeave',0,-.196,.753,w-.116,.015,.445,rx=.141,bevel=.008,detail=1)
    box('rcWeave',0,-.247,.753,w-.114,.009,.460,rx=.141,detail=2)
    for s in (-1,1):
        x=s*(w*.5-.018)
        path('fnInk',[(x,-.201,.479),(x,-.189,.615),(x,-.139,.645),
             (x,.102,.645),(x,.151,.611),(x,.164,.451)],.015,8,detail=2)
        box('fnInk',x,-.015,.656,.035,.269,.024,bevel=.007,detail=2)
        for t in (-1,1):
            beam('fnInk',(x*.951,.252*t,.016),(x*.877,.148*t,.425),.029,.024,detail=1)
            box('fnRubber',x*.951,.252*t,.012,.033,.034,.024,detail=2)
    box('collision',0,-.013,.389,w-.044,.503,.778,solid=True)


def tea_cabinet():
    box('collision',0,0,.400,1.20,.40,.80,solid=True)
    box('fnBack',0,0,.371,1.172,.365,.677,detail=1)
    box('fnAsh',0,0,.767,1.20,.394,.031,detail=1)
    box('fnAsh',0,.189,.787,1.20,.022,.026,detail=2)
    box('fnEdge',0,0,.051,1.170,.376,.071,detail=2)
    for i in range(3):
        x=-.392+i*.392
        box('fnAsh',x,-.187,.421,.387,.022,.648,detail=1)
        if i<2:
            box('shadowglass',x,-.201,.311,.279,.012,.377,detail=1)
            box('fnEdge',x,-.209,.311,.276,.017,.015,detail=2)
            box('fnEdge',x,-.201,.563,.381,.004,.008,detail=2)
            box('steel',x,-.214,.636,.133,.018,.017,detail=2)
        box('steel',x+(.150 if i==0 else -.150),-.214,.455,.015,.019,.116,detail=2)
    for x in (-.31,-.12,.07):
        inst('rc_hotcup',x,0,.783,detail=2)
    cyl('steel',.319,.006,.942,.077,.321,18,detail=2)
    cyl('fnInk',.319,.006,1.108,.073,.035,16,detail=2)
    path('fnInk',[(.377,.006,1.027),(.442,.006,1.027),
                  (.449,.006,.878),(.378,.006,.866)],.013,6,detail=2)


def meeting():
    """Existing camera is local to the Jiyuan Education Bureau photo."""
    ensure_assets()
    # Keep the cooler appearance, inset and devices visible in the actual room.
    y0=7.035
    box('rcDesk',0,y0,.735,2.200,9.000,.050,solid=True,bevel=.009,detail=1)
    box('collision',0,y0,.36,2.20,9.,.703,solid=True)
    box('rcInlay',0,y0,.762,.638,8.615,.004,detail=1)
    for s in (-1,1):
        box('rcDeskEdge',s*.332,y0,.763,.007,8.615,.003,detail=2)
        box('rcDeskEdge',s*.352,y0,.375,.074,8.765,.680,detail=1)
        box('rcDeskEdge',s*.758,y0,.545,.039,8.747,.334,detail=1)
        box('rcDesk',0,y0+s*4.332,.371,2.014,.083,.688,detail=1)
        box('rcSoft',0,y0+s*4.332,.036,1.969,.073,.060,detail=2)
    for y in (2.648,5.036,9.033,11.422):
        box('rcDeskEdge',0,y,.765,.358,.188,.008,bevel=.002,detail=2)
        box('rcFold',0,y,.771,.337,.167,.005,detail=2)
    for s in (-1,1):
        # The ten microphone positions on each edge follow the meeting room
        # photograph independently of the number of conference seats.
        for i in range(10):
            inst('rc_gooseneck',s*.584+.085,2.764+i*.944,.761,s*R,detail=2)
        for i in range(14):
            y=y0+(i-6.5)*.643
            x=s*1.439
            inst('fn_meet',x,y,.011,s*R,detail=1)
            interact('seat',x,y,1.195,yaw=s*R)
            if i%2==0:
                cyl('rcCloud',s*.611,y-.239,.762,.041,.004,12,detail=2)
                cyl('rcDeskEdge',s*.611,y-.239,.765,.034,.005,12,detail=3)
            if i in (2,4,6,7,8,10,12):
                with at(s*.922,y+.043,.761,R*s+.044*sin(i)):
                    box('white',0,0,.006,.219,.282,.011,detail=2)
                    box('rcEnamel',-.069,.012,.016,.009,.110,.009,rz=-.25,detail=2)
                inst('rc_hotcup',s*.841,y+.253,.761,detail=2)
            if i in (2,4,6,8,10):
                box('rcRedvelvet',s*.697,y-.202,.812,.009,.209,.103,ry=.24,detail=2)
        for i in range(7):
            y=y0+(i-3)*1.204
            x=s*3.471
            box('rcDesk',x,y,.735,.420,1.200,.050,solid=True,bevel=.006,detail=1)
            box('rcDeskEdge',x-s*.178,y,.444,.037,1.181,.530,detail=1)
            for t in (-1,1):
                box('rcDesk',x,y+t*.579,.366,.414,.040,.707,detail=1)
                inst('fn_side',s*4.024,y+t*.298,.011,s*R,detail=1)
                interact('seat',s*4.024,y+t*.298,1.195,yaw=s*R)
                if (i+t)%3==0:
                    inst('rc_hotcup',x,y+t*.361,.761,detail=2)
    with at(4.386,12.212,.010,-R):tea_cabinet()

def lab_stool():
    """Four powder-coated legs and a screw-adjustable round seat, 45 cm high."""
    cyl('fnBlue',0,0,.437,.158,.026,20,bevel=.005,detail=1)
    cyl('fnAluminium',0,0,.414,.079,.020,14,detail=2)
    cyl('fnAluminium',0,0,.372,.019,.109,10,detail=2)
    cyl('fnCase',0,0,.319,.044,.062,10,detail=1)
    for i in range(4):
        a=i*R
        x=.196*cos(a);y=.196*sin(a)
        beam('fnAluminium',(.032*cos(a),.032*sin(a),.327),(x*.738,y*.738,.306),.024,.039,detail=2)
        beam('rcCloud',(x*.738,y*.738,.306),(x,y,.017),.022,.039,detail=1)
        cyl('fnRubber',x,y,.014,.023,.028,8,detail=2)
    cyl('collision',0,0,.225,.191,.45,12,solid=True)


def double_station(wet):
    # Two 1.20 × .60 m student benches opposite one another. The smaller
    # biology room uses an inset central basin to retain its cross-aisles.
    box('collision',0,0,.390,1.20,1.20,.780,solid=True)
    for s in (-1,1):
        if not wet:
            box('fnCeramic',0,s*.300,.769,1.198,.598,.022,bevel=.003,detail=1)
        else:
            box('fnCeramic',0,s*.426,.769,1.198,.345,.022,bevel=.003,detail=1)
            box('fnCeramic',-.335,s*.126,.769,.528,.251,.022,detail=1)
            box('fnCeramic',.568,s*.126,.769,.061,.251,.022,detail=1)
        box('fnCeramicEdge',0,s*.587,.751,1.190,.021,.021,detail=2)
        box('fnAluminium',0,s*.538,.715,1.169,.036,.066,detail=1)
        for j in (-1,1):
            x=.549*j
            # Lower die-cast foot, slightly raked central member and crown.
            box('fnCase',x,s*.302,.042,.062,.547,.057,bevel=.009,detail=1)
            box('fnAluminium',x,s*.302,.038,.066,.353,.015,detail=2)
            beam('fnAluminium',(x,s*.257,.064),(x,s*.330,.686),.056,.122,detail=1)
            box('fnCase',x,s*.299,.720,.067,.544,.068,detail=1)
            for y in (.096,.504):
                cyl('fnRubber',x,s*y,.012,.029,.024,8,detail=2)
                cyl('fnAluminium',x,s*y,.074,.016,.012,8,detail=3)
            # Open perforated plastic tray for the school bag.
            u=.269*j
            box('fnCase',u,s*.408,.548,.425,.270,.016,detail=2)
            for t in (-1,1):
                box('fnCase',u+t*.202,s*.408,.623,.021,.270,.158,detail=2)
            for t in range(6):
                box('fnAluminium',u-.151+t*.06,s*.278,.616,.026,.019,.139,detail=2)
            box('fnCase',u,s*.278,.686,.41,.024,.025,detail=2)
            box('fnCase',u,s*.543,.565,.405,.016,.034,detail=2)
            if j==s:
                box('fnAluminium',u,s*.551,.566,.097,.010,.012,detail=3)


def water_basin():
    """0.60 × 0.50 m PP inset with rim, drain, overflow and swivel spout."""
    u=.234
    box('fnCase',u,0,.278,.58,.478,.487,detail=1)
    for s in (-1,1):
        box('fnCream',u,s*.210,.622,.60,.080,.288,detail=1)
        box('fnCream',u+s*.263,0,.622,.074,.346,.288,detail=1)
        box('fnCase',u,s*.235,.778,.60,.030,.032,bevel=.004,detail=2)
        box('fnCase',u+s*.285,0,.778,.030,.460,.032,bevel=.004,detail=2)
    cyl('steel',u-.090,.04,.522,.036,.005,14,detail=2)
    cyl('fnRubber',u-.090,.04,.526,.023,.004,12,detail=2)
    box('fnAluminium',u+.088,.170,.720,.068,.003,.021,detail=3)
    x=u+.251
    cyl('fnAluminium',x,0,.787,.035,.042,10,detail=2)
    path('white',[(x,0,.79),(x,0,1.053),(x-.018,0,1.086),
         (x-.046,0,1.103),(x-.184,0,1.103),(x-.203,0,1.072),(x-.203,0,1.037)],.014,10,detail=1)
    cyl('fnAluminium',x-.203,0,1.034,.015,.034,10,detail=2)
    rod('fnCase',(x,-.048,.875),(x,.048,.875),.021,8,detail=2)
    for s in (-1,1):
        cyl('fnBlue' if s>0 else 'fnSea',x,s*.050,.879,.024,.043,10,rx=R,detail=2)


def terminal():
    # A rounded, two-sided local control unit on the end of the service arm.
    box('fnCase',0,0,0,.291,.089,.183,bevel=.019,detail=1)
    for k in (-1,1):
        with at(0,0,0,0 if k<0 else pi):
            box('fnBlue',0,-.046,0,.265,.007,.158,detail=1)
            box('fnInk',-.041,-.051,.034,.078,.007,.048,detail=2)
            box('fnMeter',-.041,-.056,.034,.065,.005,.037,detail=2)
            for x in (-.079,-.021):
                cyl('red' if x<-.03 else 'fnInk',x,-.063,-.036,.016,.027,10,rx=R,detail=2)
            box('fnCream',.073,-.052,0,.073,.012,.092,detail=2)
            for s in (-1,1):
                box('fnInk',.074+.015*s,-.061,.009,.005,.007,.014,ry=.362*s,detail=3)
            box('fnInk',.074,-.061,-.016,.004,.007,.014,detail=3)
            box('fnMeter',-.109,-.054,.052,.013,.005,.006,detail=3)


def carrier(variant):
    # Top at Z=3.04. Two uninterrupted 1200 × 72 mm light strips per section.
    depth=.085 if variant==2 else .185
    for side in (-1,1):
        x=side*.437
        cyl('fnAluminium',x,0,3.308,.022,.568,8,detail=2)
        box('fnCase',x,0,3.576,.169,.123,.044,detail=2)
        box('fnAluminium',x,0,3.035,.117,.417,.034,detail=2)
    box('fnCase',0,0,3.04-depth/2,1.199,.629,depth,bevel=.009,detail=1)
    for s in (-1,1):
        box('fnAluminium',0,s*.310,3.039-.5*depth,1.199,.012,.56*depth,detail=1)
        box('fnGlow',0,s*.242,3.035-depth,1.200,.072,.013,detail=1)
        box('fnAluminium',0,s*.192,3.038-depth,1.20,.012,.015,detail=2)
    h=3.04-depth
    # White hemispherical pivot cover, 265 mm diameter, over the first axis.
    ball('white',-.161,0,h-.006,.135,sz=.148,n=14,detail=1)
    cyl('fnAluminium',-.161,0,h-.080,.059,.208,12,rx=R,detail=2)
    p0=(-.161,0,h-.088)
    p1=(-.017,0,1.977 if variant==2 else 1.894)
    rod('fnAluminium',p0,p1,.0325,12,detail=1)
    for t in (.137,.856):
        rod('fnCase',lerp(p0,p1,t),lerp(p0,p1,t+.038),.041,10,detail=2)
    if variant!=2:
        # The translucent hoses run to a station cabinet under the worktop.
        for i in (-1,1):
            path('fnSea' if i>0 else 'rcCloud',[(p1[0]+.121,i*.023,p1[2]-.106),
                (.139,i*.044,1.624),(.158,i*.194,1.241),(.169,i*.235,.785)],.009,7,detail=2)
    with at(p1[0],0,p1[2]-.085):terminal()


def exhaust():
    """Chemistry-only articulated extraction hood. Duct diameter 60 mm."""
    a=[(-.447,.161,2.875),(-.447,.161,2.334),(-.234,.163,1.931),(-.334,.168,1.557)]
    for u,v in zip(a,a[1:]):
        rod('fnAluminium',u,v,.030,10,detail=1)
        for t in (.052,.882):
            rod('fnInk',lerp(u,v,t),lerp(u,v,t+.05),.034,9,detail=2)
    for p in a[1:]:
        cyl('fnInk',*p,.047,.095,12,rx=R,detail=1)
        cyl('rcCloud',*p,.028,.113,12,rx=R,detail=2)
    x,y,z=a[-1]
    cyl('fnCase',x,y,z-.056,.042,.081,12,detail=2)
    cyl('fnCase',x,y,z-.151,.145,.119,18,r2=.043,detail=1)
    cyl('fnAluminium',x,y,z-.212,.150,.015,18,detail=1)
    cyl('fnInk',x,y,z-.219,.135,.006,18,detail=2)

def meter():
    """Analogue panel meter, viewed from the student's side."""
    box('fnBlue',0,0,.083,.197,.082,.166,bevel=.009,detail=2)
    box('fnPaper',0,-.043,.104,.177,.007,.092,detail=2)
    for i,a in enumerate(lin(-.962,.962,31)):
        major=i%5==0
        r=.063 if major else .066
        beam('black',(r*sin(a),-.048,.067+r*cos(a)),
             (.071*sin(a),-.048,.067+.071*cos(a)),.0017 if major else .0012,.001,detail=3)
    for a,s in [(-.962,'0'),(0,'0.3'),(.962,'0.6')]:
        text3d(s,.050*sin(a),-.048,.067+.050*cos(a),.006 if a<0 else .017,
               .009,'fnInk',font='bold',depth=.0006,detail=3)
    rod('red',(0,-.051,.067),(-.069*sin(.962),-.051,.067+.069*cos(.962)),.0016,7,detail=2)
    cyl('fnInk',0,-.052,.067,.007,.004,10,rx=R,detail=3)
    text3d('A',0,-.042,.029,.016,.017,'fnCream',font='bold',depth=.0006,detail=3)
    for s in (-1,1):
        cyl('red' if s<0 else 'fnInk',s*.069,-.060,.028,.013,.033,8,rx=R,detail=2)


def static_circuit(x,y,z,scale,u,v):
    """At each passive bench the ammeter is wired in series at zero."""
    with at(x,y,z):
        inst('rc_circuit',0,0,0,scale=scale,detail=2)
        inst('fn_meter',u,v,0,detail=2)
        def local(x,y,z):return x*scale,y*scale,z*scale
        path('red',[local(-.101,.077,.089),local(-.146,.110,.084),
            local(-.119,.156,.059),local(-.059,.183,.020),
            local(.164,.179,.009),local(.226,.144,.009),
            (u-.139,v+.034,.011),(u-.132,v-.055,.011),
            (u-.103,v-.109,.022),(u-.069,v-.102,.028),
            (u-.069,v-.076,.028)],.0035,7,detail=2)
        path('rcSoft',[(u+.069,v-.076,.028),(u+.068,v-.141,.017),
            (u+.017,-.183*scale,.006),local(-.076,-.213,.009),
            local(-.291,-.201,.008),local(-.365,-.156,.016),
            local(-.365,-.106,.037)],.0035,7,detail=2)


def glassware():
    # Clear graduated cylinder, conical flask and a labelled amber bottle.
    cyl('fnGlass',-.096,0,.074,.062,.148,14,r2=.018,detail=2)
    cyl('fnGlass',-.096,0,.179,.018,.061,12,detail=2)
    cyl('fnGlass',-.096,0,.209,.022,.008,12,detail=2)
    cyl('rcSea',-.096,0,.029,.058,.055,14,r2=.042,detail=2)
    for i in range(4):
        box('white',-.096,-.051+i*.006,.038+.021*i,.032,.003,.002,detail=3)
    cyl('fnGlass',.025,.029,.084,.027,.164,12,detail=2)
    cyl('fnCase',.025,.029,.005,.041,.01,12,detail=2)
    for j in range(5):
        box('fnBlue',.025,.001,.052+j*.021,.021,.002,.002,detail=3)
    cyl('fnBottle',.119,.011,.072,.042,.144,14,detail=2)
    cyl('fnBottle',.119,.011,.155,.042,.022,14,r2=.021,detail=2)
    cyl('fnInk',.119,.011,.174,.024,.029,12,detail=2)
    box('fnPaper',.119,-.031,.076,.052,.003,.047,detail=3)


def specimen():
    # Botanical leaf display under a clear cover, with a small blank label.
    box('fnAsh',0,0,.016,.189,.116,.032,bevel=.005,detail=2)
    box('fnGlass',0,0,.128,.173,.105,.212,detail=2)
    rod('rcSpruce',(-.021,0,.022),(.016,0,.198),.004,6,detail=2)
    for s in (-1,1):
        for j in range(3):
            z=.067+j*.044
            ball('fnDenim' if j%2 else 'rcSpruce',s*.032,0,z,.045,
                 sy=.011,sz=.022,ry=-s*.49,n=8,detail=2)
    box('fnPaper',0,-.057,.031,.118,.006,.032,detail=3)


def lab_cupboard(variant):
    # 1000 x 450 x 2000 mm adjustable shelves behind a pair of glass doors.
    box('collision',0,0,1.,1.,.45,2.,solid=True)
    box('fnCase',0,.21,.998,1.,.028,1.992,detail=1)
    for s in (-1,1):
        box('fnCream',s*.481,0,1,.038,.446,2.,detail=1)
        box('fnCream',s*.238,-.206,.285,.466,.036,.481,detail=1)
        box('fnGlass',s*.236,-.195,1.251,.412,.012,1.386,detail=1)
        box('fnAluminium',s*.018,-.205,1.251,.036,.033,1.412,detail=2)
        for z in (.406,1.153):
            box('fnBlue',s*.048,-.23,z,.018,.038,.151,detail=2)
    for i in range(5):
        z=.506+i*.365
        box('fnCase',0,0,z,.964,.449,.035,detail=1)
        if i==4:continue
        for k in range(3):
            x=(k-1)*.287
            if variant==0:inst('fn_specimen',x,-.06,z+.019,detail=2)
            if variant==1:inst('fn_glassware',x,-.04,z+.019,scale=.746,detail=2)
            if variant==2:inst('fn_meter',x,-.029,z+.019,detail=2)
    box('fnBlue',0,-.211,.044,.961,.029,.088,detail=1)
    box('fnCase',0,0,1.985,1.,.45,.03,detail=1)


def equipment(x,y,variant,col,row):
    if variant==2:
        # A primary circuit tray and the matching ammeter are visible from
        # alternate sides. Space between them keeps the tabletop legible.
        for k in (-1,1):
            if (col+row+(k>0))%3==0:continue
            r=pi if k>0 else 0
            with at(x,y+k*.293,.781,r):
                static_circuit(-.129,0,0,.846,.402,.052)
    elif variant==1:
        inst('fn_exhaust',x,y,0,detail=1)
        with at(x,y,0,pi):inst('fn_exhaust',0,0,0,detail=1)
        for s in (-1,1):
            if s==1 or col%2:
                inst('fn_glassware',x-.31,y+s*.341,.781,0 if s<0 else pi,detail=2)
            if s<0:
                with at(x+.218,y-.410,.781):
                    box('fnCase',0,0,.010,.379,.151,.02,detail=2)
                    for k in range(5):
                        u=-.135+k*.0675
                        cyl('fnGlass',u,0,.089,.017,.152,9,detail=2)
                        cyl('fnGlass',u,0,.163,.019,.004,9,detail=2)
                    for u in (-.178,.178):
                        cyl('fnAluminium',u,0,.056,.009,.099,8,detail=2)
                    box('fnCase',0,0,.091,.379,.070,.013,detail=2)
    else:
        for k in (-1,1):
            r=pi if k>0 else 0
            inst('rc_microscope',x-.347,y+k*.288,.781,r,scale=.83,detail=1)
            box('fnPaper',x+.057,y+k*.407,.786,.232,.197,.009,rz=.071*k,detail=2)
            for i in range(3):
                box('fnGlass',x+.285+i*.046,y+k*.383,.786,.034,.093,.007,detail=3)
                box('fnSea',x+.285+i*.046,y+k*.391,.791,.026,.029,.003,detail=3)


# One hand-operated teacher's rig. Dimensions in metres, local front -Y.
# The desk and laboratory type are drawn from the equipment schedule.
# Connections and ratings below are an illustrative classroom circuit.
_OPEN=.680
_HINGE=(-.061,-.085,.097)
_CONTACT=.123


def contact_blade():
    """Pivot is the centre of the left brass pin. Positive Y rotation closes."""
    def piece(material,x,z,w,d,h):
        box(material,x*cos(_OPEN)-z*sin(_OPEN),0,x*sin(_OPEN)+z*cos(_OPEN),
            w,d,h,ry=-_OPEN,bevel=min(.002,h*.24),detail=2)
    piece('gold',.071,0,.153,.013,.006)
    piece('fnInk',.162,.006,.045,.025,.020)
    piece('rcSoft',.168,.010,.036,.030,.021)
    for x in lin(.159,.179,4):
        piece('dark',x,.021,.002,.027,.002)


def _panel(x,y,z,tilt):
    """A point on a panel inclined away from a standing viewer."""
    def point(u,h,out=0):
        return x+u,y+h*sin(tilt)-out*cos(tilt),z+h*cos(tilt)+out*sin(tilt)
    return point


def _lead(m,anchors):
    """A stranded insulated lead bent through the sockets and strain reliefs."""
    a=[anchors[0]]+anchors+[anchors[-1]]
    samples=[]
    for b,c,d,e in zip(a,a[1:],a[2:],a[3:]):
        for t in (0,.333,.667):
            samples.append(tuple(y+.5*t*((z-x)+t*((2*x-5*y+4*z-w)+t*(3*(y-z)+w-x)))
                                 for x,y,z,w in zip(b,c,d,e)))
    path(m,samples+[anchors[-1]],.0036,7,detail=2)


def _instrument(x,y,sx,h,tilt):
    """Wedge case, non-slip feet, recessed fascia, occupied volume."""
    face=_panel(x,y,.009,tilt)
    a,b=sx*.5,.112
    m,n,r=face(0,h)
    corners=[(y,.009),(b,.009),(b,r),(n,r)]
    vs=[(x+d,p,q) for d in (-a,a) for p,q in corners]
    mesh('fnBlue',vs,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),
                     (2,3,7,6),(3,0,4,7)],detail=1)
    box('collision',x,(n+b)*.5,r*.5,sx,b-n,r,solid=True)
    box('rcSoft',*face(0,h*.5,.0015),sx-.012,.003,h-.012,rx=-tilt,detail=2)
    for s in (-1,1):
        for v in (y+.03,b-.03):
            cyl('rcSoft',x+s*(a-.027),v,.005,.014,.010,10,detail=2)
        for j in range(4):
            box('fnInk',x+s*(a+.0007),.043,r*.499+j*.012,.0018,.084,.0042,detail=3)
    return face


def _socket(q,tilt,color):
    for a,r,h,m in [(0,.017,.006,'fnInk'),(.008,.014,.016,color),
                    (.019,.009,.009,'steel'),(.032,.0095,.024,color)]:
        cyl(m,q[0],q[1]-cos(tilt)*a,q[2]+sin(tilt)*a,r,h,14,rx=R-tilt,detail=2)
    return q[0],q[1]-cos(tilt)*.044,q[2]+sin(tilt)*.044


def _supply():
    # Red is the positive source output. The readout is terminal voltage.
    t=.407
    f=_instrument(-.346,-.111,.232,.216,t)
    box('fnInk',*f(0,.156,.004),.187,.006,.076,rx=-t,detail=2)
    box('fnBoardGlass',*f(0,.156,.008),.171,.004,.061,rx=-t,detail=2)
    text3d('6.00 V',*f(0,.156,.011),.139,.036,'fnDigits',rx=-t,depth=.0006,font='mono',detail=2)
    text3d('直流电源',*f(0,.092,.004),.093,.019,'fnCream',rx=-t,depth=.0006,font='bold',detail=2)
    for s,g in [(-1,'−'),(1,'+')]:
        text3d(g,*f(s*.048,.047,.004),.015,.015 if s>0 else .003,'white',
               rx=-t,depth=.0005,font='bold',detail=2)
    cyl('fnInk',*f(0,.047,.008),.024,.015,18,rx=R-t,detail=2)
    cyl('fnAluminium',*f(0,.047,.020),.021,.014,18,rx=R-t,detail=2)
    box('fnInk',*f(0,.059,.028),.002,.001,.013,rx=-t,detail=2)
    for j in range(7):
        box('fnInk',-.410+j*.021,.053,.0095+.216*cos(t),.005,.064,.0014,detail=3)
    return _socket(f(.081,.047,.004),t,'red'),_socket(f(-.081,.047,.004),t,'rcSoft')


def _ammeter():
    # Uniform 0...0.6 A moving-coil face with 0.02 A subdivisions.
    t=.510
    sweep=.962
    rad=.109
    h=.079
    f=_instrument(.425,-.141,.300,.243,t)
    box('fnPaper',*f(0,.146,.004),.276,.003,.171,rx=-t,detail=2)
    for i,a in enumerate(lin(-sweep,sweep,31)):
        major=i%5==0
        def p(r,d=.006):return f(r*sin(a),h+r*cos(a),d)
        beam('fnInk',p(rad-.010 if major else rad-.006),p(rad+.001),
             .0022 if major else .0013,.0015,detail=2)
        if major:
            text3d('0' if i==0 else '0.'+str(i//5),*p(.128,.0062),.011 if not i else .025,
                   .0135,'fnInk',rx=-t,font='bold',depth=.0006,detail=2)
    text3d('A',*f(0,.031,.004),.020,.020,'fnCream',rx=-t,font='bold',depth=.0006,detail=2)
    needle=f(0,h,.012)
    # The offline scene shows the open circuit. In the walk-through this
    # level-4 stationary needle is replaced by the damped moving pointer.
    with proto('fn_dialPointer'):
        rod('red',(0,0,0),vec(needle,f(-rad*sin(sweep),h+rad*cos(sweep),.012)),.00165,12,detail=4)
    inst('fn_dialPointer',*needle,detail=4)
    cyl('rcSoft',*f(0,h,.014),.011,.008,14,rx=R-t,detail=2)
    cyl('fnAluminium',*f(0,h,.019),.005,.003,14,rx=R-t,detail=2)
    for s,g in [(-1,'+'),(1,'−')]:
        text3d(g,*f(s*.065,.034,.004),.015,.015 if s<0 else .003,'white',
               rx=-t,depth=.0005,font='bold',detail=2)
    contacts=(_socket(f(-.099,.034,.004),t,'red'),_socket(f(.099,.034,.004),t,'rcSoft'))
    dial=dict(needle=vec(_HINGE,needle),tilt=t,sweep=sweep,radiusM=rad,fullScale=.6)
    return contacts,dial


def _card():
    # Static printed wiring diagram. The lower caption gives the closed-state result.
    t=.347
    f=_panel(.059,.252,.170,t)
    box('fnBlue',*f(0,.076),.848,.011,.152,rx=-t,bevel=.003,detail=1)
    box('fnPaper',*f(.225,.076,.006),.378,.002,.136,rx=-t,detail=2)
    for u in (-.329,.329):
        beam('fnAluminium',f(u,.036,-.011),(.059+u,.267,.004),.013,.013,detail=2)
        box('fnInk',.059+u,.264,.005,.047,.114,.010,detail=2)
    def label(s,u,d,w,h,m='white'):
        text3d(s,*f(u,d,.008),w,h,m,rx=-t,depth=.0006,font='bold',detail=2)
    label('串联电路',-.311,.109,.158,.034)
    label('每灯  3 V / 0.30 A',-.093,.109,.204,.021,'#bee4ff')
    label('合闸  6 V ÷ (10 Ω + 10 Ω) = 0.30 A',-.194,.045,.403,.023)
    def line(a,b,m='fnBlue'):
        rod(m,f(*a,.008),f(*b,.008),.0016,6,detail=2)
    # Positive terminal -> switch -> lamp 1 -> lamp 2 -> ammeter -> negative.
    for a,b in [((.086,.031),(.086,.068)),((.086,.080),(.086,.108)),
                ((.086,.108),(.129,.108)),((.129,.108),(.171,.126)),
                ((.176,.108),(.211,.108)),((.249,.108),(.291,.108)),
                ((.329,.108),(.373,.108)),((.373,.108),(.373,.031)),
                ((.373,.031),(.249,.031)),((.211,.031),(.086,.031)),
                ((.068,.080),(.104,.080)),((.076,.068),(.096,.068))]:
        line(a,b)
    for u in (.129,.176):cyl('fnBlue',*f(u,.108,.008),.004,.002,10,rx=R-t,detail=2)
    for u,d in [(.23,.108),(.31,.108),(.23,.031)]:
        path('fnBlue',[f(u+.019*cos(a),d+.019*sin(a),.008) for a in lin(0,2*pi,21)],.0014,5,detail=2)
        if d>.05:
            for k in (-1,1):line((u-.013,d+k*.013),(u+.013,d-k*.013))
    label('A',.23,.031,.014,.017,'fnBlue')
    label('6 V',.132,.069,.032,.014,'fnBlue')
    label('S',.151,.087,.010,.013,'fnBlue')
    label('L1',.230,.070,.018,.014,'fnBlue')
    label('L2',.310,.070,.018,.014,'fnBlue')

def _lamp(x,name):
    y=.077
    box('fnBlue',x,y,.066,.103,.067,.031,detail=2,bevel=.004)
    box('collision',x,y,.120,.078,.076,.142,solid=True)
    for t in (-1,1):
        cyl('gold',x+t*.042,y,.087,.006,.014,10,detail=2)
        cyl('fnInk',x+t*.042,y,.094,.008,.004,10,detail=2)
        box('gold',x+t*.042,y,.096,.010,.002,.001,rz=t*.68,detail=3)
    cyl('ceramic',x,y,.090,.031,.021,20,r2=.027,detail=2)
    cyl('brass',x,y,.108,.022,.024,18,r2=.019,detail=2)
    for i in range(3):
        cyl('gold',x,y,.106+.005*i,.022,.0027,18,detail=2)
    cyl('fnBulb',x,y,.124,.017,.021,18,r2=.020,detail=2)
    centre=(x,y,.161)
    ball('fnBulb',*centre,.037,sz=.043,n=20,detail=2)
    for t in (-1,1):
        rod('fnAluminium',(x+t*.005,y,.119),(x+t*.012,y,.161),.0013,6,detail=2)
    path('fnFilament',[(x-.012+.003*i,y,.161+.002*(i%2)) for i in range(9)],.0012,6,detail=2)
    text3d(name,x,y-.035,.067,.026,.014,'white',font='bold',depth=.0006,detail=2)
    return vec(_HINGE,centre)


def circuit():
    """One live, series-connected demonstration. Everything else is passive."""
    mat('fnBoardGlass','132623',.24,.07)
    mat('fnDigits','9affa7',.28,emit=1.1)
    mat('fnFilament','8e7040',.33,.71)
    mat('fnBulb','d8e9ee',.11,.015,kind='glass',alpha=.24)
    mat('fnLead','d63325',.53,kind='rubber')
    positive,negative=_supply()
    (red,black),dial=_ammeter()
    _card()
    box('rcMaple',0,0,.017,.426,.309,.034,bevel=.005,detail=1,solid=True)
    box('rcCeleste',0,0,.042,.387,.282,.016,bevel=.004,detail=2)
    for u in (-.174,.174):
        for v in (-.124,.124):
            cyl('steel',u,v,.052,.006,.005,10,detail=2)
            box('fnInk',u,v,.0547,.008,.0016,.0008,rz=.42,detail=3)
    bulbs=[_lamp(.069,'L1'),_lamp(-.059,'L2')]
    box('rcSoft',0,-.085,.063,.177,.051,.026,bevel=.004,detail=2)
    for x in (-.061,.062):
        box('gold',x,-.085,.079,.037,.032,.006,bevel=.001,detail=2)
        for s in (-1,1):
            box('gold',x,-.085+s*.009,.096,.022,.004,.028,detail=2)
    cyl('brass',*_HINGE,.005,.030,10,rx=R,detail=2)
    text3d('S',0,-.112,.063,.012,.015,'white',font='bold',depth=.0006,detail=2)
    # The two red leads do not cross. The black return runs along the front.
    _lead('fnLead',[positive,(-.260,-.164,.045),(-.208,-.153,.041),
          (-.161,-.106,.067),(-.116,-.085,.079),(-.072,-.085,.079)])
    _lead('fnLead',[(.073,-.085,.079),(.127,-.082,.082),(.156,-.044,.076),
          (.153,.039,.073),(.133,.074,.086),(.111,.077,.089)])
    _lead('fnLead',[(.027,.077,.089),(.020,.085,.108),(.006,.091,.112),
          (-.011,.087,.108),(-.017,.077,.089)])
    _lead('fnLead',[(-.101,.077,.089),(-.137,.086,.084),(-.153,.137,.079),
          (-.088,.182,.048),(.097,.183,.013),(.210,.162,.011),(.243,.069,.016),
          (.242,-.074,.016),(.272,-.182,.034),(.310,-.189,.043),red])
    _lead('rcSoft',[black,(.501,-.211,.045),(.411,-.234,.016),(.142,-.227,.008),
          (-.103,-.236,.007),(-.329,-.246,.007),(-.412,-.210,.022),negative])
    # The blade's lower edge reaches the 110 mm clip at this angle.
    contact=atan2(.110+.003-_HINGE[2],_CONTACT)
    interact('circuit',*_HINGE,proto='fn_contact',tiltOpen=_OPEN,contact=contact,
             reach=_CONTACT,volts=6.,ohms=10.,bulbs=bulbs,deck=.050-_HINGE[2],
             aim=vec(_HINGE,(.063,.003,.115)),**dial)


def demonstration(w,variant,live=False):
    # Teacher's bench is perpendicular to the students' long rows.
    x=w-(.645 if w<16 else .920)
    with at(x,3.303,0,-R):
        box('collision',0,0,.425,2.402,.704,.85,solid=True)
        round_plate('fnCeramic',0,0,.836,2.401,.701,.028,.049)
        box('fnCase',0,0,.431,2.348,.621,.778,detail=1)
        box('fnBlue',0,-.315,.071,2.34,.017,.071,detail=2)
        for i in range(5):
            u=(i-2)*.462
            box('fnCream',u,-.325,.466,.451,.030,.683,detail=2)
            box('fnAluminium',u,-.350,.689,.155,.028,.021,detail=2)
        box('fnInk',.757,.112,.975,.325,.074,.198,rx=-.147,detail=1)
        box('fnMeter',.757,.071,.978,.293,.012,.167,rx=-.147,detail=2)
        if live:
            with at(-.712,0,.852):circuit()
        elif variant==2:
            static_circuit(-.712,0,.852,1.,.456,.013)
        elif variant==1:
            inst('fn_glassware',-.518,0,.852,scale=1.32,detail=1)
            inst('fn_exhaust',-.247,-.085,0,detail=1)
            path('fnAluminium',[(-.694,.076,2.873),(-.694,.076,3.185),
                 (-.731,.076,3.222),(-1.503,.076,3.222)],.035,10,detail=1)
        else:
            inst('rc_microscope',-.522,.031,.852,detail=1)
            inst('fn_specimen',-.949,-.116,.852,detail=1)
        for side in (-1,1):
            box('fnGlow',side*.759,.018,2.933,1.144,.119,.054,detail=1)
            for t in (-1,1):
                cyl('fnAluminium',side*.759+t*.418,.019,3.264,.009,.643,8,detail=2)


def lab_ceiling(w,variant,wide=False):
    # Raised aluminium grid in multiples of 600 mm.
    z=3.616
    mid=5.340 if wide else 3.335
    depth=10.424 if wide else 6.392
    box('fnLEDwall',w*.5,mid,z,w-.167,depth,.043,detail=1)
    for i in range(ceil((w-.448)/.6)):
        box('rcBaffle',.265+i*.600,mid,z-.022,.004,depth-.003,.004,detail=2)
    for j in range(18 if wide else 11):
        box('rcBaffle',w*.5,.321+j*.6,z-.0225,w-.172,.004,.004,detail=2)
    for x in lin(2.12,w-2.06,5 if w>16 else 4):
        for y in ((3.751,6.929) if wide else (3.295,)):
            box('fnGlow',x,y,3.583,.594,.594,.017,detail=1)
    for x in (w*.263,w*.735):
        light(x,mid,3.022,199 if wide else 149 if w>16 else 109,'#f3f8fe',
              size=min(w*.437,7.17),sy=7.954 if wide else 4.691,when='always')
    if variant==1:
        for y in ((2.163,5.340,8.517) if wide else (1.787,4.815)):
            box('fnCase',w*.50,y,3.295,w-1.04,.601,.250,detail=1)
            for x in lin(1.462,w-1.519,7):
                box('fnAluminium',x,y,3.291,.037,.622,.263,detail=2)
            for x in (1.428,w-1.518):
                cyl('fnCase',x,y,3.176,.088,.297,12,detail=2)


def lab(x0,x1,z,variant,display,science_chart):
    ensure_assets()
    if 'fn_chart%d_0'%variant not in S['protos']:
        for i in range(4):
            with proto('fn_chart%d_%d'%(variant,i)):science_chart(variant,i)
    w=x1-x0
    small=w<16
    # Rotate the smaller biology room to face its existing western wall.
    with at(x1 if small else x0,78.61 if small else 72.,z,pi if small else 0):
        centers=([3.329,4.529,5.729,7.701,8.901,10.101,11.301] if small else
                 [3.675,4.875,7.703,8.903,11.737,12.937,16.202])
        for j,x in enumerate(centers):
            for k,y in enumerate((1.787,4.815)):
                inst('fn_pair'+str(int(variant!=2)),x,y,0,detail=1)
                if variant!=2:inst('fn_basin',x,y,0,detail=1)
                inst('fn_carrier'+str(variant),x,y,0,detail=1)
                equipment(x,y,variant,j,k)
                for s in (-1,1):
                    for dx in (-.296,.296):
                        a=x+dx;b=y+s*.854
                        inst('fn_stool',a,b,0,detail=1)
                        interact('seat',a,b,1.171,yaw=pi if s>0 else 0)
        # Four 400 × 600 classroom panels, scaled from existing science art.
        # The display faces toward the pupil benches in local -X.
        for i,x in enumerate(lin(2.342,w-2.419,4)):
            inst('fn_chart%d_%d'%(variant,i),x,.159 if not small else 6.451,
                 2.183,0 if small else pi,scale=.336,detail=1)
        for j,y in enumerate((.883,1.911,4.709,5.737)):
            inst('fn_cupboard'+str(variant),.321,y,0,R,detail=1)
        display(w-.274,3.323,1.848,3.366,1.889,-R,slide='lesson',
                title=('显微观察','物质与结构','电路实验')[variant],tag='科学实验')
        inst('rc_ac',.227,3.186,3.116,R,detail=1)
        demonstration(w,variant,live=(variant==2 and z<1))
        lab_ceiling(w,variant)

def museum_machines(x,y,z,station):
    """Replace one 2.35 m project table with two 4-seat PC benches."""
    # The museum is built before the computer classroom. Reuse the same
    # devices and fitting code without calling computer.build() a second time.
    import computer
    if 'pc_screen' not in S['protos']:
        computer.materials()
        computer.prototypes()
    with at(x,y,z,-R):
        for side in (-1,1):
            computer.bank(min(0,side*.5),max(0,side*.5),4,first=-.900)
            computer.bench(.174*side,side,4,station+(4 if side>0 else 0),first=-.900)


def south_labs(z,display,door_button):
    """Two wider rooms per upper storey. Existing entrance hinges are retained."""
    floor=2 if z<6 else 3
    part('资源中心 · 南翼第%d层实验室'%floor)
    box('ivory',47.704,137.597,z+1.967,.158,10.397,3.934,solid=True)
    for u in (47.615,47.793):
        box('plinth',u,137.597,z+.057,.028,10.396,.114,detail=1)
    # Aisles run straight in from x=37.401 and x=56.933.
    for x0,w,variant in ((31.,16.704,2),(47.704,16.706,1)):
        with at(x0,132.31,z):
            centers=([2.093,4.291,8.562,10.935,13.337] if variant==2 else
                     [2.093,4.442,6.783,11.324,13.461])
            # Two five-bay rows and a four-bay row. Each bay consists of two
            # desks with two places per side. The fifth window bay is open.
            for k,y in enumerate((2.163,5.340,8.517)):
                for j,x in enumerate(centers):
                    if k==2 and j==4:continue
                    inst('fn_pair'+str(int(variant!=2)),x,y,0,detail=1)
                    if variant==1:inst('fn_basin',x,y,0,detail=1)
                    inst('fn_carrier'+str(variant),x,y,0,detail=1)
                    equipment(x,y,variant,j,k)
                    for side in (-1,1):
                        for dx in (-.296,.296):
                            u=x+dx;v=y+side*.854
                            inst('fn_stool',u,v,0,detail=1)
                            interact('seat',u,v,1.171,yaw=pi if side>0 else 0)
            # Corresponding equipment cupboards, teaching wall and blinds.
            for y in (1.003,2.039,3.075,7.604,8.640,9.676):
                inst('fn_cupboard'+str(variant),.321,y,0,R,detail=1)
            for i,y in enumerate((1.541,2.960,7.715,9.143)):
                inst('fn_chart%d_%d'%(variant,i),w-.118,y,2.104,-R,scale=.336,detail=1)
            for y in (1.77,8.89):inst('rc_ac',.227,y,3.115,R,detail=1)
            display(w-.274,5.340,1.866,3.368,1.894,-R,slide='lesson',
                    title='电荷与电场' if variant==2 else '分子结构',tag='科学实验')
            with at(0,2.037,0):demonstration(w,variant)
            lab_ceiling(w,variant,wide=True)
            if variant==1:
                rod('fnAluminium',(w-.844,5.449,3.222),
                    (w-.844,6.843,3.222),.035,10,detail=1)
        door_button(x0+(7.764 if variant==2 else 10.590),132.516,z,pi,radius=7.21)
    part('资源中心 · 第%d层阅览区'%floor)


def ensure_assets():
    if 'fn_long' in S['protos']:return
    palette_local()
    for name,fn in [('fn_meet',meeting_chair),('fn_long',study_long),
        ('fn_round',study_round),('fn_stool',lab_stool),('fn_basin',water_basin),
        ('fn_meter',meter),('fn_exhaust',exhaust),('fn_specimen',specimen),('fn_glassware',glassware)]:
        with proto(name):fn()
    with proto('fn_contact'):contact_blade()
    with proto('fn_side'):meeting_chair(True)
    for i in range(2):
        with proto('fn_reader'+str(i)):study_chair('fnCream' if i==0 else 'fnInk')
        with proto('fn_pair'+str(i)):double_station(i)
        for kind in ('serial','low','high'):
            with proto('fn_'+kind+str(i)):bookcase(kind,i)
    for j in range(3):
        with proto('fn_carrier'+str(j)):carrier(j)
        with proto('fn_cupboard'+str(j)):lab_cupboard(j)
    for j in range(4):
        with proto('fn_spines'+str(j)):bookrow(j)


def build():
    # Register only after all older views, including computer. Geometry is
    # called in the resource wing so it shares the proper local transform.
    view('chemistry','化学实验室',(45.934,75.399,6.0),(59.223,75.171,5.61),
         area='资源中心',fov=76,
         note='按丰李学校采购文件补绘万向吸风罩、水槽柜、白色悬臂和黑陶瓷实验台。房间、器材摆法和颜色按空间推测。')
    view('biology','生物实验室',(31.455,75.224,1.80),(21.156,75.391,1.390),
         area='资源中心',fov=76,
         note='吊装设备、实验台、标本柜按丰李学校采购要求绘制。房间位置、显微镜和标本陈列按教学用途设计。')
    view('stackstair','阶梯阅读区',(43.558,136.759,1.80),(36.990,140.236,1.366),
         area='资源中心',fov=84,
         note='阅读台阶的嵌书格和绿色方垫按采购示意图绘制，阶梯进深、靠窗位置和期刊架排布按空间估计。')
    view('stackcafe','窗边圆桌',(63.221,142.281,1.80),(48.137,136.357,1.286),
         area='资源中心',fov=79.5,
         note='白色圆桌直径 80 厘米，搭配黑白阅读椅。窗户、圆桌和书柜的位置关系为推测。')
