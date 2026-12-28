"""School gymnasium: cantilevered studio, stepped arcade, main court, stands and assembly stage."""
from geom import *
import math
G=.18
R=random.Random(243)
def palette_gym():
    for k,c,r,m,kind,sc in [
      ('clad','CBCDD0',.46,.22,'panel',.88),('beam','B2AEA4',.79,.02,'concrete',2.7),
      ('joint','838582',.61,.12,'metal',1.2),('metal','555E64',.39,.55,'steel',.7),
      ('pine','D9AE70',.61,.02,'wood',1.6),('parquet','B3825C',.49,.01,'wood',1.2),
      ('screen','2D1519',.28,.07,'plain',1),('curtain','751627',.83,0,'textile',.55),
      ('sheer','8797A5',.87,.01,'textile',.81),('hall','5A8AB3',.53,.02,'rubber',1.6),
      ('lines','F2DB8E',.56,.01,'rubber',1),('sideline','D77F4F',.48,.01,'rubber',1.45),
      ('edge','4886A5',.56,.04,'rubber',1.6),('chairs','235399',.38,.09,'plain',1),
      ('warm','DC5D2F',.44,.04,'plain',1),('basket','11376E',.46,.01,'textile',1),
      ('soffit','7D8586',.47,.12,'metal',1),('door','464D56',.46,.48,'metal',1),
      ('sound','1B1B1C',.64,.11,'rubber',.6),('pad','874938',.43,.05,'wood',.75)
    ]:mat('gm_'+k,c,r,m,kind=kind,scale=sc)
    mat('gm_glass','8C989E',.125,.11,kind='glass',alpha=.29)
    mat('gm_frost','9AC4D7',.17,.21,kind='glass',alpha=.54)
    mat('gm_cuff','6C7B89',.87,kind='textile',scale=.53)
    mat('gm_grille','242426',.63,.19,kind='metal',scale=.26)
    mat('gm_net','F0EFE9',.77,kind='textile',scale=.22)
    mat('gm_white','EDF0E6',.43,.04,emit=.07)
    mat('gm_video','9A2D2E',.37,.04,emit=.45)
    mat('loveRed','A81D30',.36,.19,kind='metal',scale=1)
def panel_windows(L,h,z,n=6,bar=1.33,glass='gm_glass',mn='gm_metal'):
    # facing -Y, floor-relative. A bay of alternating fixed and operable panels.
    box(glass,0,0,z+h/2,L-.045,.018,h-.042,solid=True)
    for dz in [0,bar,h]:
        box(mn,0,0,z+dz,L,.11,.074 if dz!=bar else .068)
    for x in lin(-L/2,L/2,n+1):box(mn,x,0,z+h*.5,.062,.116,h,bevel=.004)
    box('plinth',0,-.023,z-.041,L+.035,.246,.061)
    for i in range(0,n,2):
        x=-L*.5+(i+.5)*L/n
        for j in [-1,1]:box('alu',x+j*(L/n*.5-.054),-.046,z+.5*bar,.023,.062,bar-.074,detail=1)
        box('alu',x,-.039,z+bar-.059,L/n-.087,.06,.038,detail=1)
        box('ink',x+.15,-.075,z+.069,.135,.045,.022,detail=2)
def door_set(W,z=G,h=2.98):
    n=round(W/2.1)*2
    # The inner edges of the column plinths leave at least 5.20 m clear.
    # Keep all three pairs. Pivot stiles are inset from fixed mullions.
    W-=.48
    for side in (-1,1):
        box('gm_door',side*(W/2+.12),0,z+(h+.758)*.5,.24,.092,h+.758)
    for i in range(n):
        a=(i-(n-1)/2)*W/n+(.038 if not i%2 else -.038)
        door(a,0,z,W/n-.080,h,style='glass',hinge='left' if i%2==0 else 'right',swing=1,opened=.965 if i in (n//2-1,n//2) and n%4==2 else 0)
    for x in lin(-W/2,W/2,n//2+1):
        box('gm_door',x,0,z+h/2,.054,.103,h)
        box('gm_door',x,-.046,z+h/2,.176,.012,h)
        box('rubber',x,-.0355,z+h/2,.176,.009,h,detail=2)
    box('gm_door',0,0,z+h+.034,W,.123,.072)
    box('tint',0,0,z+h+.403,W,.019,.676,solid=True)
    for x in lin(-W/2,W/2,n+1):box('gm_door',x,0,z+h+.403,.054,.118,.71)
    box('gm_door',0,0,z+h+.75,W,.118,.066)
def love():
    part('体育馆北侧 · 纪念字')
    # Measured in the Baidu school photo album. The carrier meets the plinth,
    # and the fine red strokes project 12 mm beyond the white front.
    with at(24.0,183.1,0,-.32):
        box('chalk',0,0,.248,10.18,.97,.457,bevel=.047,solid=True)
        box('plinth',0,0,.049,10.24,1.05,.098)
        for year,x,w in (('1955',-1.42,.988),('2023',.39,1.065)):
            text3d(year,x,-.474,.252,w,.294,'loveRed',font='serif',detail=0,depth=.036)
        for x,w in ((-.53,.316),(1.285,.339)):
            box('loveRed',x,-.488,.244,w,.008,.017,bevel=.002)
        text3d('洛阳二高',0,0,1.630,9.18,2.320,'loveRed',
               font='love-mark',depth=.440,detail=0)
        box('collision',0,0,1.604,9.07,.467,2.262,solid=True)
    view('love','洛阳二高',(28.4,174.6,1.42),(24,183.1,1.35),fov=69,area='体育馆前',
         note='红色爱心、手书“洛阳二高”和两组年份按校园相册描摹。白边、末笔边缘、朝向与尺寸按照片估计。')

def _arcade_frames():
    # Equipment stored along the outer blank wall in both public photographs.
    # The yellow upright, dark angled frame and step rack have different profiles.
    # Ground level here is the outdoor paving. The upper hall is at 5.70 m.
    part('体育馆 · 挑檐下的器材架')
    def tube(m,a,b,r=.021,d=0):
        rod(m,a,b,r,10,detail=d)
    def feet(x,y):
        cyl('rubber',x,y,.026,.035,.052,12,detail=1)
        cyl('gm_joint',x,y,.061,.027,.020,10,detail=2)
    with at(33.58,202.475,.006,.053):
        for side in (-1,1):
            x=.369*side
            for y in (-.314,.314):
                feet(x,y)
                h=1.866 if y>0 else .681
                tube('gold',(x,y,.043),(x,y,h))
                cyl('rubber',x,y,h+.009,.023,.025,10,detail=1)
            for z in (.142,.657):tube('gold',(x,-.314,z),(x,.314,z))
            tube('gold',(x,-.30,.16),(x,.28,.633),.013,1)
        for y,z in ((.314,.142),(.314,1.833),(-.314,.657),(-.314,.142)):
            tube('gold',(-.369,y,z),(.369,y,z))
        for x in lin(-.244,.244,4):
            tube('gm_metal',(x,-.314,.138),(x,.314,.138),.010,1)
        box('collision',0,0,.935,.774,.67,1.87,solid=True)
    with at(35.803,202.465,.006,-.039):
        for x in (-.702,0,.702):
            for y,h in ((-.371,1.214),(.371,1.839)):
                feet(x,y)
                tube('gm_grille',(x,y,.042),(x,y,h),.027)
                cyl('gm_metal',x,y,h,.029,.025,10,detail=2)
            for z in (.113,1.178):
                tube('gm_grille',(x,-.371,z),(x,.371,z+(.621 if z>1 else 0)),.026)
        for y,z in ((-.371,.122),(-.371,1.19),(.371,1.819),(.371,.122)):
            tube('gm_grille',(-.702,y,z),(.702,y,z),.026)
        for x in (-.702,.702):
            for z in (.593,.813):
                tube('gm_joint',(x,-.369,z),(x,-.261,z),.012,1)
                tube('gm_joint',(x,-.260,z),(x,-.260,z+.047),.012,1)
        box('collision',0,0,.92,1.451,.781,1.84,solid=True)
    with at(37.979,202.367,.006,.029):
        for x in (-.556,.556):
            for side in (-1,1):
                y=side*.48
                feet(x,y)
                tube('gm_grille',(x,y,.042),(x,side*.201,1.856),.024)
                tube('gm_metal',(x,side*.215,1.793),(x,side*.183,2.034),.019,1)
            tube('gm_grille',(x,-.183,2.034),(x,.183,2.034))
            tube('gm_joint',(x,-.392,.597),(x,.392,.597),.016,1)
        for z in (.221,.498,.775,1.052,1.329,1.606,1.839):
            y=-.48+.279*(z-.042)/1.814
            beam('gm_grille',(-.556,y,z),(.556,y,z),.105,.033,bevel=.005)
            box('gm_joint',0,y,z+.017,1.050,.066,.004,detail=2)
        for z,y in ((.221,.452),(1.839,.205),(2.034,.183)):
            tube('gm_grille',(-.556,y,z),(.556,y,z),.024)
        box('collision',0,0,1.017,1.154,1.024,2.034,solid=True)

def north():
    part('体育馆 · 悬挑窗厅')
    # Ring of concrete edge beams at the high projecting end.
    box('concrete',47,197.15,5.46,44,12.3,.40,solid=True)
    box('gm_sideline',47,197.17,5.68,43.45,11.72,.04,solid=True)
    for x in lin(26,68,8):
        box('gm_beam',x,197.21,5.038,.381,12.21,.636)
        box('cast',x,197.21,4.722,.395,12.15,.022,detail=1)
        for y in lin(191.5,201.8,6):box('gm_joint',x,y,4.709,.373,.014,.012,detail=1)
    for x in [25.2,68.8]:
        box('gm_clad',x,197.51,10.02,.34,12.90,9.41,solid=True)
        box('chalk',x,197.50,15.04,.398,12.92,.66)
    box('chalk',47,191.22,5.57,44,.46,.76,solid=True)
    box('chalk',47,191.18,14.68,44,.42,1.36,solid=True)
    for x in [25.42,68.58]:box('chalk',x,191.10,10.005,.83,.32,8.70,solid=True)
    # High row of hinged clerestory windows over a continuous ribbon of sports glazing.
    for i in range(8):
        with at(28.45+i*5.30,191.40,0):
            panel_windows(5.30,8.11,5.95,n=4,bar=2.05)
            box('gm_metal',0,0,10.817,5.3,.153,.098)
            box('gm_metal',0,0,12.91,5.3,.14,.078)
            box('gm_metal',0,0,9.151,5.3,.12,.068)
            if i not in (1,5):
                for j in range(4):
                    with at(-1.99+j*1.325,-.167,8.548):
                        box('gm_frost',0,0,0,1.23,.018,1.01,rx=-.25)
                        for x in [-.625,.625]:
                            box('gm_metal',x,.0,.0,.048,.065,1.06,rx=-.25)
                        for s in [-1,1]:box('gm_metal',0,s*.126,s*.50,1.295,.072,.06)
    box('concrete',47,203.35,2.41,43.51,.4,4.83,solid=True)
    for i in range(8):
        x=28.31+i*5.31
        box('chalk',x,203.09,2.447,5.26,.115,4.83,solid=True)
    # Overhung training room with a low balustrade on the internal floor edge.
    rail((27.43,202.80,5.7),(68.55,202.80,5.7),1.193)
    for i in range(4):
        x=31.65+10.18*i
        for yy in [-1,1]:
            box('line',x,197+yy*3.06,5.706,8.94,.045,.012)
            box('line',x+yy*4.47,197,5.706,.045,6.13,.012)
        box('line',x,197,5.706,.046,6.13,.012)
        # Table tennis tables in the upper gallery. Their placement is interpretative.
        box('green',x,197,6.419,2.74,1.525,.081,bevel=.0015,solid=True)
        for xx in [-1.28,1.28]:
            for yy in [-.625,.625]:
                box('gm_metal',x+xx,197+yy,6.06,.061,.061,.72,detail=1)
        # Surface at 6.4595 m. ITTF §§2.1–2.2: 20 mm edges, 3 mm centre,
        # 152.5 mm net, post outer edges 152.5 mm beyond each sideline.
        box('line',x,197,6.4601,2.70,.003,.0012)
        for s in [-1,1]:
            box('line',x,197+s*.7525,6.4601,2.74,.020,.0012)
            box('line',x+s*1.36,197,6.4601,.020,1.485,.0012)
            cyl('gm_basket',x,197+s*.906,6.515,.009,.194,16,detail=1)
            box('gm_basket',x,197+s*.840,6.436,.042,.153,.024,detail=1)
            box('dark',x,197+s*.772,6.396,.035,.018,.094,detail=2)
            box('dark',x,197+s*.748,6.353,.035,.064,.009,detail=2)
            cyl('steel',x,197+s*.732,6.350,.005,.057,10,detail=3)
            cyl('dark',x,197+s*.732,6.320,.012,.009,12,detail=3)
        for yy in lin(-.897,.897,151):box('gm_basket',x,197+yy,6.531,.00118,.00152,.141,detail=2)
        for zz in lin(6.464,6.595,12):box('gm_basket',x,197,zz,.00145,1.80,.00145,detail=2)
        box('white',x,197,6.6035,.003,1.81,.012,detail=1)
        rod('white',(x,196.094,6.6096),(x,197.906,6.6096),.0024,detail=1)
    # Access by two flights from the open entrance lobby, clear of the court
    box('concrete',28.86,203.79,5.536,6.65,2.52,.313,solid=True)
    stairs((31.05,212.52,G),(31.05,205.02,2.94),2.30,18,rails='both')
    box('stair',29.72,204.10,2.813,5.24,1.98,.254,solid=True)
    stairs((28.39,205.02,2.94),(28.39,212.52,5.70),2.30,18,rails='both')
    box('concrete',27.87,213.5,5.555,4.49,2.02,.289,solid=True)
    box('concrete',26.32,207.,5.555,1.57,11.15,.289,solid=True)
    rail((27.05,205.05,5.70),(27.05,212.48,5.70),1.16)
    rail((30.10,212.55,5.70),(30.10,214.45,5.70),1.16)
    rail((25.70,214.44,5.70),(30.10,214.44,5.70),1.16)
    view('pingpong','乒乓球台',(29.27,197.02,7.32),(31.95,197,6.67),fov=72,area='体育馆二层',note='高窗厅和球台位置按空间补建。靠近球桌按 E 开始对打。')
    view('gym_high','悬挑窗厅',(27.46,201.37,7.32),(43.1,195.32,7.44),fov=74,area='体育馆',note='整面悬挑高窗来自体育馆竣工照片。上层活动区与球桌位置按空间补建。')
def shell():
    part('体育馆 · 金属幕墙和清水柱')
    box('concrete',47,226.59,.059,43.97,48.16,.162,solid=True)
    box('gm_sideline',47,226.59,.157,43.92,48.10,.046,solid=True)
    # Campus-facing long wall, portal and side windows.
    for i in range(8):
        y=206+i*6
        with at(25.32,y,0,-pi/2):
            if i in [1,2]: # facing toward campus
                door_set(5.60,h=3.23)
            else:panel_windows(5.89,4.04,G+0.08,n=5,bar=2.83)
            if i in (1,2,3):
                box('chalk',0,0,6.535,6,.41,4.64,solid=True)
                with at(0,.08,0):panel_windows(5.93,4.76,8.84,n=5,bar=2.85)
                box('chalk',0,0,14.44,6,.43,1.58,solid=True)
            else:
                box('gm_clad',0,0,9.31,6,.42,10.07,solid=True)
                # The auditorium's upper metal skin is vertically ribbed.
                for x in lin(-2.94,2.94,64):
                    box('gm_clad',x,-.223,9.31,.027,.029,10.033,detail=1,bevel=.004)
                box('gm_joint',0,-.237,4.324,5.948,.059,.028,detail=1)
                box('chalk',0,0,14.901,6,.42,1.12,solid=True)
            box('chalk',0,.261,5.811,5.81,.085,3.08)
            box('steel',0,-.19,4.294,5.94,.18,.161)
            box('gm_joint',-2.992,-.221,9.35,.014,.01,9.82,detail=1)
    for x in [25.695,68.04]:
        for y in lin(203.05,250.74,9):
            box('gm_beam',x,y,7.40,.724,.61,14.84,solid=True,bevel=.014)
            box('cast',x,y,.348,.772,.662,.64,bevel=.012)
            for z in [4.40,9.67,13.91]:
                box('gm_beam',x,y,z,.78,.705,.574)
    for y in [191.15,202.91,250.31]:
        box('concrete',47,y,14.52,43.68,.43,.88)
    for i in range(8):
        y=206+i*6
        with at(68.80,y,0,pi/2):
            box('gm_clad',0,0,2.384,6,.32,4.74,solid=True)
            box('gm_pine',0,.206,2.449,5.92,.10,4.62)
            panel_windows(5.901,2.97,4.718,n=5,bar=1.42)
            box('gm_clad',0,0,11.2,6.,.365,7.22,solid=True)
            box('white',0,.245,11.1,5.94,.134,6.89)
            box('chalk',0,0,14.975,6,.41,.81)
            for x in lin(-2.82,2.82,12):
                box('gm_parquet',x,.267,2.8,.009,.01,3.4,detail=2)
    for x in lin(27.8,66.2,8):
        box('gm_clad',x,250.79,7.64,5.486,.403,15.27,solid=True)
        box('ivory',x,250.51,9.61,5.353,.152,10.38)
    # Main thin roof and erected primary trusses, light well strip
    box('roof',47,221.,15.23,44.0,60.,.36,solid=True)
    for x in (25.18,68.82):
        box('chalk',x,221,15.61,.35,60.12,.504)
        box('gateTrim',x,221,15.903,.388,60.16,.099)
    for y in (191.18,250.82):
        box('chalk',47,y,15.61,43.82,.35,.504)
        box('gateTrim',47,y,15.903,43.86,.397,.099)
    for x in lin(25.83,68.26,19):
        box('gm_soffit',x,221,14.916,.153,59.63,.255)
        box('alu',x,221,15.447,.046,59.28,.054,detail=1)
    for y in lin(193,249,11):
        for z in [13.59,14.81]:
            box('white',47,y,z,43.51,.299,.118)
        for i in range(18):
            x=25.38+i*2.4
            beam('panel',(x,y,13.68),(x+1.20,y,14.753),.076,.096)
            beam('panel',(x+1.20,y,14.753),(x+2.40,y,13.68),.076,.096)
            for dz in [13.62,14.786]:
                box('alu',x,y-.17,dz,.227,.044,.208,detail=1)
    for x in [32.,61.7]:
        rod('gm_metal',(x,194.03,12.86),(x,248.82,12.86),.331,n=20)
        for y in lin(195,247,14):
            cyl('alu',x,y,12.86,.365,.103,24,rx=pi*.5,detail=1)
            box('frame',x,y,12.562,.453,1.22,.157,detail=1)
            for d in range(6):box('gm_soffit',x,y-.42+d*.168,12.48,.396,.024,.027,detail=2)
    for x in lin(30,64,6):
        for y in lin(195.,247.,10):
            rod('steel',(x,y,13.81),(x,y,12.43),.018,detail=1)
            cyl('gm_metal',x,y,12.46,.247,.23,n=16,r2=.131,detail=1)
            cyl('lamp',x,y,12.33,.219,.045,n=16)
    for x in [34.,47.,60.]:
        for y in (199.,214.,228.,242.):
            light(x,y,12.06,366,'#fff5e8',8,sy=10,when='always')
    part('体育馆 · 门廊')
    # Articulated separate cantilever at the entrance
    box('concrete',21.42,207.55,7.823,5.93,29.1,.36,solid=True)
    box('chalk',18.581,207.55,7.58,.235,29.1,.904,bevel=.021)
    box('chalk',21.42,193.11,7.58,5.93,.22,.904,bevel=.021)
    box('gm_beam',19.28,207.55,7.48,.552,29.1,.636)
    box('gm_beam',23.71,207.55,7.48,.425,29.1,.636)
    rail((18.57,193.08,8.023),(18.57,222.14,8.023),1.15)
    rail((18.57,193.08,8.023),(24.31,193.08,8.023),1.15)
    rail((24.30,193.12,8.023),(24.30,204.47,8.023),1.15)
    for y in [195.22,208.20,219.45]:
        cyl('concrete',19.35,y,3.604,.389,7.204,32,solid=True)
        cyl('cast',19.35,y,.185,.443,.355,32,detail=1)
        for z in (1.224,2.444,3.664,4.884,6.104):
            cyl('gm_joint',19.35,y,z,.390,.007,32,detail=2)
            cyl('cast',19.35,y,z+.012,.391,.015,32,detail=2)
        box('concrete',22.13,y,7.47,6.13,.413,.54)
    for y in lin(194.47,221,10):
        box('gm_joint',18.462,y,7.583,.012,.013,.894,detail=1)
        for dz in (-.271,.271):cyl('cast',18.453,y+.093,7.581+dz,.017,.012,9,ry=pi*.5,detail=2)
        box('rawbeam',21.51,y,7.617,5.79,.149,.295)
        box('light',21.51,y,7.425,1.65,.166,.057)
    box('chalk',23.323,219.0,5.37,3.47,6.16,5.28,solid=True)
    box('chalk',21.71,219.,3.554,.14,6.16,3.1)
    with at(21.52,219.0,5.98,-pi/2):
        text3d('体育馆',0,0,0,3.96,1.19,'gold',font='bold',detail=0,depth=.082)
    box('chalk',23.86,204.8,3.52,2.74,.299,6.73,solid=True)
    # The sign is carried centrally. Leave an outer aisle behind the pier.
    box('chalk',23.30,215.94,3.52,1.62,.299,6.73,solid=True)
    box('stair',22.15,210.36,.092,5.72,10.85,.176,solid=True)
    box('stair',21.35,210.36,.033,7.26,10.885,.062,solid=True)
    for i in range(3):
        box('plinth',19.36-i*.3,210.37,.178-i*.058,.044,10.55,.014,detail=1)
    for y in [204.52,216.21]:
        box('chalk',20.365,y,.381,4.138,.485,.761,solid=True)
        box('plinth',20.365,y,.783,4.224,.503,.053)
    view('gym','体育馆',(1.5,176.25,1.55),(29.3,202.50,7.55),fov=79,area='体育馆外',note='北端横向玻璃窗悬挑出墙面，外侧门廊落在清水圆柱上。')
    view('gym_door','体育馆入口',(14.15,200.52,1.61),(24.8,215.49,4.18),fov=76,area='体育馆',note='照片中能辨认外挑平台、金色馆名与深窗洞。门后可进球场。')
def court():
    part('体育馆 · 场地')
    with at(46.1,226.60,G):
        box('gm_hall',0,0,.011,25.51,35.51,.022)
        for x,y,sx,sy in [(0,-16.91,25.48,1.53),(0,16.91,25.48,1.53),(-11.74,0,1.99,32.29),(11.74,0,1.99,32.29)]:
            box('gm_edge',x,y,.024,sx,sy,.004)
        for k in range(20):box('gm_edge',-11.83+1.242*k,0,.0225,.007,32.22,.001,detail=2)
        def curve(x,y,r,a,b,mat='line',w=.049,z=.024):
            n=math.ceil(abs(b-a)*r*6.9)+12
            verts=[(x+(r+q)*cos(t),y+(r+q)*sin(t),z) for t in lin(a,b,n+1) for q in [-w/2,w/2]]
            mesh(mat,verts,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(n)])
        def strp(x,y,w,h,m='line',z=.023):box(m,x,y,z,w,h,.0045)
        strp(0,0,15,.05);curve(0,0,1.80,0,math.tau)
        for s in (-1,1):
            strp(7.5*s,0,.051,28.04);strp(0,14*s,15,.05)
            strp(0,s*8.21,4.94,.05);curve(0,s*8.21,1.8,0,math.tau)
            for t in (-1,1):
                strp(t*2.45,s*11.1,.05,5.8)
                strp(t*6.6,s*12.47,.051,3.1)
                for j in range(5):strp(t*2.52,s*(8.86+.839*j),.14,.04)
            a=math.acos(6.6/6.75);base=(pi if s>0 else 0)
            curve(0,s*12.425,6.75,base+a,base+pi-a)
            curve(0,s*12.425,1.25,base,base+pi)
        for x in [-4.52,4.52]:
            for u in [-3.05,3.05,-2.59,2.59]:strp(x+u,0,.039,13.40,'gm_lines',.0251)
            for v in [-6.7,6.7,-5.94,5.94,1.98,-1.98]:strp(x,v,6.1,.037,'gm_lines',.0251)
            for y in [-4.31,4.31]:strp(x,y,.041,4.72,'gm_lines',.0251)
        for s in [-1,1]:
            with at(0,s*12.424,.026,0 if s==1 else pi):
                hoop()
                interact('hoop',0,0,3.05)
        interact('basketball',.24,7.67,.149,rz=.03)
        interact('basketball',-7.92,-6.33,.147,rz=.16)
        view('hoops','室内球场',(0,5.92,1.65),(0,12.6,2.52),area='体育馆',fov=75,note='地板颜色、伸缩看台和幕布参考毕业典礼实景。篮球可拾取、瞄准和投篮。')
        view('arena','看向主席台',(-9.31,-11.24,1.65),(1.99,14.51,4.53),fov=75,area='体育馆',note='篮球与羽毛球标线分别按常用规则绘制。舞台和球场的相对距离为估计。')
def hoop():
    box('gm_basket',0,3.652,.448,1.172,2.42,.86,bevel=.09,solid=True)
    for x in [-.463,.463]:
        for y in [2.78,4.571]:cyl('black',x,y,.109,.116,.060,16,ry=pi/2,detail=1)
        beam('gm_metal',(x,3.966,.86),(x*.73,2.05,3.21),.124,.16)
        beam('gm_metal',(x,3.154,.81),(x*.73,2.05,3.21),.12,.108)
        beam('gm_metal',(x*.73,2.05,3.21),(x*.8,.458,3.307),.132,.14)
        beam('frame',(x*.74,1.51,3.28),(x*.8,.47,3.93),.041,.056)
    box('gm_basket',0,2.344,1.57,1.04,.39,2.74,solid=True,bevel=.063)
    hoop_head()
def hoop_head():
    box('gm_frost',0,.392,3.477,1.82,.038,1.07,solid=True)
    for i in [-1,1]:
        box('white',0,.364,3.477+.526*i,1.827,.023,.043)
        box('white',.887*i,.364,3.477,.041,.023,1.068)
        box('white',0,.361,3.272+.222*i,.592,.024,.042)
        box('white',.274*i,.361,3.272,.039,.024,.46)
    box('gm_basket',0,.381,2.937,1.845,.117,.102,bevel=.018)
    box('gm_warm',0,.288,3.039,.15,.17,.052)
    path('gm_warm',[(.227*cos(t),.227*sin(t),3.05) for t in lin(0,math.tau,34)],.012)
    for j in range(12):
        for s in [-1,1]:
            path('gm_net',[((.222-.091*u)*cos(pi*j/6+s*u*.51),(.222-.091*u)*sin(pi*j/6+s*u*.51),3.035-.399*u) for u in lin(0,1,5)],.003,5,detail=2)
def curtains(m,x,y,z,width,h,wave,rz=0):
    with at(x,y,z,rz):
        n=max(32,int(width/wave)*8)
        verts=[]
        for i in range(n+1):
            u=i/n;d=sin(u*math.tau*width/wave)
            for v in [0.,.18,.83,1.]:
                verts.append(((u-.5)*width,(.5+v*.5)*.057*d+.043*sin(9.8*u),-v*h+.024*sin(u*12)*v))
        mesh(m,verts,[(4*k+j,4*k+j+1,4*k+j+5,4*k+j+4) for k in range(n) for j in range(3)],smooth=True)
def side_hoop():
    """A supplementary basket visible in the 2025 ceremony side view.
    The off-frame upper support follows the existing lintel, leaving the floor open.
    """
    with at(29.735,230,G,pi/2):
        for s in (-1,1):
            x=s*.412
            box('gm_joint',x,4.03,4.536,.171,.073,.393,detail=1)
            beam('steel',(x,4.033,4.444),(x,3.385,3.161),.087,.101,detail=1)
            beam('white',(x,4.016,4.538),(x,.481,3.181),.073,.102,detail=1)
            beam('white',(x,3.432,3.17),(x,.422,3.274),.114,.096,detail=1)
            beam('steel',(x,1.327,3.246),(x,.434,3.947),.045,.046,detail=1)
            box('gm_warm',s*.906,.402,3.455,.036,.073,1.017,bevel=.005,detail=1)
            cyl('gm_metal',x,.428,3.227,.042,.025,10,rx=pi/2,detail=2)
        for y,z in [(1.307,3.245),(3.368,3.166)]:
            box('gm_joint',0,y,z,.821,.063,.048,detail=1)
        box('collision',0,1.914,3.22,.871,2.782,.078,solid=True)
        hoop_head()
        interact('hoop',0,0,3.05)

def sidewall():
    # Inside faces toward +X. Column centres follow the shell, not a rounded pitch.
    with proto('gm_wall_pa'):
        # Yoked speaker, grille tilted down over the audience.
        theta=.183
        box('gm_metal',0,.403,.048,.32,.128,.277,detail=1)
        box('gm_metal',0,.278,.041,.493,.194,.051,detail=1)
        box('gm_sound',0,0,0,.43,.406,.754,rx=theta,bevel=.017)
        def mount(y,z):return y*cos(theta)-z*sin(theta),y*sin(theta)+z*cos(theta)
        y,z=mount(-.202,0)
        box('gm_grille',0,y,z,.395,.024,.702,rx=theta,bevel=.008,detail=1)
        for dz,r in [(-.114,.143),(.188,.064)]:
            y,z=mount(-.216,dz)
            cyl('gm_sound',0,y,z,r,.008,18,rx=pi/2+theta,detail=1)
        y,z=mount(-.221,-.307)
        box('gm_metal',0,y,z,.061,.004,.022,rx=theta,detail=2)
        for s in (-1,1):
            box('dark',s*.237,.148,.041,.027,.354,.105,detail=1)
            cyl('gm_metal',s*.224,0,.041,.043,.064,10,ry=pi/2,detail=2)
        path('gm_sound',[(.081,.141,-.222),(.098,.231,-.287),(.117,.324,-.272),(.133,.449,.039)],.007,5,detail=2)
    for i in range(8):
        y=206+i*6
        box('gm_beam',25.578,y,4.568,.307,5.891,.569)
        # Small light on each lintel. The school image has a narrow black housing.
        box('gm_joint',25.779,y,4.672,.145,.683,.113,bevel=.011,detail=1)
        box('ivory',25.841,y,4.625,.067,.58,.042,detail=1)
        if i not in (1,2):
            half=2.653
            width={0:1.616,3:2.604,4:2.628,5:2.631,6:2.621,7:1.989}[i]
            for side in (-1,1):
                u=y+side*(half-width*.5)
                curtains('gm_sheer',26.181,u,4.479,width,4.217,.209,pi/2)
                for v in lin(u-width*.48,u+width*.48,max(6,round(width/.209))):
                    box('alu',26.169,v,4.506,.048,.032,.078,detail=2)
                box('gm_cuff',26.189,u+side*width*.498,2.386,.083,.02,4.138,detail=1)
            rod('steel',(26.179,y-2.69,4.544),(26.179,y+2.69,4.544),.031,detail=1)
            for dy in (-2.591,0,2.591):
                box('gm_metal',25.941,y+dy,4.554,.528,.039,.042,detail=1)
        if i<7:
            u=203.05+(250.74-203.05)*(i+1)/8
            inst('gm_wall_pa',26.492,u,4.145,pi/2,detail=1)
            box('chalk',26.079,u,2.029,.055,.166,.116,bevel=.012,detail=1)
            box('gm_metal',26.112,u,2.038,.012,.06,.029,detail=2)
            box('green',26.081,u,.535,.044,.302,.124,detail=2)
            box('white',26.106,u,.535,.014,.123,.021,detail=2)
    # Switch next to the existing interaction point.
    box('gm_joint',26.022,215.183,1.657,.092,.126,.154,detail=1)
    for dz in (-.026,.026):box('ivory',26.079,215.183,1.657+dz,.022,.088,.047,detail=2)
    side_hoop()

def audio_array(x):
    # Two ceiling ties and linked cabinets, as on the stage uprights.
    for s in (-1,1):
        u=x+s*.343
        rod('gm_sound',(u,243.4,13.529),(u,244.709,9.489),.017,8,detail=1)
        rod('gm_sound',(u,243.4,13.529),(u,245.252,9.489),.017,8,detail=1)
        box('gm_metal',u,245.02,9.415,.06,.722,.086,detail=1)
    box('gm_sound',x,245.02,9.472,.82,.071,.059,detail=1)
    for j in range(4):
        z=9.07-j*.674
        tilt=.08*j
        box('gm_sound',x,245.02,z,.87,.656,.636,bevel=.036,rx=tilt)
        box('gm_grille',x,245.02-.333*cos(tilt),z-.333*sin(tilt),.813,.025,.536,rx=tilt,bevel=.012,detail=1)
        box('gm_metal',x,244.679+.199*sin(tilt),z-.341*sin(tilt)-.199*cos(tilt),.083,.014,.027,rx=tilt,detail=2)
        if j<3:
            for s in (-1,1):box('gm_metal',x+s*.421,245.019,z-.338,.049,.261,.19,detail=1)

def ball_racks():
    for y in (215.02,217.24):
        for s in (-1,1):
            for d in (-1,1):
                x=29.34+s*.641;v=y+d*.237
                cyl('gm_metal',x,v,.758,.021,1.011,10,detail=1)
                cyl('black',x,v,.234,.054,.028,12,ry=pi/2,detail=1)
                cyl('alu',x,v,.234,.023,.031,8,ry=pi/2,detail=2)
                box('dark',x,v,.277,.024,.031,.104,detail=2)
            rod('gm_metal',(x,y-.24,1.252),(x,y+.24,1.252),.023,detail=1)
        for z in (.50,.83,1.15):
            box('gm_metal',29.34,y,z,1.353,.54,.07,solid=True)
            for d in (-1,1):rod('steel',(28.705,y+d*.237,z+.112),(29.977,y+d*.237,z+.112),.013,detail=1)
            for i in range(4):inst('basketball',28.881+i*.303,y,z+.155,rz=R.uniform(0,6.26),detail=2)
        # A continuous enclosure prevents dropped balls rolling through the rack.
        box('collision',29.34,y,.822,1.321,.494,1.112,solid=True)


def audience():
    part('体育馆 · 伸缩看台与舞台')
    sidewall()
    with proto('gm_seat'):
        box('gm_chairs',0,0,.365,.46,.397,.077,bevel=.027)
        box('gm_chairs',.194,0,.56,.065,.398,.39,ry=.10,bevel=.024)
        # Raised shoulder and grip aperture of the blue folding shell.
        box('gm_basket',.169,0,.685,.026,.169,.056,ry=.10,bevel=.013,detail=2)
        box('gm_sound',.154,0,.685,.014,.139,.032,ry=.10,bevel=.011,detail=2)
        box('gm_chairs',.198,0,.748,.074,.389,.022,bevel=.009,detail=2)
        for y in [-.156,.156]:box('frame',.053,y,.177,.089,.051,.343,detail=1)
        box('gm_warm',-.145,0,.283,.137,.397,.112,bevel=.014)
        box('gm_metal',.146,0,.283,.097,.385,.071,detail=2)
    for start,end in [(207.1,216.37),(217.87,227.14),(228.64,237.91),(239.41,245.36)]:
        for j in range(7):
            x=60.71+j*.786;z=G+.309*j+.23
            box('gm_joint',x,(start+end)/2,(z+G)*.5,.786,end-start,z-G,solid=True)
            box('gm_soffit',x,(start+end)/2,z,.77,end-start,.043)
            box('gm_warm',x-.395,(start+end)/2,z-.065,.027,end-start-.026,.139,detail=1)
            box('gm_metal',x-.395,(start+end)/2,z-.162,.018,end-start-.022,.054,detail=1)
            box('alu',x-.365,(start+end)/2,z+.022,.058,end-start-.021,.009,detail=2)
            for i,y in enumerate(lin(start+.296,end-.29,int((end-start)/.501))):
                inst('gm_seat',x,y,z+.025,detail=1)
                if j in [1,3,6] and i==1:interact('seat',x,y,z+1.233,yaw=pi/2)
            if j==6:rail((x+.29,start,z),(x+.29,end,z),h=1.08,mat='dark',step=.141)
        if end<240:stairs((60.312,end+.751,G),(65.65,end+.751,z),1.41,14,rails='none',wall=True)
    # Retain the folded proscenium, lectern and mounted video wall in assembly configuration.
    import stage_wings
    stage_wings.platform()
    box('gm_pad',46.36,244.77,.601,25.382,.146,.816)
    box('gm_screen',46.36,249.746,6.05,24.89,.488,10.18,solid=True)
    curtains('gm_curtain',46.36,249.49,12.84,26.41,11.777,.241)
    for s in [-1,1]:
        curtains('gm_curtain',46.36+10.31*s,247.48,12.803,4.25,11.733,.296)
        stairs((46.36+10.28*s,242.25,G),(46.36+10.28*s,244.732,1.02),2.13,6,rails='none',wall=True)
        audio_array(46.36+9.819*s)
    box('gm_sound',46.36,248.38,5.69,16.32,.232,7.62,solid=True)
    graduation()
    interact('screen',46.36,248.119,5.69,w=16.05,h=7.34,slide='stars')
    _stage_fittings()
    stage_wings.wings()
    ball_racks()
    interact('switch',26.107,215.183,1.663,radius=40)
def _stage_fittings():
    """Graduation lectern and wing equipment based on the May 2025 ceremony."""
    for name,c,rough,k in [
        ('Rose','772C20',.326,'wood'),('Top','8D3C2A',.34,'wood'),
        ('Edge','4A1C16',.295,'wood'),('Veneer','9B4230',.353,'wood'),
        ('Trim','D6AB73',.365,'wood'),('Ink','182F64',.47,'plain'),
        ('Emblem','9BCEE5',.375,'plain'),('Blue','224888',.34,'plain'),
        ('Foam','262324',.93,'textile'),('Braid','14171A',.716,'rubber'),
        ('Flat','272629',.85,'textile'),('Console','21242A',.47,'metal')]:
        mat('gmP'+name,c,rough,.03,kind=k,scale=.47 if k=='wood' else .23)
    mat('gmPEnamel','FFFDF7',.46)
    mat('gmPCue','A41309',.33,.02,emit=.31)
    mat('gmPTally','F23A19',.27,.03,emit=1.2)
    mat('gmPStamp','FFDC88',.32,.01,emit=2.12)
    mat('gmPChrome','A7ADB2',.257,.79,kind='steel',scale=.1)
    with at(39.22,245.70,1.02):_stage_lectern()
    with at(38.976,247.644,1.02):_wing_console()


def _stage_lectern():
    # Profiles listed from the foot up. Their front edge is gently bowed.
    def section(w,d,back,z,sag=.011,arch=0.,n=18):
        return [(w*u,-d+sag*u*u,z+arch*(1-u*u)) for u in lin(-1,1,n+1)]+[
            (w,back,z),(-w,back,z)]
    def band(material,a,b,detail=1):
        n=len(a)
        sides=[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
        faces=sides+[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]
        mesh(material,a+b,faces,detail=detail)
    # Shoe, open-backed body with a shelf, and two mitred shoulders.
    box('gmPEdge',0,.003,.019,.872,.543,.038,bevel=.014,detail=1)
    band('gmPRose',section(.468,.295,.285,.037),section(.468,.295,.285,.111),0)
    band('gmPTop',section(.468,.295,.285,.111),section(.428,.26,.257,.151))
    box('gmPTrim',0,.003,.154,.848,.508,.009,bevel=.002,detail=1)
    box('gmPRose',0,-.209,.491,.745,.039,.685,bevel=.006)
    for s in (-1,1):
        with at(s*.353,.012,.492):
            box('gmPRose',0,0,0,.039,.466,.681,bevel=.006,detail=1)
            box('gmPTop',0,.228,0,.039,.016,.675,bevel=.004,detail=2)
            for z in (-.24,-.04,.08,.25):
                cyl('gmPEdge',-s*.0198,.148,z,.00381,.00198,10,ry=pi/2,detail=3)
        box('gmPEdge',s*.344,-.230,.501,.019,.014,.696,bevel=.0036,detail=1)
    for h in (.169,.553):
        box('gmPTop',0,.023,h,.682,.422,.031,bevel=.004,detail=1)
        box('gmPRose',0,.236,h,.676,.007,.029,bevel=.0019,detail=2)
    # Lower collar and the light exposed bevels are prominent in both side views.
    profile=[(.372,.228,.226,.810),(.435,.258,.250,.850),(.435,.258,.250,.969),
             (.441,.264,.255,.978),(.529,.310,.304,1.026),(.553,.321,.318,1.040)]
    for i,c in enumerate(('Trim','Rose','Edge','Trim','Top')):
        band('gmP'+c,section(*profile[i]),section(*profile[i+1]),0 if i==1 else 1)
    # Sloping reading surface and a shallow curved sign on its front.
    slope=-.159
    def surface(y):
        return 1.100+math.tan(slope)*y
    box('gmPTop',0,.031,surface(.031)-.010,.99,.574,.020,rx=slope,bevel=.004,detail=1)
    for s in (-1,1):
        u=s*.520
        verts=[(x,y,z) for x in (u-.033,u+.033)
               for y,z in [(-.285,1.036),(.318,1.036),(.318,1.074),(-.285,1.175)]]
        mesh('gmPRose',verts,[(3,2,1,0),(4,5,6,7)]+[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)],detail=1)
        beam('gmPVeneer',(u,-.284,1.175),(u,.315,1.074),.064,.004,detail=2,bevel=.001)
    def front(u):return -.323+.017*(u/.553)**2
    def crest(u):return 1.175+.063*(1-(u/.553)**2)
    xs=lin(-.553,.553,35)
    verts=[]
    for u in xs:
        y=front(u)
        verts.extend([(u,y,1.038),(u,-.244,1.038),(u,-.244,crest(u)),(u,y,crest(u))])
    fs=[(3,2,1,0),(len(verts)-4,len(verts)-3,len(verts)-2,len(verts)-1)]
    for a in range(0,len(verts)-4,4):
        for i in range(4):
            j=a+(i+1)%4
            fs.append((a+i,j,j+4,a+i+4))
    mesh('gmPRose',verts,fs,detail=0)
    path('gmPVeneer',[(x,front(x),crest(x)-.0026) for x in xs],.0028,6,detail=2)
    for i,c in enumerate('洛阳市第二高级中学'):
        u=(i-4)*.103
        y=front(u)
        z=1.122+.011*(1-(u/.55)**2)
        with at(u,y,z,math.atan(.034*u/.553**2)):
            # Very thin ivory keyline under the dark-blue calligraphy.
            for dx,dz in [(0,.0037),(.0037,0),(0,-.0037),(-.0037,0),(.0027,.0027),(-.0027,.0027),(.0027,-.0027),(-.0027,-.0027)]:
                text3d(c,dx,-.0018,dz,.092,.097,'gmPEnamel',font='brush',depth=.00055,detail=1)
            text3d(c,0,-.004,0,.092,.097,'gmPInk',font='brush',depth=.0011,detail=1)
    _stage_roundel()
    # Side and centre contacts in a single walkable obstruction, independent of LOD.
    box('collision',0,.002,.415,.746,.470,.83,solid=True)
    box('collision',0,.001,1.022,1.102,.639,.368,solid=True)
    # A narrow paper stop, a few sheets, and two individual conference microphones.
    box('gmPEdge',0,.288,surface(.288)+.012,.836,.016,.033,rx=slope,bevel=.003,detail=1)
    for j in range(3):
        box('gm_white',.006*j,.047,surface(.047)+.001+.00062*j,.353,.246,.0006,
            rz=.0084*(j-2),rx=slope,detail=2)
    for j in range(10):
        y=-.050+j*.020
        w=.16 if j==0 else (.28 if j%3 else .21)
        box('gm_metal',.013 if not j else -.133+w*.5,y,surface(y)+.0036,
            w,.0046 if j==0 else .0016,.00065,rx=slope,detail=3)
    for side in (-1,1):
        x=.147*side
        y=-.165
        z=surface(y)
        cyl('gmPChrome',x,y,z+.009,.039,.024,20,rx=slope,bevel=.003,detail=2)
        cyl('gm_sound',x,y,z+.025,.032,.017,20,rx=slope,bevel=.003,detail=2)
        ball('gmPTally',x,y+.019,z+.034,.0036,n=12,detail=2)
        lo=(x,y,z+.034)
        knee=(x-.011*side,y+.027,1.341)
        tip=(x-.045*side,y+.133,1.473)
        rod('gmPChrome',lo,knee,.0068,12,detail=1)
        rod('gmPChrome',knee,tip,.0068,12,detail=1)
        for u in lin(.12,.649,13):
            rod('gm_metal',lerp(knee,tip,u),lerp(knee,tip,u+.023),.00754,9,detail=3)
        ball('gmPChrome',*knee,.0073,n=10,detail=2)
        end=add(tip,(-.014*side,.062,.072))
        rod('gm_sound',tip,end,.014,16,r2=.018,detail=1)
        rod('gmPTally',lerp(tip,end,.117),lerp(tip,end,.196),.0157,16,detail=2)
        rod('gmPFoam',lerp(tip,end,.245),end,.0201,18,detail=1)
        ball('gmPFoam',*end,.02,n=14,detail=1)


def _stage_roundel():
    """Original vector sun, sail and lower arc from the visible round badge."""
    with at(0,-.231,.506):
        for y,r,m in [(-.003,.191,'gmPChrome'),(-.009,.186,'gmPInk'),(-.011,.182,'gm_white'),
                      (-.013,.142,'gmPInk'),(-.015,.139,'gmPEmblem')]:
            cyl(m,0,y,0,r,.0046,64,rx=pi/2,detail=1)
        cyl('red',-.041,-.019,.071,.019,.0054,24,rx=pi/2,detail=1)
        def strip(pairs):
            verts=[(u,-.0208,w) for pair in pairs for u,w in pair]
            faces=[(j,j+1,j+3,j+2) for j in range(0,len(verts)-2,2)]
            mesh('gmPBlue',verts,faces,detail=1)
        strip([((-.034+.028*t+.067*sin(pi*t),-.068+.181*t),
                (-.031+.028*t+.093*sin(pi*t),-.068+.181*t)) for t in lin(0,1,25)])
        strip([((.095*t,-.094+.015*t*t),(.095*t,-.075+.001*t*t)) for t in lin(-1,1,19)][::-1])
        # Small curved rim inscription. Keep the Latin characters as strokes,
        # so the painted baseline bends with the seal instead of a flat label.
        letters={'L':'000646','U':'000616364640','O':'100105163645413010','Y':'002340/2326',
                 'A':'062046/1333','N':'06004640','G':'401001051636454324','2':'01103041420646',
                 'H':'0006/4046/0343','I':'0040/2026/0646','S':'40100102133344453606',
                 'C':'401001051646','.':'2526'}
        verts=[];faces=[]
        st='LUOYANG NO.2 HIGH SCHOOL'
        for i,ch in enumerate(st):
            theta=(i-(len(st)-1)/2)*.122
            def local_point(t):
                u,h=(int(t[0])-2)*.00306,.161+(3-int(t[1]))*.00306
                return (u*cos(theta)+h*sin(theta),-u*sin(theta)+h*cos(theta))
            for run in letters.get(ch,'').split('/'):
                for k in range(0,len(run)-2,2):
                    x,z=local_point(run[k:k+2])
                    v,w=local_point(run[k+2:k+4])
                    dx,dz=w-z,x-v
                    a=.00144/hypot(dx,dz)
                    b=len(verts)
                    verts.extend([(u+sgn*dx*a,-.01403,vz+sgn*dz*a) for u,vz,sgn in
                                  ((x,z,1),(v,w,1),(v,w,-1),(x,z,-1))])
                    faces.append((b,b+1,b+2,b+3))
        mesh('gmPInk',verts,faces,detail=2)
        for i,ch in enumerate('洛阳市第二高级中学'):
            t=(i-4)*.257
            text3d(ch,.163*sin(t),-.014,-.163*cos(t),.022,.022,'gmPInk',
                   font='kai',detail=2,depth=.0008)
        for side in (-1,1):
            cyl('red',side*.158,-.0146,-.033,.0049,.0026,12,rx=pi/2,detail=2)


def _wing_console():
    """Small cue monitor and dark worktop just visible between curtain and LED wall."""
    box('gmPConsole',0,0,.738,1.323,.508,.057,bevel=.009,detail=1)
    box('gm_sound',0,0,.765,1.31,.496,.009,bevel=.004,detail=2)
    box('collision',0,.001,.385,1.319,.504,.769,solid=True)
    for s in (-1,1):
        x=s*.596
        for y in (-.181,.181):
            box('gm_metal',x,y,.365,.035,.035,.706,bevel=.0035,detail=1)
            box('gm_sound',x,y,.016,.049,.049,.032,bevel=.005,detail=2)
        box('gmPConsole',x,.0,.28,.036,.37,.036,detail=2)
    for z in (.217,.673):
        box('gmPConsole',0,.18,z,1.183,.045,.043,detail=1)
    with at(.198,-.003,.770,.074):
        box('gmPConsole',0,0,.015,.211,.133,.027,bevel=.006,detail=2)
        box('gm_joint',0,.015,.066,.042,.032,.092,bevel=.004,detail=2)
        box('gm_sound',0,.0,.143,.364,.036,.211,bevel=.007,detail=1)
        box('gmPCue',0,-.0193,.144,.338,.004,.185,detail=1)
        text3d('感恩相伴   梦想随行',0,-.0221,.168,.292,.032,'gmPStamp',font='bold',depth=.0011,detail=2)
        text3d('2025届毕业典礼',0,-.0221,.112,.223,.024,'gmPStamp',font='bold',depth=.0011,detail=2)
        ball('gmPTally',.16,-.018,.045,.0026,n=8,detail=2)
        path('gmPBraid',[(.11,.012,.111),(.163,.046,.077),(.219,.088,.0075),
             (.344,.164,.007),(.341,.216,.005),(.282,.269,-.012),(.274,.278,-.096),
             (.204,.251,-.161),(.033,.166,-.173)],.0048,8,detail=2)
    with at(-.257,-.022,.77,-.112):
        box('gmPConsole',0,0,.039,.426,.303,.077,rx=.093,bevel=.008,detail=1)
        for i in range(8):
            x=(i-3.5)*.046
            z=.076
            box('gm_sound',x,-.049,z,.0056,.124,.005,rx=.093,detail=2)
            y=-.05+.039*sin(i*1.34)
            box('panel',x,y,z+.008+y*.093,.029,.019,.012,rx=.093,bevel=.003,detail=2)
            for j in range(3):
                y=.049+j*.035
                cyl(('gm_metal','gm_joint','gm_basket')[j],x,y,z+.011+.093*y,.011,.021,10,rx=.093,detail=2)
            box('gmPTally' if i in (1,6) else 'gm_edge',x,-.132,.070,.013,.009,.005,detail=2)
    # The grey upright, cable drop and tie straps sit behind the side drape.
    with at(-.772,.322,0):
        box('gmPFlat',0,.056,4.175,.234,.118,8.35,solid=True,detail=1)
        box('gm_joint',-.056,-.014,4.442,.049,.046,7.801,detail=1)
        box('gm_metal',-.022,-.023,4.417,.021,.024,7.834,detail=2)
        for k in range(4):
            u=.011+.019*k
            x=.317+.069*k
            path(('gmPBraid','gm_warm','gm_metal','gmPBraid')[k],
                 [(u,.0,4.33),(u,-.017,1.571),(u+.023*sin(k),-.039,1.282),
                  (u,-.048,.94),(u,-.011,.694),(.24,-.008,.601),(x,-.05,.606)],
                 .0084,8,detail=2)
        for z in (.892,1.483,2.47,3.29):
            box('gm_sound',.047,-.043,z,.095,.041,.024,bevel=.004,detail=2)


def add_commencement_view():
    view('commencement','毕业演讲台',(41.74,242.36,1.80),(39.24,245.59,1.882),fov=47.2,
         area='体育馆 · 主席台',
         note='讲台弧面、校名、双话筒与幕边小屏参考 2025 年毕业典礼照片。校徽按可见轮廓重绘，工作台和走线按用途补建。')


def graduation():
    """Re-drawn screen based on the public 2025 graduation ceremony photograph."""
    mat('gm_litWhite','EAF4FA',.49,.02,emit=.66)
    mat('gm_litCream','F9F3DB',.49,.02,emit=.53)
    mat('gm_video','AD0C13',.71,.01,emit=.445)
    mat('gm_shade','581416',.62,.02,emit=.13)
    with at(46.36,248.226,5.69):
        box('gm_video',0,.02,0,16.02,.039,7.323)
        for z,col in enumerate(['F9CE82','F8DDAC','39779A','CD462F','FFDB8F','FFCB83','E27845','FCE69A','F8B77F','EC8F4B','EDBE66','EF7931','EB5226','E7472A','E1331A','D32A26']):
            mat('gm_stripe'+str(z),col,.51,.015,emit=.61)
        rr=random.Random(2050)
        def ribbon(matidx,x0,x1,a,b,width,depth,taper=0,wobble=0):
            xx=lin(x0,x1,47)
            vs=[]
            for x in xx:
                t=(x-x0)/(x1-x0)
                m=a+(b-a)*t + wobble*(t*t-t)
                w=width*(1+taper*(t-.5))
                vs.extend([(x,depth,max(-3.653,min(3.647,z))) for z in [m-w,m+w]])
            mesh('gm_stripe'+str(matidx),vs,[(j,j+2,j+3,j+1) for j in range(0,len(vs)-2,2) if vs[j][2]!=vs[j+1][2] or vs[j+2][2]!=vs[j+3][2]])
        for j in range(11):
            ribbon(15-j%8,-8.,8.,-1.547-j*.41,1.101-j*.611,.49,-.004-j*.0005,.4,12.-.2*j)
        for j in range(70):
            y=rr.uniform(-.056,2.417);s=rr.uniform(.015,.11)
            ribbon(rr.choice([0,1,2,4,5,6,7]),rr.uniform(1.87,6.9),8.,-3.84,y,s,-.010-j*.00036,-.42,.7)
        for j in range(40):
            x=rr.uniform(-7.9,-3.94)
            ribbon(rr.randrange(9,16),x,x+3.8,rr.uniform(2.91,3.63),-1.51,.017,-.012-j*.00065,-.60,4.6)
        # Abstract figures at the lower left of the event banner. Silhouettes
        # and spacing are drawn for this display, independently of the photograph.
        def patch(m,z,pts):
            if sum(p[0]*q[1]-p[1]*q[0] for p,q in zip(pts,pts[1:]+pts[:1]))<0:pts=pts[::-1]
            mesh(m,[(x,z,h) for x,h in pts],[(0,j,j+1) for j in range(1,len(pts)-1)],detail=1)
        def stroke(m,z,x,h,u,v,d):
            length=hypot(v-h,u-x)
            dx,dz=.5*d*(v-h)/length,.5*d*(x-u)/length
            patch(m,z,[(x+dx,h+dz),(x-dx,h-dz),(u-dx,v-dz),(u+dx,v+dz)])
        mat('gm_bannerAmber','D56246',.55,.01,emit=.31)
        mat('gm_bannerRed','9D2820',.57,.01,emit=.29)
        mat('gm_bannerCoral','E47865',.58,.01,emit=.35)
        for j in range(5):
            x=-7.48+j*.766
            z=-.0412-j*.0017
            h=-1.926-.36*(.5+.5*sin(j*2.678))
            m=('gm_bannerAmber','gm_bannerRed','gm_bannerCoral','gm_bannerAmber','gm_bannerRed')[j]
            patch(m,z,[(x+.145*cos(t),h+.158*sin(t)) for t in lin(0,math.tau,13)[:-1]])
            patch(m,z,[(x-.244,h-.199),(x-.081,h-.101),(x+.204,h-.129),(x+.179,-3.61),(x-.237,-3.61)])
            for d in (-1,1):
                a=x+.363*d;b=h-.041+.219*sin(j*3.81+d)
                u=x+.423*d;v=h+.492+.314*sin(j*3.81+d)
                stroke(m,z-.0004,x+d*.149,h-.251,a,b,.122)
                stroke(m,z-.0008,a,b,u,v,.096)
                patch(m,z-.0011,[(u+.067*cos(t),v+.101*sin(t)) for t in lin(0,math.tau,10)[:-1]])
        text3d('2025年5月16日',0,-.071,-1.774,2.333,.265,'gm_litCream',font='bold',depth=.007,detail=1)
        # Raised lettering and two-tone edge used by the original event banner.
        for x,t in [(-3.68,'感恩相伴'),(3.64,'梦想随行')]:
            for mx,my,mz,m in [(x+.074,-.043,1.025,'gm_shade'),(x,-.061,1.12,'gm_litWhite')]:
                text3d(t,mx,my,mz,6.43,1.389,m,font='event',depth=.009,detail=0)
        for m,dx,dy in [('gm_shade',.028,-.039),('gm_litCream',0,0)]:
            text3d('洛阳市第二高级中学2025届高三年级毕业典礼',dx,-.067+dx,-.34+dy,8.937,.448,m,font='bold',depth=.008)
        cyl('gm_litWhite',-7.16,-.052,3.004,.311,.057,n=40,rx=pi/2)
        cyl('gm_chairs',-7.16,-.085,3.004,.248,.015,n=40,rx=pi/2)
        text3d('2',-7.16,-.104,3.004,.195,.326,'gm_litWhite',font='serif',detail=0)
        text3d('洛阳市第二高级中学',-5.088,-.089,3.03,3.218,.347,'ink',font='brush',depth=.007,detail=0)
    light(46.36,246.5,7.64,250,'#ffc9b4',13.9,sy=4.18,when='always')

def build():
    palette_gym()
    # Self-contained module for isolated tests.
    if 'gateTrim' not in S['mats']:mat('gateTrim','C2C4C4',.42,.45,kind='metal')
    if 'goodRed' not in S['mats']:mat('goodRed','AD2630',.52,.03)
    if 'rawbeam' not in S['mats']:mat('rawbeam','A6A5A0',.82,kind='concrete')
    north();shell();court();audience();love();_arcade_frames()
