"""Staff learning centre, interpreted within the existing Houde ground floor.

The education bureau's 12 March 2025 procurement, section 5.1, names a
tea counter and upper cabinets, timber steps and a TV wall. The exchange
photograph shows a wood finish and the blue lettering over an opening.
This arrangement, the room assignment, colours and utensils are inferred.
Call from observations.build after the dorm basin and the teaching book.
"""
from geom import *
import dorm

A='厚德楼 · 教师发展中心一层'
Z=.188      # existing oak floor is 8 mm above the structural datum
R=pi/2

def palettes():
    for n,c,r,m,k,s in (
        ('oak','CEAB82',.44,0,'wood',1.23),('ash','ECD7B3',.47,0,'wood',1.46),
        ('wood','89583D',.42,0,'wood',.80),('shadow','54402E',.65,0,'wood',.67),
        ('reed','B68858',.39,0,'wood',.55),('green','50766D',.43,.03,'plain',1),
        ('mint','93ADA0',.37,.0,'plaster',1.2),('ivory','EBE8DC',.38,.04,'plaster',.7),
        ('slate','294254',.45,.03,'plain',1),('cotton','6E918C',.78,0,'textile',.14),
        ('cream','F9F3DF',.205,.02,'plain',1),('nickel','A2A6A6',.205,.755,'steel',.29),
        ('edge','31383B',.33,.36,'metal',.27),('plaque','E5DAAF',.36,.46,'metal',.27),
        ('felt','9DACA9',.54,0,'textile',.184),('dark','191D1F',.316,.07,'plain',1),
        ('ink','0E252F',.42,.1,'plain',1),('tea','8B5528',.085,0,'plain',1),
        ('tileA','C1CEC2',.237,0,'plaster',.47),('tileB','B6C6BE',.25,0,'plaster',.41),
        ('tileC','CFD7CC',.268,0,'plaster',.33)):
        mat('fh_'+n,c,r,m,kind=k,scale=s)
    mat('fh_light','FFE9C2',.54,emit=1.13)
    mat('fh_backlit','183A48',.336,.09,emit=.36)
    mat('fh_pixels','F6F1D4',.49,emit=.68)
    mat('fh_glass','BFD2CE',.103,.07,kind='glass',alpha=.178)

def vessel(material,profile,n=22):
    vs=[];fs=[]
    for j,(r,z) in enumerate(profile):
        for k in range(n):
            angle=k*2*pi/n
            vs.append((r*cos(angle),r*sin(angle),z))
            if j:
                a=(j-1)*n+k;b=(j-1)*n+(k+1)%n
                fs.append((a,b,b+n,a+n))
    mesh(material,vs,fs,detail=2,smooth=True)

def mug(material,full):
    # Rounded rim with a genuine hollow interior and a looped ceramic handle.
    vessel(material,[(.028,.001),(.032,.003),(.034,.008),(.037,.083),
                     (.0365,.087),(.034,.0877),(.033,.084),(.030,.009),(.001,.009)])
    path(material,[(.033+.031*cos(a),0,.045+.026*sin(a)) for a in lin(-1.58,1.58,14)],
         .0057,7,detail=2)
    if full:cyl('fh_tea',0,0,.070,.032,.0018,22,detail=2)
    cyl('fh_nickel',0,0,.012,.0342,.0020,22,detail=2)

def carafe():
    cyl('fh_dark',0,0,.012,.080,.024,28,detail=1)
    vessel('fh_nickel',[(.064,.020),(.073,.029),(.076,.057),(.068,.198),
                        (.063,.217),(.049,.224),(.046,.227)],n=30)
    path('fh_edge',[(.058,0,.195),(.092,0,.194),(.111,0,.168),(.112,0,.098),
                    (.102,0,.073),(.071,0,.067)],.011,8,detail=2)
    cyl('fh_dark',0,0,.228,.054,.014,26,detail=2)
    cyl('fh_wood',0,0,.241,.020,.014,20,detail=2)
    cyl('fh_dark',0,0,.206,.066,.004,24,detail=2)
    rod('fh_nickel',(-.052,0,.175),(-.111,0,.215),.021,16,r2=.014,detail=2)
    cyl('fh_dark',-.111,0,.216,.012,.002,16,ry=-.8,detail=2)

def casework():
    # Handles are recessed in the reveals. Shared plinth, separate lower doors.
    box('fh_shadow',0,-.331,.042,3.766,.566,.084,solid=True)
    box('fh_wood',0,-.358,.385,3.796,.619,.602,solid=True)
    for lo,hi in ((-1.898,-1.216),(-.680,1.898)):
        box('fh_wood',(lo+hi)*.5,-.358,.751,hi-lo,.619,.130,solid=True)
    for y in (-.622,-.123):
        box('fh_wood',-.948,y,.751,.536,.085,.130,solid=True)
    for j in range(8):
        x=-1.659+.474*j
        if j not in (3,4):
            box('fh_oak',x,-.681,.448,.469,.027,.716,bevel=.003,detail=1)
            box('fh_nickel',x,-.699,.786,.188,.012,.009,detail=2)
        else:
            for k in range(3):
                z=.21+k*.239
                box('fh_ash',x,-.681,z,.469,.027,.232,bevel=.003,detail=1)
                box('fh_nickel',x,-.699,z+.092,.168,.011,.008,detail=2)
    for x in (-1.899,1.899):
        box('fh_wood',x,-.366,.447,.014,.645,.734,detail=1)
    # Use the same hydraulic profile as the washroom. Retain the split top
    # at the bowl opening instead of covering it by one uninterrupted slab.
    with at(-.948,-.390,.032):dorm._basin()
    for lo,hi in ((-1.921,-1.453),(-.443,1.921)):
        box('dr_counter',(lo+hi)*.5,-.390,.853,hi-lo,.678,.077,solid=True,bevel=.004)
    for x in (-1.323,-.573):box('collision',x,-.390,.853,.260,.678,.077,solid=True)
    for y in (-.6445,-.1355):box('collision',-.948,y,.853,.490,.169,.077,solid=True)
    box('fh_nickel',0,-.728,.831,3.837,.003,.004,detail=2)
    # Pale glazed backsplash panels and a warm light under the hung cabinet.
    box('fh_ivory',0,-.030,1.257,3.82,.050,.752,detail=1)
    for i in range(18):
        for j in range(3):
            box(('fh_tileA','fh_tileB','fh_tileC')[(i+i//4+2*j)%3],
                (i-8.5)*.211,-.059,1.013+.233*j,.208,.009,.230,bevel=.002,detail=2)
    box('dr_counter',0,-.079,.918,3.827,.046,.052,bevel=.003,detail=1)
    box('fh_edge',0,-.339,1.605,3.704,.052,.020,detail=2)
    box('fh_light',0,-.339,1.593,3.683,.037,.006,detail=1)
    box('fh_wood',0,-.208,1.627,3.824,.405,.030,detail=1)
    box('fh_wood',0,-.208,2.529,3.824,.405,.035,detail=1)
    box('fh_ash',0,-.015,2.074,3.805,.018,.883,detail=1)
    for i in range(5):
        x=(i-2)*.949
        box('fh_oak',x,-.204,2.076,.026,.396,.870,detail=1)
    box('fh_oak',0,-.196,2.047,3.774,.378,.027,detail=1)
    box('collision',0,-.207,2.071,3.814,.417,.954,solid=True)
    for i in range(8):
        x=(i-3.5)*.4745
        if i in (2,3,4,5):
            box('fh_glass',x,-.403,2.073,.456,.007,.841,detail=1)
            for side in (-1,1):
                box('fh_wood',x+side*.224,-.411,2.073,.016,.024,.858,detail=1)
                box('fh_wood',x,-.411,2.073+side*.422,.458,.024,.018,detail=1)
            for j in range(3):
                inst('fh_cup'+str((j+i)%2),x+.127*(j-1),-.25,1.643,.38,detail=2)
            for j in range(2):
                with at(x+.156*(j-.50),-.212,2.061):
                    cyl(('fh_mint','fh_cream','fh_green')[(i+j)%3],0,0,.102,.065,.204,18,detail=2)
                    cyl('fh_wood',0,0,.218,.067,.027,18,detail=2)
                    cyl('fh_plaque',0,0,.199,.0655,.006,18,detail=2)
        else:
            box('fh_oak',x,-.412,2.073,.469,.026,.863,bevel=.003,detail=1)
        box('fh_nickel',x+(-.168 if i%2 else .168),-.434,1.770,.012,.019,.136,bevel=.004,detail=2)
    box('fh_oak',0,-.203,2.563,3.844,.424,.038,detail=1)
    light(0,-.582,1.561,12,'#ffe6b7',3.52,sy=.104,when='always')

def tea_service():
    box('fh_wood',.954,-.406,.906,.827,.378,.029,bevel=.013,detail=1)
    box('fh_reed',.954,-.406,.921,.793,.336,.008,bevel=.003,detail=2)
    for j in range(14):
        box('fh_shadow',.965,-.538+j*.020,.926,.745,.004,.002,detail=2)
    with at(1.158,-.353,.927,.36):carafe()
    for j in range(3):
        x=.687+.127*j;y=-.483+.106*(j%2)
        cyl('fh_green',x,y,.933,.057,.009,18,r2=.062,detail=2)
        inst('fh_cup'+str(2 if j==0 else j%2),x,y,.938,-.59+.95*j,detail=2)
    # Refillable tea tins, a spare cup and the potting shelf.
    for i,name in enumerate(('绿茶','红茶')):
        x=-.303+i*.153
        cyl('fh_green' if i==0 else 'fh_wood',x,-.217,.996,.061,.206,20,detail=2)
        cyl('fh_plaque',x,-.217,1.102,.064,.016,20,detail=2)
        box('fh_cream',x,-.279,.997,.051,.005,.097,detail=2)
        text3d(name[0],x,-.283,1.018,.033,.033,'fh_ink',font='serif',depth=.001,detail=2)
        text3d(name[1],x,-.283,.980,.033,.033,'fh_ink',font='serif',depth=.001,detail=2)
    inst('rc_plant',1.696,-.293,.892,.23,scale=.364,detail=1)
    inst('fh_cup0',.272,-.231,.892,.59,detail=2)
    # Folded towel at the side of the basin, separate from the lever travel.
    for j in range(3):box('fh_cotton',-1.678,-.420,.904+.018*j,.274,.286,.020,.038,bevel=.008,detail=2)
    for j in (-1,1):box('fh_ivory',-1.678+.116*j,-.416,.951,.005,.278,.003,.038,detail=2)
    interact('book',.202,-.508,.908,proto='te-handbook',rz=.117)

def media_wall():
    # Two 170 mm timber risers. Rigid treads and a raised landing can be
    # walked from the lobby, while leaving the four-metre middle aisle free.
    for i,(a,b) in enumerate(((-1.584,-.989),(-.989,-.002))):
        top=.170*(i+1)
        box('fh_oak',0,(a+b)/2,(top-.022)*.5,4.018,b-a,top-.022,solid=True)
        box('fh_ash',0,(a+b)/2,top-.011,4.034,b-a,.022,solid=True,bevel=.004)
        box('fh_wood',0,a-.002,top-.030,4.027,.005,.012,detail=1)
        for j in range(2):
            box('fh_nickel',0,a+.026+j*.011,top+.0006,3.974,.005,.0012,detail=2)
        for j in range(1,4+i*2):
            box('fh_reed',0,a+(b-a)*j/(4+2*i),top+.0004,4.023,.002,.0008,detail=2)
        for j in range(3):
            box('fh_reed',-1.515+1.261*j+.327*i,(a+b)*.5,top+.0004,.002,b-a-.033,.0008,detail=2)
    box('fh_wood',0,-.051,1.934,4.02,.097,3.189,solid=True)
    for side in (-1,1):
        for j in range(15):
            x=side*(1.372+.043*j)
            box('fh_reed' if j%4 else 'fh_oak',x,-.128,1.968,.028,.059,3.106,bevel=.004,detail=1)
        box('fh_light',side*1.322,-.131,2.005,.009,.014,2.884,detail=1)
    for i in (-1,0,1):
        box('fh_felt',i*.865,-.113,2.003,.861,.035,2.920,detail=1)
    box('fh_oak',0,-.113,3.524,4.061,.221,.059,detail=1)
    box('fh_wood',0,-.274,.592,3.734,.330,.411,solid=True)
    for j in range(8):
        x=(j-3.5)*.462
        box('fh_oak',x,-.451,.590,.458,.024,.372,bevel=.003,detail=1)
        box('fh_shadow',x,-.466,.758,.106,.008,.009,detail=2)
    box('fh_ash',0,-.271,.812,3.773,.398,.036,bevel=.004,detail=1)
    # Brushed perimeter, glass-fronted panel and centre soundbar.
    w=1.911;h=w*9/16
    box('fh_edge',0,-.168,1.949,w+.063,.080,h+.067,solid=True,bevel=.008,detail=1)
    box('fh_dark',0,-.216,1.949,w+.037,.023,h+.043,bevel=.005,detail=1)
    box('fh_backlit',0,-.230,1.949,w,.007,h,detail=1)
    box('fh_dark',0,-.243,1.248,1.157,.116,.089,bevel=.012,detail=1)
    box('fh_edge',0,-.301,1.248,1.134,.012,.073,detail=2)
    for j in range(48):
        box('fh_dark',(j-23.5)*.022,-.308,1.248,.004,.004,.061,detail=3)
    box('rcGreen',.832,-.230,1.402,.024,.005,.006,detail=2)
    # The off-screen slate is an original illustration of the first civics lesson.
    text3d('教研分享',-.558,-.237,2.229,.398,.092,'fh_pixels',font='bold',depth=.0017,detail=1)
    text3d('阅览室怎样分座',-.335,-.237,1.951,.837,.119,'fh_pixels',font='bold',depth=.0017,detail=1)
    box('fh_reed',-.652,-.237,1.702,.204,.002,.012,detail=1)
    for i in range(4):
        for j in range(4):
            box('fh_light' if (i+j)%4==0 else 'fh_mint',.363+.120*i,-.237,1.775+.12*j,
                .093,.002,.086,detail=1)
    interact('screen',0,-.242,1.949,w=w,h=h,slide='prep')
    inst('rc_plant',1.468,-.286,.831,.67,scale=.317,detail=1)
    for k in range(3):
        box(('fh_mint','fh_cream','fh_wood')[k],-1.352+.024*k,-.298,.852+.040*k,.291,.198,.039,
            -.159+.111*k,bevel=.003,detail=2)

def build():
    part(A)
    palettes()
    for i,c in enumerate(('fh_cream','fh_green','fh_cream')):
        with proto('fh_cup'+str(i)):mug(c,i==2)
    with at(33.58,23.61,Z,R):
        casework()
        tea_service()
    with at(41.417,27.23,Z,-R):media_wall()
    # First sofa looks toward the display. The second looks toward the doors.
    interact('seat',34.182,26.714,Z+1.192,yaw=-R)
    interact('seat',35.675,28.379,Z+1.192,yaw=pi)
    view('tea','教师发展中心 · 水吧',(35.418,22.187,1.80),(33.728,22.914,1.292),
         fov=93,area='厚德楼 · 一层',
         note='可开关龙头、拿起书，也可到对面切换电视课件。水吧、木台阶与电视墙见建设公告，楼内位置与陈设为推测。')
