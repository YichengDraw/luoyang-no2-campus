"""Small-scale transport observed at the Fengbei Road entrance.

The car, step-through bicycle and electric scooter are original, unbranded
models. The view into campus is along +Y. A bicycle's local origin is on the
ground midway between the two hubs and its front wheel points along +Y.
Static parking and mobile props share the same authored geometry.
"""
from geom import *


def _paint():
    mat('mob_frame','#29555B',.286,.50,kind='metal',scale=.6)
    mat('mob_red','#BE2125',.225,.40,kind='metal',scale=2.1)
    mat('mob_stop','#860E1A',.20,.39,kind='glass')
    mat('mob_lens','#CB2426',.157,.23,kind='glass',emit=.075)
    mat('mob_gold','#F1A340',.19,.20,kind='glass')
    mat('mob_shade','#283842',.073,.66,kind='glass')
    mat('mob_tire','#262928',.686,.02,kind='rubber',scale=.42)
    mat('mob_trim','#34393C',.38,.43,kind='metal',scale=.55)


def _wheel(matname,x,y,z,outer,radial,width,*,n=36,m=8,a=0,b=2*pi,detail=0):
    """Shaped tyre/rim rolled around an axle parallel to local X."""
    v=[];f=[]
    for i in range(n+1):
        t=a+(b-a)*i/n
        for j in range(m):
            p=2*pi*j/m;r=outer-radial+radial*cos(p)
            v.append((x+width*.5*sin(p),y+r*cos(t),z+r*sin(t)))
            if i:
                q=(i-1)*m+j;u=(i-1)*m+(j+1)%m
                f.append((q,q+m,u+m,u))
    mesh(matname,v,f,detail=detail,smooth=True)


def _tubes(col,lines,r,quality=5,detail=1):
    """Thin grouped steel tubes, cables or spokes, kept in one mesh."""
    v=[];f=[]
    def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
    def unit(a):
        d=max(.000001,sqrt(sum(q*q for q in a)))
        return tuple(q/d for q in a)
    for line in lines:
        base=len(v);guide=None
        for i,p in enumerate(line):
            t=unit(vec(line[max(0,i-1)],line[min(len(line)-1,i+1)]))
            if guide is None:guide=(0,0,1) if abs(t[2])<.85 else (0,1,0)
            # Carry the previous ring's second axis onto the next cross
            # section. Reversing this cross product flips adjacent rings.
            a=unit(cross(guide,t));guide=unit(cross(t,a))
            for j in range(quality):
                h=2*pi*j/quality
                v.append(tuple(p[k]+r*(a[k]*cos(h)+guide[k]*sin(h)) for k in range(3)))
                if i:
                    q=base+(i-1)*quality+j;u=base+(i-1)*quality+(j+1)%quality
                    f.append((q,u,u+quality,q+quality))
    if v:mesh(col,v,f,smooth=True,detail=detail)


def _outline(x,y,z,w,d,s):
    pts=[(-w/2+s,-d/2),(w/2-s,-d/2),(w/2,-d/2+s),(w/2,d/2-s),
         (w/2-s,d/2),(-w/2+s,d/2),(-w/2,d/2-s),(-w/2,-d/2+s)]
    return [(x+a,y+b,z) for a,b in pts]


def _loft(col,levels,detail=0,smooth=True):
    pts=[];f=[];n=len(levels[0])
    for j,r in enumerate(levels):
        assert len(r)==n
        pts.extend(r)
        if j:
            for i in range(n):
                a=(j-1)*n+i;b=(j-1)*n+(i+1)%n
                f.append((a,b,b+n,a+n))
    for i in range(1,n-1):
        f.append((0,i+1,i))
        a=n*(len(levels)-1)
        f.append((a,a+i,a+i+1))
    mesh(col,pts,f,smooth=smooth,detail=detail)


def _basket(y,z,w=.355,d=.265,h=.236):
    """Open, tapered wire basket with a rolled rim."""
    low=_outline(0,y,z,w-.087,d-.042,.027)
    high=_outline(0,y,z+h,w,d,.042)
    _tubes('mob_trim',[low+[low[0]],high+[high[0]]]+[[low[j],high[j]] for j in range(8)],.005,5,0)
    bars=[]
    for u in lin(.18,.82,4):
        row=[lerp(a,b,u) for a,b in zip(low,high)]
        bars.append(row+[row[0]])
    for j in (0,2,4,6):
        k=(j+1)%8
        for u in lin(.07,.93,10 if j in (0,4) else 8):
            bars.append([lerp(low[j],low[k],u),lerp(high[j],high[k],u)])
    _tubes('mob_trim',bars,.00185,4,1)
    box('mob_trim',0,y,z-.003,w-.089,d-.042,.009,bevel=.004)
    for x in (-.089,.089):
        rod('mob_trim',(x,y-.015,z),(x*.55,y-.044,z-.061),.006,7,detail=1)
    box('mob_trim',0,y-(d-.016)*.5,z+h*.5,.146,.019,.107,detail=1,rx=.079)


def _spoked_wheel(y,front=False):
    z=.339
    _wheel('mob_tire',0,y,z,.339,.020,.042,n=44)
    _wheel('alu',0,y,z,.304,.009,.027,n=40,m=6)
    for s in (-1,1):
        _wheel('cream',.0207*s,y,z,.321,.0018,.002,n=44,m=4,detail=2)
    cyl('alu',0,y,z,.024,.121,14,ry=pi/2)
    spokes=[]
    for i in range(28):
        u=i*pi/14+(0 if front else .28)
        phi=u+(.38 if i%4<2 else -.38)
        spokes.append([((.032 if i%2 else -.032),y+.024*cos(phi),z+.024*sin(phi)),
                       (0,y+.295*cos(u),z+.295*sin(u))])
    _tubes('alu',spokes,.00162,4,1)
    for s in (-1,1):
        cyl('steel',s*.066,y,z,.012,.016,6,ry=pi*.5,detail=2)
    a=.44 if front else 2.19
    box('mob_gold',.002,y+.249*cos(a),z+.249*sin(a),.006,.076,.016,
        rx=a+pi/2,bevel=.002,detail=2)
def _guard(y,front=False):
    z=.339
    # Rolled mudguards stop short of the ground.
    a,b=(.60,3.60) if front else (-.10,3.775)
    _wheel('mob_frame',0,y,z,.362,.006,.058,a=a,b=b,n=25,m=6)
    for s in (-1,1):
        ty=.76 if front else 3.33
        rod('alu',(s*.051,y,z),(s*.025,y+.352*cos(ty),z+.352*sin(ty)),.0035,6,detail=1)


def _cycle():
    rear=-.543;front=.543
    inst('rim_rear',0,rear,.339)
    inst('rim_front',0,front,.339)
    _guard(rear)
    _guard(front,True)
    # Sloping step-through frame and tapered head tube.
    crank=(0,-.066,.287)
    top=(0,-.226,.759)
    head=(0,.394,.771)
    stem=(0,.433,.618)
    rod('mob_frame',crank,top,.022,12)
    rod('mob_frame',stem,head,.029,12)
    path('mob_frame',[crank,(0,.136,.324),(0,.244,.40),(0,.439,.65)],.026,10)
    path('mob_frame',[(0,-.162,.536),(0,.063,.487),(0,.173,.514),head],.016,9)
    for s in (-1,1):
        h=(.052*s,rear,.339)
        rod('mob_frame',h,(.029*s,-.066,.287),.012,8)
        rod('mob_frame',h,(.016*s,-.208,.721),.011,8)
        path('mob_frame',[(.054*s,front,.339),(.049*s,.491,.385),(.046*s,.437,.609),stem],.013,9)
        rod('alu',(.048*s,.554,.354),(.13*s,.586,.728),.0045,6,detail=1)
    cyl('alu',*crank,.038,.13,16,ry=pi/2)
    _wheel('alu',.070,-.066,.287,.091,.013,.016,n=22,m=5,detail=1)
    _wheel('mob_trim',.070,rear,.339,.049,.012,.018,n=18,m=5,detail=1)
    for s in (-1,1):
        rod('mob_trim',(.073,rear,.339+.044*s),(.073,-.066,.287+.081*s),.005,6,detail=1)
        end=(.086*s,-.066+.108*s,.287+.124*s)
        rod('alu',(.086*s,-.066,.287),end,.012,8,detail=1)
        box('mob_tire',.136*s,end[1],end[2],.108,.078,.024,bevel=.004)
        box('mob_gold',.136*s,end[1]+.039,end[2],.083,.004,.011,detail=2)
    beam('mob_frame',(.085,rear,.382),(.085,-.029,.381),.031,.041,detail=1,bevel=.007)
    # Saddle and front steering use distinct cockpit geometry.
    rod('alu',top,(0,-.257,.861),.014,10)
    _loft('mob_tire',[_outline(0,-.247,.85,.144,.203,.044),
                      _outline(0,-.258,.884,.190,.219,.034),
                      _outline(0,-.263,.905,.176,.193,.04)])
    ball('mob_tire',0,-.155,.879,.049,sy=.110,sz=.024,n=10)
    rod('alu',head,(0,.342,1.011),.015,12)
    beam('mob_frame',(0,.343,1.011),(0,.395,1.023),.03,.035,bevel=.004)
    bends=[(-.292,.267,1.084),(-.173,.326,1.082),(-.12,.383,1.024),(0,.395,1.023),
           (.12,.383,1.024),(.173,.326,1.082),(.292,.267,1.084)]
    _tubes('alu',[bends],.0126,8,0)
    for s in (-1,1):
        rod('mob_tire',(.182*s,.321,1.082),(.292*s,.267,1.084),.0185,9)
        rod('mob_trim',(.184*s,.32,1.068),(.268*s,.325,1.059),.007,6,detail=1)
        _tubes('mob_trim',[[ (.173*s,.328,1.071),(.115*s,.399,.962),(.086*s,.416,.873),
                             (.059*s,.389,.760),(.034*s,.453,.62)]],.0026,4,1)
    cyl('alu',-.164,.339,1.096,.026,.033,14,detail=1)
    ball('steel',-.164,.339,1.114,.026,sz=.011,n=10,detail=1)
    _basket(.616,.729)
    cyl('mob_trim',0,.767,.823,.037,.061,14,rx=pi/2)
    cyl('white',0,.802,.823,.031,.014,14,rx=pi/2,detail=1)
    # Rear rack, tie bar and reflector.
    lines=[]
    for s in (-1,1):
        x=.078*s
        lines.extend([[(.052*s,rear,.34),(x,-.675,.727)],[(x,-.717,.727),(x,-.348,.727),
                      (.021*s,-.22,.675)]])
    for y in lin(-.711,-.352,5):lines.append([(-.078,y,.727),(.078,y,.727)])
    _tubes('alu',lines,.006,6,0)
    box('mob_lens',0,-.721,.713,.112,.021,.046,bevel=.007)


def _scooter():
    """Compact electric commuter. Centre stand rests on the pavement."""
    z=.252
    for y in (-.554,.554):
        _wheel('mob_tire',0,y,z,.252,.046,.105,n=32,m=8)
        _wheel('alu',0,y,z,.171,.012,.078,n=30,m=6)
        rear=y<0
        r=.125 if rear else .055
        cyl('mob_trim',0,y,z,r,.099,18,ry=pi/2)
        cyl('steel',0,y,z,.024,.212,9,ry=pi/2,detail=1)
        if not rear:
            cyl('steel',-.046,y,z,.104,.009,20,ry=pi/2,detail=1)
        else:
            cyl('frame',.055,y,z,.103,.017,20,ry=pi/2,detail=1)
        spokes=[]
        for j in range(7):
            a=j*2*pi/7
            spokes.append([(0,y+r*.88*cos(a),z+r*.88*sin(a)),
                           (0,y+.16*cos(a+.21),z+.16*sin(a+.21))])
        _tubes('steel',spokes,.013,6,1)
        _wheel('mob_trim' if rear else 'white',0,y,z,.285,.011,.148,
               n=20,m=6,a=-.35 if rear else .59,b=3.59)
    # Narrow footwell, non-slip tread and framed battery housing.
    _loft('mob_trim',[_outline(0,.008,.106,.272,.557,.065),
                      _outline(0,.017,.139,.363,.632,.076),
                      _outline(0,.024,.204,.389,.673,.059)])
    _loft('white',[_outline(0,.023,.172,.38,.685,.063),
                   _outline(0,.028,.196,.392,.681,.071),
                   _outline(0,.03,.237,.369,.642,.064)])
    box('mob_tire',0,.115,.239,.328,.407,.017,bevel=.015)
    for x in (-.141,-.114,-.087,-.06,.06,.087,.114,.141):
        box('mob_trim',x,.106,.25,.013,.32,.008,bevel=.003,detail=2)
    _loft('white',[_outline(0,-.183,.204,.255,.267,.056),
                   _outline(0,-.192,.414,.303,.196,.037),
                   _outline(0,-.238,.536,.329,.297,.059),
                   _outline(0,-.357,.565,.331,.568,.063),
                   _outline(0,-.372,.629,.375,.669,.091),
                   _outline(0,-.371,.672,.348,.638,.097)])
    _loft('mob_tire',[_outline(0,-.368,.666,.352,.652,.119),
                      _outline(0,-.367,.705,.379,.663,.109),
                      _outline(0,-.374,.751,.354,.627,.110),
                      _outline(0,-.392,.763,.319,.588,.102)])
    for s in (-1,1):
        beam('mob_trim',(.107*s,-.551,z),(.107*s,-.182,.252),.041,.053,detail=1)
        a=(.105*s,-.562,.279);b=(.131*s,-.411,.564)
        rod('alu',a,b,.014,9)
        spring=[]
        for j in range(63):
            t=j*2*pi/8
            mid=lerp(a,b,.09+.83*j/62)
            spring.append(add(mid,(.021*cos(t),.0187*sin(t),-.00987*sin(t))))
        _tubes('mob_trim',[spring],.0048,5,2)
        rod('mob_trim',(.139*s,-.209,.342),(.139*s,-.331,.312),.022,10,detail=1)
        rod('mob_gold',(.162*s,-.263,.498),(.162*s,-.186,.492),.009,8,detail=1)
        _tubes('alu',[[ (.156*s,-.481,.606),(.189*s,-.636,.711),
                         (.158*s,-.729,.724),(.055*s,-.748,.727)]],.012,7,1)
    box('mob_lens',0,-.706,.63,.172,.029,.05,bevel=.018)
    for x in (-.119,.119):box('mob_gold',x,-.677,.617,.048,.053,.036,bevel=.009)
    # Deployed centre stand and kick pad.
    _tubes('mob_trim',[[(-.147,-.349,.017),(-.11,-.327,.027),(-.079,-.208,.19),
                         (.079,-.208,.19),(.11,-.327,.027),(.148,-.349,.017)],
                        [(-.092,-.286,.086),(.092,-.286,.086)],
                        [(-.088,-.288,.082),(-.213,-.399,.022)]],.012,8,0)
    for x in (-.133,.133):box('mob_trim',x,-.348,.009,.047,.061,.018,bevel=.004)
    box('mob_tire',-.207,-.4,.019,.094,.041,.024,detail=1,bevel=.006)
    # Fairing sweeps up to meet the fork crown. An open basket sits above it.
    _loft('white',[_outline(0,.257,.196,.322,.154,.051),
                   _outline(0,.265,.307,.361,.125,.051),
                   _outline(0,.336,.546,.392,.141,.052),
                   _outline(0,.369,.624,.399,.165,.058),
                   _outline(0,.366,.707,.286,.139,.057)])
    _loft('mob_trim',[_outline(0,.198,.254,.29,.02,.008),
                      _outline(0,.2,.31,.312,.019,.008),
                      _outline(0,.262,.544,.342,.022,.008),
                      _outline(0,.281,.624,.313,.019,.008)],detail=1)
    for s in (-1,1):
        a=(.087*s,.554,z);b=(.077*s,.431,.543)
        rod('alu',a,b,.019,9);rod('mob_trim',a,lerp(a,b,.62),.029,9)
        rod('mob_gold',(.116*s,.508,.353),(.116*s,.482,.426),.011,7,detail=1)
        rod('alu',(.065*s,.404,.617),(.128*s,.622,.574),.008,6,detail=1)
    rod('mob_trim',(0,.454,.461),(0,.324,.957),.031,11)
    _basket(.604,.582,.396,.287,.278)
    # Handlebar with switches, polished mirrors, speedometer and headlight.
    _loft('white',[_outline(0,.339,.878,.193,.144,.055),
                   _outline(0,.343,.941,.347,.177,.073),
                   _outline(0,.335,1.005,.293,.168,.060),
                   _outline(0,.338,1.019,.235,.155,.048)])
    box('mob_shade',0,.302,1.018,.15,.091,.02,rx=.14,bevel=.008,detail=1)
    ball('steel',0,.423,.955,.106,sy=.04,sz=.062,n=14)
    ball('white',0,.45,.96,.092,sy=.018,sz=.049,n=14)
    for s in (-1,1):
        rod('mob_trim',(.126*s,.349,.964),(.309*s,.277,.976),.019,9)
        rod('mob_tire',(.22*s,.315,.967),(.322*s,.276,.976),.023,9)
        box('mob_trim',.196*s,.322,.961,.05,.067,.062,bevel=.015)
        _tubes('alu',[[ (.19*s,.336,.973),(.222*s,.364,.942),(.314*s,.337,.937)]],.0065,6,1)
        _tubes('mob_trim',[[ (.18*s,.355,.964),(.223*s,.363,1.13),(.284*s,.355,1.169)]],.0077,7,1)
        ball('mob_trim',.312*s,.353,1.179,.068,sy=.024,sz=.043,n=12,rz=.18*s,detail=1)
        ball('mirror',.315*s,.341,1.18,.062,sy=.018,sz=.037,n=12,rz=.18*s,detail=1)


def _boxcase(col):
    _loft(col,[_outline(0,-.756,.706,.274,.266,.053),
               _outline(0,-.768,.759,.379,.324,.071),
               _outline(0,-.765,.882,.418,.338,.077),
               _outline(0,-.749,.941,.368,.295,.067),
               _outline(0,-.749,.968,.306,.233,.055)])
    box('mob_lens',0,-.932,.856,.266,.018,.051,bevel=.008)
    box('mob_trim',0,-.945,.873,.053,.019,.038,bevel=.004,detail=2)
    seam=_outline(0,-.765,.869,.421,.344,.077)
    _tubes('mob_trim',[seam+[seam[0]]],.008,6,1)



def _car_wheel(x,y):
    s=1 if x>0 else -1;z=.311
    _wheel('mob_tire',x,y,z,.311,.064,.202,n=40,m=10)
    _wheel('alu',x+.077*s,y,z,.206,.014,.045,n=34,m=6)
    cyl('mob_trim',x,y,z,.188,.134,30,ry=pi/2)
    cyl('frame',x+.073*s,y,z,.157,.009,24,ry=pi/2,detail=1)
    cyl('alu',x+.089*s,y,z,.053,.038,18,ry=pi/2,detail=1)
    for k in range(5):
        t=k*2*pi/5+.11
        for sign in (-1,1):
            a=(x+.093*s,y+.044*cos(t),z+.044*sin(t))
            b=(x+.091*s,y+.188*cos(t+.153*sign),z+.188*sin(t+.153*sign))
            beam('steel',a,b,.023,.026,bevel=.003,detail=1)
        cyl('mob_trim',x+.106*s,y+.034*cos(t),z+.034*sin(t),.005,.011,6,ry=pi/2,detail=2)
    for dx in (-.053,0,.053):
        _wheel('mob_trim',x+dx,y,z,.3117-.009*int(dx!=0),.0024,.006,n=44,m=4,detail=2)



def _surface(col,rows,reverse=False,detail=0):
    """Strip surface with consistently oriented quads."""
    vertices=[];faces=[];n=len(rows[0])
    for k,row in enumerate(rows):
        assert len(row)==n
        vertices.extend(row)
        if k:
            for i in range(n-1):
                a=(k-1)*n+i
                face=(a,a+1,a+n+1,a+n)
                faces.append(face[::-1] if reverse else face)
    mesh(col,vertices,faces,smooth=True,detail=detail)


def _cabin():
    # Each transverse profile is shared by the metalwork and the glass.
    # A thin curved windscreen follows the same surface above the front deck.
    sections=[(-2.102,.674,.884,.643,.916),(-2.046,.741,.891,.697,1.013),
              (-1.895,.786,.905,.671,1.214),(-1.715,.796,.906,.667,1.395),
              (-1.613,.796,.901,.654,1.438),(-1.441,.804,.894,.647,1.464),
              (-1.177,.802,.88,.649,1.481),(-.671,.802,.871,.653,1.493),
              (-.284,.796,.846,.646,1.487),(.154,.794,.842,.643,1.449),
              (.314,.79,.843,.65,1.381),(.712,.789,.847,.689,1.13),
              (1.062,.778,.843,.719,.931),(1.174,.733,.847,.698,.893)]
    def dims(y):
        for a,b in zip(sections,sections[1:]):
            if a[0]<=y<=b[0]:return lerp(a,b,(y-a[0])/(b[0]-a[0]))[1:]
        return sections[0 if y<0 else -1][1:]
    def side(s,y,v,depth=0):
        w,b,k,h=dims(y)
        x=w+(k-w)*v+.018*sin(pi*v)
        return (s*(x+depth),y,b+v*(h-.014-b))
    def upper(y,u,offset=0):
        w,b,k,h=dims(y)
        return (k*u,y,h-.014+.042*(1-u*u)+offset)
    def section(y):
        w,b,k,h=dims(y)
        return ([(-w+.032,y,b-.049)]+[side(-1,y,t) for t in (0,.092,.46,.84,.965)]+
                [upper(y,t) for t in (-1,-.965,-.75,-.40,0,.40,.75,.965,1)]+
                [side(1,y,t) for t in (.965,.84,.46,.092,0)]+[(w-.032,y,b-.049)])
    _loft('mob_red',[section(y) for y in sorted(set([r[0] for r in sections]+lin(-2.085,1.135,19)))])
    # The front and rear windows curve towards the A and C pillars.
    for front,y0,y1 in ((True,.174,1.079),(False,-2.065,-1.688)):
        ys=sorted(set([r[0] for r in sections if y0<r[0]<y1]+lin(y0,y1,13)))
        panes=[]
        for y in ys:
            d=min(y-y0,y1-y)
            wide=.926-.062*max(0,1-d/.071)**2
            panes.append([upper(y,u,.009) for u in lin(-wide,wide,13)])
        _surface('mob_shade',panes)
        _tubes('mob_trim',[panes[0],panes[-1],[r[0] for r in panes],[r[-1] for r in panes]],.009,6,1)
        if not front:
            bars=[[upper(y,u,.011) for u in lin(-.899,.899,11)] for y in lin(-2.019,-1.736,9)]
            _tubes('frame',bars,.00088,4,2)
    for s in (-1,1):
        # Thin weather strips around recessed windows. The dark B pillar
        # sits flush with adjacent glazing rather than standing out as a rod.
        panels=[(-1.572,-1.345,-.417,-.493,'mob_shade'),
                (-.429,-.505,-.271,-.351,'mob_trim'),
                (-.283,-.363,.988,.159,'mob_shade')]
        for L0,L1,R0,R1,matname in panels:
            rows=[]
            for t in (0,.035,.086,.23,.410,.642,.837,.943,.978,1):
                corner=max(0,1-min(t,1-t)/.11)**2*(.042 if matname=='mob_shade' else .004)
                yl=(1-t)*L0+t*L1+corner
                yr=(1-t)*R0+t*R1-corner
                ys=sorted(set(lin(yl,yr,15)))
                rows.append([side(s,y,.047+t*.876,.009 if matname=='mob_shade' else .010) for y in ys])
            _surface(matname,rows,reverse=s<0)
            if matname=='mob_shade':
                edges=[rows[0],rows[-1],[r[0] for r in rows],[r[-1] for r in rows]]
                _tubes('mob_trim',edges,.0115,6,1)
        _tubes('alu',[[side(s,y,.054,.012) for y in lin(-1.576,.989,26)]],.007,6,1)
    for x in (-.69,.12):
        wiper=[upper(y,x+.502*(y-.913)/.087,.021) for y in lin(.915,1.00,7)]
        _tubes('mob_trim',[wiper,[(wiper[0][0],1.058,.922),wiper[2]]],.008,6,1)
    # Rear vitreous panel with a wiper arm anchored against its black frit.
    arm=[upper(-2.024+.061*t,-.09-.475*t,.031) for t in lin(0,1,6)]
    blade=[upper(-1.979+.029*t,-.822+.589*t,.021) for t in lin(0,1,8)]
    _tubes('mob_trim',[arm,blade],.009,6,1)
    ball('mob_trim',*arm[0],.021,sy=.019,sz=.021,n=10,detail=1)
    for s in (-1,1):
        _tubes('mob_trim',[[upper(y,s*.974,.007) for y in lin(-1.677,.145,21)]],.006,6,1)

    # The small overhang follows the rounded crown of the roof.
    sections=[]
    for y,w,z,d in [(-1.832,.548,1.409,.011),(-1.824,.616,1.41,.023),
                    (-1.792,.66,1.412,.031),(-1.733,.684,1.419,.043),
                    (-1.642,.68,1.434,.057),(-1.523,.652,1.445,.061)]:
        def arch(t,offset):return (t*w,y,z+.042*(1-t*t)+offset)
        sections.append([arch(t,.0) for t in lin(-1,1,13)]+[arch(t,-d) for t in lin(.997,-.997,13)])
    _loft('mob_red',sections)
    _surface('mob_stop',[[(x,-1.834,1.441-.131*x*x+d) for x in lin(-.252,.252,13)] for d in (-.018,.008)],detail=1)
    _surface('mob_lens',[[(x,-1.836,1.441-.131*x*x+d) for x in lin(-.232,.232,13)] for d in (-.012,.003)],detail=1)


def _headlamp(s):
    bands=[(.398,2.201,.611,.048),(.463,2.197,.62,.094),
           (.595,2.186,.63,.126),(.711,2.157,.645,.128),
           (.781,2.093,.666,.123),(.818,1.992,.689,.104),(.844,1.882,.724,.037)]
    def curve(v,r=0):
        row=[]
        for i,(x,y,z,h) in enumerate(bands):
            a=i/(len(bands)-1)*pi*.5
            d=r+.015*(1-v*v)
            row.append((s*(x+d*sin(a)),y+d*cos(a),z+v*h*.5))
        return row
    _surface('mob_trim',[curve(-1),curve(0),curve(1)],s>0)
    _surface('steel',[curve(v,.007) for v in (-.88,-.55,0,.48,.89)],s>0)
    _surface('white',[curve(v,.011)[1:-1] for v in (.28,.57)],s>0,1)
    _surface('mob_gold',[curve(v,.012)[-4:] for v in (-.56,-.32)],s>0,1)
    for x,y,z in ((.522,2.208,.623),(.656,2.195,.636)):
        ball('steel',s*x,y,z,.058,sy=.021,sz=.042,n=12,detail=1)
        ball('white',s*x,y+.01,z,.038,sy=.015,sz=.031,n=10,detail=1)


def _coachwork(sections):
    """Close the rear with a contoured metal skin. Return its arc coordinate
    map for the lamp seals, hatch seam, handles and bumper mouldings."""
    m=len(sections[0])
    verts=[];faces=[]
    def push(v):
        verts.append(v)
        return len(verts)-1

    # Each cross section covers the underbody, its shoulders and the deck.
    # Along the last 41 cm the deep part of the bumper protrudes below
    # the hatch, while its lower valance curves back towards the axle.
    def bend(x,y,z):
        k=max(0.,min(1.,(-1.76-y)/.410))
        dz=(.046*max(0.,(.34-z)/.1)**2-.015*math.exp(-((z-.407)/.065)**2)+
            .011*math.exp(-((z-.560)/.13)**2)+.032*max(0.,(z-.718)/.136)**2)
        return (x,y+k*k*(dz+.032*(x/.70)**2),z)
    for k,ring in enumerate(sections):
        for i,v in enumerate(ring):
            push(bend(*v))
            if k:
                a=(k-1)*m+i;b=(k-1)*m+(i+1)%m
                faces.append((a,b,b+m,a+m))
    a=(len(sections)-1)*m
    for i in range(1,m-1):faces.append((a,a+i,a+i+1))

    # Match the shell vertices at both returns. The triangular deck lip
    # closes at the central crown of the boot.
    previous=None
    for i in range(m//2):
        x,y,z=sections[0][-1-i]
        row=[i]+[push(bend(x*q,y,z)) for q in (-.92,-.78,-.58,-.32,0,.32,.58,.78,.92)]+[m-1-i]
        if previous:
            faces.extend((a,b,d,c) for a,b,c,d in zip(previous,previous[1:],row,row[1:]))
        previous=row
    faces.extend((a,b,m//2) for a,b in zip(previous,previous[1:]))
    mesh('mob_red',verts,faces,smooth=True)

    # u=0 is the hatch centre, |u|=1 the first curved return. Each
    # subsequent unit traverses one of the body sections round the corner.
    def flank(k,z):
        row=sections[k]
        for j in range(1,m//2+1):
            a,b=row[-j],row[-j-1]
            if z<=b[2]:
                return lerp(a,b,max(0.,(z-a[2])/(b[2]-a[2])))
        raise ValueError(('hatch',k,z))
    def position(u,z):
        k=max(0,int(u)-1)
        x,y,_=flank(k,z)
        if u<=1:
            x*=u
        else:
            x,y,_=lerp((x,y,z),flank(k+1,z),u-1-k)
        return bend(x,y,z)
    def skin(u,z,d=.004):
        t=abs(u)
        x,y,_=position(t,z)
        a,b,_=position(max(0.,t-.025),z)
        c,e,_=position(t+.025,z)
        inv=d/max(1e-8,hypot(c-a,e-b))
        return ((1 if u>=0 else -1)*(x+(e-b)*inv),y-(c-a)*inv,z)
    return skin


def _tail(skin):
    """A wrap-around brake and reversing lamp, tailgate and lower valance."""
    def band(s,coords,v,d):
        return [skin(s*u,z+h*v*.5,d) for u,z,h in coords]
    for s in (-1,1):
        lamp=[(.566,.688,.037),(.59,.693,.069),(.641,.696,.092),(.795,.703,.106),
              (.945,.711,.128),(1,.714,.136),(2,.720,.139),(3,.727,.148),
              (4,.735,.151),(5,.752,.143),(6,.765,.137),(6.76,.784,.089),(7.0,.811,.017)]
        def row(t,d=0):
            return band(s,lamp,t,d+.006*(1-t*t))
        # Recessed dark edging around the red lens, with the white
        # reversing strip contained in its inner half.
        def lens(col,ts,d,sl=slice(None),detail=0):
            _surface(col,[row(t,d)[sl] for t in ts],s<0,detail)
        lens('mob_trim',(-1,-.85,0,.85,1),.004)
        lens('mob_stop',(-.91,-.68,-.1,.67,.91),.009)
        lens('mob_lens',(.12,.26,.63,.735),.011,slice(1,-1),1)
        lens('white',(-.62,-.43),.012,slice(2,7),1)
        lens('mob_gold',(-.59,-.367),.012,slice(7,11),1)
        # The rear panel gap continues through the tail-lamp joints.
        cut=[skin(s*t,z,d) for t,z,d in [(.737,.493,.006),(.801,.505,.007),(.822,.556,.007),
             (.804,.631,.007),(.794,.649,.012),(.795,.703,.021),(.795,.761,.013),
             (.796,.785,.007),(.911,.798,.007),(1.16,.811,.007),(2.09,.829,.006),
             (3.53,.858,.006),(4.52,.879,.006)]]
        _tubes('mob_trim',[cut],.0035,5,1)
        mark=[(.76,.398,.012),(.809,.397,.026),(.971,.401,.033),
              (1.8,.407,.032),(2.8,.411,.029),(3.8,.421,.006)]
        for matname,w,d in [('mob_trim',1.3,.004),('mob_stop',1,.009),('mob_lens',.53,.011)]:
            _surface(matname,[band(s,mark,v,d) for v in (-w,0,w)],s<0,1)
        for u in (.436,.973):
            x,y,z=skin(s*u,.45,.0055)
            cyl('mob_trim',x,y,z,.012,.005,12,rx=pi/2,detail=2)
            cyl('mob_red',x,y-.003,z,.0095,.004,12,rx=pi/2,detail=2)

    def strip(col,profile,d=.006,level=1):
        _surface(col,[[skin(u,h,d) for u in lin(-w,w,21)] for h,w in profile],detail=level)
    _tubes('mob_trim',[[skin(u,.488+.005*(u/.737)**2,.005) for u in lin(-.737,.737,17)]],.0037,5,1)
    # A shallow registration-plate recess and a small release under the lip.
    strip('mob_stop',[(.532,.374),(.543,.405),(.678,.465),(.709,.418)],.004)
    strip('mob_trim',[(.696,.179),(.708,.234),(.724,.241)],.013)
    strip('mob_red',[(.713,.435),(.727,.536),(.742,.495)],.014)
    strip('alu',[(.725,.514),(.732,.521)],.017)
    strip('mob_trim',[(.262,.948),(.287,1.26),(.321,1.60),(.357,.96)],.007,0)
    _tubes('mob_trim',[[skin(u,.352-.015*max(0,abs(u)-.75),.0085) for u in lin(-1.55,1.55,25)]],.0085,6,1)
    for u in (-.658,-.429,-.162,.162,.429,.658):
        _tubes('black',[[skin(u,z,.011) for z in (.269,.286,.307,.332)]],.008,5,2)


def _car():
    """Original five-door silhouette, based on the red hatchback at the gate."""
    # Transverse sections (Y, half width, deck height). Deck and shoulder
    # lines include both the rear quarter panel and the bonnet.
    profile=[(-2.17,.617,.807),(-2.155,.677,.852),(-2.13,.727,.877),(-2.087,.764,.894),
             (-2.017,.798,.905),(-1.943,.823,.911),(-1.812,.851,.923),(-1.731,.873,.936),(-1.39,.881,.942),(-.761,.872,.905),(-.341,.862,.887),
             (.313,.866,.874),(.941,.878,.877),(1.328,.881,.885),(1.707,.856,.823),
             (1.938,.822,.791),(2.087,.765,.748),(2.162,.692,.688),(2.18,.553,.582)]
    def scale_at(y):
        for a,b in zip(profile,profile[1:]):
            if a[0]<=y<=b[0]:return lerp(a,b,(y-a[0])/(b[0]-a[0]))[1:]
        return profile[0 if y<0 else -1][1:]
    ys=[u[0] for u in profile]
    axles=(-1.332,1.309)
    for y in axles:
        ys.extend(y+.36*cos(i*pi/12) for i in range(13))
        for k in (-1,1):ys.extend([y+.367*k,y+.379*k])
    levels=[]
    for y in sorted(set(ys)):
        w,h=scale_at(y)
        a=min(abs(y-o) for o in axles)
        lo=.186+.057*max(0,(abs(y)-1.91)/.26)
        if a<=.36:
            lo=.311+sqrt(max(0,.36**2-a**2))
        elif a<.372:
            lo=.311-(a-.36)*9.1
        belt=min(lo+(h-lo)*.68,h-.112)
        heel=min(lo+.066,belt-.013)
        left=[(-w+.084,y,lo),(-w+.026,y,lo+.026),(-w+.009,y,heel)]
        left+=[(-w+.0024*(1-t),y,heel+(belt-heel)*t) for t in (.22,.374,.566,.733,1)]
        left+=[(-w+.006,y,h-.089),(-w+.026,y,h-.048),(-w+.073,y,h-.018),(-w+.18,y,h-.005)]
        levels.append(left+[(0,y,h+.017)]+[(-a,b,c) for a,b,c in reversed(left)])
    skin=_coachwork(levels)
    _tail(skin)
    box('mob_trim',0,-.03,.288,1.182,4.137,.208,bevel=.08)
    for y in axles:
        for s in (-1,1):
            x=s*.742
            _car_wheel(x,y)
            # Inset arch liner and painted lip. The tyre stays inside the lip.
            cyl('mob_tire',s*.606,y,.344,.266,.05,24,ry=pi/2)
            _wheel('mob_trim',s*.717,y,.311,.362,.011,.191,n=24,m=6,a=0,b=pi,detail=1)
            arch=[(s*(scale_at(y+.355*cos(t))[0]-.013),y+.355*cos(t),.311+.362*sin(t))
                  for t in lin(0,pi,19)]
            _tubes('mob_red',[arch],.018,7,1)
    _cabin()
    for s in (-1,1):
        # Side panels split at front jamb, B-pillar and rear wheel well.
        lines=[]
        for y,y0,lo in ((-1.266,-1.019,.557),(-.288,-.226,.247),(.963,.766,.251)):
            w,h=scale_at(y)
            sec=[(s*(w-.038),y,h-.026),(s*(w-.003),y,h-.088),
                 (s*(scale_at(y+.025)[0]+.004),y+.025,.664),
                 (s*scale_at(y0)[0],y0,max(.36,lo)),(s*(scale_at(y0)[0]-.012),y0,lo)]
            if lo>=.5:sec=sec[:-1]
            lines.append(sec)
        lines.append([(s*.863,-.936,.217),(s*.857,.214,.208),(s*.868,.926,.218)])
        _tubes('mob_trim',lines,.0048,5,1)
        _tubes('mob_red',[[ (s*(w-.003),y,h-.125) for y,w,h in profile[7:15]]],.009,6,1)
        for y in (-.981,-.084):
            w,h=scale_at(y)
            ball('mob_trim',s*(w-.001),y,h-.153,.011,sy=.082,sz=.025,n=10,detail=1)
            box('mob_red',s*(w+.015),y,h-.149,.025,.167,.027,bevel=.011,detail=1)
        beam('mob_trim',(.774*s,.786,.956),(.941*s,.722,1.043),.042,.039)
        ball('mob_trim',.967*s,.719,1.053,.12,sy=.077,sz=.051,n=12)
        ball('mob_red',.97*s,.739,1.083,.116,sy=.068,sz=.048,n=12)
        ball('mirror',.975*s,.661,1.053,.096,sy=.019,sz=.043,n=12,detail=1)
        _headlamp(s)
    # Lower air intake, split grille, rear valance and unmarked registration panels.
    box('mob_trim',0,2.177,.389,.968,.054,.209,bevel=.039)
    box('mob_trim',0,2.162,.588,.849,.067,.108,bevel=.024)
    for z in lin(.311,.469,5):box('black',0,2.209,z,.881,.018,.009,detail=1)
    for z in (.543,.629):box('alu',0,2.207,z,.848,.018,.015,bevel=.005,detail=1)
    for y,z,s in ((2.214,.518,1),(-2.181,.621,-1)):
        box('frame',0,y,z,.459,.029,.156,bevel=.01)
        box('blue',0,y+s*.019,z,.43,.011,.133,bevel=.005)
        for x in (-.176,.176):cyl('steel',x,y+s*.028,z+.04,.007,.01,6,rx=pi/2,detail=2)
    cyl('black',-.493,-2.126,.261,.044,.125,20,rx=pi/2,detail=1)
    cyl('alu',-.493,-2.178,.261,.044,.041,20,rx=pi/2,detail=1)
    cyl('black',-.493,-2.199,.261,.037,.004,20,rx=pi/2,detail=1)
    ball('mob_trim',0,-1.245,1.511,.034,sy=.053,sz=.022,n=10,detail=1)
    rod('mob_trim',(0,-1.25,1.518),(0,-1.412,1.682),.0085,7,r2=.003,detail=1)


def _rack():
    """Front-wheel parking rail with low hoops for three bicycles."""
    for x in lin(-1.5,1.5,5):
        for s in (-1,1):
            dx=x+s*.041
            line=[(dx,-.193,.036)]
            line.extend((dx,.193*cos(t),.213+.193*sin(t)) for t in lin(pi,0,13))
            line.append((dx,.193,.037))
            _tubes('alu',[line],.013,7,1)
    for y in (-.193,.193):
        box('steel',0,y,.027,3.437,.057,.053,bevel=.007)
        for x in (-1.648,1.648):
            box('steel',x,y,.018,.139,.092,.033,bevel=.006,detail=1)
            cyl('mob_trim',x,y,.06,.011,.019,6,detail=2)
    box('collision',0,0,.199,3.429,.426,.393,solid=True)


def build():
    _paint()
    for name,front in [('rim_rear',False),('rim_front',True)]:
        with proto(name):
            with at(0,0,-.339):_spoked_wheel(0,front)
    with proto('city_bicycle'):_cycle()
    with proto('mob_scooter'):_scooter()
    part('北门外 · 红色汽车')
    with at(-21.89,-6.61,0,-.064):
        _car()
        box('collision',0,0,.526,1.762,4.331,.823,solid=True)
        box('collision',0,-.31,1.186,1.47,2.284,.61,solid=True)
    part('北门外 · 通勤车辆')
    for j,(x,y,theta) in enumerate(((12.27,-3.376,.099),(13.47,-3.534,-.145),
                                    (14.59,-3.212,.064),(15.735,-3.404,.161))):
        with at(x,y,0,theta):
            inst('mob_scooter',0,0,0)
            box('collision',0,-.033,.449,.459,1.66,.839,solid=True)
            box('collision',0,.339,.954,.654,.152,.149,solid=True)
            if j in (0,2):_boxcase('white' if j==0 else 'mob_trim')
            elif j==1:
                ball('mob_red',-.041,-.447,.822,.126,sy=.146,sz=.133,n=16,detail=1)
                ball('mob_shade',-.044,-.376,.813,.125,sy=.116,sz=.09,n=14,detail=1)
                box('mob_trim',-.042,-.469,.779,.241,.18,.033,bevel=.012,detail=2)
    part('生活区 · 自行车架')
    with at(-46.3,181.659,0):
        _rack()
        for x,theta,delta in [(-1.5,.019,.024),(-.75,-.007,-.026),(.75,.021,.011)]:
            with at(x+theta*.543,-.543+delta,0,theta):
                inst('city_bicycle',0,0,0)
                box('collision',0,0,.497,.273,1.746,.911,solid=True)
                box('collision',0,.324,1.012,.596,.19,.136,solid=True)
    # The engine is responsible for parking collisions on these three.
    for place,x,y,yaw in [('迎宾广场',6.52,14.40,.366),('生活区',-17.3,182.58,pi/2),('运动场',76.48,120.5,0)]:
        part(place+' · 自行车')
        interact('bicycle',x,y,0,proto='city_bicycle',rz=yaw)
    view('bike','校园自行车',(4.70,13.58,1.62),(6.51,14.42,.78),fov=72,area='迎宾广场',
         note='车头朝向中轴，靠近车身即可骑行。校门外的红色轿车和电动车参照开学时的照片布置。')


if __name__=='__main__':
    build()
    report()

