"""Corridor signage and the admissions desk for the Luoyang No. 2 school.

The 2024 admissions notice locates the academic office on floor one in
Zhenmei. This bay and its furnishings are an interpretation. The desk,
chair and metal cupboard follow lot 3 pp. 33–34. The existing signed
classrooms supply both the corridor labels and the live reader's register.
"""
from geom import *
from teaching import FLOOR, NAMES, _paper_label


def palette():
    mat('ccOak','96674A',.45,kind='wood',scale=.795)
    mat('ccLeaf','A47957',.52,kind='wood',scale=.556)
    mat('ccSeat','27272B',.56,kind='rubber',scale=.164)
    mat('ccSlider','333336',.43,.52)
    mat('ccPaint','D8DBD8',.38,.21)
    mat('ccEdge','8F9596',.51,.43)
    mat('ccGlass','9DACB3',.18,.04,kind='glass',alpha=.195)
    mat('ccPine','20554D',.55)
    mat('ccRed','AF4C3E',.54)
    mat('ccInk','294443',.48)
    mat('ccWarm','DDAA57',.56)
    mat('ccBlue','446387',.49)
    mat('ccWhite','FCFCF6',.45,emit=.08)
    mat('ccShadow','B2BAB6',.62)
    mat('ccBuff','D4B589',.72)
    mat('ccOn','82CBBF',.32,emit=1.37)


def handle(x,y,z,width):
    path('ccSlider',[(x-width/2,y,z),(x-width/2,y-.023,z),
                      (x+width/2,y-.023,z),(x+width/2,y,z)],.006,7,detail=2)


def furniture():
    # Local -Y is the visitor's side. Chair faces the desk towards -Y.
    with proto('cc-admin'):
        box('ccOak',0,0,.7575,1.400,.600,.025,bevel=.005,detail=1)
        box('ccLeaf',0,0,.738,1.382,.583,.014,bevel=.003,detail=2)
        box('ccOak',0,-.163,.572,.722,.028,.314,detail=1)
        box('ccLeaf',0,.043,.681,.709,.438,.090,bevel=.003,detail=1)
        for s in (-1,1):
            x=.503*s
            box('ccOak',x,-.011,.389,.340,.540,.684,bevel=.005,detail=1)
            box('ccSlider',x,.26,.393,.333,.005,.661,detail=2)
            box('ccOak',x,0,.024,.323,.494,.048,bevel=.003,detail=1)
            for j in range(4 if s==1 else 1):
                z=.152+j*.161 if s==1 else .393
                box('ccLeaf',x,.271,z,.327,.020,.155 if s==1 else .640,bevel=.003,detail=2)
                if s==1:
                    with at(.503,.282,z+.022,pi):
                        handle(0,0,0,.113)
                else:
                    path('ccSlider',[(x+.101,.281,.615),(x+.101,.297,.615),
                                     (x+.101,.297,.486),(x+.101,.281,.486)],.006,7,detail=2)
                if j==0:cyl('steel',x-.137*s,.282,.684,.008,.005,9,rx=pi/2,detail=3)
        # Display, articulated base, key rows and scroll wheel.
        x=-.092
        box('ccSlider',x,-.079,.783,.260,.163,.026,bevel=.008,detail=2)
        box('ccEdge',x,-.104,.905,.066,.036,.230,bevel=.006,detail=2)
        box('ccSlider',x,-.094,1.122,.511,.043,.302,rx=-.064,bevel=.007,detail=1)
        box('te-slate',x,-.071,1.123,.489,.003,.277,rx=-.064,detail=2)
        box('ccSlider',x,-.120,1.087,.143,.019,.126,bevel=.004,detail=2)
        for side in (-1,1):
            for dz in (-.045,.045):
                cyl('te-gasket',x+.053*side,-.131,1.087+dz,.004,.003,8,rx=pi/2,detail=3)
            for k in range(12):
                box('black',x+side*(.098+.010*k),-.113,1.183,.004,.003,.034,rx=-.064,detail=2)
        box('ccEdge',x,-.132,1.064,.077,.005,.018,detail=2)
        box('black',x,-.142,1.065,.020,.019,.011,detail=2)
        cyl('ccOn',x-.231,-.060,.981,.0025,.004,7,rx=pi/2,detail=3)
        cyl('ccEdge',-.410,-.139,.771,.025,.002,14,detail=2)
        cyl('ccSlider',-.410,-.139,.773,.019,.002,12,detail=2)
        path('ccSlider',[(x,-.150,1.065),(-.095,-.179,1.059),(-.107,-.187,1.024),
                         (-.150,-.171,.902),(-.202,-.151,.824),(-.253,-.140,.790),
                         (-.309,-.137,.776),(-.378,-.137,.776),(-.400,-.138,.781),
                         (-.410,-.139,.780),(-.410,-.139,.770)],.004,7,detail=2)
        box('ccSlider',x,.152,.781,.419,.135,.022,bevel=.004,detail=2)
        for j in range(5):
            for u in (-.139,-.067,.012,.126):
                w=.064 if u<0 else .081 if u<.1 else .108
                box('te-gasket',x+u,.103+j*.024,.795,w,.017,.007,detail=3)
        box('ccShadow',.223,.141,.771,.162,.184,.002,bevel=.001,detail=2)
        ball('ccSlider',.226,.136,.782,.030,sy=.050,sz=.025,n=10,detail=2)
        cyl('ccEdge',.225,.112,.803,.007,.004,7,ry=pi/2,detail=3)

    with proto('cc-chair'):
        # Four fixed legs and a padded high back, procurement drawing p. 34.
        box('ccSeat',0,-.021,.440,.508,.448,.092,bevel=.042,detail=1)
        box('ccSeat',0,.183,.767,.496,.079,.622,rx=-.068,bevel=.034,detail=1)
        box('ccSlider',0,.109,1.003,.450,.082,.147,rx=-.068,bevel=.034,detail=2)
        for s in (-1,1):
            x=s*.274
            for back in (-1,1):
                rod('ccSlider',(x,back*.219,.009),(s*.243,back*.156,.413),.020,n=10,detail=1)
                cyl('black',x,back*.219,.009,.021,.018,8,detail=2)
            path('ccSlider',[(s*.245,-.172,.419),(x,-.160,.584),(x,-.127,.650),
                             (x,-.106,.657),(x,.152,.657),(s*.240,.171,.617)],.020,9,detail=1)
            box('ccSeat',x,.018,.669,.052,.294,.036,bevel=.015,detail=2)
            rod('ccEdge',(s*.226,.068,.936),(s*.227,.074,1.064),.0018,5,detail=3)

    with proto('cc-file'):
        # Powder-coated cabinet with a two-door glazed upper section, two
        # drawers and two lower doors, 850 × 400 × 1850 mm.
        box('ccEdge',0,.011,.495,.820,.365,.898,detail=1)
        for x in (-.412,.412):
            box('ccPaint',x,0,.925,.026,.400,1.85,detail=1)
        box('ccPaint',0,.189,.925,.800,.022,1.847,detail=1)
        box('ccPaint',0,-.147,.039,.811,.049,.078,detail=2)
        for z in (.939,1.382,1.832):
            box('ccPaint',0,0,z,.800,.396,.036,detail=1)
        for x in (-.199,.199):
            box('ccPaint',x,-.185,.416,.393,.026,.666,bevel=.006,detail=1)
            box('ccPaint',x,-.185,.835,.393,.026,.162,bevel=.005,detail=1)
            for u in (x-.173,x+.173):
                box('ccPaint',u,-.184,1.385,.047,.028,.848,detail=1)
            for z in (.997,1.773):
                box('ccPaint',x,-.185,z,.301,.026,.075,detail=2)
            box('ccGlass',x,-.172,1.386,.301,.008,.712,detail=2)
            handle(x,-.199,.837,.103)
            for z in (.548,1.264):
                u=x*.264
                path('ccSlider',[(u,-.198,z),(u,-.222,z),(u,-.222,z+.129),(u,-.198,z+.129)],
                     .006,7,detail=2)
                cyl('steel',u,-.200,z+.157,.010,.008,8,rx=pi/2,detail=3)
        for j,z in enumerate((.957,1.400)):
            x=-.293
            for k in range(10-j*3):
                color=('ccBlue','te-jade','ccBuff','ccBlue','ccInk')[(k//2+j)%5]
                height=.308 if k%4 else .322
                box(color,x,-.004,z+.5*height,.051,.249,height,bevel=.002,detail=2)
                box('te-paper',x,-.129,z+.210,.039,.002,.136,detail=2)
                box('ccEdge',x,-.130,z+.161,.025,.002,.006,detail=3)
                cyl('ccSlider',x,-.130,z+.059,.010,.003,10,rx=pi/2,detail=3)
                x+=.0545


def _display(x,y,z,title,sub,w=.261,material='ccPine'):
    box('ccEdge',x,y,z+.004,w+.006,.103,.008,bevel=.003,detail=2)
    for s in (1,-1):
        with at(x,y,z,pi if s==1 else 0):
            box(material,0,-.022,.075,w,.006,.139,rx=-.260,bevel=.002,detail=2)
            text3d(title,0,-.024,.088,w*.69,.033,'ccWhite',rx=-.260,depth=.0006,font='bold',detail=2)
            text3d(sub,0,-.036,.045,w*.74,.014,'te-paper',rx=-.260,depth=.0005,detail=3)


def small_items():
    # The 2024 visitor notice lists three hand-outs. Their covers are
    # original designs for this scene, including the small facade silhouette.
    with proto('cc-brochure'):
        for n in range(3):
            with at(-.0017*n,.0019*n,.005*n,-.014*n):
                box('te-paper',0,0,.0024,.151,.217,.004,bevel=.0007,detail=2)
                box('ccWhite',0,0,.0046,.152,.218,.0004,detail=2)
        with at(-.0034,.0038,.01482,-.028):
            box('ccRed',0,.081,.00016,.1518,.056,.0003,detail=2)
            _paper_label('洛阳二高',-.025,.083,.00047,.072,.016,'ccWhite','serif')
            _paper_label('2024',.047,.082,.00047,.033,.014,'ccWhite','bold')
            _paper_label('招生简章',0,.018,.00027,.106,.023,'ccInk','bold')
            box('ccWarm',0,-.008,.00016,.051,.0018,.00026,detail=3)
            for j in range(3):
                y=-.038-.015*j
                box('ccPine',0,y,.00019,.123,.010,.00026,detail=3)
                for x in lin(-.057,.057,13):
                    box('te-paper',x,y,.00039,.0016,.010,.00012,detail=3)
            for x in lin(-.059,.059,6):
                box('ccPine',x,-.081,.00019,.0037,.016,.00029,detail=3)
            box('ccPine',0,-.091,.00019,.129,.003,.00026,detail=3)
        for y in (-.057,.057):
            box('steel',-.0785,y,.0153,.0012,.010,.0006,detail=3)
    with proto('cc-handout'):
        box('ccPine',0,0,.0087,.148,.211,.0174,bevel=.004,detail=2)
        box('te-paper',.002,0,.0087,.143,.208,.014,bevel=.002,detail=2)
        box('ccPine',-.071,0,.009,.008,.207,.018,bevel=.003,detail=3)
        box('ccWarm',-.058,0,.0179,.0014,.201,.0005,detail=3)
        box('te-jade',.059,0,.009,.009,.211,.019,bevel=.002,detail=3)
        _paper_label('笔记本',-.010,.035,.0181,.050,.015,'ccWarm','serif')
        path('ccRed',[(-.004,-.082,.009),(.002,-.107,.010),(.006,-.118,.004)],.0018,6,detail=3)
        with at(.037,0,.023,-.08):
            cyl('ccSlider',0,0,0,.005,.129,12,rx=pi/2,detail=2)
            cyl('brass',0,-.068,0,.005,.009,12,r2=.001,rx=pi/2,detail=3)
            for y in (.008,.061):
                cyl('brass',0,y,0,.0053,.003,12,rx=pi/2,detail=3)
            path('brass',[(0,.061,.004),(0,.059,.007),(0,.023,.007),(0,.022,.005)],.0012,6,detail=3)
    with proto('cc-files'):
        box('ccSlider',0,0,.005,.158,.269,.010,detail=2)
        for x in (-.074,-.025,.024,.074):
            box('ccEdge',x,.005,.112,.006,.257,.218,detail=2)
        for j in range(3):
            x=-.049+.049*j
            c=('ccBuff','ccBlue','te-jade')[j]
            box(c,x,.002,.164,.041,.247,.308,bevel=.003,detail=2)
            box('te-paper',x,-.123,.211,.031,.003,.161,detail=2)
            text3d(('教务','课程','招生')[j],x,-.126,.232,.026,.011,'ccInk',depth=.001,detail=3)
            cyl('ccSlider',x,-.123,.062,.008,.005,9,rx=pi/2,detail=3)
    with proto('cc-notice'):
        # Historical open-day desk slip. Deliberately no names or contact data.
        box('ccBuff',0,0,.006,.221,.301,.012,bevel=.002,detail=2)
        box('ccWhite',0,0,.015,.207,.291,.006,detail=2)
        _paper_label('2024 年招生咨询',0,.106,.0183,.112,.014,'ccRed','bold')
        for j,txt in enumerate(('洛阳二高新校区','臻美楼一楼教务处','08:30 — 11:30','14:30 — 18:00')):
            _paper_label(txt,0,.048-j*.026,.0184,.085,.009,'ccInk','sans')
        for y in (-.071,-.086,-.103,.085):
            box('ccShadow',0,y,.0182,.169,.00065,.0002,detail=3)
        box('ccEdge',0,.139,.023,.078,.017,.010,bevel=.003,detail=3)
    with proto('cc-calendar'):
        # May 2024, Sunday first. Month and year match the public notice.
        box('ccRed',0,0,.003,.181,.081,.006,detail=2)
        for s in (-1,1):
            box('ccBuff',0,s*.018,.061,.178,.005,.117,rx=s*.296,detail=2)
        box('ccWhite',0,-.021,.062,.169,.003,.112,rx=-.296,detail=2)
        text3d('2024   五月',0,-.017,.090,.100,.017,'ccRed',rx=-.296,depth=.001,font='bold',detail=3)
        for j,line in enumerate(('         01 02 03 04','05 06 07 08 09 10 11','12 13 14 15 16 17 18',
                                  '19 20 21 22 23 24 25','26 27 28 29 30 31')):
            z=.067-.012*j
            text3d(line.strip(),(.032 if not j else -.010 if j==4 else 0),-.025-.00366*j,z,
                   (.078 if not j else .119 if j==4 else .14),.008,'ccInk',font='mono',rx=-.296,detail=3,depth=.0007)
        for x in lin(-.076,.076,10):
            path('ccSlider',[(x,-.005,.109),(x,-.008,.12),(x,0,.125),(x,.008,.12),(x,.005,.109)],.0014,5,detail=3)

def office():
    w,d=8.873,8.703
    # Reuse the original glass entrance, windows, switch and plant pair.
    part('臻美楼 · 一层教务处')
    with at(-23.524,147.3895,FLOOR,pi/2):
        for j in (-1,1):
            with at(0,-d/2,0,0 if j==1 else pi):
                box('ccEdge',0,-.116,3.185,1.099,.041,.327,bevel=.010,detail=1)
                box('te-id',0,-.139,3.185,1.079,.008,.306,bevel=.005,detail=1)
                text3d('教务处',0,-.146,3.182,.573,.172,'ccWhite',font='bold',depth=.002,detail=1)
                for x in (-.494,.494):
                    cyl('steel',x,-.146,3.18,.009,.005,8,rx=pi/2,detail=2)
            # Glazed side walls take a pair of cabinets at their midpoint.
            for off in (-.447,.447):
                x=j*(w*.5-.326)
                inst('cc-file',x,off+.118,0,-j*pi/2,detail=1)
                box('collision',x,off+.118,.925,.397,.850,1.85,solid=True)
            with at(j*(w/2-.102),-1.979,1.755,-j*pi/2):
                # Cable drops from the horizontal window mullion. The sign
                # sits just in front of the inside face of the glazing.
                for x in (-.376,.376):
                    rod('steel',(x,-.013,.353),(x,-.013,.646),.004,7,detail=2)
                    box('ccEdge',x,.029,.646,.029,.096,.025,bevel=.004,detail=2)
                    cyl('steel',x,-.045,.300,.010,.006,8,rx=pi/2,detail=2)
                box('ccEdge',0,-.014,0,.936,.028,.716,bevel=.005,detail=1)
                box('ccWhite',0,-.032,0,.915,.009,.697,detail=1)
                box('ccPine',0,-.039,.242,.896,.007,.196,detail=1)
                text3d('2024 年招生咨询',0,-.044,.242,.674,.076,'te-paper',font='bold',depth=.001,detail=2)
                text3d('臻美楼一楼教务处',0,-.040,.059,.467,.049,'ccInk',depth=.001,detail=2)
                for k,t in enumerate(('上午    08:30 — 11:30','下午    14:30 — 18:00')):
                    text3d(t,0,-.040,-.079-.113*k,.610,.053,'ccInk',depth=.001,detail=2)
                box('ccWarm',0,-.038,-.284,.746,.002,.007,detail=2)
        for i in (-1,1):
            for j in (-1,1):
                with at(i*w*.252,j*d*.179,0,0 if j==1 else pi):
                    inst('cc-admin',0,0,0,detail=1)
                    box('collision',0,0,.385,1.40,.600,.770,solid=True)
                    box('collision',-.092,-.094,1.026,.508,.054,.506,solid=True)
                    inst('cc-chair',0,.637,0,detail=1)
                    box('collision',0,.637,.540,.60,.490,1.080,solid=True)
                    interact('seat',0,.603,1.229,yaw=pi)
                    inst('cc-files',-.565,-.082,.770,.054*i,detail=2)
                    if j<0:
                        inst('cc-handout',.403,.016,.770,-.079*i,detail=2)
                        inst('cc-brochure',.583,-.021,.770,.046*i,detail=2)
                        _display(.17,-.222,.770,'招生咨询','2024 年   ·   教务处')
                        inst('cc-calendar',-.256,-.216,.770,.025*i,detail=2)
                    else:
                        inst('cc-notice',.483,.024,.770,-.086*i,detail=2)
                        inst('te-pencil',.615,.041,.770,.29*i,detail=2)
                        _display(.175,-.213,.770,'教务处','教学事务',material='te-id')
                        inst('te-tumbler',-.365,.155,.770,.11*i,detail=2)
        for x in lin(-w*.327,w*.327,3):
            for y in (-d*.210,d*.210):
                inst('te-daylamp',x,y,0,detail=1)
        light(0,0,2.901,129,'#fffaee',w*.683,sy=d*.71)
        light(.88,.038,2.802,59,'#fff2d9',2.6,sy=2.8,when='always')
        view('affairs','臻美楼 · 教务处',(.545,1.096,1.62),(1.856,-2.629,1.261),
             fov=89,area='臻美楼 · 一层',note='2024 年招生公告把新校区咨询点列在臻美楼一楼教务处。桌椅和文件柜参考采购图，具体门位和室内摆放按空间推测。')


# All four corridor themes are named in the China Education Daily feature.
# Individual paintings and captions are original, with no student data.
def art():
    colors=('ccRed','ccWarm','te-olive','te-jade','ccBlue')
    labels=(
        ('生涯彩虹图','在不同的角色里成长','我学习，也生活','学生 · 家人 · 朋友 · 志愿者'),
        ('梦想地图','我想成为建筑师','画一扇窗   量一间房','读一张图   做一座模型'),
        ('家族职业树','一份家庭访谈提纲','家人每天做些什么','他们如何学习新本领'),
        ('学业规划书','把一周分成小目标','读三篇文章，记下问题','周五和同学交流一次'),
    )
    for i,(title,small,line1,line2) in enumerate(labels):
        with proto('cc-poster-'+str(i)):
            c=('ccPine','ccBlue','ccRed','te-olive')[i]
            box('ccEdge',0,-.009,0,1.880,.018,.646,bevel=.005,detail=1)
            box('ccWhite',0,-.021,0,1.855,.007,.624,detail=1)
            box(c,-.876,-.026,0,.031,.003,.592,detail=2)
            text3d(title,-.456,-.029,.141,.630,.113,c,font='serif',depth=.001,detail=2)
            text3d(small,-.467,-.028,.023,.602,.054,'ccInk',font='bold',depth=.001,detail=2)
            box('ccWarm',-.668,-.026,-.044,.202,.002,.008,detail=2)
            for j,line in enumerate((line1,line2)):
                w=min(.636,.049*len(line))
                text3d(line,-.767+w*.5,-.028,-.114-.076*j,w,.041,'ccInk',depth=.001,detail=2)
            with at(.413,-.025,-.018):
                if i==0:
                    for j,col in enumerate(colors):
                        v=[]
                        for a in lin(0,pi,26):
                            for r in (.196+.048*j,.238+.048*j):v.append((r*cos(a),-.004,r*sin(a)-.193))
                        mesh(col,v,[(k,k+1,k+3,k+2) for k in range(0,len(v)-2,2)],detail=2)
                    for x in (-.297,.297):
                        box('ccShadow',x,-.008,-.200,.311,.005,.019,detail=2)
                    text3d('我',0,-.005,-.115,.080,.082,'ccPine',font='kai',detail=2,depth=.001)
                elif i==1:
                    route=((-.362,-.105),(-.178,.113),(.047,-.061),(.300,.133))
                    for a,b in zip(route,route[1:]):
                        beam('ccWarm',(a[0],-.005,a[1]),(b[0],-.005,b[1]),.005,.014,detail=2)
                    for j,(x,z) in enumerate(route):
                        cyl(colors[j],x,-.010,z,.049,.005,16,rx=pi/2,detail=2)
                        text3d(str(j+1),x,-.015,z,.028,.050,'ccWhite',font='bold',depth=.001,detail=2)
                        text3d(('观察','测量','读图','搭建')[j],x,-.010,z+(.087 if j%2 else -.087),
                               .099,.042,c,font='bold',depth=.001,detail=2)
                elif i==2:
                    for a,b in (((0,-.206),(0,.059)),((0,-.088),(-.255,.004)),((0,-.088),(.255,.004))):
                        beam('ccOak',(a[0],-.004,a[1]),(b[0],-.004,b[1]),.006,.025,detail=2)
                    for j,(x,z) in enumerate(((-.270,.039),(0,.155),(.270,.039))):
                        for a,b in ((.058,-.005),(-.065,.011),(0,.053)):
                            cyl(('te-jade','te-olive','ccPine')[j],x+a,-.009,z+b,.080,.006,14,rx=pi/2,detail=2)
                        text3d(('工作','学习','兴趣')[j],x,-.014,z+.013,.106,.041,'ccWhite',font='bold',detail=2,depth=.001)
                    box('ccWarm',0,-.005,-.215,.388,.005,.015,detail=2)
                else:
                    for j,t in enumerate(('周一','周二','周三','周四','周五')):
                        x=-.332+j*.166
                        box(c,x,-.004,.158,.148,.004,.087,detail=2)
                        text3d(t,x,-.009,.159,.094,.043,'ccWhite',font='bold',depth=.001,detail=2)
                        for k in range(3):
                            box(colors[(3+j)%5] if k==j%3 else '#E3E5D9',x,-.005,.044-.097*k,.148,.004,.084,detail=2)
            for x in (-.912,.912):
                for z in (-.292,.292):cyl('steel',x,-.026,z,.008,.006,7,rx=pi/2,detail=3)

# The signs and reader share the same example lessons. Every row in WEEK
# denotes one school day, starting with the two subjects printed in the hall.
WEEK=(
    '语文 数学 物理 英语 历史 体育 地理 班会',
    '英语 生物 数学 语文 化学 音乐 物理 自习',
    '数学 语文 英语 物理 地理 体育 美术 阅读',
    '物理 英语 化学 数学 语文 政治 生物 自习',
    '语文 化学 英语 数学 历史 体育 劳动 社团',
)
STUDY=(
    '晨读 自习 自习 阅读 自习 讨论 阅读 整理',
    '阅读 讨论 自习 整理 阅读 自习 自习 整理',
    '晨读 阅读 讨论 自习 自习 阅读 讨论 整理',
    '自习 整理 阅读 自习 讨论 自习 阅读 整理',
    '阅读 自习 自习 讨论 整理 阅读 交流 整理',
)


def green_chart(chart):
    # Keep the original frame and mounting depth. Five day columns share
    # their eight individual lessons with the sign outside this exact room.
    box('te-frame',0,-.016,0,.813,.032,.607,detail=1)
    box('te-jade',0,-.034,0,.793,.009,.587,detail=1)
    lines='#abbdac'
    for row in range(10):
        z=.159-.046*row
        box(lines,0,-.040,z,.729,.0015,.003 if row in (1,5) else .0016,detail=2)
    for x in (-.364,-.289,-.1584,-.0278,.1028,.2334,.364):
        box(lines,x,-.040,-.048,.0019,.0015,.414,detail=2)
    text3d('示例',.299,-.042,.219,.081,.033,'te-paper',depth=.001,detail=3)
    for k in range(8):
        text3d(str(k+1),-.326,-.042,.090-.046*k,.014,.025,'te-paper',
               font='mono',depth=.001,detail=3)
    for j,day in enumerate('一二三四五'):
        x=-.2237+.1306*j
        text3d('周'+day,x,-.042,.136,.063,.027,'te-paper',font='bold',depth=.001,detail=3)
        for k,t in enumerate(chart[j]):
            text3d(t,x,-.042,.090-.046*k,.059,.025,'te-paper',depth=.001,detail=3)


def register():
    # The navigation baker skips text meshes. Use the door labels to match
    # existing rooms even during its collision-only pass.
    groups=[]
    charts=[]
    for i in range(4):
        slots=WEEK if i<3 else STUDY
        chart=[slots[(j+i)%5].split() for j in range(5)]
        charts.append(chart)
        with proto('cc-chart-'+str(i)):
            green_chart(chart)
        with proto('cc-week-'+str(i)):
            text3d('课表示例',-.149,-.069,-.074,.130,.026,'ccWhite',depth=.001,detail=2)
            for j,day in enumerate('一二三四五'):
                z=.068-.039*j
                text3d('周'+day,.045,-.067,z,.036,.013,'ccWhite',font='bold',depth=.001,detail=3)
                text3d('   '.join(chart[j][:2]),.161,-.067,z,.132,.021,'te-id',font='bold',depth=.001,detail=2)
    for row,title in enumerate(NAMES):
        for level in range(2,6):
            area=f'{title}楼 · {level}层'
            plaques=[p for p in S['parts'][area] if p[0]=='i' and p[1]=='te-plaque']
            boards=[p for p in S['parts'][area] if p[0]=='i' and p[1]=='te-classchart']
            labels=list(dict.fromkeys(a['label'].split()[0] for a in S['actions']
                        if a['area']==area and a['kind']=='door' and a.get('label','').endswith(' 教室门')))
            if not plaques:continue
            assert len(plaques)==len(labels)==len(boards),(area,len(plaques),labels)
            cards=[]
            part(area)
            for i,(obj,code) in enumerate(zip(plaques,labels)):
                x,y,z=obj[2:5]
                # Digital faces look towards -Y across the inside corridor.
                assert abs(obj[8])<.001
                chart=3 if level==2 else (row+level+i)%3
                boards[i][1]='cc-chart-'+str(chart)
                inst('cc-week-'+str(chart),x,y,z,detail=2)
                cards.append(dict(x=round(x,5),y=round(y-.070,5),z=round(z,5),code=code,chart=chart))
                # Artwork fits below the clerestory between the two doors.
                if i==len(labels)-1 or (level!=2 and i==(row+level)%3):
                    theme=(row*2+level+1+(2 if i!=len(labels)-1 else 0))%4
                    inst('cc-poster-'+str(theme),x-1.337,y,z-.194,detail=1)
            groups.append(dict(name=title+'楼',floor='一二三四五'[level-1]+'层',cards=cards))
    S['classcards']=dict(groups=groups,charts=charts)
    card=next(c for g in groups for c in g['cards'] if c['code']=='1-302')
    x,y,z=card['x'],card['y'],card['z']
    view('classcard','求真楼 · 电子班牌',(x-.361,y-1.203,z),(x,y,z-.012),
         area='求真楼 · 三层',fov=81,
         note='房号取自考场图，电子班牌见丰李学校采购清单。屏幕和课表为示例，走廊墙报按报道中的主题绘制。')


def add_views():
    palette()
    furniture()
    small_items()
    office()
    art()
    register()
