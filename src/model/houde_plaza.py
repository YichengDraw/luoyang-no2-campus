"""Houde entrance plaza. Dimensions in metres estimated from the oblique photo.
White stone engraving is inferred from CF2023-031, not a transcription.
"""
from geom import *
from pathlib import Path

def plate(profile,front,back,face,side,chamfer=.004,detail=0):
    """Extrude the traced outlines, including counters. A separate lip catches sunlight."""
    outline,stops,triangles=profile
    n=len(outline)
    rim=[];inset=[];i0=0
    for stop in stops:
        for i in range(i0,stop):
            h=i-1 if i>i0 else stop-1
            j=i+1 if i+1<stop else i0
            rim.append((i,j))
            x,z=outline[i]
            a,b=x-outline[h][0],z-outline[h][1]
            c,d=outline[j][0]-x,outline[j][1]-z
            u,v=hypot(a,b),hypot(c,d)
            # Left of each contour points into the metal, even around a hole.
            dx,dz=-b/u-d/v,a/u+c/v
            f=min(chamfer,.24*u,.24*v)/max(.75,hypot(dx,dz))
            inset.append((x+dx*f,z+dz*f))
        i0=stop
    vertices=[(x,y,z) for ring,y in ((inset,front),(outline,front+chamfer),(outline,back)) for x,z in ring]
    mesh(face,vertices[:2*n],triangles+[(i,i+n,j+n,j) for i,j in rim],detail=detail)
    mesh(side,vertices[n:],[(i,i+n,j+n,j) for i,j in rim]+[(k+n,j+n,i+n) for i,j,k in triangles],detail=detail)

def cloud(x,y,z,r,bands):
    """Raised concentric silver strips on a recessed metal disc."""
    cyl('hdGroove',x,y+.045,z,r,.090,48,rx=pi/2)
    verts=[];faces=[]
    for i in range(bands):
        radius=r*(1-i/bands)
        # Chamfered crown and two short sidewalls.
        for a in lin(0,2*pi,49):
            for dr,dy in [(0,.002),(.003,-.015),(.033,-.017),(.036,.002)]:
                v=radius-dr
                verts.append((x+v*cos(a),y+dy,z+v*sin(a)))
        for k in range(len(verts)-196,len(verts)-4,4):
            for j in range(k,k+3):faces.append((j,j+4,j+5,j+1))
    mesh('hdSilver',verts,faces,detail=1)
    cyl('hdSilver',x,y-.009,z,.025,.018,16,rx=pi/2,detail=1)

def star(x,z,r):
    ring=[]
    for j in range(10):
        t=pi/2+pi*j/5
        q=r if j%2==0 else .405*r
        ring.append((x+q*cos(t),z+q*sin(t)))
    vertices=[(x,-.092,z)]+[(u,y,v) for y in (-.064,-.027) for u,v in ring]
    faces=[]
    for i in range(1,11):
        j=i%10+1
        faces.extend([(0,i,j),(i,i+10,j+10,j)])
    mesh('hdFoil',vertices,faces,detail=1)

def panel():
    # The plinth flares subtly at floor level.
    levels=((.000,2.943,.307),(.017,2.950,.308),(.491,2.916,.290),(.503,2.905,.280))
    verts=[(i*x,j*y,z) for z,x,y in levels for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
    faces=[(0,3,2,1),(12,13,14,15)]
    for k in (0,4,8):
        for i in range(4):
            a,b=k+i,k+(i+1)%4
            faces.append((a,b,b+4,a+4))
    mesh('hdGranite',verts,faces)
    box('collision',0,0,.2515,5.9,.616,.503,solid=True)
    outlines=json.loads(Path(__file__).with_name('houde-outline.json').read_text(encoding='utf-8'))
    # Relief heights follow the thickness visible along the right edges.
    plate(outlines['上折'],-.063,.061,'hdRed','hdShade',.008)
    plate(outlines['卷边'],-.009,.078,'hdRed','hdShade',.007)
    plate(outlines['飘带'],-.033,.054,'hdRed','hdShade',.006)
    plate(outlines['折影'],-.071,-.005,'hdShade','hdShade')
    for k in '徽永远跟党走':
        plate(outlines[k],-.174,-.027,'hdFoil','hdReturn',.005)
    for args in [(-1.91,.122,1.686,.329,5),(-1.34,.126,1.77,.324,5),
                 (1.60,.072,.652,.328,5),(2.168,.10,.744,.32,5),(2.596,.067,.654,.281,4)]:
        cloud(*args)
    for args in [(1.749,.844,.044),(1.872,.781,.059),(2.037,.721,.076),(2.229,.688,.095),(2.466,.641,.113)]:
        star(*args)
    # Concealed mounts tie the openwork to the continuous folded sheet.
    for x,z in ((-1.90,1.68),(-1.34,1.76),(1.61,.682),(2.16,.751),(2.59,.639)):
        rod('hdGroove',(x,.032,z),(x,.156,z),.057,n=12,detail=1)
    for x,ln,h in ((-1.425,2.681,1.53),(.56,1.27,1.33),(1.711,1.03,1.20),(2.522,.58,.535)):
        box('collision',x,.002,.503+h/2,ln,.416,h,solid=True)

def pages():
    """Two shallow waves cut from limestone, with the rise carried by the stone below."""
    w,d=1.522,1.985
    slope=.546/d
    def smooth(t):
        v=max(0.,min(1.,t))
        return v*v*(3-2*v)
    def height(t,s):
        if s<0:
            return .477+.125*smooth((t/.226)**.59)-.194*smooth((t-.18)/.82)
        # Leave the centre field flat for the incised lettering.
        return .477+.101*smooth((t/.205)**.57)-.173*smooth((t-.739)/.261)
    for s in (-1,1):
        def layer(mat,b0,b1,front,rear,limit):
            vertices=[];faces=[];caps=[];tops=[]
            segments=50
            for t in lin(.0019,limit,segments+1):
                x=s*w*t
                for y,dz in ((front,b0),(rear,b0),(rear,b1),(front,b1)):
                    vertices.append((x,y,height(t,s)+slope*y+dz if dz is not None else .0))
                caps.extend(vertices[-2:])
            for i in range(segments):
                for a in (0,1,3):
                    j,k=i*4+a,i*4+(a+1)%4
                    faces.append((j,k,k+4,j+4))
                j=i*2
                tops.append((j,j+1,j+3,j+2))
            q=segments*4
            faces.extend([(3,2,1,0),(q,q+1,q+2,q+3)])
            if s<0:
                faces=[f[::-1] for f in faces]
                tops=[f[::-1] for f in tops]
            mesh(mat,vertices,faces)
            mesh(mat,caps,tops,smooth=True)
        layer('hdStone',None,-.150,.033,d-.024,.989)
        layer('hdSeam',-.151,-.129,.027,d-.026,.988)
        layer('hdPageEdge',-.130,-.102,.011,d-.011,.997)
        layer('hdIvory',-.104,0,0,d,1)
    # Shadowed spine separates the carved halves.
    beam('hdSeam',(0,.006,.461),(0,d-.006,1.004),.008,.024,detail=1)
    # Approximate the observed rows. Only the subject is inferred from CF2023-031.
    def inscription(s,x,y,w,h):
        text3d(s,x,y,.578+slope*y+.001,w,h,'hdInk',font='kai',detail=2,
               depth=.002,rx=math.atan(slope)-pi/2)
    inscription('社会主义核心价值观',.725,1.664,.791,.094)
    for i,t in enumerate(('富强民主','文明和谐','自由平等','公正法治','爱国敬业','诚信友善')):
        for s in (0,1):inscription(t[s*2:s*2+2],.524+s*.405,1.422-i*.216,.233,.106)
    # Two low colliders keep the walking surface and the stone separate.
    box('collision',0,d/2,.173,3.015,d-.025,.346,solid=True)
    beam('collision',(0,.012,.267),(0,d-.026,.800),3.035,.423,solid=True)

def bench():
    box('hdStone',0,0,.178,2.21,.584,.356,bevel=.014,solid=True)
    box('hdSeam',0,0,.358,2.18,.56,.012,detail=1)
    box('hdGranite',0,0,.413,2.32,.69,.104,bevel=.014,solid=True)
    interact('seat',0,.049,1.18)

def avenue_tree(x,y,h,kind,angle,span,*,lean=.019,depth=None,rx=.648,ry=.648,wrap=False):
    # The window-side row has less depth. Its trees stand in paved wells,
    # separately from the two original foreground rows in garden.shade.
    S.setdefault('flora',[]).append([kind,x,y,.026,h,angle,lean,span,0,depth or span])
    cyl('collision',x,y,1.72,.132,3.42,solid=True)
    box('dirt',x,y,.014,rx*2,ry*2,.023,detail=1)
    for side in (-1,1):
        box('granite',x+side*(rx+.044),y,.031,.088,2*ry+.176,.058,bevel=.005,detail=1)
        box('granite',x,y+side*(ry+.044),.031,2*rx,.088,.058,bevel=.005,detail=1)
    if wrap:
        def pt(z):
            # Match the inclination used by both the foliage renderer and Cycles.
            dx=-sin(lean)*cos(.63*lean);dy=-sin(.63*lean)
            return x+z*(cos(angle)*dx-sin(angle)*dy),y+z*(cos(angle)*dy+sin(angle)*dx),z
        rod('hdBurlap',pt(.092),pt(1.717),.161,14,r2=.139,detail=1)
        for z in (.313,.926,1.549):
            rod('hdWrap',pt(z),pt(z+.045),.164-.011*z,14,detail=2)

def planter():
    # The leftmost white tapered bowl has a flat lip and a red understory.
    with at(7.974,16.067,.008):
        cyl('hdSeam',0,0,.022,.580,.044,48,bevel=.006)
        cyl('hdIvory',0,0,.671,.625,1.304,64,r2=.731,bevel=.012,solid=True)
        cyl('hdIvory',0,0,1.340,.736,.061,64,r2=.742,bevel=.010)
        cyl('hdShale',0,0,1.373,.696,.010,56)
    plants=S.setdefault('flora',[])
    plants.append(['sap',8.01,16.034,1.368,4.605,1.008,-.043,1.094,0])
    for i in range(10):
        a=i*pi*.2
        plants.append(['red',7.974+.486*cos(a),16.067+.486*sin(a),1.371,.196+.041*sin(3*a),a,.059,.83,1])
    cyl('collision',8.01,16.034,2.01,.104,1.54,solid=True)

def stair_notice():
    # The tiny lines in the photograph are illegible. Use an illustrative
    # two-line reminder, with the metal base and the tilt seen from the plaza.
    with at(13.552,27.495,.007,-.295):
        box('hdTrim',0,0,.038,.633,.363,.066,bevel=.015,solid=True)
        box('collision',0,0,.472,.586,.178,.894,solid=True)
        angle=-.136
        def tile(m,z,dy,w,d,h):
            v=z-.522
            box(m,0,-v*sin(angle)+dy,.522+v*cos(angle),w,d,h,rx=angle,bevel=.002)
        tile('hdTrim',.522,0,.585,.063,.878)
        tile('hdPaper',.523,-.036,.524,.014,.810)
        for z,t in ((.653,'轻声'),(.413,'慢行')):
            v=z-.522
            text3d(t,0,-v*sin(angle)-.046,.522+v*cos(angle),.369,.156,'hdVermilion',rx=angle,font='bold',depth=.003)
        for x in (-.256,.256):
            box('hdTrim',x,0,.116,.055,.08,.109,detail=1)
            cyl('hdSilver',x,-.015,.905,.009,.025,10,rx=pi/2,detail=2)

def sketch(x,z,kind):
    # Small original architectural studies for the mobile exhibit.
    def paper(mat,x1,z1,w,h,layer=0):
        box(mat,x+x1,-.021-.0013*layer,z+z1,w,.0011,h,detail=2)
    paper(('hdSky','hdSkyWarm','hdSkyPale')[kind],0,0,.414,.265)
    paper('hdPond',0,-.105,.414,.055,1)
    if kind==0:
        for i in range(2):
            paper('hdGallery',-.123+.216*i,-.020,.031,.148,2)
        paper('hdGallery',0,.051,.378,.042,3)
        paper('hdPaper',-.01,.067,.373,.034,4)
        paper('hdTrim',-.024,-.024,.214,.034,3)
    elif kind==1:
        for t in (-.130,.005,.137):
            paper('hdGallery',t,.006,.099,.183,2)
        for h in (-.067,.020):
            paper('hdPaper',0,h,.409,.053,3)
            paper('hdTrim',0,h+.028,.404,.011,4)
    else:
        for t in range(3):
            x1=-.105+.074*t
            paper('hdGallery',x1,-.015,.086,.102+t*.021,2)
            for k in (-.023,0,.023):
                paper('hdPaper',x1+k,-.015,.009,.083+t*.02,3+t)
        paper('hdTrim',.024,-.068,.278,.016,6)

def easels():
    # Three folding tripods, a white border and a grid of blue studies.
    with at(12.465,40.826,0,-1.112):
        for j,name in enumerate(('北门','连桥','教学楼')):
            with at((j-1)*1.091,0,0):
                for x in (-.463,.463):
                    beam('hdSilver',(x,-.184,.014),(x,0,1.281),.027,.029,detail=1)
                    beam('hdSilver',(x,.311,.014),(x,0,1.281),.027,.029,detail=1)
                    beam('hdTrim',(x,-.148,.234),(x,.265,.234),.017,.016,detail=1)
                    for y in (-.184,.311):
                        cyl('hdTrim',x,y,.025,.023,.046,8,detail=1)
                box('hdSilver',0,.00,.751,1.033,.028,.921,bevel=.005)
                box('hdPaper',0,-.016,.751,1.001,.005,.885)
                box('hdSky',0,-.022,1.113,.988,.003,.135,detail=1)
                text3d('校园速写  ·  '+name,0,-.027,1.113,.685,.073,'white',detail=2)
                for k,x in enumerate((-.228,.228)):
                    for r,z in enumerate((.566,.886)):
                        sketch(x,z,(j+k+r)%3)
                box('hdGallery',0,-.022,.357,.981,.004,.053,detail=1)
                box('collision',0,.034,.619,1.03,.460,1.238,solid=True)

def notice_case():
    # A shallow glazed display along the column line leaves the gallery clear.
    with at(14.871,53.488,0,-pi/2):
        box('hdTrim',0,.047,1.32,4.215,.211,2.247,bevel=.023)
        box('hdPaper',0,-.066,1.34,3.982,.037,2.035)
        box('hdGallery',0,-.091,2.164,3.985,.033,.344)
        text3d('校  园  剪  影',0,-.116,2.171,1.324,.181,'white',font='serif',detail=1)
        for x in (-2.089,2.089):
            box('hdTrim',x,.025,1.25,.112,.278,2.49,bevel=.007)
            box('hdSilver',x,.024,.103,.154,.334,.206,bevel=.009,detail=1)
        for j,name in enumerate(('厚德','求真','向善','臻美')):
            with at((j-1.5)*.99,-.090,0):
                box('hdSkyPale',0,-.003,1.182,.893,.005,1.472,detail=1)
                box('hdGallery',0,-.012,1.179,.701,.006,.755,detail=1)
                text3d(name,0,-.021,1.182,.468,.214,'hdPaper',font='serif',detail=1)
                box('blueglass',0,-.051,1.297,.96,.018,1.938)
        for x in lin(-1.98,1.98,5):box('hdSilver',x,-.143,1.348,.031,.057,1.981,detail=1)
        box('hdTrim',0,-.021,2.535,4.422,.457,.151,bevel=.011)
        box('hdSilver',0,-.248,2.509,4.418,.03,.045,detail=1)
        box('collision',0,-.014,1.318,4.295,.345,2.595,solid=True)

def forecourt_details():
    mat('hdBurlap','244946',.86,kind='textile',scale=.33)
    mat('hdWrap','2A3834',.65,kind='rubber')
    mat('hdShale','443D32',.89,kind='dirt',scale=.79)
    mat('hdTrim','3B4145',.43,.28,kind='metal')
    mat('hdGallery','36617D',.57)
    mat('hdVermilion','A63D38',.52)
    mat('hdPaper','F1EEE6',.73)
    mat('hdSky','799DB7',.62)
    mat('hdSkyWarm','92A8BA',.66)
    mat('hdSkyPale','A1BECF',.63)
    mat('hdPond','536D60',.54)
    planter()
    # The young trees in the high-angle gate photo follow three lines.
    # The near photograph also shows the first three trunk positions.
    avenue_tree(20.866,18.831,7.142,'ash',.0,1.482,lean=.147,depth=.445,rx=.435,ry=.516,wrap=True)
    avenue_tree(21.593,14.611,6.976,'crown',1.948,1.418,lean=-.019,wrap=True)
    avenue_tree(22.528,10.361,6.967,'ash',-.806,1.110,lean=-.104,wrap=True)
    for i,x in enumerate((27.876,35.556,43.682,51.782,59.777,67.820)):
        avenue_tree(x,18.142,5.845+.462*cos(i*1.76),'sap' if i%2 else 'ash',.0,1.086,
                    lean=.035+.018*sin(i*1.642),depth=.721,ry=.543,wrap=True)
    stair_notice()
    easels()
    notice_case()

def build():
    mat('hdGranite','adaeac',.52,.035,kind='stone',scale=1.6)
    mat('hdStone','c0bcb3',.67,0,kind='stone',scale=1.24)
    mat('hdPageEdge','d1cec7',.65,0,kind='stone',scale=1.15)
    mat('hdSeam','847e74',.78,0,kind='stone',scale=1.28)
    mat('hdIvory','eee9df',.49,0,kind='stone',scale=1.42)
    mat('hdInk','8c483b',.72,0,kind='stone')
    mat('hdRed','911c31',.39,.31,kind='metal')
    mat('hdShade','661323',.41,.25,kind='metal')
    mat('hdFoil','e9a330',.31,.62,kind='steel')
    mat('hdReturn','bd711a',.37,.54,kind='steel')
    mat('hdSilver','e1e2dd',.32,.46,kind='steel')
    mat('hdGroove','777670',.47,.37,kind='metal')
    with at(19.704,12.107,0,-pi/2):panel()
    with at(18.314,17.414,0,-pi/2):pages()
    with at(20.52,10.298,0,-pi/2):bench()
    forecourt_details()
    view('houde_plaza','厚德楼前',(12.58,11.12,1.62),(19.62,13.67,1.16),fov=73,area='厚德楼',
         note='红金字、石书与银色卷纹按公开实拍建模。石书刻字根据采购公告推测。立牌和展板文字为示意。')
