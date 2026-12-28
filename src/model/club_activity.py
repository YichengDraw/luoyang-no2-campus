"""Additional details from the school's 960 × 540 reading-club photograph.
The source is the school account's activity cover, filed as newbaike_03.jpg.
The plaque art, vase motifs and display titles below are original illustrations.
"""
from geom import *
Q=pi/2
TAU=2*pi
spines=['#29455f','#2b5566','#577b98','#638375','#81a08d','#ebeadc','#ded6bf',
        '#dfc79d','#da997a','#923526','#a69b9c','#89b6c4','#4b6c9a','#b28072']
leaves=['#496731','#608541','#759644','#94aa54','#527531','#88a047']

def _leaf(base,theta,length,width,dz,curve,col,detail=1):
    # Cambered midrib and a tapered tip. Each blade catches the window
    # differently even when several leaves are part of the same shoot.
    s,c=sin(theta),cos(theta)
    vs=[]
    for t in (0,.22,.51,.79,1):
        w=(sin(pi*t)**.68+.008)*width
        drop=t*dz+sin(pi*t)*curve
        for sign in (-1,0,1):
            vs.append(add(base,(length*t*c-sign*w*s,length*t*s+sign*w*c,
                                drop-.36*w*abs(sign))))
    mesh(col,vs,[(i,i+3,i+4,i+1) for i in range(12) if i%3<2],
         smooth=True,detail=detail)

def _houseplant():
    cyl('rcTerracotta',0,0,.035,.043,.068,16,r2=.064,detail=1)
    cyl('rcTerracotta',0,0,.071,.069,.013,18,detail=1)
    cyl('dirt',0,0,.078,.062,.005,16,detail=2)
    rnd=random.Random(739)
    for j in range(12):
        a=j*2.399
        r=rnd.uniform(.024,.089)
        z=rnd.uniform(.11,.208)
        p=(r*cos(a),r*sin(a),z)
        rod('#6b7937',(0,0,.076),p,.0019,5,detail=2)
        for k in range(3):
            u=a+1.53*(k-1)
            _leaf(p,u,rnd.uniform(.048,.078),.026,rnd.uniform(-.04,.046),.023,
                  rnd.choice(leaves),1 if k==1 else 2)

def _vine(x,y,z,theta,drops=14):
    rnd=random.Random(620+drops)
    a,b=cos(theta),sin(theta)
    u=[]
    for j in range(drops):
        d=.019*sin(.81*j)
        q=add((x,y,z),(a*d,b*d,-.041*j))
        u.append(q)
        _leaf(q,theta+pi*(j%2)+rnd.uniform(-.36,.36),.069,.031,
              rnd.uniform(-.043,-.022),.012,rnd.choice(leaves),2)
    path('#586734',u,.0022,6,detail=2)

def _fan():
    # Paper round fan on a small folding easel on the upper shelf.
    for s in (-1,1):
        rod('rcOak',(s*.094,-.055,.004),(s*.028,.018,.205),.006,6,detail=2)
        rod('rcOak',(s*.094,-.055,.004),(s*.081,.083,.004),.005,6,detail=2)
        rod('rcOak',(s*.081,.083,.004),(0,.004,.177),.005,6,detail=2)
    rod('rcMaple',(0,-.027,.048),(0,-.014,.216),.0075,8,detail=1)
    cyl('rcFanPaper',0,0,.219,.128,.009,36,rx=Q-.107,detail=1)
    rim=[(.129*cos(t),.0136*sin(t),.219+.128*sin(t)) for t in lin(0,TAU,43)]
    path('rcOchre',rim,.0024,5,detail=2)
    # Tiny flowering stem, leaves and a vermilion seal.
    path('#734d35',[(-.083,-.019,.144),(-.023,-.012,.203),(.062,-.006,.265)],.002,5,detail=2)
    for i in range(5):
        x=-.074+.029*i;z=.168+.022*i
        ball('#6f9347',x,.107*(z-.219)-.011,z,.018,sy=.002,sz=.008,n=7,ry=(-1)**i*.51,detail=2)
        if i%2:ball('#c25449',x+.021,.107*(z-.219)-.011,z+.018,.009,sy=.003,sz=.006,n=6,detail=2)
    box('#a43720',.057,-.013,.165,.018,.001,.023,detail=2)

def _violets():
    cyl('rcFanPaper',0,0,.058,.067,.116,22,r2=.112,detail=1)
    cyl('rcFanPaper',0,0,.152,.112,.072,22,r2=.051,detail=1)
    cyl('rcOchre',0,0,.188,.057,.009,24,detail=1)
    for k in range(5):
        with at(0,0,0,TAU*k/5):
            for j in range(5):
                a=j*TAU/5
                ball('#71918d',.015*sin(a),-.109,.112+.013*cos(a),.010,
                     sy=.005,sz=.011,n=6,detail=2)
    rnd=random.Random(419)
    for j in range(8):
        a=2.399*j
        r=.014+.104*sqrt(j/8)
        p=(r*cos(a),r*sin(a),.351-.061*j/8)
        rod('#546f38',(0,0,.184),p,.004,6,detail=2)
        _leaf(lerp((0,0,.181),p,.465),a,.104,.035,.023,.032,rnd.choice(leaves),2)
        ball('#746094',*p,.064,n=9,sy=.053,sz=.059,detail=1)
        for i in range(11):
            theta=2.4*i;h=1.67*(i+.35)/11-.68
            q=add(p,(.059*cos(theta)*cos(h),.054*sin(theta)*cos(h),.055*sin(h)))
            c=rnd.choice(['#785e9b','#b29dc9','#a79ac6','#644e95','#9983b7'])
            for k in range(3):
                phi=k*TAU/3
                center=add(q,(.009*cos(phi),.006*sin(phi),.009*sin(phi)))
                ball(c,*center,.013,sy=.010,sz=.011,n=5,detail=2)
            ball('#e2ceca',*add(q,(0,-.008,.004)),.005,n=5,detail=3)

def _books(x0,x1,z,code,height=.275):
    """Irregular book runs with cloth-bound spines and shelf labels."""
    rnd=random.Random(461+code)
    x=x0
    while x<x1-.018:
        w=min(rnd.uniform(.023,.048),x1-x)
        c=spines[rnd.randrange(len(spines))]
        h=height*rnd.uniform(.794,1.09)
        y=rnd.uniform(.049,.103)
        size=rnd.uniform(.146,.209)
        xmid=x+w/2
        box(c,xmid,y+size/2,z+h/2,w-.0009,size,h,bevel=.0015,detail=1)
        box('rcFanPaper',xmid,y+.531*size,z+h+.00015,w-.005,.875*size,.00052,detail=2)
        ink='rcClubInk' if c in spines[4:9] else 'rcPlacard'
        if rnd.random()<.77:
            box('rcPlacard',xmid,y-.0012,z+.042,w-.006,.002,.025,detail=2)
            box('rcClubInk',xmid,y-.0024,z+.044,(w-.006)*.64,.001,.003,detail=3)
        for j in range(rnd.randrange(2,5)):
            box(ink,xmid,y-.0011,z+.82*h-.014*j,w*.43,.002,.009,detail=2)
        if rnd.random()<.5:
            for t in (.07,.91):box('rcOchre',xmid,y-.001,z+h*t,.89*w,.0018,.003,detail=2)
        x+=w


def _upright(title,color,icon=True):
    # Covers are new designs, including the wording on the lavender easel.
    for s in (-1,1):
        rod('rcOak',(s*.056,-.033,.005),(s*.026,.039,.185),.0048,6,detail=2)
        rod('rcOak',(s*.056,.091,.005),(s*.026,.039,.185),.0048,6,detail=2)
    box(color,0,.013,.123,.184,.021,.240,rx=-.191,bevel=.003,detail=1)
    box('rcFanPaper',0,.03,.125,.178,.019,.231,rx=-.191,detail=2)
    ink='rcClubInk' if color=='rcBookLilac' else 'rcPlacard'
    text3d(title,0,.004,.167,.157,.031,ink,rx=-.191,depth=.001,font='bold',detail=2)
    if icon:
        cyl('rcOchre',0,-.011,.091,.032,.002,16,rx=Q-.191,detail=2)
        for j in (-1,1):box(ink,j*.013,-.015,.087,.023,.003,.029,rx=-.191,rz=.146*j,detail=2)

def bay(row,j,u,v,z):
    # The visible end of the shelf features books in blocks, display cards,
    # a desk fan ornament and a vase of purple flowers instead of uniform runs.
    if j<4 or row<2:return False
    code=row*8+j
    a,b=u+.031,v-.031
    if row==4:
        if j==4:
            with at(u+.777,.148,z,-.47):_fan()
            inst('clubPlant',u+.872,.085,z,scale=.607,detail=1)
        if j==6:
            with at(a+.106,.124,z,-.547):_upright('美学','rcClubBlue')
            _books(a+.293,b-.053,z,code,.288)
    elif row==3:
        if j==4:
            _books(a,b-.104,z,code,.318)
        if j==5:
            with at(a+.114,.139,z,-.66):_upright('随笔','rcClubBlue')
            _books(a+.264,b-.091,z,code,.279)
        if j==6:
            cyl('rcFanPaper',a+.080,.153,z+.059,.064,.118,14,r2=.041,detail=2)
            cyl('rcFanPaper',a+.080,.153,z+.142,.041,.046,14,r2=.023,detail=2)
            _books(a+.225,b,z,code,.277)
        if j==7:
            _books(a,b-.219,z,code,.248)
    else:
        if j==4:
            _books(a+.148,b-.261,z,code,.326)
        elif j==5:
            inst('clubViolets',a+.399,.157,z,scale=1.024,detail=1)
            box('rcPlacard',b-.085,.123,z+.052,.148,.131,.101,bevel=.004,detail=1)
            box('rcFanPaper',b-.085,.123,z+.108,.156,.133,.014,detail=2)
        else:
            box('rcClubWood',(u+v)*.5,.17,z+.288,v-u-.024,.345,.025,detail=1)
            _books(a,b-(.37 if j==6 else .177),z,code,.237)
            if j==6:
                with at(a+.452,.141,z+.301,-.56):_upright('天文','rcClubSky')
                _books(a+.625,b-.044,z+.301,code,.298)
            else:
                _books(a,a+.202,z+.301,code,.293)
                with at(b-.142,.111,z+.301,-.614):_upright('好书推荐','rcBookLilac',False)
    return True

def window_rack():
    # Counter-local X runs away from the viewer, +Y into the room.
    # Shallow sorting trays, upright periodicals and a trailing houseplant.
    with at(6.440,.417,.775,-Q):
        for q in [-1,1]:
            box('rcMaple',q*.265,0,.235,.024,.584,.47,bevel=.004,detail=1)
        box('rcBirch',0,.278,.235,.524,.027,.47,detail=1)
        for j in range(4):
            z=.011+.144*j
            box('rcClubWood',0,-.011,z,.526,.565,.021,bevel=.003,detail=1)
            box('rcMaple',0,-.302,z+.013,.511,.021,.041,bevel=.002,detail=1)
            if j==3:continue
            for k in range(3):
                box(('rcClubSky','rcPlacard','rcBookLilac','rcClubWood')[(j+k)%4],
                    -.016,-.034,z+.023+k*.024,.418,.450,.023,rz=(-1)**k*.021*(1+j),detail=2)
                box('rcFanPaper',-.016,-.247,z+.023+k*.024,.388,.033,.017,detail=2)
        box('rcBirch',0,0,.459,.591,.628,.038,bevel=.004,detail=1)
        # One terracotta pot with broad leaves, a smaller white bud vase.
        inst('clubPlant',-.162,.072,.479,scale=1.142,detail=1)
        _vine(-.193,-.296,.515,pi-.48,10)
        path('#607b36',[(-.165,.072,.566),(-.168,-.112,.609),(-.193,-.296,.515)],.003,6,detail=2)
        cyl('rcPale',.129,-.114,.530,.042,.103,16,r2=.065,detail=1)
        cyl('rcPale',.129,-.114,.604,.065,.048,16,r2=.028,detail=1)
        cyl('rcPale',.129,-.114,.644,.026,.041,16,detail=2)
    # Green and ivory information card, recreated from the window outline.
    with at(5.744,.184,1.619,-2.086):
        for u in (-.107,.107):
            rod('rcCloud',(u,.0,.230),(u,.0,.781),.0026,5,detail=2)
        box('rcFanPaper',0,0,0,.304,.016,.474,bevel=.004,detail=1)
        box('rcJade',0,-.009,.171,.300,.007,.128,detail=1)
        text3d('读书会',0,-.014,.169,.178,.044,'rcPlacard',font='bold',depth=.001,detail=2)
        box('rcClubBlue',-.032,-.013,-.080,.108,.004,.131,detail=2)
        for j in range(3):box('rcClubInk',0,-.010,.065-.02*j,.188-j*.022,.003,.006,detail=2)
        for j in range(5):box('rcClubInk',.078,-.010,-.035-.022*j,.064,.003,.006,detail=2)
    # Two little vases and their pruned stems on the clear portion of the ledge.
    with at(5.379,.512,.777):
        cyl('rcClubInk',0,0,.061,.042,.122,18,r2=.057,detail=1)
        cyl('rcClubInk',0,0,.141,.057,.041,18,r2=.022,detail=1)
        for j in range(6):
            t=2.399*j;p=(.067*cos(t),.087*sin(t),.302+.026*cos(t))
            rod('#566d37',(0,0,.160),p,.0026,6,detail=2)
            _leaf(p,t,.108,.025,-.006,.023,leaves[j],2)
            for k in range(3):
                ball('#8868ad',*add(p,(.011*cos(k*2.09),.011*sin(k*2.09),.031)),.011,n=6,detail=2)
    _vine(6.623,.112,2.38,.743,13)

def _palm():
    # Narrow fan of dark, drooping leaves to the left of the lecture screen.
    cyl('ceramic',0,0,.263,.178,.514,22,r2=.288,solid=True,detail=1)
    cyl('rcStone',0,0,.527,.297,.033,24,detail=1)
    cyl('dirt',0,0,.545,.277,.012,24,detail=1)
    rng=random.Random(419)
    for j in range(4):
        t=j*2.3999
        p=(.108*cos(t),.080*sin(t),1.426+.100*sin(t))
        rod('#675338',(.032*cos(t),.032*sin(t),.491),p,.031,9,r2=.015,detail=1)
        for k in range(14):
            a=k*2.4+t
            _leaf(p,a,rng.uniform(.24,.505),rng.uniform(.018,.035),
                  rng.uniform(-.175,.47),rng.uniform(.079,.21),rng.choice(leaves[:4]),1)


def _scarlet_books():
    # Staggered crimson presentation folders on the slatted screen's end.
    for i,x in enumerate((-.106,.061)):
        with at(x,(-.071,.018)[i],0,-.21+.33*i):
            h=(.289,.429)[i]
            box('rcScarlet',0,.016,h*.5,.238,.033,h,bevel=.004,detail=1)
            box('rcOchre',0,-.002,h*.50,.211,.003,h-.027,detail=2)
            box('rcCinnabar',0,-.004,h*.50,.197,.003,h-.039,detail=2)
            for k in range(8):
                a=k*pi/4
                ball('rcOchre',.034*cos(a),-.008,.622*h+.034*sin(a),
                     .024,sy=.002,sz=.008,n=7,ry=-a,detail=2)
            cyl('rcFanPaper',0,-.009,.622*h,.014,.003,12,rx=Q,detail=2)
            box('rcOchre',0,-.008,.216*h,.115,.003,.004,detail=2)
            for k in (-1,1):
                rod('rcScarlet',(k*.089,.036,h*.48),(k*.089,.10,.0),.007,6,detail=2)

def _rear_case():
    # Visible between the left-hand pier and the slatted screen in the source.
    # Leave the full swing of both glass leaves clear.
    with at(-4.500,13.293,0):
        box('rcClubWood',0,0,.754,1.158,.476,1.507,solid=True,bevel=.009,detail=1)
        box('rcOak',0,0,1.525,1.179,.504,.042,detail=1)
        for i in (-1,1):
            x=i*.279
            box('rcDeskEdge',x,-.249,.749,.545,.021,1.430,detail=1)
            box('rcClubWood',x,-.261,.751,.516,.012,1.397,bevel=.004,detail=1)
            box('brass',i*.053,-.279,1.061,.013,.018,.157,detail=2)
        box('rcClubInk',.023,.114,1.869,.941,.083,.643,bevel=.009,detail=1)
        for k in range(3):
            x=.227*k-.174
            box(('rcOchre','rcScarlet','rcJade')[k],x,.067,2.102,.121,.026,.255,detail=1)
            z=1.923+.081*cos(k)
            c=('rcScarlet','rcCinnabar','rcOchre')[k]
            for j in range(7):
                a=TAU*j/7
                ball(c,x+.099*cos(a),.037,z+.099*sin(a),.069,sy=.018,sz=.043,
                     n=9,ry=-a,detail=1)
            cyl('rcOchre',x,.025,z,.057,.031,18,rx=Q,detail=1)
            cyl('rcCinnabar',x,.004,z,.041,.021,16,rx=Q,detail=2)
            for j in (-1,0,1):
                u=x+.022*j
                rod('rcScarlet',(u,.019,z-.076),(u,.019,z-.202+.025*abs(j)),.005,5,detail=2)
        with at(.229,-.087,1.546,.16):_scarlet_books()
    # Second group sits on a wall-bracketed ledge at the left edge of the slats.
    # This keeps the gap from the glass door to the lounge fully walkable.
    with at(-2.012,10.473,0):
        box('rcOak',0,0,1.529,.443,.321,.038,solid=True,detail=1)
        for x in (-.158,.158):
            box('rcClubWood',x,.151,1.37,.042,.041,.307,detail=1)
            beam('rcClubWood',(x,.143,1.236),(x,-.133,1.504),.028,.025,detail=2)
        with at(.012,-.023,1.548,.04):_scarlet_books()

def scene():
    _rear_case()
    with at(-1.643,9.91,0):_palm()
    # Part of a folded hand fan is visible just above the last cabinet.
    with at(-2.981,7.156,2.591,-.128):
        pts=[(0,0,0)]
        line=lin(.122,pi-.122,24)
        for j,t in enumerate(line):
            pts.append((.231*cos(t),(-1)**j*.012,.194*sin(t)))
        mesh('rcFanPaper',pts,[(0,j+1,j+2) for j in range(len(line)-1)],detail=2)
        for p in pts[1::2]:rod('rcMaple',(0,0,0),p,.0029,5,detail=2)
        box('rcClubWood',0,.021,.015,.207,.084,.031,detail=2)

def prepare():
    for name,c,rough in [
        ('rcFanPaper','e6ddbd',.8),('rcOchre','c69b53',.42),('rcScarlet','a01b25',.53),
        ('rcCinnabar','bf2820',.65),('rcClubBlue','14395d',.57),('rcClubSky','396f9a',.54),
        ('rcClubInk','242925',.41),('rcTerracotta','ab6948',.82),('rcBookLilac','b297b5',.71)]:
        mat(name,c,rough)
    with proto('clubPlant'):_houseplant()
    with proto('clubViolets'):_violets()

