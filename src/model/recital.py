"""A playable grand piano on the existing first-floor music-room stage.

The dated outdoor-works tender refers to the old district even though it
also describes the new entrance's pool and motto.  Treat the platform,
instrument, wall and their placement as a design interpretation.
Units are metres. The right damper pedal and all keys have separate pivots.
"""
from geom import *

STEP = .168
ANGLE = -.286
KEY_PITCH = .02365
PIVOT_Y = .106
PIVOT_Z = .750

def colours():
    mat('key_ivory','#FAF7EE',.225)
    mat('key_ebony','#161519',.217,.11)
    mat('pn_brass','D6AE65',.227,.838,kind='steel',scale=.168)
    mat('pn_lacquer','171923',.118,.211)
    mat('pn_wire','807F7A',.298,.65,kind='steel',scale=.139)
    mat('pn_copper','A54F2A',.261,.589,kind='metal',scale=.078)
    mat('pn_felt_white','D9CFB6',.842,kind='textile',scale=.064)
    mat('pn_felt','982E32',.91,kind='textile',scale=.078)
    mat('pn_pad','22242A',.52,kind='textile',scale=.214)
    mat('pn_floorA','CB9D73',.394,kind='wood',scale=1.12)
    mat('pn_floorB','C69770',.410,kind='wood',scale=1.03)
    mat('pn_floorC','CDA07C',.439,kind='wood',scale=1.16)
    mat('pn_oak','B78254',.435,kind='wood',scale=1.11)
    mat('pn_dark','4A2A1B',.55,kind='wood',scale=1.12)
    mat('pn_slat','B68152',.47,kind='wood',scale=.868)
    mat('pn_spruce','DFBB88',.377,kind='wood',scale=1.34)
    mat('pn_inlay','425359',.76,kind='textile',scale=.47)
    mat('pn_lamp','FFE2AD',.34,emit=1.32)
    mat('pn_shadow','29232B',.87,kind='rubber',scale=.177)

def accidental(i):
    return 0<=i<51 and i%7 in (0,2,3,5,6)

def natural(i):
    side=('l' if accidental(i-1) else '')+('r' if accidental(i) else '')
    return 'key_ivory'+('_'+side if side else '')

def key_moulds():
    for name in sorted({natural(i) for i in range(52)}):
        with proto(name):
            # The narrow rear shoulder of a natural leaves clearance for its
            # neighbouring sharps, even when they are pressed independently.
            a,b=-.011325,.011325
            suffix=name.partition('ivory')[2]
            lo=-.00433 if 'l' in suffix else a
            hi= .00433 if 'r' in suffix else b
            box('key_ivory',0,-.2169,0,b-a,.1482,.030,bevel=.00065)
            box('key_ivory',(lo+hi)/2,-.0729,0,hi-lo,.1398,.030,bevel=.0003)
    with proto('key_ebony'):
        box('key_ebony',0,-.0715,0,.0135,.137,.034,bevel=.00065)
        box('key_ebony',0,-.072,.031,.0138,.138,.029,bevel=.00115)
    with proto('piano_damper'):pedal()

def pedal():
    rod('pn_brass',(0,.008,0),(0,-.151,-.006),.0088,n=12,r2=.0082)
    ball('pn_brass',0,-.151,-.006,.0224,sy=.054,sz=.0092,n=16)
    cyl('pn_brass',0,.004,0,.0132,.035,18,ry=pi/2)

def prepare():
    colours()
    key_moulds()
    with proto('rc_piano'):
        piano_case()
        soundboard()
        music_desk()
        supports()
        bench()

def keyboard():
    # A0 through C8. +X is treble, negative Y is the pianist's side.
    interact('piano',0,0,0,pitch=KEY_PITCH)
    n=21
    for i in range(52):
        x=KEY_PITCH*(i-25.5)
        interact('pianokey',x,PIVOT_Y,PIVOT_Z,proto=natural(i),midi=n)
        n+=1
        if accidental(i):
            interact('pianokey',x+.5*KEY_PITCH,PIVOT_Y,PIVOT_Z,proto='key_ebony',midi=n)
            n+=1
    assert n==109
    for x in (-.089,0):inst('piano_damper',x,.115,.139,detail=1)
    interact('pianopedal',.089,.115,.139,proto='piano_damper')
    interact('seat',0,-.695,1.214)
    view('piano','琴台 · 三角钢琴',(.558,-1.522,1.62),(.049,-.084,.769),fov=82,
         area='艺术楼 · 一层',note='对准琴键进入演奏。琴台和背景墙参考校方采购项目，公告地址与新校区有出入。房间、琴型和陈设按用途推测。')

def bezier(start,control1,control2,end,n=10):
    pts=[]
    for i in range(1,n+1):
        t=i/n
        pts.append(tuple((1-t)**3*a+3*(1-t)**2*t*b+3*(1-t)*t**2*c+t**3*d
                         for a,b,c,d in zip(start,control1,control2,end)))
    return pts

def perimeter():
    edge=[(.742,.495)]
    edge+=bezier(edge[-1],(.742,.933),(.292,.945),(.255,1.325),16)
    edge+=bezier(edge[-1],(.209,1.788),(.207,2.157),(-.422,2.157),24)
    edge+=bezier(edge[-1],(-.653,2.157),(-.742,2.091),(-.742,1.928),16)
    return edge

def board(material,outline,base,depth,slope=0,level=1):
    n=len(outline)
    vs=[(x,y,base+(x+.742)*slope+dz) for dz in (0,depth) for x,y in outline]
    faces=[]
    for i in range(n):
        j=(i+1)%n
        faces.append([i,j,n+j,n+i])
        if 0<i<n-1:faces.extend(((0,i+1,i),(n,n+i,n+i+1)))
    mesh(material,vs,faces,detail=level)

def cabinet_rim(contour):
    # Miter consecutive sides and share vertices along the curved cheek.
    # A row of individual boards would leave slivers of daylight at bends.
    normals=[]
    n=len(contour)
    for (x,y),(u,v) in zip(contour,contour[1:]+contour[:1]):
        length=hypot(u-x,v-y)
        normals.append(((v-y)/length,(x-u)/length))
    def ring(r,z):
        out=[]
        for i,(x,y) in enumerate(contour):
            a,b=normals[i-1];c,d=normals[i]
            k=r/(1+a*c+b*d)
            out.append((x+k*(a+c),y+k*(b+d),z))
        return out
    band=[(.0275,.7225),(.0275,.981),(.0275,.984),(.0275,.987),
          (.025,.990),(-.025,.990),(-.0275,.987),(-.0275,.7225)]
    for j,(lo,hi) in enumerate(zip(band,band[1:]+band[:1])):
        pts=ring(*lo)+ring(*hi)
        faces=[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
        mesh('pn_brass' if j==1 else 'pn_lacquer',pts,faces,detail=1)

def piano_case():
    outline=perimeter()
    rim=[(-.742,.165),(.742,.165)]+outline
    board('pn_lacquer',rim,.665,.077)
    board('pn_spruce',rim,.742,.027)
    cabinet_rim(rim)
    # Lid and folded front rest on a continuous hinged spine. The forward
    # opening leaves space for the slotted music desk and the action.
    lid=[(-.749,.488)]+[(x*1.011,y+.003) for x,y in outline]
    slope=.382
    board('pn_lacquer',lid,1.002,.042,slope)
    board('pn_lacquer',[(-.748,.485),(.748,.485),(.694,.743),(-.748,.743)],
          1.048,.024,slope)
    for x in (-.644,-.222,.222,.644):
        cyl('pn_brass',x,.481,1.043+(x+.742)*slope,.007,.095,10,
            ry=pi/2-math.atan(slope),detail=2)
    for y in (.594,1.091,1.674):
        cyl('pn_brass',-.76,y,.997,.010,.164,10,rx=pi/2,detail=2)
        box('pn_brass',-.758,y,.963,.008,.143,.04,detail=2)
    tip=(.264,1.032,1.002+(1.006)*slope)
    base=(.688,.597,.962)
    rod('pn_lacquer',base,tip,.015,n=12,r2=.010,detail=1)
    for end in (base,tip):ball('pn_brass',*end,.017,n=10,detail=2)
    # The clearance below the keys includes a 10 mm travel at the front.
    box('pn_lacquer',0,-.027,.677,1.495,.351,.084,bevel=.007,detail=1)
    box('pn_shadow',0,-.033,.720,1.245,.312,.002,detail=1)
    box('pn_lacquer',0,-.198,.701,1.471,.013,.057,bevel=.003,detail=1)
    box('pn_brass',0,-.205,.690,1.448,.003,.0018,detail=2)
    for s in (-1,1):
        box('pn_lacquer',s*.682,-.024,.751,.13,.354,.103,bevel=.007,detail=1)
        box('pn_brass',s*.682,-.202,.733,.111,.002,.0018,detail=2)
        box('pn_lacquer',s*.712,.124,.869,.068,.108,.238,bevel=.006,detail=1)
    box('pn_lacquer',0,.159,.875,1.390,.083,.213,bevel=.004,detail=1)
    box('pn_felt',0,.110,.790,1.231,.009,.035,detail=1)
    box('pn_lacquer',0,.092,.925,1.381,.051,.062,bevel=.011,detail=1)
    box('pn_brass',0,.067,.940,1.357,.002,.002,detail=2)
    for x in (-.611,-.229,.229,.611):
        cyl('pn_brass',x,.098,.957,.0053,.060,12,ry=pi/2,detail=2)
    # Small, unbranded lyre, with hairline brass wire and a central boss.
    with at(0,-.0008,-.028):
        for s in (-1,1):
            path('pn_brass',[(s*x,.116,z) for x,z in
                  ((.023,.884),(.016,.882),(.017,.871),(.019,.858),(.011,.849),(0,.847))],.0019,7,detail=2)
            ball('pn_brass',s*.023,.115,.884,.0027,n=8,detail=2)
            for x in (.005,.010):rod('pn_brass',(s*x,.116,.851),(s*x,.116,.879),.00072,6,detail=2)
        box('pn_brass',0,.116,.88,.032,.002,.002,detail=2)
        box('pn_brass',0,.116,.845,.023,.002,.003,detail=2)

def soundboard():
    # Each course runs from the front tuning pins to the hitch pins by the
    # bridge. Copper bass strings cross above the longer steel treble ones.
    outline=perimeter()
    def limit(x):
        for (a,b),(c,d) in zip(outline,outline[1:]):
            if c<=x<=a:return b+(d-b)*(a-x)/(a-c)
        return 1.90
    def course(i):
        x=-.648+i*.01487
        stop=x+(.357 if i<22 else -.159)
        y=min(limit(stop)-.174,2.001-.0157*i)
        return x,stop,y,.873 if i<22 else .832
    edge=[(-.657,.317),(.655,.317)]+[(x*.893,y*.943) for x,y in outline]
    board('pn_brass',edge,.770,.021,level=2)
    for first,last in ((0,21),(22,87)):
        x,_,_,z=course(first)
        w=.01487*(last-first+1)
        cx=x+w*.5-.005
        box('pn_dark',cx,.428,z-.013,w,.038,.022,detail=2)
        box('pn_felt',cx,.408,z-.005,w,.019,.009,detail=2)
        box('pn_brass',cx,.445,z-.007,w,.006,.010,detail=2)
        bridge=[]
        for i in list(range(first,last,3))+[last]:
            _,stop,y,z=course(i)
            bridge.append((stop,y-.015,z-.017))
        for a,b in zip(bridge,bridge[1:]):
            beam('pn_dark',a,b,.053,.029,detail=2)
            beam('pn_slat',(a[0],a[1],z-.004),(b[0],b[1],z-.004),.040,.005,detail=2)
            beam('pn_felt',(a[0],a[1]+.022,z-.011),(b[0],b[1]+.022,z-.011),.012,.014,detail=2)
    for i in range(88):
        x,stop,y,z=course(i)
        bass=i<22
        ct=1 if i<11 else 2 if i<29 else 3
        for h in range(ct):
            off=h*.00368
            v=.361+.007*(i%2)
            a=(x+off,v,z);b=(stop+off,y,z)
            if bass:
                # Dark wound copper, a short unwrapped lead at each bearing.
                low=lerp(a,b,.085)
                high=lerp(a,b,.958)
                rod('pn_copper',low,high,.00168 if i<11 else .00136,8,detail=2)
                for u,q in ((a,low),(high,b)):rod('steel',u,q,.00090,6,detail=2)
                for t in (.087,.953):
                    rod('pn_brass',lerp(a,b,t),lerp(a,b,t+.004),.00184,7,detail=3)
            else:
                rod('pn_wire',a,b,.00089,5,detail=2)
        cyl('pn_wire',x,.361+.007*(i%2),z-.015,.0042,.040,8,detail=2)
        cyl('pn_brass',x,.361+.007*(i%2),z+.005,.0053,.004,8,detail=2)
        cyl('pn_wire',stop,y,z-.010,.0037,.033,8,detail=2)
        cyl('pn_wire',stop+.005,y-.027,z-.009,.0026,.026,7,detail=3)
        if i<65:
            # Separate felt wedges on the underside of each damper head.
            yc=.567 if bass else .526
            xc=x+(stop-x)*(yc-.361)/(y-.361)+.00184*(ct-1)
            with at(xc,yc,z,-math.atan2(stop-x,y-.361)):
                for dy in (-.021,.021):
                    box('pn_felt',0,dy,.005,.011,.030,.011,detail=2)
                    box('pn_felt_white',0,dy,.014,.011,.030,.006,detail=2)
                box('pn_lacquer',0,0,.025,.0115,.078,.016,bevel=.002,detail=2)
    # Heavy string-plate braces cross the bass strings without touching them.
    for x,xx,y in ((-.663,-.612,1.894),(-.228,-.262,1.935),(.29,.113,1.547),(.653,.474,.801)):
        beam('pn_brass',(x,.437,.919),(xx,y,.912),.029,.043,detail=2)
        for k in (0,.96):
            a,b=x*(1-k)+xx*k,.437*(1-k)+y*k
            cyl('pn_brass',a,b,.906,.026,.074,12,detail=2)
            cyl('steel',a,b,.948,.011,.010,6,detail=2)
            box('pn_shadow',a,b,.953,.015,.002,.001,detail=3)
    for x,y in ((-.481,1.122),(-.093,.963),(.344,.695)):
        cyl('pn_dark',x,y,.792,.061,.003,20,detail=2)
        path('pn_brass',[(x+.061*cos(a),y+.061*sin(a),.796) for a in lin(0,2*pi,21)],.005,6,detail=2)

def music_desk():
    # A freestanding slotted rack, empty for an unaccompanied performance.
    for x in (-.339,.339):
        box('pn_lacquer',x,.269,.932,.031,.222,.113,bevel=.004,detail=2)
        rod('pn_brass',(x,.294,.941),(x,.434,1.08),.005,9,detail=2)
    box('pn_lacquer',0,.245,.977,.776,.176,.021,bevel=.006,detail=1)
    box('pn_felt',0,.227,.988,.750,.102,.003,detail=2)
    box('pn_lacquer',0,.161,.994,.762,.011,.018,bevel=.003,detail=2)
    for z,h in ((1.022,.072),(1.233,.044)):
        box('pn_lacquer',0,.279+(z-.977)*.208,z,.704,.032,h,rx=-.205,bevel=.004,detail=1)
    for x in lin(-.332,.332,11):
        box('pn_lacquer',x,.309,1.132,.031,.026,.168,rx=-.205,bevel=.006,detail=2)
    for x in (-.346,.346):
        box('pn_lacquer',x,.309,1.114,.02,.033,.282,rx=-.205,bevel=.004,detail=2)
    box('pn_brass',0,.150,.985,.713,.003,.002,detail=2)

def tapered_leg(x,y,lo,hi,lower,upper):
    verts=[(x+i*s/2,y+j*s/2,z) for z,s in ((lo,lower),(hi,upper))
           for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
    mesh('pn_lacquer',verts,[(0,3,2,1),(4,5,6,7)]+[
         (k,(k+1)%4,(k+1)%4+4,k+4) for k in range(4)],detail=1)

def supports():
    for x,y in ((-.568,1.861),(.644,.247),(-.644,.247)):
        tapered_leg(x,y,.099,.672,.072,.112)
        box('pn_lacquer',x,y,.639,.166,.198,.071,bevel=.007,detail=1)
        for z,w,h in ((.602,.117,.006),(.103,.077,.023)):
            box('pn_brass',x,y,z,w,w,h,bevel=.001,detail=2)
        cyl('pn_brass',x,y,.080,.030,.032,14,detail=2)
        for s in (-1,1):
            cyl('pn_brass',x+s*.017,y,.034,.034,.024,16,ry=pi/2,detail=2)
            cyl('pn_shadow',x+s*.030,y,.034,.021,.003,16,ry=pi/2,detail=2)
            cyl('pn_brass',x+s*.033,y,.034,.007,.005,10,ry=pi/2,detail=2)
    # Lyre, rigid braces and foot pedals. The moving right pedal is separate.
    for x in (-.111,.111):
        tapered_leg(x,.173,.164,.614,.035,.048)
        rod('pn_brass',(x,.215,.174),(x*2,.556,.654),.006,10,detail=2)
    for x in (-.089,0,.089):
        rod('pn_brass',(x,.139,.15),(x*.723,.154,.621),.0045,8,detail=2)
    box('pn_lacquer',0,.181,.610,.314,.135,.064,bevel=.004,detail=1)
    box('pn_lacquer',0,.165,.156,.291,.095,.068,bevel=.006,detail=1)
    box('pn_brass',0,.116,.177,.263,.003,.005,detail=2)
    box('collision',0,.746,.537,1.46,1.891,1.074,solid=True)
    box('collision',-.27,1.874,.434,.805,.431,.868,solid=True)

def bench():
    with at(0,-.695,0):
        for x in (-.279,.279):
            for y in (-.126,.126):
                tapered_leg(x,y,.008,.424,.036,.053)
                box('pn_brass',x,y,.013,.040,.040,.026,bevel=.001,detail=2)
        box('pn_lacquer',0,0,.397,.644,.323,.081,bevel=.005,detail=1)
        box('pn_brass',0,-.162,.421,.616,.003,.004,detail=2)
        for s in (-1,1):
            cyl('pn_brass',s*.334,0,.394,.021,.034,14,ry=pi/2,detail=2)
            cyl('pn_lacquer',s*.367,0,.394,.040,.031,20,ry=pi/2,detail=2)
            cyl('pn_brass',s*.384,0,.394,.012,.004,14,ry=pi/2,detail=2)
        box('pn_pad',0,0,.471,.679,.350,.079,bevel=.024,detail=1)
        for x in lin(-.254,.254,4):
            for y in (-.087,.087):
                ball('pn_pad',x,y,.505,.085,sy=.086,sz=.018,n=12,detail=2)
        for x in (-.17,0,.17):
            cyl('pn_lacquer',x,0,.513,.009,.007,12,detail=2)
        for s in (-1,1):
            rod('pn_shadow',(-.313,s*.174,.476),(.313,s*.174,.476),.0025,7,detail=2)
            rod('pn_shadow',(s*.339,-.146,.476),(s*.339,.146,.476),.0025,7,detail=2)
        box('collision',0,0,.247,.684,.358,.492,solid=True)

def stage():
    # The stage fits between the two lateral aisles and leaves the original
    # path across the music room clear. Its single 168 mm step is walkable.
    x,y,w,d=5.56,11.09,5.90,5.46
    box('collision',x,y,STEP/2,w,d,STEP,solid=True)
    box('pn_dark',x,y,.072,w-.062,d-.062,.142,detail=1)
    box('pn_shadow',x,y,.135,w-.018,d-.018,.016,detail=1)
    box('pn_brass',x,y,.143,w-.009,d-.009,.004,detail=2)
    box('pn_oak',x,y,.155,w,d,.018,bevel=.004,detail=1)
    box('pn_dark',x,y,.164,w-.005,d-.005,.005,detail=1)
    pitch=d/30
    for j in range(30):
        v=y-d/2+(j+.5)*pitch
        limits=[x-w/2,x-1.61+(j%4)*.559,x+.66+(j%4)*.550,x+w/2]
        for k,(a,b) in enumerate(zip(limits,limits[1:])):
            box(('pn_floorA','pn_floorB','pn_floorC')[(j*2+k*k+j*k)%3],
                (a+b)/2,v,.1669,b-a-.0009,pitch-.001,.0022,detail=1)
    for side in (-1,1):
        box('pn_brass',x+side*(w/2-.048),y,.1686,.005,d-.096,.0012,detail=2)
    box('pn_brass',x,y-d/2+.048,.1686,w-.091,.005,.0012,detail=2)
    # Slender light and vertical joints are recessed beneath the nosing.
    for k in range(7):
        box('pn_lamp',x+(k-3)*.823,y-d/2+.026,.116,.788,.009,.006,detail=2)
    for xx in lin(x-w/2+.096,x+w/2-.096,48):
        box('pn_oak',xx,y-d/2+.026,.068,.113,.011,.091,bevel=.002,detail=2)

def backdrop():
    # Vary the depth of the baffles rather than drawing their rhythm on the wall.
    with at(5.466,13.907,0):
        box('pn_shadow',0,0,1.936,6.742,.121,3.626,detail=1)
        box('collision',0,-.074,1.939,6.746,.278,3.639,solid=True)
        for j in range(9):
            x=(j-4)*.727
            box('pn_inlay',x,-.068,1.949,.719,.020,3.465,detail=1)
        for s in (-1,1):
            box('pn_dark',s*3.296,-.083,1.939,.140,.153,3.627,detail=1)
            box('pn_lamp',s*3.211,-.107,1.94,.015,.018,3.477,detail=1)
            box('pn_slat',s*3.251,-.163,1.942,.054,.010,3.595,detail=1)
        for z in (.222,3.663):
            box('pn_dark',0,-.122,z,6.47,.146,.149,detail=1)
            box('pn_spruce',0,-.198,z,6.464,.009,.136,detail=1)
            box('pn_brass',0,-.203,z-.012,6.461,.003,.009,detail=2)
        box('pn_lamp',0,-.117,3.576,6.402,.026,.022,detail=1)
        for i in range(67):
            t=(i-33)/33
            v=.5*(cos(2.29*pi*t+.22)+sin(.74*pi*t-.56))
            h=1.925+.754*abs(t)+.476*v+.144*cos(3.27*pi*t)
            y=-.078-.006*(i%7)
            w=.048+.012*(i%3==0)
            x=t*3.114
            z=1.938+.168*(cos(.624*pi*t)-.5)+.092*sin(t*1.63*pi)
            box('pn_spruce' if i%4==0 else 'pn_slat',x,y-.037,z,w,.071,h,bevel=.003,detail=1)
            if i%3==0:
                box('pn_brass',x,y-.074,z+h*.5-.037,w-.003,.005,.013,detail=2)
                box('pn_dark',x,y-.074,z-h*.5+.037,w-.003,.005,.009,detail=2)
        for x in (-2.16,0,2.16):
            light(x,-.663,3.696,42,'#FFDFBA',1.51,sy=.307,when='always')

def build():
    stage()
    backdrop()
    with at(5.46,10.19,STEP,ANGLE):
        inst('rc_piano',0,0,0,detail=1)
        keyboard()
    view('music','音乐教室',(2.17,9.081,1.62),(5.43,10.52,1.16),fov=74,area='艺术楼',
         note='音乐教室按艺术教学用途设置。可从两侧踏上木台、坐上琴凳或弹琴。房间位置与陈设按空间推测。')
