"""Luoyang No. 2 High School — running track, grandstands, ball courts.

Local scene frame faces into the campus from the north gate. Geometry is an
interpretation of the school map, architectural view and post-opening photos.
Dimensions of the markings are standard sport dimensions, not a field survey.
"""
from geom import *

R = 36.5
A = 84.39/2
L = 1.22
OUTER = R+8*L
DECK = .045
TURF = .049
PAINT = .0515
LANE_INK = DECK+.002


def _palette():
    for name, colour, rough, kind, scale in (
        ('track','376F9D',.88,'rubber',1.75),
        ('track_b','366C99',.89,'rubber',1.75),
        ('track_c','3B739F',.87,'rubber',1.75),
        ('track_edge','4198BE',.88,'rubber',1.95),
        ('track_ivory','E6E9E1',.73,'rubber',1.0),
        ('turf_light','57723A',.96,'grass',1.5),
        ('turf_lite2','5D773E',.96,'grass',1.5),
        ('turf_dark','29442F',.96,'grass',1.5),
        ('turf_dark2','2F4833',.96,'grass',1.5),
        ('turf_apron','76998B',.91,'rubber',2.3),
        ('sector','37533C',.96,'grass',1.5),
        ('sand','D6BD8E',.96,'dirt',.8),
        ('hard_blue','3875A4',.87,'rubber',1.58),
        ('hard_tan','D7B46C',.87,'rubber',1.58),
        ('hard_key','3871A0',.87,'rubber',1.58),
        ('paint','E7E8E3',.68,'plain',1),
        ('goalpost','E7E7E0',.35,'metal',1),
        ('net','ECEBE0',.81,'textile',.3),
        ('net_dark','303B3E',.86,'textile',.4),
        ('rack','265D5C',.51,'metal',1.2),
        ('rack_dark','294B51',.48,'rubber',.72),
        ('rim','D9692F',.49,'metal',.5),
        ('lip','646564',.62,'stone',1.2),
        ('joint','454749',.81,'concrete',1.0),
        ('stand0','7F807F',.64,'stone',1.1),
        ('stand1','878683',.67,'stone',1.1),
        ('stand2','747678',.61,'stone',1.1),
        ('stand3','8D8C89',.68,'stone',1.1),
        ('canopy','E3DFD5',.69,'plaster',1.58),
        ('fascia','BEBFBF',.64,'metal',2.48),
        ('platform','525355',.49,'stone',1.15),
        ('mast','C8CACB',.29,'metal',2),
    ):
        mat('ath_'+name, colour, rough, .38 if kind=='metal' else 0, kind=kind,scale=scale)
    mat('ath_backboard','#ABD4CD',.13,.10,kind='glass',alpha=.26)
    mat('ath_flood_glass','#EDE9D8',.3,.18,kind='glass',emit=4.12)


def _flat(material, points, faces, z, detail=0):
    mesh(material,[(x,y,z) for x,y in points],faces,detail=detail,
         uv=[(x,y) for x,y in points])


def _rimstrip(material,x,y,r0,r1,start,end,z,segments,detail=0):
    # Winding defined consistently upwards, including at the semicircle ends.
    points=[]
    for a in lin(start,end,segments+1):
        points.extend([(x+r*cos(a),y+r*sin(a)) for r in (r0,r1)])
    _flat(material,points,[(i,i+1,i+3,i+2) for i in range(0,2*segments,2)],z,detail)


def _arc(x,y,r,start=0,end=2*pi,*,w=.05,z=PAINT,material='ath_paint',detail=0,n=0):
    n=n or max(14,ceil((end-start)*sqrt(r)*18))
    _rimstrip(material,x,y,r-w/2,r+w/2,start,end,z,n,detail)


def _disc(material,x,y,r,z,*,start=0,end=2*pi,n=56,detail=0):
    points=[(x,y)]+[(x+r*cos(a),y+r*sin(a)) for a in lin(start,end,n+1)]
    _flat(material,points,[(0,i,i+1) for i in range(1,n+1)],z,detail)


def _rect(material,x,y,w,d,z,detail=0):
    _flat(material,[(x-w/2,y-d/2),(x+w/2,y-d/2),(x+w/2,y+d/2),(x-w/2,y+d/2)],[(0,1,2,3)],z,detail)


def _stroke(a,b,*,z=PAINT,w=.05,material='ath_paint',detail=0):
    x0,y0=a; x1,y1=b
    d=hypot(x1-x0,y1-y0)
    if d<.00001:return
    dx=(y1-y0)*w/(2*d);dy=(x0-x1)*w/(2*d)
    _flat(material,[(x0+dx,y0+dy),(x1+dx,y1+dy),(x1-dx,y1-dy),(x0-dx,y0-dy)],[(0,1,2,3)],z,detail)


def _court_boundary(half_width,length,z=PAINT,w=.05):
    for s in (-1,1):
        _rect('ath_paint',half_width*s,0,w,length+w,z)
        _rect('ath_paint',0,length/2*s,2*half_width-w,w,z)


def _polyline_bundle(m,lines,r=.003,detail=2,ns=4):
    """One tube mesh for many strands of netting. Use a transported frame so
    the mesh keeps a consistent cross-section through the catenaries."""
    verts=[];faces=[]
    def norm(v):
        s=max(1.e-10,sqrt(sum(c*c for c in v)));return tuple(c/s for c in v)
    def cross(a,b):
        x,y,z=a;u,v,w=b
        return (y*w-v*z,z*u-x*w,x*v-y*u)
    for line in lines:
        prev=None; offset=len(verts)
        for j,p in enumerate(line):
            t=norm(vec(line[max(0,j-1)],line[min(len(line)-1,j+1)]))
            if prev is None:prev=(0,0,1) if abs(t[2])<.85 else (0,1,0)
            a=norm(cross(prev,t)); b=norm(cross(t,a));prev=b
            for k in range(ns):
                ang=2*pi*k/ns
                verts.append(tuple(p[i]+r*(cos(ang)*a[i]+sin(ang)*b[i]) for i in range(3)))
                if j:
                    i=offset+(j-1)*ns
                    q=i+(k+1)%ns
                    faces.append((i+k,q,q+ns,i+k+ns))
    mesh(m,verts,faces,detail=detail,smooth=True)


def _lane_numeral(number,x,y,angle=0):
    # Stencils viewed along the -Y direction from the start of the straight.
    shapes={
      1:[[(.26,.73),(.5,.95),(.5,.05)],[(.24,.05),(.76,.05)]],
      2:[[(.16,.72),(.18,.86),(.31,.95),(.65,.95),(.82,.84),(.83,.70),(.75,.59),(.16,.10),(.16,.05),(.85,.05)]],
      3:[[(.15,.84),(.31,.95),(.68,.95),(.82,.84),(.82,.65),(.67,.52),(.39,.52)],[(.67,.52),(.84,.42),(.84,.18),(.68,.05),(.30,.05),(.15,.16)]],
      4:[[(.69,.05),(.69,.96),(.6,.96),(.12,.39),(.12,.34),(.88,.34)]],
      5:[[(.82,.95),(.19,.95),(.17,.56),(.64,.56),(.82,.45),(.82,.17),(.65,.05),(.30,.05),(.13,.16)]],
      6:[[(.79,.84),(.66,.95),(.35,.95),(.17,.78),(.17,.21),(.32,.05),(.67,.05),(.83,.22),(.83,.42),(.67,.57),(.35,.57),(.17,.42)]],
      7:[[(.13,.95),(.84,.95),(.84,.88),(.39,.05)]],
      8:[[(.30,.52),(.18,.65),(.18,.82),(.31,.95),(.68,.95),(.82,.82),(.82,.65),(.68,.52),(.30,.52),(.15,.41),(.15,.19),(.31,.05),(.68,.05),(.85,.19),(.85,.41),(.68,.52)]],
    }
    with at(x,y,0,angle):
        for line in shapes[number]:
            points=[((.5-u)*.67,(.5-v)*.98) for u,v in line]
            for j,(a,b) in enumerate(zip(points,points[1:])):
                _stroke(a,b,w=.082,z=LANE_INK+.0005+j*.000055,detail=1)


def _track():
    # The oval and the added straight have a separate pale-blue apron.
    for sign in (-1,1):
        a=0 if sign>0 else pi
        _rimstrip('ath_track_edge',0,A*sign,R-.12,OUTER+1.65,a,a+pi,.033,144)
        _rect('ath_track_edge',sign*((R+OUTER+1.65)/2),0,OUTER+1.65-R,2*A,.033)
    # East side, near grandstand. Approximate runoff for the 100 and 110 m straight.
    _rect('ath_track_edge',-42.20,4.98,12.58,130.0,.034)
    lane_colours=['ath_track_b','ath_track','ath_track_c','ath_track']*2
    for lane in range(8):
        r=R+lane*L
        material=lane_colours[lane]
        for sign in (-1,1):
            a=0 if sign>0 else pi
            _rimstrip(material,0,A*sign,r,r+L,a,a+pi,DECK,144)
            _rect(material,sign*(r+L/2),0,L,2*A,DECK)
        _rect(material,-r-L/2,5.2,L,128.5,.043)
    # Lane separators, inner kerb and extended straight sprint marks.
    for i in range(9):
        r=R+i*L
        for s in (-1,1):
            a=0 if s>0 else pi
            _arc(0,s*A,r,a,a+pi,w=.05 if i else .10,z=LANE_INK,n=144)
            y0=-A if s>0 else -59.05;y1=A if s>0 else 69.45
            _rect('ath_paint',s*r,(y0+y1)/2,.05 if i else .08,y1-y0,LANE_INK+.0005)
        if not i:
            for sy in (-1,1):
                a=0 if sy>0 else pi
                _arc(0,sy*A,r-.046,a,a+pi,w=.08,z=.089,n=144,material='ath_track_ivory')
                vs=[];fs=[]
                for j,t in enumerate(lin(a,a+pi,145)):
                    for zz in (DECK,.089):vs.append(((r-.008)*cos(t),sy*A+(r-.008)*sin(t),zz))
                    if j:fs.append((2*j-2,2*j,2*j+1,2*j-1))
                mesh('ath_track_ivory',vs,fs)
    for j in range(8):
        r=R+L*(j+.5)
        _lane_numeral(j+1,-r,-A+1.35)
        _lane_numeral(j+1,-r,100-A+1.26)
        if j>0:
            # Stagger relative to lane 1's measuring radius (+0.30 m).
            runr=R+L*j+.20
            theta=pi+2*pi*(runr-R-.30)/runr
            _stroke(((r-L/2)*cos(theta),-A+(r-L/2)*sin(theta)),
                    ((r+L/2)*cos(theta),-A+(r+L/2)*sin(theta)),z=LANE_INK+.001)
            # Offset the lane number towards the approaching runner.
            t=theta-.94/r
            _lane_numeral(j+1,r*cos(t),-A+r*sin(t),t-pi)
            t=pi*(runr-R-.30)/runr
            _stroke(((r-L/2)*cos(t),A+(r-L/2)*sin(t)),
                    ((r+L/2)*cos(t),A+(r+L/2)*sin(t)),z=LANE_INK+.001)
        for y in (-39.7,-24,-14,6,16,36,46,56):
            _rect('yellow',-r+.48,y,.13,.045,LANE_INK+.001,1)
        for y in (12-A,57-A):
            _flat('yellow',[(-r-.13,y),(-r,y-.35),(-r+.13,y)],[(0,1,2)],LANE_INK+.001,1)
        # Short hurdle marks on the bends. Each lane starts its own stagger.
        runr=R+L*j+(.2 if j else .3)
        stagger=2*pi*(runr-R-.3)
        for k in range(10):
            d=45+k*35+stagger
            if d<pi*runr: x,y,t=0,-A,pi+d/runr
            elif d<pi*runr+2*A:
                _rect('yellow',r-.48,-A+d-pi*runr,.16,.045,LANE_INK+.001,1)
                continue
            elif d<2*pi*runr+2*A: x,y,t=0,A,(d-pi*runr-2*A)/runr
            else:continue
            _stroke(((r-.55)*cos(t),y+(r-.55)*sin(t)),((r-.39)*cos(t),y+(r-.39)*sin(t)),
                    w=.045,z=LANE_INK+.001,material='yellow',detail=1)
    for y in (-A,100-A,110-A):_rect('ath_paint',-(R+OUTER)/2,y,OUTER-R,.065 if y<0 else .05,LANE_INK+.001)
    # Walkable substrate. The mesh surfaces above are independent of collision.
    box('collision',0,0,.018,2*OUTER,2*A,.042,solid=True)
    for sy in (-1,1):
        for j in range(7):
            d=OUTER/7
            width=2*sqrt(OUTER**2-((j+.66)*d)**2)
            box('collision',0,sy*(A+(j+.5)*d),.018,width,d,.042,solid=True)
    box('collision',-42.2,4.98,.016,12.58,130,.036,solid=True)
    # The two grass end sectors, jump pit and throwing circles follow the aerial.
    _rect('ath_turf_apron',0,0,R*2,2*A,.036)
    for s in (-1,1):
        a=0 if s>0 else pi
        _disc('ath_turf_apron',0,s*A,R,.036,start=a,end=a+pi,n=144)
    _rect('ath_sand',0,-61.8,47,1.18,.040)
    _rect('ath_track_ivory',20,-61.8,.20,1.18,.041)
    for s in (-1,1):
        _rect('ath_sand',s*24.5,-61.8,6.2,2.92,.041)
        for dx in (-1,1):
            _rect('ath_paint',s*24.5+dx*3.10,-61.8,.08,3,.044)
            _rect('ath_paint',s*24.5,-61.8+1.47*dx,6.2,.08,.044)
        with at(29.2*s,58.55,0,s*1.12):
            _disc('ath_sector',0,0,17.7,.0375,start=pi*.5-.305,end=pi*.5+.305,n=15)
            _disc('ath_lip',0,0,1.125,.040)
            _disc('concrete',0,0,1.0675,.042)
            _arc(0,0,1.0675,z=.046,w=.05)
            _arc(0,0,1.02,pi*.5-.60,pi*.5+.60,w=.11,z=.112)
            for r in (.965,1.075):
                vs=[];fs=[]
                for j,a in enumerate(lin(pi*.5-.60,pi*.5+.60,17)):
                    vs.extend([(r*cos(a),r*sin(a),z) for z in (.041,.112)])
                    if j:fs.append((2*j-2,2*j,2*j+1,2*j-1))
                mesh('ath_track_ivory',vs,fs if r>1 else [tuple(reversed(f)) for f in fs],detail=1)


def _goal_model(width,height,depth,diameter,training=False):
    """Frame local origin at the goal line. Positive Y goes into the net."""
    r=diameter*.5
    hw=width/2+r
    high=height+r
    split=.37*depth
    for sign in (-1,1):
        x=hw*sign
        cyl('ath_goalpost',x,0,high/2,r,high,16)
        box('collision',x,0,high/2,diameter,diameter,high,solid=True)
        rod('ath_goalpost',(x,0,high),(x,split,high*.99),r*.48,10)
        rod('ath_goalpost',(x,split,high*.99),(x,depth,.042),r*.45,10)
        rod('ath_goalpost',(x,0,.042),(x,depth,.042),r*.51,10)
        rod('ath_goalpost',(x,0,high*.65),(x,split*.78,high*.99),r*.35,8,detail=1)
        cyl('ath_goalpost',x,0,.045,r+.012,.09,16,detail=1)
        if training:
            cyl('rubber',x,depth-.04,.043,.039,.053,12,ry=pi*.5,detail=2)
            cyl('steel',x+sign*.028,depth-.04,.043,.014,.01,10,ry=pi*.5,detail=2)
            rod('ath_goalpost',(x,depth*.60,.042),(x,depth*.87,high*.205),r*.36,8,detail=1)
        else:
            for z in (.095,high-.12):
                cyl('alu',x,0,z,r+.004,.022,14,detail=2)
            # Tubular stays, anchoring shoes and cord ties on the goal frame.
            rod('ath_goalpost',(x,depth*.44,.042),(x,depth*.80,high*.315),r*.33,8,detail=1)
            box('steel',x,depth-.035,.013,.126,.159,.026,detail=2)
            for y in (.12,depth*.73,depth-.041):
                cyl('steel',x,y,.061,.017,.038,8,detail=2)
            for z in lin(.18,high-.22,8):
                cyl('ath_net',x,0,z,r+.002,.013,10,detail=2)
        box('collision',x,depth*.34,height/2,.042,depth*.68,height,solid=True)
    rod('ath_goalpost',(-hw,0,high),(hw,0,high),r,18)
    box('collision',0,0,high,2*hw,diameter,diameter,solid=True)
    for y,z in [(split,high*.99),(depth,.042)]:
        rod('ath_goalpost',(-hw,y,z),(hw,y,z),r*.45,10)
    if not training:
        for x in lin(-hw+.18,hw-.18,23):
            cyl('ath_net',x,0,high,r+.0018,.013,10,ry=pi*.5,detail=2)
    # Plane follows the backward slope of the knotted net.
    beam('collision',(0,split,high*.99),(0,depth,.05),2*hw+.04,.06,solid=True)
    box('collision',0,split/2,high,.01+2*hw,split,.05,solid=True)
    strands=[]
    def sheet(x,p):
        y=split+(depth-split)*p
        sag=(1-(x/hw)**2)*sin(pi*p)
        return (x,y+.13*sag,high*.99*(1-p)+.042*p-.043*sag)
    count=ceil(width/.135)
    for x in lin(-hw,hw,count+1):
        strands.append([(x,0,high)]+[sheet(x,t) for t in lin(0,1,7)])
    for p in lin(0,1,ceil(height/.135)+1):
        strands.append([sheet(x,p) for x in lin(-hw,hw,10)])
    for y in lin(.12,split-.06,max(2,round(split/.12)-1)):
        strands.append([(-hw,y,high-.015),(hw,y,high-.015)])
    for x in (-hw,hw):
        for p in lin(.02,.96,ceil(height/.135)):
            _,y,z=sheet(x,p)
            strands.append([(x,0,z),(x,y,z)])
        for y in lin(.12,depth-.06,ceil(depth/.13)):
            z=high*.99*(1-max(0,(y-split)/(depth-split)))
            strands.append([(x,y,.045),(x,y,z)])
    _polyline_bundle('ath_net',strands,.0034 if training else .004,detail=2 if training else 1)


def _pitch():
    colors=('ath_turf_dark','ath_turf_light','ath_turf_dark2','ath_turf_lite2')
    # Back-projecting the alternating strips at u=300,480 in field.jpg gives
    # transitions at +50,+46,+42,+38,+34 m. Ease the end corners into the oval.
    for i in range(1,26):
        _rect(colors[i%4],0,-52+i*4,69.8,4,TURF)
    for s in (-1,1):
        with at(0,0,0,0 if s>0 else pi):
            _flat(colors[2 if s>0 else 0],[(-34.9,50),(34.9,50),(34.33,54),(-34.33,54)],
                  [(0,1,2,3)],TURF)
    _court_boundary(34,105,PAINT,.10)
    _rect('ath_paint',0,0,67.9,.10,PAINT)
    _arc(0,0,9.15,w=.10,n=96)
    _disc('ath_paint',0,0,.123,PAINT+.001,n=22)
    for s in (1,-1):
        with at(0,52.5*s,TURF,0 if s==1 else pi):
            inst('ath_goal',0,0,0)
            interact('goal',0,0,0,w=7.32,h=2.44)
        with at(0,52.5*s,0,0 if s==1 else pi):
            for depth,halfwidth in [(5.5,3.66+5.5),(16.5,3.66+16.5)]:
                for side in (-1,1):
                    _rect('ath_paint',side*halfwidth,-depth/2,.10,depth-.10,PAINT)
                _rect('ath_paint',0,-depth,halfwidth*2+.10,.10,PAINT)
            _disc('ath_paint',0,-11,.127,PAINT,n=21)
            a=math.asin(5.5/9.15)
            _arc(0,-11,9.15,pi+a,2*pi-a,w=.10,n=35)
            for side in (-1,1):
                a=pi if side>0 else 1.5*pi
                _arc(side*34,0,1,a,a+pi/2,w=.10,z=PAINT+.001,n=13)
                _rect('ath_paint',side*24.85,.30,.1,.40,PAINT)
        # Freestanding junior goals seen along the sidelines in the field photo.
        for y in (-22,3,27):
            inst('ath_practice',s*34.24,y,TURF,-s*pi*.5)
    # A facing pair for the small-sided game, plus two low portable frames.
    # Its rear feet clear the painted centre circle and both shooting axes.
    inst('ath_practice',-10.10,4.165,TURF,-pi*.5)
    inst('ath_practice',-34.95,24.527,TURF,pi*.5-.11,scale=.454)
    inst('ath_practice',-4.57,53.62,.043,.481,scale=.45)
    interact('football',.076,0,TURF+.111)
    interact('football',-.78,41.5,TURF+.111)


def _hoop_model():
    """A welded, cantilevered support with laminated glass and knotted cord.
    Origin projects from the centre of the rim, facing local -Y."""
    # Portable support, padded post, gussets, rear tie rods.
    box('ath_rack_dark',0,3.49,.173,.91,1.74,.346,solid=True,bevel=.047)
    box('ath_rack',0,3.46,.372,.95,1.83,.088,bevel=.022)
    box('ath_rack',0,2.89,1.57,.265,.265,2.44,solid=True,bevel=.015)
    box('ath_rack_dark',0,2.86,1.11,.355,.385,1.50,solid=True,bevel=.042)
    box('ath_rack',0,2.67,1.14,.29,.019,1.39,detail=1)
    box('ath_rack',0,1.697,2.985,.24,2.69,.18,rx=-.16,bevel=.014)
    beam('ath_rack',(0,2.87,2.2),(0,1.63,2.99),.157,.14,bevel=.01)
    for side in (-1,1):
        x=side*.31
        beam('ath_rack',(x,4.07,.4),(side*.09,2.958,2.47),.074,.082,detail=1,bevel=.007)
        rod('ath_rack',(side*.075,2.44,2.87),(side*.68,.462,3.86),.026,10,detail=1)
        for yy in (2.91,4.0):
            cyl('rubber',side*.47,yy,.097,.092,.05,12,ry=pi/2,detail=1)
            cyl('steel',side*.498,yy,.097,.032,.011,12,ry=pi/2,detail=2)
    for zz in (.88,1.45):
        box('white',0,2.656,zz,.28,.007,.024,detail=2)
    # Board is 1.80 x 1.05 m with white border, central aiming rectangle and pad.
    by=.375
    box('ath_backboard',0,by+.014,3.425,1.80,.028,1.05,solid=True)
    for x in (-.88,.88):
        box('white',x,by-.003,3.425,.04,.006,1.05)
        box('ath_rack',x,by+.04,3.425,.042,.045,1.07)
    for z in (2.92,3.93):
        box('white',0,by-.0035,z,1.72,.007,.04)
        box('ath_rack',0,by+.04,z,1.74,.045,.043)
    for x in (-.27,.27):box('white',x,by-.004,3.28,.05,.008,.45)
    for z in (3.08,3.48):box('white',0,by-.004,z,.49,.008,.05)
    box('ath_rack_dark',0,by+.02,2.895,1.82,.108,.079,bevel=.015)
    for x in (-.72,.72):box('ath_rack',x,by+.076,3.43,.062,.063,.96,detail=1)
    box('ath_rim',0,by-.028,3.0,.206,.055,.207,bevel=.005)
    box('ath_rim',0,.29,3.03,.143,.16,.028,bevel=.004)
    for x in (-.07,.07):
        beam('ath_rim',(x,.34,2.927),(x,.233,3.036),.017,.023,detail=1)
        for z in (2.925,3.06):
            cyl('steel',x,by-.058,z,.009,.016,6,rx=pi*.5,detail=3)
    # The application owns contact detection of the rim. Geometry here is visual.
    ring=[(.234*cos(t),.234*sin(t),3.05) for t in lin(0,2*pi,49)]
    _polyline_bundle('ath_rim',[ring],r=.009,detail=0,ns=8)
    nets=[]
    for i in range(12):
        a=i*pi/6
        rod('ath_rim',(.231*cos(a),.231*sin(a),3.05),(.228*cos(a),.228*sin(a),3.017),.004,6,detail=2)
        for sign in (-1,1):
            nets.append([(rad*cos(a+sign*j*pi/12),rad*sin(a+sign*j*pi/12),z)
                         for j,(rad,z) in enumerate(((.228,3.027),(.182,2.928),(.14,2.84),
                                                   (.126,2.766),(.137,2.682),(.155,2.604)))])
    _polyline_bundle('ath_net',nets,.0031,detail=1,ns=4)


def _basketcourt():
    # FIBA geometry with yellow playing surface and blue semicircles as drawn.
    _rect('ath_hard_tan',0,0,15,28,DECK)
    _court_boundary(7.5,28,PAINT)
    _rect('ath_paint',0,0,15.30,.05,PAINT+.001)
    _arc(0,0,1.8)
    for side in (-1,1):
        with at(0,14*side,0,0 if side>0 else pi):
            # Three-point line: 90 cm from the sideline at the corners.
            alpha=math.acos(6.6/6.75)
            d=1.575+sqrt(6.75**2-6.6**2)
            _rect('ath_hard_key',0,-d/2,13.2,d,.0465)
            start=pi+alpha;end=2*pi-alpha
            ps=[(6.75*cos(a),6.75*sin(a)-1.575) for a in lin(start,end,113)]
            _flat('ath_hard_key',ps,[(0,j,j+1) for j in range(1,len(ps)-1)],.0465)
            _arc(0,-1.575,6.75,start,end,w=.05,n=112)
            _rect('ath_hard_tan',0,-2.9,4.9,5.8,.048)
            _rect('ath_paint',0,-5.8,4.95,.05,PAINT)
            for sx in (-1,1):
                _rect('ath_paint',sx*6.6,-d/2,.05,d-.025,PAINT)
                _rect('ath_paint',sx*2.45,-2.9,.05,5.75,PAINT)
                _rect('ath_paint',sx*1.30,-1.388,.05,.375,PAINT)
                _rect('ath_paint',sx*7.585,-8.325,.17,.05,PAINT,1)
                for dist_y in (1.75,2.60,3,3.85,4.70):
                    _rect('ath_paint',sx*2.525,-dist_y,.1,.05,PAINT,1)
            _arc(0,-5.8,1.80,pi,2*pi)
            _arc(0,-1.575,1.30,pi,2*pi)
            for i in range(9):
                a=pi*i/9
                _arc(0,-5.8,1.8,a+.045,a+.25,n=5,detail=1)
            inst('ath_hoop',0,-1.575,DECK)
            interact('hoop',0,-1.575,3.05+DECK)


def _volley_model():
    _rect('ath_hard_tan',0,0,9,18,DECK)
    _court_boundary(4.5,18)
    for y in (0,3,-3):
        _rect('ath_paint',0,y,8.95,.05,PAINT)
    for s in (-1,1):
        x=5.27*s
        cyl('ath_rack',x,0,1.325,.047,2.65,14)
        box('collision',x,0,1.33,.10,.10,2.66,solid=True)
        cyl('ath_rack_dark',x,0,.72,.087,1.44,16)
        cyl('steel',x,0,.05,.149,.10,16,detail=1)
        for z in (2.47,1.49):
            cyl('alu',x,0,z,.054,.046,16,detail=2)
            rod('steel',(x,0,z),(s*4.96,0,z-.011),.007,6,detail=1)
        for side in (-1,1):
            for d in range(5):
                _rect('ath_paint',s*(4.73+d*.35),side*3,.15,.05,PAINT,1)
        box('white',s*4.5,0,1.946,.05,.019,1.0,detail=1)
        for i in range(11):
            cyl('red' if i%2==0 else 'white',s*4.53,0,2.194+i*.1,.007,.10,8,detail=1)
    def sag(x):return .02*(x/4.95)**2
    for z,thick in ((2.395,.065),(1.456,.05)):
        for i in range(10):
            x=-4.95+i*.99
            beam('ath_net',(x,0,z+sag(x)),(x+.99,0,z+sag(x+.99)),.016,thick)
    vertical=[[(x,0,1.461+sag(x)),(x,0,2.37+sag(x))] for x in lin(-4.95,4.95,100)]
    horizontal=[[(x,0,z+sag(x)) for x in lin(-4.95,4.95,6)] for z in lin(1.565,2.333,9)]
    _polyline_bundle('ath_net_dark',vertical+horizontal,.0046,detail=1)
    box('collision',0,0,1.931,9.90,.012,.995,solid=True)


def _courts():
    part('北区 · 篮球场')
    box('ath_hard_blue',126.5,90,.014,70,34,.048,solid=True)
    for j in range(4):
        x=100.25+j*17.5
        with at(x,90,0):
            _basketcourt()
            if j in (0,2):
                interact('basketball',.63 if j==0 else -1.12,6.54 if j==0 else -3.17,DECK+.121)
    view('basket','北区篮球场',(99.71,93.93,1.666),(100.48,102.40,.432),
         fov=82,area='运动区',note='罚球线前有一颗可拾取的篮球。场地数量和配色参考设计院鸟瞰图。')
    part('北区 · 排球场')
    box('ath_hard_blue',141.5,41,.014,33,52,.048,solid=True)
    for x in (133.25,149.75):
        for y in (28,54):
            inst('ath_volley',x,y,0)
    part('南区 · 篮球场')
    box('ath_hard_blue',96,321,.014,20,68,.048,solid=True)
    for y in (304,338):
        with at(96,y,0):
            _basketcourt()
    interact('basketball',97.04,305.2,DECK+.121)
    # Perimeter concrete edgings and drains are interrupted at the entrances.
    for xa,ya,xb,yb in ((91.5,73,161.5,107),(125,15,158,67),(86,287,106,355)):
        for sign in (-1,1):
            y=(ya+yb)/2+(yb-ya+.18)*sign/2
            box('plinth',(xa+xb)/2,y,.015,xb-xa+.36,.18,.055)
            x=(xa+xb)/2+(xb-xa+.18)*sign/2
            box('plinth',x,(ya+yb)/2,.015,.18,yb-ya,.055)
            for y in (ya+.7,yb-.7):
                box('dark',x,y,.044,.16,.75,.01,detail=1)
                for j in range(11):
                    box('frame',x,y-.32+j*.064,.052,.154,.025,.008,detail=2)


def _wedge(xfront,xback,ymin,ymax,height,cap):
    # Vertically cut both ends of the sloped cheek. The coping follows
    # the seating profile to a square front face without an exposed mitre.
    section=((xfront,0),(xfront,cap),(xback,height+cap),(xback,0))
    v=[(x,y,z) for y in (ymin,ymax) for x,z in section]
    faces=[(0,1,2,3),(7,6,5,4)]+[(i,i+4,(i+1)%4+4,(i+1)%4) for i in range(4)]
    mesh('cream',v,faces if xback<xfront else [tuple(reversed(f)) for f in faces])


def _gallery_roof(z):
    """Lower overhang identified in the stand photograph and project aerial.

    The 13 risers lead to a narrow upper walk at z=4.68. The dark display
    belongs on the bottom edge of the short cladding panels. The deeper
    truss hall behind the canopy retains its separate roof and high wall.
    """
    # A parapet around the shallow overhang, with a recessed underside.
    y0,y1=195.48,250.89
    length=y1-y0; mid=(y0+y1)/2
    box('ath_canopy',70.158,mid,8.214,2.376,length,.368,solid=True)
    box('concrete',70.168,mid,8.018,2.021,length-.353,.024)
    box('ath_lip',71.229,mid,8.026,.021,length-.168,.014,detail=1)
    box('alu',71.321,mid,8.398,.073,length+.043,.045,detail=1)
    box('roof',70.126,mid,8.407,2.237,length-.204,.018)
    box('frame',69.089,mid,8.459,.216,length-.181,.097,detail=1)
    box('ath_joint',69.119,mid,8.509,.094,length-.202,.004,detail=1)
    # Clerestory recess and support piers. All hardware is within x=69.28.
    # This leaves the full walking line at x=69.62 clear of the new work.
    box('ath_joint',69.054,mid,6.083,.241,length-.046,.066,detail=1)
    box('ath_lip',69.035,mid,4.716,.19,length-.03,.109)
    box('ath_stand3',69.007,199.67,4.974,.185,7.34,.612,solid=True)
    # The two piers behind the display line up with its inner quarters.
    # Keep the two end posts at the corners with custom-width end panels.
    posts=[195.684]+[196.854+4.999*i for i in range(1,11)]+[250.673]
    for i,y in enumerate(posts):
        lo=z if 196<y<244 else 4.458
        box('cast',69.084,y,(8.033+lo)/2,.323,.349,8.033-lo,solid=True,bevel=.006)
        box('concrete',69.105,y,7.94,.35,.396,.126,detail=1)
        box('ath_fascia',70.08,y,7.963,1.82,.147,.084,detail=1)
        for zz in (lo+.064,6.044,7.961):
            box('ath_stand3',69.084,y,zz,.328,.355,.014,detail=1)
        if i==len(posts)-1:continue
        half=(posts[i+1]-y)/2
        cy=y+half
        box('ath_fascia',69.055,cy,7.068,.178,2*half-.335,1.917,solid=True)
        for sign in (-1,1):
            box('frame',69.13,cy+sign*(half-.202),7.067,.059,.041,1.915,detail=1)
            box('ath_joint',69.149,cy+sign*(half-.23),7.07,.011,.009,1.911,detail=2)
            box('alu',70.132,cy+sign*(half-.025),8.422,2.15,.026,.018,detail=1)
        box('frame',69.113,cy,6.114,.128,2*half-.396,.039,detail=1)
        for j in (1,2,3):
            box('frame',69.145,cy+(half-.23)*.5*(j-2),7.068,.006,.008,1.863,detail=2)
    # The west side is only partly visible. Continue the folded metal skin
    # of the photographed hall side above the new standalone canopy.
    with proto('ath_wallFold'):
        for i in range(48):
            box('panel',.009,(i-23.5)*.125,0,.026,.028,5.916,detail=1,bevel=.003)
        box('frame',.008,2.99,0,.027,.015,5.916,detail=1)
    for i in range(10):
        inst('ath_wallFold',68.97 if i<2 else 68.9825,194+6*i,11.381,detail=1)
    # The dark screen is unlit in the reference photograph. It sits on
    # brackets against the piers with a slender bottom lip and tiled face.
    box('dark',69.197,219.5,6.397,.103,10.64,.563,solid=True,bevel=.013)
    box('black',69.257,219.5,6.397,.017,10.539,.473)
    box('ath_joint',69.242,219.5,6.113,.061,10.63,.021,detail=1)
    for y in lin(214.23,224.77,27)[1:-1]:
        box('dark',69.268,y,6.397,.006,.009,.47,detail=2)
    for y in (214.82,224.18):
        box('frame',69.143,y,5.424,.084,.078,1.454,detail=1)
        box('frame',69.12,y,z+.021,.15,.215,.042,detail=2)
        beam('frame',(69.15,y,5.69),(69.15,y+(.39 if y<219 else -.39),6.13),.039,.042,detail=1)


def _mast():
    # Stepped stone base at the front edge of the stands. Preserve the
    # original footprint and the through passage beside the outside lane.
    with at(78.04,220,0):
        box('ath_stand2',0,0,.196,1.23,2.25,.392,solid=True)
        box('granite',0,0,.426,1.33,2.34,.071,bevel=.017)
        box('ath_platform',0,0,.778,1.182,2.17,.633,solid=True,bevel=.008)
        box('ath_lip',0,0,1.115,1.242,2.237,.041,bevel=.007)
        box('ath_platform',0,0,1.279,.748,.848,.287,solid=True,bevel=.006)
        box('ath_lip',0,0,1.451,.813,.931,.057,bevel=.008)
        for side in (-1,1):
            for y in (-.36,.36):
                box('ath_joint',side*.591,y,.776,.004,.009,.61,detail=1)
            box('ath_joint',0,side*1.085,.781,1.16,.004,.009,detail=1)
        cyl('steel',0,0,1.548,.217,.137,24)
        cyl('steel',0,0,8.681,.092,14.209,20,r2=.048)
        box('collision',0,0,8,.175,.175,16,solid=True)
        ball('steel',0,0,15.798,.069,n=12)
        rod('white',(.138,0,1.852),(.060,0,15.68),.005,6,detail=2)
        box('alu',.103,0,1.947,.044,.047,.158,detail=1)
        for z in (1.892,1.992):
            rod('steel',(.103,0,z),(.141,0,z+.018),.009,6,detail=2)
        for i in range(8):
            cyl('steel',.165*cos(i*pi/4),.165*sin(i*pi/4),1.631,.014,.031,6,detail=2)


def _stand(main):
    # Rows are full solids. Narrow aisles divide each .36 m riser into two steps.
    if main:
        front,back,sign,nrows,run,rise=77,69.10,-1,13,.54,.36
        start,end=196,244
        aisles=[(196.25,197.85),(209.2,210.80),(227.2,228.80),(242.15,243.75)]
        part('体育馆 · 主看台')
    else:
        front,back,sign,nrows,run,rise=175.4,179.2,1,5,.625,.306
        start,end=163,236
        aisles=[(163.25,164.65),(198.8,200.2),(234.35,235.75)]
        part('田径场 · 西看台')
    spans=[(a[1],b[0]) for a,b in zip(aisles,aisles[1:])]
    height=nrows*rise
    rng=random.Random(582 if main else 796)
    for y0,y1 in spans:
        cy=(y0+y1)/2; sy=y1-y0
        for j in range(nrows):
            x=front+sign*(j+.5)*run
            top=(j+1)*rise
            box('ath_stand1',x,cy,top*.5,run,sy,top,solid=True)
            # Stone caps of unequal lengths with fine drainage joints on risers.
            count=max(3,round(sy/1.42))
            ends=[y0]+[y0+(k+(.34 if j%2 else 0))*sy/count for k in range(1,count)]+[y1]
            for a,b in zip(ends,ends[1:]):
                y=(a+b)/2
                tone='ath_stand'+str(rng.choice((0,1,1,1,2,3)))
                box(tone,x,y,top+.009,run+.003,b-a-.007,.018,detail=1)
                box(tone,x-sign*run*.5-sign*.006,y,top-rise*.5,.012,b-a-.007,rise-.014,detail=1)
                if b<y1:
                    box('ath_joint',x-sign*(run*.5+.003),b,top-rise*.5,.003,.007,rise-.014,detail=2)
            box('ath_lip',x-sign*(run/2+.009),cy,top-.026,.019,sy-.015,.034)
            box('ath_joint',x-sign*(run/2+.012),cy,top-.05,.01,sy-.02,.008,detail=2)
            box('ath_stand3',x-sign*(run/2+.012),cy,top+.004,.028,sy-.016,.028,detail=1)
            for offset in (.045,.069):
                _rect('ath_lip',x-sign*(run*.5-offset),cy,.007,sy-.03,top+.019,2)
            if main and (j+1) in (3,8,12):
                interact('seat',x,cy,top+1.208,yaw=-pi/2)
        box('ath_lip',front-sign*.02,cy,.082,.042,sy,.164)
    xe=front+sign*nrows*run
    for a,b in aisles:
        stairs((front,(a+b)/2,.0),(xe,(a+b)/2,height),b-a,nrows*2,
               mat='ath_stand2',rails='none',wall=True)
        for j in range(2*nrows):
            x=front+sign*j*run*.5; z=(j+1)*rise*.5
            box('ath_lip',x-sign*.005,(a+b)/2,z-rise*.25,.012,b-a-.009,rise*.5-.01,detail=1)
            for offset in (.063,.087):
                _rect('ath_joint',x+sign*offset,(a+b)/2,.008,b-a-.05,z+.003,2)
            for y in (a+.014,b-.014):
                box('ath_joint',x+sign*run*.25,y,z+.002,run*.5-.004,.01,.004,detail=2)
    box('ath_stand1',(xe+back)/2,(start+end)/2,height*.5,abs(back-xe),end-start,height,solid=True)
    for side in (-1,1):
        y=(start+end)/2+side*((end-start)/2-.125)
        cap=.37+.385*hypot(xe-front,height)/abs(xe-front)
        _wedge(front,xe,y-.125,y+.125,height,cap)
        beam('collision',(front,y,.37),(xe,y,height+.37),.26,.77,solid=True)
        beam('panel',(front,y,cap),(xe,y,height+cap),.289,.048)
        box('cream',(back+xe)/2,y,height+.5*cap,abs(back-xe),.25,cap,solid=True)
        box('panel',(back+xe)/2,y,height+cap,abs(back-xe),.288,.041)
        for f in lin(0,1,7 if main else 4)[1:-1]:
            h=f*height+cap-.035
            box('ath_stand3',front+(xe-front)*f,y+.129*side,.5*h,.013,.011,h,detail=1)
    if main:
        _gallery_roof(height)
        _mast()
        for y in (199,209,229,241):
            box('ath_lip',78.58,y,.037,.55,.88,.039,detail=1)
            for j in range(9):box('dark',78.58,y+(j-4)*.085,.058,.40,.027,.006,detail=2)
    else:
        rail((back-.09,start,height),(back-.09,end,height),h=1.12,step=.13)


def _floodlight_model():
    box('concrete',0,0,.156,.98,.98,.312,solid=True,bevel=.028)
    box('ath_mast',0,0,.339,.58,.58,.054)
    cyl('ath_mast',0,0,7.86,.139,15.02,12,r2=.076)
    box('collision',0,0,7.86,.245,.245,15.02,solid=True)
    for i in range(8):
        a=pi*i*.25
        cyl('steel',.23*cos(a),.23*sin(a),.39,.024,.068,6,detail=2)
    for z in (4.0,8.0,12.0):
        cyl('frame',0,0,z,.156-.005*z,.078,12,detail=1)
    cyl('alu',0,0,.46,.158,.19,12,r2=.138,detail=1)
    box('frame',0,-.13,1.15,.131,.024,.486,detail=1)
    box('ath_mast',0,-.144,1.15,.116,.013,.463,detail=1)
    for z in (.949,1.35):
        cyl('steel',0,-.155,z,.009,.01,6,rx=pi*.5,detail=2)
    box('ath_mast',0,0,15.31,3.06,.105,.085)
    for sign in (-1,1):
        rod('ath_mast',(0,0,14.69),(sign*1.092,0,15.297),.027,8,detail=1)
    for x in (-1.30,-.43,.43,1.30):
        rod('ath_mast',(x,0,15.30),(x,0,15.44),.042,8)
        cyl('ath_mast',x,0,15.422,.067,.083,12,detail=1)


# The source photo constrains the cross-arm shape and head count.
# Relative yaw, downward tilt, full beam angle (degrees), and renderer
# power are fitted to the model's playing surfaces, not measured data.
_FLOOD_BANKS=(
    (76.9,138,((-61.92,24.60,73.72,866), (19.45,14.50,49.04,1374),
               (-15.59,14.50,49.70,1190),(-3.99,35.99,96.00,441))),
    (76.87,268.3,((3.00,39.81,96.00,462),(-16.13,14.50,45.66,1340),
                  (16.63,14.50,48.52,1556),(56.43,17.94,62.05,2435))),
    (166.4,104.8,((-39.80,27.01,78.14,380),(-10.62,14.50,54.05,1795),
                  (11.63,14.50,39.30,1244),(44.75,19.92,64.34,1151))),
    (181.46,224.4,((-62.0,21.32,69.18,1552),(-7.51,14.50,53.25,1562),
                   (34.10,14.50,53.46,1376),(-4.00,35.99,96.00,412))),
)


def _aimed_lights():
    for x,y,bank in _FLOOD_BANKS:
        az=atan2(126-x,y-200)
        inst('ath_flood',x,y,0,az)
        with at(x,y,0,az):
            for pos,(yaw,tilt,spread,power) in zip((-1.30,-.43,.43,1.30),bank):
                a=radians(tilt)
                with at(pos,0,15.69,radians(yaw)):
                    def plane(d,h=0):
                        return -d*cos(a)-h*sin(a),-d*sin(a)+h*cos(a)
                    box('frame',0,0,0,.534,.177,.37,rx=a,bevel=.009)
                    box('ath_flood_glass',0,*plane(.098),.49,.017,.32,rx=a,bevel=.004)
                    for j in range(4):
                        box('dark',-.19+.124*j,*plane(-.113),.026,.054,.305,rx=a,detail=1)
                    # A yoke holds the pivots clear of the down-tilted lens.
                    box('ath_mast',0,.018,-.244,.589,.106,.049,bevel=.007)
                    for i in (-1,1):
                        beam('ath_mast',(i*.281,.018,-.244),(i*.281,0,0),.036,.064)
                        cyl('steel',i*.281,0,0,.037,.066,10,ry=pi/2,detail=2)
                        box('ath_mast',0,*plane(.111,.163*i),.501,.008,.009,rx=a,detail=2)
                    light(0,*plane(.121),power,'#f4f7ff',.45,sy=.28,
                          when=f'field:{tilt:.2f}:{spread:.2f}')


def build():
    _palette()
    with proto('ath_goal'):_goal_model(7.32,2.44,2.04,.112)
    with proto('ath_practice'):_goal_model(3.0,1.85,1.14,.071,True)
    with proto('ath_hoop'):_hoop_model()
    with proto('ath_volley'):_volley_model()
    with proto('ath_flood'):_floodlight_model()
    part('田径场 · 蓝色跑道')
    with at(126,200,0):_track()
    part('田径场 · 足球场')
    with at(126,200,0):_pitch()
    _stand(True)
    _stand(False)
    part('田径场 · 灯杆')
    _aimed_lights()
    view('track','蓝色跑道',(84.704,151.21,1.666),(85.27,214.8,-.88),fov=80,
         area='运动区',note='看台临体育馆，蓝色跑道和深浅相间的人造草坪参考校园实景。')
    view('football','足球场',(126.73,238.82,1.666),(125.36,252.43,-.235),fov=78,
         area='运动区',note='点球点旁有足球。球场标线按标准尺寸推算。')
    view('stand_match','跑道与主看台',(86.64741,183.8433,1.47641),(71.76886,220.93617,3.13412),fov=30.27642,
         area='运动区',note='沿直跑道望向旗台，显示屏、挑檐和第一排立柱对照主看台照片。')
    view('field_wide','主看台眺望',(70.79,241.19,5.958),(123.81,207.42,-1.72),fov=91,
         area='运动区',note='站在主看台，远处是低看台与球场。草皮分色、球门和投掷圈参考操场实景。')
    view('field_match','从餐厅望向操场',(70.016,267.6,6.36),(214.0532,132.4655,-25.1353),fov=62.5248,
         area='运动区',mode='fly',note='参考操场高位照片对齐近角球区、罚球区和中圈。远处土坡和三座塔吊按拍摄时的轮廓估计。')
    _courts()


if __name__=='__main__':
    build()
    report()

