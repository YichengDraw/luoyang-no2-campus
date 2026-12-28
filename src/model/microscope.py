"""A generic monocular school microscope for the Luoyang biology benches.

Optical layout and nominal student stage dimensions follow the Motic F-1110
specification, https://www.motic.com/Am_Edu_Edu_F11/product_504.html .
The school's actual supplier and model are unknown. No branded logos.

The existing lab instantiates each student instrument at 83% of the large
teacher's rig. All dimensions below use millimetres on the student instrument.
Parts marked detail=4 appear only in the offline close-ups.
"""
from geom import mat,mesh,rod,box,ball,text3d,beam,lin,pi,sin,cos,hypot,sqrt
from math import radians

UNIT=.001/.83
AXIS=-27.0
STAGE=132.0
Z=(0.,0.,1.)
X=(1.,0.,0.)
Y=(0.,1.,0.)
TAU=2*pi

def mm(*point):
    return tuple(q*UNIT for q in point)


def move(origin,d,length):
    return tuple(q+t*length for q,t in zip(origin,d))


def plate(m,p,size,r=0,level=2,**kw):
    box(m,*mm(*p),*mm(*size),bevel=r*UNIT,detail=level,**kw)


def tube(m,a,b,r,tip=None,level=2,n=48):
    rod(m,mm(*a),mm(*b),r*UNIT,n=n,r2=tip*UNIT if tip else None,detail=level)


def barrel(origin,d,parts,n=52):
    # A stack of fitted and turned components indexed along an optical axis.
    for row in parts:
        m,a,b,r,*tail=row
        tube(m,move(origin,d,a),move(origin,d,b),r,*tail,n=n)


def word(s,p,w,h,m='mlInk',angle=0,pitch=0,level=3):
    text3d(s,*mm(*p),w*UNIT,h*UNIT,m,rz=angle,rx=pitch,
           depth=.075*UNIT,detail=level,font='bold')


def body(m,rings,level=2,closed=False,smooth=True):
    # Rings wind counterclockwise as seen from above local +Z. Support loops
    # just before each flat face keep the cast edges round and the faces flat.
    vs=[mm(*p) for ring in rings for p in ring]
    n=len(rings[0]);faces=[]
    for a in range(0,len(vs)-(0 if closed else n),n):
        b=(a+n)%len(vs)
        for j in range(n):
            t=(j+1)%n
            faces.append((a+j,a+t,b+t,b+j))
    if not closed:
        faces.append(tuple(range(n-1,-1,-1)))
        faces.append(tuple(range(len(vs)-n,len(vs))))
    mesh(m,vs,faces,detail=level,smooth=smooth)


def rounded(w,d,r,n=5):
    for i,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        for j in range(n+1):
            a=(i+j/n)*pi*.5
            yield sx*(w*.5-r)+r*cos(a),sy*(d*.5-r)+r*sin(a)


def foot(m,layers):
    rings=[]
    for z,w,d,y,r in layers:
        rings.append([(u,y+v,z) for u,v in rounded(w,d,r,6)])
    body(m,rings)


def knurl(m,origin,axis,e,f,r,a,b,count,height=.42):
    # Longitudinal cut flutes, carried right around the physical shaft.
    # e and f span its transverse plane. Flat normals catch alternating light.
    rings=[]
    for off,h in ((a,0.),(a+.48,height),(b-.48,height),(b,0.)):
        ring=[]
        for j in range(count*2):
            angle=j*pi/count;radius=r+(h if j%2 else -.04)
            p=move(origin,axis,off)
            ring.append(move(move(p,e,radius*cos(angle)),f,radius*sin(angle)))
        rings.append(ring)
    body(m,rings,4,smooth=False)


def screw(p,r=2.5):
    x,y,z=p
    tube('mlChrome',(x,y,z-.7),(x,y,z+.30),r,level=3,n=24)
    tube('mlNickel',(x,y,z+.30),(x,y,z+.71),r,.84*r,4,n=24)
    for a in (.45,.45+pi*.5):
        box('mlInk',*mm(x,y,z+.753),*mm(r*1.13,.28,.09),rz=a,detail=4)


def base():
    for i in (-1,1):
        for j in (-1,1):
            x=i*42;y=j*69
            tube('mlRubber',(x,y,0),(x,y,5),8.2,n=32)
            tube('mlInk',(x,y,.6),(x,y,1.2),8.6,level=4,n=32)
    foot('mlInk',[(4,116,185,1,13),(4,119,189,1,14),(5.5,122,192,1,15),
                  (8.5,122,192,1,15),(9,119,190,1,14)])
    foot('mlPaint',[(8.4,117,186,1,14),(8.4,121,191,1,15),
        (9,123,193,1,16),(11,124,194,1,17),(22.5,121,191,1,17),
        (24.5,119,189,1,17),(26,116,187,1,16),(27,113,184,1,16),
        (27.5,109,180,1,15),(27.5,101,172,1,14)])
    # Adjustable transmitted LED and milky field lens on the optical axis.
    light=(0,AXIS,27)
    barrel(light,Z,[('mlInk',0,2.1,21.),('mlPaint',2,4,20.8,19.6),
        ('mlPaint',4,6.5,19.6,17.7),('mlInk',6.5,8.,17.7),
        ('mlNickel',8,8.8,17.45,16.6),('mlLED',8.8,9.,14.)])
    ball('mlDiffuser',*mm(0,AXIS,36),14*UNIT,sz=2.4*UNIT,detail=3,n=36)
    # Brightness thumbwheel and the power-switch recess.
    knob=(38,-64,27.6)
    barrel(knob,Z,[('mlInk',-.2,1.2,10.),('mlRubber',1.2,7.3,8.8),
                   ('mlInk',7.3,8.,8.7,8.,3),('mlRubber',8.,8.4,6.8,6.6,4)])
    knurl('mlInk',knob,Z,X,Y,8.79,1.35,7.16,34,.29)
    for a in lin(.15,pi-.15,11):
        x,y=38+12*cos(a),-64+12*sin(a)
        plate('mlInk',(x,y,27.64),(2,.32,.15),level=4,rz=a)
    plate('mlPaint',(38,-59,36.12),(.65,4.2,.22),level=3)
    plate('mlRubber',(-37,-65,27.56),(15,20,2.1),1,3)
    plate('mlInk',(-37,-65,29.62),(11.6,16.7,3.),.75,3,rx=-.19)
    word('I',(-37,-68.8,31.96),.46,3.3,'mlPaint',pitch=-pi/2-.19,level=4)
    word('O',(-37,-60.5,30.38),3.,3.1,'mlPaint',pitch=-pi/2-.19,level=4)
    plate('mlTrim',(0,-95.24,16.0),(45,.7,8.8),.30,3)
    word('LED',(-.6,-95.69,16),14,4.4,'mlPaint',level=3)


def arm():
    # Curved cast limb with a varying rounded rectangular cross section.
    sections=[(50,24,52,70),(50,28,52,70),(51,34,51,66),(52,46,49,58),
        (56,87,47,53),(60,122,46,49),(66,159,43,44),(69,177,42,41),
        (68,190,41,39),(65,202,40,38),(60,212,40,37),(51,219,39,36),
        (40,225,39,35),(28,229,39,34),(11,233,39,33),(-8,233,38,32),
        (-21,232,34,30),(-23,232,32,27)]
    rings=[]
    for i,(y,z,w,h) in enumerate(sections):
        lo=sections[max(0,i-1)];hi=sections[min(i+1,len(sections)-1)]
        q=hi[0]-lo[0];r=hi[1]-lo[1];L=hypot(q,r)
        rings.append([(x,y+r*d/L,z-q*d/L) for x,d in rounded(w,h,8,4)])
    body('mlPaint',rings)
    # Sliding focus carriage, rack, hard stop, and the stage support.
    plate('mlPaint',(0,36,129),(45,27,90),4)
    plate('mlTrim',(0,21.5,130),(37,3,82),1,3)
    plate('mlInk',(0,19,124),(25,3,69),.9,3)
    for i in (-1,1):
        plate('mlChrome',(i*15,19.5,128),(3,4,72),.8,3)
    for i in range(25):
        plate('mlNickel',(0,17.4,91.5+i*2.44),(11,1.,.76),.27,4)
    plate('mlInk',(0,24,124),(51,24,27),3.,2)
    plate('mlPaint',(0,32,145),(46,23,9),2.,3)
    screw((-16.,32.,149.5));screw((16.,32.,149.5))
    tube('mlNickel',(0,24,147),(0,24,168),2.3,level=3)
    tube('mlInk',(0,24,166),(0,24,171),4.2,level=3)
    knurl('mlRubber',(0,24,166),Z,X,Y,4.2,.2,4.9,20,.24)


def focus_wheels():
    for s in (-1,1):
        axis=(s,0.,0.);e=Y;f=(0.,0.,s)
        for large in (True,False):
            hub=(0,63 if large else 55,151 if large else 91)
            r=24.5 if large else 13.6
            x=30.5 if large else 29
            w=17.8 if large else 12.
            barrel(hub,axis,[('mlPaint',15,x-3,r*.85),('mlTrim',x-3,x-.8,r*.79),
                ('mlChrome',x-.8,x,r*.8),('mlRubber',x,x+1.6,r-1.6,r),
                ('mlRubber',x+1.6,x+w-1.6,r),('mlRubber',x+w-1.6,x+w,r,r-1.5),
                ('mlInk',x+w,x+w+.55,r-2.,r-2.7,3),
                ('mlTrim',x+w+.55,x+w+1.0,r*.65,r*.56,3),
                ('mlInk',x+w+1.,x+w+1.6,r*.54,r*.50,3),
                ('mlNickel',x+w+1.6,x+w+2.2,3.3,3.,3)],n=64)
            knurl('mlRubber',hub,axis,e,f,r,x+1.6,x+w-1.6,88 if large else 49,.67)
            for j in range(2):
                a=.538+j*pi*.5
                plate('mlInk',(s*(x+w+2.25),hub[1],hub[2]),(.12,4.2,.50),level=4,rx=a)
            if not large:
                for i in range(40):
                    a=i*TAU/40
                    l=2.4 if i%5==0 else 1.45
                    plate('mlPaint',(s*(x+w+.64),hub[1]+9.75*cos(a),hub[2]+9.75*sin(a)),
                          (.15,l,.27),level=4,rx=a)
                plate('mlTrim',(s*26.5,55,108),(6,1.25,4),.35,3)


def platform():
    # Rounded stage with a true aperture. Equal angular samples on the
    # central opening keep it circular while the outside remains rectangular.
    def ring(w,d,r,z):
        return [(x,y+AXIS,z) for x,y in rounded(w,d,r,7)]
    def circle(r,z):
        points=[]
        for i in range(32):
            a=pi*.25+(i-3.5)*pi/16
            points.append((r*cos(a),AXIS+r*sin(a),z))
        return points
    body('mlStage',[ring(113,103,3.,121),ring(118,108,3.5,121),
         ring(120,110,4.5,122),ring(120,110,4.5,131),ring(118,108,3.5,132),
         ring(114,104,3.,132),circle(13.,132),circle(10.,132),
         circle(9.1,131.3),circle(9.1,122.),circle(10.,121.),circle(12.,121.)],
         2,closed=True)
    # Substage condenser with iris lever.
    barrel((0,AXIS,0),Z,[('mlInk',105.5,108,14.,15.),('mlChrome',108,109,15.),
           ('mlInk',109,112,16.),('mlNickel',112,113.5,15.5),
           ('mlRubber',113.5,117.,16.),('mlInk',117,121,15.,18.5),
           ('mlLens',121,126,8.95,8.8,3)])
    knurl('mlInk',(0,AXIS,0),Z,X,Y,15.98,113.6,116.9,48,.39)
    ball('mlLens',*mm(0,AXIS,126),8.75*UNIT,sz=2.6*UNIT,detail=3,n=32)
    tube('mlNickel',(9,-37,112.8),(23,-52,112.8),1.55,level=3)
    tube('mlInk',(21,-50,112.8),(27,-56,112.8),2.5,3.1,3,n=20)
    # A 75 × 25 × 1 mm slide, paper end label, and a cover slip.
    plate('mlGlass',(0,AXIS,132.52),(75.,25.,1.04),.17,2)
    plate('mlEdge',(0,AXIS-12.51,132.5),(74.8,.12,.84),level=3)
    plate('mlSlip',(26,AXIS,133.13),(20.,24.,.18),.06,3)
    plate('mlTrim',(33.,AXIS,133.26),(1.1,22.,.10),level=3)
    word('01',(23.1,AXIS-2,133.27),4.25,3.02,pitch=-pi/2,level=4)
    plate('mlGlass',(0,AXIS,133.38),(19.,19.,.22),.07,3)
    # A decorative stained circle under the cover.
    tube('mlStain',(0,AXIS,133.05),(0,AXIS,133.19),5.6,5.33,3,n=36)
    for i in range(22):
        a=TAU*i/22
        plate('mlDye',(4.25*cos(a),AXIS+4.25*sin(a),133.21),(1.12,.74,.08),level=4,rz=a)
    for i in (-1,1):
        # Cantilever spring clips. One toe rests on the label, the other on glass.
        h=133.61 if i>0 else 133.42
        points=[(i*29.,22.,136.),(i*29.,12.,135.45),(i*29.,2.,136.),
                (i*29.,-6.,136.2),(i*29.,-18.,134.1),(i*29.,-24.,h),
                (i*29.,-34.,h),(i*29.,-38.,h+1.6)]
        for p,q in zip(points,points[1:]):
            beam('mlNickel',mm(*p),mm(*q),5.0*UNIT,.71*UNIT,detail=3,bevel=.15*UNIT)
        tube('mlChrome',(i*29,14.,132),(i*29,14.,135.4),3.8,level=3)
        screw((i*29,14.,136.2),3.2)
        # Recessed stage screws and a millimetre rule along the near edge.
        screw((i*53,-74,131.8),2.25)
    for j in range(-40,41):
        l=4.9 if j%10==0 else 3.4 if j%5==0 else 2.2
        plate('mlRule',(j,-77+l*.5,132.052),(.15,l,.082),level=4)
        if j%10==0:word(str(j+40),(j,-69.8,132.13),2.72 if j>-40 else 1.37,2.01,
                        'mlRule',pitch=-pi/2,level=4)


def turret():
    tilt=radians(25)
    c=cos(tilt);s=sin(tilt)
    n=(0,-s,c);e=(0,c,s)
    # The front socket points straight down. The other sockets are radial
    # about the tilted axis, splayed so all three barrels clear the stage.
    active=(0,AXIS,178.55)
    origin=move(active,e,20.7)
    barrel(origin,n,[('mlInk',-.45,1.6,30.,32.),('mlBlack',1.6,8.4,32.),
        ('mlChrome',8.4,9.6,31.95),('mlBlack',9.6,11.0,32.,31.),
        ('mlBlack',11,16.2,31.,26.4),('mlInk',16.2,19.2,25.2,22.4),
        ('mlTrim',19.2,20.8,20.2),('mlInk',20.8,24.,19.8,19.1)],n=72)
    knurl('mlBlack',origin,n,X,e,31.95,1.8,8.1,105,.56)
    barrel(origin,n,[('mlBlack',-2,-.4,8.9),('mlChrome',-2.5,-2,6.8),
                     ('mlInk',-2.9,-2.5,6.)])
    # The 10× lens is selected. Red and blue mark the 4× and 40× lenses.
    for a,colour,length in [(-pi*.5,'mlYellow',36.1),(0.,'mlRed',23.9),
                            (pi,'mlBlue',44.3),(pi*.5,None,0.)]:
        radial=(cos(a),sin(a)*c,sin(a)*s)
        u=move(origin,radial,20.7)
        d=move(tuple(-v*c for v in n),radial,s)
        side=(-sin(a),cos(a)*c,cos(a)*s)
        outward=move(tuple(q*c for q in radial),n,s)
        barrel(u,d,[('mlChrome',-.6,1.5,10.6),('mlInk',1.5,2.,10.2)],n=44)
        if not colour:
            barrel(u,d,[('mlInk',2.,4.9,9.8),('mlBlack',4.9,6.,9.8,8.6)])
            continue
        # The black threaded shoulder, etched nickel tube, coloured ID ring,
        # tapered nose, black anti-glare recess and blue-coated front lens.
        l=length;foot=5.3 if colour=='mlBlue' else 7.2
        barrel(u,d,[('mlNickel',2.,3.,9.87,10.3),
            ('mlNickel',3.,6.3,10.3),('mlChrome',6.3,7.4,10.3,9.7),
            ('mlBlack',7.4,8.1,9.51),('mlNickel',8.1,l-11.,9.62),
            ('mlChrome',l-11.,l-10.2,9.62,9.81),
            (colour,l-10.2,l-7.3,9.82),('mlChrome',l-7.3,l-6.7,9.82,9.5),
            ('mlNickel',l-6.7,l-2.87,9.46,foot),
            ('mlChrome',l-2.87,l-1.2,foot),
            ('mlInk',l-1.2,l-.28,foot-.12,foot-1.),
            ('mlLens',l-.28,l,foot*.66,foot*.58)],n=48)
        knurl('mlNickel',u,d,side,outward,10.24,3.3,6.1,48,.23)
        if colour=='mlYellow':
            # Individual marks hug the barrel circumference.
            for title,z,wd,ht in (('10/0.25',165.,2.28,3.06),('160/0.17',159.5,1.74,2.44)):
                for j,g in enumerate(title):
                    phi=(j-(len(title)-1)*.5)*(wd+.19)/9.74
                    word(g,(9.75*sin(phi),AXIS-9.75*cos(phi),z),wd*.93,ht,
                         angle=phi,level=4)
        if colour=='mlBlue':
            barrel(u,d,[('mlChrome',24.,24.8,9.73),('mlInk',25.,25.35,9.72)],n=44)
            word('40×',(u[0]+d[0]*14,u[1]+d[1]*14-9.6,u[2]+d[2]*14-4.28),
                 6.45,2.88,pitch=.43,level=4)


def head():
    # Head casting, prism chamber, collar and locking screw.
    optical=(0,AXIS,0)
    barrel(optical,Z,[('mlInk',201,211,17.3,21.4),('mlChrome',211,212,21.4),
        ('mlBlack',212,215,22.,23.),('mlTrim',215,217,23.),
        ('mlPaint',217,220,24.3,25.9),('mlPaint',220,243,26.),
        ('mlPaint',243,246,26.,25.),('mlPaint',246,249,25.,22.),
        ('mlPaint',249,251,22.,17.),('mlPaint',251,251.7,17.,14.5)],n=72)
    for s in (-1,1):
        tube('mlNickel',(s*21,-19.,227),(s*27,-19.,227),3.3,level=3,n=36)
        tube('mlInk',(s*27,-19.,227),(s*28,-19.,227),2.6,level=3,n=36)
        plate('mlChrome',(s*28.2,-19.,227),(.4,.6,3.4),level=4,rx=.523)
    # An inclined monocular tube with an actual annular rubber eye guard.
    q=(0,-28.,232.)
    t=1/sqrt(2);d=(0.,-t,t);e=(0,t,t)
    barrel(q,d,[('mlPaint',5.,26.,19.5),('mlPaint',26.,29.,19.5,18.1),
        ('mlTrim',29.,31.2,18.1),('mlBlack',31.2,34.,17.8,16.1),
        ('mlBlack',34.,73.6,15.4),('mlChrome',73.6,75.,15.36),
        ('mlBlack',75.,78.4,15.4,14.9),('mlNickel',78.4,84.,11.85),
        ('mlRubber',84.,86.,14.1,15.2),('mlInk',86.,101.5,15.2),
        ('mlChrome',101.5,102.1,15.23),('mlRubber',102.1,109.,15.5),
        ('mlInk',109.,110.5,15.5,14.4),('mlBlack',110.5,111.,13.2),
        ('mlLens',111.,111.8,10.8,9.75)],n=64)
    knurl('mlRubber',q,d,X,e,15.45,102.3,108.7,68,.46)
    # Across the forward side of the upright lower tube.
    word('WF10×',(0,*move(move(q,d,94.),e,-15.85)[1:]),12.0,3.10,
         'mlRule',pitch=pi*.25,level=3)
    lens=move(q,d,111.8)
    ball('mlLens',*mm(*lens),9.68*UNIT,sy=9.68*UNIT,sz=1.8*UNIT,
         n=48,rx=pi*.25,detail=3)
    rings=[]
    for z,r in [(108.8,15.4),(110.,15.6),(114.5,16.8),(115.5,16.8),(116.3,16.0),
                (116.3,14.),(115.9,13.6),(112.,12.5),(109.,12.1)]:
        rings.append([move(move(move(q,d,z),X,r*cos(a)),e,r*sin(a)) for a in
                      (j*TAU/36 for j in range(36))])
    body('mlRubber',rings,3,closed=True)
    tube('mlNickel',(12.2,-69.8,273.8),(18.,-69.8,273.8),2.5,level=3,n=28)
    tube('mlInk',(18.,-69.8,273.8),(20.,-69.8,273.8),2.6,level=3,n=28)


def build():
    for name,colour,rough,metal in [
        ('mlPaint','e8e6da',.37,.14),('mlBlack','30343a',.39,.40),
        ('mlInk','181b1f',.42,.18),('mlTrim','43515e',.32,.42),
        ('mlRubber','222326',.69,.01),('mlStage','252832',.36,.25),
        ('mlRule','c5c8bb',.45,.12),('mlChrome','d6dfe6',.21,.88),
        ('mlNickel','cbd2d2',.29,.61),('mlLens','163c4b',.12,.59),
        ('mlRed','c62b2e',.32,.07),('mlYellow','f5bd21',.33,.08),
        ('mlBlue','195acd',.31,.09),('mlSlip','ecece4',.61,.04),
        ('mlStain','c15181',.44,.04),('mlDye','7f244d',.54,.05),
        ('mlEdge','83bfc2',.3,.06)]:
        mat(name,colour,rough,metal,kind='steel' if metal>.60 else 'plain')
    mat('mlGlass','b7e4ea',.12,.04,kind='glass',alpha=.29)
    mat('mlDiffuser','f8f8f3',.32,alpha=.49)
    mat('mlLED','ebf6ff',.29,emit=1.)
    base()
    arm()
    focus_wheels()
    platform()
    turret()
    head()

