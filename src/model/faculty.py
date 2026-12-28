"""Houde faculty workrooms. Called by resource.faculty_room().

Four-school office furniture tender pp. 32–34. Each teacher pair has a
1.50 x 1.20 m workstation, two black upholstered chairs and two steel
cabinets. The administrative version is a separate 1.40 x 0.60 m desk.
These are specified dimensions. Placements, files and desk contents are
interpretations. The meeting rooms and photographed prep room are separate.
"""
from geom import *

R=pi/2


def palette_local():
    for key,col,rough,metal,kind,scale in (
        ('birch','bd8145',.43,0,'wood',1.54),('edge','9b6438',.48,0,'wood',.84),
        ('pale','ddd6c6',.60,0,'wood',1.18),('nut','876046',.47,0,'wood',1.03),
        ('side','684931',.51,0,'wood',1.44),('coat','dfdfdc',.42,.12,'metal',.48),
        ('case','c0c5c5',.38,.21,'metal',.69),('shelf','8e999e',.53,.13,'metal',.60),
        ('pad','242426',.51,.03,'textile',.114),('pipe','525051',.51,0,'plain',1),
        ('tube','2c2f30',.36,.50,'metal',.16),('paper','f0eedf',.65,0,'plain',1),
        ('folder','285579',.58,0,'plain',1),('red','bc4439',.51,0,'plain',1),
        ('tab','afbeae',.55,0,'plain',1),('teal','58837e',.59,0,'plain',1)):
        mat('of_'+key,col,rough,metal,kind=kind,scale=scale)


def cushion(w,d,h,curve):
    """Rounded, padded office chair back, facing +Y."""
    n=14
    vs=[];fs=[]
    def pos(i,j):
        u=i*2/n-1
        v=j/5
        x=u*w*.5*(1-.035*v*v)
        z=v*h-.012*min(1,v*8)*u*u
        y=curve*u*u-.066*v+.017*sin(v*pi)+d*.28*cos(u*pi/2)
        return x,y,z
    for j in range(6):
        for i in range(n+1):
            x,y,z=pos(i,j)
            vs.extend([(x,y,z),(x,y-d,z)])
    for j in range(5):
        for i in range(n):
            a=2*((n+1)*j+i);b=a+2*(n+1)
            fs.extend(((a,b,b+2,a+2),(a+1,a+3,b+3,b+1)))
        a=2*(n+1)*j;b=a+2*(n+1)
        fs.extend(((a,a+1,b+1,b),(a+2*n,b+2*n,b+2*n+1,a+2*n+1)))
    for i in range(n):
        a=i*2;b=a+10*(n+1)
        fs.extend(((a,a+2,a+3,a+1),(b,b+1,b+3,b+2)))
    mesh('of_pad',vs,fs,smooth=True,detail=1)
    for j in (1,4):
        path('of_pipe',[(x,y+.001,z) for x,y,z in
             [pos(i,j) for i in range(1,n)]],.0015,5,detail=3)


def chair(admin):
    w,d,h=(.600,.490,1.080) if admin else (.570,.580,.940)
    front=d*.5
    back=-d*.5
    left=(w-.044)/2
    seatdepth=d-.113
    box('collision',0,0,.323,w,d,.646,solid=True)
    box('collision',0,back+.069,(h+.646)/2,w-.088,.135,h-.646,solid=True)
    for s in (-1,1):
        x=left*s
        path('of_tube',[(x,front-.049,.021),(x,front-.092,.608),
             (x,front-.106,.636),(x,front-.145,.641),(x,back+.118,.641),
             (x,back+.089,.621),(x,back+.038,.020)],.020,8,detail=1)
        for y in (front-.049,back+.038):
            cyl('rubber',x,y,.012,.021,.024,9,detail=2)
        for y in (front-.085,back+.071):
            rod('of_tube',(x,y,.413),(x*.724,y,.413),.016,8,detail=2)
        box('of_pad',x,-.006,.652,.044,d-.239,.025,bevel=.010,detail=2)
        rod('of_tube',(x*.741,back+.187,.434),(x*.793,back+.109,.637),.018,8,detail=1)
    box('of_tube',0,.045,.418,w-.080,seatdepth-.018,.039,bevel=.010,detail=1)
    box('of_pad',0,.056,.468,w-.067,seatdepth,.082,bevel=.024,detail=1)
    box('of_pad',0,.057,.504,w-.090,seatdepth-.034,.025,bevel=.012,detail=2)
    with at(0,back+.129,.493):
        cushion(w-.103,.061,h-.493,.051)
    # Padded head roll with a double seam, also visible from the aisle.
    box('of_pad',0,back+.122,h-.072,w-.139,.076,.128,rx=.119,bevel=.024,detail=1)
    for z in (h-.112,h-.103):
        rod('of_pipe',(-left*.72,back+.164,z),(left*.72,back+.164,z),.0015,6,detail=3)


def handle(x,y,z,span=.102):
    for s in (-1,1):
        rod('of_tube',(x+s*span/2,y,z),(x+s*span/2,y-.023,z),.004,7,detail=2)
    rod('of_tube',(x-span/2,y-.023,z),(x+span/2,y-.023,z),.0045,7,detail=2)


def folders(seed):
    # A small row of labelled ring binders. There are no personal records.
    rng=random.Random(976+seed)
    for j in range(5):
        x=(j-2)*.0458
        h=rng.uniform(.241,.290)
        c=rng.choice(('of_teal','of_case','of_folder','of_red','of_tab'))
        box(c,x,0,h/2,.043,.192,h,detail=2)
        box('of_paper',x,0,h-.002,.036,.181,.006,detail=3)
        box('of_paper',x,-.097,h-.065,.033,.003,.084,detail=2)
        for k in range(2):
            box('of_shelf',x,-.099,h-.045-k*.012,.020,.0016,.003,detail=3)
        cyl('of_case',x,-.098,.055,.009,.003,10,rx=R,detail=3)
        cyl('of_tube',x,-.100,.055,.005,.003,8,rx=R,detail=3)


def file_case(variant):
    # 850 x 400 x 1850 mm. Twin glazed upper doors, drawers and lower press.
    box('collision',0,0,.925,.850,.400,1.850,solid=True)
    box('of_case',0,0,.042,.806,.378,.084,detail=1)
    box('of_coat',0,.191,.965,.850,.018,1.770,detail=1)
    for s in (-1,1):
        box('of_coat',.416*s,.003,.965,.018,.390,1.770,detail=1)
    for z in (.085,.747,.881,1.353,1.842):
        box('of_coat',0,.004,z,.834,.389,.016,detail=1)
    for s in (-1,1):
        x=.203*s
        box('of_coat',x,-.191,.416,.402,.018,.644,bevel=.002,detail=1)
        box('of_coat',x,-.191,.815,.402,.018,.116,bevel=.002,detail=1)
        handle(x,-.200,.816,.095)
        box('glass',x,-.19,1.359,.346,.008,.876,detail=1)
        for t in (-1,1):
            box('of_coat',x+.185*t,-.190,1.359,.032,.020,.914,detail=1)
            box('of_coat',x,-.190,1.359+.452*t,.401,.020,.049,detail=1)
        for h in (.596,1.194):
            box('of_tube',.037*s,-.211,h,.016,.024,.127,bevel=.003,detail=2)
        for h in (.699,1.095):
            if s==1:
                cyl('steel',.071,-.202,h,.014,.005,12,rx=R,detail=2)
                box('of_tube',.071,-.206,h,.003,.002,.011,detail=2)
        for k,z in enumerate((.889,1.361)):
            i=(variant+int(s>0)+k)%4
            if i==1:
                for j in range(3):
                    box('of_pale' if j%2==0 else 'of_case',x,.007,z+.046+.094*j,.313,.262,.092,detail=2)
                    box('of_paper',x,-.127,z+.046+.094*j,.154,.004,.027,detail=3)
            else:
                inst('of_files'+str(i%3),x-.047*s,-.011,z,detail=2)


def teacher_desk():
    # Standard two-person return with a white end panel, privacy divider and
    # bookshelf on the other end, seen on p. 32. Top is 25 mm melamine.
    box('collision',0,0,.379,1.500,1.200,.758,solid=True)
    box('of_birch',0,0,.7455,1.500,1.200,.025,bevel=.002,detail=1)
    box('of_edge',0,0,.729,1.488,1.188,.009,detail=2)
    box('of_coat',-.714,0,.368,.029,1.145,.731,detail=1)
    box('of_pale',-.123,0,.449,1.163,.024,.556,detail=1)
    box('of_pale',-.128,0,.893,1.192,.023,.270,bevel=.003,detail=1)
    box('of_case',-.128,0,1.028,1.195,.025,.009,detail=2)
    box('of_birch',.731,0,.365,.031,1.188,.730,detail=1)
    box('of_birch',.731,0,.979,.031,1.188,.442,detail=1)
    box('collision',.608,0,.979,.277,1.188,.442,solid=True)
    box('of_birch',.447,0,.368,.022,1.136,.730,detail=1)
    box('of_birch',.591,0,1.188,.291,1.186,.024,detail=1)
    box('of_birch',.595,0,.976,.254,.025,.394,detail=2)
    for s in (-1,1):
        box('of_birch',.593,.548*s,.966,.248,.023,.419,detail=1)
        box('of_case',.591,.553*s,.398,.263,.023,.556,detail=1)
        for j in range(3):
            box('of_pale',.588,.571*s,.203+j*.183,.257,.019,.178,detail=2)
            box('of_tube',.592,.586*s,.239+j*.183,.097,.012,.011,detail=2)
        inst('of_files'+str(1 if s>0 else 0),.607,.266*s,.758,-R,detail=2)
    # Full-height end panel is on the outboard side, open cubbies face inward.


def admin_desk():
    # Walnut, drawers on the left, cupboard on the right, as in the reference.
    box('collision',0,0,.385,1.400,.600,.770,solid=True)
    box('of_nut',0,0,.7575,1.4,.60,.025,bevel=.003,detail=1)
    box('of_side',0,0,.734,1.38,.58,.023,detail=1)
    box('of_nut',0,.249,.506,1.178,.028,.424,detail=1)
    for s in (-1,1):
        x=.510*s
        box('of_side',x,.003,.373,.300,.516,.703,detail=1)
        box('of_nut',x,0,.034,.299,.483,.065,detail=2)
        for y in (-.233,.224):
            for t in (-1,1):
                cyl('rubber',x+t*.121,y,.013,.014,.026,9,detail=3)
    for i in range(4):
        z=.149+i*.161
        box('of_nut',-.510,-.268,z,.297,.022,.156,bevel=.002,detail=1)
        handle(-.510,-.279,z+.023)
    box('of_nut',.510,-.268,.388,.297,.022,.639,bevel=.002,detail=1)
    box('of_tube',.428,-.291,.515,.011,.030,.145,detail=2)
    for x in (-.510,.510):
        cyl('steel',x,-.281,.661,.011,.005,11,rx=R,detail=2)


def pen_pot():
    cyl('of_folder',0,0,.054,.042,.108,12,r2=.047,detail=2)
    cyl('of_tube',0,0,.108,.042,.006,12,detail=3)
    for i in range(6):
        a=i*2.4
        p=(.019*cos(a),.019*sin(a),.095)
        q=(.046*cos(a),.046*sin(a),.157+.022*cos(i*2.75))
        rod(('of_red','of_paper','of_coat','of_tube')[i%4],p,q,.004,6,detail=3)


def reading_lamp():
    # Twin pivot, black conical shade and round weighted foot on the admin desk.
    cyl('of_tube',0,0,.011,.081,.022,16,r2=.070,detail=2)
    pts=((0,0,.020),(.047,.004,.255),(-.126,-.071,.432))
    for a,b in zip(pts,pts[1:]):
        rod('of_tube',a,b,.007,8,detail=2)
    for x,y,z in pts[1:]:
        cyl('of_pad',x,y,z,.018,.042,10,rx=R,detail=2)
        cyl('steel',x,y-.022,z,.007,.004,8,rx=R,detail=3)
    rod('of_tube',pts[-1],(-.160,-.103,.349),.029,16,r2=.073,detail=2)
    rod('light',(-.160,-.103,.349),(-.161,-.104,.346),.068,16,detail=2)


def document():
    # Anonymous page preview on a few of the original sloping displays.
    def panel(m,x,z,w,h,layer):
        box(m,x,-.024+.044*z-layer*.0008,.336+z,w,.0008,h,rx=-.044,detail=2)
    panel('of_folder',0,0,.525,.295,0)
    panel('of_paper',0,-.004,.207,.258,1)
    panel('of_teal',-.027,.088,.106,.013,2)
    for i in range(7):
        width=.099 if i in (3,6) else .161
        panel('of_shelf',width/2-.080,.059-.014*i,width,.004,2)
    for i in range(6):
        h=.013+.008*i
        panel('of_tab' if i%2 else 'of_teal',-.065+.024*i,-.102+h/2,.020,h,2)


def assets():
    if 'of_pair' in S['protos']:return
    palette_local()
    for i in range(3):
        with proto('of_files'+str(i)):folders(i)
    for i in range(3):
        with proto('of_cab'+str(i)):file_case(i)
    with proto('of_seat'):chair(False)
    with proto('of_adminseat'):chair(True)
    with proto('of_pot'):pen_pot()
    with proto('of_lamp'):reading_lamp()
    with proto('of_doc'):document()
    with proto('of_pair'):teacher_desk()
    with proto('of_single'):admin_desk()


def place(x0,x1,y0,z,admin=False):
    assets()
    wide=x1-x0>12
    cols=4 if wide else 2
    rows=3 if admin else 2
    # Keep a clear line from the existing doors to the transverse aisle.
    xs=lin(x0+(2.526 if admin else 2.052),x1-(2.431 if admin else 2.037),cols)
    ys=lin(y0+2.12,y0+(6.743 if admin else 5.949),rows)
    for j,x in enumerate(xs):
        for k,y in enumerate(ys):
            code=j+k*cols
            yaw=pi if not admin and j%2==0 else 0
            with at(x,y,z,yaw):
                if admin:
                    inst('of_single',0,0,0,detail=1)
                    inst('of_adminseat',0,-.621,0,detail=1)
                    interact('seat',0,-.621,1.20)
                    inst('rc_monitor',-.107,.136,.770,detail=1)
                    inst('of_pot',.308,.154,.770,detail=2)
                    if code in (1,4):
                        inst('of_lamp',.540,.173,.770,detail=2)
                        inst('of_doc',-.107,.136,.770,detail=2)
                    inst('rc_book',.454,-.083,.770,.085,scale=.745,detail=2)
                    if code%2==0:inst('rc_hotcup',-.549,.149,.770,detail=2)
                else:
                    inst('of_pair',0,0,0,detail=1)
                    for s in (-1,1):
                        r=pi if s>0 else 0
                        inst('of_seat',-.117,s*.944,0,r,detail=1)
                        interact('seat',-.117,s*.944,1.213,yaw=r)
                        inst('rc_monitor',-.108,s*.164,.758,r,detail=1)
                        if (code*2+s)%5==1:
                            inst('of_doc',-.108,s*.164,.758,r,detail=2)
                    inst('rc_book',-.502,-.371,.758,.079*cos(code*4.15),scale=.634,detail=2)
                    inst('of_pot',-.568,.167,.758,detail=2)
                    if code%3==1:
                        inst('rc_hotcup',.341,-.231,.758,detail=2)
                    elif code%3==2:
                        inst('rc_hotcup',.283,.218,.758,detail=2)
    # One file cabinet per chair, matching the total procurement ratio.
    n=6 if admin else 8
    for side in ([-1,1] if wide else [-1]):
        x=x0+.323 if side<0 else x1-.323
        for j in range(n):
            y=y0+(1.471 if admin else .872)+.857*j
            inst('of_cab'+str((j+side)%3),x,y,z,-R*side,detail=1)
    inst('rc_plant',x0+.61,y0+8.756,z,detail=1)
    inst('rc_waste',x1-.489,y0+.65,z,detail=1)
