"""Gate, relief, bridges, hardscape and site infrastructure.
Dimensions reconstructed from the public oblique gate photographs and campus map.
+Y through the gate, +X towards the sports grounds.
"""
from geom import *
from pathlib import Path
SITE=json.loads(Path(__file__).with_name('site.json').read_text())
rng=random.Random(837)
def materials():
    for k,c,r,t,s,m in [
        ('gateMetal','939497',.435,'metal',1.6,.42),
        ('gateTrim','898B94',.522,'metal',1.56,.46),
        ('gateStone','D1CFC5',.57,'stone',1.5,.01),
        ('gateScript','63594D',.277,'steel',.54,.62),
        ('gateSign','3A3937',.43,'metal',1,.48),
        ('gateLimeA','DED2BC',.617,'stone',1.24,.018),
        ('gateLimeB','DBCFBB',.618,'stone',1.36,.018),
        ('gateLimeC','DED1BC',.623,'stone',1.29,.018),
        ('gateBed','D6C7A9',.664,'stone',.93,.014),
        ('gateKerf','423C32',.743,'stone',.77,.02),
        ('gateDrip','C5B8A1',.594,'stone',1.11,.01),
        ('gateDark','575C61',.49,'metal',1.3,.27),
        ('gateBand','5274A1',.42,'metal',1.2,.23),
        ('gateStool','AA2A38',.39,'plain',1,.02),
        ('gateSoffit','747981',.558,'metal',1.63,.34),
        ('gateJoint','484B54',.52,'metal',1.62,.36),
        ('gateGlass','2E4146',.16,'glass',1,.52),
        ('gateBollard','AAACAC',.59,'granite',1.72,.02),
        ('groundSand','B9B09C',.67,'stone',2,.03),
        ('fineBlack','373F43',.62,'stone',1,.09),
        ('warmSlab','C0BAB0',.64,'paving',3.6,.02),
        ('plazaDark','A4A19B',.66,'paving',3.6,.03),
        ('whiteTrim','D8D6CB',.57,'stone',1.4,.06),
        ('soffit','ACACA5',.75,'concrete',2,.02),
        ('rawbeam','A6A5A0',.82,'concrete',2.4,0),
        ('pathDark','737472',.58,'paving',3.6,.04),
        ('shade','A29F94',.7,'paving',2.9,.02),
        ('goodRed','AD2630',.52,'metal',1,.03),
        ('perimeter','6D747A',.38,'steel',1,.58),
        ('poolbasin','314048',.32,'tile',1.5,.22),
        ('wetrock','47575A',.16,'stone',1.2,.18)
    ]:mat(k,c,r,m,kind=t,scale=s)
    mat('poolwater','91BBCC',.055,.19,kind='glass',alpha=.44)
    mat('jet','BDD6DD',.13,.36,kind='glass',alpha=.58)
    mat('spray','C0DCE8',.22,.12,kind='glass',alpha=.44,emit=.18)
    mat('gateLed','C1E4FF',.21,.18,emit=1.2)
    mat('gateOpal','C8C5BB',.39,.04,emit=2.92)
    mat('gatePanel','FFFAF0',.45,.01,emit=2.56)
    mat('roadLight','FFF3DA',.38,.01,emit=3.46)
    mat('signalRed','A82219',.24,.22,emit=.52)
    mat('noiseWhite','E1E3E3',.62,kind='plaster',scale=1.7)
def entrance():
    part('北门 · 平挑檐与校名石墙')
    # 44.5 m long, folded perimeter, lightly reflective soffit, paired raking posts.
    y=.60
    box('gateMetal',-.32,y,5.095,44.5,4.88,.282,bevel=.025,solid=True)
    box('gateTrim',-.32,y,5.237,44.57,4.94,.058,bevel=.014)
    for yy in [-1.849,3.049]:
        box('gateTrim',-.32,yy,5.093,44.52,.038,.288,bevel=.005)
        for x in lin(-22.56,21.92,31):box('gateMetal',x,yy+(-.020 if yy<0 else .020),5.10,.009,.008,.283,detail=1)
    # The shadowed soffit has much subtler joints than the folded fascia.
    box('gateSoffit',-.32,y,4.954,44.48,4.846,.006)
    for x in lin(-22.55,21.91,31):
        box('gateJoint',x,y,4.950,.0055,4.846,.003,detail=1)
    for yy in [-.611,.60,1.811]:
        box('gateJoint',-.32,yy,4.950,44.48,.0055,.003,detail=1)
    # Four visible discs along a single line in the wall photograph.
    # Extend their perspective-corrected spacing over the last two bays.
    for x in (-21.10,-13.40,-5.70,2.,9.70,17.40):
        cyl('gateDark',x,y,4.934,.166,.043,32,bevel=.002,detail=1)
        cyl('gateJoint',x,y,4.911,.171,.011,32,bevel=.002,detail=2)
        cyl('gateOpal',x,y,4.906,.149,.013,32,bevel=.002,detail=1)
        # The last recessed disc is above the low roof of the reception room.
        # Nominal outputs and colour temperature are visual estimates.
        light(x,y,4.885,43 if x<15 else 4.7,'#ffe8cf',.280,sy=.280)
    # One square post and a pair of raking braces behind the name wall.
    # Three photographs also distinguish the vertical pair at the wicket
    # and two short roof supports over the reception room.
    for x,yy in ((-19.395,.652),(7.819,-.263),(7.819,1.012)):
        box('gateMetal',x,yy,2.48,.331,.349,4.941,bevel=.007,solid=True)
        box('gateDark',x,yy,.127,.360,.379,.222,bevel=.011)
        box('gateTrim',x,yy,.016,.503,.480,.029,bevel=.003,detail=1)
        box('gateSoffit',x,yy,4.941,.370,.386,.018,bevel=.003,detail=1)
    for yy in (.072,1.128):
        beam('gateMetal',(-18.130,yy,.03),(-16.930,yy,4.952),.374,.399,bevel=.009,solid=True)
        box('gateTrim',-18.130,yy,.026,.579,.506,.052,bevel=.003,detail=1)
        box('gateSoffit',-16.930,yy,4.941,.453,.418,.018,bevel=.003,detail=1)
    for yy in (-.416,.851):
        box('gateMetal',17.771,yy,4.497,.341,.365,.906,bevel=.008)
        for height in (4.078,4.926):
            box('gateSoffit',17.771,yy,height,.458,.466,.063,bevel=.004,detail=1)
    # Cut stone plinth, bronze raised lettering measured from the oblique image
    # Warm honed face, a recessed datum and very narrow open slab joints.
    # The name-wall photograph fixes the datum and tone. Panel cuts are estimates.
    box('collision',-20.45,-.954,1.25,14.7,.67,2.50,solid=True)
    box('gateDrip',-20.45,-.941,1.248,14.70,.644,2.496,bevel=.009)
    box('gateKerf',-20.45,-1.271,.414,14.694,.017,.034)
    cuts=[-27.80,*lin(-26.12,-14.78,8),-13.10]
    for a,b,key in zip(cuts,cuts[1:],'ABCBAACBA'):
        x=(a+b)*.5;w=b-a-.003
        box('gateLime'+key,x,-1.275,1.459,w,.028,2.066,bevel=.0028)
        box('gateBed',x,-1.275,.201,w,.028,.402,bevel=.003)
        box('gateLime'+key,x,-.957,2.503,w,.674,.022,bevel=.003)
    box('gateDrip',-20.45,-1.006,.064,14.80,.69,.128,bevel=.006)
    text3d('洛阳市第二高级中学',-20.15,-1.311,1.554,10.10,1.055,'gateScript',font='northgate',detail=0,depth=.044)
    box('dirt',-20.45,-1.915,.031,14.59,1.16,.105)
    for i in range(14):
        box('granite',-27.254+i*1.047,-2.518,.066,1.041,.114,.13,bevel=.006)
    for x in [-27.74,-13.15]:box('granite',x,-1.895,.067,.119,1.134,.13,bevel=.006)
    # Recessed uplights in the grass strip, just above the soil at z=.0835.
    # The light sources tilting towards the name wall live in finishes.py.
    for x in [-24.6,-20.35,-16.10]:
        yy=-2.16
        cyl('gateDark',x,yy,.072,.113,.033,28,detail=1)
        cyl('gateTrim',x,yy,.089,.116,.009,28,bevel=.002,detail=2)
        cyl('gateDark',x,yy,.094,.091,.005,28,detail=2)
        cyl('roadLight',x,yy,.097,.069,.005,28,detail=1)
        for a0 in (0.,pi*.5,pi,pi*1.5):
            cyl('gateDark',x+.102*cos(a0),yy+.102*sin(a0),.094,.0047,.002,8,detail=3)
        for d0 in (-.027,.0,.027):
            box('gateDark',x,yy+d0,.101,.13 if d0==0 else .126,.003,.005,detail=3)
    # Stacking aluminium sliders and flush rails. Runtime applies the corresponding translation.
    part('北门 · 移门')
    with proto('gateLeaf'):
        # On the three front photographs about 33 pitches fit between the two posts.
        for side in (-1,1):
            x=side*2.61
            box('alu',x,0,.96,.117,.105,1.60,bevel=.009)
            box('steel',x,0,1.766,.125,.118,.039,bevel=.003)
            for sign in (-1,1):
                for z in (.345,1.536):
                    cyl('steel',x,sign*.054,z,.014,.007,8,rx=pi/2,detail=2)
            # Paired rollers on a low bridge plate. The visible rail head is at z=.033.
            box('gateDark',side*2.36,0,.157,.553,.081,.038,bevel=.004,detail=1)
            for wheel in (side*2.165,side*2.551):
                cyl('black',wheel,0,.094,.061,.06,20,rx=pi/2,detail=1)
                cyl('gateMetal',wheel,0,.094,.036,.069,16,rx=pi/2,detail=1)
                cyl('steel',wheel,0,.094,.014,.097,8,rx=pi/2,detail=2)
                for sign in (-1,1):
                    box('gateDark',wheel,sign*.04,.126,.048,.009,.079,bevel=.004,detail=1)
        box('gateTrim',0,0,.239,5.13,.098,.16,bevel=.006)
        box('alu',0,0,.322,5.125,.103,.018,bevel=.003,detail=1)
        box('gateTrim',0,0,1.65,5.13,.098,.187,bevel=.006)
        box('alu',0,0,1.554,5.125,.103,.017,bevel=.003,detail=1)
        for i,x in enumerate(lin(-2.452,2.452,32)):
            box('alu',x,0,.94,.052 if i in (7,15,23) else .041,.063,1.274,bevel=.002)
        # Represent the blue-and-silver band by its visible breaks.
        for sign in (-1,1):
            box('gateBand',0,sign*.051,1.659,5.094,.005,.071)
            for x in lin(-2.292,2.292,10):
                box('gateTrim',x,sign*.054,1.659,.12,.003,.072,detail=1)
            box('gateMetal',0,sign*.049,.211,5.098,.002,.006,detail=2)
    for i in range(4):
        x=-10.58+i*5.32;y=.21+(i%2)*.149
        interact('slide',x,y,0,proto='gateLeaf',w=5.318,h=1.78,dx=[0.,-5.32,5.32,0.][i],group='north',label='推开校门')
    for y in [.21,.36]:
        box('steel',-2.60,y,.017,21.36,.042,.032,bevel=.006)
    # The guide posts sit clear of both moving leaves. The solid end panel is fixed.
    for x in [-12.703,7.462]:
        box('gateMetal',x,.51,.703,.117,.122,1.404,solid=True)
        box('steel',x,.51,1.407,.134,.138,.018,bevel=.003,detail=1)
    box('gateTrim',7.779,.359,.967,.423,.125,1.594,bevel=.009)
    box('gateDark',7.779,.294,1.437,.252,.008,.183,bevel=.004,detail=1)
    box('gateSign',7.779,.289,1.437,.226,.004,.153,bevel=.003,detail=2)
    for x in [2.26,3.6,4.94,6.28]:
        box('steel',x,1.50,.522,.18,.93,1.04,bevel=.051,solid=True)
        box('gateDark',x,1.493,1.045,.154,.785,.034,bevel=.022)
        box('gateLed',x,1.191,1.064,.112,.086,.007,detail=2)
    # Small side passage and a reception pavilion with window trim.
    for x in [8.027,10.96]:
        box('gateMetal',x,.03,.99,.183,.21,1.98,solid=True)
        box('gateTrim',x,.03,1.99,.23,.25,.04)
    # Clear the stacked slider and the two vertical canopy posts beside the wicket.
    for x in [8.82,10.166]:
        door(x,.03,.015,1.34,1.8,style='metal',hinge='left' if x<9 else 'right',opened=.84,swing=-1)
    pavilion()
    view('gate','北门',(-20.5,-8.52,1.615),(-19.67,-.45,2.021),fov=91,area='丰北路',note='校名金属字按正门实景描出轮廓。薄挑檐下有斜撑，向前走可操作校门。')
    view('gate_drone','正门与中轴',(.38,-38.2,29.33),(-.45,61.80,-8.83),fov=78.18,area='北门上空',mode='fly',note='校门、三组连桥与教学楼的相对位置按建成时的高位照片校正。')
    view('gate_wide','门前广场',(.38,-38.2,29.33),(-.45,61.8,-13.15),fov=83.62,area='北门上空',mode='fly',note='门前广场、接待亭和连桥。')
    view('arrival','走进校园',(-1.62,-7.70,1.62),(-1.05,33,3.42),fov=78,area='北门',note='靠近可推开移门，穿过门廊到喷泉，再沿中轴步行。')
    view('name','校名墙',(-26.168,-6.652,1.486),(-18.27,2.813,3.021),fov=73,area='丰北路',mode='walk',note='九个金属字按照片校正透视后描摹。旁边的球形路障为实景可见细节。')
    view('wall','校名与门廊',(-31.258,-11.24,1.38),(-21.789,-4.19,2.865),fov=51.9,area='丰北路',mode='fly',note='校名墙和悬臂挑檐的低机位视角，按北门近照估计。')
def pavilion():
    part('北门 · 接待亭')
    x=14.9;y=1.32
    box('granite',x,y,.108,7.45,4.59,.212,solid=True,bevel=.034)
    box('gateStone',x,y,3.88,7.48,4.61,.234,solid=True,bevel=.03)
    box('roof',x,y,4.01,7.28,4.4,.066)
    # Folded coping and the shadow under its narrow return around the dark roof.
    for side in (-1,1):
        yy=y+side*2.228
        box('gateStone',x,yy,4.042,7.484,.154,.103,bevel=.006)
        box('gateTrim',x,yy,4.096,7.554,.211,.027,bevel=.003)
        box('gateJoint',x,yy+side*.077,3.986,7.482,.017,.018,detail=1)
        xx=x+side*3.665
        box('gateStone',xx,y,4.042,.15,4.302,.103,bevel=.006)
        box('gateTrim',xx,y,4.096,.224,4.245,.027,bevel=.003)
        box('gateJoint',xx+side*.075,y,3.986,.017,4.593,.018,detail=1)
        box('gateJoint',x,y+side*2.272,.537,7.387,.01,.012,detail=1)
        for xx in lin(x-2.50,x+2.50,5):
            box('gateJoint',xx,yy,4.110,.007,.213,.003,detail=2)
    for yy in [-.844,3.484]:
        box('gateStone',x,yy,.714,7.39,.215,1.,solid=True)
        box('gateStone',x,yy,3.378,7.39,.215,.816,solid=True)
        for xx,w in [(11.78,1.15),(17.285,2.62)]:box('gateStone',xx,yy,2.081,w,.214,1.801,solid=True)
        box('blueglass',14.164,yy,2.088,3.62,.012,1.79,solid=True)
        for xx in lin(12.375,15.956,5):box('frame',xx,yy,2.08,.062,.085,1.8)
        for z in [1.205,2.654,2.955]:box('frame',14.164,yy,z,3.64,.091,.058)
        # Two meeting stiles distinguish the central pair in the gate view.
        for xx in (14.108,14.222):
            box('frame',xx,yy,1.929,.038,.101,1.405,detail=1)
            box('gateDark',xx,yy,1.931,.009,.106,1.393,detail=2)
        box('granite',14.164,yy,1.168,3.73,.424,.085,bevel=.008)
    for xx in [11.306,18.49]:
        facing=xx<12
        for yy,w in [(-.366,.956),(2.423,2.114)]:
            box('collision' if facing else 'gateStone',xx,yy,1.99,.202,w,3.56,solid=True)
        if facing:
            # Gate photographs show a wide glazed return with a full transom
            # over the passage-facing door. Side-light spacing is estimated.
            for a,b in ((-.844,-.519),(2.899,3.48)):
                box('gateStone',xx,(a+b)/2,1.99,.202,b-a,3.56)
            box('gateStone',xx,1.190,3.520,.202,3.418,.494)
            box('gateGlass',xx,1.190,3.067,.014,3.388,.382)
            for a,b in ((-.506,.108),(1.367,2.883)):
                mid=(a+b)/2
                box('gateGlass',xx,mid,1.534,.014,b-a,2.588)
                for z,h in ((.299,.151),(1.169,.085)):
                    box('frame',xx,mid,z,.077,b-a,h)
                for z in (.393,1.105,1.228):
                    box('gateDark',xx,mid,z,.028,b-a,.013,detail=2)
            for yy in (-.486,.078,1.398,2.127,2.865):
                box('frame',xx,yy,1.746,.093,.064,3.056)
            for z in (2.884,3.244):
                box('frame',xx,1.190,z,.096,3.419,.058)
            for yy in (-.535,2.914):
                box('gateTrim',xx-.101,yy,1.75,.018,.053,3.055,detail=1)
        else:
            box('gateStone',xx,.74,3.307,.206,1.23,.909)
        # Open into the booth from the wicket. An outward leaf would clip
        # the end of the adjacent pedestrian gate near full travel.
        door(xx,.74,.214,1.172,2.64,pi/2,style='glass',
             hinge='left' if facing else 'right',swing=-1 if facing else 1)
    # Match the emitting rectangle to each diffuser. The reception room
    # appears in the north-gate photos, its interior fittings are inferred.
    for xx in lin(12.56,17.11,3):
        box('frame',xx,y,3.745,.322,2.41,.035,bevel=.008,detail=1)
        box('gatePanel',xx,y,3.717,.279,2.36,.022,bevel=.006)
        light(xx,y,3.688,27,'#fff0dd',.265,sy=2.326,when='always')
    box('oak',14.165,-.331,.978,3.57,.665,.055,bevel=.008)
    box('ivory',14.165,-.516,.582,3.48,.20,.749,solid=True)
    for xx in [13.05,15.1]:
        for yy in [.26,.68]:
            for xx1 in [xx-.19,xx+.19]:rod('frame',(xx1,yy,.205),(xx1,yy,.663),.018,detail=2)
        box('dark',xx,.47,.674,.46,.475,.046,solid=True)
        box('dark',xx,.705,.913,.46,.055,.47,rx=-.12)
        box('steel',xx,-.34,1.067,.087,.082,.142)
        box('black',xx,-.34,1.25,.572,.061,.357,bevel=.015)
    # Tables, stools and a small potted plant.
    for yy in [1.943,2.912]:
        box('gateTrim',17.807,yy,1.27,.796,.963,2.1,solid=True)
        for j in range(3):box('white',17.4,yy,.63+.66*j,.023,.91,.626)
    # Two injection-moulded stools. Flared feet and low stretchers frame the openings.
    for xst,angle in [(11.49,.025),(12.03,-.039)]:
        with at(xst,-1.336,0,angle):
            box('gateStool',0,0,.404,.329,.309,.037,bevel=.012)
            for side in (-1,1):
                box('gateStool',0,side*.123,.363,.277,.033,.054,bevel=.006)
                box('gateStool',side*.133,0,.363,.033,.257,.054,bevel=.006)
                box('gateStool',0,side*.138,.054,.296,.027,.044,bevel=.006)
                box('gateStool',side*.148,0,.054,.027,.276,.044,bevel=.006)
                for end in (-1,1):
                    beam('gateStool',(side*.149,end*.139,.002),
                         (side*.131,end*.121,.388),.053,.053,bevel=.009)
def bridges():
    # span over the three pairs of edge pillars, stiffening beams run along the decks
    for i,y in enumerate([32,81,130]):
        part('中轴 · 第'+str(i+1)+'组连桥')
        for x in [-10.56,10.56]:
            for dy in [-1.46,1.46]:
                cyl('concrete',x,y+dy,4.025,.413,8.05,32,solid=True)
                cyl('plinth',x,y+dy,.135,.428,.27,32,detail=1)
                for br in [3.58,7.78]:
                    cyl('rawbeam',x,y+dy,br,.437,.061,24,detail=1)
        for z in (4.38,8.58):
            box('soffit',0,y,z-.167,30.,4.79,.294,solid=True)
            box('warmSlab',0,y,z-.016,30.,4.67,.032)
            for dy in [-2.331,2.331]:
                box('chalk',0,y+dy,z-.288,30.,.14,.672,bevel=.01)
                box('plinth',0,y+dy,z+.05,30.,.16,.045,bevel=.006)
                rail((-15,y+dy,z+.062),(15,y+dy,z+.062),1.10,step=.121,r=.012)
            for dy in [-1.47,1.47]:
                box('cast',0,y+dy,z-.561,30.,.365,.505)
            for x in lin(-14.41,14.41,13):
                box('soffit',x,y,z-.443,.185,4.64,.269)
            for x in lin(-14.41,14.41,7):
                box('frame',x,y,z-.592,.151,1.267,.032,bevel=.004,detail=1)
                box('light',x,y,z-.619,.112,1.208,.026,bevel=.006,detail=1)
                # Each level has a suspended light under every other rib.
                light(x,y,z-.649,23.5 if z==4.38 else 15.5,'#fff1df',.104,sy=1.179)
    view('bridge','连桥上',(-7.95,32,10.20),(-3.9,77,6.72),fov=78,area='三层连廊',note='沿桥走到两端，可以进入教学区或厚德楼。')
    view('axis','桥下树影',(2.68,19.3,1.62),(-2.1,54.5,4.11),fov=79,area='校园中轴',note='架空层和两层连桥围合出三段树荫步道。沿中间石带向前可到生活区。')
    view('aerial_axis','三组连桥',(.48,-24.53,22.75),(-1.31,72.63,-.81),fov=55.11,mode='fly',area='中轴上方',note='实景照片能看清三组双层连廊、两侧绿化带和教学组团。')
def fountain():
    part('中轴 · 喷泉与铭牌')
    # Shallow flush jets in the square stone court.
    x=0;y=12.76
    import nozzles
    nozzles.build(x,y)
    with proto('jetSpray'):
        cyl('jet',0,0,.56,.026,1.06,n=7,r2=.035,detail=4)
        for j in range(38):
            z=rng.uniform(.1,1.14);r=rng.uniform(.003,.016)*(1.75-z*.43);a=rng.random()*2*pi;d=rng.uniform(.04,.21)
            ball('spray',cos(a)*d,sin(a)*d,z*(1.12-d*2.44),r,sz=r*2.1,n=5,detail=4)
        for k in range(5):
            a=2*pi*k/5;h=rng.uniform(.61,1.172)
            pts=[(.125*cos(a)*t,.125*sin(a)*t,4*h*(t-t*t)+.02) for t in lin(0.,1.,12)]
            path('jet',pts,.006,n=5,detail=4)
    for i,dx in enumerate([-1.41,0,1.41]):
        for j,dy in enumerate([-.986,0,.986]):
            inst('spoutSteel',dx,y+dy,0)
            inst('jetSpray',dx,y+dy,.132,rng.random()*pi,scale=(1.29 if i==j==1 else .79 if (i+j)%2==1 else .63),detail=4)
            interact('jet',dx,y+dy,.135,height=(1.35 if i==j==1 else .82 if (i+j)%2==1 else .63))
    # The relief was white on a very dark backing, slanted towards the paving.
    with at(.0,9.26,0,0):
        # The later north-facing photographs show a short grass strip
        # between the drive and a low white fence with rounded tips.
        box('dirt',0,0,.117,10.58,1.865,.224,solid=True)
        box('lawn',0,-1.636,.036,11.232,1.368,.068)
        box('granite',0,-2.335,.048,11.33,.068,.09,bevel=.008)
        for side in (-1,1):
            box('lawn',5.449*side,.005,.036,.334,2.069,.068)
            box('granite',5.651*side,-.655,.048,.069,3.381,.090,bevel=.008)
        for side in (-1,1):
            for span,n,x,y,theta in [(10.572,147,0,.954*side,0),(1.863,26,5.299*side,0,pi*.5)]:
                with at(x,y,0,theta):
                    box('granite',0,0,.085,span+.034,.094,.099,bevel=.007)
                    for u in lin(-span*.5+.032,span*.5-.032,n):
                        box('white',u,0,.197,.044,.018,.215,detail=1,bevel=.0028)
                        cyl('white',u,0,.304,.022,.018,12,rx=pi*.5,detail=1)
                    for h in (.159,.241):
                        box('white',0,0,h,span,.031,.024,detail=1,bevel=.002)
        box('gateSign',0,0,.31,9.56,.44,.16,solid=True)
        text3d('厚德求真向善臻美',0,.075,.846,9.445,1.06,'gateSign',font='bold',depth=.40,detail=0)
        box('collision',0,0,.81,9.50,.64,1.16,solid=True)
        for xx in range(-4,5):rod('gateDark',(xx,.413,.194),(xx,.05,.891),.031,detail=1)
    view('motto','厚德求真  向善臻美',(8.491,3.48,1.408),(-.692,11.204,2.783),fov=54.9,area='迎宾广场',note='倾斜的白面立体字、铜色校名和后方办学理念墙分别来自不同角度的照片。')
def forecourt():
    # The foreground in the plaque photograph consists of staggered rectangular
    # setts, darker ensembles and fine stone bands. Dimensions from perspective.
    part('厚德楼 · 前庭石板')
    mat('hdPaveJoint','615d57',.85,0,kind='concrete',scale=3.24)
    box('hdPaveJoint',39.30,11.35,.00018,64.2,17.4,.003)
    r=random.Random(13777)
    palette=['6F7071','7B7B79','918C86','9B958B','AB9F90','A69A89','B5AA99','878886','595755']
    groups=[([],[]) for _ in palette]
    # Slight changes of plane between new and weathered granite at close range.
    for j in range(58):
        y=2.65+.30*j
        for i in range(-1,107):
            x=7.2+.6*i+.30*(j%2)
            xa=max(x,7.2);xb=min(x+.60,71.4)
            if xb-xa<.12:continue
            tone=sin(x*1.022+y*.38)+.82*cos(1.48*y-.41*x)+.36*sin(2.08*y+1.17*x)
            k=round(2.97+1.21*tone+r.gauss(0,1.07))
            k=(7 if r.random()<.61 else 8) if k<0 else min(6,k)
            vs,faces=groups[k];n=len(vs)
            a=r.uniform(.0023,.0044)
            z=.00542+r.uniform(-.00095,.0009)
            # Mortar, a bevel catching grazing light and a mildly tilted face.
            for pad,zz in ((a,.00153),(a+.0027,z)):
                for xx,yy in ((xa+pad,y+pad),(xb-pad,y+pad),(xb-pad,y+.3-pad),(xa+pad,y+.3-pad)):
                    vs.append((xx,yy,zz))
            faces.append((n+4,n+5,n+6,n+7))
            for c in range(4):
                d=(c+1)%4;faces.append((n+c,n+d,n+4+d,n+4+c))
    for k,((vs,ff),col) in enumerate(zip(groups,palette)):
        name='hdPave'+str(k)
        mat(name,col,.49+.037*(k%4),.005,kind='stone',scale=1.52+k*.172)
        if ff:mesh(name,vs,ff,detail=0)
    for y in (8.192,18.226):
        box('whiteTrim',43.2,y,.0074,56.4,.234,.0042)
    for x in (16.47,22.97):
        box('whiteTrim',x,11.354,.00762,.153,17.4,.0043)

def paving():
    part('校园 · 铺装石带')
    # One continuous foundation. Perimeter has a different material to the driveways.
    box('collision',35,180,-.405,1300,1300,.80,solid=True)
    pts=[tuple(p) for p in SITE['boundary']]
    xy=[(0.,180.)]+pts
    mesh('pave',[(x,y,-.002) for x,y in xy],[(0,(j+1)%len(pts)+1,j+1) for j in range(len(pts))])
    for a,b in [(-110.95,7.2),(71.4,137.95)]:
        box('asphalt',.5*(a+b),5.35,.0002,b-a,5.4,.003)
    forecourt()
    # The last sliver follows the slight bend of Fengbei Road in junctions.py.
    box('asphalt',-4.33,-4.0225,-.007,53.27,13.355,.013)
    for y in [8.208,18.226,23.672,58.,103.,151.20,160.55,171.83]:
        box('whiteTrim',0,y,.003,30,.312,.006)
    for x in [-12.72,-.35,.35,12.72]:
        box('whiteTrim',x,87.,.004,.22,157.9,.006)
    box('pathDark',0,93,.005,.485,155.4,.006)
    for y in [25,39,68,105.3,146.7,181.1,212.2]:
        for x in (-11.99,11.99):
            box('fineBlack',x,y,.010,.32,.84,.007)
            for dy in lin(-.363,.363,13):box('steel',x,y+dy,.015,.31,.025,.004,detail=2)
    for x in (-5.85,5.85):
        for y0,y1 in [(21.4,49.85),(54.,76.),(86.,107.),(111.,125.1),(135.,154.)]:
            mid=(y0+y1)*.5;wd=2.98
            box('lawn',x,mid,.057,wd,y1-y0,.103)
            for y in (y0,y1):box('granite',x,y,.064,wd+.26,.134,.116,bevel=.009)
            for xx in [x-wd/2-.049,x+wd/2+.049]:box('granite',xx,mid,.064,.113,y1-y0,.116,bevel=.007)
    for x in [28,36,44,52,60,68]:
        for y in [10.61,15]:
            box('dirt',x,y,.015,1.38,1.38,.024)
            for s in [-.74,.74]:
                box('granite',x+s,y,.035,.11,1.57,.061)
                box('granite',x,y+s,.035,1.37,.11,.061)
        box('whiteTrim',x+1.98,13.93,.006,.149,11.48,.007)
    # Service drives follow the courts instead of passing under the buildings.
    def strip(mat,xy,width,z):
        for (x,y),(u,v) in zip(xy,xy[1:]):
            with at((x+u)/2,(y+v)/2,z,atan2(v-y,u-x)):
                box(mat,0,0,0,hypot(u-x,v-y)+.015,width,.004)
        for x,y in xy[1:-1]:
            cyl(mat,x,y,z+.00015,width*.5,.004,28)
    for y in [165.9,186.45]:
        strip('shade',[(-113.5,y),(80.,y)],6.6,.0009)
    strip('shade',[(-117.,257.9),(-61.5,257.9)],5.55,.0009)
    strip('shade',[(-33.8,246.),(17.5,246.),(17.5,257.9),(79.8,257.9)],5.39,.0009)
    strip('shade',[(-117,342),(-111,348.7),(75,348.7)],4.63,.0009)
    for x in [-117.,-33.8]:
        strip('plazaDark',[(x,14.78),(x,342. if x==-117 else 348.7)],4.72,.003)
    strip('plazaDark',[(18.2,14.78),(18.2,171.1),(16.5,194),(16.5,226),(18.2,234.7),(18.2,348.7)],5.6,.003)
    strip('plazaDark',[(74.85,14.78),(74.85,178),(79.8,187)],4.72,.003)
    strip('plazaDark',[(79.8,254.4),(79.8,259),(78.9,268),(78.9,344),(75,348.7)],4.72,.003)
    # Granite sphere bollards and placement pads at the plaza.
    for x in [-24.5,18.67]:
        # The front pair is aligned to the near gate photo. Keep the low row on the apron.
        for y in [-5.58,-8.35,-10.87]:
            cyl('gateBollard',x,y,.027,.254,.071,32,solid=True)
            cyl('gateBollard',x,y,.078,.220,.044,32)
            ball('gateBollard',x,y,.294,.242,n=40,solid=True)
def build():
    materials();entrance();bridges();fountain();paving()
    S['outline']=SITE['boundary']
    view('returning','从南向北',(82.6,362.8,78.4),(-6.5,149,4.14),fov=61,area='生活区上空',mode='fly',note='沿运动场和生活区望向教学楼。周边村落、绿地和住宅楼只表示大致分布。')
    view('overall','校园鸟瞰',(428.,117.,252.),(9.,184.,2.),fov=55,area='全校',mode='fly',note='北门在左侧，教学区、资源中心、生活区和运动场依次展开。建筑尺寸按公开资料估算。')
    view('roofs','丰李校区',(-121.11,-44.83,64.03),(-2.20,106.48,9.58),fov=66.64,area='北门上空',mode='fly',note='屋面、庭院和两层相连的步行平台按开学时的高位照片重建。')
if __name__=='__main__':build();report()
