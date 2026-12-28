"""Houde, second-floor seminar rooms. Build after resource.build().
The Fengli-specific schedules are in the city's August 2023 furniture
tender, pp.86–92, and March 2023 smart campus tender, p.129. The shared
furniture illustration is not a photograph. Location, seating layout,
service alcove, display content and lighting are interpretations.
See research/plan/gaps.md for sources. Call add_view() from observations.
"""
from geom import *

Z=4.38
R=pi/2
CY=24.795
# Room bounds, long-table centre, screen centre, corridor door and display.
# The centre bay has a 5.35 x 9.44 m seating area beside a tea alcove.
rooms=((26.54,33.60,29.940,29.940,30.825,'stars'),
       (33.60,40.70,36.354,36.354,37.950,'prep'),
       (48.21,55.32,51.522,50.988,52.620,'lesson'))
# 86 inch diagonal, 16:9 active area.
W=86*.0254*16/sqrt(16**2+9**2)
H=W*9/16

def add_view():
    view('seminar','小会议室',(37.922,28.805,6.00),(36.247,22.29,5.715),fov=76,
         area='厚德楼 · 二层',
         note='五米长桌、十八把黑椅和 86 英寸会议屏依据丰李学校采购清单。房间位置、桌椅摆法和屏幕内容为推测与创作。')

def materials():
    mat('sm_oak','ddc5a1',.44,kind='wood',scale=2.14)
    mat('sm_lightoak','ead4b1',.47,kind='wood',scale=1.61)
    mat('sm_edge','a17b59',.38,kind='wood',scale=.85)
    mat('sm_back','2a2c2c',.88,kind='textile',scale=.108)
    mat('sm_pad','353532',.84,kind='textile',scale=.28)
    mat('sm_powder','242a2e',.34,.39,kind='metal',scale=1)
    mat('sm_reed','737f79',.83,kind='textile',scale=1.3)
    mat('sm_leaf','345d52',.78,kind='textile',scale=1.88)
    mat('sm_page','f6f1e4',.805,kind='plain')
    mat('sm_light','fffbf3',.32,emit=2.4)
    mat('sm_ink','f4f1df',.73,emit=.73)
    mat('sm_amber','d6af72',.57,emit=.42)
    for j,color in enumerate(('17384c','205248','284865')):
        mat('sm_hue'+str(j),color,.54,emit=.31)

def chair(tall):
    # Items 62 and 68. Tuned as separate frame sizes; the soft back is
    # curved in plan, leans 5 cm and has two layers of dark mesh fabric.
    h=1 if tall else .950
    L=.590 if tall else .635
    rear=.314-L
    box('sm_powder',0,.018,.415,.471,.494,.052,bevel=.010,detail=1)
    box('sm_pad',0,.047,.467,.499,.534,.081,bevel=.021,detail=1)
    box('sm_back',0,.054,.505,.472,.483,.011,bevel=.005,detail=2)
    for s in (-1,1):
        x=s*.269
        path('sm_powder',[(x,.224,.021),(x,.171,.620),(x,.141,.648),
             (x,-.173,.648),(x,-.202,.627),(x,rear+.049,.021)],.018,7,detail=1)
        for y in (.224,rear+.049):
            cyl('rubber',x,y,.012,.019,.024,8,detail=2)
        for y in (.196,-.191):
            rod('sm_powder',(x,y,.431),(x*.74,y,.431),.014,7,detail=2)
        box('rcSoft',x,.003,.659,.042,.328,.024,bevel=.009,detail=1)
        path('sm_powder',[(x*.87,-.102,.421),(x*.87,-.205,.437),
              (x*.856,rear+.048,.624)],.017,7,detail=1)
    def point(u,v,d):
        return (.245*u*(1-.058*v*v),rear+.071*u*u+.062*(1-v)+d,.506+(h-.523)*v)
    for m,d,du,dv in (('sm_powder',.0,1,0),('sm_back',.033,.98,.01),('sm_back',-.004,.943,.025)):
        vs=[point(u,v,d) for v in (dv,1-dv) for u in lin(-du,du,11)]
        fs=[(i,i+1,i+12,i+11) for i in range(10)]
        mesh(m,vs,fs if d<=0 else [f[::-1] for f in fs],smooth=True,detail=1)
    for v in (.0,1.0):
        path('sm_powder',[point(u,v,.016) for u in lin(-1,1,9)],.017,7,detail=1)
    for s in (-1,1):rod('sm_powder',point(s,0,.016),point(s,1,.016),.017,7,detail=1)
    path('sm_pad',[point(u,.394,-.007) for u in lin(-.93,.93,9)],.0027,5,detail=2)
    box('collision',0,.001,.337,.558,L-.037,.674,solid=True)
    box('collision',0,rear+.052,.72,.473,.075,h-.445,solid=True)

def conference_table():
    # 50 mm oak-colour top and 25 mm enclosed panel bases.
    box('sm_oak',0,0,.735,1.80,5,.050,bevel=.010,detail=1)
    box('sm_edge',0,0,.707,1.762,4.945,.006,detail=2)
    box('rcSoft',0,0,.686,1.572,4.594,.036,bevel=.008,detail=1)
    for j in (-1,0,1):
        y=j*1.724
        box('rcSoft',0,y,.031,1.17,.181,.062,detail=1)
        for s in (-1,1):
            box('sm_oak',0,y+s*.092,.361,1.201,.025,.612,detail=1)
            box('sm_lightoak',s*.588,y,.361,.025,.159,.612,detail=1)
    box('sm_oak',0,0,.473,.047,3.47,.381,detail=1)
    # Cable trough follows the table grain; brass rims catch the window.
    for sign in (-1,1):
        box('sm_edge',sign*.192,0,.7605,.003,4.991,.001,detail=2)
        box('sm_edge',0,sign*.834,.7605,1.786,.002,.001,detail=2)
        for j in range(2):
            y=sign*(.569+1.134*j)
            box('alu',0,y,.761,.148,.281,.003,bevel=.002,detail=2)
            box('sm_powder',0,y,.763,.134,.268,.002,bevel=.001,detail=2)
            box('rcFold',.011,y,.7647,.106,.261,.0014,detail=2)
            for v in (-1,1):
                cyl('steel',.052,y+v*.118,.766,.004,.0013,8,detail=3)
    box('collision',0,0,.38,1.80,5,.760,solid=True)

def note():
    # Original anonymous classroom-observation slip and pen.
    box('rcSpruce',.005,.001,.002,.224,.300,.004,bevel=.001,detail=2)
    box('sm_page',0,0,.005,.209,.290,.002,detail=2)
    text3d('课堂观察',0,.113,.0067,.078,.016,'sm_leaf',font='bold',depth=.0003,rx=-R,detail=3)
    for y in lin(-.120,.090,13):
        box('rcBaffle',0,y,.0065,.171,.0007,.0007,detail=3)
    for i in range(5):
        w=.044+.082*(.5+.5*cos(i*2.09))
        box('rcFold',-.082+w*.5,.081-i*.0175,.0067,w,.0021,.0007,detail=3)
    with at(.069,-.054,.0115,-.063):
        cyl('sm_powder',0,0,0,.0047,.123,8,rx=R,detail=2)
        cyl('alu',0,.068,0,.001,.013,8,rx=R,r2=.0047,detail=2)
        box('steel',0,-.041,.005,.003,.037,.001,detail=3)

def credenza():
    # Faces -Y, 1.80 m long, under-counter tea storage.
    box('sm_powder',0,0,.041,1.706,.336,.082,detail=1)
    box('sm_oak',0,0,.418,1.80,.411,.684,bevel=.007,detail=1)
    box('rcPorcelain',0,0,.778,1.833,.436,.043,bevel=.005,detail=1)
    box('collision',0,0,.40,1.833,.436,.80,solid=True)
    for j in range(4):
        x=(j-1.5)*.444
        box('sm_lightoak',x,-.214,.418,.44,.018,.672,detail=1)
        box('rcDeskEdge',x,-.224,.736,.406,.009,.014,detail=2)
        box('sm_powder',x+(.165 if j%2==0 else -.165),-.241,.586,.014,.035,.149,detail=2)
    box('rcWalnut',-.236,-.024,.812,.60,.304,.024,bevel=.009,detail=2)
    for j in range(3):inst('rc_hotcup',-.391+j*.144,-.07,.824,detail=2)
    cyl('sm_powder',.319,0,.812,.105,.024,20,detail=2)
    cyl('rcCloud',.319,0,.957,.094,.268,20,r2=.079,detail=2)
    cyl('sm_powder',.319,0,1.105,.08,.034,20,detail=2)
    path('sm_powder',[(.378,0,1.089),(.443,0,1.086),(.457,0,.918),(.406,0,.907)],.012,7,detail=2)
    inst('rc_plant',-.714,.023,.801,scale=.326,detail=2)

def tablet():
    # Clear active opening, with a rounded bezel and a narrow pen ledge.
    box('sm_powder',0,.046,0,W+.074,.087,H+.078,bevel=.014,detail=1)
    box('rcScreen',0,.005,0,W+.027,.012,H+.033,bevel=.005,detail=1)
    box('sm_powder',0,.068,H*.5+.049,.169,.079,.057,bevel=.008,detail=2)
    cyl('black',0,.025,H*.5+.049,.020,.016,14,rx=R,detail=2)
    cyl('rcBrightGlass',0,.016,H*.5+.049,.010,.003,14,rx=R,detail=3)
    box('rcPlinth',0,.001,-H*.5-.053,.521,.073,.016,detail=2)
    for s in (-1,1):cyl('rcCloud',s*.109,-.021,-H*.5-.038,.006,.162,8,ry=R,detail=2)
    for j in range(4):box('rcFold',.668+j*.051,-.001,-H*.5-.027,.036,.006,.009,detail=3)
    box('rcGreen',.9,-.003,-H*.5-.027,.015,.005,.006,detail=2)
    # Air gap for low-voltage cabling at the back.
    box('rcCasement',0,.172,0,.757,.176,.423,detail=2)
    box('rcPorcelain',0,.235,-.854,.081,.052,.876,detail=2)
    path('rcSoft',[(-.2,.066,-.31),(-.2,.071,-.578),(-.166,.129,-.644),
        (-.041,.225,-.644)],.007,6,detail=2)

def screen(n,slide):
    inst('sm_tablet',0,0,0,detail=1)
    box('sm_hue'+str(n),0,-.002,0,W,.003,H,detail=1)
    # The static slate names the interactive lesson, without official branding.
    name=('卫星的圆轨道','阅览室怎样分座','正弦定理')[n]
    text3d('教学研讨',-.618,-.006,.267,.321,.061,'sm_amber',font='bold',depth=.0015,detail=1)
    text3d(name,-.771+.062*len(name),-.006,.041,len(name)*.124,.117,
           'sm_ink',font='bold',depth=.0015,detail=1)
    box('sm_amber',-.657,-.006,-.137,.218,.0017,.009,detail=2)
    text3d(('从周期谈起','从一张座位表谈起','从三角形谈起')[n],-.473,-.006,-.249,.610,.057,
           'sm_ink',font='sans',depth=.0015,detail=2)
    with at(.523,-.006,.01):
        if n==1:
            for i in range(4):
                for j in range(4):
                    box('sm_amber' if (j+2*i)%5==0 else 'sm_ink',
                        (j-1.5)*.118,0,(i-1.5)*.118,.088,.002,.078,bevel=.001,detail=1)
        else:
            path('sm_ink',[(.251*cos(a),0,.251*sin(a)) for a in lin(0,2*pi,41)],.005,5,detail=1)
            if n==0:
                cyl('sm_amber',0,0,0,.123,.002,22,rx=R,detail=1)
                cyl('sm_amber',.186,-.003,.169,.031,.004,12,rx=R,detail=1)
            else:
                path('sm_amber',[(.251*cos(a),-.002,.251*sin(a)) for a in (.23,2.03,3.76,.23)],.007,6,detail=1)
    interact('screen',0,-.022,0,w=W,h=H,slide=slide)

def lights():
    # Parallel slim pendants over the table. The light falls on both writing lanes.
    for x in (-1.354,1.354):
        for y in (-1.99,1.99):
            box('white',x,y,3.439,.075,3.367,.081,bevel=.005,detail=1)
            box('sm_light',x,y,3.395,.066,3.345,.009,detail=1)
            for dy in (-1.294,1.294):
                cyl('frame',x,y+dy,3.714,.004,.465,6,detail=2)
                cyl('white',x,y+dy,3.915,.023,.045,8,detail=2)
    for y in (-3.39,3.39):
        box('rcCloud',0,y,3.909,.822,.336,.048,detail=2)
        for j in range(6):box('rcFold',0,y+(j-2.5)*.048,3.881,.77,.021,.009,detail=2)

def service_screen():
    # Partial height solid backing with oak fins, leaving two open ends.
    box('sm_reed',0,0,.459,.088,4.28,.918,solid=True,detail=1)
    box('sm_lightoak',0,0,.938,.139,4.32,.043,detail=1)
    for j in range(25):
        y=(j-12)*.173
        box('sm_oak',0,y,2.446,.065,.054,2.972,rz=.268,detail=1)
    box('collision',0,0,2.446,.076,4.24,2.972,solid=True)
    box('sm_edge',0,0,3.909,.137,4.327,.042,detail=2)

def furnish(n,bay):
    x0,x1,x,xscreen,entry,slide=bay
    with at(x,CY,Z,pi):
        inst('sm_table',0,0,0,detail=1)
        inst('sm_lights',0,0,0,detail=1)
        light(0,0,3.312,185,'#fff4df',3.92,sy=5.764,when='always')
        chair='sm_seat100' if n==1 else 'sm_seat95'
        for s in (-1,1):
            for j,y in enumerate(lin(-2.131,2.131,8)):
                yaw=s*R+.008*sin(y*5+3*n)
                cx=s*(1.195+.022*sin(j*4+2*n+s))
                inst(chair,cx,y,0,yaw,detail=1)
                if j in (1,5):interact('seat',cx,y,1.214,yaw=yaw)
                k=(j*2+3*s+n*4)%11
                if k in (0,1,2,5,6):
                    inst('sm_note',s*.618,y,.7601,yaw+.056*sin(j*5),detail=2)
                    if k in (1,5):inst('rc_hotcup',s*.56,y+.227,.7601,detail=2)
                if k==4:inst('rc_book',s*.569,y,.7602,yaw-.057,scale=.875,detail=2)
            inst(chair,0,2.785*s,0,pi if s>0 else 0,detail=1)
        inst('sm_note',-.064,2.239,.7601,pi+.051,detail=2)
        inst('rc_hotcup',.210,2.198,.7601,detail=2)
        if n==1:
            # Centred on a free portion of the table. The book's lower cover
            # sits just above the 760 mm surface when spawned.
            interact('book',-.531,-1.527,.7761,rz=-R+.064)
        for s in (-1,1):
            # Recessed comfort panels and oak skirting on the party walls.
            w=x-x0-.08 if s>0 else x1-x-.08
            for j in range(5):
                y=(j-2)*1.16
                box('sm_reed' if n==1 else 'rcSand',s*(w-.023),y,1.567,
                    .041,1.142,1.236,bevel=.004,detail=1)
            box('sm_edge',s*(w-.013),0,.052,.021,9.336,.104,detail=2)
            box('sm_oak',s*(w-.045),0,.932,.088,5.806,.047,detail=1)
        if n==1:inst('sm_fins',x-39.075,.04,0,detail=1)
        inst('sm_sideboard',x-x1+.351,0,0,R,detail=1)
        inst('rc_plant',x-x0-.66,4.004,0,scale=1.16,detail=1)
        inst('rc_ac',x-x0-.225,1.87,3.061,-R,detail=1)
        inst('rc_clock',x-x0-.118,-1.763,2.753,-R,detail=1)
        # The original facade includes an outdoor door in the western bay.
        # Retain the full path to it; shades only cover actual glass panes.
        if n!=0:
            a,b=((37.596,40.392) if n==1 else (51.837,54.616))
            u=x-(a+b)*.5
            box('rcBaffle',u,4.608,3.423,b-a,.098,.089,detail=1)
            d=1.016 if n==1 else .557
            box('sm_page',u,4.591,3.393-.5*d,b-a-.045,.013,d,detail=1)
            rod('frame',(u-(b-a)*.5,4.58,3.393-d),(u+(b-a)*.5,4.58,3.393-d),.015,8,detail=2)
            path('rcBaffle',[(u-1.317,4.556,3.411),(u-1.317,4.556,1.722),
                (u-1.274,4.556,1.711),(u-1.274,4.556,3.411)],.0035,5,detail=3)
        with at(x-xscreen,4.435,1.82):screen(n,slide)
        inst('rc_waste',x-x0-.487,-4.21,0,detail=2)
        # Switch plate on the latch side of the original inward-opening door.
        sx=x-entry+.961
        box('white',sx,-4.765,1.346,.136,.035,.139,bevel=.008,detail=1)
        box('rcPorcelain',sx,-4.740,1.346,.107,.021,.111,rx=.032,detail=2)
        box('rcGreen',sx,-4.728,1.375,.036,.004,.006,detail=2)
        interact('switch',sx,-4.715,1.346,radius=6.45)

def build():
    materials()
    part('厚德楼 · 二层小会议室')
    with proto('sm_seat95'):chair(False)
    with proto('sm_seat100'):chair(True)
    with proto('sm_table'):conference_table()
    with proto('sm_note'):note()
    with proto('sm_sideboard'):credenza()
    with proto('sm_tablet'):tablet()
    with proto('sm_lights'):lights()
    with proto('sm_fins'):service_screen()
    for n,bay in enumerate(rooms):furnish(n,bay)
