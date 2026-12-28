"""Student growth centre, Luoyang No. 2 High.

China Teachers' News (10 Dec 2025) names the two handbooks and sandplay
room. A visit on 21 Oct 2023 also describes a music relaxation room.
The floor plan, sleeves, shelf layout, lighting and model landscape are
original interpretations. Sizes of room equipment are based on a separate
Henan school specification (Zhoukou No. 2 High, items 232-235).
No soundtrack or medical guidance is included.
"""
from geom import *

_R=pi/2
_WELLBOOKS=('gwEmotion','gwNight')
_GROUND=(6.038,36.8805,.18)

def _materials():
    for name,c,rough,metal,kind,scale in (
      ('Pine','DABB89',.475,.01,'wood',1.24),('Toe','A47954',.48,.0,'wood',.76),
      ('Apricot','E19253',.53,0,'plain',1),('Salmon','B75349',.51,0,'plain',1),
      ('Pewter','667A79',.45,.14,'metal',.54),('Ink','334B59',.68,.01,'plain',1),
      ('Ocean','204B63',.465,.01,'plain',1),('Lake','58A0AC',.458,.01,'plain',1),
      ('Island','366860',.58,.02,'plain',1),('Foam','EDDAB1',.65,.0,'plain',1),
      ('Shell','E8DFCF',.57,.015,'textile',.23),('Back','AF9D87',.54,.01,'textile',.37),
      ('Ivory','F3ECDD',.55,.015,'textile',.22),('Paper','F4EFD8',.74,.01,'plain',1),
      ('Mint','CEDBD3',.88,0,'plaster',1.65),('Seal','433F3A',.57,.01,'rubber',.23),
      ('Spruce','537D73',.84,.01,'textile',.49),('Sage','8FA695',.83,.0,'textile',.47),
      ('Cloth','BCC9C2',.93,.01,'textile',.67),('Rug','C5AE8D',.88,.0,'textile',.24),
      ('Dust','D3B587',.94,.0,'plaster',.19),('Clay','C86B4B',.63,.0,'plain',1),
      ('Skies','468CAC',.416,.016,'plain',1),('Stream','5CA5B8',.235,.04,'plain',1),
      ('Tin','846B53',.441,.41,'metal',.23),('Leather','583F31',.62,.01,'textile',.23)):
        mat('gw'+name,c,rough,metal,kind=kind,scale=scale)
    mat('gwAmber','FFD79B',.466,emit=.67)
    mat('gwKey','539DA8',.47,emit=.11)


def _handbook(i,upright):
    # Same cover and paper block on the forward-facing shelf and the two loose
    # volumes. The loose copy is centred on the physical 190 x 260 x 28 mm box.
    def point(u,v,h):
        return (u,-h,v) if upright else (u,v,h)
    def rect(c,u,v,h,w,d,t,b=0):
        box(c,*point(u,v,h),w,d,t,rx=_R if upright else 0,bevel=b)
    def ink(s,u,v,w,h,c,font='bold'):
        text3d(s,*point(u,v,.01494),w,h,c,depth=.00048,rx=0 if upright else -_R,font=font,detail=0)
    def disk(c,u,v,h,r):
        cyl(c,*point(u,v,h),r,.00023,30,rx=_R if upright else 0)
    cover=('gwFoam','gwOcean')[i]
    pen=('gwSalmon','gwPaper')[i]
    rect('gwPaper',.0001,-.0004,0,.184,.254,.024,.001)
    for s in (-1,1):
        rect(cover,0,0,.013*s,.19,.26,.002,.0007)
    rect(cover,-.092,0,0,.006,.259,.026,.001)
    rect(pen,-.0863,0,.01416,.0012,.257,.00024)
    rect(pen,.004,.038,.01416,.142,.0009,.00024)
    ink('心理调适手册',.002,.106,.088,.0112,pen,'sans')
    ink(('情绪管理','睡眠管理')[i],.004,.067,.145,.033,pen)
    if i:
        disk('gwFoam',.028,-.003,.01424,.025)
        disk('gwOcean',.036,.003,.01451,.023)
        for u,v,r in ((-.064,.011,.0037),(-.041,-.019,.0023),(.055,-.027,.003),(.071,.018,.0025),(-.021,.024,.0014)):
            mesh('gwPaper',[point(u+r*a,v+r*b,.01456) for a,b in ((0,1),(-.34,.24),(-1,0),(-.34,-.24),(0,-1),(.34,-.24),(1,0),(.34,.24),(0,0))],
                [(8,j,(j+1)%8) for j in range(8)])
    else:
        for a in range(10):
            t=.313+a*pi/5
            u,v=cos(t),sin(t)
            rod(pen,point(-.028+u*.026,-.004+v*.026,.01422),point(-.028+u*.032,-.004+v*.032,.01422),.00064,5)
        disk('gwApricot',-.028,-.004,.01424,.022)
    for j,c in enumerate((('gwApricot','gwSalmon','gwIsland'),('gwLake','gwInk','gwIsland'))[i]):
        vs=[];fs=[]
        for k in range(22):
            u=-.084+k*.177/21
            v=-.035-j*.023+sin(k*.357+1.817*j)*.016+cos(k*.595+.66*j)*.008
            vs.extend([point(u,-.1284,.01466+j*.00024),point(u,v,.01466+j*.00024)])
            if k:fs.append((2*k-2,2*k,2*k+1,2*k-1))
        mesh(c,vs,fs)
    text3d('学生成长中心',*point(.003,-.109,.01567),.088,.0113,'gwPaper',depth=.00042,rx=0 if upright else -_R,font='sans',detail=0)
    # Short bands at the foot of the back cover for a natural reverse view.
    for j in range(4):
        rect(pen,.048+j*.004,-.102,-.01417,.0011,.016,.00023)


def _stand():
    # Two standard display bays at the north-facing end of the lobby stacks.
    for i in range(2):
        with proto(_WELLBOOKS[i]):_handbook(i,False)
        with proto(_WELLBOOKS[i]+'Show'):_handbook(i,True)
    with at(*_GROUND,_R):
        box('gwPine',0,.151,1.01,2.336,.048,1.966,detail=1)
        box('collision',0,.037,1.402,2.36,.307,1.179,solid=True)
        box('collision',0,-.18,.419,2.362,.703,.838,solid=True)
        box('gwToe',0,-.158,.05,2.261,.542,.10,detail=1)
        box('gwPine',0,-.149,.456,2.293,.57,.714,bevel=.007,detail=1)
        for u in (-.862,-.288,.288,.862):
            box('gwToe',u,-.446,.451,.572,.025,.695,bevel=.004,detail=1)
            box('gwPine',u,-.462,.451,.568,.013,.693,bevel=.003,detail=1)
            box('gwPewter',u+.219*(-1 if abs(u)<.4 else 1),-.484,.687,.026,.04,.091,bevel=.004,detail=2)
        box('gwPine',0,-.18,.817,2.363,.704,.042,bevel=.006,detail=1)
        for u in (-1.164,0,1.164):
            box('gwPine',u,.018,1.417,.031,.31,1.157,bevel=.003,detail=1)
        for h in (.934,1.271,1.607,1.979):
            box('gwPine',0,.012,h,2.35,.314,.027,bevel=.002,detail=1)
        box('gwIsland',0,-.088,1.793,2.324,.054,.315,bevel=.007,detail=1)
        text3d('心理自助阅读区',0,-.122,1.803,1.36,.156,'gwPaper',font='bold',depth=.005,detail=1)
        for s in (-1,1):
            box('gwFoam',s*.899,-.119,1.806,.233,.012,.012,detail=2)
            cyl('gwFoam',s*.758,-.119,1.808,.017,.013,14,rx=_R,detail=2)
        for j,h in enumerate((.9475,1.2845)):
            for i in range(2):
                for k in range(4):
                    x=-1.006+i*1.156+k*.281
                    n=(i+j)%2
                    inst(_WELLBOOKS[n]+'Show',x,-.069,h+.13,detail=2)
                    for dy in (-.031,.006,.041):
                        box('gwLake' if n else 'gwApricot',x,dy,h+.13,.19,.028,.258,detail=2)
                        box('gwPaper',x,dy,h+.257,.189,.025,.003,detail=2)
            box('gwPine',0,-.148,h+.022,2.324,.027,.046,bevel=.003,detail=2)
        for i,m in enumerate(_WELLBOOKS):
            interact('book',-.357+.714*i,-.306,.8523,rz=(.103,-.126)[i],proto=m)
        # An index upright at either end. No names, appointments or health advice.
        for s in (-1,1):
            x=.841*s
            box('gwToe',x,-.286,.854,.277,.135,.032,bevel=.004,detail=2)
            box('gwPaper',x,-.286,.917,.266,.012,.119,bevel=.003,detail=2)
            text3d('情绪管理' if s<0 else '睡眠管理',x,-.295,.922,.197,.041,'gwInk',font='bold',depth=.001,detail=2)


def prepare():
    _materials()
    _stand()
    _tray_models()
    _soft_seats()


# The tray models below are original miniatures, not a copy of a branded kit.
def _house(q):
    if q<2:
        c=('gwPaper','gwFoam')[q]
        box(c,0,0,.018,.053,.041,.036,bevel=.001,detail=2)
        box('gwToe',-.009,-.021,.011,.012,.003,.022,detail=3)
        for x in (-.018,.012):box('gwOcean',x,-.021,.026,.009,.003,.01,detail=3)
        # Roof ridge along local x, with a gable on each side.
        vs=[(x,y,z) for x in (-.033,.033) for y,z in ((-.028,.034),(.028,.034),(0,.053))]
        mesh(('gwClay','gwIsland')[q],vs,[(2,1,0),(3,4,5),(0,1,4,3),(1,2,5,4),(2,0,3,5)],detail=2)
        if q==0:box('gwToe',.017,.007,.053,.008,.009,.022,detail=3)
    elif q==2:
        cyl('gwPaper',0,0,.021,.021,.042,12,detail=2)
        cyl('gwInk',0,0,.053,.028,.025,12,r2=.004,detail=2)
        cyl('gwApricot',0,0,.068,.0035,.009,8,detail=3)
        for t in lin(-2.74,-.32,4):
            with at(.021*cos(t),.021*sin(t),0,t+_R):
                box('gwLake',0,0,.026,.008,.003,.014,detail=3)
    else:
        # Stepped pavilion, slender red posts and overhanging green eaves.
        box('gwFoam',0,0,.003,.065,.065,.006,bevel=.001,detail=2)
        for s in (-1,1):
            for t in (-1,1):cyl('gwSalmon',s*.021,t*.021,.021,.0033,.037,8,detail=2)
        for h in range(3):
            a=.039+.029*h;w=.036-.0055*h
            if h:box('gwClay',0,0,a-.008,w*1.07,w*1.07,.017,detail=2)
            box('gwApricot',0,0,a,w*1.85,w*1.85,.004,bevel=.001,detail=3)
            vs=[(w*dx,w*dy,a+.005*(abs(dx*dy))) for dx,dy in
                ((-1,-1),(0,-1),(1,-1),(1,0),(1,1),(0,1),(-1,1),(-1,0))]
            vs.extend((x*.227,y*.227,a+.019) for x,y,z in vs[:8])
            mesh('gwIsland',vs,[(j,(j+1)%8,(j+1)%8+8,j+8) for j in range(8)]+[tuple(range(8,16))],detail=2)
            for j in (0,2,4,6):
                rod('gwOcean',vs[j],vs[j+8],.0017,5,detail=3)
        cyl('gwTin',0,0,.119,.004,.018,8,r2=.0013,detail=2)


def _tree(q):
    cyl('gwToe',0,0,.018,.005,.036,7,r2=.003,detail=2)
    if q<2:
        for i in range(3):
            cyl(('gwIsland','#74954d')[q],0,0,.038+.017*i,.026-.0041*i,.040,8,r2=.002,detail=2)
    else:
        for i,(x,y,z) in enumerate(((0,0,.061),(-.013,-.005,.045),(.014,.003,.043))):
            ball(('#72964b','#d78d37')[q-2],x,y,z,.017 if i else .024,sy=.016 if i else .022,sz=.02 if i else .025,n=7,detail=2)
        for x in (-.009,.012):
            ball('gwClay',x,-.021,.058,.0037,n=6,detail=3)


def _vehicle(q):
    if q==0:
        box('gwClay',0,0,.017,.066,.029,.014,bevel=.002,detail=2)
        box('gwPewter',-.002,0,.027,.036,.026,.015,bevel=.001,detail=2)
        box('gwPaper',-.001,0,.035,.038,.028,.004,bevel=.001,detail=3)
        for s in (-1,1):
            for x in (-.021,.021):cyl('gwSeal',x,.015*s,.009,.009,.005,8,rx=_R,detail=2)
            box('gwClay',0,s*.013,.029,.003,.003,.014,detail=3)
    elif q==1:
        # Little blue-hulled sailing boat and two distinct flat triangular sails.
        vs=[(.033*cos(t),.014*sin(t),.012) for t in (j*pi/5 for j in range(10))]
        vs.extend((x*.72,y*.65,0) for x,y,z in vs[:])
        mesh('gwOcean',vs,[(j,j+10,(j+1)%10+10,(j+1)%10) for j in range(10)]+
             [tuple(range(10)),tuple(range(19,9,-1))],detail=2)
        cyl('gwToe',0,0,.039,.0014,.06,6,detail=2)
        for s in (-1,1):
            mesh('gwPaper' if s==1 else 'gwApricot',
                 [(.026*s,0,.017),(.002*s,0,.017),(.002*s,0,.064 if s==1 else .05)],
                 [(0,2,1) if s==1 else (0,1,2)],detail=2)
    else:
        box('gwPaper',0,0,.017,.076,.032,.026,bevel=.002,detail=2)
        box('gwLake',0,0,.027,.070,.033,.014,detail=2)
        box('gwIsland',0,0,.036,.077,.034,.005,detail=2)
        for x in (-.025,.025):cyl('gwSeal',x,0,.007,.007,.036,8,rx=_R,detail=2)
        for x in (-.023,-.007,.009,.025):box('gwPaper',x,0,.027,.002,.034,.014,detail=3)


def _animal(q):
    c=('gwPaper','gwToe')[q]
    for s in (-1,1):
        for t in (-1,1):cyl(c,s*.016,t*.008,.011,.0036,.022,6,detail=2)
    ball(c,0,0,.028,.029,sy=.014,sz=.016,n=7,detail=2)
    ball(c,.021,0,.043,.011,sy=.011,sz=.018,n=6,detail=2)
    ball(c,.031,0,.051,.013,sy=.011,sz=.009,n=6,detail=2)
    for s in (-1,1):
        ball('gwSeal',.033,.0107*s,.052,.0015,n=5,detail=3)
        cyl(c,.025,.005*s,.063,.0036,.012,6,r2=.001,detail=3)
    rod('gwInk',(-.025,0,.032),(-.037,0,.019),.0024,6,detail=3)


def _figurine(q):
    c=('gwOcean','gwApricot','gwLake','gwSalmon')[q]
    cyl('gwToe',0,0,.003,.015,.006,10,detail=2)
    cyl(c,0,0,.025,.012,.041,9,r2=.008,detail=2)
    ball('gwFoam',0,0,.051,.011,n=7,detail=2)
    cyl('gwInk',0,0,.059,.011,.008,9,r2=.007,detail=2)
    for s in (-1,1):
        rod(c,(.006*s,0,.039),(.013*s,-.004,.024),.0036,6,detail=3)


def _bridge():
    # Separate deck, rails, hand-turned red posts and grey approaches.
    for t in (-1,1):box('gwPewter',.063*t,0,.004,.032,.053,.008,detail=2)
    for k in range(10):
        a=-.07+.014*k;b=a+.014
        def level(u):return .009+.018*(1-(u/.07)**2)
        beam('gwToe',(a,0,level(a)),(b,0,level(b)),.043,.0045,detail=2)
        for s in (-1,1):
            z=.022
            rod('gwClay',(a,s*.021,level(a)+z),(b,s*.021,level(b)+z),.0017,5,detail=2)
            if k%2==0 or k==9:
                x=a if k%2==0 else b
                cyl('gwSalmon',x,s*.021,level(x)+.013,.002,.029,7,detail=2)


def _tray_models():
    kits=(('House',_house,4),('Tree',_tree,4),('Car',_vehicle,3),('Pet',_animal,2),('Fig',_figurine,4))
    for family,fn,count in kits:
        for i in range(count):
            with proto('gw'+family+str(i)):fn(i)
    with proto('gwBridge'):_bridge()


def _shelf(idx):
    # Approximate common five-level, nine-step rack. Each shallow upper step
    # is behind the front row, so the miniature silhouettes do not hide it.
    box('collision',0,.0,.80,.8,.3,1.60,solid=True)
    box('gwPine',0,.141,.8,.769,.018,1.6,detail=1)
    for x in (-.391,.391):
        box('gwPine',x,0,.8,.018,.30,1.6,bevel=.002,detail=1)
    box('gwPine',0,-.001,1.591,.764,.299,.018,detail=1)
    box('gwToe',0,.006,.029,.76,.243,.058,detail=1)
    rand=random.Random(361+idx)
    sets=[('House',4),('Tree',4),('Car',3),('Pet',2),('Fig',4)]
    labels=('建筑','植物','交通','动物','人物')
    for row in range(5):
        h=.075+row*.304
        box('gwPine',0,-.002,h-.009,.775,.293,.018,detail=1)
        j=(row+idx*2)%5
        fam,n=sets[j]
        if row<4:
            box('gwPine',0,.075,h+.076,.763,.12,.018,detail=1)
            box('gwToe',0,.024,h+.038,.756,.011,.076,detail=2)
        for level in range(1+(row<4)):
            count=(7,9,7,7,10)[j]
            for k in range(count):
                a=(k+row+idx*3+level)%n
                u=(k-(count-1)*.5)*(.745/count)+rand.uniform(-.003,.003)
                v=(-.072,.076)[level]+rand.uniform(-.014,.014)
                q=rand.uniform(.81,1.13)
                if fam=='House' and a==3:q=min(q,1.0)
                inst('gw'+fam+str(a),u,v,h+.085*level,rand.uniform(-.29,.29),scale=q,detail=2)
        box('gwIsland',-.242,-.152,h-.001,.148,.008,.042,bevel=.001,detail=2)
        text3d(labels[j],-.242,-.158,h-.002,.095,.03,'gwPaper',font='bold',depth=.0012,detail=2)



def _water(y):
    return (.043*sin(10*y-.291)+.022*cos(y*21+.71),.039+.007*cos(y*17+.377))


def _height(x,y):
    # Sloping banks expose the blue base of the wooden tray in the middle.
    u,w=_water(y);d=abs(x-u)-w
    rise=.011*math.exp(-((x+.213)**2+(y-.107)**2)/.017)
    rise+=.009*math.exp(-((x-.208)**2+(y-.023)**2)/.009)
    ripples=.0012*sin(x*96+y*31)+.0007*cos(83*y-x*131)+.0004*sin(x*170-y*70)
    return .699+min(1.,max(0.,d/.036))*(.022+rise+ripples)


def _landscape():
    box('gwStream',0,0,.699,.683,.533,.005,detail=1)
    with proto('gwTerrain'):
        for s in (-1,1):
            vs=[];fs=[]
            for j in range(35):
                y=-.267+.534*j/34
                c,w=_water(y)
                for k in range(18):
                    x=(c+s*w)*(1-k/17)+s*.342*k/17
                    vs.append((x,y,_height(x,y)))
                    if j and k:
                        i=j*18+k
                        fs.append((i-19,i-18,i,i-1) if s==1 else (i-19,i-1,i,i-18))
            mesh('gwDust',vs,fs,detail=1,smooth=True)
    interact('sandbed',0,0,0,proto='gwTerrain')
    # An example scene on the scale of a child's hand: village, bridge, grove.
    for p in [
        ('House3',-.215,.127,1.21,-.20),('House1',-.209,-.092,1.04,-.275),
        ('House0',.181,.049,1.16,.136),('House2',.225,.185,1.08,-.126),
        ('House0',.287,.088,.839,.27),('House1',-.214,.228,.826,-.17),
        ('Car0',.205,-.050,.877,.079),('Car2',.235,-.201,.83,-.16),
        ('Tree0',-.129,.221,.94,.18),('Tree1',-.092,.183,.81,-.17),
        ('Tree1',-.303,.178,1.27,.03),('Tree3',-.289,.043,1.08,.154),
        ('Tree0',.298,.217,1.05,-.345),('Tree0',.163,.214,1.22,-.04),
        ('Tree2',.112,.141,.968,.071),('Tree3',.125,-.123,1.17,-.19),
        ('Tree2',.264,-.126,.74,-.05),('Tree2',-.255,-.206,.879,.156),
        ('Tree1',-.295,-.14,1.12,.30),('Pet0',-.154,-.204,.76,.03),
        ('Pet1',-.184,-.171,.768,.261),('Fig1',-.116,.083,.681,-.291),
        ('Fig2',-.159,.056,.722,.11),('Fig0',.102,-.026,.755,.359)]:
        m,x,y,q,t=p
        interact('sandpiece',x,y,_height(x,y)-.0024,proto='gw'+m,rz=t,scale=q)
    u,_=_water(.036)
    interact('sandpiece',u,.036,.719,proto='gwBridge',rz=-.031,scale=1.22)
    u,_=_water(-.112)
    interact('sandpiece',u,-.112,.701,proto='gwCar1',rz=.976,scale=1.04)
    rand=random.Random(778)
    for i in range(32):
        s=(-1,1)[i%2];y=rand.uniform(-.252,.252);u,v=_water(y)
        x=u+s*(v+rand.uniform(.005,.022))
        if abs(y-.036)<.043:continue
        ball(('gwToe','gwPewter','gwFoam')[i%3],x,y,_height(x,y),.008,
             sy=rand.uniform(.007,.017),sz=rand.uniform(.003,.008),n=7,detail=3)


def _tools():
    for x,c in [(-.14,'gwToe'),(.02,'gwPewter'),(.147,'gwIsland')]:
        rod(c,(x,-.172,.728),(x,.027,.728),.0065,10,detail=2)
        cyl('gwPine',x,-.123,.728,.012,.111,12,rx=_R,detail=2)
        cyl('gwToe',x,-.171,.728,.011,.015,12,rx=_R,detail=3)
    # Comb, spade, and straight brush.
    box('gwPine',-.14,.04,.728,.119,.029,.015,bevel=.003,detail=2)
    for i in range(8):
        rod('gwToe',(-.188+i*.0137,.054,.728),(-.188+i*.0137,.086,.723),.003,7,detail=2)
    mesh('gwPewter',[(.004,.026,.728),(.036,.026,.728),(.063,.104,.732),(-.023,.104,.732)],[(0,1,2,3)],detail=2)
    box('gwToe',.147,.048,.728,.097,.044,.016,bevel=.004,detail=2)
    for k in range(19):
        x=.105+k*.0046
        box('gwFoam',x,.092,.725,.004,.046,.014,detail=2)


def _tray(on):
    # Nominal 720 x 570 x 70 mm pine tray; table feet stop at the underside.
    for s in (-1,1):
        for t in (-1,1):
            x,y=s*.297,t*.219
            box('gwPine',x,y,.339,.047,.047,.678,bevel=.003,detail=1)
            box('gwToe',x,y,.014,.049,.049,.028,bevel=.003,detail=2)
        box('gwToe',s*.296,0,.614,.041,.409,.090,detail=1)
        box('gwPine',0,s*.219,.614,.571,.028,.087,detail=1)
        box('gwPine',0,s*.276,.715,.72,.018,.07,bevel=.0019,detail=1)
        box('gwPine',s*.351,0,.715,.018,.534,.07,bevel=.0019,detail=1)
        box('gwSkies',0,s*.266,.719,.683,.0025,.052,detail=1)
        box('gwSkies',s*.341,0,.719,.0025,.534,.052,detail=1)
        for t in (-1,1):
            cyl('gwTin',s*.343,t*.285,.715,.004,.003,8,rx=_R,detail=3)
    box('gwPine',0,0,.682,.706,.557,.013,bevel=.002,detail=1)
    box('gwToe',0,0,.668,.68,.527,.023,bevel=.003,detail=1)
    box('collision',0,0,.375,.720,.570,.750,solid=True)
    if on:_landscape()
    else:
        box('gwDust',0,0,.704,.682,.533,.032,detail=1)
        _tools()


def _stool(x,y):
    with at(x,y,0):
        for u in (-.156,.156):
            for v in (-.137,.137):
                rod('gwToe',(u,v,.012),(u*.73,v*.73,.386),.017,9,r2=.023,detail=1)
        cyl('gwPine',0,0,.383,.211,.042,24,bevel=.006,detail=1)
        cyl('gwSage',0,0,.420,.210,.058,28,bevel=.012,detail=1)
        cyl('collision',0,0,.2245,.212,.449,18,solid=True)


def _wall_art(i=0):
    # Layered paper landscape. The subject repeats on the small idle displays.
    box('gwToe',0,.0,.0,1.531,.052,.931,bevel=.005,detail=1)
    box('gwPaper',0,-.029,0,1.489,.012,.889,detail=1)
    box('gwFoam',0,-.038,0,1.306,.009,.693,detail=2)
    cyl('gwClay',.322 if i else -.251,-.047,.138,.109,.005,28,rx=_R,detail=2)
    for j,c in enumerate(('gwSage','gwLake','gwIsland')):
        vs=[];fs=[]
        for k in range(32):
            x=-.652+k*1.304/31
            z=.039-.098*j+.062*sin(x*7.83-.73*j+i)+.018*cos(x*16+1.51*j)
            y=-.054-.003*j
            vs.extend([(x,y,-.345),(x,y,z)])
            if k:fs.append((2*k-2,2*k,2*k+1,2*k-1))
        mesh(c,vs,fs,detail=2)


def _drape(width=.76):
    vs=[];fs=[]
    for i in range(49):
        u=i/48
        for v in (0,.35,.72,1):
            vs.append(((u-.5)*width*(.95+.05*v),(.027+v*.021)*cos(13*pi*u)+.009*sin(8.3*u),3.527-v*(3.41+.024*cos(4*pi*u))))
        if i:
            for j in range(3):
                k=4*(i-1)+j;fs.append((k,k+1,k+5,k+4))
    mesh('gwCloth',vs,fs,smooth=True,detail=1)
    box('gwPewter',0,0,3.568,width+.036,.041,.048,detail=2)


def _common(width):
    # Local room axes: entry at y=0, full-height rear windows at y=9.80.
    box('gwPewter',0,9.438,3.571,width-.385,.034,.044,detail=1)
    for x in (-width*.5+.731,-.321,width*.5-.841):
        with at(x,9.44,0):_drape(.922)


def _sandplay():
    _common(8.242)
    with at(-4.089,5.577,0,_R):
        box('gwMint',0,0,1.363,5.236,.041,2.726,detail=1)
        for j in range(4):
            with at((j-1.5)*.814,-.189,0):_shelf(j)
        text3d('沙  盘  室',0,-.029,2.175,1.275,.217,'gwIsland',font='bold',depth=.009,detail=1)
        for s in (-1,1):
            box('gwIsland',s*1.261,-.027,2.17,.789,.011,.013,detail=2)
        for t in range(3):
            x=t-1
            rod('gwPewter',(x,-.026,2.572),(x,-.309,2.592),.013,9,detail=2)
            box('gwPewter',x,-.307,2.575,.918,.075,.068,bevel=.005,detail=1)
            box('gwAmber',x,-.308,2.541,.905,.061,.008,detail=2)
    box('gwRug',-1.839,4.923,.005,2.856,3.644,.01,bevel=.004,detail=1)
    for u in (-3.21,-.469):box('gwPaper',u,4.923,.011,.009,3.57,.002,detail=2)
    with at(-1.927,4.558,.010):_tray(True)
    with at(1.903,5.736,0,-.149):_tray(False)
    for x,y in ((-1.96,3.796),(-1.96,5.37),(1.81,4.951),(2.053,6.504)):
        _stool(x,y)
    # A low table, paired sofas and the storage area stay outside the entry lane.
    inst('rc_sofa2',-1.93,8.648,0,pi,detail=1)
    inst('rc_sofa',.45,8.648,0,pi,detail=1)
    with at(-.847,7.635,0):
        box('gwPine',0,0,.412,1.442,.573,.048,bevel=.008,detail=1)
        for dx in (-.593,.593):
            box('gwToe',dx,0,.194,.085,.468,.388,detail=1)
        box('collision',0,0,.218,1.442,.573,.436,solid=True)
        inst('rc_book',-.162,.031,.446,.132,scale=.81,detail=2)
    for i in range(3):
        inst('rc_stack'+str(i),3.655,3.462+i*1.215,0,-_R,detail=1)
    with at(3.996,7.868,1.834,-_R):_wall_art()
    for x,y in ((-3.497,8.629),(-3.36,1.133),(3.527,8.724),(3.391,1.201)):
        inst('rc_plant',x,y,0,detail=1)
    inst('rc_ac',-3.883,1.923,2.916,_R,detail=1)
    inst('rc_clock',4.025,3.488,2.608,-_R,detail=2)



def _rounded(c,x,y,z,w,d,h,rx=0,shape=.46,n=24,layers=10,detail=1):
    # Signed-power ellipsoids give broad faces and a continuous upholstered
    # radius. The poles are single vertices to keep the normals well defined.
    def orient(a,b,t):return (x+a,y+b*cos(rx)-t*sin(rx),z+b*sin(rx)+t*cos(rx))
    def power(a):return math.copysign(abs(a)**shape,a) if abs(a)>1e-9 else 0.
    vs=[orient(0,0,-h*.5)]
    fs=[]
    for k in range(1,layers):
        a=pi*k/layers-_R
        r=power(cos(a))
        for j in range(n):
            t=j*2*pi/n
            vs.append(orient(w*.5*r*power(cos(t)),d*.5*r*power(sin(t)),h*.5*power(sin(a))))
    top=len(vs)
    vs.append(orient(0,0,h*.5))
    for j in range(n):
        i=1+j;m=1+(j+1)%n
        fs.append((0,m,i))
        for k in range(layers-2):
            a=i+k*n;b=m+k*n
            fs.append((a,b,b+n,a+n))
        fs.append((top,i+n*(layers-2),m+n*(layers-2)))
    mesh(c,vs,fs,smooth=True,detail=detail)


def _monitor(resting):
    # A 15-inch 16:9 idle panel on a chromed two-link arm, facing the sitter.
    y,z=(.627,.939) if resting else (.536,1.132)
    x=-.328
    a=(-.421,.214,.394);b=(-.484,.372,z-.117);c=(-.462,y+.059,z-.018)
    for start,end in ((a,b),(b,c)):
        rod('gwPewter',start,end,.013,10,detail=1)
        rod('alu',start,lerp(start,end,.521),.019,10,detail=2)
    for p in (a,b,c):ball('gwSeal',*p,.027,n=9,detail=2)
    path('gwSeal',[(a[0]+.006,a[1]-.024,a[2]),(-.47,.27,.543),(b[0],b[1]+.035,b[2]-.032),c],.0042,6,detail=2)
    with at(x,y,z,.408):
        box('gwSeal',0,0,0,.354,.034,.217,bevel=.008,detail=1)
        box('gwOcean',0,-.0175,0,.332,.004,.187,bevel=.002,detail=2)
        box('gwPewter',0,.019,0,.257,.019,.137,bevel=.009,detail=2)
        for j in range(8):
            box('gwInk',(j-3.5)*.013,.029,.04,.007,.002,.027,detail=3)
        for dx in (-.11,.11):
            for dz in (-.046,.046):cyl('gwSeal',dx,.029,dz,.004,.003,8,rx=_R,detail=3)
        # The badge states the idle condition. The device has no audio source.
        text3d('待机',0,-.0204,.004,.079,.034,'gwPaper',font='sans',depth=.001,detail=2)
        cyl('gwKey',.144,-.018,-.101,.0022,.003,8,rx=_R,detail=3)
        rod('gwPewter',(-.058,.033,0),(-.108,.033,0),.013,8,detail=1)
    rod('gwSeal',c,(x-.022,y+.018,z),.018,8,detail=2)


def _control():
    with at(.341,.146,.661,-.11):
        _rounded('gwSeal',0,0,0,.068,.151,.025,.0,.39,16,6,2)
        box('gwLake',0,.034,.012,.047,.049,.004,bevel=.002,detail=2)
        box('gwOcean',0,.034,.014,.038,.028,.002,detail=3)
        for i in range(3):
            for j in range(2):
                cyl('gwClay' if i+j==3 else 'gwPaper',-.014+.028*j,-.051+.022*i,.013,.007,.005,10,detail=2)
        path('gwSeal',[(.002,.072,-.002),(.009,.137,-.01),(.061,.181,-.044),
             (.099,.212,-.112),(.105,.208,-.174),(.084,.159,-.223),(.071,.091,-.268)],.0034,6,detail=2)


def _recliner(laid):
    # Folded and extended variants share the seat, side shell and armrests.
    _rounded('gwSeal',0,0,.114,.657,.708,.145,shape=.36,n=18,layers=8)
    _rounded('gwBack',0,-.021,.237,.734,.812,.224,shape=.37,n=18,layers=8)
    _rounded('gwShell',0,.034,.378,.582,.609,.177,.052,.396)
    # Rear cushion and padded lumbar and shoulder bolsters pivot as a unit.
    a=1.023 if laid else .253
    h=.709 if laid else .698
    def mount(d,t):
        return (-.261+d*cos(a)-t*sin(a),.425+d*sin(a)+t*cos(a))
    for m,x,b,u,w,d,l,s in [
      ('gwBack',0,-.037,h*.45,.724,.169,h,.452),
      ('gwShell',0,.024,h*.475,.677,.184,h,.477),
      ('gwIvory',0,.103,h*.752,.534,.123,.272,.546),
      ('gwIvory',0,.102,h*.397,.495,.116,.207,.547),
      ('gwIvory',0,.105,h*.154,.499,.153,.174,.534)]:
        y,z=mount(b,u);_rounded(m,x,y,z,w,d,l,a,s)
    for side in (-1,1):
        y,z=mount(.069,h*.503)
        _rounded('gwShell',side*.273,y,z,.151,.162,h*.746,a,.649,16,8)
        x=side*.344
        _rounded('gwBack',x,-.026,.349,.168,.903,.476,.022,.412,18,8)
        _rounded('gwShell',x,.047,.449,.173,.968,.338,-.037,.48)
        _rounded('gwIvory',x,.049,.557,.171,.957,.193,-.029,.525)
        # Topstitched outer seam and inset side hinge.
        path('gwBack',[(x+side*.081,.382,.509),(x+side*.087,.266,.515),(x+side*.087,-.187,.53),
             (x+side*.082,-.33,.53),(x+side*.071,-.394,.504)],.0022,6,detail=2)
        cyl('gwPewter',side*.426,-.269,.329,.046,.02,14,ry=_R,detail=2)
        cyl('alu',side*.438,-.269,.329,.025,.008,14,ry=_R,detail=2)
        for u in (-.28,.28):
            cyl('gwSeal',side*.269,u,.037,.031,.074,10,detail=1)
    # Calf support unfolds from below the seat. A separate padded foot roll
    # and the hinged metal links remain visible between the two cushions.
    a=1.35 if laid else .16
    ll=.495 if laid else .31
    y=.337+ll*.5*sin(a);z=.405-ll*.5*cos(a)
    for s in (-1,1):
        rod('gwPewter',(s*.187,.182,.233),(s*.187,y-.047,z-.037),.012,8,detail=2)
        rod('gwSeal',(s*.187,.275,.129),(s*.187,y-.034,z-.045),.016,8,detail=2)
    _rounded('gwBack',0,y-.048*cos(a),z-.048*sin(a),.512,.104,ll,a,.372,20,8)
    _rounded('gwShell',0,y+.019*cos(a),z+.019*sin(a),.538,.129,ll,a,.414,20,8)
    for s in (-1,1):
        _rounded('gwIvory',s*.123,y+.062*cos(a),z+.062*sin(a),.229,.101,ll*.84,a,.552,16,8)
    _monitor(laid)
    _control()
    if laid:
        box('collision',0,-.208,.412,.86,1.271,.824,solid=True)
        box('collision',0,.612,.229,.545,.447,.458,solid=True)
    else:box('collision',0,.006,.50,.86,1.05,1.00,solid=True)


def _soft_seats():
    with proto('gwFolded'):_recliner(False)
    with proto('gwReclined'):_recliner(True)


def _eyemask(y,angle):
    with at(0,y,.011,angle):
        for s in (-1,1):
            ball('gwInk',.042*s,0,0,.052,sy=.036,sz=.009,n=12,detail=2)
            ball('gwPewter',.042*s,0,.003,.048,sy=.031,sz=.008,n=12,detail=2)
        box('gwInk',0,.012,0,.06,.028,.009,bevel=.004,detail=2)
        path('gwInk',[(-.085,0,0),(-.118,.037,-.005),(-.086,.068,-.006),(.06,.059,-.006),(.102,.032,-.005),(.088,.0,0)],.003,6,detail=2)


def _floor_lamp():
    cyl('gwPewter',0,0,.018,.182,.036,24,bevel=.003,detail=1)
    cyl('gwTin',0,0,.744,.013,1.447,12,detail=1)
    cyl('gwAmber',0,0,1.41,.157,.292,32,r2=.124,detail=1)
    for z,r in ((1.263,.16),(1.555,.125)):
        cyl('gwTin',0,0,z,r,.006,28,detail=2)
    for i in range(18):
        a=i*2*pi/18
        rod('gwFoam',(.158*cos(a),.158*sin(a),1.263),(.124*cos(a),.124*sin(a),1.555),.0022,5,detail=2)
    cyl('collision',0,0,.753,.134,1.506,12,solid=True)


def _quiet():
    _common(8.158)
    # Window screening and a clear route from the original door into the room.
    for y in (1.359,4.161,6.707,8.704):
        with at(3.78,y,0,-_R):_drape(.786)
    box('gwSage',0,5.521,.004,5.674,4.146,.008,bevel=.004,detail=1)
    for x in (-2.766,2.766):
        box('gwCloth',x,5.521,.0088,.028,4.058,.0016,detail=2)
    for y in (3.506,7.534):
        box('gwCloth',0,y,.0088,5.556,.028,.0016,detail=2)
    for i,(x,y,t) in enumerate([(-1.249,5.369,pi+.181),(1.234,5.92,pi-.144)]):
        with at(x,y,.008,t):
            inst(('gwFolded','gwReclined')[i],0,0,0,detail=1)
            interact('seat',0,-.042-.261*i,1.185-.237*i,yaw=.21)
    with at(-.033,5.618,.008):
        cyl('gwPine',0,0,.535,.343,.056,32,bevel=.005,detail=1)
        cyl('gwPewter',0,0,.254,.044,.508,14,detail=1)
        cyl('gwToe',0,0,.022,.253,.044,26,bevel=.006,detail=1)
        cyl('collision',0,0,.2815,.343,.563,18,solid=True)
        with at(-.141,-.069,.563):_eyemask(0,.153)
        with at(.127,-.022,.563):_eyemask(0,-.412)
        box('gwCloth',.018,.175,.612,.214,.104,.098,bevel=.009,detail=2)
        box('gwPaper',.018,.175,.661,.116,.016,.011,detail=2)
    for x in (-2.225,2.216):
        with at(x,6.827,.008):_floor_lamp()
    # A self-standing acoustic divider leaves both window edges open.
    with at(.056,8.669,0):
        box('gwToe',0,0,1.119,3.156,.114,2.238,solid=True,detail=1,bevel=.008)
        box('gwSpruce',0,-.069,1.142,2.629,.043,2.08,bevel=.005,detail=1)
        for s in (-1,1):
            box('gwToe',1.391*s,0,.041,.215,.632,.082,bevel=.004,detail=1)
            for j in range(5):
                box('gwPine',s*(1.335+j*.052),-.07,1.142,.027,.083,2.08,detail=2)
        text3d('音 乐 放 松 室',0,-.102,1.894,1.468,.199,'gwPaper',font='bold',depth=.007,detail=1)
        with at(0,-.127,1.169):_wall_art(1)
        box('gwPine',0,-.251,.298,2.412,.385,.596,bevel=.008,solid=True,detail=1)
        for j in range(4):
            u=-.896+.597*j
            box('gwToe',u,-.446,.296,.591,.013,.568,bevel=.004,detail=2)
            box('gwPine',u,-.454,.292,.588,.012,.555,bevel=.002,detail=2)
            box('gwTin',u,-.468,.477,.174,.032,.018,bevel=.003,detail=2)
    for x,y in ((-2.173,8.306),(2.553,8.12),(-3.392,1.243),(3.347,1.235)):
        inst('rc_plant',x,y,0,detail=1)
    inst('rc_ac',-3.857,2.07,2.956,_R,detail=1)
    # Fabric wall panels with light oak battens, instead of a bare party wall.
    with at(-3.966,5.711,0,_R):
        for j in range(7):
            x=(j-3)*.714
            box(('gwCloth','gwSage','gwCloth','gwMint')[j%4],x,0,1.649,.694,.064,2.172,bevel=.006,detail=1)
            for s in (-1,1):box('gwPine',x+s*.348,-.028,1.65,.016,.033,2.187,detail=2)
        with at(0,-.065,1.74):_wall_art()
    inst('rc_sofa2',-3.328,4.182,0,-_R,detail=1)
    inst('rc_sofa',-3.328,6.317,0,-_R,detail=1)


def upstairs(panel_grid):
    # Called inside the local transform at the student centre on floor two.
    for a,b,fn in [(4.60,12.842,_sandplay),(12.842,21.,_quiet)]:
        panel_grid(a+1.215,1.814,b-1.275,7.946,4.38,2,3,power=205)
        with at((a+b)*.5,0,4.38):
            fn()


def add_views():
    with at(-6.279,294.20,4.38):
        view('sandplay','沙盘室',(-.814,3.750,1.62),(-1.914,4.550,.834),fov=61.5,
             area='学生成长中心 · 二层',note='《中国教师报》提到沙盘室。木盘和陈列柜参照河南同类高中的器材尺寸，村落、水道与房间布局为示意。')
    with at(1.921,294.20,4.38):
        view('relax','音乐放松室',(-.274,2.210,1.62),(.021,5.62,.688),fov=70.6,
             area='学生成长中心 · 二层',note='房间名称见校访报道。米白躺椅和小屏按同类高中设备尺寸补建，可选择座位坐下。这里保留室内环境声。')

