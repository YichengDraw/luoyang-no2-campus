"""Teacher accommodation. Called from dorm.py; add_view() is a separate hook.

The plot and long frontage come from the education bureau's campus drawing.
The 2023 four-school furniture tender pp. 32–37 illustrates two adjacent
single beds, a shared bedside cabinet and light-coloured wardrobes. These
are reference drawings, not photos of the installed furniture. Which bays
are fitted, the corridor, the dogleg stair and the decoration are inferred.
This is a sample section with three twin rooms, not a surveyed floor plan.
"""
from geom import *
import dorm

R=pi/2
X,Y=-68.,316.
P=(64.-5.14)/16     # existing frontage spacing
W=3*P               # six middle bays
D=5.45              # to the outside of the recessed wall
H=1.10              # corridor half width
ENTRY=.804
LEAF=1.067
FRONT=1.028
LEVELS=(dorm.G,dorm.F2)
HEIGHT=(dorm.F2-.27-dorm.G,dorm.F3-.25-dorm.F2)
# Floor, side of corridor, bay (centre = i+.5), width of single bed.
OPEN=((0,1,1,1.20),(0,-1,-2,1.10),(1,1,-2,1.10))


def add_view(key='staff_room'):
    with at(X+1.5*P,Y+H,dorm.G):
        view(key,'教工公寓双人间',(.93,2.169,1.622),(-1.532,2.692,.947),area='教工公寓 · 一层',
             fov=87.,note='床、床头柜和衣柜依据丰李学校所在标段的家具规格及示意图。双人间与楼梯的位置、开间和陈设按建筑体量推定。')


def retained_shell(lo,n,hi,s):
    """Keep the unopened ends. Split the former full slab around the stair."""
    for z,t in zip(LEVELS,HEIGHT):
        for a,b in ((lo,X-W),(X+W,hi)):
            dorm._body_box('d_shadow',a,n,b,s,z,z+t,True)
    u,v=X-P+.074,X-.074
    a,b=Y-D+.060,Y-H
    for x0,y0,x1,y1 in ((X-32,Y-8,u,Y+8),(v,Y-8,X+32,Y+8),
                         (u,Y-8,v,a),(u,b,v,Y+8)):
        dorm._body_box('d_belt',x0,y0,x1,y1,dorm.F2-.270,dorm.F2,True)


def palette_local():
    for name,rgb,rough,kind,scale in (
        ('paint','efe9de',.87,'plaster',2.25),('linen','d4ba96',.93,'textile',.427),
        ('duvet','d5c0a6',.94,'textile',.504),('dune','c7ad8c',.92,'textile',.414),
        ('edge','afa599',.62,'plain',1),('shade','9fabb1',.87,'textile',.332),
        ('oak','d7b791',.51,'wood',1.09),('apron','dbd8d1',.48,'wood',1.68),
        ('white','f3efe8',.40,'wood',1.04),('door','cfb89e',.48,'wood',1.46),
        ('trim','978067',.51,'wood',1.12),('paper','eee2c9',.76,'plain',1),
        ('frost','becac9',.32,'plain',1),('tile','d0cdc7',.38,'tile',.9),
        ('charcoal','40474a',.39,'metal',.3),('bronze','a6885a',.41,'metal',.9),
        ('switch','f4f1e9',.31,'plain',1),('blue','56707b',.45,'plain',1),
        ('seam','b3a995',.81,'textile',.214)):
        mat('qa_'+name,rgb,rough,.32 if kind=='metal' else 0,kind=kind,scale=scale)


def bed(w,seed):
    """Origin at the head edge, +Y towards the foot. Dimensions include frame."""
    box('collision',0,1.014,.208,w,1.972,.416,solid=True)
    box('qa_white',0,.014,.375,w,.028,.750,bevel=.007,detail=1,solid=True)
    box('qa_oak',0,.014,.747,w-.009,.029,.006,detail=2)
    box('qa_apron',0,1.013,.345,w-.004,1.970,.038,bevel=.004,detail=1)
    box('qa_trim',0,1.995,.345,w-.010,.008,.032,detail=2)
    for s in (-1,1):
        box('qa_white',s*(w/2-.017),.999,.183,.034,1.943,.320,detail=1)
        box('qa_edge',s*(w/2-.024),.999,.015,.043,1.930,.029,detail=2)
        box('qa_white',s*w*.205,1.624,.185,.019,.690,.307,detail=2)
        for y in (.11,1.91):
            cyl('steel',s*(w/2+.0004),y,.248,.006,.003,8,ry=R,detail=3)
    # Shallow storage cells at the foot. Leave the front edge recessed.
    box('qa_apron',0,1.622,.041,w-.066,.682,.019,detail=1)
    box('qa_edge',0,1.286,.191,w-.065,.017,.294,detail=1)
    box('qa_white',0,1.631,.184,w*.399,.651,.017,detail=2)
    for i in range(2):
        box('qa_apron' if i else 'qa_frost',w*.338,1.683,.079+i*.056,
            w*.195,.453,.055,rz=.009,bevel=.012,detail=2)
    # Cotton-covered coir pad: thickness specified as 50 mm on pp. 33/35.
    box('qa_linen',0,1.008,.389,w-.022,1.944,.050,bevel=.020,detail=1)
    for z in (.376,.404):
        box('qa_seam',0,1.979,z,w-.045,.004,.0035,detail=2)
        for s in (-1,1):
            box('qa_seam',s*(w/2-.010),1.007,z,.0035,1.897,.0035,detail=2)
    dorm._quilt(.012,.288,.501,.732,.421,.167,'qa_duvet',81+seed,pillow=True)
    # A low folded turn-back, not another mattress.
    duvet='qa_duvet' if seed else 'qa_dune'
    dorm._quilt(.003,1.269,.446,w-.079,1.388,.060,duvet,93+seed)
    dorm._quilt(-.002,.708,.491,w-.088,.244,.037,'qa_linen',108+seed)


def side_table():
    box('collision',0,0,.325,.470,.390,.650,solid=True)
    box('qa_apron',0,.005,.044,.412,.329,.088,detail=2)
    box('qa_white',0,0,.6375,.470,.390,.025,bevel=.004,detail=1)
    box('qa_white',0,.176,.340,.460,.019,.575,detail=2)
    box('qa_white',0,0,.081,.460,.372,.025,detail=1)
    for s in (-1,1):
        box('qa_white',s*.218,0,.353,.023,.373,.543,detail=1)
    box('qa_white',0,0,.431,.415,.375,.023,detail=1)
    box('qa_white',0,-.182,.533,.410,.020,.172,bevel=.0025,detail=1)
    box('qa_trim',0,-.197,.572,.100,.009,.013,detail=2)
    for j in range(2):
        with at(-.037+.014*j,-.026,.100+.029*j,.063*j-.073):
            box('qa_blue' if j==0 else 'qa_oak',0,0,.006,.223,.172,.025,detail=2)
            box('qa_white',0,-.003,.006,.216,.174,.018,detail=2)


def wardrobe(variant):
    box('collision',0,0,.925,1,.45,1.85,solid=True)
    box('qa_edge',0,0,.037,.942,.401,.074,detail=1)
    for s in (-1,1):
        box('qa_white',.488*s,0,.957,.024,.450,1.785,detail=1)
    box('qa_apron',0,.212,.957,.968,.023,1.775,detail=1)
    for z in (.076,1.187,1.838):
        box('qa_white',0,0,z,.954,.447,.024,detail=1)
    for s in (-1,1):
        x=.238*s
        box('qa_apron',x,-.212,.630,.471,.023,1.084,bevel=.003,detail=1)
        x=.027*s
        for h in (.916,1.043):
            rod('qa_charcoal',(x,-.224,h),(x,-.247,h),.004,7,detail=2)
        rod('qa_charcoal',(x,-.247,.916),(x,-.247,1.043),.0045,7,detail=2)
        if s>0:
            cyl('steel',.071,-.226,1.077,.013,.005,10,rx=R,detail=2)
            box('black',.071,-.230,1.077,.002,.002,.012,detail=3)
    # Small open shelf between the pale full-width door fronts.
    box('qa_white',0,0,1.513,.020,.445,.631,detail=1)
    box('qa_white',-.238,0,1.518,.461,.445,.020,detail=1)
    box('qa_white',.240,-.211,1.513,.464,.023,.622,detail=1)
    box('qa_charcoal',.037,-.234,1.289,.009,.022,.083,detail=2)
    box('qa_frost',-.244,-.047,1.300,.379,.298,.20,bevel=.008,detail=2)
    box('qa_white',-.245,-.048,1.410,.389,.307,.023,bevel=.004,detail=2)
    box('qa_blue',-.245,-.199,1.31,.105,.006,.021,detail=2)
    for i in range(2+variant):
        box(('qa_dune','qa_shade','qa_duvet')[i],-.247,-.019,1.565+i*.072,
            .319-i*.011,.284,.071,rz=.024*sin(i+variant),bevel=.015,detail=2)


def framed_landscape(variant):
    # Original miniature river and mountain prints, muted like the room sketch.
    box('qa_trim',0,0,0,.512,.023,.65,bevel=.003,detail=1)
    box('qa_white',0,-.013,0,.493,.006,.631,detail=1)
    box('qa_paper',0,-.017,0,.409,.004,.525,detail=1)
    colors=(('#a6b2a8','#879890','#506a71','#314e55'),
            ('#d8bd8b','#bd945f','#837f70','#514944'))[variant]
    cyl('#ca7745',.118 if variant==0 else -.069,-.020,.134,.036,.0012,22,rx=R,detail=2)
    for j,col in enumerate(colors):
        vs=[];fs=[]
        for i,x in enumerate(lin(-.201,.201,26)):
            y=-.021-.0006*j
            f=x*16+j*2.443+variant*1.91
            z=.074-.076*j+.054*sin(f)+.016*cos(f*2.81)+.005*sin(f*6.412)
            vs.extend([(x,y,-.259),(x,y,z)])
            if i:fs.append((2*i-2,2*i,2*i+1,2*i-1))
        mesh(col,vs,fs,detail=2)
    box('qa_bronze',.143,-.025,-.217,.016,.001,.026,detail=3)


def vessel():
    cyl('ceramic',0,0,.053,.051,.100,16,r2=.056,detail=2)
    cyl('qa_edge',0,0,.104,.055,.005,16,detail=2)
    for j in range(13):
        angle=j*2.399
        with at(0,0,.104,angle):
            h=.096+.052*cos(j*.918)
            spread=.049+.036*sin(j*.716)
            vs=[]
            for i,t in enumerate(lin(0,1,7)):
                w=.012*sin(pi*t)+.0003
                vs.extend([(t*spread,u*w,(1.375*t-.375*t*t)*h+.024*sin(pi*t)) for u in (-1,1)])
            mesh(('d_leaves','d_shrub','d_dried')[j%3],vs,
                 [(i,i+1,i+3,i+2) for i in range(0,12,2)],detail=2,smooth=True)


def private_leaf():
    # Right jamb is the local pivot; all dimensions match the door collision.
    x=-LEAF/2
    box('qa_door',x,0,1.121,LEAF-.008,.048,2.219,bevel=.004,detail=1)
    for s in (-1,1):
        box('qa_trim',x,s*.0245,1.113,LEAF-.149,.002,2.005,detail=2)
        box('qa_door',x,s*.026,1.113,LEAF-.160,.003,1.994,detail=2)
        box('steel',-LEAF+.113,s*.032,1.025,.063,.012,.188,bevel=.003,detail=2)
        cyl('qa_charcoal',-LEAF+.113,s*.041,.995,.011,.007,10,rx=R,detail=2)
        rod('steel',(-LEAF+.113,.036*s,1.052),(-LEAF+.113,.081*s,1.052),.012,9,detail=2)
        rod('steel',(-LEAF+.113,.081*s,1.052),(-LEAF+.245,.081*s,1.052),.011,9,detail=2)
    for z in (.31,1.116,1.936):
        cyl('steel',-.002,0,z,.009,.143,9,detail=2)


def prototypes():
    palette_local()
    with proto('qa_leaf'):private_leaf()
    with proto('qa_table'):side_table()
    with proto('qa_vessel'):vessel()
    for i in range(2):
        with proto('qa_bed'+str(i)):bed(1.10+i*.1,i)
        with proto('qa_art'+str(i)):framed_landscape(i)
        with proto('qa_wardrobe'+str(i)):wardrobe(i)


def window(floor,*,opaque=False,curtains=False):
    """Origin at facade in the existing recessed colonnade. +Y points indoors."""
    h=HEIGHT[floor]
    sill=.852
    top=2.888 if not floor else 2.741
    width=2.673
    box('d_belt',0,.015,sill*.5,P,.163,sill,solid=True)
    box('qa_paint',0,.016,(top+h)/2,P,.165,h-top,solid=True)
    box('d_plinth',0,-.077,.152,P-.002,.032,.304,detail=1)
    box('d_louvre',0,-.075,h-.088,P-.002,.034,.176,detail=1)
    thick=(P-width)*.5
    for s in (-1,1):
        box('d_belt',s*(width+thick)/2,.015,(sill+top)*.5,thick,.163,top-sill,solid=True)
        box('qa_charcoal',s*width*.5,.009,(sill+top)*.5,.052,.137,top-sill,detail=1)
    box('d_window_glass',0,.022,(sill+top)*.5,width-.035,.018,top-sill-.04,solid=True)
    if opaque:
        box('shadowglass',0,.051,(sill+top)*.5,width-.026,.027,top-sill-.023)
    for z in (sill,top-.43,top):
        box('qa_charcoal',0,0,z,width+.046,.111,.042,detail=1)
    for s in (-1,1):
        x=s*.521
        box('qa_charcoal',x,.007,(sill+top)*.5,.047,.089,top-sill,detail=1)
        box('d_louvre',x+s*.043,.051,1.644,.022,.022,.153,detail=2)
        box('qa_charcoal',x+s*.041,.064,1.646,.013,.035,.126,detail=2)
        box('qa_charcoal',x+s*.041,.086,1.604,.013,.015,.115,detail=2)
    box('d_rim',0,.019,sill-.031,width+.139,.339,.063,bevel=.006,detail=1)
    if curtains:
        box('qa_white',0,.154,top+.143,width+.687,.123,.12,detail=1)
        rod('alu',(-1.654,.183,top+.065),(1.654,.183,top+.065),.011,n=10,detail=2)
        for sign in (-1,1):
            vs=[];fs=[]
            for j in range(36):
                x=1.640-.493*j/35
                y=.205+.043*cos(j*1.376)
                bottom=.113+.012*sin(j*3.34)
                vs.extend([(sign*x,y,bottom),(sign*x,.183+(y-.205)*.82,top+.063)])
                if j:
                    f=(2*j-2,2*j,2*j+1,2*j-1)
                    fs.append(f if sign>0 else f[::-1])
                if j%5==2:
                    cyl('steel',x*sign,.184,top+.064,.016,.008,9,ry=R,detail=2)
            mesh('qa_shade',vs,fs,detail=1,smooth=True)


def doorframe(h,live):
    gap=LEAF+.086
    header=2.269
    for a,b in ((-P*.5,ENTRY-gap*.5),(ENTRY+gap*.5,P*.5)):
        box('qa_paint',(a+b)*.5,0,h*.5,b-a,.14,h,solid=True)
        for s in (-1,1):
            box('qa_edge',(a+b)*.5,s*.076,.057,b-a,.012,.114,detail=1)
    box('qa_paint',ENTRY,0,(h+header)*.5,gap,.14,h-header,solid=True)
    for s in (-1,1):
        box('qa_trim',ENTRY+s*(gap*.5+.012),0,header*.5,.049,.190,header,detail=1)
        # Recessed stop on the corridor side, behind the swept panel.
        box('qa_trim',ENTRY+s*(LEAF*.5+.009),-.051,1.128,.045,.033,2.255,detail=2)
    box('qa_trim',ENTRY,0,2.259,gap+.074,.188,.050,detail=1)
    if live:
        interact('door',ENTRY+LEAF*.5,0,.003,proto='qa_leaf',w=LEAF,h=2.231,sign=-1,
                 opened=0,swing=1,label='开双人间门')
        box('qa_switch',ENTRY-.773,.085,1.301,.096,.031,.098,bevel=.004,detail=1)
        box('qa_white',ENTRY-.773,.103,1.301,.076,.015,.076,rx=-.068,detail=2)
        box('qa_blue',ENTRY-.773,.112,1.323,.018,.004,.004,detail=2)
        interact('switch',ENTRY-.773,.121,1.301,radius=3.35)
        box('qa_blue',ENTRY-.801,-.082,1.584,.337,.023,.131,bevel=.005,detail=1)
        text3d('双人间',ENTRY-.801,-.096,1.584,.233,.057,'qa_white',font='bold',depth=.001,detail=1)
    else:
        inst('qa_leaf',ENTRY+LEAF*.5,0,.003,detail=1)
        box('collision',ENTRY,0,1.116,gap,.061,2.232,solid=True)


def fixture(x,y,h):
    box('qa_white',x,y,h-.027,.628,.628,.054,bevel=.008,detail=1)
    box('light',x,y,h-.058,.578,.578,.010,detail=1)
    for u in (-.306,.306):
        box('alu',x+u,y,h-.050,.013,.626,.011,detail=2)


def bedroom(floor,w,variant):
    h=HEIGHT[floor]
    depth=D-H
    box('qa_tile',0,depth/2,.003,P-.134,depth-.153,.006,detail=1)
    for j in range(5):
        box('qa_edge',0,.718+.809*j,.0065,P-.146,.003,.001,detail=2)
    for u in (-1.207,-.402,.403,1.208):
        box('qa_edge',u,depth/2,.0065,.003,depth-.159,.001,detail=2)
    for s in (-1,1):
        box('qa_edge',s*(P*.5-.079),depth*.5,.057,.017,depth-.173,.114,detail=1)
    for j,cy in enumerate((1.393,3.357)):
        inst('qa_bed'+str(int(w>1.15)),-1.738,cy,.006,-R,detail=1)
        inst('qa_art'+str((variant+j)%2),-P/2+.084,cy,1.473,R,detail=1)
        inst('qa_wardrobe'+str((variant+j)%2),1.503,1.831+j*1.008,.006,-R,detail=1)
    mid=2.375
    inst('qa_table',-1.538,mid,.006,R,detail=1)
    inst('qa_vessel',-1.575,mid-.100,.656,scale=.791,detail=2)
    for j in range(2):
        box('qa_blue' if not j else 'qa_dune',-1.525,mid+.098,.665+j*.018,.203,.131,
            .018,rz=.081*j-.045,bevel=.002,detail=2)
    # A seat at the foot of the bed faces the wardrobe; leave the aisle clear.
    interact('seat',.067,1.393,1.207,yaw=-R)
    for y in (1.862,2.895):
        box('qa_switch',-P/2+.081,y,.922,.157,.028,.093,R,bevel=.005,detail=2)
        for u in (-.034,.034):
            for v in (-1,1):
                box('qa_charcoal',-P/2+.097,y+u+.012*v,.924,.004,.005,.015,rx=.26*v,detail=3)
    # AC centred above the solid front partition, short conduit to the return.
    inst('dr_ac',-.726,.215,2.780,pi,detail=1)
    path('qa_white',[(-1.174,.229,2.721),(-1.593,.218,2.721),(-1.717,.189,2.676),
                     (-1.766,.181,2.643)],.027,n=8,detail=2)
    fixture(-.047,2.297,h)
    light(-.047,2.297,h-.228,117,'#fff3df',1.84,sy=2.74,when='always')


def lobby_door():
    w=FRONT*2+.076
    h=2.387
    side=(P-w)*.5
    for s in (-1,1):
        x=s*(side+w)*.5
        box('d_gallery_glass',x,.006,1.321,side-.029,.025,2.047,solid=True)
        box('d_plinth',x,0,.153,side,.159,.306,solid=True)
        for u in (s*(w+.044)*.5,s*(P-.055)*.5):
            box('d_window',u,.013,h*.5,.051,.155,h,solid=True)
        box('d_louvre',x,.011,.313,side,.138,.064,detail=1)
        box('d_rim',x,-.017,1.066,side,.057,.051,detail=1)
        door(s*(FRONT*.5+.004),.004,.005,FRONT,h-.021,style='glass',
             hinge='left' if s<0 else 'right',opened=.94 if s<0 else .82,label='开公寓门')
    box('d_window',0,.013,h,P,.166,.061,solid=True)
    box('d_gallery_glass',0,.013,2.764,P-.069,.029,.712,solid=True)
    for x in (-P/2+.035,-1.067,1.067,P/2-.035):
        box('d_window',x,.010,2.764,.067,.144,.762,detail=1)
    box('d_belt',0,0,(HEIGHT[0]+3.117)/2,P,.204,HEIGHT[0]-3.117,solid=True)
    box('d_window',0,.014,3.129,P,.201,.059,detail=1)
    text3d('教工公寓',0,-.115,3.404,1.041,.198,'qa_charcoal',font='bold',depth=.020,detail=1)


def bench():
    box('qa_oak',0,0,.439,1.661,.458,.052,bevel=.012,detail=1,solid=True)
    for x in (-.635,.635):
        box('qa_apron',x,0,.212,.075,.430,.415,detail=1,solid=True)
    for y in (-.092,.092):
        box('qa_trim',0,y,.352,1.250,.032,.084,detail=1)


def build_lounge(floor):
    h=HEIGHT[floor]
    for s in (-1,1):
        if floor==0:
            with at(-s*P/2,D*s,0,pi if s>0 else 0):lobby_door()
        else:
            with at(-s*P/2,D*s,0,pi if s>0 else 0):window(floor)
        fixture(-s*P*.5,3.35*s,h)
    with at(P-.369,3.661,0,-R):
        bench()
        interact('seat',0,-.061,1.192,yaw=pi)
    inst('qa_vessel',P-.449,4.722,.002,scale=3.83,detail=1)
    for i in range(2):
        inst('qa_art'+str((i+floor)%2),P-.085,3.218+.843*i,1.579,-R,detail=1)
    with at(P/2,D,0,pi):window(floor)
    if floor:
        with at(.362,-3.212,0,R):
            bench()
            interact('seat',0,-.061,1.192,yaw=pi)
    # No separate exterior door at the upper landing.
    light(.611,-.018,h-.233,171,'#fff5e9',4.42,sy=5.61,when='always')


def stairs_and_landing():
    mid=(dorm.G+dorm.F2)*.5
    x1=-P*.255
    x2=-P*.745
    width=1.618
    back=-3.99
    stairs((x1,-H,dorm.G),(x1,back,mid),width,12)
    stairs((x2,back,mid),(x2,-H,dorm.F2),width,12)
    box('stair',-P/2,(-D+.115+back)/2,mid-.0975,P-.142,back+D-.115,.195,solid=True)
    # Wall closes the blind pocket below the upper flight.
    box('qa_paint',x2,-H-.013,dorm.G+1.836,P*.5-.115,.132,3.672,solid=True)
    box('qa_edge',x2,-H+.058,dorm.G+.056,P*.5-.115,.013,.112,detail=1)
    inst('qa_art0',x2,-H+.070,dorm.G+1.569,pi,detail=1)
    rail((-P*.5,-H-.017,dorm.F2),(-.056,-H-.017,dorm.F2),h=1.102)
    for k,z in enumerate(LEVELS):
        box('qa_paint',0,(-H-D)*.5,z+HEIGHT[k]/2,.145,D-H-.116,HEIGHT[k],solid=True)
        with at(-P/2,-D,z):window(k,opaque=False)
        box('qa_blue',.088,-1.690,z+1.512,.208,.032,.270,R,bevel=.005,detail=1)
        text3d(str(k+1),.108,-1.690,z+1.519,.099,.146,'qa_white',R,font='bold',depth=.003,detail=1)
        light(-P*.50,-3.717,z+HEIGHT[k]-.278,69,'#ffefd9',2.01,sy=2.02,when='always')


def build():
    prototypes()
    for k,(z,h) in enumerate(zip(LEVELS,HEIGHT)):
        part('教工公寓 · '+('一层' if k==0 else '二层'))
        with at(X,Y,z):
            for s in (-1,1):
                for j in (-2,-1,1,2):
                    box('qa_paint',j*P,s*(D+H)*.5,h*.5,.138,D-H-.148,h,solid=True)
                for j in (-3,-2,1,2):
                    live=next((w for lev,side,i,w in OPEN if (lev,side,i)==(k,s,j)),None)
                    x=(j+.5)*P
                    with at(x,s*H,0,pi if s<0 else 0):
                        doorframe(h,live)
                        if live:
                            bedroom(k,live,int(j<0)+k)
                        else:
                            # Sealed neighbour, opaque backing behind the glazing.
                            box('d_shadow',0,(D-H)/2,h/2,P-.14,D-H-.20,h,solid=True)
                    with at(x,D*s,0,pi if s>0 else 0):
                        window(k,opaque=not live,curtains=bool(live))
                # Plain end piers hide the cuts in the unmodelled wings.
                box('qa_paint',s*(W-.019),0,h*.5,.038,2*D-.16,h,solid=True)
                box('qa_edge',s*(W-.044),0,.055,.014,2*H,.110,detail=1)
            for x in (-P*2.18,-P*1.029,.034,P*1.029,P*2.18):
                fixture(x,0,h)
            for x in (-P*1.969,P*1.969):
                light(x,0,h-.208,81,'#fff4df',4.14,sy=1.46,when='always')
            for s in (-1,1):
                box('qa_tile',0,H*s,.002,2*W,.104,.004,detail=2)
            build_lounge(k)
    part('教工公寓 · 楼梯间')
    with at(X,Y,0):stairs_and_landing()
