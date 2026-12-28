"""Luoyang No. 2 High School teaching cluster.

References and scope are documented in work/research/exterior/SOURCES.md.
x points to the sports field, y into campus, z up. All dimensions in metres.
The classroom coordinate frame faces the teaching wall (+v = world +x).
"""
from geom import *

ROW_Y = (32., 81., 130.)
NAMES = ('求真', '向善', '臻美')
NUMS = ((203, 202), (208, 207), (213, 212))
FLOOR = .18
H = 4.20
SL = .30
CLEAR = H-SL
BAY = 9.2
XC0 = -96.70
XW = -30.0
XE = -99.0
TEACHING = '教学区'
R = random.Random(3187)

def _palette():
    # Key materials are taken from the March 2024 photographs and opening-day report.
    mat('te-plaster','#efede6',.78,kind='plaster',scale=2.6)
    mat('te-wainscot','#c4c4bf',.47,kind='plaster',scale=1.8)
    mat('te-sill','#d5d2ca',.41,kind='stone',scale=.6)
    mat('te-band','#c7c3ba',.65,kind='plaster',scale=2.4)
    mat('te-floor','#d8d6cf',.36,kind='tile',scale=2.4)
    # Commercial PVC uses the existing fine-grain and resilient-floor contact model.
    mat('te-pvc-rubber','B3C4C1',.39,kind='rubber',scale=.74)
    mat('te-weld','879F9E',.53)
    mat('te-brushed-steel','BFC5C5',.34,.74,kind='steel',scale=.23)
    mat('te-terrace','#beb6aa',.65,kind='paving',scale=2.0)
    mat('te-frame','#a3a8a6',.37,.43,kind='metal')
    mat('te-endcoat','#efe9e0',.783,kind='plaster',scale=2.72)
    mat('te-suncoat','#cfc4b5',.775,kind='plaster',scale=2.63)
    mat('te-window-alu','#bbc0c2',.343,.43,kind='metal',scale=.95)
    mat('te-screen-alu','#b6bab9',.379,.378,kind='metal',scale=.88)
    mat('te-sash-cap','#717775',.402,.46,kind='metal',scale=.72)
    mat('te-grille','#a2a6a4',.47,.33,kind='metal')
    mat('te-gasket','#383f44',.65,kind='rubber')
    mat('te-tube','#c0c1bb',.44,.36,kind='metal')
    mat('te-seat','#b6b9b5',.52)
    mat('te-bead','#979a96',.54,kind='rubber')
    mat('te-oak','#dfc998',.44,kind='wood',scale=1.25)
    mat('te-drawer','#a5a6a1',.44,.25,kind='metal')
    mat('te-chalk','#e5e3d7',.83)
    mat('te-board','#263731',.82,kind='plaster',scale=1.4)
    mat('te-board2','#355049',.76,kind='plaster',scale=1.5)
    mat('te-lcd','#25395c',.19,.06,emit=.24)
    mat('te-slate','#344765',.28,.22,emit=.15)
    mat('te-cerulean','#336caa',.47,emit=.10)
    mat('te-sign-lcd','#edf2ee',.42,emit=.071)
    mat('te-id','#254685',.48,.1)
    mat('te-map','#92c3d1',.67)
    mat('te-wire','#85878a',.51,.54,kind='metal')
    mat('te-paper','#f5f1e6',.78)
    mat('te-paper2','#d8d2bf',.82)
    mat('te-mark','#29394d',.73)
    mat('te-jade','#456f68',.65)
    mat('te-lightglass','#b5c7cc',.078,.07,kind='glass',alpha=.213)
    mat('te-clock','#643c2c',.48,kind='wood',scale=.8)
    mat('te-bin','#b03b37',.5)
    mat('te-cork','#b6936c',.82,kind='wood',scale=.9)
    mat('te-sign','#eadcb2',.7,kind='plaster',scale=2.)
    mat('te-brush','#8d3227',.64)
    mat('te-yellow','#cf9c4d',.62,kind='plaster',scale=2.)
    mat('te-sky','#8faabb',.65,kind='plaster',scale=2.)
    mat('te-clay','#bb715d',.63,kind='plaster',scale=2.)
    mat('te-bladewhite','#e5e6df',.52,.22)
    mat('te-canvas','#425066',.8,kind='textile',scale=.27)
    mat('te-redcanvas','#a1574b',.8,kind='textile',scale=.27)
    mat('te-olive','#748168',.8,kind='textile',scale=.24)
    mat('te-towel','#83a8aa',.86,kind='textile',scale=.18)
    mat('te-ceramic','#e0ded3',.33,kind='tile',scale=1.8)
    mat('te-metalblue','#688692',.33,.43,kind='metal')
    mat('te-navy','#203752',.4,.2)
    mat('te-spine','#f1e3c5',.62)
    mat('te-leaf','#477054',.78)
    mat('te-diffuser','#f7f6e9',.42,emit=1.18)
    mat('te-transparent','#c4e1dc',.064,.035,kind='glass',alpha=.24)

def _span(m,x0,y0,z0,x1,y1,z1,solid=False,d=0,b=0):
    """Axis-aligned prism from opposite corners."""
    if x1-x0>1e-6 and y1-y0>1e-6 and z1-z0>1e-6:
        box(m,(x1+x0)/2,(y1+y0)/2,(z1+z0)/2,x1-x0,y1-y0,z1-z0,
            solid=solid,detail=d,bevel=b)

def _ring(m,x,y,z,rx,rz,t,d=2,n=20):
    path(m,[(x+rx*cos(i*2*pi/n),y,z+rz*sin(i*2*pi/n)) for i in range(n)],t,
         n=5,detail=d,closed=True)

def _palette_pencils():
    return ['#35699b','#b65445','#5a8f77','#4b73a6','#aa8349','#6f8095','#b37370']

def _chair_and_desk():
    """Pressed powder-coated steel, injection-moulded edge, adjustable posts."""
    with proto('te-student-desk'):
        # top and slightly recessed writing panel
        box('te-bead',0,0,.747,.650,.450,.024,bevel=.010,detail=1)
        box('te-oak',0,-.007,.7589,.622,.415,.003,bevel=.001,detail=1)
        box('te-bead',0,.197,.760,.386,.030,.003,bevel=.001,detail=2)
        box('te-frame',0,.196,.7617,.330,.012,.001,detail=3)
        # the drawer is open towards the student
        box('te-drawer',0,-.006,.593,.450,.310,.012,detail=1)
        box('te-drawer',0,.143,.661,.448,.011,.140,detail=1)
        box('te-tube',0,-.161,.597,.450,.010,.014,bevel=.004,detail=2)
        for side in (-1,1):
            x=side*.220
            box('te-drawer',x,-.008,.663,.011,.310,.145,detail=1)
            box('te-tube',side*.234,-.007,.729,.034,.310,.010,detail=2)
            for zz in (.633,.689):
                box('te-tube',side*.227,-.006,zz,.006,.228,.012,bevel=.003,detail=3)
                if side==1:box('te-tube',0,.151,zz,.351,.009,.010,bevel=.003,detail=3)
            x=side*.268
            # Outriggers point towards the front of the room.
            box('te-tube',x,-.009,.033,.028,.420,.048,bevel=.009,detail=1)
            beam('te-tube',(x,.107,.047),(x,.022,.412),.026,.050,bevel=.007,detail=1)
            beam('te-tube',(x,.023,.406),(x,-.053,.721),.021,.040,bevel=.006,detail=1)
            box('te-gasket',x,.023,.408,.030,.055,.016,rx=.224,detail=2)
            box('te-tube',x,-.009,.715,.025,.348,.037,bevel=.008,detail=2)
            box('rubber',x,-.198,.029,.037,.054,.058,bevel=.008,detail=2)
            box('rubber',x,.184,.031,.038,.080,.062,bevel=.009,detail=2)
            beam('rubber',(x,.100,.102),(x,.166,.045),.037,.034,detail=3)
            for z in lin(.441,.561,5):
                cyl('te-gasket',x+side*.011,.023-(z-.406)*.238,z,.0031,.003,8,
                    ry=pi*.5,detail=3)
            cyl('steel',x+side*.016,.033,.372,.009,.007,8,ry=pi*.5,detail=3)
            # two little hooks for a bag at the desk edge
            path('steel',[(x,.117,.704),(x,.117,.651),(x+side*.03,.117,.649),
                          (x+side*.03,.117,.665)],.004,n=6,detail=3)
        box('te-tube',0,.080,.162,.523,.026,.047,bevel=.007,detail=2)

    with proto('te-student-chair'):
        box('te-seat',0,-.006,.431,.370,.380,.048,bevel=.017,detail=1)
        box('te-bead',0,-.010,.402,.331,.343,.013,bevel=.006,detail=2)
        for side in (-1,1):
            x=side*.161
            box('te-tube',x,-.018,.024,.026,.357,.039,bevel=.008,detail=1)
            beam('te-tube',(x,-.11,.023),(x,-.035,.245),.025,.048,bevel=.008,detail=1)
            beam('te-tube',(x,-.035,.245),(x,.012,.397),.020,.039,bevel=.006,detail=1)
            box('te-gasket',x,-.034,.247,.029,.051,.014,rx=-.298,detail=2)
            box('te-tube',x,-.019,.388,.023,.302,.031,detail=2)
            beam('te-tube',(x,-.146,.396),(x,-.209,.718),.024,.026,detail=1)
            for yy in (-.180,.146):
                box('rubber',x,yy,.025,.034,.050,.050,bevel=.006,detail=2)
            for zz in (.270,.300,.330):
                cyl('te-gasket',x+side*.010,-.035+(zz-.245)*.31,zz,.003,.002,7,
                    ry=pi*.5,detail=3)
        box('te-tube',0,-.074,.126,.305,.021,.035,bevel=.006,detail=2)
        # shaped upper back, with an open rectangular grip
        with at(0,-.207,.683):
            box('te-seat',0,.008,-.036,.411,.041,.163,rx=.129,bevel=.015,detail=1)
            box('te-seat',0,-.011,.101,.395,.037,.032,rx=.129,bevel=.012,detail=1)
            for side in (-1,1):
                box('te-seat',side*.130,-.007,.064,.144,.038,.055,rx=.129,
                    bevel=.014,detail=1)
                cyl('steel',side*.155,-.014,-.039,.006,.011,8,rx=pi*.5,detail=3)
        for j,y in enumerate(lin(-.08,.075,6)):
            for x in lin(-.075,.075,6):
                cyl('te-bead',x,y,.4554,.005,.001,6,detail=3)
        for side in (-1,1):
            cyl('te-bead',side*.097,.006,.4554,.005,.001,6,detail=3)

def _paper_label(s,x,y,z,w,h,c='te-mark',font='kai',rz=0):
    text3d(s,x,y,z,w,h,c,rz=rz,font=font,detail=3,depth=.00016,rx=-pi/2)

def _print_lines(c,links,z):
    # A single sheet of tiny ink strokes, with no side walls or back faces.
    vs=[];fs=[]
    for x,y,x2,y2,w in links:
        l=hypot(x2-x,y2-y)
        if l<1e-6:continue
        n=len(vs); a=(y-y2)*w*.5/l;b=(x2-x)*w*.5/l
        vs.extend([(x-a,y-b,z),(x2-a,y2-b,z),(x2+a,y2+b,z),(x+a,y+b,z)])
        fs.append((n,n+1,n+2,n+3))
    if vs:mesh(c,vs,fs,detail=3)

def _book_cover(i,col,name,z):
    # Original geometric series. The title, thin linework, volume mark and
    # cream-coloured band are shared, with a different motif on each subject.
    box('te-paper',0,.058,z+.00012,.178,.074,.00024,detail=3)
    _paper_label('普通高中教科书',-.039,.083,z+.00029,.063,.007,'te-mark','sans')
    _paper_label(name,-.037,.054,z+.00029,.049,.022,'te-mark','bold')
    _paper_label('必修',.055,.035,z+.00029,.015,.006,'te-mark','sans')
    _paper_label('学习与实践',0,-.108,z+.00015,.037,.006,'te-paper','sans')
    line=[(-.080,-.09,.080,-.09,.0015),(-.080,.104,.080,.104,.0013)]
    for j in range(2+i%3):
        # Helix, mountain ridges, concentric curves and waves.
        if i%3==0:
            pts=[(.071*t,-.035+(.029-j*.008)*sin(t*pi*1.5+j*.35)) for t in lin(-1,1,22)]
        elif i%3==1:
            pts=[(-.073,-.068+.010*j),(-.032,-.017+.009*j),(-.006,-.039+.009*j),
                 (.033,-.008+.009*j),(.074,-.058+.009*j)]
        else:
            pts=[(.015*j-.016+.038*cos(t),-.037+.031*sin(t)) for t in lin(0,2*pi,22)]
        line.extend([(*u,*v,.00115) for u,v in zip(pts,pts[1:])])
    _print_lines('te-spine',line,z+.00021)
    box(col,-.085,0,z+.00038,.002,.245,.00076,detail=3)

def _notebook(variant):
    cover=('te-canvas','te-redcanvas','te-olive')[variant]
    box(cover,0,0,.0018,.338,.224,.0036,bevel=.0013,detail=2)
    xz=((.0001,.0067),(.005,.0114),(.012,.0151),(.020,.0166),(.145,.0166),
        (.155,.0160),(.162,.0145),(.165,.0121))
    # Each side has an actual raised page block, a curved gutter and cut edges.
    for s in (-1,1):
        vs=[];fs=[]
        for x,z in xz:
            vs.extend([(s*x,-.108,z),(s*x,.108,z),(s*x,-.108,.0036),(s*x,.108,.0036)])
        for j in range(len(xz)-1):
            k=4*j
            fs.extend([(k,k+4,k+5,k+1),(k+2,k+6,k+4,k),(k+1,k+5,k+7,k+3)])
        k=len(vs)-4;fs.append((k+2,k+3,k+1,k))
        if s<0:fs=[tuple(reversed(f)) for f in fs]
        mesh('te-paper',vs,fs,detail=2)
        for z in (.0052,.0086,.0117):
            box('te-paper2',s*.085,-.1081,z,.151,.0002,.00038,detail=3)
        box('te-paper2',s*.1651,0,.0081,.0002,.216,.0011,detail=3)
    box(cover,0,0,.0041,.002,.221,.002,detail=3)
    ink=[];rule=[];margin=[]
    # Original revision pages. In the square exercise book a sine wave
    # corresponds to the worked values, and the red book holds a writing draft.
    pages=(None,(
        ('正弦函数的性质','定义域为全体实数','值域为 [−1, 1]','图像关于原点对称','',
         '五点作图','先确定一个周期','再描点，连成光滑曲线','向左右两边延伸'),
        ('五个关键点','(−π, 0)       (−π/2, −1)','(0, 0)         (π/2, 1)','(π, 0)','',
         '当 x 增加 2π 时','函数值回到原来的数值。','最小正周期为 2π。')),
        (('写一段课间见闻','选好观察的位置','从近处写到远处','记下两种不同的声音','',
          '走廊里','雨刚停，檐下还在滴水。','有同学趴在栏杆上，','等球场上的积水退去。'),
         ('跑道边的水洼里，','倒映着一小块蓝天。','一只球滚过来，','把这片天分成了两半。','',
          '修改','结尾要写出声音。','试着把最后一句读一遍。')))
    for s in (-1,1):
        x0,x1=sorted((s*.020,s*.145))
        col=x0+.012
        margin.extend([(col,.095,col,-.095,.00053),(x0,.081,x1,.081,.00072)])
        if variant==1:
            for x in lin(x0,x1,14):rule.append((x,.079,x,-.098,.00026))
        for j,y in enumerate(lin(.076,-.098,15)):
            rule.append((x0,y,x1,y,.00031 if variant==1 else .00042))
        if variant:
            for j,line in enumerate(pages[variant][s>0]):
                if not line:continue
                y=.022-j*.01243
                maths='π' in line or '[' in line or '(0,' in line
                w=min(.103,sum(.0083 if ord(ch)>127 else .00422 for ch in line))
                _paper_label(line,col+.004+w/2,y,.01676,w,.0077,
                             'te-brush' if j in (0,5) else 'te-mark',
                             'serif' if maths else 'kai',rz=.005*sin(j+variant))
            margin.append((col+.004,.016,col+.038,.0164,.00063))
        if s==-1:
            _paper_label(('匀速圆周运动','三角函数','课后整理')[variant],-.083,.090,.01676,
                         (.059,.042,.042)[variant],.0087)
            _paper_label(('v = 2πr / T','y = sin x','知识清单')[variant],-.087,.067,.01676,
                         (.041,.037,.037)[variant],.0067,'te-mark','serif')
            _paper_label(('a = v² / r','T = 2π','课堂练习')[variant],-.091,.055,.01676,
                         (.034,.025,.036)[variant],.0064,'te-mark','serif')
            _paper_label(('ω = 2π / T','A = 1','下节预习')[variant],-.088,.043,.01676,
                         (.040,.025,.036)[variant],.0067,'te-mark','serif')
            margin.append((-.116,.038,-.063,.038,.0011))
            if variant==0:
                # Original worked example. At r=2 m and T=4 s, v=π m/s.
                for j,(t,w,font) in enumerate((
                        ('转一周的时间记作 T',.074,'kai'),
                        ('速度方向沿着圆的切线',.081,'kai'),
                        ('加速度指向圆心',.059,'kai'),
                        ('例题',.018,'kai'),
                        ('r = 2 m    T = 4 s',.069,'serif'),
                        ('v = 2πr / T = π m/s',.077,'serif'),
                        ('a = v² / r = π² / 2 m/s²',.091,'serif'))):
                    y=.022-.01243*j-(.011 if j>=3 else 0)
                    _paper_label(t,-.124+w*.5,y,.01676,w,.0079,'te-mark',font,rz=.006*sin(j))
                margin.extend([(-.126,-.032,-.103,-.032,.0008),(-.039,-.059,-.024,-.059,.001)])
        elif variant==0:
            _paper_label('速度与半径',.076,.090,.01676,.045,.008)
            pts=[(.076+.032*cos(t),.023+.032*sin(t)) for t in lin(0,2*pi,31)]
            ink.extend([(*u,*v,.00066) for u,v in zip(pts,pts[1:])])
            ink.extend([(.076,.023,.096,.048,.00079),(.096,.048,.126,.024,.00093),
                        (.126,.024,.118,.025,.00095),(.126,.024,.124,.031,.00087)])
            _paper_label('r',.083,.040,.01676,.003,.0054,'te-mark','serif')
            _paper_label('v',.113,.045,.01676,.004,.0054,'te-mark','serif')
            _paper_label('速率不变，速度方向改变',.085,-.031,.01676,.094,.0079)
            _paper_label('v = ωr',.055,-.055,.01676,.029,.008,'te-mark','serif')
            _paper_label('a = ω²r',.057,-.068,.01676,.034,.008,'te-mark','serif')
            _paper_label('向心力与速度垂直',.078,-.092,.01676,.071,.0079)
        elif variant==1:
            pts=[(.086+.05*t,.054+.017*sin(t*pi)) for t in lin(-1,1,27)]
            ink.extend([(*u,*v,.00080) for u,v in zip(pts,pts[1:])])
            ink.extend([(.033,.054,.138,.054,.00056),(.086,.026,.086,.08,.00056)])
        else:
            _paper_label('阅读与思考',.080,.091,.01676,.049,.008)
            for j,line in enumerate(('交代时间和地点','有动作和细节','注意句子长短')):
                y=.067-j*.012
                margin.extend([(.039,y,.042,y-.003,.0011),(.042,y-.003,.048,y+.005,.0011)])
                _paper_label(line,.084,y,.01676,len(line)*.0087,.0075)
    _print_lines('#9baebb',rule,.01665)
    _print_lines('#b46452',margin,.01668)
    _print_lines('te-mark',ink,.01671)
    if variant==0:
        # A clipped blue-black gel pen on the right page.
        with at(.078,-.059,.02067,.393):
            rod('te-navy',(-.064,0,0),(.045,0,0),.0041,10,detail=3)
            rod('te-gasket',(.020,0,0),(.050,0,0),.0044,10,detail=3)
            rod('steel',(.050,0,0),(.062,0,0),.0037,9,r2=.00069,detail=3)
            rod('te-mark',(.062,0,0),(.064,0,0),.00076,6,detail=3)
            rod('steel',(-.071,0,0),(-.064,0,0),.0027,8,detail=3)
            rod('te-paper',(-.063,0,.004),(-.033,0,.0057),.00095,5,detail=3)
            rod('steel',(-.044,0,0),(-.041,0,0),.0043,9,detail=3)
    elif variant==1:
        # Removable page flags projecting just beyond the edge.
        for i,c in enumerate(('#d9ac61','#cf8585','#79aaa9')):
            box(c,.162,.056-.021*i,.009,.035,.014,.00046,rz=.022*cos(i),detail=3)
    else:
        box('te-yellow',.164,.046,.009,.035,.027,.00043,detail=3)

def _insulated_handle():
    # Smoothly curved loop. The swept cross-section shares rings around bends.
    knots=((.029,.225),(.043,.226),(.057,.228),(.065,.226),(.070,.221),
           (.072,.214),(.072,.204),(.070,.196),(.065,.191),(.054,.188),(.038,.187))
    n=10;vs=[];fs=[]
    for i,(x,z) in enumerate(knots):
        ax,az=knots[max(0,i-1)]; bx,bz=knots[min(i+1,len(knots)-1)]
        dx=bx-ax;dz=bz-az
        l=hypot(dx,dz)
        for j in range(n):
            a=2*pi*j/n
            vs.append((x-.0056*sin(a)*dz/l,.0059*cos(a),z+.0056*sin(a)*dx/l))
    for i in range(len(knots)-1):
        for j in range(n):
            a=i*n+j; b=i*n+(j+1)%n
            fs.append((a,b,b+n,a+n))
    mesh('te-navy',vs,fs,detail=3,smooth=True)

def _cloth_case(i,c,trim):
    # Cross-sections are softly squared ellipses. Two colours of raised
    # embroidery and a chain of zipper teeth follow the rounded upper surface.
    height=(.044,.040,.048)[i];zc=height/2
    def shape(x):return math.copysign(abs(x)**.667,x)
    n=24
    profile=((-101,.51),(-99,.75),(-96,.89),(-90,.96),(-77,1.),(-48,1.02),
             (-20,.99),(0,1.),(28,1.02),(58,.99),(78,1.),(91,.95),
             (97,.85),(100,.70),(101,.54))
    def perimeter(x,f):
        return [(x,.036*f*shape(cos(a)),zc+.984*zc*f*shape(sin(a)))
                for a in [j*math.tau/n for j in range(n)]]
    vs=[];fs=[]
    for x,f in profile:vs+=perimeter(x/1000,f)
    for j in range(len(profile)-1):
        for k in range(n):
            a=j*n+k;b=j*n+(k+1)%n
            fs.append((a,b,b+n,a+n))
    index=len(vs);vs.extend([(-.101,0,zc),(.101,0,zc)])
    for k in range(n):
        j=(k+1)%n;o=(len(profile)-1)*n
        fs.extend([(index,j,k),(index+1,o+k,o+j)])
    mesh(c,vs,fs,detail=2,smooth=True)
    for s in (-1,1):
        path(trim,perimeter(.089*s,.966),.0010,5,closed=True,detail=3)
        if i==1:
            # Fine straps sit flush on the blue canvas version.
            v=perimeter(.061*s,1.018)+perimeter(.071*s,1.021)
            if s<0:v=v[n:]+v[:n]
            mesh('te-jade',v,[(j,(j+1)%n,n+(j+1)%n,n+j) for j in range(n)],
                 smooth=True,detail=3)
    track=[(x/1000,0,zc+zc*f*.984+.0007) for x,f in profile[2:-2]]
    for s in (-1,1):
        path(trim,[(x,.0025*s,z) for x,_,z in track],.0016,n=5,detail=3)
    for k in range(33):
        x=-.081+k*.005
        z=height+.00025+.00025*cos(1.5*k)
        box('te-bead',x,(-1)**k*.0007,z,.0028,.0034,.0010,detail=3)
    box('steel',.072,-.001,height+.0019,.012,.009,.0038,bevel=.001,detail=3)
    with at(.064,-.006,height+.0042,.585):
        for a in (-1,1):
            box('steel',0,.0031*a,0,.021,.0023,.0019,bevel=.0005,detail=3)
            box('steel',.0091*a,0,0,.003,.006,.0022,bevel=.0004,detail=3)
    box('te-paper2',-.035,-.0363,zc,.046,.0007,.012,detail=3)
    box('te-mark',-.035,-.0369,zc+.002,.030,.0005,.0013,detail=3)
    box('te-mark',-.038,-.0369,zc-.0016,.024,.0004,.0008,detail=3)
    if i==2:
        for x in lin(-.065,.065,7):
            box('te-paper2',x,.015,height-.0013,.006,.006,.001,rz=.7854,rx=-.277,detail=3)
    path(trim,[(.099,0,zc+.002),(.110,0,zc+.004),(.115,0,zc+.002),
               (.114,0,zc-.002),(.110,0,zc-.004),(.099,0,zc-.002)],.002,n=6,detail=3)


def _lathe(c,profile,n=36,d=2):
    """Turn a small, round object from its radius-height profile, with flat endcaps."""
    vs=[];fs=[]
    for i,(r,z) in enumerate(profile):
        vs.extend((r*cos(2*pi*j/n),r*sin(2*pi*j/n),z) for j in range(n))
        if i:
            for j in range(n):
                a=(i-1)*n+j;b=(i-1)*n+(j+1)%n
                fs.append((a,b,b+n,a+n))
    mesh(c,vs,fs,detail=d,smooth=True)
    for j in (0,-1):
        r,z=profile[j]
        face=[(0.,0.,z)]+[(r*cos(2*pi*t/n),r*sin(2*pi*t/n),z) for t in range(n)]
        fs=[(0,1+t,1+(t+1)%n) for t in range(n)]
        if j==0:fs=[(a,c_,b) for a,b,c_ in fs]
        mesh(c,face,fs,detail=d)

def _pen(c):
    # A retractable pen with a tapered nose, rubber grip, metal ring and pocket clip.
    def span(m,a,b,r,r2=None):
        rod(m,(a,0,.0047),(b,0,.0047),r,14,detail=3,r2=r2)
    span(c,-.060,.035,.00445)
    span('steel',-.063,-.060,.0046)
    span('te-bead',-.069,-.063,.0029)
    span('te-gasket',.029,.056,.00477,.0039)
    span('steel',.056,.067,.00388,.00086)
    span('te-gasket',.067,.069,.00073)
    for j in range(4):span(c,.032+j*.0032,.033+j*.0032,.00476-j*.00011)
    path('steel',[(-.058,0,.008),(-.056,0,.011),(-.050,0,.0114),
                  (-.028,0,.0108),(-.026,0,.0092)],.00086,7,detail=3)
    box('te-paper',-.006,0,.0093,.021,.0013,.00023,detail=3)

def _binder(x,y,z):
    # Folded enamel body with two galvanised wire handles.
    with at(x,y,z):
        box('te-gasket',0,0,0,.020,.009,.0052,bevel=.001,detail=3)
        for s in (-1,1):
            rod('te-wire',(-.011,.003,s*.0026),(.011,.003,s*.0026),.00074,7,detail=3)
            path('steel',[(-.009,.003,s*.0026),(-.006,.005,s*.003),
                          (-.005,.014,s*.005),(-.003,.016,s*.0053),
                          (.003,.016,s*.0053),(.005,.014,s*.005),(.006,.005,s*.003),
                          (.009,.003,s*.0026)],.00053,7,detail=3)

def _physics_volume():
    """Closed volume centred on the 190 × 260 × 28 mm physics collider."""
    blue='#345875'
    box('te-paper2',.001,0,0,.183,.253,.0246,bevel=.0007,detail=1)
    for z in (-.0131,.0131):
        box(blue,0,0,z,.190,.260,.0018,bevel=.00073,detail=1)
    box(blue,-.093,0,0,.004,.259,.0278,bevel=.001,detail=1)
    box('te-cerulean',-.085,0,.0141,.0025,.259,.00018,detail=2)
    for z in (-.008,-.004,.001,.009):
        box('te-paper',.003,-.12656,z,.173,.00022,.00029,detail=3)
        box('te-paper',.09256,0,z,.00020,.242,.00027,detail=3)
    for y in (.094,-.087,-.092):
        box('te-spine',-.0951,y,0,.00026,.002,.025,detail=3)
    text3d('物 理',-.0953,-.011,0,.041,.010,'te-paper',-pi*.5,font='bold',detail=3,depth=.00017)
    box('te-paper',.002,.061,.01412,.172,.080,.00024,detail=2)
    _paper_label('普通高中教科书',-.038,.086,.01428,.065,.0077,'te-mark','sans')
    _paper_label('物 理',-.035,.057,.01430,.069,.026,blue,'bold')
    _paper_label('必修  第二册',.049,.038,.01430,.050,.0076,blue,'serif')
    _paper_label('运动与相互作用',0,-.106,.01436,.071,.008,'te-spine','serif')
    for i in range(4):
        c=('#8eacbd','#97b3c4','#bacfd1','te-paper')[i]
        pts=[(-.003+.070*cos(a),-.035+.031*sin(a+i*.38)) for a in lin(0,2*pi,44)]
        _print_lines(c,[(*p,*q,.00075) for p,q in zip(pts,pts[1:])],.01419+i*.00006)
        x,y=pts[3+i*4]
        cyl('te-spine',x,y,.01445,.00235,.00014,12,detail=3)
    _print_lines('te-spine',[(-.077,.111,.082,.111,.0009),(-.077,-.087,.082,-.087,.0009)],.01432)
    # Registration bars on the back and a printed deposit box.
    box('te-paper',.046,-.092,-.01412,.071,.034,.00020,detail=2)
    for i in range(27):
        box('te-mark',.016+i*.0022,-.091,-.01427,.00068 if i%3 else .00145,.022,.00018,detail=3)
    _paper_label('力 学',.041,-.076,.01432,.027,.0064,'te-spine','sans')

def _open_physics():
    """An original spread, with a curved spine, page breaks and two worked diagrams."""
    cover='#345875'
    box(cover,0,0,.0014,.365,.257,.0028,bevel=.0013,detail=2)
    profile=((.0001,.0082),(.005,.0156),(.013,.0208),(.021,.0228),(.166,.0228),
             (.172,.0221),(.177,.0204),(.179,.0177))
    for side in (-1,1):
        vs=[];fs=[]
        for x,z in profile:
            vs.extend([(side*x,-.125,z),(side*x,.125,z),(side*x,-.125,.0029),(side*x,.125,.0029)])
        for i in range(len(profile)-1):
            k=4*i
            fs.extend([(k,k+4,k+5,k+1),(k+2,k+6,k+4,k),(k+1,k+5,k+7,k+3)])
        k=len(vs)-4;fs.append((k+2,k+3,k+1,k))
        if side<0:fs=[tuple(reversed(f)) for f in fs]
        mesh('te-paper',vs,fs,detail=2)
        for z in (.0041,.0073,.0112,.0149,.0168):
            box('te-paper2',side*.091,-.12507,z,.171,.00019,.00035,detail=3)
            box('te-paper2',side*.17907,0,z,.00021,.241,.00034,detail=3)
        _print_lines('te-jade',[(side*.024,.103,side*.162,.103,.00091),
                                (side*.024,-.102,side*.162,-.102,.00058)],.02294)
        _paper_label('第六章　圆周运动',side*.125,.112,.0231,.065,.0057,'te-jade','sans')
        _paper_label('44' if side<0 else '45',side*.149,-.111,.0231,.0085,.0058,'te-jade','serif')
    box(cover,0,0,.0043,.002,.256,.002,detail=2)
    def line(s,left,y,w,h=.0072,c='te-mark',font='sans'):
        _paper_label(s,left+w/2,y,.02312,w,h,c,font)
    line('1   匀速圆周运动',-.156,.087,.105,.0111,'te-jade','bold')
    line('一辆自行车平稳地驶过弯道。',-.155,.067,.101)
    line('若车速表的示数保持不变，',-.155,.055,.093)
    line('车的速度也保持不变吗？',-.155,.043,.087)
    line('描述圆周运动',-.155,.023,.067,.0081,'te-brush','bold')
    line('绕圆心运动一周所用的时间叫作周期。',-.155,.008,.125)
    line('沿圆周通过的路程与所用时间的比值',-.155,-.004,.122)
    line('就是线速度的大小。',-.155,-.016,.070)
    line('v = 2πr / T',-.154,-.037,.058,.009,'te-mark','serif')
    line('ω = 2π / T',-.154,-.052,.055,.009,'te-mark','serif')
    line('v = ωr',-.154,-.067,.034,.009,'te-mark','serif')
    line('图 6.1　速度沿圆周切线方向',-.137,-.091,.091,.0058,'te-jade','sans')
    ox,oy,rad=-.063,-.054,.023
    circle=[(ox+rad*cos(a),oy+rad*sin(a)) for a in lin(0,2*pi,35)]
    _print_lines('te-jade',[(*p,*q,.00062) for p,q in zip(circle,circle[1:])]+
        [(ox,oy,ox,oy+rad,.0007)],.02304)
    _print_lines('te-brush',[(ox,oy+rad,ox+.031,oy+rad,.0010),
                 (ox+.031,oy+rad,ox+.026,oy+rad+.0024,.0010),
                 (ox+.031,oy+rad,ox+.026,oy+rad-.0024,.0010)],.0231)
    line('O',ox-.006,oy-.003,.004,.0054)
    line('r',ox-.005,oy+.012,.003,.0058)
    line('v',ox+.014,oy+rad+.005,.004,.0057,'te-brush')
    line('向心加速度',.029,.088,.062,.010,'te-jade','bold')
    line('速率虽然不变，速度方向却在改变。',.029,.069,.122)
    line('在匀速圆周运动中，加速度指向圆心。',.029,.057,.128)
    line('a = v² / r = ω²r',.056,.037,.077,.0092)
    box('#e6e8da',.093,-.013,.02292,.132,.064,.00016,detail=3)
    _print_lines('te-jade',[(.027,.019,.027,-.045,.0019)],.02302)
    line('例题',.033,.009,.022,.0081,'te-jade','bold')
    line('半径为 0.50 m 的圆盘每 2.0 s',.035,-.005,.094)
    line('转一周。边缘处的线速度有多大？',.035,-.017,.111)
    line('v = 2π × 0.50 / 2.0 ≈ 1.57 m/s',.035,-.032,.112,.0069)
    line('思考与练习',.029,-.058,.050,.0077,'te-brush','bold')
    line('1.  同一圆盘上各点的角速度是否相同？',.030,-.075,.126,.0062)
    line('2.  速率不变，半径加倍，a 如何变？',.030,-.087,.124,.0065)
    for j,c in enumerate(('#a3c8c0','#dda378','#d6c478')):
        box(c,.176,.082-.037*j,.014,.032,.017,.0005,rz=.03*(j-1),detail=3)
    # Two faint annotation marks, off the printed text.
    _print_lines('#b64a3a',[(.030,.052,.117,.051,.00071),(.125,-.093,.130,-.096,.0007),
                       (.130,-.096,.140,-.083,.0008)],.02319)

def _revision_card():
    """A loose half-page of notes, with a folded corner and margin in red pencil."""
    for j in range(2):
        box('te-paper2' if j==0 else '#f5ebd6',.001*j,0,.0004+j*.00064,
            .132,.209,.00062,rz=-.053 if j==0 else .012,detail=2)
    p=[(-.065,-.104),(.065,-.104),(.065,.088),(.049,.104),(-.065,.104)]
    slab('te-paper',p,.00137,.00051,detail=2)
    mesh('#e3d8bf',[(.065,.088,.00193),(.049,.104,.00193),(.0465,.0853,.0058)],[(0,1,2)],detail=3)
    _print_lines('#b0b9bc',[(-.054,y,.055,y,.00037) for y in lin(.064,-.091,12)],.00199)
    _print_lines('te-clay',[(-.046,.071,-.046,-.094,.00052)],.00202)
    _paper_label('易错点整理',-.006,.085,.00212,.060,.0096,'te-mark','bold')
    for i,(s,w) in enumerate((('速度是矢量',.041),('先选取研究对象',.058),('再分析向心力的来源',.075),
                              ('周期相同，角速度相同',.081),('v = ωr',.032),('a = ω²r',.036),
                              ('注意单位换算',.047),('1 min = 60 s',.049))):
        y=.055-.0141*i-(.014 if i>=3 else 0)-(.014 if i>=6 else 0)
        # The Kai face lacks superscript two. Use the textbook math face on both lines.
        _paper_label(s,-.040+w/2,y,.00216,w,.0069,'te-mark','serif' if i in (4,5) else 'kai',rz=.009*sin(i))
        if i in (0,1,3):
            _print_lines('te-brush',[(-.059,y,-.056,y-.003,.0007),(-.056,y-.003,-.049,y+.004,.00081)],.00224)
    _print_lines('te-brush',[(-.040,.050,.002,.050,.00081),(-.042,-.064,.005,-.065,.00069)],.00222)

def _paper_spread():
    # Shared underlays meet at the fold. The outer review card sits flat on the desk.
    inst('te-physics-spread',-.070,-.011,0,.338,detail=2)
    inst('te-revision',.224,-.012,0,-.098,detail=2)
    inst('te-redpen',.199,.146,0,-.19,detail=3)
    inst('te-pencil',-.295,-.025,0,1.549,detail=3)

def _teacher_handout():
    # Two open A4 sheets on a cloth-backed clip file.
    box('te-jade',0,0,.0017,.435,.312,.0034,bevel=.0013,detail=2)
    for s in (-1,1):
        x=.106*s
        box('te-paper2',x,.001,.0064,.206,.294,.006,detail=2)
        box('te-paper',x,0,.0097,.205,.293,.00062,detail=2)
        _print_lines('te-jade',[(x-.089,.119,x+.089,.119,.0011),
                                (x-.089,-.123,x+.089,-.123,.00066)],.01022)
        _paper_label('高中物理　备课记录',x-.049,.128,.01031,.080,.0069,'te-jade','sans')
        _paper_label('第 6 课',x+.069,.128,.01031,.031,.0068,'te-jade','sans')
        _paper_label('01' if s<0 else '02',x,-.133,.01031,.009,.0068,'te-jade','serif')
        for k in range(3):
            box('te-paper',x,-.1461,.0045+.0016*k,.202,.00044,.00033,detail=3)
    box('te-olive',0,0,.0044,.006,.308,.002,detail=3)
    for k in range(7):
        yy=.107-.035*k
        path('steel',[(-.010,yy,.0105),(-.007,yy,.0168),(.007,yy,.0168),(.010,yy,.0105)],.00091,6,detail=3)
        for s in (-1,1):cyl('te-gasket',s*.01,yy,.0102,.00147,.00024,10,detail=3)
    _paper_label('匀速圆周运动',-.106,.096,.01032,.101,.014,'te-mark','bold')
    _paper_label('教学过程',.106,.096,.01032,.066,.014,'te-mark','bold')
    content=[
      (('教学目标','理解线速度与角速度的区别','通过实例认识向心加速度'),
       ('教学器材','转盘、彩色标记、细线和小球','演示前标记圆盘上的两个点'),
       ('课堂提问','同一转盘上两个点的周期相同，','它们的线速度是否相同？')),
      (('观察','让同学描述转动中各点的轨迹。','比较两点在相同时间内转过的角度。'),
       ('归纳','同一转盘上各点的角速度相同。','离轴越远，线速度越大。'),
       ('练习','让车轮绕固定轴做匀速转动。','标出轮缘某点的速度和加速度。'))]
    for side,rows in enumerate(content):
        x=-.106 if not side else .106
        rules=[]
        for i,(title,t1,t2) in enumerate(rows):
            y=.069-i*.060
            rules.append((x-.086,y,x+.086,y,.00061))
            _paper_label(title,x-.062,y-.012,.01037,.043 if not side else .022,.0083,'te-jade','bold')
            for j,t in enumerate((t1,t2)):
                w=len(t)*.00827
                _paper_label(t,x-.081+w/2,y-.028-j*.013,.01034,w,.0081,'te-mark','sans')
        _print_lines('#84a39a',rules,.01018)
    _print_lines('te-brush',[(.027,-.037,.108,-.038,.00082),(-.183,-.098,-.083,-.096,.00087),
                          (-.051,.054,-.045,.047,.0011),(-.045,.047,-.032,.065,.0011)],.01047)
    _paper_label('留两分钟讨论',.124,-.111,.01041,.068,.0083,'te-brush','kai',rz=.045)
    for i,col in enumerate(('#e4c573','#c88064','#7eafa1')):
        box(col,.204,.076-.028*i,.009,.042,.020,.00065,rz=.060*(i-1),detail=3)
    _binder(-.134,.150,.007)

def _closeup_materials():
    with proto('te-handbook'):_physics_volume()
    with proto('te-physics-spread'):_open_physics()
    with proto('te-revision'):_revision_card()
    with proto('te-redpen'):_pen('te-brush')
    with proto('te-teacher-handout'):_teacher_handout()



def _student_supplies():
    with proto('te-tumbler'):
        _lathe('te-metalblue',[(.034,.003),(.036,.009),(.0394,.185),(.0393,.197)])
        _lathe('steel',[(.0394,.190),(.0409,.191),(.041,.200),(.0394,.202)])
        _lathe('te-navy',[(.0385,.2003),(.0393,.202),(.0393,.228),(.0384,.234),
                          (.036,.2368),(.032,.2376)])
        _lathe('te-tube',[(.0253,.2377),(.0257,.2382),(.0245,.2389)])
        _lathe('te-navy',[(.033,.0002),(.036,.001),(.0368,.0033),(.0368,.0071)])
        for z in (.205,.211,.217):
            _lathe('te-metalblue',[(.0394,z-.00065),(.03955,z),(.0394,z+.00065)],d=3)
        _insulated_handle()
        _lathe('te-grille',[(.0198,.2390),(.0197,.23941)],d=3)
        _lathe('te-tube',[(.0188,.23943),(.0185,.23972)],d=3)
        for s in (-1,1):
            cyl('te-navy',.036,.0003,.187+s*.005,.0053,.010,10,ry=pi*.5,detail=3)
    with proto('te-flask'):
        cyl('te-paper',0,0,.091,.033,.182,22,r2=.035,detail=2)
        cyl('te-clay',0,0,.007,.034,.014,22,detail=2)
        cyl('steel',0,0,.183,.035,.004,22,detail=2)
        cyl('te-clay',0,0,.195,.035,.021,22,r2=.033,detail=2)
        cyl('te-paper',0,0,.209,.032,.007,22,r2=.027,detail=2)
        cyl('te-frame',0,0,.213,.016,.002,20,detail=3)
        box('te-paper',0,-.035,.194,.018,.006,.012,bevel=.002,detail=3)
    with proto('te-water'):
        # Ribbed clear bottle, partial liquid fill, narrow shoulder and blue cap.
        cyl('te-transparent',0,0,.082,.031,.159,18,r2=.032,detail=2)
        cyl('te-lightglass',0,0,.057,.0301,.108,18,detail=2)
        cyl('te-transparent',0,0,.179,.032,.036,18,r2=.013,detail=2)
        cyl('te-cerulean',0,0,.203,.0149,.017,18,detail=2)
        cyl('te-sky',0,0,.100,.032,.032,18,detail=2)
        cyl('te-paper',0,0,.110,.0323,.008,18,detail=3)
        cyl('te-id',0,0,.084,.0324,.0024,18,detail=3)
        for z in (.009,.018,.039,.049,.059,.124,.133,.142,.151):
            cyl('te-transparent',0,0,z,.0325,.003,18,detail=3)
    with proto('te-cup'):
        cyl('te-jade',0,0,.062,.036,.124,18,r2=.043,detail=2)
        cyl('te-olive',0,0,.125,.044,.007,18,detail=2)
        cyl('te-paper',0,0,.132,.042,.007,18,r2=.034,detail=2)
        cyl('te-jade',0,0,.137,.011,.007,16,detail=3)
        path('te-jade',[(.035,0,.109),(.055,0,.11),(.068,0,.098),(.064,0,.063),
                        (.046,0,.043),(.032,0,.044)],.006,7,detail=2)
    for i,(name,c,trim) in enumerate((('te-pouch','te-olive','te-canvas'),
                                       ('te-pouch-blue','te-canvas','te-sky'),
                                       ('te-pouch-red','te-redcanvas','te-clock'))):
        with proto(name):_cloth_case(i,c,trim)
    with proto('te-pencil'):
        rod('#c88a3c',(-.068,0,.0037),(.064,0,.0037),.0039,6,detail=3)
        rod('te-oak',(.064,0,.0037),(.077,0,.0037),.0039,6,r2=.0009,detail=3)
        rod('ink',(.077,0,.0037),(.079,0,.0037),.00091,6,r2=.0002,detail=3)
        rod('steel',(-.077,0,.0037),(-.068,0,.0037),.004,9,detail=3)
        rod('#c18778',(-.082,0,.0037),(-.077,0,.0037),.0038,9,detail=3)
    with proto('te-triangle'):
        pts=[(-.065,-.038),(.065,-.038),(-.065,.038)]
        inner=[(-.051,-.024),(.014,-.024),(-.051,.014)]
        for i in range(3):
            slab('te-transparent',[pts[i-1],pts[i],inner[i],inner[i-1]],0,.0025,detail=3)
        _print_lines('te-mark',[(x,-.037,x,-.031 if i%5==0 else -.034,.00043)
                                for i,x in enumerate(lin(-.06,.052,57))],.00263)
    with proto('te-spectacles'):
        for s in (-1,1):
            x=s*.031
            cyl('te-lightglass',x,0,.014,.021,.0012,18,detail=3)
            path('te-gasket',[(x+.026*cos(a),.021*sin(a),.014)
                               for a in [j*2*pi/18 for j in range(18)]],
                 .0012,n=5,closed=True,detail=3)
            path('te-gasket',[(s*.056,.005,.014),(s*.066,.005,.010),
                              (s*.064,.003,.004),(-s*.036,-.005,.003),
                              (-s*.046,-.013,.0018)],.0015,n=5,detail=3)
        path('te-gasket',[(-.006,.003,.014),(0,.005,.016),(.006,.003,.014)],
             .0012,n=5,detail=3)
    with proto('te-note-square'):
        box('#ddb95d',0,0,.004,.075,.075,.008,detail=3,bevel=.0014)
        box('#f0db8e',0,0,.00815,.074,.075,.0003,detail=3)
        _paper_label('课后练习',0,.018,.00833,.043,.009,'te-mark')
        _paper_label('重画受力图',-.001,.002,.0084,.040,.0069)
        _paper_label('整理错题',-.005,-.011,.0084,.032,.0069)
    with proto('te-homework'):
        # Lightweight loose exercise sheets with printed prompts and answer lines.
        for i in range(3):
            box('te-paper',i*.002,0,.00073+i*.0008,.209,.284,.001,
                rz=.047*(1-i),detail=2)
        with at(.004,0,.0029,-.047):
            _paper_label('物理练习',0,.121,.00002,.043,.009,'te-mark','bold')
            _paper_label('匀速圆周运动',0,.108,.00002,.045,.0065,'te-mark','serif')
            _print_lines('te-wire',[(x,y,x+.079,y,.00038) for x in (-.087,.008)
                                   for y in lin(-.124,.081,14)],.00006)
            for x,y,w,t in ((-.049,.089,.073,'一、画出速度方向'),
                            (.047,.089,.071,'二、求向心加速度'),
                            (-.049,-.040,.073,'三、写出周期公式'),
                            (.047,-.040,.071,'四、画受力示意图')):
                _paper_label(t,x,y,.00010,w,.0068,'te-mark','sans')
            curve=[(-.050+.027*cos(t),.032+.027*sin(t)) for t in lin(0,2*pi,32)]
            _print_lines('te-mark',[(*u,*v,.00058) for u,v in zip(curve,curve[1:])]+
                         [(-.050,.032,-.032,.052,.00061)],.00009)

def _books():
    colors=('#506c91','#92675a','#5f857f','#81a0b7','#d0a265','#9985a3')
    labels=('数学','语文','物理','地理','英语','化学')
    for i,(col,name) in enumerate(zip(colors,labels)):
        with proto('te-book-'+str(i)):
            box(col,0,0,.001,.185,.253,.002,detail=2)
            box('te-paper2',0,.001,.010,.181,.249,.016,detail=2)
            box(col,0,0,.019,.185,.253,.002,detail=2)
            box(col,-.091,0,.010,.003,.252,.018,detail=2)
            _book_cover(i,col,name,.020)
            for k in (-.005,0,.005):
                box('te-paper',.009,-.12366,.010+k,.135,.0004,.0007,detail=3)
        with proto('te-stack-'+str(i)):
            for j in range(2+(i%4)):
                col2=colors[(i+j)%6]
                with at(.006*cos(i+j),.003*sin(j*3),.020*j,.08*sin(i+j*2)):
                    box(col2,0,0,.010,.185,.253,.020,detail=2)
                    box('te-paper2',.002,0,.010,.182,.254,.016,detail=2)
                    box('te-paper2',.093,0,.010,.001,.250,.016,detail=2)
                    box('te-spine',-.093,.030,.011,.001,.115,.005,detail=3)
                    if j==1+i%4:
                        _book_cover((i+j)%6,col2,labels[(i+j)%6],.020)
    for i,name in enumerate(('te-notebook','te-notebook-grid','te-notebook-red')):
        with proto(name):_notebook(i)
    _student_supplies()
    _closeup_materials()
    for i,col in enumerate(('te-canvas','te-redcanvas','te-olive')):
        with proto('te-bag-'+str(i)):_backpack(i,col)

def _backpack(i,col):
    # Horizontal fabric rings allow the sides to bow gently under the load.
    # The pocket and rolled top use their own profiles so the piping follows
    # the actual surface instead of disappearing into a bevel.
    def shell(m,profile,sy=0):
        vs=[];faces=[];rings=[]
        n=24
        for k,(z,w,d) in enumerate(profile):
            ring=[]
            for j in range(n):
                a=math.tau*j/n
                def pow44(x):return math.copysign(abs(x)**.54,x)
                b=.0012*sin(3*a+1.391*k+i)
                x=(w+b)*pow44(cos(a))+.0028*cos(k*.86+i)
                y=(d+b)*pow44(sin(a))+sy
                ring.append((x,y,z if k==0 else z+.0014*cos(2*a+k)))
            vs.extend(ring);rings.append(ring)
        for k in range(len(profile)-1):
            for j in range(n):
                a=k*n+j;b=k*n+(j+1)%n
                faces.append((a,b,b+n,a+n))
        bot=len(vs);top=bot+1
        vs.extend([(0,sy,profile[0][0]),(0,sy,profile[-1][0])])
        for j in range(n):
            a=(len(profile)-1)*n+j;b=(len(profile)-1)*n+(j+1)%n
            faces.extend([(bot,(j+1)%n,j),(top,a,b)])
        mesh(m,vs,faces,detail=2,smooth=True)
        return rings
    trim=('te-navy','te-clock','te-jade')[i]
    body=shell(col,[(0,.108,.058),(.012,.132,.067),(.045,.138,.073),
                    (.128,.137,.071),(.228,.139,.068),(.289,.129,.063),
                    (.318,.109,.048),(.337,.085,.039),(.347,.044,.029)])
    pocket=shell(col,[(.048,.094,.016),(.063,.111,.026),(.102,.115,.033),
                      (.163,.110,.030),(.184,.101,.022),(.188,.086,.013)],-.076)
    path(trim,body[2],.0025,5,closed=True,detail=3)
    path('te-gasket',pocket[4],.0022,5,closed=True,detail=3)
    for s in (-1,1):
        path('te-gasket',[(s*.085,.042,.307),(s*.088,.100,.293),(s*.090,.117,.255),
                          (s*.103,.117,.181),(s*.098,.099,.078),(s*.098,.063,.041)],
             .013,7,detail=3)
        path(trim,[(s*.130,.002,.032),(s*.146,.004,.051),(s*.144,.005,.157),
                   (s*.130,.009,.169)],.007,6,detail=3)
        with at(s*.133,-.016,.091):
            box(trim,0,0,0,.022,.078,.103,bevel=.009,detail=3)
            box('te-gasket',0,.002,.043,.023,.079,.014,bevel=.004,detail=3)
    # Join the seam over the shoulders and down both sides.
    seam=[(-.136,-.022,.132),(-.137,-.025,.214),(-.131,-.023,.274),
          (-.113,-.020,.313),(-.089,-.020,.335),(-.048,-.019,.346),
          (.005,-.019,.348),(.049,-.019,.346),(.091,-.020,.335),
          (.116,-.020,.313),(.132,-.023,.274),(.139,-.025,.214),(.136,-.022,.132)]
    path('te-gasket',seam,.0027,6,detail=2)
    path('te-gasket',[(-.045,0,.341),(-.043,0,.359),(-.029,0,.372),
                      (0,0,.376),(.030,0,.372),(.043,0,.359),(.045,0,.340)],
         .0072,n=7,detail=2)
    for x,z in ((.043,.182),(.055,.181)):
        box('steel',x,-.096,z,.009,.010,.012,detail=3)
        box(trim,x+.003,-.109,z-.015,.009,.005,.034,ry=-.21,rx=-.383,detail=3)
    box('te-paper2',.011,-.109,.104,.069,.003,.022,detail=3,bevel=.0011)
    for z,w in ((.106,.048),(.100,.032)):
        box(trim,.008,-.1107,z,w,.0005,.002,detail=3)
    if i==0:
        for s in (-1,1):
            box('te-bead',s*.042,-.070,.248,.011,.004,.042,rx=-.08,ry=-.5,detail=3)
    elif i==1:
        cyl('te-paper2',0,-.071,.256,.018,.003,18,rx=pi*.5,detail=3)
        cyl(trim,0,-.073,.256,.013,.003,18,rx=pi*.5,detail=3)
    else:
        box(trim,0,-.072,.246,.036,.004,.036,ry=.7854,detail=3)
        box('te-olive',0,-.075,.246,.024,.003,.024,ry=.7854,detail=3)


def _teaching_wall_props():
    # All teaching-wall props face -Y in their own frame. See qq2.jpg.
    with proto('te-blackboard'):
        box('te-frame',0,-.036,1.690,4.171,.072,1.277,bevel=.012,detail=1)
        box('te-gasket',0,-.082,1.690,4.118,.024,1.224,detail=1)
        for side in (-1,1):
            box('te-board',side*1.495,-.102,1.690,1.104,.024,1.190,detail=1)
        box('black',0,-.103,1.690,1.945,.043,1.188,bevel=.009,detail=1)
        box('te-lcd',0,-.127,1.716,1.883,.008,1.058,detail=1)
        # These lie behind the switchable lesson sheet. The opening-day photograph
        # shows a dark blue idle screen with a thin white tool strip at its foot.
        box('te-slate',0,-.1315,1.220,1.876,.001,.057,detail=2)
        box('te-paper',0,-.1324,1.225,.692,.0008,.046,detail=2)
        box('te-paper',.738,-.1324,1.225,.226,.0008,.044,detail=2)
        box('te-paper',-.862,-.1324,1.225,.057,.0008,.046,detail=2)
        for i,x in enumerate(lin(-.309,.307,13)):
            col=('te-slate','te-cerulean','te-brush','te-jade')[i%4]
            cyl(col,x,-.1333,1.225,.011,.001,9,rx=pi*.5,detail=3)
        for i in range(3):
            box('te-paper',-.905+i*.036,-.1323,2.213,.024,.0008,.021,detail=3)
            box('te-cerulean',-.905+i*.036,-.1332,2.215,.017,.0008,.007,detail=3)
        for i in range(4):
            box('te-slate',.665+i*.047,-.1333,1.224,.027,.001,.012,detail=3)
        box('alu',0,-.147,1.055,4.18,.128,.040,bevel=.006,detail=1)
        box('te-gasket',0,-.150,1.075,4.091,.091,.005,detail=3)
        box('steel',0,-.195,1.088,4.17,.010,.023,detail=2)
        for s in (-1,1):
            for x in (.797,.831,.864):
                cyl('te-bead',s*x,-.127,1.133,.006,.006,8,rx=pi*.5,detail=3)
            box('te-gasket',s*1.218,-.140,1.099,.135,.068,.045,bevel=.007,detail=2)
            box('te-chalk',s*1.218,-.140,1.126,.128,.065,.012,detail=3)
            box('te-wire',s*.969,-.125,1.692,.013,.015,1.16,detail=2)
        for j,m in enumerate(('te-chalk','#d2b062','#c79690','te-chalk')):
            cyl(m,-.86+.094*j,-.162,1.085,.007,.061-.012*(j%3),7,
                ry=pi*.5,rz=.19*cos(j),detail=3)
        cyl('te-cerulean',.732,-.127,1.132,.0036,.004,7,rx=pi*.5,detail=3)
        # natural chalk wipe traces, predominantly on the two lower thirds
        for s in (-1,1):
            for k in range(6):
                x=s*(1.20+.092*k)
                z=1.251+.082*(k%3)+.016*cos(k)
                box('#34413b',x,-.1144,z,.218,.0008,.0022,ry=.1*sin(k),detail=3)
    with proto('te-clockface'):
        box('te-clock',0,-.036,0,.388,.070,.384,bevel=.016,detail=1)
        box('te-paper',0,-.072,0,.337,.009,.331,detail=1)
        for i in range(60):
            a=i*pi/30
            large=i%5==0
            l=.017 if large else .008
            beam('te-mark',(.153*sin(a),-.078,.153*cos(a)),
                 ((.153-l)*sin(a),-.078,(.153-l)*cos(a)),.002,.005 if large else .002,
                 detail=2 if large else 3)
        for l,a,w,c in ((.079,10.18*pi/6,.011,'ink'),(.120,11*pi/30,.007,'black'),
                       (.135,37*pi/30,.002,'red')):
            beam(c,(0,-.082,0),(l*sin(a),-.082,l*cos(a)),.003,w,detail=2)
        cyl('te-clock',0,-.086,0,.010,.006,9,rx=pi*.5,detail=2)
    with proto('te-speaker'):
        box('ink',0,-.076,0,.188,.145,.334,bevel=.010,detail=1)
        box('dark',0,-.153,0,.174,.009,.312,bevel=.003,detail=1)
        cyl('black',0,-.158,-.047,.074,.006,16,rx=pi*.5,detail=2)
        cyl('te-gasket',0,-.163,-.047,.032,.006,14,rx=pi*.5,detail=2)
        cyl('black',0,-.158,.089,.035,.004,12,rx=pi*.5,detail=2)
        for x in lin(-.07,.07,10):
            box('dark',x,-.167,0,.002,.002,.296,detail=3)
    with proto('te-boardlamp'):
        box('te-bladewhite',0,0,2.492,1.200,.099,.071,rx=-.53,bevel=.008,detail=1)
        box('light',0,.021,2.460,1.175,.085,.009,rx=.55,detail=1)
        for x in (-.459,.459):
            cyl('te-wire',x,0,3.205,.005,1.390,7,detail=1)
            cyl('te-bladewhite',x,0,CLEAR-.021,.026,.042,8,detail=2)
    with proto('te-daylamp'):
        box('te-bladewhite',0,0,2.968,.301,1.200,.035,bevel=.008,detail=1)
        box('light',0,0,2.948,.276,1.170,.008,detail=1)
        for y in (-.476,.476):
            cyl('te-wire',0,y,3.442,.005,.915,7,detail=1)
            cyl('te-bladewhite',0,y,CLEAR-.016,.028,.032,8,detail=2)
        for y in lin(-.503,.503,7):
            box('te-diffuser',0,y,2.943,.272,.006,.003,detail=3)
    with proto('te-ac'):
        box('te-bladewhite',0,-.130,0,1.103,.256,.303,bevel=.037,detail=1)
        box('white',0,-.255,.019,1.062,.031,.218,bevel=.013,detail=2)
        box('te-gasket',0,-.184,-.139,.966,.110,.025,rx=-.38,detail=1)
        box('te-bead',0,-.221,-.148,.975,.091,.014,rx=-.38,detail=2)
        for x in lin(-.415,.415,11):
            box('te-grille',x,-.189,-.152,.004,.088,.022,rz=.12,detail=3)
        for y in (-.055,-.081,-.107,-.133):
            box('te-frame',0,y,.152,.899,.007,.002,detail=3)
        box('te-navy',-.421,-.272,.076,.073,.003,.024,detail=2)
        cyl('lamp',.406,-.273,.055,.004,.003,8,rx=pi*.5,detail=2)
    with proto('te-lectern'):
        box('plinth',0,0,.042,1.083,.531,.084,bevel=.008,detail=1)
        box('te-oak',0,-.234,.568,1.055,.065,.986,bevel=.007,detail=1)
        for s in (-1,1):
            box('te-oak',s*.512,0,.577,.061,.501,1.005,bevel=.006,detail=1)
            box('te-bead',s*.4,-.267,.58,.010,.005,.893,detail=2)
        box('oak',0,0,.575,1.034,.501,.026,detail=2)
        box('te-bead',0,0,1.086,1.149,.590,.061,bevel=.013,detail=1)
        box('te-oak',0,0,1.117,1.121,.566,.009,bevel=.004,detail=1)
        box('te-wire',0,.265,1.134,1.087,.015,.034,detail=2)
        # small inset classroom controller, cable grommet and desk microphone
        box('te-gasket',-.281,.008,1.125,.349,.220,.010,detail=2)
        box('te-slate',-.281,.008,1.131,.302,.172,.003,detail=2)
        for i in range(4):
            box('te-cerulean',-.36+.057*i,.014,1.133,.048,.046,.001,detail=3)
        cyl('plinth',.416,-.195,1.124,.032,.006,10,detail=2)
        cyl('te-gasket',-.441,-.188,1.129,.035,.016,10,detail=2)
        path('te-gasket',[(-.441,-.188,1.137),(-.441,-.184,1.37),(-.409,-.159,1.413),
                          (-.325,.044,1.462)],.007,8,detail=2)
        rod('dark',(-.325,.044,1.462),(-.298,.109,1.479),.015,n=14,detail=2)
        rod('te-frame',(-.325,.044,1.462),(-.322,.051,1.464),.0156,n=14,detail=3)
        ball('te-gasket',-.298,.109,1.479,.0154,n=14,detail=3)
        for j in range(5):
            cyl('te-paper',-.342+j*.023,-.038,1.1338,.0047,.001,10,detail=3)
        for j,z in enumerate((.601,.627)):
            box(('te-navy','te-jade')[j],-.067,.128,z,.281,.182,.026,detail=3,bevel=.002)
            box('te-paper2',-.066,.219,z,.272,.003,.021,detail=3)
    with proto('te-bin-round'):
        cyl('te-bin',0,0,.239,.163,.478,20,r2=.193,detail=1)
        cyl('te-brush',0,0,.440,.197,.045,20,detail=1)
        cyl('te-bin',0,0,.485,.212,.044,20,detail=1)
        cyl('te-brush',0,0,.509,.170,.007,18,detail=2)
        box('te-bin',0,.033,.522,.118,.026,.028,bevel=.006,detail=2)
        box('dark',0,-.171,.045,.104,.071,.032,detail=2)
    with proto('te-sockets'):
        box('white',0,-.009,0,.086,.018,.086,bevel=.005,detail=2)
        for x in (-.015,.015):
            box('te-gasket',x,-.019,.013,.0038,.002,.014,detail=3)
            box('te-gasket',x,-.019,-.019,.0038,.002,.012,ry=x*34,detail=3)
        box('te-gasket',0,-.019,-.006,.0038,.002,.012,detail=3)
    with proto('te-lightswitch'):
        box('white',0,-.011,0,.165,.022,.086,bevel=.005,detail=1)
        for i in range(3):
            box('te-bladewhite',-.052+i*.052,-.025,0,.046,.018,.068,
                rx=.123,bevel=.003,detail=2)
            box('te-jade',-.052+i*.052,-.036,-.016,.014,.002,.003,detail=3)
    with proto('te-plaque'):
        # Numeric class identifier and scheduled period are written per room.
        box('te-gasket',0,-.028,0,.559,.052,.345,bevel=.014,detail=1)
        box('te-slate',0,-.058,0,.522,.008,.309,detail=1)
        box('te-cerulean',-.144,-.063,0,.230,.003,.295,detail=2)
        box('te-sign-lcd',.119,-.063,-.005,.258,.003,.255,detail=2)
        for j in range(5):
            box('te-wire',.118,-.065,-.102+j*.039,.224,.001,.002,detail=3)
            box('te-cerulean',.045,-.065,-.088+j*.039,.061,.001,.019,detail=3)
        cyl('#5ca873',.260,-.057,.151,.0035,.006,7,rx=pi*.5,detail=2)

def _school_art():
    with proto('te-dreammap'):
        box('te-paper',0,-.006,0,.91,.012,.712,detail=1)
        box('te-map',0,-.013,.20,.894,.003,.287,detail=1)
        for j in range(3):
            box('#cae3e6',0,-.015,.12-j*.04,.888,.002,.014,detail=2)
        for i in range(16):
            x=.411*cos(i*1.656)
            z=.22+.112*sin(i*2.09)
            cyl('te-paper',x,-.016,z,.005+.003*(i%2),.003,6,rx=pi*.5,detail=3)
        for j,c in enumerate(('#4f95ae','#a36e58','#8d8bb1','#6c957e','#deac64')):
            x=-.346+j*.174; z=-.114+.053*cos(j*1.9)
            cyl(c,x,-.018,z,.042,.005,9,rx=pi*.5,detail=2)
            for k in range(3):
                box('te-wire',x,-.017,z-.064-k*.018,.112-.016*k,.002,.004,detail=3)
        # originally illustrated paper airplane
        mesh('white',[(-.365,-.019,.165),(-.220,-.019,.278),(-.291,-.019,.132),
                      (-.325,-.019,.205)],[[0,1,3],[3,1,2]],detail=2)
        mesh('te-slate',[(-.29,-.020,.134),(-.316,-.020,.132),(-.27,-.020,.196)],
             [[0,2,1]],detail=2)
    with proto('te-classchart'):
        box('te-frame',0,-.016,0,.813,.032,.607,detail=1)
        box('te-jade',0,-.034,0,.793,.009,.587,detail=1)
        for j in range(8):
            box('#abbdac',0,-.040,-.255+j*.059,.729,.0015,.0028,detail=2)
        for x in lin(-.363,.363,7):
            box('#abbdac',x,-.040,-.048,.0024,.0015,.414,detail=2)
        for j in range(36):
            if j%9==0:continue
            box('te-paper2',-.301+(j%6)*.121,-.041,.13-(j//6)*.059,
                .041+.021*sin(2*j),.002,.006,detail=3)
    # The six pupil projects are fictional examples on the school's documented
    # career-planning themes. No names, grades or data are taken from students.
    projects=(
        ('画下校园里最喜欢的一角','辨认树叶的形状和纹理','用相机记录四季的变化','课外阅读与观察记录'),
        ('读懂图例，量取实际距离','画出操场和跑道的平面图','分组核对测量结果','本月技能练习记录'),
        ('喜欢画画，也喜欢做实验','了解工业设计与建筑学','查找大学的专业介绍','专业资料阅读记录'),
        ('观察午后旗杆影子的方向','每隔半小时量一次影长','整理数据并画出折线图','本周观察次数统计'),
        ('先标出题目里的已知条件','尝试用另一种方法解题','比较两种方法的适用范围','每周错题复盘记录'),
        ('为读书会准备一段分享','从一个问题引出故事','听完交流后补充读书笔记','课后阅读时间记录'),
    )
    for rich in (False, True):
        with proto('te-rearboard-sample' if rich else 'te-rearboard'):
            box('te-frame',0,-.024,0,4.33,.048,1.263,detail=1)
            box('te-board2',0,-.050,0,4.26,.019,1.198,detail=1)
            box('alu',0,-.111,-.615,4.34,.13,.029,detail=2)
            for j in range(6):
                with at(-1.746+.704*j,-.067,-.099,0):
                    box('te-paper',0,0,0,.541,.009,.74,ry=.03*sin(j*1.4),detail=2)
                    box(_palette_pencils()[j],0,-.006,.264,.441,.004,.052,detail=2)
                    if rich:
                        for k,line in enumerate(projects[j]):
                            w=len(line)*(.026 if k<3 else .021)
                            text3d(line,0,-.006,.176-k*.061,w,.026 if k<3 else .021,
                                   'ink' if k<3 else 'te-jade',font='serif',detail=3,depth=.0005)
                        for z in (-.055,-.141,-.227,-.319):
                            box('te-paper2',0,-.0058,z,.442,.001,.002,detail=3)
                    else:
                        for k in range(6):
                            box('te-wire',-.020,-.007,.19-k*.04,.40-.045*(k%3),.002,.006,detail=3)
                    for k in range(4):
                        ht=.070+.15*abs(sin(j+k*1.1))
                        box(_palette_pencils()[(j+k)%6],-.14+k*.09,-.008,-.318+ht*.5,
                            .061,.002,ht,detail=3)
                    for x in (-.225,.225):
                        cyl('te-yellow',x,-.010,.348,.009,.009,6,rx=pi*.5,detail=3)


def _fenestration():
    # Repetition follows the local photo: a row of tall sliding sashes and short
    # fixed transoms, with the air-conditioner grille between classroom bays.
    with proto('te-room-window'):
        w=7.42
        box('te-lightglass',0,.005,2.147,w,.012,2.298)
        for x in (-w/2,w/2):
            box('te-window-alu',x,0,2.147,.078,.112,2.365)
        for z,t in ((.988,.084),(2.708,.069),(3.303,.079)):
            box('te-window-alu',0,0,z,w,.099,t)
        for x in (-w/6,w/6):
            box('te-window-alu',x,0,2.147,.085,.105,2.31)
        for j in range(3):
            x0=(j-1)*w/3
            for sign in (-1,1):
                x=x0+sign*(w/18)
                box('te-window-alu',x,-.010,1.855,.050,.086,1.694,detail=1)
                box('te-grille',x+.027*sign,.030,1.855,.036,.042,1.694,detail=1)
                box('te-gasket',x-.027*sign,.036,1.855,.008,.007,1.627,detail=2)
                box('te-bead',x,.054,1.659,.023,.010,.098,detail=2)
            for zz in (1.047,2.649):
                box('te-grille',x0,.033,zz,w/3-.084,.056,.035,detail=1)
        # Room-side aluminium trim on the fixed stiles and transom. Leave
        # the three sliding leaves, their channels and handles free.
        for x in (-w/2,-w/6,w/6,w/2):
            end=abs(x)>3.
            box('te-sash-cap',x,.0578 if end else .0543,2.147,.074 if end else .082,
                .0036,2.328,bevel=.0009,detail=1)
        for z,t in ((.988,.084),(2.708,.069),(3.303,.079)):
            box('te-sash-cap',0,.0512,z,w-.082,.0034,t-.003,bevel=.0008,detail=1)
        for z in (2.748,3.259):
            box('rubber',0,.034,z,w-.081,.018,.009,detail=2)
        box('te-sill',0,.020,.954,7.51,.418,.042,detail=1)
        box('plinth',0,-.170,.921,7.46,.011,.014,detail=2)
    # Each sun-facing bay has a louvred compressor screen on its western edge.
    # The broad end pair is especially visible in the south-facing oblique photo.
    for name,w in (('te-grille-inner',1.024),('te-grille-end',1.530)):
        with proto(name):
            box('te-window-alu',0,0,2.160,w,.040,2.337)
            box('te-bead',0,.025,2.160,w-.047,.014,2.268,detail=1)
            for z in lin(1.071,3.257,23):
                box('te-screen-alu',0,.061,z,w-.048,.068,.049,rx=.47,detail=1)
            for x in (-(w-.039)*.5,(w-.039)*.5):
                box('te-window-alu',x,.035,2.159,.039,.090,2.332,detail=1)
            box('te-sill',0,.031,.975,w+.066,.153,.045,detail=1)
    with proto('te-corr-glazing'):
        # Northern glazing of the upper classroom corridor.
        box('tint',0,.016,2.087,7.713,.012,2.265)
        for z in (.956,2.684,3.226):
            box('te-frame',0,0,z,7.778,.093,.063)
        for j,x in enumerate(lin(-3.85,3.85,10)):
            if j%3==0:
                box('te-frame',x,0,2.093,.078,.099,2.254)
            else:
                box('te-frame',x,0,1.822,.052,.079,1.701,detail=1)
                box('te-gasket',x-.019,.042,1.822,.009,.004,1.661,detail=2)
        box('te-sill',0,.020,.905,7.811,.340,.040,detail=1)
    with proto('te-door-trim'):
        for s in (-1,1):
            # Corridor-facing leaf axis y = -30 mm. The stop is on the room side.
            box('te-bladewhite',s*.570,.0595,1.356,.054,.101,2.712,detail=1)
            box('te-bladewhite',s*.5835,-.0505,1.356,.027,.119,2.712,detail=1)
            box('te-grille',s*.548,.005,1.064,.044,.008,2.128,detail=2)
        box('te-lightglass',0,.003,2.414,1.094,.012,.535,detail=1)
        for z in (2.143,2.688):
            box('te-bladewhite',0,0,z,1.149,.220,.058,detail=1)
        box('te-frame',0,0,2.416,.046,.105,.497,detail=2)
    with proto('te-threshold'):
        box('steel',0,0,.003,1.104,.192,.006,detail=2)
    with proto('te-threshold-pvc'):
        # The centre of the finished-floor joint is 30 mm outside the jamb.
        # A glued, shallow stainless cover clears the swinging leaf by 8 mm.
        profile=[(-.050,.0003),(-.044,.0025),(-.016,.0025),(-.010,.0003)]
        mesh('te-brushed-steel',[(x,y,z) for x in (-.537,.537) for y,z in profile],
             [(i,i+4,i+5,i+1) for i in range(3)],detail=1)
    with proto('te-high-window'):
        box('te-lightglass',0,0,2.279,4.538,.013,.855,detail=1)
        for z in (1.862,2.683):
            box('te-bladewhite',0,0,z,4.574,.130,.045,detail=1)
        for x in lin(-2.25,2.25,6):
            box('te-bladewhite',x,0,2.271,.054,.11,.848,detail=1)
        box('te-frame',0,0,2.454,4.522,.087,.035,detail=2)
    with proto('te-locker'):
        # One 3-by-3 storage bay, used along the wide civilised corridors.
        box('te-bead',0,.01,.658,1.210,.373,1.209,detail=1)
        box('te-frame',0,.022,.030,1.162,.326,.060,detail=2)
        box('te-grille',0,0,1.268,1.232,.396,.018,detail=2)
        for j in range(3):
            for i in range(3):
                x=(j-1)*.40
                z=.265+i*.399
                box('te-bladewhite',x,-.183,z,.393,.020,.392,bevel=.005,detail=2)
                box('te-sill',x,-.194,z,.248,.003,.273,bevel=.001,detail=3)
                box('te-bladewhite',x,-.196,z,.221,.003,.249,detail=3)
                box('te-wire',x+.150,-.198,z+.082,.035,.014,.083,detail=2)
                box('te-gasket',x+.149,-.205,z+.082,.022,.003,.062,detail=3)
                for d in (-.156,-.169):
                    box('te-frame',x,-.195,z+d,.168,.003,.005,detail=3)

def _room_perimeter(code, first, last, hero, opened, vinyl):
    # Teaching wall shared with the neighbouring room.
    for v in ((-4.60,4.60) if first else (4.60,)):
        box('te-plaster',0,v,(CLEAR+1.02)/2,7.92,.16,CLEAR-1.02)
        box('te-wainscot',0,v,.51,7.92,.16,1.02,detail=1)
        box('plinth',0,v,.048,7.914,.172,.096,detail=2)
        box('collision',0,v,CLEAR*.5,7.92,.159,CLEAR,solid=True)
    # South facade and correctly recessed glazing. v increases towards the board.
    # The front pier is wider than the rear pier in the classroom photograph.
    # Offsetting the opening also aligns it with the southern louvred elevation.
    offset=-.414
    with at(-3.95,offset,0,-pi/2):
        # At rz = -pi/2 the local front faces the classroom's -X (south).
        # The window's X axis here runs towards decreasing v.
        # Separate the weathered exterior from the clean inside finish.
        box('te-wainscot',offset,0,.482,9.20,.214,.964)
        box('te-plaster',offset,0,3.611,9.20,.214,.578)
        # Left and right jamb dimensions account for a continuous 9.2 m bay.
        for lo,hi in ((offset-4.60,-3.715),(3.712,offset+4.60)):
            _span('te-wainscot',lo,-.107,.964,hi,.107,1.02,d=1)
            _span('te-plaster',lo,-.107,1.02,hi,.107,3.322)
        # The warmer outer render is a finish on the sun-facing face only.
        for lo,hi,b,t in ((offset-4.60,offset+4.60,0,.964),
                          (offset-4.60,offset+4.60,3.322,3.9),
                          (offset-4.60,-3.715,.964,3.322),
                          (3.712,offset+4.60,.964,3.322)):
            _span('te-suncoat',lo,-.116,b,hi,-.106,t)
        box('collision',offset,0,CLEAR*.5,9.195,.214,CLEAR,solid=True)
        box('plinth',offset,.115,.045,9.043,.016,.09,detail=2)
        inst('te-room-window',0,0,0)
    # Frosted clerestories, a pair of inward-trimmed outward-opening wood doors.
    u=3.95
    box('collision',u,-.195,CLEAR*.5,.174,6.216,CLEAR,solid=True)
    for lo,hi in ((-4.52,-4.475),(-3.305,-2.265),(2.265,2.915),(4.085,4.52)):
        _span('te-wainscot',u-.090,lo,0,u+.09,hi,1.02)
        _span('te-plaster',u-.090,lo,1.02,u+.09,hi,2.700)
        _span('plinth',u-.099,lo,0,u+.099,hi,.090,d=2)
        if abs(lo+hi)>7:
            _span('collision',u-.09,lo,0,u+.09,hi,CLEAR,True)
    _span('te-wainscot',u-.09,-2.265,0,u+.09,2.265,1.02)
    _span('te-plaster',u-.09,-2.265,1.02,u+.09,2.265,1.856)
    _span('te-plaster',u-.09,-4.52,2.700,u+.09,4.52,CLEAR)
    _span('plinth',u-.099,-2.265,0,u+.099,2.265,.090,d=2)
    inst('te-high-window',u,0,0,pi*.5)
    for front in (True,False):
        v=3.50 if front else -3.89
        inst('te-door-trim',u,v,0,pi*.5)
        inst('te-threshold-pvc' if vinyl else 'te-threshold',u,v,0,pi*.5)
        _span('collision',u-.09,v-.585,2.120,u+.09,v+.585,CLEAR,True)
        door(u+.030,v,0,1.078,2.120,rz=pi*.5,style='white',
             hinge='right' if front else 'left',swing=-1,
             opened=opened if front else (.067 if hero else 0),label=code+' 教室门')
    # Smart sign on the corridor side.
    inst('te-plaque',u+.091,2.554,1.620,pi/2,detail=1)
    text3d(code,u+.161,2.410,1.635,.183,.054,'white',pi/2,font='bold',detail=2)
    text3d('课程表',u+.162,2.675,1.721,.117,.026,'te-id',pi/2,detail=3)
    box('te-id',u+.102,3.496,2.932,.029,.78,.224,detail=1)
    text3d(code,u+.121,3.496,2.932,.613,.151,'white',pi/2,font='bold',detail=1)
    inst('te-lightswitch',u-.092,2.643,1.22,-pi*.5,detail=1)
    inst('te-sockets',u-.092,-1.864,.35,-pi*.5,detail=2)
    inst('te-sockets',u-.092,1.070,.35,-pi*.5,detail=2)
    interact('switch',u-.136,2.643,1.222,radius=7.6,rz=-pi*.5)
    if hero:
        # Thin adhesive label and rockers directly above the switching point.
        with at(u-.092,2.643,1.220,-pi*.5):
            box('te-jade',0,-.0022,.122,.205,.0034,.082,detail=2,bevel=.0016)
            box('te-paper',0,-.0042,.122,.198,.0010,.075,detail=2)
            text3d('随手关灯',.017,-.0049,.123,.122,.024,'te-jade',
                   font='bold',depth=.00019,detail=2)
            _ring('te-jade',-.066,-.0057,.128,.012,.012,.0013,3,18)
            for z,w in ((.112,.014),(.108,.010)):
                box('te-jade',-.066,-.0056,z,w,.001,.0016,detail=3)
            for j in range(5):
                a=j*pi/4
                rod('te-jade',(-.066+.016*cos(a),-.0056,.128+.016*sin(a)),
                    (-.066+.021*cos(a),-.0056,.128+.021*sin(a)),.0008,6,detail=3)
            for j,label in enumerate(('一','二','三')):
                text3d(label,-.052+.052*j,-.036,.009,.012,.009,'te-mark',
                       font='sans',depth=.00021,detail=3)
            for s in (-1,1):
                cyl('te-frame',.078*s,-.0227,0,.0023,.0016,10,rx=pi*.5,detail=3)

def _class_teaching_end(hero,subject,reading=False,daylit=False):
    with at(0,4.518,0):
        inst('te-blackboard',0,0,0,detail=1)
        inst('te-clockface',0,0,2.532,detail=1)
        for s in (-1,1):
            inst('te-speaker',s*2.258,0,2.772,detail=1)
            inst('te-boardlamp',s*1.504,-.717,0,detail=1)
            inst('te-sockets',s*2.135,0,.767,detail=2)
            box('te-wire',s*2.258,-.010,3.419,.014,.013,.961,detail=2)
        inst('te-classchart',-2.743,0,1.412,detail=1)
        inst('te-dreammap',2.581,0,1.674,detail=1)
        # The front split unit sits on the window wall above the transom, with
        # its condensate elbow and mains lead returning into the short pier.
        inst('te-ac',-3.840,-.898,3.579,pi/2,detail=1)
        path('white',[(-3.746,-.363,3.544),(-3.744,-.273,3.480),
                      (-3.749,-.242,3.385),(-3.763,-.257,3.279),
                      (-3.798,-.355,3.213),(-3.858,-.445,3.203)],.031,9,detail=1)
        path('te-wire',[(-3.724,-.372,3.455),(-3.728,-.297,3.339),
                        (-3.739,-.166,3.086),(-3.770,-.141,2.955),
                        (-3.798,-.180,2.912),(-3.810,-.246,2.929)],.005,6,detail=2)
        inst('te-sockets',-3.840,-.246,2.933,pi/2,detail=2)
        box('te-bead',-3.806,-.247,2.932,.039,.031,.038,detail=2,bevel=.005)
        box('dark',-2.218,-.057,1.262,.111,.114,.387,bevel=.006,detail=1)
        box('te-bead',3.187,-.013,1.864,.181,.027,.122,detail=2)
        box('te-gasket',3.187,-.028,1.864,.156,.006,.099,detail=2)
        # Compensate for the main display standing proud of the chalkboard.
        interact('screen',0,-.137,1.716,w=1.878,h=1.053,
                 slide='stars' if subject==2 else 'lesson')
        text3d('梦想地图',2.596,-.026,1.889,.427,.087,'white',font='bold',detail=2)
        text3d('本周课程',-2.742,-.046,1.637,.383,.056,'te-paper',detail=2)
        if hero:
            # Chalk notation is geometry, no rasterised lettering on the glass.
            text3d('匀速圆周运动',-1.578,-.119,1.971,.514,.082,'te-chalk',font='kai',detail=2)
            text3d('v = 2πr / T',-1.615,-.119,1.800,.382,.067,'te-chalk',font='serif',detail=2)
            text3d('a = v² / r',-1.638,-.119,1.663,.331,.065,'te-chalk',font='serif',detail=2)
            text3d('ω = 2π/T',-1.298,-.119,1.509,.308,.065,'#d7bd87',font='serif',detail=2)
            path('te-chalk',[(-1.867,-.117,1.894),(-1.575,-.117,1.890),
                             (-1.338,-.117,1.903)],.0023,n=5,detail=2)
            _ring('te-chalk',1.471,-.120,1.727,.335,.335,.0028,2,32)
            for a,b in [((1.471,-.120,1.727),(1.687,-.120,1.982)),
                        ((1.687,-.120,1.982),(1.981,-.120,1.734)),
                        ((1.981,-.120,1.734),(1.957,-.120,1.789)),
                        ((1.981,-.120,1.734),(1.923,-.120,1.737))]:
                rod('te-chalk',a,b,.0035,6,detail=2)
            cyl('te-chalk',1.471,-.120,1.727,.013,.006,7,rx=pi/2,detail=2)
            text3d('r',1.475,-.120,1.900,.066,.079,'te-chalk',font='serif',detail=2)
            text3d('v',1.926,-.120,1.920,.077,.081,'te-chalk',font='serif',detail=2)
            for i in range(12):
                a=i*pi/6
                text3d(str(i or 12),.117*sin(a),-.084,2.532+.117*cos(a),
                       .052,.036,'ink',font='serif',detail=3)
            text3d('22',-3.565,-1.319,3.656,.039,.019,'te-paper',pi/2,detail=3)
        elif subject<3:
            text3d(('正弦定理','数列与求和','近地轨道')[subject],-1.505,-.119,1.982,
                   .730,.094,'te-chalk',font='kai',detail=2)
        box('te-oak',-.038,-1.026,.043,1.158,.597,.086,bevel=.009,detail=1)
        inst('te-lectern',-.038,-1.026,.086,detail=1)
        box('collision',-.038,-1.026,.601,1.159,.598,1.202,solid=True)
        if hero:
            # Teacher faces the opposite direction from the student seats.
            inst('te-teacher-handout',.173,-1.025,1.2077,pi-.065,detail=2)
            inst('te-redpen',.452,-1.007,1.2077,1.521,detail=3)
            inst('te-pencil',-.092,-1.077,1.2077,1.457,detail=3)
            with at(-.038,-1.026,.086):
                for i,t in enumerate(('音量','展台','电脑','大屏')):
                    _paper_label(t,-.36+.057*i,.014,1.1339,.032,.012,'te-paper','sans',rz=pi)
                _paper_label('多媒体教学中控',-.281,.072,1.1333,.143,.015,'te-paper','sans',rz=pi)
        else:
            inst('te-book-'+str(subject%6),.110,-.982,1.208,pi+.103,detail=2)
        inst('te-bin-round',3.087,-.321,0,detail=1)
        box('collision',3.087,-.321,.249,.342,.352,.496,solid=True)
    # Rear display and classroom culture wall.
    inst('te-rearboard-sample' if hero else 'te-rearboard',0,-4.518,1.685,pi,detail=1)
    title=('生涯彩虹图','家族职业树','学业规划书','我的梦想地图')[subject%4]
    text3d(title,0,-4.450,2.153,1.67,.15,'te-chalk',pi,font='kai',detail=2)
    if hero:
        for j,t in enumerate(('兴趣','能力','选择','实践','反思','成长')):
            text3d(t,1.746-.704*j,-4.439,1.851,.187,.035,'white',pi,font='bold',detail=3)
    inst('te-ac',-3.840,-3.624,3.577,pi/2,detail=1)
    path('white',[(-3.742,-4.153,3.544),(-3.747,-4.237,3.457),
                  (-3.771,-4.269,3.291),(-3.787,-4.285,3.167),
                  (-3.854,-4.347,3.106)],.031,8,detail=2)
    box('te-gasket',-3.822,-4.339,1.531,.013,.015,3.055,detail=2)
    path('te-gasket',[(-3.808,-4.327,3.134),(-3.819,-4.334,3.078),
                      (-3.822,-4.339,3.056)],.007,6,detail=2)
    for u in (-2.774,0,2.774):
        for v in (-2.636,0,2.636):
            inst('te-daylamp',u,v,0,detail=1)
    # The classroom photographs show the overhead pendants lit in daytime.
    if hero or daylit:
        light(-1.8,.82,2.924,68,'#f3f9ff',2.24,sy=4.42,when='always')
        light(1.83,-.65,2.924,76,'#f6faff',2.28,sy=4.84,when='always')
        light(0,3.83,2.418,24,'#f7fbff',3.63,sy=.38,when='always')
    else:
        light(0,.06,2.911,155,'#fff8e7',5.23,sy=5.78)


def _desk_contents(j,r,u,v,subject,hero):
    n=(7*r+j+3*subject)%6
    seed=R.random()
    if hero and (r,j) in ((5,4),(2,0),(0,5)):
        interact('book',u,v-.010,.775,rz=.651 if (r,j)==(5,4) else .202,proto='te-handbook')
        if (r,j)==(5,4):
            with at(u,v,.7607):
                inst('te-note-square',-.226,.074,0,-.104,detail=3)
                inst('te-pencil',-.228,-.065,0,1.472,detail=3)
                inst('te-redpen',.235,.052,0,1.409,detail=3)
                inst('te-triangle',.232,-.110,0,-.014,detail=3)
        return
    if not hero:
        if (r,j)==(3,2):
            # Outer edge of the central bank, within reach from the clear aisle.
            interact('book',u-.118,v-.017,.775,rz=.083*(subject-2))
            return
        if seed>.28:return
        with at(u,v,.7607,R.uniform(-.071,.071)):
            if seed<.099:
                inst('te-stack-'+str(n),-.167,.026,0,-.064,detail=2)
            elif seed<.145:
                inst('te-notebook-grid',-.048,-.026,0,.03,detail=2)
            elif seed<.160:
                inst('te-homework',-.053,-.022,0,-.096,detail=2)
            else:
                inst('te-book-'+str(n),-.057,-.014,0,.087,detail=2)
        return
    dice=random.Random(827*r+47*j+13*subject+71937)
    a=dice.uniform(-.18,.18)
    pens=('te-pouch','te-pouch-blue','te-pouch-red')
    notebooks=('te-notebook','te-notebook-grid','te-notebook-red')
    drinks={(0,4):'te-flask',(1,1):'te-water',(1,6):'te-cup',(2,3):'te-water',
            (3,0):'te-flask',(4,4):'te-tumbler',(5,5):'te-flask',(6,2):'te-water'}
    if (r,j)==(4,4):
        with at(u,v,.7607,.013):
            inst('te-notebook',-.041,-.029,0,.122,detail=2)
            inst('te-tumbler',.225,.126,0,.35,detail=2)
            inst('te-pouch-blue',-.081,.151,0,-.051,detail=2)
            inst('te-triangle',.216,-.108,0,.152,detail=3)
            inst('te-pencil',.210,-.171,0,-.087,detail=3)
        return
    if (r,j)==(6,4):
        with at(u,v,.7607):_paper_spread()
        return
    with at(u,v,.7607,dice.uniform(-.027,.027)):
        if (r,j)==(6,3):
            inst('te-homework',-.041,-.014,0,-.082,detail=2)
            inst('te-revision',.133,-.023,.0034,.241,detail=2)
            inst('te-redpen',.248,-.054,0,1.346,detail=3)
            inst('te-pouch-blue',-.226,.014,0,-1.476,detail=2)
        elif (r,j)==(3,4):
            inst('te-stack-0',-.162,.020,0,.055,detail=2)
            inst('te-homework',.075,-.017,0,.105,detail=2)
            inst('te-redpen',.202,-.018,0,1.464,detail=3)
        elif (r,j)==(4,3):
            inst('te-book-0',-.166,.026,0,-.187,detail=2)
            inst('te-homework',.084,-.031,0,.119,detail=2)
            inst('te-spectacles',.129,-.059,.0032,-.317,detail=3)
            inst('te-pencil',.245,-.015,0,-1.463,detail=3)
        elif (r,j)==(4,2):
            inst('te-pouch-red',-.122,.142,0,.085,detail=2)
            inst('te-notebook-red',-.091,-.034,0,-.134,detail=2)
            inst('te-note-square',.168,-.089,0,.083,detail=3)
        elif seed<.17:
            inst('te-stack-'+str(n),-.163,.026,0,a,detail=2)
            if dice.random()<.67:
                inst('te-book-'+str((n+2)%6),.061,-.041,0,-a*.47,detail=2)
            if dice.random()<.48:
                inst('te-pencil',.203,-.054,0,-1.421,detail=3)
        elif seed<.43:
            inst(dice.choice(notebooks),-.068,-.037,0,a,detail=2)
            if dice.random()<.51:
                inst(dice.choice(pens),-.103,.146,0,a*.46,detail=2)
            if dice.random()<.38:
                inst('te-triangle',.221,-.045,0,a*1.93,detail=3)
            elif dice.random()<.35:
                inst('te-spectacles',.207,-.063,0,a*1.74,detail=3)
        elif seed<.62:
            inst('te-homework',-.066,-.016,0,a,detail=2)
            if dice.random()<.63:
                inst('te-pencil',.115,-.049,0,1.35,detail=3)
            if dice.random()<.57:
                inst('te-note-square',-.246,.077,0,-a,detail=3)
        elif seed<.79:
            inst('te-book-'+str(n),-.118,-.024,0,a,detail=2)
            if dice.random()<.54:
                inst(dice.choice(pens),.149,-.028,0,a+1.46,detail=2)
        elif seed<.90:
            inst(dice.choice(pens),-.151,.102,0,a,detail=2)
            inst('te-pencil',.007,-.014,0,.028,detail=3)
        if (r,j) in drinks:
            inst(drinks[r,j],.233,.131,0,dice.uniform(.22,2.92),detail=2)
        if dice.random()<.51:
            inst('te-book-'+str((n+1)%6),.011,-.029,-.161,.013,detail=3)

def _room_furniture(subject,hero):
    # 7 rows of 7 with one additional place in row 2. Two clear aisle routes.
    # Rows share broadphase boxes except in the furnished hero classrooms.
    for r in range(7):
        v=2.380 if r==0 else 2.440-r*.888
        positions=([-3.105,-2.439,-1.002,-.334,.334,1.002,2.439,3.105] if r==1
             else [-2.805,-2.139,-.668,0,.668,2.139,2.805])
        if not hero:
            for group in (positions[:2],positions[2:-2],positions[-2:]):
                box('collision',(group[0]+group[-1])*.5,v-.195,.378,
                    group[-1]-group[0]+.64,.823,.756,solid=True)
        for j,u in enumerate(positions):
            tilt=R.uniform(-.013,.013)
            vv=v+R.uniform(-.008,.008)
            cy=vv-(.365 if r==0 else .406)+R.uniform(-.010,.014)
            cx=u+R.uniform(-.027,.027)
            dynamic=hero and (r,j)==(6,1)
            inst('te-student-desk',u,vv,0,tilt,detail=1)
            if dynamic:
                interact('chair',cx,cy-.077,.464,rz=.193)
            else:
                inst('te-student-chair',cx,cy,0,tilt+R.uniform(-.063,.063),detail=1)
            if hero:
                box('collision',u,vv,.383,.646,.449,.755,rz=tilt,solid=True)
                if not dynamic:
                    box('collision',cx,cy,.220,.361,.35,.441,solid=True)
                    box('collision',cx,cy-.194,.614,.397,.047,.349,solid=True)
                if (j in (1,2,4,5) and r in (0,3,6)) and not dynamic:
                    interact('seat',cx,cy,1.223,yaw=tilt)
                if (j*3+r)%7==3 and not dynamic and r not in (0,3,6):
                    inst('te-bag-'+str((j+r)%3),cx,cy+.012,.456,-.032,detail=2)
            elif r==6 and j==4:
                interact('seat',cx,cy,1.223,yaw=tilt)
            _desk_contents(j,r,u,vv,subject,hero)

def _reading_furniture(subject):
    for row,v in enumerate((-2.61,-.50,1.61)):
        for col,u in enumerate((-1.876,1.876)):
            box('te-oak',u,v,.743,2.277,1.030,.044,bevel=.013,solid=True,detail=1)
            box('te-tube',u,v,.704,2.198,.977,.039,detail=1)
            for s in (-1,1):
                for t in (-1,1):
                    box('te-tube',u+s*1.022,v+t*.419,.343,.056,.056,.685,detail=1)
                for j in (-1,0,1):
                    x=u+j*.743
                    y=v+s*.693
                    inst('te-student-chair',x,y,0,pi if s==1 else 0,detail=1)
                    if row==2 and col==0 and s==-1 and j==1:
                        interact('seat',x,y,1.217)
                    if (subject+row+j)%3==1:
                        inst('te-book-'+str((row+j+subject)%6),x,v+.295*s,.767,.134,detail=2)
                box('collision',u,v+s*.697,.348,1.926,.398,.694,solid=True)
            inst('te-stack-'+str((row+col*2)%6),u+.051,v+.010,.766,.047,detail=2)
            if row==1 and col==0:
                interact('book',u+.827,v,.780,rz=-.081)

def _classroom(row,level,i,first,last,reading=False):
    xc=XC0+BAY*(i+.5)
    hero=(row,level,i)==(0,3,5)
    code='Z-'+str(NUMS[row][i-4]) if reading else f'{row+1}-{level}0{(7 if level==3 else 8)-i}'
    subject=(row*4+level*3+i*2)%6
    if hero:subject=2
    with at(xc,3.25,0,-pi/2):
        opened=1. if hero or (level+i+2*row)%4==1 else .16 if i%2==0 else 0.
        _room_perimeter(code,first,last,hero,opened,level>=3)
        # Locate the wider terminal grille across the small end-wall gap, and
        # keep the exposed third level band within its own return.
        end_grille=last and level>=4
        grille='te-grille-end' if end_grille else 'te-grille-inner'
        shift=4.767 if end_grille else 4.090
        inst(grille,-4.120,shift,0,pi*.5)
        _class_teaching_end(hero,subject,reading,daylit=(row,level,i)==(2,5,4))
        if reading:
            _reading_furniture(subject)
        else:
            _room_furniture(subject,hero)
        if hero:
            view('class_front','求真楼 · 教室后排',(-.226,-4.069,1.62),(-.494,4.428,.891),
                 fov=66.9,area='求真楼',note='讲桌、双侧黑板、中间大屏和吊灯参考开学实拍。课桌摆放与板书为场景设计。')
            view('class_desk','求真楼 · 课桌旁',(1.408,-2.171,1.62),(.487,-.761,.792),
                 fov=65,area='求真楼',note='从过道看书斗、灰色包边、吊杆灯和窗侧采光。')
            view('class_notes','求真楼 · 桌上笔记',(1.402,-1.543,1.62),(.730,-1.155,.744),
                 fov=44.2,area='求真楼',note='纸张和课本封面是原创的课堂示意，笔记内容和这节物理课的板书对应。')
            view('class_teacher','求真楼 · 讲台',(.117,4.083,1.62),(.008,-2.641,.650),
                 fov=83,area='求真楼',note='回望课桌与后墙，班级展示内容参考校方公开的生涯规划主题。')
            view('class_window','求真楼 · 窗边',(3.491,-.917,1.62),(-3.241,1.311,1.505),
                 fov=74,area='求真楼',note='开学照片中的三段滑窗、空调和升降桌椅。')
        elif row==2 and level==5 and i==4:
            view('class_south','臻美楼 · 南窗',(-3.496,.114,1.62),(-16.14,2.860,1.490),
                 fov=69,area='臻美楼',note='从高层教室向南看宿舍组团。')


# Structural grid, double-height pilotis and exterior stairs

def _floor(x0,y0,x1,y1,z=0,m='te-floor',thick=SL,soffit='ceiling'):
    """Deck with an independent surface so the underside reads as a soffit."""
    _span(soffit,x0,y0,z-thick,x1,y1,z-.028,True)
    _span(m,x0,y0,z-.028,x1,y1,z,True)
    # Stair and bridge navigation both use the nominal slab top at z.

def _pier(x,y,h,z=0,round=True,radius=.313):
    if round:
        cyl('concrete',x,y,z+h/2,radius,h,24,solid=True)
        cyl('plinth',x,y,z+.094,radius+.011,.188,24,detail=1)
        cyl('cast',x,y,z+h-.158,radius+.019,.065,24,detail=1)
        for zz in (1.35,2.54,4.66,6.82):
            if zz<h-.23:cyl('cast',x,y,z+zz,radius+.001,.009,24,detail=2)
    else:
        box('concrete',x,y,z+h/2,.504,.506,h,solid=True,bevel=.012)
        box('plinth',x,y,z+.085,.523,.528,.170,detail=1)

def _flight_side(a,b,w=.142,returning=False):
    # Vertical white parapet follows the sloping outer edge of a flight.
    x,y,z=a
    dx,dy,dz=vec(a,b)
    ll=hypot(dx,dy)
    # A vertical cut at both landings keeps the sloped concrete edge flush.
    p,q=sorted((a,b),key=lambda v:v[0])
    v=[(u,t+dy0,f+dz0) for dz0 in (-.398,1.045) for dy0 in (-w/2,w/2)
       for u,t,f in (p,q)]
    mesh('chalk',v,[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),
                    (0,4,6,2),(1,3,7,5)])
    sign=-1 if returning else 1
    if returning:
        beam('collision',add(a,(0,0,.620)),add(b,(0,0,.620)),.068,1.016*ll/dist(a,b),solid=True)
    else:
        beam('collision',add(a,(0,0,.544)),add(b,(0,0,.544)),.105,1.064*ll/dist(a,b),solid=True)
    beam('te-wire' if returning else 'te-sill',add(a,(0,0,1.028)),add(b,(0,0,1.028)),w+.025,.045,detail=1)
    rod('steel',add(a,(0,sign*.095,.922)),add(b,(0,sign*.095,.922)),.026,10,detail=1)
    for t in (.09,.51,.933):
        p=lerp(a,b,t)
        rod('steel',add(p,(0,sign*.013,.903)),add(p,(0,sign*.098,.922)),.012,7,detail=2)

def _end_stair(row,s):
    """Two flights per storey. The stair on the north elevation folds back
    immediately outside the corridor and meets an open landing at both ends."""
    base=-36.40 if s==1 else -92.60
    outer=base+3.935*s
    end=base+6.225*s
    edge=base-2.35*s
    y1=-7.3575; y2=-5.3225
    low,high=sorted((base,edge))
    a,b=sorted((outer,end))
    u,v=sorted((base,end))
    # Mid-landing columns, running on the outside of the clear stair.
    _pier(end-s*.283,-4.646,3*H+H*.5-SL,round=True)
    _pier(end-s*.283,-8.028,3*H+H*.5-SL,round=True)
    # The north-gate photograph shows a square pier, open crossbeams
    # and short vertical guards under the two windows beside the blue 1.
    if row==0 and s==1:
        soffit=H*5-SL
        z0=H*3.5
        box('concrete',end-.218,-8.180,(z0+soffit-.320)/2,
            .348,.350,soffit-.320-z0,bevel=.007,solid=True)
        for y in (-8.180,-6.334):
            box('concrete',(end+edge)*.5,y,soffit-.160,end-edge+.018,.321,.320)
        for x in (end-.218,-33.397,-36.405,-38.572):
            box('concrete',x,-6.329,soffit-.137,.277,4.201,.274)
        for y in (-8.229,-6.228):
            box('cast',(end+edge)*.5,y,soffit-.321,end-edge,.014,.002,detail=2)
    if s==1:
        for z in (3*H,4*H):
            box('te-sill',-30.105,-2.556,z+.462,.021,2.646,.768)
            for y in lin(-3.841,-1.271,25):
                box('te-frame',-30.028,y,z+.631,.016,.015,1.008,detail=1)
            for h in (.128,1.136):
                rod('te-frame',(-30.028,-3.854,z+h),(-30.028,-1.258,z+h),.018,9,detail=1)
                for y in (-3.849,-1.264):
                    rod('te-frame',(-30.120,y,z+h),(-30.029,y,z+h),.014,8,detail=1)
    for level in range(5):
        z=H*level
        if level>0:
            _floor(low,-8.416,high,-4.250,z,'terrazzo')
            _span('chalk',low,-8.50,z-.426,high,-8.411,z+1.033,True)
            _span('te-sill',low,-8.523,z+1.033,high,-8.390,z+1.068,d=1)
            # The transition from a north-facing bay to a projecting stair.
            rail((edge,-8.36,z),(edge,-7.197,z),1.125)
        if level==4:
            # Upper floor landing is open to the corridor, with the flight down.
            rail((base,-8.368,z),(base,-6.346,z),1.095)
            rail((base,-4.29,z),(end,-4.29,z),1.093)
            continue
        _floor(a,-8.420,b,-4.256,z+H*.5,'terrazzo')
        lo,hi=sorted((end,end+s*.145))
        _span('chalk',lo,-8.499,z+H*.5-.514,hi,-4.214,z+H*.5+1.057,True)
        _span('chalk',a,-8.499,z+H*.5-.467,b,-8.367,z+H*.5+1.045,True)
        _span('chalk',a,-4.329,z+H*.5-.463,b,-4.204,z+H*.5+1.045,True)
        _span('te-sill',a,-8.516,z+H*.5+1.045,b,-8.348,z+H*.5+1.082,d=1)
        _span('te-sill',a,-4.356,z+H*.5+1.045,b,-4.182,z+H*.5+1.082,d=1)
        box('te-sill',end+s*.079,-6.351,z+H*.5+1.074,.180,4.333,.041,detail=1)
        # 13 risers per run, with a folded metal balustrade on the inner edge.
        stairs((base,y1,z),(outer,y1,z+H*.5),1.94,13,rails='none')
        stairs((outer,y2,z+H*.5),(base,y2,z+H),1.94,13,rails='none')
        rail((base,-6.434,z+.104),(outer,-6.434,z+H*.5+.104),1.025)
        rail((outer,-6.247,z+H*.5+.111),(base,-6.247,z+H+.111),1.025)
        _flight_side((base,-8.425,z),(outer,-8.425,z+H*.5))
        # Each north corridor opens onto the *landing*, never onto the empty
        # space under a flight. The ground-level arcade stays open to the side.
        if level>0:rail((base,-4.266,z),(end,-4.266,z),1.107)
        if (row,s,level)==(2,1,1):
            # Opaque diagonal and dark coping visible beneath the third block.
            _flight_side((outer,-4.388,z+H*.5),(base,-4.388,z+H),.118,returning=True)
        else:
            rail((outer,-4.388,z+H*.5+.107),(base,-4.388,z+H+.107),1.026)
        if level==3 and s==1:
            # Blue disc and white '1' are visible in the north gate reference.
            cyl('te-id',end+.169,-6.347,z+H*.5+.303,.581,.046,36,ry=pi*.5)
            text3d(str(row+1),end+.197,-6.347,z+H*.5+.303,.429,.812,
                   'white',pi/2,font='serif',detail=0,depth=.011)
        if level in (1,2,3):
            for pos in (base-s*1.183,):
                box('light',pos,-6.12,z-.334,.18,.987,.050,detail=1)
    if s==1 and row==0:
        view('teach_steps','求真楼 · 折返楼梯',(base-1.145,-7.111,H*2+1.62),
             (outer+.643,-7.185,H*2+3.192),fov=78,area='求真楼',
             note='每层在室外平台折返，白色外挡板顺着台阶起伏。')

def _wing_envelope(level):
    # Short sides of the upper blocks. Deep slit windows flank blank white walls.
    for side,x in ((-1,-98.774),(1,-30.226)):
        if level==3 and side==1:
            # The official floor diagram labels this western bay 连廊. The
            # south photograph shows the upper two floors standing on pillars.
            _span('te-endcoat',x-.126,-4.246,3.438,x+.126,-.565,CLEAR)
            _span('te-endcoat',-30.180,-4.248,-.474,-30.010,-.574,.024)
            _span('te-endcoat',-41.424,-.686,0,-41.314,7.332,CLEAR,True)
            continue
        lo,hi=sorted((x,XC0 if side<0 else XC0+BAY*7))
        _span('te-endcoat',x-.113,-.865,0,x+.113,7.346,CLEAR,True)
        _span('te-suncoat',lo,7.093,0,hi,7.346,CLEAR,True)
        box('te-sill',x+side*.119,-.820,1.99,.026,.067,3.748,detail=2)
        # Solid end with a slit window above the shared third-floor deck.
        if level>=4:
            _span('te-endcoat',x-.113,-4.248,0,x+.113,-.865,.847)
            _span('te-endcoat',x-.113,-4.248,3.255,x+.113,-.865,CLEAR)
            _span('te-endcoat',x-.113,-4.248,.847,x+.113,-3.864,3.255)
            _span('te-endcoat',x-.113,-1.247,.847,x+.113,-.865,3.255)
            _span('collision',x-.103,-4.248,0,x+.103,-.865,CLEAR,True)
            # The narrow, stair-facing windows catch dark blue reflections in
            # both the south elevation and the later motto photograph.
            box('blueglass' if side==1 else 'tint',x,-2.562,2.057,.018,2.655,2.430)
            for y in lin(-3.873,-1.242,4):
                box('te-frame',x,y,2.05,.081,.057,2.422,detail=1)
            for z in ((.871,3.238) if side==1 else (.871,2.591,3.238)):
                box('te-frame',x,-2.562,z,.086,2.677,.068,detail=1)
            if side==1:
                for y in (-3.858,-1.255):
                    box('te-gasket',x+.052,y,2.053,.022,.019,2.364,detail=2)
                box('te-sill',x+.061,-2.556,.841,.142,2.678,.039,detail=1)
        else:
            _span('te-endcoat',x-.113,-4.246,3.438,x+.113,-.865,CLEAR)
        box('plinth',x-side*.12,3.063,.062,.021,7.774,.124,detail=2)
        # A recessed end alcove holds a water dispenser and cubby.
        with at(x-side*1.029,6.379,0):
            _dispenser()
        for y in (1.236,4.62):
            box('light',x-side*.921,y,CLEAR-.030,.281,.845,.057,detail=1)
    # Closed, continuous return around the corner, with a fine drip underneath.
    # The visible face is a little under one sixth of a storey in the photographs.
    west=-41.32 if level==3 else XW+.022
    _span('te-band',XE-.022,7.586,-.536,west,7.867,.074)
    _span('plinth',XE+.107,7.796,-.555,west-.107,7.841,-.536,d=1)
    _span('te-sill',XE-.025,7.584,.074,west+.003,7.886,.094,d=1)
    for sign in ((-1,) if level==3 else (-1,1)):
        x=XE if sign==-1 else XW
        lo,hi=sorted((x-.173*sign,x+.022*sign))
        _span('te-band',lo,-4.292,-.536,hi,7.586,.074)
        _span('te-sill',lo-.003,-4.296,.074,hi+.003,7.584,.094,d=1)
        _span('plinth',x-.014,-4.273,-.555,x+.014,7.578,-.536,d=1)
    # North-facing strip window along the main corridor.
    x0=-90.25; x1=-38.75; y=-7.225
    _span('collision',x0,y-.091,0,x1,y+.091,CLEAR,True)
    _span('chalk',x0,y-.101,0,x1,y+.101,.898)
    _span('chalk',x0,y-.101,3.195,x1,y+.101,CLEAR)
    _span('chalk',x0,y-.204,-.541,x1,y-.109,.039)
    _span('te-sill',x0,y-.192,-.561,x1,y-.137,-.541,d=1)
    span=(x1-x0)/6
    for i in range(6):
        xc=x0+span*(i+.5)
        for xb in (xc-span*.5,xc+span*.5):
            t0=xb-span*.5+3.883 if xb>xc else xb
            t1=xb if xb>xc else xb+span*.5-3.883
            _span('chalk',t0,y-.102,.898,t1,y+.102,3.196)
        inst('te-corr-glazing',xc,y,0)
        # Segmented lockers leave the window's upper panes exposed.
        if i%2==0:
            for off in (-2.450,-1.225,0,1.225,2.450):
                inst('te-locker',xc+off,y+.319,0,pi,detail=1)
            box('collision',xc,y+.316,.638,6.131,.392,1.276,solid=True)
        else:
            for off in (-1.789,1.789):
                inst('te-seatwall',xc+off,y+.462,0,pi,detail=1)
                box('collision',xc+off,y+.462,.226,2.591,.508,.452,solid=True)
    for x in lin(-95.06,-33.94,19):
        box('light',x,-2.620,CLEAR-.045,.252,1.062,.066,detail=1)
        box('te-frame',x,-2.620,CLEAR-.009,.290,1.114,.017,detail=1)
    for x in (-86.,-64.5,-43.):
        light(x,-3.232,CLEAR-.12,51,'#f9f5e8',2.918,sy=1.3)

def _dispenser():
    box('te-frame',0,0,.559,1.041,.535,1.119,solid=True,bevel=.014,detail=1)
    box('te-bladewhite',0,-.257,.453,.989,.046,.844,detail=1)
    box('steel',0,-.135,.911,1.055,.344,.042,detail=1)
    box('te-wire',0,-.190,.933,.871,.176,.007,detail=2)
    box('te-bladewhite',0,.123,1.159,1.044,.225,.583,detail=1)
    box('te-frame',0,-.055,1.365,1.067,.193,.172,bevel=.014,detail=1)
    for y in (-.228,-.181,-.139):
        box('te-gasket',0,y,.939,.801,.009,.005,detail=2)
    for i,m in enumerate(('red','blue','blue')):
        x=-.309+i*.309
        box('dark',x,-.157,1.364,.162,.017,.078,detail=2)
        box(m,x,-.167,1.358,.112,.005,.044,detail=2)
        cyl('steel',x,-.113,1.247,.017,.077,10,detail=2)

def _vinyl_deck(west):
    # CF2024-035 covers teaching blocks 1–3. CF2025-15 names upper-level
    # repairs in 2 and 3. Follow the indoor corridor only; the west gallery
    # on level 3 and the open-air grade and mezzanine keep their stone.
    edge=-.730
    short=min(west,-38.75)
    _span('ceiling',XE,-4.250,-SL,west,7.661,-.028,True)
    _span('ceiling',-90.25,-7.398,-SL,short,-4.250,-.028,True)
    _span('te-floor',XE,edge,-.028,west,7.661,0,True)
    for a,b,u,v in [(XE,-4.250,west,edge),(-90.25,-7.398,short,-4.250)]:
        _span('collision',a,b,-.028,u,v,-.002,True)
        _span('te-pvc-rubber',a,b,-.002,u,v,0,True)
        for x in (a,u-.008):
            _span('terrazzo',x,b,-.028,x+.008,v,-.002)
        # Welds every 2 m, cut to the indoor span. Continuous colliders.
        for offset in (2,4,6):
            if not b<edge-offset<v:continue
            for i in range(6):
                x=a+(i+.5)*(u-a)/6
                box('te-weld',x,edge-offset,.00024,(u-a)/6,.004,.00048,detail=2)

def add_vinyl_view():
    view('vinyl','向善楼 · 四层走廊',(-63.81,77.91,14.40),(-57.54,80.21,13.12),
         fov=79,area='向善楼 · 四层',
         note='两份成交公告提到教学楼走廊铺设 2 米宽卷材，门口用 4 厘米宽压条。向善楼、臻美楼四五层另有维修项目，颜色和铺设方向按现场空间推测。')

def _upper_level(row,level):
    n=6 if level==3 else 7
    _vinyl_deck(-41.32 if level==3 else XW)
    if level==3:
        _floor(-41.32,-4.250,XW,-.574,0,'terrazzo')
        _floor(-41.32,-7.398,-38.75,-4.250,0,'terrazzo')
        rail((-41.326,-.621,.063),(XW,-.621,.063),1.120)
        _span('chalk',-41.322,-.573,-.495,XW,-.478,.092)
    _wing_envelope(level)
    for i in range(n):
        _classroom(row,level,i,i==0,i==n-1)
    for x in ((XE+.88,) if level==3 else (XE+.88,XW-.88)):
        for z in (.70,1.11):
            box('te-sill',x,-4.146,z,1.135,.048,.042,detail=2)
    if level==3 and row==0:
        view('teach_corridor','求真楼 · 三层内廊',(-32.14,-2.415,1.62),
             (-58.613,-1.691,1.564),fov=78,area='求真楼',
             note='从露天连廊走进三层内廊，沿途有电子班牌和教室前后门。三栋教学楼铺设卷材见 2024 年成交公示。三层的铺设范围和颜色为推测。')


def _outdoor_components():
    with proto('te-seatwall'):
        for s in (-1,1):
            box('concrete',.972*s,0,.192,.214,.463,.384,bevel=.014,detail=1)
            box('plinth',.972*s,0,.023,.227,.471,.046,detail=2)
            box('frame',.972*s,0,.388,.108,.51,.036,detail=2)
        for y in lin(-.2,.2,5):
            box('wood',0,y,.426,2.606,.086,.045,bevel=.008,detail=1)
            for s in (-1,1):
                cyl('steel',s*.970,y,.449,.005,.001,7,detail=3)
    with proto('te-binpair'):
        box('te-gasket',0,0,.049,.776,.378,.098,bevel=.019,detail=1)
        box('te-grille',0,0,.401,.758,.371,.681,bevel=.019,detail=1)
        box('te-frame',0,0,.746,.774,.380,.043,detail=1)
        for x in (-.181,.181):
            box('dark',x,-.100,.642,.285,.177,.129,detail=1)
            box('te-navy' if x<0 else 'te-jade',x,-.187,.445,.141,.006,.14,detail=2)
        box('steel',0,-.187,.401,.015,.009,.578,detail=2)
    with proto('te-postcase'):
        box('te-frame',0,0,1.516,3.15,.186,1.701,bevel=.012,detail=1)
        box('te-cork',0,-.101,1.483,3.066,.021,1.534,detail=1)
        for x in (-1.27,1.27):
            box('te-frame',x,0,.333,.080,.11,.666,detail=1)
            box('plinth',x,0,.034,.181,.184,.068,detail=2)
        box('te-jade',0,-.116,2.139,2.957,.008,.208,detail=1)
        for i in range(4):
            x=(i-1.5)*.716
            hue=_palette_pencils()[i if i<3 else 4]
            box('te-paper',x,-.117,1.425,.648,.010,1.12,detail=1)
            box(hue,x,-.126,1.835,.566,.005,.132,detail=2)
            box(hue,x,-.126,1.132,.557,.005,.381,detail=2)
            box(hue,x,-.126,1.390,.433,.005,.006,detail=2)
            for side in (-1,1):
                cyl('te-yellow',x+.279*side,-.127,1.946,.011,.008,8,rx=pi*.5,detail=3)
            with at(x,-.131,1.133):
                # Original printed illustrations — book, orbit, mountain, sine wave.
                def shape(points,z=0,c='te-paper'):
                    mesh(c,[(u,-z,v) for u,v in points],[tuple(range(len(points)))],detail=2)
                if i==0:
                    for d in (-1,1):
                        a,b=sorted((d*.009,d*.190))
                        shape([(a,-.110+.17*abs(a)),(b,-.110+.17*abs(b)),
                               (b,.079+.17*abs(b)),(a,.079+.17*abs(a))])
                        for yy in (-.025,.010,.045,.080):
                            box(hue,d*.096,-.001,yy,.114,.001,.007,ry=-d*.165,detail=3)
                elif i==1:
                    _ring('te-paper',0,0,0,.186,.085,.0026,d=2,n=28)
                    for xx,zz,r in ((-.041,0,.048),(.142,.055,.019)):
                        cyl('te-paper',xx,-.001,zz,r,.002,20,rx=pi*.5,detail=2)
                elif i==2:
                    cyl('te-spine',.105,0,.068,.052,.002,20,rx=pi*.5,detail=2)
                    shape([(-.228,-.108),(.102,-.108),(-.074,.122)],.0014)
                    shape([(-.074,-.108),(.224,-.108),(.066,.051)],.003,'te-paper2')
                else:
                    p=[(u,.096*sin(u*6.92*pi)) for u in lin(-.216,.216,35)]
                    for (u,v),(a,b) in zip(p,p[1:]):
                        shape([(u,v-.006),(a,b-.006),(a,b+.006),(u,v+.006)])
        box('te-lightglass',0,-.141,1.517,3.028,.005,1.521,detail=2)
        box('te-frame',0,-.152,1.381,.049,.036,1.249,detail=2)
        box('te-frame',0,-.025,2.395,3.214,.296,.061,detail=1)
    # The topics and illustrations are designed for this reconstruction.
    notices=(
        (('读书笔记','找出文章的中心句','试着用自己的话概括','把问题写在书页旁'),
         ('圆周运动','在转盘上标出两点','观察各点转过的角度','比较两点的线速度'),
         ('校园写生','站在教学楼连廊上','把庭院分成远中近三层','画出楼边落下的影子'),
         ('声音与波','拨动一根绷紧的弦','改变弦的松紧程度','比较声音的高低')),
        (('阅读随笔','找出最打动你的段落','记下当时的感受','和同桌交换阅读心得'),
         ('仰望星空','月亮为什么有圆缺','从书中寻找答案','把一个月的月相画下来'),
         ('山水游记','沿作者的脚步读下去','找出描写远山的句子','画一张简明的路线图'),
         ('朗读诗歌','先轻声读一遍','在停顿处做上标记','再听一听诗句的节奏')),
        (('校园文学','写一段课间见闻','从走廊上的脚步声写起','留意远处传来的笑声'),
         ('天文观测','认一认北斗七星','用星图找到北极星','记下观测的时间和方位'),
         ('自然写生','选择一棵校园里的树','记录树叶颜色的变化','画下枝叶伸展的方向'),
         ('合唱练习','先听清起音','随着指挥放慢呼吸','让各个声部一起收尾')))
    for index,group in enumerate(notices):
        with proto('te-articles-'+str(index)):
            for i,(title,*lines) in enumerate(group):
                x=(i-1.5)*.716
                text3d(title,x,-.132,1.835,.303,.062,'white',font='bold',detail=2,depth=.001)
                for j,t in enumerate(lines):
                    text3d(t,x,-.124,1.683-.103*j,len(t)*.046,.037,'te-mark',font='sans',detail=3,depth=.001)
    with proto('te-roundtable'):
        cyl('plinth',0,0,.034,.291,.067,16,detail=1)
        cyl('te-frame',0,0,.369,.084,.658,12,detail=1)
        cyl('te-sill',0,0,.733,.565,.078,24,detail=1)
        cyl('te-oak',0,0,.773,.517,.007,24,detail=1)
    with proto('te-hall-light'):
        box('te-frame',0,0,-.026,1.221,.175,.052,detail=1)
        box('light',0,0,-.054,1.186,.133,.022,detail=1)
    with proto('te-vault'):
        for j in (-1,1):
            box('te-grille',j*.057,0,0,.016,.906,.066,detail=2)
        for y in lin(-.439,.439,15):
            box('te-gasket',0,y,-.012,.100,.037,.025,detail=2)
            box('te-sill',0,y+.021,.005,.101,.009,.033,detail=2)

def _lower_level(row):
    # Open first floor, seating and shared learning beneath the pilotis.
    for i in range(7):
        x=XC0+BAY*i
        _pier(x,6.224,2*H-SL if i<4 else H-SL)
        _pier(x,-.285,2*H-SL if i<4 else H-SL)
        if 1<=i<=6:_pier(x,-3.861,H-SL)
        if i<4:
            box('concrete',x,2.961,2*H-SL-.239,.401,9.605,.478,bevel=.007)
        box('concrete',x,-2.369,H-SL-.193,.374,3.688,.386,bevel=.007)
    # Repeated pair below the fourth floor. The outer centres and
    # diameters were fitted jointly in the oblique view from the south.
    outer_x=-30.513
    for y in (-1.288,7.003):
        _pier(outer_x,y,3*H-SL,radius=.441)
    for y in (.126,6.258):
        _pier(-40.907,y,3*H-SL)
    for y in (-.269,-3.814):
        box('concrete',-64.50,y,H-SL-.219,68.962,.420,.438,bevel=.006)
    for y in (6.237,-.252):
        box('concrete',-79.390,y,2*H-SL-.279,39.020,.415,.558,bevel=.004)
        _span('concrete',-41.366,y-.208,3*H-SL-.494,-30.006,y+.208,3*H-SL)
    for x,y in ((-40.907,-.632),(outer_x,-1.717)):
        _span('concrete',x-.208,y,3*H-SL-.496,x+.208,7.652,3*H-SL)
    box('concrete',-50.703,6.21,H-SL-.248,19.094,.432,.496,bevel=.006)
    for i,x in enumerate(lin(-92.10,-36.90,7)):
        inst('te-hall-light',x,-2.176,H-SL,detail=1)
        inst('te-hall-light',x,3.521,(2*H if i<4 else 3*H if i==6 else H)-SL,detail=1)
    for i in (0,2,4):
        x=XC0+BAY*i
        for y in (1.325,4.461):
            inst('te-seatwall',x+.147,y,0,pi*.5,detail=1)
            box('collision',x+.147,y,.226,.50,2.615,.452,solid=True)
            interact('seat',x+.148,y+.21,1.195,yaw=-pi*.5)
    # Casual study tables on the edge of the open shade.
    for i in (1,3,5):
        x=XC0+BAY*i+.628
        y=3.12
        inst('te-roundtable',x,y,0,detail=1)
        cyl('collision',x,y,.383,.562,.766,12,solid=True)
        for j in range(3):
            a=j*pi*2/3+.173*row
            xx=x+.786*sin(a); yy=y-.786*cos(a)
            if row==0 and i==3 and j==2:
                interact('chair',xx,yy,.463,rz=a)
            else:
                inst('te-student-chair',xx,yy,0,a,detail=1)
                box('collision',xx,yy,.389,.354,.405,.778,a,solid=True)
                if j==0:interact('seat',xx,yy,1.190,yaw=a)
        if i!=1:
            inst('te-notebook',x+.172,y-.156,.778,-.184,detail=2)
            inst('te-tumbler',x+.354,y+.103,.778,.135,detail=2)
        if row==0 and i==3:interact('book',x-.103,y+.092,.793,rz=.18)
    for x in (-78.693,-55.307,-42.412):
        inst('te-postcase',x,-3.566,0,pi,detail=1)
        inst('te-articles-'+str(row),x,-3.566,0,pi,detail=2)
        box('collision',x,-3.566,1.19,3.141,.244,2.38,solid=True)
        text3d(('学习园地','读书分享','社团活动')[row],x,-3.408,2.142,.946,.115,
               'te-paper',pi,font='bold',detail=2)
    for x in (-96.021,-32.975):
        inst('te-binpair',x,-.255,0,detail=1)
        box('collision',x,-.255,.370,.762,.369,.730,solid=True)
    for x in (-83.25,-62.32,-40.138):
        light(x,-2.148,3.697,72,'#fff3df',2.406,sy=2.855)
    if row==0:
        for x in (-50.13,-68.48,-86.85):
            light(x,3.177,3.522,81,'#f8f9ff',3.084,sy=2.173,when='always')
        view('teach_open','求真楼 · 架空层',(-45.224,4.059,1.62),(-71.063,2.838,2.268),
             fov=74,area='求真楼',note='底层架空和圆柱见开学航拍。座凳、自习桌和展板按交流用途布置。')

def _mezzanine(row):
    _floor(XE,-4.250,XW,-.574,0,'terrazzo')
    _floor(-59.974,-.574,-41.426,7.66)
    _span('chalk',-59.974,7.602,-.502,-41.426,7.823,.069)
    _span('chalk',XE,-.573,-.495,-59.974,-.478,.092)
    _span('chalk',-41.426,-.573,-.495,XW,-.478,.092)
    _span('chalk',-59.998,-.643,0,-59.982,7.320,CLEAR)
    _span('chalk',-41.418,-.643,0,-41.392,7.320,CLEAR)
    rail((XE,-.621,.063),(-59.968,-.621,.063),1.120)
    rail((-41.428,-.621,.063),(XW,-.621,.063),1.120)
    rail((-90.206,-4.250,0),(-38.794,-4.250,0),1.144)
    for x in (-92.10,-73.70,-55.30,-36.90):
        inst('te-hall-light',x,-2.176,CLEAR,detail=1)
    for i in (4,5):_classroom(row,2,i,i==4,i==5,reading=True)
    for x in (-83.25,-62.32,-40.138):
        light(x,-2.148,3.612,62,'#fdf5ee',2.834,sy=1.328)
    if row==1:
        view('teach_loggia','向善楼 · 二层连廊',(-61.09,-1.94,1.62),
             (-75.14,4.122,1.712),fov=78,area='向善楼',
             note='架空层上留出贯通的步行通道，朝南可见庭院。')

def _roof(row):
    _floor(-99.526,-8.951,-29.474,8.512,0,'roof',SL,'ceiling')
    for x in (-99.526,-29.474):
        box('te-endcoat',x,-.220,.086,.252,17.718,.935)
        box('te-sill',x,-.220,.576,.271,17.76,.057,detail=1)
        box('cast',x,-.220,-.412,.223,17.513,.028,detail=1)
    for y in (-8.951,8.512):
        box('te-endcoat',-64.5,y,.084,70.054,.248,.935)
        box('te-sill',-64.5,y,.575,70.065,.273,.057,detail=1)
        box('cast',-64.5,y,-.412,69.968,.224,.028,detail=1)
    # Short roof vents, bead flashes and slender lightning conductor.
    for i,x in enumerate(lin(-96.022,-32.973,9)):
        y=-4.931 if i%3==0 else 4.481
        cyl('te-frame',x,y,.071,.153,.142,10,detail=1)
        cyl('te-wire',x,y,.359,.047,.638,10,detail=1)
        cyl('plinth',x,y,.684,.078,.055,10,detail=1)
        cyl('steel',x,y,.734,.096,.044,10,r2=.050,detail=2)
    for y in (8.427,-8.869):
        rod('te-wire',(-99.449,y,.76),(-29.539,y,.76),.008,6,detail=1)
        for x in lin(-99.449,-29.539,25):
            cyl('te-wire',x,y,.682,.007,.155,6,detail=2)
    for x in (-97.566,-30.743):
        for y in (-6.880,6.641):
            box('concrete',x,y,.061,.253,.243,.122,detail=1)
            cyl('frame',x,y,.797,.014,1.431,8,r2=.006,detail=1)
    for i in range(7):
        x=XC0+BAY*(i+.5)
        for y in (-8.476,8.085):
            box('te-gasket',x,y,.006,.282,.181,.011,detail=2)
            for u in lin(-.118,.118,6):
                box('te-tube',x+u,y,.015,.012,.162,.017,detail=2)

def _building(row):
    for level in range(1,6):
        part(NAMES[row]+'楼 · '+str(level)+'层')
        with at(0,ROW_Y[row],FLOOR+H*(level-1)):
            if level==1:_lower_level(row)
            elif level==2:_mezzanine(row)
            else:_upper_level(row,level)
    part(NAMES[row]+'楼 · 楼梯与屋顶')
    with at(0,ROW_Y[row],FLOOR):
        for s in (-1,1):_end_stair(row,s)
        with at(0,0,H*5):_roof(row)


def _wing_components():
    with proto('te-shelf'):
        box('oak',0,.139,1.006,1.146,.021,2.012,detail=1)
        for s in (-1,1):
            box('te-oak',s*.562,0,1.006,.028,.312,2.012,detail=1)
        for j in range(6):
            box('te-oak',0,0,.135+j*.366,1.105,.315,.026,detail=1)
        box('oak',0,.007,.064,1.105,.273,.128,detail=1)
        # Short runs separated by leaning bookends, in muted spine colours.
        rr=random.Random(714)
        for j in range(5):
            z=.148+j*.366
            x=-.531
            for i in range(24):
                w=rr.uniform(.023,.063)
                h=rr.uniform(.188,.289)
                if x+w>.526:break
                c=rr.choice(('te-canvas','te-spine','te-olive','te-brush','te-paper2',
                             'te-jade','te-navy','te-sky','te-clay'))
                box(c,x+w*.5,.007,z+h*.5,w-.002,.245,h,detail=2)
                if (j+i)%3==0:
                    box('te-paper',x+w*.5,-.117,z+.053,.7*w,.004,.020,detail=3)
                    box('te-wire',x+w*.5,-.117,z+h-.029,.7*w,.004,.009,detail=3)
                x+=w
    with proto('te-officedesk'):
        box('te-oak',0,0,.745,1.490,.705,.045,bevel=.014,detail=1)
        box('te-bladewhite',0,-.251,.451,1.339,.027,.517,detail=1)
        for x in (-.674,.674):
            box('te-tube',x,0,.369,.054,.603,.724,detail=1)
        box('te-tube',.445,0,.342,.375,.566,.631,detail=1)
        for i in range(3):
            box('te-bladewhite',.445,.290,.135+.202*i,.361,.019,.194,detail=2)
            box('te-grille',.445,.307,.176+.202*i,.139,.022,.024,detail=2)
        box('te-gasket',-.16,-.121,.788,.254,.148,.035,bevel=.004,detail=2)
        box('te-frame',-.16,-.119,.906,.085,.043,.236,detail=2)
        box('ink',-.16,-.126,1.109,.527,.061,.331,bevel=.007,detail=1)
        box('te-slate',-.16,-.093,1.107,.500,.008,.297,detail=2)
        box('te-gasket',-.16,.151,.778,.430,.144,.018,detail=2)
        for i in range(4):
            box('te-frame',-.186,.114+.026*i,.789,.321,.019,.006,detail=3)
        ball('dark',.174,.162,.779,.029,sy=.055,sz=.025,n=8,detail=2)
        path('te-gasket',[(-.373,-.116,1.013),(-.425,-.114,.858),
                         (-.458,-.18,.779),(-.447,-.275,.773)],.005,6,detail=3)
    with proto('te-sofa'):
        box('te-canvas',0,0,.204,1.926,.754,.269,bevel=.062,detail=1)
        for side in (-1,1):
            box('te-olive',.435*side,-.033,.387,.858,.628,.147,bevel=.048,detail=1)
            box('te-olive',.435*side,.265,.635,.851,.194,.546,
                rx=-.098,bevel=.061,detail=1)
            box('te-canvas',.911*side,-.016,.455,.106,.688,.414,
                bevel=.032,detail=1)
            for y in (-.26,.26):
                cyl('steel',side*.839,y,.050,.027,.100,10,detail=2)
    with proto('te-planter'):
        cyl('te-sill',0,0,.168,.145,.331,14,r2=.203,detail=1)
        cyl('te-paper',0,0,.329,.213,.037,15,detail=1)
        cyl('dirt',0,0,.351,.195,.011,14,detail=1)
        for j in range(9):
            a=2.401*j
            z=.731+.104*sin(a*3)
            stem=(.161*cos(a),.161*sin(a),z)
            rod('te-jade',(.037*cos(a),.037*sin(a),.352),stem,.006,n=5,detail=2)
            leaf=[]
            for i in range(6):
                zz=z+.078*i-.015*i*i
                r=.16+.057*i
                w=.084*sin(pi*i/5)+.001
                leaf.extend([(r*cos(a)-s*w*sin(a),r*sin(a)+s*w*cos(a),zz) for s in (-1,1)])
            mesh('te-leaf',leaf,[(k*2,k*2+2,k*2+3,k*2+1) for k in range(5)],
                 smooth=True,detail=1)
    with proto('te-railing-section'):
        # 1.2 m prefabricated panel, endpoints shared with the adjacent panel.
        for z,h in ((.098,.032),(1.124,.046)):
            box('rail',0,0,z,1.200,.042,h)
        box('te-grille',-.585,0,.592,.039,.039,1.123)
        box('te-frame',-.585,0,.024,.096,.096,.048,detail=2)
        for i in range(1,10):
            box('rail',-.585+i*.12,0,.604,.018,.018,1.018,detail=1)

def _guard(x0,y0,x1,y1,z,rail_h=1.148):
    """Repeated straight guard. Last short infill is built from the same steel."""
    dx=x1-x0; dy=y1-y0; d=hypot(dx,dy)
    if d<.04:return
    with at(x0,y0,z,atan2(dy,dx)):
        n=int(d/1.2)
        rest=d-1.2*n
        box('collision',.5*d,0,rail_h*.5,d,.071,rail_h,solid=True)
        for i in range(n):
            inst('te-railing-section',1.2*i+.6,0,0)
        if rest>.015:
            for zz,h in ((.098,.032),(1.124,.046)):
                box('rail',d-rest*.5,0,zz,rest,.042,h)
            for i,x in enumerate(lin(d-rest+.012,d-.012,max(2,round(rest/.12)+1))):
                if i>0 and x>d-.024:continue
                box('rail',x,0,.584,.027,.027,1.078,detail=1)
        box('te-grille',d-.009,0,.56,.038,.038,1.120)
        box('te-frame',d-.011,0,.024,.096,.096,.048,detail=2)

def _long_strip(p0,p1,holes):
    cursor=p0
    for a,b in sorted(holes):
        if cursor<a:yield cursor,min(a,p1)
        cursor=max(cursor,b)
    if cursor<p1:yield cursor,p1

def _gallery_wall(w,h=3.9,entrance=True,blank=False):
    """Window ribbon or central openable doorway in a local -Y facing wall."""
    if blank:
        box('chalk',0,0,h/2,w,.190,h,solid=True)
        box('plinth',0,-.101,.073,w,.019,.146,detail=1)
        return
    if entrance:
        intervals=((-w/2,-1.06),(1.06,w/2))
        _span('chalk',-1.06,-.096,2.866,1.06,.096,h,True)
        box('te-lightglass',0,0,2.650,2.095,.020,.408,solid=True)
        for s in (-1,1):
            # Rebated jamb clears the 54 mm leaf on the way into the room.
            box('te-frame',s*1.013,-.07525,1.432,.089,.0705,2.865,solid=True)
            box('te-frame',s*1.02775,.03525,1.432,.0595,.1505,2.865,solid=True)
            box('te-gasket',s*.974,-.0355,1.197,.048,.009,2.394,detail=1)
        box('te-frame',0,0,2.425,2.105,.221,.060)
        for s in (-1,1):
            door(s*.483,0,0,.966,2.39,style='glass',hinge='left' if s<0 else 'right',
                 swing=1,opened=.96 if s<0 else 0,label='推开玻璃门')
    else:
        intervals=((-w/2,w/2),)
    for a,b in intervals:
        if b-a<.5:continue
        n=max(1,round((b-a)/5.1))
        step=(b-a)/n
        _span('chalk',a,-.096,0,b,.096,1.013)
        _span('chalk',a,-.096,2.867,b,.096,h)
        _span('collision',a,-.095,0,b,.095,h,True)
        _span('plinth',a,-.109,0,b,-.096,.10,d=1)
        for i in range(n):
            x=a+step*(i+.5)
            wd=step-.336
            for s in (-1,1):
                col=x+(step*.5-.084)*s
                box('chalk',col,0,1.94,.168,.192,1.854)
            box('tint',x,0,1.954,wd,.017,1.858)
            for zz in (1.031,2.403,2.853):
                box('te-frame',x,0,zz,wd,.087,.046,detail=1)
            for u in lin(-wd*.5,wd*.5,max(3,round(wd/.971)+1)):
                box('te-frame',x+u,0,1.946,.049,.085,1.808,detail=1)
            box('te-sill',x,-.035,1.005,wd+.049,.284,.035,detail=1)

def _motto_windows(w):
    # Two unequal openings on the second floor of the first block.
    _span('collision',-w/2,-.095,0,w/2,.095,3.9,True)
    _span('chalk',-w/2,-.096,0,w/2,.096,1.013)
    _span('chalk',-w/2,-.096,2.867,w/2,.096,3.9)
    _span('plinth',-w/2,-.109,0,w/2,-.096,.10,d=1)
    for a,b in ((-w/2,-2.089),(.399,.972),(2.871,w/2)):
        _span('chalk',a,-.096,1.013,b,.096,2.867)
    for a,b,n in ((-2.089,.399,4),(.972,2.871,3)):
        x=(a+b)/2
        _span('tint',a,-.007,1.022,b,.009,2.855)
        for z in (1.039,2.841):
            box('te-frame',x,0,z,b-a,.083,.052)
        for u in lin(a+.032,b-.032,n+1):
            box('te-frame',u,0,1.941,.062,.086,1.799)
            for sign in (-1,1):
                box('te-gasket',u+.033*sign,-.017,1.941,.009,.019,1.787,detail=2)
        box('te-sill',x,-.038,1.010,b-a+.061,.275,.034,detail=1)

def _north_pod_wall(w):
    # The north-east construction oblique shows a short ribbon window
    # flanked by two full-height dark openings. Their door details are estimates.
    end=w*.5
    for x0,x1 in ((-end,-2.916),(-1.846,-.590),(1.817,2.777),(3.847,end)):
        _span('chalk',x0,-.096,0,x1,.096,3.9,True)
        _span('plinth',x0,-.106,0,x1,-.096,.114,d=1)
        _span('plinth',x0,.096,0,x1,.106,.114,d=1)
    lo,hi=-.590,1.817
    _span('chalk',lo,-.096,0,hi,.096,1.291)
    _span('chalk',lo,-.096,2.637,hi,.096,3.9)
    _span('collision',lo,-.096,0,hi,.096,3.9,True)
    _span('plinth',lo,-.106,0,hi,-.096,.114,d=1)
    _span('blueglass',lo,-.009,1.29,hi,.009,2.64)
    for x in lin(lo+.027,hi-.027,4):
        box('te-frame',x,0,1.964,.054,.084,1.346,detail=1)
        for s in (-1,1):
            box('te-gasket',x+s*.031,-.017,1.964,.009,.018,1.282,detail=2)
    for z in (1.314,2.612):box('te-frame',.6135,0,z,2.412,.085,.053,detail=1)
    box('te-sill',.6135,-.028,1.277,2.474,.292,.046,bevel=.006,detail=1)
    for x in (-2.381,3.312):
        _span('chalk',x-.535,-.096,2.825,x+.535,.096,3.9,True)
        for s in (-1,1):
            box('te-frame',x+s*.509,0,1.414,.052,.216,2.827,solid=True)
        for z in (2.425,2.799):box('te-frame',x,0,z,1.001,.156,.056,detail=1)
        box('blueglass',x,0,2.611,.966,.014,.34,solid=True)
        door(x,.143,0,.962,2.395,style='glass',hinge='left' if x<0 else 'right',
             swing=1,label='推开玻璃门')


def _gallery_room(w,d,theme,front=True,blank_end=False,short=False,front_windows=False):
    # A less-documented component. Furniture layouts are estimates, intended
    # to illustrate shared learning and staff work areas in the lower wings.
    with at(0,-d*.5,0):
        if front_windows:_motto_windows(w)
        else:_gallery_wall(w,entrance=front,blank=not front)
    with at(0,d*.5,0,pi):
        if front_windows:_north_pod_wall(w)
        else:_gallery_wall(w,entrance=not front,blank=False)
    for s in (-1,1):
        with at(w*.5*s,0,0,s*pi/2):
            _gallery_wall(d-.192,entrance=False,blank=blank_end)
    for s in (-1,1):
        inst('te-planter',s*(w*.5-.73),-d*.5+.762,0,detail=1)
    if front:
        inst('te-lightswitch',1.278,-d*.5+.105,1.253,pi,detail=1)
        interact('switch',1.278,-d*.5+.153,1.253,radius=min(6.,w*.59),rz=pi)
    else:
        sx=1.381 if front_windows else -1.278
        inst('te-lightswitch',sx,d*.5-.105,1.253,detail=1)
        interact('switch',sx,d*.5-.153,1.253,radius=min(6.,w*.59))
    if theme==-1:return
    if theme==0 or short:
        # Shared reading room.
        for sign in (-1,1):
            for j in range(2 if d<7.2 else 4):
                y=(j-(.5 if d<7.2 else 1.5))*1.171
                x=sign*(w/2-.291)
                inst('te-shelf',x,y,0,-sign*pi*.5,detail=1)
                box('collision',x,y,1.004,.320,1.150,2.008,solid=True)
        centers=[(-.257*w,.168),(w*.257,.168)]
        for x,y in centers:
            inst('te-roundtable',x,y,0,detail=1)
            cyl('collision',x,y,.383,.55,.766,12,solid=True)
            for j in range(3):
                a=pi*2*j/3+.228
                xx=x+.787*sin(a);yy=y-.787*cos(a)
                inst('te-student-chair',xx,yy,0,a,detail=1)
                box('collision',xx,yy,.347,.366,.375,.695,a,solid=True)
            inst('te-stack-'+str(1 if x<0 else 4),x-.17,y+.087,.778,.148,detail=2)
            inst('te-notebook',x+.201,y-.173,.778,.034,detail=2)
    elif theme==1:
        # Consultation and work desks with the centre line left unobstructed.
        for i in (-1,1):
            for j in (-1,1):
                x=i*w*.252; y=j*d*.179
                inst('te-officedesk',x,y,0,0 if j>0 else pi,detail=1)
                box('collision',x,y,.38,1.486,.707,.760,solid=True)
                inst('te-student-chair',x,y+.59*j,0,pi if j>0 else 0,detail=1)
                box('collision',x,y+.59*j,.38,.382,.37,.76,solid=True)
                inst('te-book-'+str((i*2+j)%6),x+.469*j,y+.041,.768,.179,detail=2)
            x=i*(w/2-.405)
            inst('te-shelf',x,.234,0,-i*pi/2,detail=1)
            box('collision',x,.234,1.006,.317,1.143,2.012,solid=True)
    else:
        for i in (-1,1):
            x=i*w*.263
            for s in (-1,1):
                inst('te-sofa',x,s*1.268,0,pi if s<0 else 0,detail=1)
                box('collision',x,s*1.268,.361,1.911,.755,.723,solid=True)
                interact('seat',x,s*1.211,1.204,yaw=pi if s>0 else 0)
            box('te-oak',x,0,.455,1.132,.629,.059,
                bevel=.008,detail=1)
            box('collision',x,0,.239,1.130,.627,.479,solid=True)
            for s in (-1,1):
                box('te-tube',x+s*.451,0,.217,.055,.522,.427,detail=1)
            inst('te-stack-4',x-.241,.013,.486,-.148,detail=2)
            inst('te-tumbler',x+.242,.104,.486,.147,detail=2)
    for x in lin(-w*.327,w*.327,3):
        for y in (-d*.210,d*.210):
            inst('te-daylamp',x,y,0,detail=1)
    light(0,0,2.901,129,'#fffaee',w*.683,sy=d*.71)


def _wall_art(c,points,y,*,detail=2):
    # Small planar print in the wall's XZ plane. Counter-clockwise faces the room.
    p=list(points)
    if sum(x*v-u*z for (x,z),(u,v) in zip(p,p[1:]+p[:1]))<0:p.reverse()
    mesh(c,[(x,y,z) for x,z in p],[tuple(range(len(p)))],detail=detail)

def _wall_ribbon(c,points,y,thickness,detail=2):
    # Share the bisecting edge between adjacent segments so curved strokes
    # remain watertight when the viewer zooms in on the book and cloud motifs.
    clean=[points[0]]
    for p in points[1:]:
        if dist(p,clean[-1])>1e-7:clean.append(p)
    if len(clean)<2:return
    normals=[((z-v)/dist((x,z),(u,v)),(u-x)/dist((x,z),(u,v)))
             for (x,z),(u,v) in zip(clean,clean[1:])]
    verts=[];faces=[]
    for j,(x,z) in enumerate(clean):
        a,b=normals[max(0,j-1)]
        u,v=normals[min(j,len(normals)-1)]
        factor=.5*thickness/max(.34,1+a*u+b*v)
        nx=(a+u)*factor;nz=(b+v)*factor
        k=len(verts)
        verts.extend([(x-nx,y,z-nz),(x+nx,y,z+nz)])
        if k:faces.append((k-2,k,k+1,k-1))
    mesh(c,verts,faces,detail=detail)

def _prep_assets():
    mat('te-prepwood','#ad8161',.40,kind='wood',scale=.72)
    mat('te-prepcushion','#272b2e',.80,kind='textile',scale=.21)
    mat('te-premesh','#24262a',.84,kind='textile',scale=.107,alpha=.79)
    mat('te-prepfrost','#b2bcb8',.61,kind='plain',alpha=.84)
    mat('te-prepslide','#edeff8',.6,emit=.55)
    mat('te-preptitle','#a81a27',.62,emit=.16)
    mat('te-prepmaroon','#783f31',.58)
    with proto('te-prep-chair'):
        # Low armrest, frame with a swept mesh back and five castors.
        for j in range(5):
            a=j*2*pi/5+.31
            with at(0,0,0,a):
                path('te-gasket',[(0,0,.157),(.11,0,.128),(.238,0,.099),(.280,0,.072)],.019,7,detail=2)
                cyl('te-gasket',.279,0,.065,.008,.035,8,detail=2)
                for d in (-.012,.012):
                    cyl('black',.288,d,.033,.033,.018,10,rx=pi/2,detail=2)
                    cyl('te-wire',.288,1.86*d,.033,.011,.004,10,rx=pi/2,detail=3)
        _lathe('te-gasket',[(.038,.113),(.037,.174),(.031,.175),(.031,.277),(.027,.282)],n=14,d=1)
        cyl('steel',0,0,.339,.022,.139,12,detail=1)
        box('black',0,0,.373,.188,.228,.054,bevel=.011,detail=2)
        # Softened square profile with a rolled, fabric-covered front.
        verts=[];faces=[];n=32
        for z,k in ((.378,.80),(.395,.977),(.408,1),(.453,1),(.471,.957),(.477,.836)):
            for j in range(n):
                a=2*pi*j/n
                verts.append((.233*k*math.copysign(abs(cos(a))**.32,cos(a)),
                              .226*k*math.copysign(abs(sin(a))**.32,sin(a)),z))
        for q in range(5):
            for j in range(n):
                a=q*n+j;b=q*n+(j+1)%n
                faces.append((a,b,b+n,a+n))
        faces.extend([tuple(reversed(range(n))),tuple(range(5*n,6*n))])
        mesh('te-prepcushion',verts,faces,smooth=True,detail=1)
        spine=[(-.211,.415),(-.220,.497),(-.214,.586),(-.251,.745),(-.280,.893),(-.279,.962)]
        v=[];f=[]
        for y,z in spine:
            for j in range(9):
                u=(j-4)/4
                v.extend([(.212*u,y+.034*u*u+extra,z) for extra in (0,-.009)])
        for j in range(len(spine)-1):
            for i in range(8):
                k=18*j+i*2
                f.extend([(k,k+18,k+20,k+2),(k+1,k+3,k+21,k+19)])
        mesh('te-premesh',v,f,smooth=True,detail=1)
        for side in (-1,1):
            path('black',[(side*.212,y+.034,z) for y,z in spine],.015,8,detail=1)
            path('black',[(side*.192,-.083,.410),(side*.261,-.120,.428),
                          (side*.266,-.119,.636),(side*.266,-.136,.659)],.018,7,detail=1)
            box('te-gasket',side*.266,-.006,.658,.056,.296,.036,bevel=.012,detail=1)
        path('black',[(.212*i/8,-.279+.034*(i/8)**2,.962+.017*(1-(i/8)**2)) for i in range(-8,9)],.016,7,detail=1)
        path('black',[(0,-.058,.378),(0,-.236,.381),(0,-.252,.540),(0,-.275,.759)],.019,8,detail=2)
        # Strands follow the curve of the back rather than a flat grid.
        for j in range(-15,16):
            path('#272a2d',[(j*.01313,y-.010+.034*(j/16)**2,z) for y,z in spine[1:]],.00071,4,detail=3)
    with proto('te-prepdoor'):
        # A right-hand frosted leaf, following the photograph of the open door.
        for x in (-.027,-1.036):box('frame',x,0,1.135,.054,.054,2.242,bevel=.003)
        for z in (.065,2.216):box('frame',-.5315,0,z,.957,.054,.082,bevel=.003)
        box('te-prepfrost',-.5315,0,1.141,.955,.016,2.073)
        for z in (.781,1.765):
            box('#deded2',-.5315,-.009,z,.950,.001,.011,detail=2)
        for s in (-1,1):
            x=-.935
            box('steel',x,s*.035,1.005,.053,.015,.167,bevel=.004,detail=2)
            rod('steel',(x,0,1.03),(x,s*.080,1.03),.016,8,detail=1)
            rod('steel',(x,s*.080,1.03),(x+.135,s*.080,1.03),.011,8,detail=1)
            text3d('第三备课室',-.5315,s*.012,1.568,.536,.079,'te-gasket',pi if s>0 else 0,
                   font='bold',detail=2,depth=.001)
            text3d('教师发展中心',-.5315,s*.012,1.429,.395,.042,'te-mark',pi if s>0 else 0,
                   font='sans',detail=2,depth=.001)
        for z in (.21,1.87,2.107):cyl('steel',-.002,0,z,.014,.111,10,detail=2)
    with proto('te-prep-notes'):
        for j in range(3):
            box('te-paper' if j==2 else 'te-paper2',.002*j,.003*j,.001+j*.0016,.211,.292,.0016,rz=(2-j)*.036,detail=2)
        _paper_label('集体备课记录',.003,.126,.0051,.082,.0092,'te-mark','bold')
        _paper_label('政治教研组',-.058,.103,.0051,.055,.0075,'te-jade','sans')
        _paper_label('9 月 21 日',.058,.103,.0051,.047,.0067,'te-mark','serif')
        _print_lines('te-jade',[(-.079,y,.086,y,.0004) for y in lin(-.112,.090,14)],.00523)
        for j,t in enumerate(('围绕真实问题组织课堂讨论','课前收集不同角度的材料','','学生先读，再小组交流','','听完发言，整理主要观点','课后记录仍有疑问的地方')):
            if t:_paper_label(t,-.074+len(t)*.0044,.082-.01554*j,.00534,len(t)*.0088,.0081,rz=.004*cos(j))
        _print_lines('te-brush',[(-.072,.028,.021,.027,.00064),(.055,.061,.063,.054,.0011),(.063,.054,.078,.073,.0011)],.0054)
        inst('te-redpen',.063,-.086,.00555,-.844,detail=3)


def _prep_board():
    # Date and heading from the September 2026 lesson-planning session.
    x=3.131
    inst('te-blackboard',x,-.012,-.205,scale=1.124)
    with at(x,-.173,1.724):
        interact('screen',0,-.021,0,w=2.112,h=1.182,slide='prep')
        box('te-prepslide',0,0,0,2.112,.004,1.182,detail=1)
        text3d('洛阳市第二高级中学',0,-.004,.384,.991,.089,'te-preptitle',font='bold',depth=.001)
        text3d('政治组大教研',0,-.004,.147,1.253,.158,'te-preptitle',font='bold',depth=.001)
        text3d('2026年9月21日',0,-.004,-.137,.617,.067,'te-mark',font='sans',depth=.001)
        for i,c in enumerate(('#d79948','#ce453a','#b62030')):
            top=[(u,-.445+.055*(cos(2.57*u)*-1+.74*u*u)-i*.042) for u in lin(-1.056,1.056,37)]
            for (u,v),(a,b) in zip(top,top[1:]):
                _wall_art(c,[(u,-.591),(a,-.591),(a,b),(u,v)],-.005-i*.001)
        for i in (0,1):
            u=.806;w=.226-.044*i;z=-.388+.091*i
            box('#9a362a',u,-.009,z,2*w-.092,.002,.099,detail=2)
            _wall_art('#be7436',[(u-w,z+.029),(u+w,z+.029),(u+w*.62,z+.073),(u-w*.62,z+.073)],-.011)
            for q in lin(-w+.074,w-.074,5):
                box('#ecc474',u+q,-.012,z-.007,.012,.001,.049,detail=2)
        for j in range(9):
            u=-1.025+j*.038;h=.074+.085*(1+sin(j*1.43))*.5
            box('#d0824d',u,-.008,-.380+h/2,.032,.001,h,detail=2)
        _wall_art('#ba3234',[(-.909,-.328),(-.749,-.240),(-.665,-.295),(-.881,-.367)],-.012)
        box('te-slate',-1.026,-.013,-.114,.057,.001,.641,detail=3)
        for v in lin(-.390,.164,9):
            box('white',-1.026,-.014,v,.025,.001,.022,detail=3)
        box('black',0,.061,.678,.154,.105,.047,bevel=.008,detail=2)
        cyl('te-gasket',0,.001,.678,.020,.022,14,rx=pi*.5,detail=2)
        text3d('洛 阳 二 高',1.695,.027,.307,.771,.090,'te-chalk',font='kai',depth=.001)
        text3d('政治组大教研',1.698,.027,.093,1.038,.098,'te-chalk',font='kai',depth=.001)
        text3d('2026. 9. 21',1.817,.027,-.183,.696,.063,'te-chalk',font='kai',depth=.001)
    # Installed relief on the side wall; the three prompts are reconstructed.
    with at(.024,-2.700,1.763,pi/2):
        c='te-prepmaroon'
        pts=[(1.063*cos(a)-.264,.769*sin(a)) for a in lin(-.67,2.61,53)]
        _wall_ribbon(c,pts,0,.025)
        _wall_ribbon(c,[(-1.89,-.410),(-.343,-.410),(.052,-.364),(1.86,-.364)],0,.039)
        for j in range(2):
            _wall_ribbon(c,[(-1.587,-.535-j*.063),(1.469,-.535-j*.063)],0,.015)
        _wall_art('#7b789a',[(-.90,-.382),(-.35,-.152),(.13,-.335),(.27,-.363)],-.003)
        _wall_art('#666795',[(-.232,.546),(-.220,.923),(.065,1.005),(-.032,.530)],-.004)
        _wall_art('#a4a5b7',[(-.004,.520),(.093,.983),(.143,.547)],-.006)
        for j,(t,u,v) in enumerate((('备',-.829,.228),('课',-.453,.228),('三',-.411,-.085),('思',-.056,-.080))):
            text3d(t,u,-.034,v,.258,.229,'ink',font='brush',depth=.029)
        for j,t in enumerate(('教学内容','学情分析','课堂设计')):
            for i,ch in enumerate(t):
                text3d(ch,.923+.33*j,-.022,.231-i*.132,.113,.109,'te-prepmaroon',font='bold',depth=.009)
        box(c,1.183,-.017,.433,1.169,.021,.036,detail=2)
        for j in range(3):
            u=-1.627+.144*j;v=.399+.07*sin(j*3.916)
            _wall_ribbon(c,[(u-.069,v+.043),(u,v),(u+.066,v+.040)],-.016,.015)
    inst('te-ac',.000,-3.876,2.868,pi/2,detail=1)
    path('te-tube',[(.189,-4.419,2.947),(.115,-4.535,2.897),(.036,-4.535,2.806),
                    (.036,-4.535,.163)],.023,8,detail=2)
    cyl('te-frame',.316,-.091,1.747,.052,3.491,14,detail=1)
    for z in (.272,1.386,2.565):
        cyl('te-wire',.316,-.091,z,.060,.034,16,detail=2)
    path('#a7443a',[(.316,-.091,2.422),(.316,-.091,2.557),(.290,-.117,2.623),
                    (.235,-.157,2.638),(.047,-.157,2.638)],.061,12,detail=1)

def _prep_furniture():
    # Walnut conference table in three sections, with a darker central writing surface.
    with at(3.593,-2.646,0):
        box('te-prepwood',0,0,.727,4.94,1.675,.062,bevel=.015,detail=1)
        box('te-gasket',0,0,.671,4.246,1.412,.061,bevel=.007,detail=1)
        box('te-clock',0,0,.759,1.224,1.661,.002,bevel=.001,detail=1)
        for x in (-1.901,0,1.901):
            box('te-prepwood',x,0,.331,.167,1.157,.660,bevel=.010,detail=1)
            box('te-gasket',x,0,.018,.192,1.183,.036,bevel=.003,detail=2)
        box('collision',0,0,.379,4.936,1.669,.758,solid=True)
        for x in (-1.205,1.205):
            box('te-gasket',x,0,.762,.303,.101,.008,bevel=.003,detail=2)
            box('te-wire',x,0,.766,.290,.090,.004,bevel=.001,detail=3)
            box('dark',x,.036,.769,.250,.009,.003,detail=3)
        def chair(x,y,a,usable=False):
            inst('te-prep-chair',x,y,0,a,detail=1)
            box('collision',x,y,.331,.564,.532,.66,a,solid=True)
            box('collision',x+.250*sin(a),y-.250*cos(a),.754,.465,.065,.416,a,solid=True)
            if usable:interact('seat',x,y+.017,1.241,yaw=a)
        for s in (-1,1):
            for j,x in enumerate(lin(-1.965,1.965,6)):
                y=1.151*s+.043*cos(5*j+s)
                a=(pi if s>0 else 0)+.043*sin(j+4*s)
                chair(x,y,a,j in (1,4))
                k=(j+2*s)%5
                with at(x,.524*s,.7608 if abs(x)<.611 else .7588,a):
                    if k in (0,2):
                        inst('te-prep-notes',0,-.045,0,.043*j+.016,detail=2)
                        inst('te-stack-4' if k==2 else 'te-stack-1',-.240,.055,0,-.067,detail=2)
                    elif k==1:
                        inst('te-notebook-red',-.093,.042,0,-.114,detail=2)
                        inst('te-pencil',.190,-.020,0,1.36,detail=2)
                    elif k==3:
                        inst('te-book-1',-.105,.008,0,-.224,detail=2)
                        inst('te-prep-notes',.181,-.036,0,.059,detail=2)
                    else:
                        inst('te-prep-notes',.006,0,0,-.197,detail=2)
                    if j%2:
                        cup=(('te-tumbler','te-cup','te-flask') if s<0 else ('te-water','te-flask','te-tumbler'))[j//2]
                        inst(cup,.236 if k!=3 else -.238,.169+.034*sin(j+2*s),0,.836*j-1.327*s,detail=2)
            chair(2.800*s,0,s*pi*.5)
        inst('te-prep-notes',-2.186,-.021,.7587,-pi*.5,detail=2)
        inst('te-book-4',2.211,.086,.7587,1.31,detail=2)

        box('te-paper',0,.047,.774,.135,.060,.027,bevel=.006,detail=2)
        box('te-wire',0,.047,.789,.077,.012,.002,detail=3)
        box('white',.012,.037,.805,.063,.002,.034,rx=.573,detail=3)
    # The rear material shelves and worktop are outside the published photographs.
    for x,a in ((.205,pi/2),(7.142,-pi/2)):
        for j in range(2):
            y=-5.906-j*1.166
            inst('te-shelf',x,y,0,a,detail=1)
            box('collision',x,y,1.005,.320,1.151,2.01,solid=True)
        inst('te-planter',x+.303*sin(a),-8.629,0,detail=1)
    for x in (2.831,4.336):
        inst('te-officedesk',x,-8.673,0,detail=1)
        box('collision',x,-8.673,.381,1.486,.708,.762,solid=True)
        inst('te-prep-chair',x,-8.024,0,pi,detail=1)
        box('collision',x,-8.024,.439,.555,.561,.879,solid=True)
        inst('te-stack-2',x+.521,-8.596,.768,.105,detail=2)
        if x<3:interact('book',x+.232,-8.653,.7824,rz=.112)


def _preparation_room():
    # resource.py reserves this shell and the opening x=46.525..47.995 on level 2.
    # The location is an inference. Furniture, positions of the screen, door, split AC
    # and relief are based on photographs of the school's third preparation room.
    _prep_assets()
    part('厚德楼 · 2层')
    with at(40.78,29.549,4.38):
        _prep_board()
        _prep_furniture()
        # View through the frosted glass doorway into the second-floor corridor.
        box('frame',5.775,.101,1.352,.060,.199,2.704,solid=True,detail=1)
        # Shallow rebate on the room side, retaining the sidelight and pivot.
        for s,x in ((-1,6.062),(1,7.185)):
            box('frame',x,.17125,1.352,.060,.0585,2.704,solid=True,detail=1)
            box('frame',x+s*.016,.07175,1.352,.028,.1405,2.704,solid=True,detail=1)
            box('te-gasket',x-s*.027,.137,1.131,.050,.010,2.262,detail=2)
        for z in (2.292,2.675):
            box('frame',6.480,.101,z,1.352,.198,.058,solid=True,detail=1)
        box('te-prepfrost',6.480,.105,2.484,1.346,.015,.323,detail=1)
        box('te-prepfrost',5.919,.105,1.131,.226,.015,2.262,solid=True,detail=1)
        box('te-plaster',6.480,.101,3.322,1.468,.164,1.235,solid=True)
        interact('door',7.155,.101,0,proto='te-prepdoor',w=1.063,h=2.26,
                 sign=-1,swing=-1,opened=.896,label='第三备课室')
        box('te-navy',6.48,.198,2.931,1.03,.024,.293,bevel=.007,detail=1)
        text3d('第三备课室',6.48,.215,2.932,.750,.129,'white',pi,font='bold',detail=1)
        # A short surface-mounted corridor light on the door side of the beam.
        box('te-bladewhite',6.48,1.046,3.892,1.186,.169,.073,bevel=.005,detail=1)
        box('light',6.48,1.046,3.850,1.139,.142,.017,bevel=.004,detail=1)
        light(6.48,1.046,3.823,17,'#fff7e9',1.139,sy=.168,when='always')
        inst('te-lightswitch',5.613,-.005,1.314,detail=1)
        interact('switch',5.613,-.057,1.314,radius=5.8)
        for u in (.263,3.531,6.987):
            inst('te-sockets',u,-.009,.386,detail=2)
        # Suspended linear fittings under a dropped flat ceiling. The room has
        # no suspended fan or clock visible in the published photographs.
        box('te-plaster',3.675,-4.683,3.456,7.345,9.338,.084,detail=1)
        for v in (-1.317,-3.399,-5.516,-7.660):
            for x in (1.803,5.529):
                box('te-bladewhite',x,v,2.968,1.321,.106,.044,bevel=.007,detail=1)
                box('light',x,v,2.941,1.289,.089,.016,bevel=.004,detail=1)
                for s in (-1,1):
                    cyl('te-wire',x+s*.508,v,3.190,.003,.446,6,detail=2)
                    cyl('white',x+s*.508,v,3.404,.036,.020,8,detail=2)
        for x in (1.19,4.24,6.414):
            for v in (-.617,-5.866,-8.316):
                cyl('te-bead',x,v,3.397,.047,.042,14,detail=2)
                cyl('te-wire',x,v,3.379,.032,.011,12,detail=3)
        light(3.80,-1.516,2.924,74,'#fff5de',4.782,sy=2.344,when='always')
        light(2.06,-4.181,2.902,49,'#fffaed',3.012,sy=2.663,when='always')
        light(4.95,-6.675,2.922,46,'#fff9ed',3.669,sy=3.421,when='always')
        view('prep','第三备课室',(5.916,-4.748,1.62),(2.11,-.954,1.386),
             fov=77.4,area='教师发展中心',
             note='前墙大屏、备课三思墙饰和长桌参考 2026 年 9 月 21 日政治组教研实景。房间设在厚德楼二层，具体楼层和窗边布置为推测。')



def _school_signs():
    # Corner beside the motto sculpture: ivory school values panel facing the
    # central walkway and a three-line inscription facing the gate.
    # The low wall at left in the 2024 gate view has four courses. Only
    # two dark columns and part of the pale group are clear. The canopy
    # obscures the remaining count and the names, hence unlettered relief.
    for k,(face,edge,marks) in enumerate((
        ('#a5623c','#7e482a','#e8bb80'),('#b57548','#845137','#ecc78c'),
        ('#dbc398','#b59063','#9d694c'),('#e6cfa8','#b7986e','#a77952'))):
        mat('te-award-%d'%k,face,.41,.46,kind='metal')
        with proto('te-award-plate-%d'%k):
            box(edge,0,-.014,0,.424,.028,.371,bevel=.006,detail=1)
            box('te-award-%d'%k,0,-.031,0,.399,.009,.348,bevel=.004,detail=1)
            for x in (-.178,.178):
                for z in (-.146,.146):
                    cyl('brass',x,-.036,z,.006,.005,8,rx=pi*.5,detail=3)
            for j,(u,v,w) in enumerate(((0,.107,.177),(0,.026,.290-.018*k),
                                       (0,-.019,.230+.011*k),(.085,-.106,.117))):
                box(marks,u,-.0365,v,w,.002,.015 if j==1 else .007,detail=3)
    with at(-28.225,15.383,-FLOOR):
        box('te-sign',0,0,1.252,8.602,.231,2.504,solid=True)
        box('te-sill',0,0,2.527,8.659,.259,.047,bevel=.008,detail=1)
        box('plinth',0,-.005,.066,8.608,.252,.132,detail=1)
        for i,x in enumerate(lin(-1.913,3.388,12)):
            for j,z in enumerate((.592,1.006,1.420,1.834)):
                k=(0 if i<2 else 2)+int((i*7+j*3)%5<2)
                inst('te-award-plate-%d'%k,x,-.115,z,detail=1)
        # Muted borders and a small landscape silhouette at the blank end.
        for z in (.273,2.143):
            box('#c4a775',.737,-.117,z,5.856,.003,.021,detail=2)
        for i,col in enumerate(('#d4bd96','#c5ab84','#b59a75')):
            ridge=[(-3.981+1.685*t,.417+(.635-.132*i)*sin(pi*t)*
                    (.95+.165*sin(16*t+i)+.059*sin(42*t-i))) for t in lin(0,1,23)]
            for (x,z),(u,v) in zip(ridge,ridge[1:]):
                _wall_art(col,[(x,.396),(u,.396),(u,v),(x,z)],-.117-.001*i)
    # baike3_04 is a front-on photograph. Its printed width spans x=43..974
    # on a 1027 px frame. Keep the source's margins and line breaks on both faces.
    cobalt='#2452a3'
    navy='#222746'
    indigo='#2b2a4e'
    ivory='#eee6c8'
    def seams(w):
        for x in lin(-w*.433,w*.465,8):
            box('#d7cdaa',x,-.0225,1.941,.006,.0026,3.863,detail=2)
        for z in (.896,1.758,2.620,3.482):
            box('#d7cdaa',0,-.0225,z,w-.01,.0027,.006,detail=2)
    def clouds(x,z,w,low=False):
        # Curled bars and two concentric semicircles on the right.
        with at(x,-.032,z):
            length=.813 if low else .945
            pts=[(0,.114),(length-.033,.114)]
            pts.extend([(length-.033+.033*cos(a),.081+.033*sin(a))
                        for a in lin(pi/2,-pi/2,11)])
            pts.append((.229,.048))
            pts.extend([(.229+.032*cos(a),.016+.032*sin(a))
                        for a in lin(pi/2,pi*1.5,11)])
            pts.append((w,-.016))
            _wall_ribbon(navy,pts,0,.014)
            for shift in (.076,.126):
                _wall_ribbon(navy,[(u-shift,v) for u,v in pts[1:13]],-.001,.017)
                _wall_ribbon(navy,[(u+shift,v) for u,v in pts[13:-1]],-.001,.017)
            for j,(u,rmax) in enumerate(((w-.709,.186),(w-.451,.144))):
                for r in lin(.033,rmax,5):
                    curve=[(u+r*cos(a),-.014+r*.803*sin(a)) for a in lin(0,pi*(.73 if j else 1),25)]
                    _wall_ribbon(navy,curve,-.0005*j,.014)
    def book():
        with at(2.943,-.034,.260):
            for s in (-1,1):
                for i in range(3):
                    d=.043*i
                    upper=[(s*(.018+t*(.526-d)),.020+.051*i+.141*t-.091*t*t)
                           for t in lin(0,1,18)]
                    pts=upper+[(s*(.497-d),.380+.048*i)]
                    if i==2:
                        pts.extend([(s*(.409*(1-t)),.476+.045*t-.198*t*t)
                                    for t in lin(0,1,14)])
                    _wall_ribbon(indigo,pts,-i*.0009,.037 if i<2 else .055)
            for j,(x,z,r) in enumerate(((.265,.645,.085),(.483,.65,.061),
                                        (.645,.589,.049),(.743,.485,.042),(.711,.313,.036))):
                pts=[]
                for k in range(10):
                    a=pi/2+k*pi/5
                    radius=r if not k%2 else r*.415
                    pts.append((x+radius*cos(a),z+.865*radius*sin(a)))
                mesh('#b52936',[(x,-.003,z)]+[(u,-.003,v) for u,v in pts],
                     [(0,k+1,1+(k+1)%10) for k in range(10)],detail=1)
    box(ivory,-17.545,17.375,1.94,.074,.1275,3.872)
    with at(-17.528,21.973,0,pi/2):
        box(ivory,0,-.003,1.94,9.075,.036,3.872)
        seams(9.075)
        clouds(1.694,3.324,2.279)
        clouds(-3.813,.104,2.210,True)
        book()
        with at(-3.398,-.039,3.269):
            cyl('white',0,0,0,.159,.018,40,rx=pi*.5,detail=1)
            for r in (.146,.106):_ring('#6f9ec2',0,-.012,0,r,r,.004,2,36)
            cyl('#aadcd6',0,-.014,0,.098,.005,38,rx=pi*.5,detail=1)
            text3d('2',0,-.021,-.005,.081,.119,cobalt,font='serif',detail=2,depth=.001)
            for j in range(15):
                a=.174+j*.199
                box('#6f9ec2',.126*cos(a),-.013,.126*sin(a),.009,.002,.017,ry=pi*.5-a,detail=3)
        text3d('洛阳市第二高级中学',-1.882,-.038,3.262,2.338,.189,cobalt,font='brush')
        for z,heading,words,width in (
             (2.688,'办学宗旨：','创造适合学生发展的教育，让每一位学生健康幸福地成长。',6.916),
             (1.964,'办学理念：','教师第一　　学生至上　　育人为本　　追求卓越',5.812),
             (1.240,'管理理念：','和谐　竞争　创新　发展',2.730)):
            text3d(heading,-2.921,-.040,z,1.246,.197,cobalt,font='bold')
            text3d(words,-3.032+width/2,-.040,z-.365,width,.195,indigo,font='bold')
    # The gate-facing return is visible in pimg8-7 and baike3_02.
    with at(-22.294,17.302,0):
        box(ivory,0,-.003,1.942,9.544,.036,3.874)
        seams(9.544)
        red='#923e3e'
        for i,(phrase,x0,w) in enumerate((('青年一代有理想、有',-1.982,5.693),
                                          ('本领、有担当，国家就有',-3.291,7.023),
                                          ('前途，民族就有希望。',-3.291,6.436))):
            text3d(phrase,x0+w*.5,-.036,2.820-i*.645,w,.299,red,font='brush')
        text3d('——习近平',2.487,-.036,.886,2.388,.228,red,font='brush')
        # Three small swallows and a misty mountain profile, estimated from the oblique view.
        for x,z in ((3.816,3.451),(4.341,3.601),(4.097,3.185)):
            _wall_ribbon('#856056',[(x-.122,z+.050),(x-.039,z+.041),
                                   (x,z),(x+.044,z+.049),(x+.114,z+.065)],-.032,.018)
        for i,col in enumerate(('#c5bd9f','#aaa286','#8d876f')):
            start=-4.765;end=-3.074-.283*i
            pts=[(start+(end-start)*t,.085+(1-t)*(.96-.134*i)+
                  (.09*sin(22*t+i)+.055*sin(37*t-i))*(1-t)) for t in lin(0,1,55)]
            for (x,z),(u,v) in zip(pts,pts[1:]):
                _wall_art(col,[(x,.007),(u,.007),(u,v),(x,z)],-.028-.001*i)



def _front_outlets():
    # North approach photograph: single side outlets at the outer corner,
    # pairs on either side of a vertical joint. The steel-lined bore is open.
    with proto('te-parapet-outlet'):
        cyl('te-sill',.002,0,0,.046,.009,16,ry=pi/2,detail=1)
        cyl('ink',.008,0,0,.033,.005,16,ry=pi/2,detail=1)
        n=16
        rings=[(.002,.040),(.047,.040),(.047,.033),(.009,.033)]
        v=[(x,r*cos(2*pi*i/n),r*sin(2*pi*i/n)) for x,r in rings for i in range(n)]
        faces=[(i+a*n,(i+1)%n+a*n,(i+1)%n+b*n,i+b*n)
               for a,b in ((0,1),(1,2),(2,3)) for i in range(n)]
        mesh('te-tube',v,faces,detail=1)
    for level in (1,2):
        x=_outer(level,17.4)+.007
        z=level*H
        for y in (17.428,26.862,27.260):
            inst('te-parapet-outlet',x,y,z-.359,detail=1)
        box('te-sill',x+.006,27.061,z-.229,.012,.057,.557,detail=2)
        box('te-bead',x+.012,27.061,z-.229,.002,.006,.555,detail=2)
    for y in (137.368,137.768):
        inst('te-parapet-outlet',RETURN_W+.393,y,2*H-.359,detail=1)

def _entry_badges():
    mat('te-badge','#b96842',.59,kind='wood',scale=1.9)
    mat('te-badge-edge','#9f5838',.56,kind='wood',scale=1.9)
    _front_outlets()
    for i,y in enumerate(ROW_Y):
        x=_outer(2,y+7.2)-.386
        yy=y+7.20
        _pier(x,yy,2*H-SL,round=False)
        # The photograph shows the warm fascia and right return of the board,
        # with a smaller vertical building number beside the two brush characters.
        # The two boards farther south repeat the arrangement seen on building 1.
        with at(x-.237,yy-.347,0):
            box('te-badge-edge',0,0,2.87,1.884,.193,2.005,bevel=.010)
            box('te-badge',0,-.099,2.87,1.874,.014,1.994,bevel=.005)
            for j,char in enumerate(NAMES[i]):
                text3d(char,.289,-.116,3.213-j*.701,.650,.632,'ink',font='brush',
                       detail=0,depth=.026)
            for j,char in enumerate('一二三'[i]+'号楼'):
                h=(.037,.152,.188)[i] if j==0 else .245
                text3d(char,-.281,-.100,2.918-j*.291,.255,h,'ink',font='bold',
                       detail=0,depth=.036)
            for xx in (-.858,.858):
                for zz in (1.954,3.786):
                    cyl('brass',xx,-.106,zz,.015,.012,10,rx=pi/2,detail=2)
            for xx in (-.590,.590):
                box('te-badge-edge',xx,0,3.881,.058,.135,.046,detail=1)
        for level in (1,2):
            z=level*H
            with at(-28.573,y-3.818,z):
                for xx in (-.57,.57):
                    rod('te-wire',(xx,0,-.265),(xx,0,-.603),.009,7,detail=2)
                box('te-id',0,0,-.754,1.486,.074,.343,detail=1)
                text3d(NAMES[i]+'楼',0,-.043,-.757,.993,.192,'white',
                       font='bold',detail=1)
                text3d(NAMES[i]+'楼',0,.043,-.757,.993,.192,'white',pi,font='bold',detail=1)

# The raised rectangular opening in the south oblique lies on the
# courtyard side of the spine. Its position agrees with the two squares
# on the published campus plan. The lower galleries are reconstructed.
WELL_CENTRES=(53.395,102.395)
WELL_X=(-37.88,-33.68)
HALF_WELL=4.065
COURT_X=-41.236
COURT_SPANS=tuple((y-10.780,y+13.181) for y in WELL_CENTRES)
# The gate image locates the front corners of the upper deck at x=-31.1/-18.5.
DECK_W=-18.46
REAR_Y=138.78
REAR_STEP=-41.24
REAR_COURT=147.68
INNER_X=-22.374
# South oblique: the upper drainage lip is straight from the second
# bridge to the back of the campus. The change in width is at the bridge.
RETURN_A=83.395
RETURN_W=-21.57

def _outer(level,y):
    if level==1:return -15.
    return RETURN_W if y>RETURN_A else DECK_W

def _inner(y):
    return -25.42 if y>RETURN_A else INNER_X

def _terrace_spans(level,a,b):
    splits=[RETURN_A] if level==2 and a<RETURN_A<b else []
    for p,q in zip([a]+splits,splits+[b]):
        yield p,q,_outer(level,.5*(p+q))


def _deck_notches():
    # The inner railing returns in front of the third open stair. Keep
    # the two transverse passages at its landing clear on both floors.
    return [(y+2.517,min(y+10.615,REAR_Y)) for y in ROW_Y]+[(119.436,125.760)]

def _gallery_channel(x,y,z,angle,length):
    # Shallow dark strip framed by a second lip, outside the existing guard.
    # The obliques show occasional white divisions and a break at each bridge.
    with at(x,y,z,angle):
        d=length
        _span('te-band',0,-.372,-.494,d,-.004,-.091)
        _span('chalk',0,-.393,-.519,d,-.290,.031)
        _span('te-sill',0,-.403,.031,d,-.281,.056,d=1)
        _span('te-gasket',0,-.293,-.099,d,-.008,-.074)
        _span('te-wire',0,-.022,-.077,d,-.007,.031,d=1)
        _span('te-wire',0,-.291,-.077,d,-.281,.022,d=1)
        n=max(1,round(d/8.4))
        joints=lin(.060,d-.060,n+1)
        if 132<y<133:
            # The first joint just beyond the last bridge has two short outlets.
            joints=(.060,137.568-y,145.968-y,154.368-y,d-.060)
            box('te-sill',137.568-y,-.398,-.234,.067,.014,.549,detail=1)
            box('te-bead',137.568-y,-.408,-.234,.008,.006,.547,detail=2)
        for u in joints:
            _span('te-sill',u-.060,-.305,-.115,u+.060,-.006,.047,b=.003)

def _west_deck(level):
    z=level*H
    finish='te-terrace' if level==2 else 'terrazzo'
    west=DECK_W if level==2 else -15.
    holes=_deck_notches()
    # A cutout for the two courtyards, and another alongside each upper block.
    slots=[(a,b,-30.,_inner(a)) for a,b in holes]
    for a,b in _long_strip(17.,161.,[(a,b) for a,b,_,_ in slots]):
        for p,q,x in _terrace_spans(level,a,b):
            _floor(-30,p,x,q,z,finish,SL,'concrete')
    for a,b,x0,x1 in slots:
        if x0>-30:
            _floor(-30,a,x0,b,z,finish,SL,'concrete')
        _floor(x1,a,_outer(level,a),b,z,finish,SL,'concrete')
        # Keep exposed concrete edges and a metal barrier on all three sides,
        # closed on the fourth side only where a corresponding slab exists.
        xL=x0-.060 if x0>-30 else -29.944
        for y in (a-.058,b+.058):
            _guard(xL,y,x1+.057,y,z+.042)
            _span('chalk',xL-.05,y-.061,z-.548,x1+.106,y+.061,z+.071)
        for x in ([x0-.061,x1+.061] if x0>-30 else [x1+.061]):
            _guard(x,a-.059,x,b+.059,z+.042)
            _span('chalk',x-.058,a-.058,z-.548,x+.058,b+.058,z+.071)
    if level==2:
        _floor(-31.094,17,-30,24.786,z,finish,SL,'concrete')
        _guard(-31.024,17.07,-31.024,24.716,z+.042)
        _guard(-31.024,24.716,-29.929,24.716,z+.042)
        _span('chalk',-31.150,16.995,z-.517,-31.010,24.824,z+.073)
        _span('chalk',-31.052,24.662,z-.517,-30.003,24.824,z+.073)
        for y in ROW_Y:
            west=_outer(level,y)
            # Continue the shared bridge profile from the setback to x=-15.
            _floor(west,y-2.395,-15,y+2.395,z,finish,SL,'concrete')
            for dy in (-2.331,2.331):
                _span('chalk',west-.023,y+dy-.070,z-.624,-15,y+dy+.070,z+.048)
                _span('plinth',west-.023,y+dy-.080,z+.033,-15,y+dy+.080,z+.071,d=1)
                rail((west-.072,y+dy,z+.062),(-15,y+dy,z+.062),1.10,step=.121,r=.012)
            for dy in (-1.47,1.47):
                _span('cast',west-.224,y+dy-.183,z-.813,-15,y+dy+.183,z-.309)
            for xx in lin(west+.573,-15.578,3 if y<100 else 5):
                box('concrete',xx,y,z-.442,.185,4.621,.267)
            box('light',-16.797,y,z-.585,.120,1.211,.052,detail=1)
        y=RETURN_A-.056
        _span('chalk',RETURN_W-.114,y-.063,z-.524,DECK_W+.005,y+.063,z+.067)
        _guard(RETURN_W-.071,y,DECK_W-.071,y,z+.042)
    joins=[(y-4.240,y-.794) for y in ROW_Y]
    for yc,(a,b) in zip(WELL_CENTRES,COURT_SPANS):
        _court_gallery(level,z,finish,yc,a,b)
    for a,b in _long_strip(21.563 if level==1 else 24.715,REAR_Y,joins+holes+list(COURT_SPANS)):
        _guard(-29.929,a,-29.929,b,z+.042)
        _span('chalk',-30.000,a,z-.515,-29.858,b,z+.061)
    for a,b in _long_strip(17.075,160.925,[(y-2.33,y+2.33) for y in ROW_Y]):
        for p,q,x in _terrace_spans(level,a,b):
            if q-p<.085:continue  # inside the bridge return
            _guard(x-.072,p,x-.072,q,z+.042)
            _span('chalk',x-.155,p,z-.526,x+.007,q,z+.053)
            _span('te-sill',x-.161,p,z+.053,x+.014,q,z+.075,d=1)
            # Stay outside the coursing on the bridge returns.
            start=16.904 if p==17.075 else p+(.085 if p==a else 0)
            end=q-(.085 if q==b and q<160 else 0)
            _gallery_channel(x,start,z,pi/2,end-start)
    if level==2:
        _gallery_channel(-31.15,16.908,z,0,DECK_W+.403+31.15)
        # The two dark quadrilaterals on the low front roof have different
        # orientations. Only the visible outlines are modelled.
        for x,y,angle,w,d in ((-26.93,18.67,.068,1.046,.904),(-24.65,19.01,-.381,1.140,.887)):
            with at(x,y,z,angle):
                box('te-gasket',0,0,.021,w,d,.042,bevel=.008)
                box('te-wire',0,0,.043,w-.014,d-.014,.013,bevel=.004,detail=1)
                box('te-gasket',0,0,.051,w-.066,d-.066,.011,bevel=.004,detail=1)
        # Three small fittings and a taller dark post in the southern photograph.
        for x,y,h in ((-31.293,142.643,.52),(-33.87,146.48,1.405),(-31.50,147.88,.523)):
            cyl('te-gasket',x,y,z+.019,.093,.038,12)
            cyl('te-wire',x,y,z+.114,.051,.194,12)
            cyl('te-wire',x,y,z+h*.5,.014,h,9)
            cyl('te-clay',x,y,z+h*.626,.023,.43*h,10,detail=1)
            cyl('te-frame',x,y,z+h,.019,.048,8,detail=1)
        cyl('te-gasket',-37.98,140.59,z+.023,.164,.046,16)
        cyl('te-gasket',-37.98,140.59,z+.235,.087,.428,12)
        cyl('te-wire',-37.98,140.59,z+1.024,.060,2.048,12)
        cyl('te-gasket',-37.98,140.59,z+2.047,.066,.031,12,detail=1)
    # Slender edge lights on opaque spans. Nothing crosses an open slot.
    for y in lin(20.338,157.622,20):
        for x in (-29.193,_outer(level,y)-.689):
            if x<INNER_X and any(a-.7<y<b+.7 for a,b in holes):continue
            inst('te-hall-light',x,y,z-SL,pi/2,detail=1)
    for a,b in _long_strip(17.084,160.811,holes):
        _span('concrete',-28.809,a,z-.626,-28.433,b,z-.30)
    for a,b,x in _terrace_spans(level,17.084,160.811):
        xx=x-(.638 if level==2 else 1.014)
        _span('concrete',xx-.188,a,z-.626,xx+.188,b,z-.30)
    if level==2:
        for y in lin(23.166,155.281,17):
            west=_outer(level,y)
            intervals=[(-29.827,west-.153)]
            if any(a<y<b for a,b in holes):intervals=[(_inner(y)+.086,west-.153)]
            for a,b in intervals:box('te-bead',(a+b)/2,y,z+.002,b-a,.018,.004,detail=1)
        for y in (26.236,61.080,110.104,148.443):
            inst('te-vault',_outer(level,y)-.741,y,z+.023,detail=2)

def _court_gallery(level,z,finish,yc,a,b):
    # The well is open all the way to the low planted bed. The projecting
    # floors abut the existing through gallery at x=-30, without a step.
    u,v=WELL_X
    lo,hi=yc-HALF_WELL,yc+HALF_WELL
    for xl,yl,xr,yr in ((COURT_X,a,-30.,lo),(COURT_X,hi,-30.,b),
                        (COURT_X,lo,u,hi),(v,lo,-30.,hi)):
        _floor(xl,yl,xr,yr,z,finish,SL,'concrete')
    # Perimeter rails meet the two existing returns along the longitudinal walk.
    _guard(COURT_X+.063,a+.059,COURT_X+.063,b-.059,z+.042)
    _span('chalk',COURT_X-.003,a,z-.517,COURT_X+.127,b,z+.063)
    for yy in (a+.059,b-.059):
        _guard(COURT_X+.063,yy,-29.927,yy,z+.042)
        _span('chalk',COURT_X+.119,yy-.059,z-.517,-29.994,yy+.059,z+.062)
    # A low, broad, light-coloured curb is visible from above. Its thin
    # upper handrail follows the adjoining accessible gallery.
    corners=((u-.074,lo-.074),(v+.074,lo-.074),
             (v+.074,hi+.074),(u-.074,hi+.074))
    for (x0,y0),(x1,y1) in zip(corners,corners[1:]+corners[:1]):
        d=hypot(x1-x0,y1-y0)
        with at(x0,y0,z,atan2(y1-y0,x1-x0)):
            box('chalk',d/2,0,-.014,d,.145,1.006,solid=True)
            box('te-sill',d/2,0,.503,d+.022,.187,.038,bevel=.004,detail=1)
            box('te-band',d/2,-.076,.045,d,.011,.082,detail=1)
            rail((0,0,.520),(d,0,.520),.650,step=.121,r=.009)
    # Cross-beams stop at the raised frame. Stocky piers flank the
    # route towards the court, with the centre passage kept entirely open.
    ys=(a+1.097,lo-.246,hi+.246,b-.622)
    for yy in ys:
        _span('concrete',COURT_X+.15,yy-.159,z-.608,-30.,yy+.159,z-.300)
        _pier(COURT_X+.584,yy,H-SL,z-H)
    for xx in (COURT_X+.584,u-.227,v+.227):
        y0,y1=(a+.138,b-.138) if xx<u-.3 else (lo-.223,hi+.223)
        _span('concrete',xx-.15,y0,z-.578,xx+.15,y1,z-.300)
    for yy in (a+3.67,b-4.11):
        for xx in (-38.96,-32.88):
            inst('te-hall-light',xx,yy,z-SL,pi/2,detail=1)
        light(-35.864,yy,z-.683,55,'#fff6e5',3.212,sy=2.341)
    for yy in (lo+.632,hi-.632):
        inst('te-hall-light',-39.42,yy,z-SL,pi/2,detail=1)
    if level==2:
        # Small dark roof fittings form a line alongside the kerb in the
        # original image. Their specific use is indistinct.
        for dy in (-8.38,-3.91,.56,5.03,9.50):
            xx=-31.901;yy=yc+dy
            cyl('te-frame',xx,yy,z+.020,.133,.040,12,detail=1)
            cyl('te-gasket',xx,yy,z+.072,.109,.080,12)
            cyl('te-wire',xx,yy,z+.249,.054,.298,12,solid=True)
            cyl('te-grille',xx,yy,z+.392,.070,.030,12,detail=1)
            cyl('te-gasket',xx,yy,z+.406,.047,.007,12,detail=2)
        for yy in (a+.815,lo-1.307,hi+1.307,b-1.190):
            box('te-bead',(COURT_X-30)/2,yy,z+.002,-30-COURT_X-.289,.014,.004,detail=1)


def _light_garden(y):
    # Low stone edge and a recessed courtyard directly under each square opening.
    x=sum(WELL_X)/2
    _span('dirt',x-1.892,y-2.491,.004,x+1.892,y+2.491,.123)
    for s in (-1,1):
        box('te-sill',x+1.938*s,y,.101,.116,5.076,.202,bevel=.008,detail=1)
        box('te-sill',x,y+2.486*s,.101,3.749,.116,.202,bevel=.008,detail=1)
    box('collision',x,y,.177,3.973,5.124,.354,solid=True)
    for i in range(3):
        xx=x-1.181+i*1.181
        for j in range(4):
            yy=y-1.823+j*1.214
            inst('te-planter',xx+.119*sin(i+2*j),yy+.090*cos(j+2*i),.123,i+j,
                 scale=1.226+.426*cos(i*1.8+j*1.372),detail=1)


def _front_walk(z):
    # The first low roof turns out in front of the taller wing. Its visible
    # corner is at about (-34,13.34) in the two oblique photographs.
    # The far end and the unobstructed ground passage are interpolated.
    l,r=-103.60,-34.006
    front,back=13.739,18.317
    turn=-37.912
    for x0,y0,x1,y1 in ((l,front,r,17.),(-99.,17.,turn,back),
                        (turn,17.,-30.,21.55)):
        _floor(x0,y0,x1,y1,z,'te-terrace',SL,'concrete')
    for xa,ya,xb,yb in ((-110.93,17.07,l+.072,17.07),
                      (l+.072,17.07,l+.072,front+.072),
                      (l+.072,front+.072,r-.072,front+.072),
                      (r-.072,front+.072,r-.072,17.07),
                      (r-.072,17.07,-28.796,17.07),
                      (-19.064,17.07,-15.07,17.07)):
        _guard(xa,ya,xb,yb,z+.042)
    _gallery_channel(l,front,z,0,r-l)
    _span('chalk',l,front,z-.676,r,front+.133,z+.069)
    _span('te-sill',l,front-.013,z+.069,r,front+.154,z+.087,d=1)
    for x in (l+.069,r-.069):
        _span('chalk',x-.069,front-.39,z-.675,x+.069,17.016,z+.066)
        _span('te-sill',x-.083,front-.39,z+.066,x+.084,17.016,z+.091,d=1)
    inner=back-.058
    _guard(-99.071,inner,turn+.061,inner,z+.042)
    _guard(turn+.061,inner,turn+.061,21.54,z+.042)
    _guard(turn+.061,21.54,-30.02,21.54,z+.042)
    _span('chalk',-99,back-.116,z-.462,turn,back,z+.057)
    _span('chalk',turn,back-.116,z-.462,turn+.122,21.55,z+.057)
    _span('chalk',turn+.122,21.509,z-.462,-30,21.599,z+.057)
    # One row of round columns. A short tapered return under the near
    # corner is visible in both the completed school and construction views.
    beam_y=14.358
    _span('concrete',l,beam_y-.186,z-.641,r,beam_y+.186,z-.30)
    _span('concrete',turn,18.717,z-.586,-30,19.089,z-.30)
    _span('concrete',r-.535,beam_y+.186,z-.634,r-.133,19.041,z-.30)
    for x in lin(-97.406,-38.991,8):
        _pier(x,beam_y,H-SL+FLOOR,-FLOOR)
        _span('concrete',x-.172,beam_y+.186,z-.528,x+.172,back-.037,z-.30)
        inst('te-hall-light',x+1.72,16.264,z-SL,pi/2,detail=1)
        if x<-39.0:
            box('te-bead',x,15.995,z+.0015,.017,4.238,.003,detail=1)
    _pier(-34.361,17.524,H-SL)
    _pier(-31.639,18.906,H-SL)
    for x in (-90.46,-65.68,-40.817):
        light(x,16.392,z-.612,55,'#fff6e5',4.872,sy=2.141)
    pts=[(-38.833,1.974),(-34.121,3.548),(-34.121,3.890),(-38.833,3.890)]
    mesh('chalk',[(x,dy,h) for dy in (13.967,14.693) for x,h in pts],
         [(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)])
    beam('te-band',(-38.833,14.327,1.966),(-34.121,14.327,3.54),.753,.033,detail=1)
    _span('te-band',-34.415,14.237,z-.756,-34.261,17.533,z-.610)


def _side_wings():
    # Every transverse bridge connects to the two continuous Y-running wings.
    # Slab and guard gaps at x=-15 line up with the shared main-campus module.
    joins=[(y-4.240,y-.794) for y in ROW_Y]
    for level in range(3):
        z=level*H
        part('教学组团 · '+('连廊首层','二层环廊','三层露台')[level])
        if level==0:
            _floor(-111,17,-15,161,0,'te-terrace',.192,'plinth')
            for yc in WELL_CENTRES:
                _light_garden(yc)
            for y in (56.5,105.5):
                # Linear stone inlays echo the larger on-axis paving.
                for offset in (-2.04,2.04):
                    box('te-sill',-64.5,y+offset,.003,67.173,.163,.006,detail=1)
                for x in (-67.06,-61.94):
                    box('te-sill',x,y,.003,.168,29.604,.006,detail=1)
                for x in (-96.806,-32.194):
                    for yy in lin(y-13.891,y+13.891,6):
                        box('te-frame',x,yy,.004,.133,.911,.008,detail=1)
                        inst('te-vault',x,yy,.015,detail=2)
            for x in (-109.726,-100.253,-28.621,-16.014):
                for y in (18.779,27.061,36.766,43.700,56.501,69.534,76.655,
                          85.338,92.401,105.501,118.506,125.529,134.687,142.241,
                          152.410,159.46):
                    # At the north tip the beams bear on the enclosed foyer.
                    # In the front photograph the lower deck cantilevers over
                    # the full length of the school values panel.
                    if x==-16.014 and y==18.779:continue
                    xx=_inner(y)+.58 if x==-28.621 and any(a<y<b for a,b in _deck_notches()) else x
                    _pier(xx,y,H-SL,round=x in (-100.253,-28.621))
                    _pier(_outer(2,y)-.638 if x==-16.014 else xx,y,H-SL,H,
                          round=x in (-100.253,-28.621))
            for x in lin(-97.406,-31.639,9):
                for y in (148.416,159.788):
                    _pier(x,y,H-SL,round=y!=159.788)
                    _pier(x,y,H-SL,H,round=False)
            # Narrow one-step edge with the bridge road kept at Z=0.
            for y in ROW_Y:
                for s in (-1,1):
                    box('te-sill',-14.944,y+s*4.87,-.081,.108,.155,.169,detail=1)
                _span('stair',-15,y-4.844,-.180,-14.621,y+4.844,-.090,True)
                _span('plinth',-14.717,y-4.844,-.089,-14.689,y+4.844,-.085,d=1)
        if level in (1,2):
            finish='te-terrace' if level==2 else 'terrazzo'
            _floor(-111,17,-99,161,z,finish,SL,'concrete')
            _west_deck(level)
            west=DECK_W if level==2 else -15
            _floor(-99,REAR_COURT,REAR_STEP,161,z,finish,SL,'concrete')
            _floor(REAR_STEP,REAR_Y,-30,161,z,finish,SL,'concrete')
            if level==1:_front_walk(z)
            # Outer guards. Rounded end posts at rail intersections.
            _guard(-110.93,17.07,-110.93,160.93,z+.042)
            _guard(-110.93,160.93,_outer(level,160.93)-.07,160.93,z+.042)
            if level==2:
                _guard(-110.93,17.07,-99.07,17.07,z+.042)
                _guard(-31.024,17.07,west-.07,17.07,z+.042)
            for x0,x1,y in ((-99,REAR_STEP,REAR_COURT),(REAR_STEP,-30,REAR_Y)):
                _guard(x0+.031,y+.039,x1+.031,y+.039,z+.042)
                _span('chalk',x0,y-.047,z-.485,x1,y+.065,z+.058)
            _guard(REAR_STEP+.031,REAR_Y+.031,REAR_STEP+.031,REAR_COURT+.031,z+.042)
            _span('chalk',REAR_STEP-.036,REAR_Y,z-.485,REAR_STEP+.082,REAR_COURT,z+.058)
            for a,b in _long_strip(18.259 if level==1 else 17.075,REAR_COURT,joins):
                _guard(-99.071,a,-99.071,b,z+.042)
                _span('chalk',-99.142,a,z-.515,-99.000,b,z+.061)
            for a,b in ([(-111,-103.60),(-34.006,-15)] if level==1 else [(-111,-99),(-31.094,west)]):
                _span('chalk',a,16.902,z-.533,b,17.101,z+.052)
                _span('te-sill',a,16.887,z+.052,b,17.121,z+.076,d=1)
            _span('chalk',-111,160.911,z-.528,_outer(level,160.91),161.111,z+.054)
            _span('chalk',-111.066,17,z-.528,-110.899,161,z+.054)
            for x in (-109.726,-100.253):
                _span('concrete',x-.188,17.084,z-.626,x+.188,160.811,z-.30)
            for y in (REAR_Y+.732,148.416,159.788):
                _span('concrete',REAR_STEP if y<REAR_COURT else -109.726,y-.186,z-.621,
                      _outer(level,y)-1.014,y+.186,z-.30)
            for y in (18.572,27.107,36.805,43.712,56.501,69.530,76.663,
                      85.307,92.401,105.501,118.572,125.524,134.698,142.278,
                      152.421,159.520):
                a=_inner(y) if any(c<y<d for c,d in _deck_notches()) else -30
                _span('concrete',-111,y-.153,z-.575,-99,y+.153,z-.296)
                _span('concrete',a,y-.153,z-.575,_outer(level,y),y+.153,z-.296)
            for y in lin(20.338,157.622,20):
                for x in (-110.489,-99.563):
                    inst('te-hall-light',x,y,z-SL,pi/2,detail=1)
            for y in ROW_Y:
                light(-22.50,y,z-.649,91,'#fff6e5',3.342,sy=2.293)
                light(-105.33,y,z-.649,74,'#fff6e5',3.342,sy=2.293)
            # Deck expansion joints and downpipes.
            for y in (43.378,92.367,141.374):
                for x in (-109.412,-29.811,_outer(2,y)-.313):
                    cyl('te-grille',x,y,z-H*.5-.15,.059,H-SL,10,detail=1)
                    for off in (.342,2.595):
                        cyl('steel',x,y,z-H+off,.065,.046,10,detail=2)
            if level==2:
                for x0,x1 in ((-110.876,-99.124),):
                    for y in lin(23.166,155.281,17):
                        box('te-bead',(x1+x0)*.5,y,z+.002,x1-x0,.018,.004,detail=1)
                    for y in (26.23,60.225,110.384,148.443):
                        inst('te-vault',x1-.405,y,z+.023,detail=2)
        if level<2:
            with at(0,0,z):
                _skirt_rooms(level)
    part('教学组团 · 办学理念墙与木牌')
    _school_signs()
    _entry_badges()

def _skirt_rooms(level):
    # Covered galleries share two open cores at every stair pair.
    if level==0:
        with at(-22.379,21.973,0,pi/2):
            _gallery_room(9.098,9.434,2,front=False,blank_end=True)
    else:
        # Gate view, street-facing wall approximately x=-28.7 to -19.1.
        with at(-23.920,21.185,0,pi/2):
            _gallery_room(8.013,9.592,1,front=False,blank_end=True,short=True,
                          front_windows=True)
    for kind,(x,d,a) in enumerate(((-23.524,8.703,pi/2),(-105.011,7.521,-pi/2))):
        bays=(((44.262,52.975),(60.012,68.922),(93.194,101.919),(109.021,117.962))
              if kind==0 else
              ((44.262,56.068),(56.925,68.922),(93.194,105.032),(105.970,117.962)))
        for i,(start,stop) in enumerate(bays+((142.953,151.826),(153.068,158.976))):
            # The southern upstairs rooms fit under the narrow roof.
            # Retain the ground-floor office, its doors and all its furnishings.
            xx,depth=(-25.446,5.738) if kind==0 and level==1 and i>=2 else (x,d)
            with at(xx,(start+stop)/2,0,a):
                theme=-1 if (kind,level,i)==(0,0,4) else (i+level+kind)%3  # classcard.py fits this office
                _gallery_room(stop-start,depth,theme,front=True,
                              blank_end=i<4,short=i==5)
    for k,x in enumerate((-90.007,-73.113,-55.951,-39.064)):
        with at(x,153.465,0,pi):
            _gallery_room(14.324,8.424,-1 if level==0 and k<3 else (k+level)%3,front=True,blank_end=True)
    for row,y in enumerate(ROW_Y):
        for x,a in ((-107.248,-pi*.5),(-21.763 if level else -23.103,pi*.5)):
            # Clear the bottom corner of the timber plaque by the return.
            dy=8.735 if row>0 and x>-30 else 8.381
            inst('te-postcase',x,y+dy,0,a,detail=1)
            inst('te-articles-'+str((row+1)%3),x,y+dy,0,a,detail=2)
            box('collision',x,y+dy,1.189,.252,3.141,2.378,solid=True)
            text3d(('阅读分享','校园活动','学习生活')[row],x+.153*sin(a),y+dy,2.143,
                   .915,.126,'te-paper',a,font='bold',detail=2)
        for x in (-105.134,-22.881):
            inst('te-seatwall',x,y-5.081,0,pi,detail=1)
            box('collision',x,y-5.081,.221,2.569,.511,.442,solid=True)
            interact('seat',x,y-5.057,1.189)
    for y in (34.486,82.487,132.349):
        inst('te-binpair',-17.645,y+2.250,0,pi*.5,detail=1)
        box('collision',-17.645,y+2.250,.374,.368,.748,.748,solid=True)

def _views():
    view('purpose','办学理念墙',(-10.426,21.973,1.692),(-17.528,21.973,2.051),
         fov=70.1,area='求真楼入口',note='校名下方的办学宗旨、办学理念和管理理念依照正面照片重绘。云纹、书页和星形取自墙上的装饰。')
    # Approximate pinhole fit to 22 hand-picked points on the school photograph.
    view('teach_match','教学楼 · 南侧实景视角',(-9.808,156.626,17.089),
         (-146.5,10.63,15.79),fov=75.096,area='连廊上空',mode='fly',
         note='从南侧看三栋教学楼，观察纵深方向上重复的窗带、挑檐与露台。机位按校方实景估计。')
    view('teach_bridge','教学楼 · 三层平台',(-19.55,64.81,8.58+1.62),
         (-58.138,38.649,13.432),fov=77,area='求真楼与向善楼之间',
         note='架空圆柱、连续窗带、窗侧百叶和金属栏杆均参考校方实景。')
    view('teach_terrace','三层露台 · 课间',(-22.081,30.321,8.58+1.62),
         (-30.963,26.651,12.101),fov=82,area='求真楼',
         note='蓝底楼号、折返梯和走台接在同一组横向和纵向连廊上。')
    view('teach_ground','求真楼 · 入口',(-8.184,26.234,1.62),
         (-28.841,35.896,5.761),fov=84,area='教学区',
         note='首层可以穿行，西侧上方两条连廊接入校园主轴。')
    view('teach_court','向善楼 · 庭院',(-70.218,106.589,1.80),
         (-52.604,88.029,10.587),fov=78,area='向善楼与臻美楼之间',
         note='教学楼南立面按横向窗带和深挑檐复原。院内绿化根据公开资料估计。')
    view('teach_oblique','三栋教学楼',(-2.772,179.15,24.419),
         (-57.604,90.157,8.795),fov=62,area='教学区上空',mode='fly',
         note='从南侧回看臻美、向善、求真三栋教学楼，左前方接校园中轴。')

def build():
    R.seed(3187)
    _palette()
    _chair_and_desk()
    _books()
    _teaching_wall_props()
    _school_art()
    _fenestration()
    _outdoor_components()
    _wing_components()
    with at(0,0,FLOOR):_side_wings()
    for row in range(3):_building(row)
    _preparation_room()
    _views()

if __name__=='__main__':
    build()
    report()

