"""Three interpreted classroom/observation pairs.

Equipment counts come from Fengli tender pp.125–126, items 975–993.
Placement in three existing school gallery bays is conjectural. Views are
self-contained renders of the room; no camera on a device is accessed.
"""
from geom import *
ROOMS=(-90.007,-73.113,-55.951)
CY=153.465
Z=.18
def place(i):
    return at(ROOMS[i]+2.05,CY,Z,-pi/2)
def palette():
    for n,c,r,m,k in [
        ('felt','6C8887',.85,.0,'textile'),('wool','D5D0C1',.84,.0,'textile'),
        ('oak','C59871',.55,.01,'wood'),('edge','96694B',.4,.03,'wood'),
        ('type','F2EBDA',.59,.01,'plain'),('silver','858C8B',.41,.71,'metal'),
        ('front','282C30',.63,.25,'rubber'),('metal','3E4041',.32,.66,'metal'),
        ('rim','222227',.38,.25,'plain'),('ink','10151A',.39,.10,'plain'),
        ('optics','153B4C',.106,.76,'plain'),('desk','A58263',.42,.035,'wood'),
        ('tile','D7D2BF',.80,.0,'plaster'),('soft','E2E3D9',.49,.05,'plain')]:
        mat('bc_'+n,c,r,m,kind=k,scale=.32 if k=='textile' else .71)
    mat('bc_LED','BDECBB',.23,.055,emit=2.6)
    mat('bc_orange','EC875B',.32,.05,emit=.87)
    mat('bc_blank','14202B',.239,.195)
    mat('bc_signal','226F6A',.39,emit=.69)
    mat('bc_bezel','A7B1B3',.296,.68)
    mat('bc_glass','94B4B6',.099,.008,kind='glass',alpha=.176)
    for name in ('wide','teacher','preview'):
        mat('bc_'+name,'1D272D',.29,.27)

def camera():
    # Teaching camera housing. Lens axis faces local -Y.
    box('bc_soft',0,.026,-.112,.255,.262,.028,bevel=.009,detail=1)
    box('bc_metal',0,.139,-.049,.198,.021,.164,bevel=.005,detail=2)
    for x in (-.081,.081):
        for z in (-.11,.003):cyl('bc_rim',x,.127,z,.006,.006,10,rx=pi/2,detail=3)
    cyl('bc_rim',0,0,-.088,.108,.023,24,detail=1)
    cyl('bc_soft',0,0,-.068,.106,.025,24,r2=.093,detail=1)
    for x in (-.083,.083):
        box('bc_soft',x,0,-.011,.032,.112,.102,bevel=.012,detail=2)
        cyl('bc_soft',x,0,.041,.056,.032,24,ry=pi/2,detail=2)
        cyl('bc_metal',x*1.20,0,.041,.039,.006,24,ry=pi/2,detail=2)
    with at(0,0,.041):
        ball('bc_front',0,0,0,.068,sy=.077,sz=.076,n=23,detail=1)
        for j,(r,y,l,m) in enumerate(((.058,-.044,.079,'front'),(.052,-.090,.037,'metal'),
              (.05,-.113,.014,'ink'),(.043,-.119,.005,'silver'),(.042,-.121,.007,'rim'),
              (.035,-.122,.004,'optics'),(.029,-.124,.003,'ink'))):
            cyl('bc_'+m,0,y,.25*y,r,l,26,rx=pi/2+.245,detail=2)
        ball('bc_optics',0,-.126,-.031,.022,sy=.009,sz=.022,n=23,detail=2)
    cyl('bc_LED',.061,-.082,-.083,.0039,.003,9,rx=pi/2,detail=3)
def microphone():
    cyl('bc_metal',0,0,-.012,.067,.024,18,detail=1)
    cyl('bc_metal',0,0,-.474,.012,.924,12,detail=1)
    cyl('bc_ink',0,0,-.900,.018,.151,16,detail=2)
    cyl('bc_silver',0,0,-.968,.019,.006,20,detail=2)
    cyl('bc_front',0,0,-1.011,.029,.080,18,detail=1)
    ball('bc_front',0,0,-1.048,.029,n=16,detail=2)
    for i in range(6):cyl('bc_rim',0,0,-.984-i*.012,.0297,.0024,16,detail=3)
def tablet():
    box('bc_ink',0,0,.007,.282,.187,.014,bevel=.006,detail=2)
    box('bc_blank',0,0,.0148,.260,.163,.0035,detail=2)
    for row in range(2):
        for i in range(3):
            box('bc_signal' if i!=2 else 'bc_orange',-.084+i*.084,.033-.065*row,.0174,.075,.053,.002,detail=2)
    cyl('bc_front',-.132,0,.016,.003,.002,8,detail=3)
def keyboard():
    box('bc_front',0,0,.009,.428,.151,.018,bevel=.004,detail=2)
    for j in range(6):
        for i in range(18):
            if j==0 and 4<i<10:continue
            x=-.191+.0224*i
            w=.13 if j==0 and i==4 else .0191
            box('bc_rim',x+(w-.0191)*.5,-.058+.023*j,.0198,w,.0192,.0119,bevel=.002,detail=3)
            if j and i<13:box('bc_soft',x-.002,-.057+.023*j,.026,.004,.001,.0008,detail=3)
    box('bc_felt',.371,0,.001,.228,.199,.004,bevel=.002,detail=2)
    ball('bc_front',.366,.014,.014,.036,sy=.058,sz=.024,n=16,detail=2)
    ball('bc_bezel',.366,.036,.036,.004,sy=.011,sz=.006,n=9,detail=3)
def rack():
    box('bc_metal',0,0,.487,.603,.619,.938,bevel=.011,detail=1)
    box('bc_ink',0,-.311,.491,.558,.021,.903,detail=1)
    for z in (.343,.437,.529,.616,.729,.811):
        box('bc_front',0,-.331,z,.532,.021,.071,detail=2)
        for j in (-1,1):
            box('bc_metal',.229*j,-.355,z,.014,.041,.048,detail=3)
        for i in range(16):
            x=-.132+.021*i
            box('bc_ink',x,-.343,z,.014,.004,.016,detail=3)
            if i%4!=3:box('bc_LED' if (i+round(z*100))%3 else 'bc_orange',x,-.344,z+.016,.003,.003,.003,detail=3)
        cyl('bc_silver',-.19,-.343,z,.012,.012,9,rx=pi/2,detail=2)
    for x in (-.246,.246):
        for y in (-.249,.249):cyl('bc_front',x,y,.027,.034,.054,12,detail=2)
def wall_monitor(x,y,z,width,tag):
    h=width*9/16
    box('bc_front',x,y+.039,z,width+.037,.081,h+.039,bevel=.012,detail=1)
    box('bc_'+tag,x,y-.003,z,width,.012,h,detail=1)
    cyl('bc_LED',x+width*.43,y-.007,z-h/2-.010,.0026,.003,9,rx=pi/2,detail=2)
    box('bc_metal',x,y+.087,z,width*.37,.061,h*.673,detail=2)
    # Screen surface coordinates used by both renderers.
    return [list(pt(x,y-.011,z)),width]
def layout(idx):
    # Local +Y faces the teaching wall. The original entrance is to the left.
    y0=-4.91
    box('bc_tile',0,-2.08,3.841,8.185,13.94,.061,detail=1)
    for i in range(14):
        box('te-bead',0,4.666-i,3.806,8.165,.018,.011,detail=2)
    for k in lin(-4.,4.,9):box('te-bead',k,-2.05,3.806,.017,13.787,.011,detail=2)
    # Two fixed wall cameras and two ceiling microphones per classroom.
    for x in (-2.57,0.,2.57):
        for y in lin(-3.41,3.04,4):
            inst('te-daylamp',x,y,0,detail=1)
    for y in (-1.91,1.97):
        inst('bc_mic',.81,y,3.79,detail=1)
        light(0,y,3.18,182,'#fff8ea',5.72,sy=3.213,when='always')
    inst('bc_ptz',-.67,4.693,2.921,detail=1)
    inst('bc_ptz',.12,-4.682,2.736,pi,detail=1)
    frontEye=pt(-.67,4.531,2.93)
    backEye=pt(.12,-4.48,2.741)
    # Front surface ends at y=5.112. The side has a rhythm of absorbent strips.
    box('bc_wool',0,4.93,1.911,8.202,.149,3.81,detail=1)
    for u in (-3.63,3.63):
        for j in range(12):
            box('bc_oak',u+(j-5.5)*.071,4.826,1.936,.039,.068,3.72,detail=2)
    with at(0,4.825,0):
        inst('te-blackboard',0,0,0,detail=1)
        inst('te-boardlamp',-1.431,-.719,0,detail=1)
        inst('te-boardlamp',1.431,-.719,0,detail=1)
        for s in (-1,1):inst('te-speaker',s*2.36,0,2.752,detail=1)
        inst('te-clockface',0,0,2.536,detail=1)
        inst('te-classchart',-2.73,0,1.546,detail=1)
        inst('te-dreammap',2.765,0,1.629,detail=1)
        interact('screen',0,-.137,1.716,w=1.878,h=1.053,slide='lesson' if not idx else 'stars')
        text3d(('远近与透视','星空与地球','简谐运动')[idx],-1.497,-.115,1.993,.596,.076,'te-chalk',font='kai',detail=2)
        text3d(('f / d','23.44°','T = 2π √(l/g)')[idx],-1.497,-.117,1.765,.527,.067,'te-chalk',font='serif',detail=2)
        box('te-oak',-.038,-1.026,.043,1.166,.598,.086,bevel=.009,detail=1)
        inst('te-lectern',-.038,-1.026,.086,detail=1)
        box('collision',-.038,-1.026,.601,1.159,.598,1.202,solid=True)
        inst('te-teacher-handout',.158,-1.026,1.208,pi-.046,detail=2)
    # 36 seats. The last three rows leave a two-leaf entrance aisle.
    rand=random.Random(8984+idx)
    for row in range(6):
        y=2.444-row*.996
        for j,x in enumerate((-3.03,-2.348,-.696,0,.696,2.348,3.03)):
            if row>=3 and j<2:continue
            v=y+rand.uniform(-.02,.02)
            inst('te-student-desk',x,v,0,rand.uniform(-.014,.014),detail=1)
            inst('te-student-chair',x,v-.395,0,rand.uniform(-.08,.08),detail=1)
            box('collision',x,v-.197,.376,.641,.825,.752,solid=True)
            m=(j+row*3+idx)%5
            if m!=2:
                inst(('te-notebook','te-stack-3','te-handbook','te-notebook-grid','te-handbook')[m],x-.06,v,.761,.034,detail=2)
            if m in (1,3):
                inst('te-pencil',x+.195,v-.016,.766,-.099,detail=2)
            if row in (0,3,5) and j in (1,4):interact('seat',x,v-.395,1.221)
    for s in (-1,1):
        inst('te-ac',s*4.052,3.751,3.349,-s*pi/2,detail=1)
        box('bc_oak',s*4.074,.032,.082,.031,9.449,.16,detail=1)
    # Observation window and separate entrance, between the two rooms.
    x0,x1=-3.525,-2.337
    box('bc_oak',0,y0,3.104,8.188,.175,1.401,solid=True)
    box('bc_wool',-3.801,y0,1.208,.555,.175,2.416,solid=True)
    box('bc_wool',.877,y0,.539,6.429,.169,1.078,solid=True)
    box('bc_glass',.877,y0,1.752,6.399,.028,1.401,solid=True)
    for z in (1.069,2.417):box('bc_metal',.88,y0,z,6.428,.135,.063,detail=1)
    for x in (x0,x1,-1.692,-.288,1.271,2.662,4.01):
        box('bc_metal',x,y0,1.747,.047,.126,1.374,detail=1)
    for x in (x0,x1):box('bc_oak',x,y0,1.228,.083,.226,2.446,solid=True)
    door((x0+x1)*.5,y0,0,1.096,2.39,hinge='left',style='wood',swing=-1,opened=.958,label='推开观摩室门')
    text3d('观摩室',-2.932,y0+.096,2.609,.597,.186,'ink',pi,font='bold',depth=.006)
    text3d('录播教室',-4.329,-2.05,3.203,.954,.212,'te-id',-pi/2,font='bold',depth=.006)
    # A recording room with two separate 55 inch views and a 24 inch preview.
    for x in (-2.323,.032,2.415):
        inst('te-daylamp',x,-7.047,0,detail=1)
    light(.071,-7.227,3.159,132,'#fff4e1',6.346,sy=2.85,when='always')
    box('bc_desk',.521,-5.676,.748,4.913,.953,.052,bevel=.014,detail=1)
    box('collision',.521,-5.676,.386,4.91,.941,.772,solid=True)
    for x in (-1.879,-.704,1.751,2.921):box('bc_oak',x,-5.694,.366,.058,.823,.736,detail=1)
    box('bc_edge',.525,-5.24,.478,4.741,.042,.455,detail=1)
    box('bc_metal',.510,-5.158,1.372,3.766,.121,.072,detail=1)
    screens=[]
    for j,x in enumerate((-.227,1.247)):
        box('bc_metal',x,-5.178,1.372,.069,.083,1.19,detail=1)
        screens.append(wall_monitor(x,-5.326,1.768,1.218,('teacher','wide')[j]))
        text3d(('讲台','全班')[j],x,-5.433,1.328,.187,.058,'bc_type',font='bold',depth=.002)
        box('bc_front',x,-5.41,1.321,.341,.037,.088,detail=2)
    for x in (-1.225,2.325):
        inst('te-speaker',x,-5.158,1.831,detail=1)
        box('bc_metal',x,-5.141,1.44,.058,.079,1.331,detail=2)
    for x in (-1.154,2.173):
        inst('te-prep-chair',x,-6.566,0,-.074 if x>0 else .112,detail=1)
        box('collision',x,-6.566,.475,.599,.581,.95,solid=True)
        interact('seat',x,-6.566,1.249)
        inst('te-notebook-grid',x,-5.757,.777,.148 if x>0 else -.028,detail=2)
        inst('te-redpen',x+.201,-5.777,.784,.122,detail=2)
    box('bc_metal',.511,-5.685,.797,.369,.268,.032,bevel=.014,detail=2)
    box('bc_metal',.511,-5.609,.948,.065,.051,.283,detail=2)
    screens.append(wall_monitor(.511,-5.754,1.107,.531,'preview'))
    inst('bc_keyboard',.504,-6.008,.779,detail=2)
    inst('bc_tablet',.001,-5.937,.779,-.099,detail=2)
    inst('bc_rack',3.632,-5.643,0,detail=1)
    box('collision',3.632,-5.643,.475,.611,.654,.95,solid=True)
    for x in (-2.553,-1.794,-.98,-.114,.764,1.577,2.381):
        inst('te-prep-chair',x,-8.415,0,detail=1)
        box('collision',x,-8.415,.454,.614,.632,.908,solid=True)
    inst('te-planter',-3.582,-8.531,0,detail=1)
    inst('te-planter',3.587,-8.526,0,detail=1)
    for x in (-3.276,3.276):
        text3d('录播观摩',x,-9.061,2.489,.936,.189,'te-ink' if 'te-ink' in S['mats'] else 'ink',pi,font='bold',detail=1)
    # The two cameras are entirely virtual and face into this room.
    interact('studio',.511,-5.786,1.107,screens=screens,room=idx,
             cameras=[[backEye,pt(.0,4.46,1.538),36.6],[frontEye,pt(.0,-.806,1.019),76.82]])
def build():
    palette()
    for key,fn in [('ptz',camera),('mic',microphone),('tablet',tablet),('keyboard',keyboard),('rack',rack)]:
        with proto('bc_'+key):fn()
    for i in range(3):
        part('教学区 · 录播教室与观摩室 '+str(i+1))
        with place(i):layout(i)
def add_views():
    with place(1):
        view('recording','录播教室',(-1.971,-4.13,1.626),(.123,3.694,1.713),fov=71.8,area='教学区 · 一层',
             note='每间教室设教师和学生镜头各一台、两根麦克风吊杆。设备按采购清单配置，教室位置和座位排列按空间推测。')
        view('director','观摩室',(.54,-7.336,1.62),(.515,-5.358,1.488),fov=88.,area='教学区 · 一层',
             note='左屏看讲台，右屏看全班。在自由漫游里对准小屏按 E 切换预览。屏幕显示三维场景中两个教学镜头的画面。')
