"""Luoyang No. 2 High, north resource complex.

Measurements follow the campus diagram and the north-east oblique campus photo.
The museum's entrance, satellite room and two-storey gallery use the Luoyang
Teacher Development Centre photos dated 2026-03-17 and the 2024-05 school visit.
Room layouts in the remaining wings are architectural interpretations.
"""
from geom import *
import furnishings
import club_activity
import recital

Z = .18
H = 4.20
T = .26
G = H - T
F = [Z + k*H for k in range(4)]
M = Z + .60                  # museum floor on its four-riser podium
R = pi/2
SEE = '室内位置与尺度按照片和建筑体量估计。'
def materials():
    for name, rgb, rough, metal, kind, scale in [
        ('rcPorcelain','e6e6df',.37,0,'tile',2.4),
        ('rcRosestone','b68e86',.38,0,'terrazzo',1.8),
        ('rcStone','a39d90',.65,0,'stone',1.2),
        ('rcBluestone','747b80',.65,0,'stone',1.2),
        ('rcSpruce','105e49',.76,0,'plaster',2),
        ('hdFacadeReturn','2F6657',.747,0,'plaster',2.3),
        ('hdFacadeStone','C3B9A8',.716,0,'plaster',2.3),
        ('hdBlade','B6AC9A',.723,0,'plaster',2.15),
        ('hdCourse','B4ACA0',.717,.011,'concrete',1.93),
        ('hdLip','A7A9AC',.412,.375,'metal',1.1),
        ('hdReveal','55595B',.276,.47,'metal',.93),
        ('hdRib','A5A6A8',.48,.36,'metal',1.31),
        ('hdDark','373533',.62,.06,'stone',.58),
        ('hdBaseA','686766',.464,.044,'concrete',.79),
        ('hdBaseB','716C67',.446,.029,'concrete',.83),
        ('hdBaseC','635F5D',.489,.035,'concrete',.77),
        ('hdLetter','7D694B',.32,.64,'steel',.80),
        ('rcCasement','6f7779',.35,.35,'metal',.6),
        ('rcBaffle','a5a7a6',.50,.27,'metal',1.4),
        ('rcZn','9b9da1',.49,.3,'metal',2.8),
        ('rcCloud','c7cccc',.46,.12,'metal',2),
        ('rcWalnut','542a22',.39,0,'wood',2.4),
        ('rcBirch','ddbd89',.47,0,'wood',1.7),
        ('rcPodium','aa612f',.44,0,'wood',1.2),
        ('rcCherry','8c4b2b',.40,0,'wood',1.5),
        ('rcMaple','cba579',.40,0,'wood',2.7),
        ('rcFold','7c8583',.53,.08,'plain',.7),
        ('rcSmoke','a2b4be',.91,0,'textile',.55),
        ('rcDrape','798d9b',.94,0,'textile',.6),
        ('rcWater','477da5',.89,0,'textile',.55),
        ('rcLinen','cfbd9f',.93,0,'textile',.8),
        ('rcRedvelvet','791d2d',.92,0,'textile',.45),
        ('rcPanel','283f77',.29,.32,'metal',2),
        ('rcSolar','223062',.26,.44,'metal',2),
        ('rcFoil','be8b42',.28,.67,'metal',.5),
        ('rcEnamel','1b397b',.33,.06,'plain',1),
        ('rcSpace','101b39',.60,.12,'plain',1),
        ('rcAzure','497ea6',.73,0,'plaster',3),
        ('rcCeleste','7caece',.60,0,'plain',1.7),
        ('rcScreen','111824',.31,.14,'plain',2),
        ('rcPorch','dbd8ce',.75,0,'concrete',2),
        ('rcPale','d8dbd5',.67,0,'plaster',1.8),
        ('rcTuft','9c9d94',.97,0,'textile',1.4),
        ('rcOak','af8965',.57,0,'wood',1.5),
        ('rcSoft','2c3339',.48,0,'rubber',.4),
        ('rcPiano','15191c',.18,.21,'plain',1),
        ('rcPlinth','4d5558',.52,.09,'stone',.8),
        ('rcGlassline','86b5b8',.25,.25,'plain',1)
    ]:
        mat(name, rgb, rough, metal, kind=kind, scale=scale)
    for m,c,e in [('rcDay','faf6e6',2.0),('rcMoon','dde9ed',.85),('rcSignal','78c7f3',1.8),
                  ('rcLed','4866a1',.60),('rcSun','ffb35e',1.1),('rcGreen','2b955f',.48),
                  ('rcStar','cde1fe',1.40),('rcWhite','f7fcff',1.05)]:
        mat(m,c,.34,emit=e)
    mat('rcCase','e1f6fb',.035,.01,kind='glass',alpha=.035)
    mat('rcNameplate','b8ab8f',.42,.51,kind='steel')
    mat('rcGlobe','2479aa',.33,.09)
    mat('rcForum','093b91',.853,emit=.134)
    mat('rcForumInk','1666a9',.654,emit=.216)
    mat('rcRosewood','38151b',.438,kind='wood',scale=1.1)
    mat('rcMoulding','5d302a',.38,kind='wood',scale=.7)
    mat('rcHallDesk','939790',.57,kind='plain')
    mat('rcGrout','8f6b66',.62,.01)
    mat('rcBlackCloth','24252a',.79,kind='textile',scale=.32)
    mat('rcWeave','303137',.88,kind='textile',scale=.16)
    mat('rcSand','e2d2bf',.84,kind='plaster',scale=1.4)
    mat('rcAsh','c9b291',.54,kind='wood',scale=2.37)
    mat('rcPear','c7af92',.68,kind='wood',scale=1.75)
    mat('rcDesk','827268',.49,kind='wood',scale=1.49)
    mat('rcDeskEdge','574a43',.51,kind='wood',scale=.97)
    mat('rcInlay','777a75',.66,kind='rubber',scale=.7)
    mat('rcVideo1','4ca1e5',.63,emit=.87)
    mat('rcVideo2','6cb5ea',.63,emit=.87)
    mat('rcVideo3','99ccf2',.63,emit=.87)
    mat('rcVideo4','cedcec',.63,emit=.76)
    mat('rcBrightGlass','8baebf',.63,emit=.59)
    mat('rcCurtain','55756c',.88,kind='textile',scale=.66)
    mat('rcCurtainTrim','799086',.77,kind='textile',scale=.62)
    mat('rcSignBlue','274576',.61,.09)
    mat('rcFlashing','999d9c',.81,kind='rubber',scale=.8)
    mat('rcDuskMetal','8193a3',.63,.39,kind='panel',scale=2)
    mat('rcZincBlue','a4b1c0',.48,.45,kind='metal',scale=1.28)
    mat('rcDuskJoint','4b5e70',.59,.36,kind='metal',scale=1.28)
    mat('rcClubWood','87684c',.57,kind='wood',scale=1.87)
    mat('rcSea','4f9ebb',.12,.03,kind='glass',alpha=.44)

def rect(m, x0,y0,x1,y1,z,h,solid=True,d=0,bevel=0):
    """Rectangle bounded by x/y, from z to z+h."""
    box(m,(x0+x1)/2,(y0+y1)/2,z+h/2,x1-x0,y1-y0,h,solid=solid,detail=d,bevel=bevel)

def chop(poly,cut):
    for x0,y0,x1,y1 in poly:
        u,v,p,q = max(cut[0],x0),max(cut[1],y0),min(cut[2],x1),min(cut[3],y1)
        if u>=p or v>=q:
            yield (x0,y0,x1,y1)
            continue
        for cell in ((x0,y0,u,y1),(p,y0,x1,y1),(u,y0,p,v),(u,q,p,y1)):
            if cell[2]-cell[0]>.002 and cell[3]-cell[1]>.002:
                yield cell

def deck(x0,y0,x1,y1,z,cuts=(),m='terrazzo',thickness=T,soffit='ceiling'):
    pieces=[(x0,y0,x1,y1)]
    for cut in cuts:
        pieces=list(chop(pieces,cut))
    for cell in pieces:
        rect(m,*cell,z-thickness,thickness)
        if soffit and z>1:
            rect(soffit,*cell,z-thickness-.013,.013,False,1)

def frame2(a,b,z=0):
    return at(a[0],a[1],z,atan2(b[1]-a[1],b[0]-a[0]))

def cross(a,b,z,m='ivory',h=G,w=.16,solid=True):
    if dist(a,b)>.0001:
        beam(m,(*a,z+h*.5),(*b,z+h*.5),w,h,solid=solid)

def posts(x,y,z,b,Hm=.45,mat='concrete',rounds=False):
    if rounds:
        cyl(mat,x,y,(z+b)/2,Hm/2,b-z,20,solid=True)
        cyl('rcBluestone',x,y,z+.088,Hm/2+.017,.176,20,detail=1)
    else:
        box(mat,x,y,(z+b)/2,Hm,Hm,b-z,solid=True,bevel=.009)
        box('rcBluestone',x,y,z+.086,Hm+.022,Hm+.022,.172,detail=1)

def transom(x,z,w,h,frost='glass',sash=.048):
    """Fixed curtain wall, inside local coordinates spanning X."""
    box(frost,x,0,z+h/2,w-.04,.022,h-.028,solid=True)
    for k in (-1,1):
        box('rcCasement',x+k*(w/2-sash/2),0,z+h/2,sash,.115,h)
    for t in (z+.024,z+h-.024):
        box('rcCasement',x,0,t,w-.025,.107,.048)
    n=max(1,round(w/1.28))
    for j in range(1,n):
        box('rcCasement',x-w/2+j*w/n,-.002,z+h/2,sash,.092,h-.075,
            detail=0 if j%3==0 else 1)
    if h>1.35:
        zt=z+h-min(.62,h*.28)
        box('frame',x,-.005,zt,w-.072,.092,.042,detail=1)
        for j in range(0,n,3):
            xj=x-w/2+(j+.5)*w/n
            for s in (-1,1):
                box('frame',xj+s*(w/n/2-.057),-.017,(zt+z)/2,.035,.082,zt-z-.075,detail=2)
            box('frame',xj,-.018,zt-.052,w/n-.075,.080,.039,detail=2)
            box('frame',xj,-.018,z+.10,w/n-.075,.080,.068,detail=2)
            box('dark',xj+w/n*.5-.117,.044,z+.78,.028,.03,.138,detail=3)

def ribbon(a,b,z,sill=.92,head=3.32,*,m='chalk',glass='glass',top=G,bay=5.5,pier=.22,w=.23):
    L=dist(a,b)
    if L<.18:return
    with frame2(a,b,z):
        if sill>.002:
            box(m,L/2,0,sill/2,L,w,sill,solid=True)
            box('rcBluestone',L/2,-.009,sill-.009,L,w+.046,.034,detail=1)
        if head<top:
            box(m,L/2,0,(head+top)/2,L,w,top-head,solid=True)
        n=max(1,round(L/bay))
        cell=L/n
        for i in range(n+1):
            off=pier/4*(1 if not i else -1 if i==n else 0)
            bw=pier*(.5 if i in (0,n) else 1)
            if bw>0:box(m,i*cell+off,0,(head+sill)/2,bw,w,head-sill,solid=True)
        for j in range(n):
            transom((j+.5)*cell,sill,cell-pier,head-sill,glass)

def exit_sign(x,y,z,w=.45):
    box('dark',x,y+.016,z,w+.025,.036,.165,detail=2)
    box('rcGreen',x,y-.005,z,w,.018,.14,detail=2)
    text3d('安全出口',x,y-.017,z,w*.83,.082,'white',font='bold',detail=2)

def entry(x,z,w=2.18,h=2.48,style='glass',title='',*,op=0,swing=1,head=G,trim='rcCasement',exit=False):
    """Inside at() of wall, lower edge z, centre x. Jamb total width w."""
    frame=.07
    with at(x,0,z):
        for k in (-1,1):
            # Stop on the closing side, with a 32 mm rebate at the pivot.
            box(trim,k*(w-frame)/2,-swing*.064,h/2,frame,.048,h,solid=True)
            box(trim,k*(w/2-.019),swing*.024,h/2,.038,.128,h,solid=True)
            box('rubber',k*(w/2-.063),-swing*.0355,h/2,.050,.009,h,detail=2)
            box('alu',k*(w-frame)/2,-swing*.092,h/2,frame+.025,.012,h,detail=2)
            box('alu',k*(w/2-.013),swing*.092,h/2,.050,.012,h,detail=2)
        box(trim,0,0,h+.032,w,.175,.064)
        if head-h>.16:
            transom(0,h+.065,w,head-h-.065,'tint')
        if style:
            if w>=1.92:
                leaf=(w-2*frame)*.5
                for i in (-1,1):
                    door(i*leaf/2,0,0,leaf,h,style=style,hinge='left' if i<0 else 'right',
                         opened=op,swing=swing,label='推门' if style=='glass' else '开门')
            else:
                door(0,0,0,w-2*frame,h,style=style,opened=op,swing=swing)
        if title:
            a=min(1.8,max(.90,len(title)*.157+.19))
            box('rcEnamel',0,-.128,h+.303,a,.046,.279,bevel=.009,detail=1)
            text3d(title,0,-.157,h+.303,a-.10,.145,'white',font='bold',detail=1)
        if exit:
            with at(0,.129,0,pi):exit_sign(0,0,h+.22)

def divider(a,b,z,openings=(),*,height=G,m='ivory',glaze=False,cap=.1,style='glass',label=True,
            skirt='rcPale',flip=1,openfrac=0):
    """Distances measured from a. Tuples are centre, full width, caption.
    Caption None = open top-to-bottom, no frame. Other entries have a door.
    """
    L=dist(a,b)
    def panel(s,t):
        if t-s>.002:
            if glaze and t-s>.45:
                ribbon((s,0),(t,0),0,sill=.73,head=height-.46,m=m,top=height,w=.15,pier=.10)
                return
            box(m,(s+t)/2,0,height/2,t-s,.15,height,solid=True)
            for side in (-1,1):
                if skirt:
                    box(skirt,(s+t)/2,.081*side,.55,t-s,.013,1.10,detail=1)
                box('plinth',(s+t)/2,.092*side,.043,t-s,.022,.086,detail=2)
    with frame2(a,b,z):
        last=0
        for loc,w,title in sorted(openings):
            left=loc-w/2
            assert left>=last-.002 and loc+w/2<=L+.002,(a,b,loc,w,last,L)
            panel(last,left)
            if title is not None:
                entry(loc,0,w,2.35,style,title if label else '',head=height,swing=flip,op=openfrac)
            last=loc+w/2
        panel(last,L)

def curtain_door(a,b,z,pos,w=3.0,h=G,*,opened=.0,style='glass',glass='glass',swing=1,exit=True):
    L=dist(a,b)
    with frame2(a,b,z):
        x=pos-w/2;y=pos+w/2
        assert x>=-.001 and y<=L+.001,(a,b,pos,w)
        if x>.10:transom(x/2,0,x,h,glass)
        if L-y>.10:transom((L+y)/2,0,L-y,h,glass)
        entry(pos,0,w,2.50,style,head=h,op=opened,swing=swing,exit=exit)

def ribs(a,b,z,h,vertical=True,step=.205,base='rcZn',d=2):
    """Standing-seam cheeks and narrow brise-soleil in relief."""
    L=dist(a,b)
    with frame2(a,b,z):
        box(base,L/2,0,h/2,L,.10,h,solid=True)
        n=round((L if vertical else h)/step)
        for i in range(n):
            if vertical:
                box('rcBaffle',(i+.5)*L/n,-.069,h/2,.035,.048,h,detail=d)
            else:
                box('rcBaffle',L/2,-.085,(i+.5)*h/n,L,.105,.032,rx=.22,detail=d)
        for x in (.022,L-.022):
            box('rcCloud',x,-.014,h/2,.044,.19,h,detail=1)

def _houde_stair(count):
    # Northern stair and half-landings. Projected outlines follow both the low
    # view across the stone book and the high view looking through the gate.
    top=(count+1)*H-T
    cross((4.39,.04),(4.39,9.6),0,'hdFacadeReturn',top,.15)
    cross((0,.018),(0,7.48),2.585,'hdBlade',top-2.585,.248)
    cross((.126,.018),(.126,7.48),2.585,'hdFacadeReturn',top-2.585,.018,False)
    # A recessed bay to the left of the name looks onto the transverse gallery.
    posts(.044,9.384,0,top,.348,'concrete')
    for z in (H,2*H):
        cross((0,7.48),(0,9.615),z-.372,'hdFacadeStone',.402,.249,False)
        rail((.024,7.56,z),(.024,9.23,z),1.084,mat='rcCasement',step=.117,r=.011,solid=False)
    cross((0,7.48),(0,9.615),top-.076,'hdFacadeStone',.086,.248,False)
    # Thick returns contain the dark stair. Both clear flights retain their rails.
    rect('hdBlade',-.128,-.120,.825,.352,0,top)
    # The pier is inset under the lettering down to a stone-faced wainscot.
    rect('hdFacadeStone',-.129,.273,.215,1.493,0,2.591)
    rect('hdFacadeStone',.806,-.120,1.041,.350,.001,1.830)
    rect('hdFacadeReturn',4.260,.574,4.328,9.871,0,top,False)
    rect('hdFacadeStone',3.982,-.120,4.470,.355,0,top)
    rect('hdFacadeReturn',3.786,.348,4.342,.577,0,top)
    rect('hdFacadeReturn',.612,.350,.921,.633,.34,top-.34,False)
    for j in range(count):
        d=H*(j+.5)
        h=1.592 if j==0 else 1.520
        bottom=d-(.289 if j==0 else .442)
        rect('hdFacadeStone',.474,-.103,4.147,.236,bottom,d+h-bottom)
        box('hdCourse',2.32,.050,d+h+.018,3.691,.347,.036,bevel=.003,detail=1)
        box('hdCourse',2.30,.414,bottom+.056,3.546,.361,.124,detail=1)
        box('hdFacadeReturn',2.23,1.985,d-.249,4.106,3.684,.033,detail=1)
    # Dark individual plinth slabs, with the thin joints turning the corner.
    rect('hdDark',-.148,-.166,4.463,.181,-Z,.664)
    for k in range(7):
        box('hdBase'+'BCABACB'[k],.183+k*.657,-.176,.15,.648,.022,.636,bevel=.003,detail=1)
    box('hdLip',2.161,-.077,.492,4.650,.258,.025,bevel=.003,detail=1)
    rect('hdDark',-.185,.011,.079,9.585,-Z,.665)
    for j in range(14):
        box('hdBase'+'ACBBACAABCAABC'[j],-.1885,.3565+j*.683,.15,.021,.671,.636,bevel=.003,detail=1)
    box('hdLip',-.060,4.815,.492,.285,9.605,.025,bevel=.003,detail=1)
    # Sloping exposed stair cheek under the lettering.
    beam('hdFacadeStone',(.043,9.60,-.088),(.043,4.245,H*.5-.088),.198,.496)
    beam('hdFacadeReturn',(1.09,9.547,-.242),(1.09,4.226,H*.5-.252),2.014,.065)
    beam('hdLip',(.071,9.594,.140),(.071,4.25,H*.5+.140),.171,.063,detail=1)
    rail((.016,9.593,.152),(.016,4.245,H*.5+.152),1.061,mat='rcCasement',step=.106,r=.015,solid=False)
    box('hdFacadeStone',.038,2.281,H*.5-.134,.188,4.099,.535)
    box('hdFacadeReturn',1.111,2.260,H*.5-.264,2.015,4.125,.036)
    # Low side wall behind the stair cheek, below the first flight.
    rect('hdFacadeReturn',.148,.536,2.052,.666,.452,1.405,False)
    # The name is set in individual bronze characters projecting from the stone.
    for i,t in enumerate('厚德楼'):
        text3d(t,-.179,1.229,9.919-1.685*i,1.399,1.426,'hdLetter',-R,font='sans',depth=.110,detail=0)
    box('hdCourse',2.23,.081,top-.108,4.470,.389,.228)
    box('hdFacadeReturn',2.228,4.967,top-.036,4.198,9.413,.048)

def steps_well(x,y,count=2,base=Z,rev=False,*,green=False):
    """Footprint 4.4 × 9.6. Start in corridor y+9.6, or y when reversed."""
    with at(x+(4.4 if rev else 0),y+(9.6 if rev else 0),base,pi if rev else 0):
        for storey in range(count):
            d=storey*H
            stairs((1.08,9.6,d),(1.08,4.25,d+H/2),2.00,13,'stair',rails='both')
            deck(.04,.04,4.36,4.25,d+H/2,m='stair',thickness=.23,soffit='concrete')
            stairs((3.32,4.25,d+H/2),(3.32,9.6,d+H),2.00,13,'stair',rails='both')
            if not green:
                cross((.04,.075),(4.36,.075),d+H/2,'chalk',1.18,.16)
                box('granite',2.20,.075,d+H/2+1.19,4.33,.184,.039,detail=1)
                for offset in (.105,4.295):
                    rail((offset,.17,d+H/2),(offset,4.19,d+H/2))
            box('rcEnamel',4.27,2.28,d+H/2+1.44,.055,.55,.70,detail=1)
            text3d(f'{storey+2}F',4.234,2.28,d+H/2+1.44,.43,.33,'white',-R,font='bold',detail=1)
            if green:
                # Recessed light, with the lens set behind the stair-side lip.
                h=d+H/2+3.68
                box('rcCasement',2.15,2.972,h,1.25,.226,.080,detail=1)
                box('gateOpal',2.15,2.972,h-.047,1.108,.126,.009,detail=1)
                box('hdFacadeReturn',2.15,2.864,h-.055,1.263,.034,.178,detail=1)
                for edge in (1.562,2.738):
                    box('rcCasement',edge,2.972,h-.043,.065,.200,.153,detail=1)
            else:
                box('light',2.15,2.42,d+H/2+3.53,1.22,.15,.065,detail=1)
        rail((.07,9.60,count*H),(2.15,9.60,count*H))
        if green:
            _houde_stair(count)
        else:
            rail((.08,4.1,0),(.08,9.59,0),solid=False)
            cross((.07,.02),(.07,9.6),0,'ivory',(count+1)*H-T,.14)
            cross((4.33,.02),(4.33,9.6),0,'ivory',(count+1)*H-T,.14)

def parapet(x0,y0,x1,y1,z,*,h=.43,mat='chalk',sides='nesw',lip=.2):
    for side,a,b in [('n',(x0,y0),(x1,y0)),('s',(x1,y1),(x0,y1)),
                     ('w',(x0,y1),(x0,y0)),('e',(x1,y0),(x1,y1))]:
        if side not in sides:continue
        cross(a,b,z,mat,h,.19)
        cross(a,b,z+h,'panel',.045,.26,False)
        cross(a,b,z-T-.15,'chalk',T+.15,.20+2*lip,False)

def hatch(x,y,z):
    box('rcCasement',x,y,z+.11,.81,.81,.22,detail=1)
    box('panel',x,y,z+.245,.87,.87,.062,detail=1)
    for sign in (-1,1):
        box('steel',x+.35*sign,y,z+.293,.03,.47,.055,detail=2)

def roof_vent(x,y,z):
    cyl('rcBaffle',x,y,z+.20,.11,.4,10,detail=1)
    cyl('rcCasement',x,y,z+.45,.146,.13,12,detail=1)
    cyl('rcCloud',x,y,z+.53,.18,.06,12,r2=.125,detail=1)

def arc(m,x,y,z,r,t=.012,n=32,*,axis='z',h=None,d=2,start=0,end=2*pi):
    p=[]
    for a in lin(start,end,n+1):
        dx=r*cos(a); dy=(h or r)*sin(a)
        p.append((x+dx,y,z+dy) if axis=='y' else (x,y+dx,z+dy) if axis=='x' else (x+dx,y+dy,z))
    path(m,p,t,n=6,detail=d)

def potted_plant(seed=8):
    rng=random.Random(seed)
    cyl('ceramic',0,0,.198,.138,.38,24,r2=.217,solid=True,detail=1)
    cyl('rcStone',0,0,.384,.224,.034,24,detail=1)
    cyl('dirt',0,0,.402,.202,.01,20,detail=1)
    for k in range(12):
        a=2.399*k
        r=rng.uniform(.03,.13)
        h=rng.uniform(.57,1.02)
        tip=rng.uniform(.17,.45)
        mid=(r*cos(a),r*sin(a),.40+h*.49)
        rod('#718053',(r*cos(a)*.7,r*sin(a)*.7,.39),mid,.008,detail=2)
        vs=[]
        for t in (0,.22,.55,.83,1.0):
            d=(1-t)*r+t*tip
            z=(.40+h*.49)+h*(.66*t-.17*t*t)+(.86-h)*.4*math.sin(t*pi)
            width=.062*(sin(t*pi)**.68)+.004
            for i in (-1,0,1):
                vs.append((d*cos(a)-i*width*sin(a),d*sin(a)+i*width*cos(a),z-width*.30*abs(i)))
        fs=[(j,j+1,j+4,j+3) for j in range(12) if j%3!=2]
        mesh(rng.choice(('#325c37','#527342','#759451','#40643a')),vs,fs,detail=1,smooth=True)

def front_chair(back='rcFold',seat=None,legs='frame',executive=False):
    """Faces positive local Y."""
    if executive:
        box(back,0,-.213,.834,.513,.076,.614,rx=.10,bevel=.024,detail=1)
        for j in (-1,1):
            box(back,.25*j,0,.652,.05,.36,.045,bevel=.014,detail=2)
            rod('alu',(.244*j,.13,.43),(.244*j,.13,.644),.013,detail=2)
            rod('alu',(.244*j,-.145,.43),(.244*j,-.145,.644),.013,detail=2)
        cyl('alu',0,0,.244,.044,.39,12,detail=1)
        cyl('dark',0,0,.097,.067,.15,12,detail=2)
        for a in [i*pi*.4 for i in range(5)]:
            rod('dark',(0,0,.11),(.26*cos(a),.26*sin(a),.064),.026,detail=2)
            cyl('rubber',.26*cos(a),.26*sin(a),.037,.037,.044,10,ry=R,rz=a+R,detail=2)
    else:
        box(back,0,-.201,.727,.434,.033,.228,rx=.09,bevel=.01,detail=1)
        for sign in (-1,1):
            x=sign*.188
            path(legs,[(x,-.223,.803),(x,-.172,.452),(x,-.196,.03),
                       (x,.186,.029),(x,.167,.428)],.016,n=8,detail=1)
            for y in (-.181,.17):box('rubber',x,y,.017,.045,.054,.034,detail=2)
    box(seat or back,0,.009,.452,.488 if executive else .441,.438,.063 if executive else .043,
        bevel=.01,detail=1)
    box('collision',0,0,.344,.45,.435,.688,solid=True)

def digital_clock():
    cyl('rcCasement',0,0,0,.184,.048,36,rx=R,detail=1)
    cyl('white',0,-.026,0,.171,.009,36,rx=R,detail=1)
    for i in range(12):
        a=i*pi/6
        box('dark',.143*sin(a),-.033,.143*cos(a),.007,.005,.026,ry=a,detail=2)
    for a,r in ((.84,.102),(-.96,.134)):
        beam('black',(0,-.036,0),(r*sin(a),-.036,r*cos(a)),.005,.011,detail=2)
    cyl('red',0,-.04,0,.009,.012,10,rx=R,detail=2)

def ac_unit():
    box('white',0,0,0,1.24,.263,.342,bevel=.031,detail=1)
    box('rcCloud',0,-.101,-.12,1.16,.09,.06,rx=-.25,detail=2)
    box('rcCasement',0,-.15,-.108,1.07,.021,.026,rx=-.22,detail=2)
    box('rcGreen',.48,-.136,.023,.033,.008,.013,detail=2)
    path('white',[(-.53,.03,-.08),(-.634,.038,-.18),(-.661,.045,-.317),(-.713,.101,-.40)],.025,detail=2)

def ceiling_light():
    box('white',0,0,0,1.21,.308,.067,bevel=.011,detail=1)
    box('light',0,0,-.038,1.16,.278,.012,detail=1)
    for x in (-.468,.468):rod('frame',(x,0,.022),(x,0,.384),.005,6,detail=2)

def slim_monitor():
    box('rcSoft',0,.02,.015,.295,.19,.022,bevel=.006,detail=2)
    box('dark',0,.018,.14,.071,.049,.26,detail=2)
    box('black',0,.005,.336,.559,.044,.337,rx=-.044,bevel=.009,detail=1)
    box('rcScreen',0,-.019,.336,.532,.006,.302,rx=-.044,detail=2)
    box('rcSignal',.239,-.022,.18,.018,.007,.005,detail=3)
    box('dark',0,-.224,.016,.41,.154,.024,bevel=.005,detail=2)
    for i in range(5):box('rcSoft',0,-.282+i*.029,.033,.38,.021,.012,detail=3)
    ball('dark',.28,-.194,.018,.031,sy=.051,sz=.021,n=10,detail=2)

def open_book(width=.46,length=.31):
    for i in (-1,1):
        x=i*width*.248
        box('rcEnamel',x,0,.019,width*.5,length,.009,ry=-.10*i,detail=2)
        box('white',x,0,.034,width*.49,length-.01,.024,ry=-.10*i,detail=2)
        for j in range(11):
            box('#888988',x,-length*.35+j*length*.067,.047,width*(.32 if j%4!=0 else .24),.002,.0012,
                ry=-.10*i,detail=3)

def bookcase(seed):
    rng=random.Random(seed)
    box('rcBirch',0,.145,.994,1.13,.035,1.978,detail=1)
    for x in (-.576,.576):box('rcOak',x,0,.996,.035,.36,1.993,detail=1)
    for z in (.087,.404,.72,1.037,1.353,1.67,1.974):
        box('rcBirch',0,0,z,1.139,.367,.029,detail=1)
    box('rcOak',0,.0,.036,1.12,.30,.072,detail=1)
    box('collision',0,0,.996,1.18,.36,1.99,solid=True)
    covers=('#273650','#65634d','#a7906c','#c2cabe','#984733','#516b78','#e4d3b3','#884752','#aa8249','#496667','#80543a')
    for j,z in enumerate((.102,.419,.735,1.052,1.368,1.685)):
        # Keep closed shelves legible from across the room, real book spines at arm's length.
        box('#7c7362',0,.044,z+.105,1.092,.127,.21,detail=1)
        x=-.548
        while x<.49:
            w=rng.uniform(.029,.075)
            h=rng.uniform(.218,.274)
            m=rng.choice(covers)
            y=-rng.uniform(.064,.083)
            box(m,x+w*.5,y,z+h*.5,w-.002,.168,h,detail=2)
            if rng.random()<.74:
                box('#d9cfaf',x+w*.5,y-.086,z+.034,w-.005,.005,.028,detail=3)
            if rng.random()<.64:
                box('#e2d7ae',x+w*.5,y-.086,z+h*.69,w*.14,.005,h*.38,detail=3)
            x+=w

def work_table(w,l,h=.76,top='rcBirch',frame='frame',solid=True):
    box(top,0,0,h-.025,w,l,.05,bevel=.007,detail=1)
    for x in (-(w/2-.079),w/2-.079):
        for y in (-(l/2-.086),l/2-.086):
            box(frame,x,y,(h-.052)/2,.044,.044,h-.052,detail=1)
            box('rubber',x,y,.015,.047,.047,.03,detail=2)
        box(frame,x,0,h-.091,.047,l-.129,.08,detail=2)
    for y in (-(l/2-.09),l/2-.09):
        box(frame,0,y,h-.091,w-.138,.038,.08,detail=1)
    if solid:box('collision',0,0,.5*h,w,l,h,solid=True)

def sofa(color='rcWater'):
    box('rcWalnut',0,0,.159,1.84,.73,.16,detail=1)
    for x in (-.86,.86):
        box(color,x,0,.416,.17,.776,.39,bevel=.031,detail=1)
        for y in (-.272,.272):cyl('brass',x,y,.058,.032,.116,10,detail=2)
    for x in (-.516,0,.516):
        box(color,x,-.004,.318,.506,.69,.19,bevel=.029,detail=1)
        box(color,x,-.296,.588,.506,.19,.466,rx=.152,bevel=.037,detail=1)
    box('collision',0,0,.299,1.89,.746,.598,solid=True)

def standard_prototypes():
    conference_protos()
    for i in range(4):
        with proto('rc_career'+str(i)):career_panel(i)
    with proto('rc_plant'):potted_plant()
    with proto('rc_chair'):front_chair()
    with proto('rc_whitechair'):front_chair('rcBirch','rcBirch','white')
    with proto('rc_armchair'):front_chair('rcSoft',executive=True)
    with proto('rc_bluechair'):front_chair('rcWater','rcWater','frame')
    with proto('rc_clock'):digital_clock()
    with proto('rc_ac'):ac_unit()
    with proto('rc_panel'):ceiling_light()
    with proto('rc_monitor'):slim_monitor()
    with proto('rc_book'):open_book()
    for i in range(3):
        with proto('rc_stack'+str(i)):bookcase(73+i)
    with proto('rc_desk'):work_table(1.68,.83)
    with proto('rc_table'):work_table(2.35,1.14)
    with proto('rc_sofa'):sofa()
    with proto('rc_sofa2'):sofa('rcLinen')
    with proto('rc_waste'):
        cyl('rcCasement',0,0,.24,.155,.48,16,r2=.172,detail=1)
        cyl('alu',0,0,.465,.18,.061,16,detail=1)
        cyl('dark',0,0,.50,.142,.02,16,detail=1)
    with proto('rc_spot'):
        cyl('black',0,0,-.038,.052,.075,12,detail=2)
        cyl('rcDay',0,0,-.08,.047,.013,12,detail=2)

def seat(x,y,z,a=0,style='rc_chair',action=False):
    inst(style,x,y,z,a,detail=1)
    if action:interact('seat',x,y,z+1.18,yaw=a)

def panel_grid(x0,y0,x1,y1,z,n,m,*,power=180,lroom=G,mount=False):
    for x in lin(x0,x1,n):
        for y in lin(y0,y1,m):
            inst('rc_panel',x,y,z+lroom-.40,detail=1)
    if power:
        light((x0+x1)/2,(y0+y1)/2,z+lroom-.49,power,'#fff4dd',
              min(7,max(1.5,x1-x0)),sy=min(7,max(1.5,y1-y0)),when='always')
    if mount:interact('switch',x0,y0,z+1.35,radius=7.5)

def door_button(x,y,z,rz=0,*,radius=6):
    with at(x,y,z,rz):
        box('white',0,0,1.31,.132,.035,.152,bevel=.006,detail=1)
        box('rcCloud',0,-.026,1.31,.101,.022,.118,rx=.07,detail=2)
        box('rcSignal',0,-.039,1.345,.046,.006,.007,detail=2)
        interact('switch',0,-.04,1.31,radius=radius)

def sky_dots(x,y,z,w,h,n=36,seed=33,d=2):
    rng=random.Random(seed)
    for _ in range(n):
        rad=rng.uniform(.0025,.007)*h
        cyl(rng.choice(('rcStar','white','rcCeleste','rcMoon')),
            x+rng.uniform(-.48,.48)*w,y,z+rng.uniform(-.46,.46)*h,
            rad,.004,6,rx=R,detail=d)

def display(x,y,z,w,h,rz=0,*,slide='stars',title='星 空 课 堂',tag='洛阳市第二高级中学'):
    with at(x,y,z,rz):
        box('black',0,.092,0,w+.104,.18,h+.10,bevel=.016)
        box('rcScreen',0,-.005,0,w,.013,h)
        if slide=='stars':
            box('rcLed',0,-.013,0,w-.04,.008,h-.035,detail=1)
            sky_dots(0,-.019,0,w,h,47,seed=449)
        else:
            box('rcSpruce',0,-.013,0,w-.04,.008,h-.035,detail=1)
        text3d(title,0,-.021,.038*h,w*.78,min(.46,h*.17),'rcWhite',font='bold',depth=.003,detail=1)
        text3d(tag,0,-.021,-h*.19,w*.54,min(.17,h*.063),'rcWhite',depth=.003,detail=1)
        interact('screen',0,-.031,0,w=w,h=h,slide=slide)

def photovoltaic(x,y,z,w,l,n=6,shape=5,color='rcSolar',small=False):
    """A face-up trussed solar array. Centre at x, y, z."""
    with at(x,y,z):
        a=.012 if not small else .006
        box('rcCasement',0,0,-a*.72,w,l,2.0*a,detail=1)
        box(color,0,0,.21*a,w-.02,l-.02,a,detail=1)
        box(color,0,0,-2.05*a,w-.02,l-.02,a,detail=1)
        for k in (-1,1):
            box('alu',k*(w/2-a),0,0,2*a,l,3*a,detail=2)
            box('alu',0,k*(l/2-a),0,w,2*a,3*a,detail=2)
        for i in range(1,n):
            for zh in (.9,-2.62):box('frame',-w*.5+i*w/n,0,zh*a,a*(1.09 if i%3==0 else .47),l-.025,.5*a,detail=2)
        for j in range(1,shape):
            for zh in (1.15,-2.86):box('#7898bd',0,-l*.5+j*l/shape,zh*a,w-.02,a*.43,.46*a,detail=2)

def gold_satellite():
    """A science outreach model, as seen hanging above the exhibition panels."""
    cyl('rcFoil',0,0,0,.28,.58,8,rz=pi/8,detail=1)
    for k in (-1,1):
        cyl('rcCasement',0,0,.26*k,.284,.051,8,rz=pi/8,detail=1)
        cyl('rcFoil',0,0,.315*k,.19,.073,14,r2=.16,detail=1)
        rod('brass',(.17*k,0,0),(.44*k,0,0),.034,detail=1)
        # Tilt the two model wings through small segments to keep cell grids visible from below.
        with at(.91*k,0,0):
            box('rcPanel',0,0,0,1.03,.029,.38,detail=1)
            for y in (-1,1):
                box('rcSolar',0,y*.018,0,1.02,.008,.37,detail=1)
                for xx in lin(-.50,.50,13):
                    box('alu',xx,y*.023,0,.009 if abs(xx)<.01 else .004,.004,.37,detail=2)
                for zz in lin(-.18,.18,5):
                    box('#87939f',0,y*.025,zz,1.024,.004,.005,detail=2)
            for sign in (-1,1):
                box('brass',.512*sign,0,0,.021,.052,.40,detail=2)
                box('brass',0,0,.19*sign,1.04,.052,.015,detail=2)
        cyl('gold',0,.27*k,.02,.137,.06,16,rx=R,detail=2)
    cyl('white',0,-.335,.038,.063,.095,18,r2=.173,rx=R,detail=2)
    cyl('#cec4ab',0,-.389,.038,.146,.01,18,rx=R,detail=2)
    rod('alu',(0,-.388,.038),(0,-.491,.038),.008,detail=2)
    ball('brass',0,-.492,.038,.015,detail=2)
    for i in (-1,1):
        rod('alu',(.08*i,0,-.325),(.18*i,-.05,-.537),.007,detail=2)
        rod('rcCasement',(.12*i,-.25,.18),(.185*i,-.41,.21),.009,detail=2)
    cyl('rcSolar',0,0,-.369,.093,.066,18,detail=2)

def orbital_station():
    """An articulated T-shaped station, dimensioned as a museum maquette."""
    def module(a,b,r,parts):
        rod('ceramic',a,b,r,n=20,detail=1)
        v=vec(a,b)
        for t in parts:
            rod('rcBaffle',lerp(a,b,t-.009),lerp(a,b,t+.009),r*1.034,n=20,detail=1)
        for t in (.032,.966):
            rod('rcPodium',lerp(a,b,t-.013),lerp(a,b,t+.013),r*1.044,n=20,detail=1)
        for i in (-1,1):
            offs=(r*i,0,0) if v[1] else (0,r*i,0)
            rod('frame',add(a,offs),add(b,offs),.014,n=8,detail=2)
    module((0,-1.08,0),(0,1.29,0),.215,[.19,.26,.55,.7,.73,.85])
    ball('ceramic',0,-1.14,0,.252,detail=1,n=20)
    rod('panel',(0,-1.25,0),(0,-1.54,0),.137,n=16,r2=.114,detail=1)
    rod('rcFoil',(0,1.24,0),(0,1.51,0),.186,n=16,detail=1)
    module((0,1.48,0),(0,2.18,0),.16,[.22,.81])
    rod('dark',(0,2.16,0),(0,2.25,0),.103,n=16,r2=.14,detail=1)
    for s in (-1,1):
        module((.23*s,-1.12,0),(2.12*s,-1.12,0),.21,[.16,.24,.4,.64,.7,.89])
        rod('panel',(2.10*s,-1.12,0),(2.39*s,-1.12,0),.11,n=14,detail=1)
        rod('rcFoil',(2.35*s,-1.12,0),(2.71*s,-1.12,0),.126,n=10,detail=1)
        # Fold segments on both sides of the outer trusses.
        for side in (-1,1):
            rod('frame',(2.52*s,-1.12,0),(2.52*s,-1.12+side*2.89,0),.023,detail=1)
            for j in range(4):
                photovoltaic(2.52*s,-1.12+side*(.58+j*.658),0,.75,.638,7,6)
        rod('frame',(.183*s,.9,.0),(1.90*s,.9,0),.023,detail=1)
        for j in range(2):
            photovoltaic((.774+.77*j)*s,.90,0,.753,.64,7,4)
        box('rcFoil',1.49*s,-1.2,-.201,.265,.145,.15,detail=2)
        cyl('lamp',.42*s,-1.12,-.203,.029,.044,10,detail=2)
        rod('alu',(.32*s,-1.34,0),(.91*s,-1.93,-.26),.014,detail=2)
        ball('dark',.91*s,-1.93,-.26,.036,n=8,detail=2)
    for t in (.34,.5,.66):
        cyl('rcSolar',0,t,-.22,.05,.011,16,detail=2)
        cyl('rcCasement',0,t,-.212,.06,.012,16,detail=2)

def ring_mesh(m,r0,r1,tilt=.36,d=1):
    n=52
    vs=[]
    for i in range(n):
        a=i*2*pi/n
        for r in (r0,r1):vs.append((r*cos(a),r*sin(a)*cos(tilt),r*sin(a)*sin(tilt)))
    fs=[(2*i,2*i+1,(2*i+3)%(2*n),(2*i+2)%(2*n)) for i in range(n)]
    mesh(m,vs,fs,detail=d,smooth=True)

def planet(style):
    """Unit-radius decorative planet with warped latitude bands and storm markings."""
    if style in ('saturn','jupiter'):
        shades=(['#bfa16e','#cbab80','#ddbe91','#ebce9d','#f0d3a0'] if style=='saturn' else
                ['#8d533a','#b17859','#c89064','#d6ac81','#e0bb96','#f2dcc0','#e8cda8'])
        N=36
        M0=46 if style=='jupiter' else 22
        rings=[]
        for j in range(M0+1):
            b=-pi/2+j*pi/M0
            vs=[]
            for k in range(N):
                a=2*pi*k/N
                c=b+(.018*sin(4*a+b*8)+.026*cos(a*2+b*6))*cos(b)
                vs.append((cos(a)*cos(c),sin(a)*cos(c),sin(c)*.93))
            rings.append(vs)
        for j in range(M0):
            if style=='jupiter':
                n=round(3.25+1.64*cos(j*1.13)+.93*cos(j*2.1)+.61*sin(j*.78))
            else:n=round(2.13+.92*sin(j*.51)+.58*sin(j*2.03))
            n=max(0,min(len(shades)-1,n))
            mesh(shades[n],rings[j]+rings[j+1],[(k,(k+1)%N,(k+1)%N+N,k+N) for k in range(N)],detail=1,smooth=True)
        if style=='saturn':
            for a,b,c in [(1.15,1.26,'#8d806d'),(1.27,1.34,'#b69a79'),(1.34,1.61,'#e1c49a'),
                          (1.66,1.77,'#c69c76'),(1.79,1.94,'#d2b793')]:ring_mesh(c,a,b)
        else:
            ball('#c88c64',.0,-.942,-.268,.204,sy=.035,sz=.116,rx=.28,n=16,detail=2)
            ball('#a4513b',.0,-.973,-.276,.144,sy=.024,sz=.082,rx=.28,n=16,detail=2)
    elif style=='earth':
        # Public-domain land outlines by Natural Earth. A single indexed mesh per
        # finish keeps the coastlines legible at both scales of the exhibit.
        from pathlib import Path
        data=json.loads(Path(__file__).with_name('rc_earth.json').read_text())
        tilt=radians(23.44)
        def point(a,b,r):
            a,b=radians(a-113),radians(b)
            u,v,w=r*cos(b)*sin(a),-r*cos(b)*cos(a),r*sin(b)
            return u*cos(tilt)+w*sin(tilt),v,w*cos(tilt)-u*sin(tilt)
        ball('rcGlobe',0,0,0,1,n=64,detail=1)
        vs=[point(a,b,1.006) for a,b in data['p']]
        land=[];ice=[]
        for t in data['t']:
            lon,lat=(sum(data['p'][i][k] for i in t)/3 for k in [0,1])
            polar=lat< -62 or lat>73 or lat>65 and -62<lon< -22
            (ice if polar else land).append(t)
        for c,t in [('#83aa68',land),('#e3e8d9',ice)]:
            ids=sorted({i for tri in t for i in tri})
            remap={j:i for i,j in enumerate(ids)}
            mesh(c,[vs[i] for i in ids],[[remap[k] for k in tri] for tri in t],detail=1,smooth=True)
        # Thin graticule, registered to the same pole as the inclined axis.
        vs=[];fs=[]
        def strip(seq):
            start=len(vs)
            for j,(a,b,u,v) in enumerate(seq):
                vs.extend([point(a,b,1.009),point(u,v,1.009)])
                i=start+2*j
                if j:fs.append((i-2,i-1,i+1,i))
        for a in range(-180,180,15):
            strip((a-.074,b,a+.074,b) for b in range(-87,88,3))
        for b in range(-75,76,15):
            t=.101 if not b else .056
            strip((a,b+t,a,b-t) for a in range(-180,181,3))
        mesh('#8ab3b7',vs,fs,detail=2,smooth=True)
        # Luoyang, indicated by a small brass map pin.
        rod('gold',point(112.4,34.56,.995),point(112.4,34.56,1.038),.009,8,detail=2)
        ball('red',*point(112.4,34.56,1.041),.018,n=10,detail=2)

def small_rocket(variant=0):
    """Solid ornamental sectioned museum model, foot at the base, ~1.8 m tall."""
    color=['rcEnamel','red','rcEnamel'][variant%3]
    cyl('rcSoft',0,0,.018,.145,.036,24,detail=1)
    cyl('frame',0,0,.063,.071,.051,18,r2=.049,detail=2)
    cyl('ivory',0,0,.725,.079,1.30,24,detail=1)
    for z,h,m in [(.13,.057,'rcEnamel'),(.21,.027,'gold'),(.84,.019,'rcCasement'),
                  (1.11,.09,color),(1.33,.032,'rcCloud')]:
        cyl(m,0,0,z,.0805,h,24,detail=1)
    cyl('rcBaffle',0,0,1.4,.079,.065,24,r2=.069,detail=1)
    cyl('ceramic',0,0,1.575,.067,.29,24,r2=.012,detail=1)
    cyl('white',0,0,1.735,.012,.043,12,r2=.006,detail=2)
    box('red',0,-.0795,.987,.064,.005,.039,detail=2)
    box('gold',-.021,-.083,.991,.011,.003,.012,detail=3)
    for j,t in enumerate('中国航天'):text3d(t,0,-.081,.875-.063*j,.045,.05,color,font='bold',detail=2,depth=.002)
    if variant:
        for k in range(4):
            with at(0,0,0,k*R+pi/4):
                cyl('cream',.105,0,.397,.035,.651,16,detail=1)
                cyl('rcCasement',.105,0,.084,.031,.066,16,detail=1)
                cyl('cream',.105,0,.808,.036,.17,16,r2=.003,detail=1)
                cyl(color,.105,0,.56,.036,.053,16,detail=2)

def printer_case():
    box('rcCloud',0,0,.205,.68,.34,.41,bevel=.014,detail=1)
    for i in (-1,1):
        for j in (-1,1):
            box('alu',i*.333,j*.166,.206,.018,.017,.395,detail=2)
            box('rcCasement',i*.32,j*.149,.399,.037,.045,.034,detail=2)
            box('rcCasement',i*.32,j*.149,.013,.037,.045,.026,detail=2)
        box('steel',0,i*.17,.349,.66,.012,.012,detail=2)
    box('dark',0,0,.424,.208,.037,.036,bevel=.012,detail=2)
    text3d('立方星套装',0,-.172,.20,.46,.078,'blue',font='bold',depth=.003,detail=2)

def learning_kit(version=0):
    """Tabletop solar sensor and circuit exhibits from the 2024 school visit."""
    box('#e0d6bb',0,.0,.008,.413,.34,.016,detail=2)
    for x in lin(-.20,.20,9):box('rcBaffle',x,0,.0165,.001,.318,.001,detail=3)
    for y in lin(-.16,.16,7):box('rcBaffle',0,y,.017,.398,.001,.001,detail=3)
    for x,y in ((-.122,-.084),(.115,-.084),(.0,.111)):
        box('rcPanel',x,y,.034,.10,.081,.025,detail=2)
        for i in (-1,1):
            for j in (-1,1):
                cyl('brass',x+.043*i,y+.034*j,.034,.004,.043,6,detail=3)
        box('black',x,y,.055,.031,.021,.015,detail=3)
        box('rcSignal',x+.022,y-.023,.055,.007,.009,.009,detail=3)
    for k in (-1,1):
        path('red' if k==1 else 'rcSoft',[(.02*k,.11,.04),(.076*k,.044,.048),
             (.14*k,.014,.044),(.15*k,-.047,.044)],.003,n=6,detail=3)
    cyl('alu',-.122,-.084,.086,.016,.073,12,detail=2)
    cyl('rcAzure' if not version else 'red',-.122,-.084,.124,.071,.009,24,detail=2)
    if not version:
        with at(.0,.246,0,.1):
            box('rcCloud',0,.045,.149,.149,.14,.295,detail=1)
            for i in range(3):
                for j in range(2):
                    u=(i-1)*.127;v=.069+.137*j
                    box('ivory',u,-.029,v,.126,.012,.135,detail=2)
                    box('#181f2d',u,-.037,v,.11,.006,.118,detail=2)
    else:
        box('ceramic',.0,.27,.116,.184,.109,.227,detail=1)
        box('rcLed',.0,.213,.106,.104,.007,.062,detail=2)
        cyl('dark',0,.21,.182,.018,.02,10,rx=R,detail=2)

def science_prototypes():
    with proto('rc_sat'):gold_satellite()
    with proto('rc_station'):orbital_station()
    for name in ['saturn','jupiter','earth']:
        with proto('rc_'+name):planet(name)
    for i in (0,1):
        with proto('rc_rocket'+str(i)):small_rocket(i)
        with proto('rc_kit'+str(i)):learning_kit(i)
    with proto('rc_case'):printer_case()
    with proto('rc_cosmos'):
        box('rcSpace',0,0,0,3.65,.047,2.59,detail=1)
        sky_dots(0,-.027,0,3.62,2.48,n=65,d=2)
        # Printed horizon bands on the roll-down poster, clear of the cabinets.
        for m,y,r,d in [('rcAzure',-.030,3.71,.09),('rcCeleste',-.032,3.81,.026)]:
            points=[(.27+t*cos(a),y,-4.45+t*sin(a)) for a in lin(1.16,1.99,33) for t in (r-d,r+d)]
            mesh(m,points,[(j,j+1,j+3,j+2) for j in range(0,64,2)],detail=2)

def science_case():
    """Shared vitrine base, cream cap, finger-sized aluminium channels, five glass faces."""
    box('rcPodium',0,0,.391,.596,.596,.752,bevel=.009,detail=1)
    box('rcCherry',0,0,.053,.64,.64,.106,bevel=.005,detail=1)
    box('rcSoft',0,0,.806,.826,.826,.086,detail=1)
    box('white',0,0,.851,.793,.793,.053,bevel=.005,detail=1)
    for sign in (-1,1):
        box('steel',sign*.403,0,.822,.024,.742,.044,detail=2)
        box('steel',0,sign*.403,.822,.742,.024,.044,detail=2)
        mesh('rcCase',[(sign*.391,y,z) for y,z in [(-.39,.875),(.39,.875),(.39,1.3),(-.39,1.3)]],[(0,1,2,3)],detail=1)
        mesh('rcCase',[(x,sign*.391,z) for x,z in [(-.39,.875),(.39,.875),(.39,1.3),(-.39,1.3)]],[(0,1,2,3)],detail=1)
        box('rcGlassline',sign*.391,0,1.303,.007,.783,.009,detail=2)
        box('rcGlassline',0,sign*.391,1.303,.783,.007,.009,detail=2)
        for j in (-1,1):
            box('rcGlassline',.39*sign,.39*j,1.088,.006,.006,.423,detail=2)
    mesh('rcCase',[(-.392,-.392,1.305),(.392,-.392,1.305),(.392,.392,1.305),(-.392,.392,1.305)],[(0,1,2,3)],detail=1)
    cyl('ivory',0,-.301,.533,.063,.006,24,rx=R,detail=2)
    cyl('rcPodium',.009,-.305,.545,.052,.007,24,rx=R,detail=2)
    text3d('陈冬科技馆',0,-.303,.372,.415,.077,'ivory',font='bold',detail=2)
    box('collision',0,0,.652,.82,.82,1.304,solid=True)

def wall_hex(x,y,z,r,m):
    vs=[(x+cos(j*pi/3)*r,y,z+sin(j*pi/3)*r) for j in range(6)]
    mesh(m,vs,[(0,j,j+1) for j in range(1,5)],detail=1)
    path('rcCasement',vs,.007,6,detail=2,closed=True)

def flight_tile(i):
    """Inset vignettes for the museum chronology, drawn as original illustrations."""
    c=('rcSpace','rcPanel','rcAzure','rcSpace','rcPanel','rcAzure')[i]
    box(c,0,0,0,.668,.013,.272,detail=1)
    sky_dots(0,-.009,.011,.601,.219,9,seed=47+i,d=2)
    # Curved horizon.
    vs=[]
    for j,x in enumerate(lin(-.332,.332,14)):
        vs.extend([(x,-.011,-.134),(x,-.011,-.058-x*x*.544)])
    mesh('#4980a3',vs,[(j,j+2,j+3,j+1) for j in range(0,len(vs)-2,2)],detail=2)
    if i==0:
        for x in (-.033,.033):
            box('rcCloud',x,-.018,-.038,.026,.005,.126,detail=2)
        box('ivory',0,-.023,-.009,.041,.008,.167,detail=2)
        box('red',0,-.028,.022,.041,.007,.014,detail=2)
        mesh('white',[(-.021,-.024,.073),(.021,-.024,.073),(0,-.024,.121)],[(0,1,2)],detail=2)
        for x in (-.034,0,.034):cyl('rcSun',x,-.023,-.113,.012,.006,8,rx=R,detail=2)
    elif i in (1,3):
        box('rcFoil',0,-.038,.024,.123,.033,.111,detail=2)
        for side in (-1,1):
            box('ivory',side*.126,-.029,.024,.252,.007,.009,detail=2)
            box('rcSolar',side*.181,-.039,.024,.163,.016,.113,detail=2)
            for j in (-1,0,1):box('rcCloud',side*.181+.037*j,-.049,.024,.003,.003,.111,detail=2)
            box('rcCloud',side*.181,-.049,.024,.163,.003,.003,detail=2)
        if i==3:
            box('ceramic',0,-.061,.03,.079,.02,.19,detail=2)
            box('red',0,-.074,.031,.081,.006,.016,detail=2)
    elif i==2:
        cyl('rcMoon',-.083,-.027,.038,.068,.014,20,rx=R,detail=2)
        cyl('rcAzure',-.066,-.036,.046,.057,.012,20,rx=R,detail=2)
        arc('rcSignal',.007,-.025,.016,.19,.004,18,axis='y',h=.061,d=2)
        cyl('gold',.175,-.03,.048,.016,.011,12,rx=R,detail=2)
    elif i==4:
        for s in (-1,1):
            beam('rcCloud',(.0,-.021,.073),(s*.141,-.021,-.113),.009,.011,detail=2)
            beam('rcCloud',(.0,-.021,.073),(s*.067,-.021,.09),.014,.011,detail=2)
        arc('rcWhite',0,-.036,.125,.102,.009,14,axis='y',h=.078,d=2,start=pi+.27,end=2*pi-.27)
    else:
        cyl('white',0,-.028,.017,.099,.012,18,rx=R,detail=2)
        cyl('rcSpace',0,-.041,.026,.081,.017,16,rx=R,detail=2)
        cyl('rcCeleste',-.029,-.056,.05,.024,.007,10,rx=R,detail=2)
        box('ivory',0,-.022,-.101,.303,.023,.064,detail=2)
        box('red',.067,-.036,-.101,.05,.006,.031,detail=2)

def astronaut_gallery():
    """Two retrofitted panels facing the entrance. Their precise position is estimated."""
    for v,y in enumerate((45.543,59.492)):
        with at(35.766,y,0,-R):
            box('rcSpace',0,.004,1.775,6.416,.059,2.694,detail=1)
            sky_dots(0,-.039,1.731,6.303,2.604,73,seed=166+v,d=2)
            text3d('航 天 英 雄 墙' if not v else '从 天 宫 到 空 间 站',0,-.064,2.773,
                  2.661 if not v else 3.438,.288,'ivory',font='bold',detail=1,depth=.013)
            for j in range(3):
                x=(j-1)*1.939
                if not v:
                    inst('rc_suit',x,-.235,1.026,scale=.787,detail=1)
                else:
                    inst('rc_flight'+str((0,3,1)[j]),x,-.098,1.576,scale=2.366,detail=1)
                title=(('神舟十一号','神舟十四号','神舟二十号') if not v else ('载人飞船','空间站','人造卫星'))[j]
                box('rcEnamel',x,-.066,.801,1.588,.049,.329,detail=1)
                text3d(title,x,-.098,.809,1.036,.137,'ivory',font='bold',detail=1)
                if not v:text3d(('2016','2022','2025')[j],x,-.106,2.314,.689,.138,'rcCeleste',detail=2)
            for xx in (-2.957,2.957):
                box('rcFoil',xx,-.066,1.761,.024,.019,2.113,detail=2)

def buoyancy_display():
    box('white',0,0,.795,1.42,1.017,.088,bevel=.021,detail=1)
    for x in (-.623,.623):box('rcCloud',x,.002,.395,.124,.83,.744,detail=1)
    box('rcEnamel',0,.153,.451,1.208,.037,.355,detail=1)
    text3d('浮力',0,.125,.454,.373,.139,'ivory',font='bold',detail=2)
    box('collision',0,0,.576,1.403,1.006,1.152,solid=True)
    box('rcSoft',0,0,.867,1.069,.614,.053,detail=1)
    box('rcSea',0,0,1.048,.984,.547,.308,detail=1)
    for s in (-1,1):
        box('rcCase',0,s*.284,1.12,1.016,.014,.456,detail=1)
        box('rcCase',s*.506,0,1.12,.014,.558,.456,detail=1)
        box('steel',0,s*.285,1.342,1.021,.018,.019,detail=2)
        box('steel',s*.508,0,1.342,.018,.566,.019,detail=2)
        for k in (-1,1):box('rcGlassline',s*.506,k*.284,1.113,.017,.016,.453,detail=2)
    for j in range(10):
        box('rcEnamel',-.375,-.303,.925+j*.038,.107 if j%5==0 else .058,.008,.009,detail=2)
    ball('#cc7052',-.191,-.028,1.231,.083,n=16,detail=1)
    box('rcOak',.188,-.047,1.212,.164,.132,.131,.156,detail=1)
    ball('steel',-.049,.137,.952,.055,n=16,detail=2)


def gallery_story():
    """Faces -Y. Local XY origin is the middle of the long museum wall."""
    captions=[('洛阳二高校友陈冬','从校园走向星空'),('2016年首次飞天','执行神舟十一号任务'),('2022年再赴太空','担任神舟十四号指令长'),('2025年第三次飞天','与乘组协作完成出舱活动')]
    # Profile panel uses an original space suit line drawing.
    box('rcEnamel',-6.70,-.028,1.95,5.20,.052,2.55,bevel=.044,detail=1)
    box('rcSpace',-6.69,-.06,1.94,5.03,.025,2.416,detail=1)
    box('white',-6.7,-.080,2.834,4.91,.022,.505,detail=1)
    text3d('共筑航天梦',-6.7,-.098,2.85,3.26,.32,'rcEnamel',font='serif',detail=1)
    with at(-7.91,-.087,1.65):
        # A stylised pressure helmet with visor. No photographs or faces on the plaque.
        cyl('ceramic',0,0,.08,.676,.032,32,rx=R,detail=1)
        cyl('rcPanel',0,-.026,.11,.574,.034,32,rx=R,detail=1)
        cyl('rcSolar',0,-.041,.17,.461,.022,32,rx=R,detail=1)
        arc('rcWhite',0,-.062,.13,.497,.014,12,axis='y',start=.48,end=1.95)
        for s in (-1,1):
            box('rcCloud',s*.622,-.02,.041,.174,.044,.37,detail=1)
            cyl('rcBaffle',s*.641,-.055,.062,.064,.012,12,rx=R,detail=2)
        box('rcBaffle',0,-.027,-.544,.953,.032,.135,detail=1)
        box('white',0,-.039,-.697,1.22,.03,.16,detail=1)
        box('red',.41,-.063,-.695,.17,.014,.111,detail=2)
    titles=['神舟十一号','神舟十四号','神舟二十号']
    for i,t in enumerate(titles):
        text3d(t,-5.645,-.085,2.32-.45*i,1.621,.134,'ivory',font='bold',detail=1)
        text3d(('2016','2022','2025')[i],-5.65,-.088,2.14-.45*i,.71,.102,'rcCeleste',detail=2)
    for j in range(2):
        s=-4.10+.28*j
        mesh('blue' if not j else 'rcEnamel',[(s,-.083,.66),(s+.42,-.083,2.03),(s+.52,-.083,3.16),(s+.12,-.083,2.81)],
             [(0,1,2),(0,2,3)],detail=1)
    text3d('胸怀航天强国梦想  强化青年使命担当',1.02,-.066,3.064,7.84,.238,
           'rcEnamel',font='bold',detail=1,depth=.035)
    colors=['rcEnamel','#477281','#b3583a','#4a7462']
    names=['成长足迹','逐梦星空','航天历程','责任担当']
    for i in range(4):
        with at(-2.00+2.076*i,-.03,1.73):
            box('rcSoft',0,0,0,1.73,.067,2.13,bevel=.026,detail=1)
            box('ivory',.03,-.043,.024,1.65,.029,2.013,bevel=.020,detail=1)
            box(colors[i],0,-.063,.751,.465,.025,.38,detail=1)
            text3d(names[i][:2],0,-.085,.826,.348,.124,'white',font='bold',detail=2)
            text3d(names[i][2:],0,-.085,.675,.348,.124,'white',font='bold',detail=2)
            for k,line in enumerate(captions[i]):
                text3d(line,0,-.067,.448-k*.128,.097*len(line),.084,'rcSpace',detail=2,depth=.003)
            for j in range(3):
                for k in range(2):
                    x=(k-.5)*.715
                    z=.078-j*.329
                    inst('rc_flight'+str((2*j+k+i)%6),x,-.067,z,detail=1)
            box('rcAzure',.013,-.068,-.89,1.61,.012,.134,detail=1)
            box('rcEnamel',-.191,-.073,-.864,1.17,.014,.064,ry=.046,detail=1)
    for i in range(3):
        for j in range(3):
            x=6.90+(i-1)*.841;z=1.772+(j-1)*.737+(.28 if i==1 else 0)
            wall_hex(x,-.05,z,.426,'rcEnamel' if (i+j)%2==1 else 'rcPanel')
            if (i+j)%2==1:sky_dots(x,-.06,z,.49,.49,9,seed=i*7+j)
            else:
                if i==1 and j==1:
                    inst('rc_suit',x,-.109,z-.244,scale=.364,detail=1)
                else:
                    inst('rc_flight'+str((i+j+1)%6),x,-.069,z,scale=.885,detail=1)
    box('rcEnamel',0,-.024,.479,18.50,.053,.056,detail=1)
    box('rcEnamel',-6.703,-.024,3.34,5.24,.05,.063,detail=1)
    box('rcEnamel',7.069,-.024,3.34,4.14,.05,.063,detail=1)
    for i in range(7):
        with at(-8.72+2.91*i,-1.35,0):
            inst('rc_vitrine',0,0,0,detail=1)
            h=.8775  # Upper surface of the white vitrine liner.
            if i==0:
                inst('rc_book',-.068,.022,h-.00369,-.164,scale=1.23,detail=1)
            elif i==1:
                box('rcCherry',0,.0,h+.055,.575,.376,.109,bevel=.015,detail=2)
                box('rcRedvelvet',0,0,h+.119,.511,.32,.017,detail=2)
                cyl('gold',0,0,h+.141,.12,.026,24,detail=2)
                cyl('brass',0,0,h+.155,.098,.007,24,detail=2)
                arc('gold',0,0,h+.161,.077,.004,24,d=2)
            elif i==2:
                inst('rc_sat',0,0,h+.17,.3,scale=.215,detail=1)
                cyl('steel',0,0,h+.07,.018,.14,12,detail=2)
            elif i==3:
                box('rcSoft',.01,.01,h+.048,.60,.46,.093,detail=2)
                box('rcFoil',.0,.0,h+.118,.218,.217,.143,detail=2)
                photovoltaic(0,.0,h+.201,.228,.225,small=True)
                for s in (-1,1):box('rcPanel',s*.196,0,h+.111,.133,.273,.036,detail=2)
            elif i==4:
                # Centre the asymmetric panel span, not the hull, within the glass.
                inst('rc_station',.028,.113,h+.162,-.24,scale=.104,detail=1)
                cyl('steel',.028,.113,h+.071,.008,.142,12,detail=2)
            elif i==5:
                inst('rc_kit1',0,-.016,h,-.3,scale=.81,detail=1)
            else:
                inst('rc_rocket1',-.129,0,h,scale=.195,detail=1)
                inst('rc_rocket0',.132,.01,h,scale=.165,detail=1)
            box('ivory',.0,-.294,.901,.242,.093,.036,rx=.143,detail=2)

def floor_exhibit(a):
    box('white',0,0,.796,1.42,1.02,.087,bevel=.026,detail=1)
    for x in (-.62,.62):
        box('rcCloud',x,0,.396,.131,.804,.747,detail=1)
        box('rcEnamel',x,0,.041,.149,.861,.082,detail=1)
    box('rcEnamel',0,.09,.45,1.217,.055,.414,detail=1)
    text3d(('力学' if a==2 else '电路'),0,.056,.465,.43,.115,'ivory',font='bold',detail=2)
    box('collision',0,0,.428,1.42,1.02,.854,solid=True)
    if a==2:
        for y in (-.154,.154):
            path('steel',[(-.47,y,.863),(-.47,y,1.318),(.47,y,1.318),(.47,y,.863)],.014,n=10,detail=1)
        for x in (-.47,.47):
            for y in (-.154,.154):
                cyl('rcSoft',x,y,.86,.034,.044,14,detail=2)
                ball('steel',x,y,1.318,.017,n=12,detail=2)
            rod('steel',(x,-.154,1.318),(x,.154,1.318),.011,10,detail=2)
        for j,x in enumerate(lin(-.29,.29,6)):
            for y in (-.154,.154):cyl('rcSoft',x,y,1.317,.017,.016,12,ry=R,detail=2)
            interact('pendulum',x,0,1.317,proto='rc_bob',group='rc_cradle',index=j,count=6,
                     length=.381,radius=.058,scale=1,axis=[0,1,0])
        view('cradle','牛顿摆',(-.219,-1.261,1.62),(0,0,1.077),fov=64,area='陈冬科技馆',
             note='学校报道提及力学实验。这里用六球牛顿摆演示碰撞和动量传递，装置形制按用途设计。')
    else:
        for i in (-1,1):inst('rc_kit1',i*.28,-.08,.842,scale=.846,detail=1)
    box('rcEnamel',.507,-.32,.886,.304,.176,.022,rx=.44,detail=2)
    box('rcFold',.507,-.25,.887,.263,.017,.091,detail=2)
    text3d(('牛顿摆' if a==2 else '电路'),.507,-.327,.901,.162,.043,'white',font='bold',depth=.002,detail=2,rx=.44-R)

def gallery_chandelier():
    # Planet sizes and distances are for exhibition display.
    for x,y,z,s,m in [(38.7,58.2,5.79,.55,'rcSun'),(40.7,58.9,5.57,.18,'rcBluestone'),
                      (42.3,58.6,5.05,.21,'#d9aa64'),(44.2,58.45,5.22,.40,'rc_earth'),
                      (46.3,58.6,5.15,.26,'#b5613c'),(48.7,58.41,5.12,.68,'rc_jupiter'),
                      (51.1,57.9,5.47,.56,'rc_saturn'),(53.5,55.6,5.03,.363,'#72b7c1'),
                      (54.4,52.5,5.10,.31,'#4c6898')]:
        rod('rcCasement',(x,y,z+s*.92),(x,y,9.10),.0046,n=6,detail=2)
        if m.startswith('rc_'):inst(m,x,y,z,.28,scale=s,detail=1)
        else:ball(m,x,y,z,s,n=22,detail=1)
    for x,y,z,r,s in ((54.39,61.15,4.86,-.31,.81),(38.83,49.62,5.38,1.05,.70),(51.3,44.7,5.16,-.43,.78)):
        inst('rc_sat',x,y,z,r,scale=s,detail=1)
        rod('frame',(x,y,z+.225),(x,y,9.12),.004,6,detail=2)
    inst('rc_station',46.7,51.3,5.2,-.378,scale=1.11,detail=1)
    for u,v in ((-1.8,-1.12),(1.8,-1.12),(0,1.56)):
        with at(46.7,51.3,5.2,-.378):rod('frame',(u*1.11,v*1.11,.12),(u*1.11,v*1.11,3.91),.006,detail=2)
    for x,y,z in ((52.6,62,5.73),(41.8,44.1,4.83),(54.9,48.1,5.87)):
        rod('frame',(x,y,z),(x,y,9.12),.004,detail=2)
        ball('rcMoon',x,y,z,.318,n=20,detail=1)

def space_plinth(x,y,z):
    # Cylindrical display, with the core model held by an inclined yoke.
    with at(x,y,z,-R):
        cyl('rcEnamel',0,0,.083,1.25,.166,48,solid=True,detail=1)
        cyl('white',0,0,.378,1.13,.43,48,r2=.912,solid=True,detail=1)
        cyl('rcSpace',0,0,.657,1.209,.155,48,solid=True,detail=1)
        cyl('rcSignal',0,0,.73,1.21,.024,48,detail=1)
        cyl('ceramic',0,0,.78,1.186,.08,48,solid=True,detail=1)
        cyl('alu',-.278,0,.889,.048,.144,16,detail=2)
        cyl('brass',-.278,0,.832,.099,.032,24,detail=2)
        arc('brass',0,0,1.596,.698,.018,48,axis='y',start=1.162,end=4.304,d=1)
        for j,a in enumerate(lin(1.162,4.304,37)):
            r=.651 if j%3==0 else .669
            rod('brass',(r*cos(a),0,1.596+r*sin(a)),(.691*cos(a),0,1.596+.691*sin(a)),.004,6,detail=2)
        rod('brass',(-.298,0,.908),(.298,0,2.284),.014,12,detail=1)
        tilt=radians(23.44)
        interact('globe',0,0,1.596,proto='rc_earth',scale=.627,axis=[sin(tilt),0,cos(tilt)])
        view('globe','地球仪',(.031,-2.032,1.62),(0,0,1.524),fov=68,area='陈冬科技馆',
             note='地球仪按航天展陈用途补建。海岸线依据 Natural Earth，转轴倾斜约 23.44°。')
        for a in (0,pi):
            with at(0,0,0,a):
                box('rcEnamel',0,-.982,.901,.72,.248,.056,rx=.24,detail=2)
                text3d('地   球',0,-1.21,.645,.35,.095,'white',font='bold',detail=2)

def build():
    materials()
    standard_prototypes()
    science_prototypes()
    with proto('rc_vitrine'):science_case()
    with proto('rc_bob'):
        for y in (-.154,.154):rod('rcCasement',(0,y,0),(0,0,-.381),.0023,n=8,detail=1)
        ball('steel',0,0,-.381,.058,n=24,detail=1)
    auditorium_art()
    for i in range(6):
        with proto('rc_flight'+str(i)):flight_tile(i)
    houde()
    museum()
    artwing()
    lecture_hall()

def maker_lab():
    """Classroom behind the public satellite programme sign."""
    import satellite_table
    satellite_table.prepare(work_table,front_chair)
    part('陈冬科技馆 · 创客教室')
    with at(58,35,M):
        clear=F[1]-T-M
        # Room width 10.86; split the teaching area from cases and displays.
        for i,t in enumerate((0.,10.5,26.2,37.0)):
            if i in (1,2):
                divider((0,t),(10.86,t),0,[(8.7,1.34,None)],height=clear,m='rcAzure',skirt=None)
        for y,h in ((5.2,9.8),(18.3,15.4),(31.4,10.2)):
            box('rcAzure',10.695,y,.46,.08,h,.92,detail=1)
        # Display wall at the long side, under the real room's roller shades.
        for j in range(4):
            y=12.63+3.68*j
            with at(10.63,y,1.65,-R):
                inst('rc_cosmos',0,0,0,detail=1)
                rod('alu',(-1.828,-.042,1.307),(1.828,-.042,1.307),.022,detail=2)
                for x in (-1.81,1.81):rod('alu',(x,-.035,1.32),(x,-.035,-1.29),.012,detail=2)
                if j==1:
                    for i,k in enumerate('中国航天'):
                        text3d(k,-.67,-.067,.776-i*.359,.28,.283,'white',font='brush',detail=1)
                    rod('rail',(.51,-.022,.25),(.51,-.153,.25),.017,10,detail=2)
                    inst('rc_sat',.51,-.212,.25,.04,scale=.48,detail=1)
                elif j==2:
                    for i,t in enumerate(('我们的征程是','星辰大海')):
                        text3d(t,0,-.07,.425-i*.311,1.63,.171,'white',detail=1)
                else:
                    box('rcEnamel',0,-.048,.036,1.18,.013,.73,rz=0,detail=2)
                    for i in (-1,1):
                        box('rcCeleste',i*.72,-.057,.045,.244,.012,.66,detail=2)
        for x in (.27,5.33):
            for y in (12.34,24.35):
                with at(x,y,0):
                    box('white',0,0,clear*.5,.477,.477,clear,solid=True)
                    for face in range(4):
                        with at(0,0,0,face*R):
                            rise=.121 if face%2==0 else -.121
                            for nm,zb,bw in [('rcEnamel',1.50,.181),('rcPanel',1.203,.068)]:
                                mesh(nm,[(-.241,-.241,zb+rise-bw/2),(.241,-.241,zb-rise-bw/2),
                                         (.241,-.241,zb-rise+bw/2),(-.241,-.241,zb+rise+bw/2)],[(0,1,2,3)],detail=1)
                    box('rcEnamel',0,0,clear-.158,.97,.97,.083,detail=1)
                    box('white',0,0,clear-.215,.938,.938,.103,detail=1)
        for i in range(47):
            x=.22+i*.222
            box('rcPale',x,18.35,clear-.099,.082,15.42,.17,detail=2)
        for x in (1.38,3.81,6.25,8.69):
            for y in (12.01,15.4,18.4,21.4,24.78):
                box('rcDay',x,y,clear-.196,.085,1.52,.047,detail=1)
        for y in (14.61,18.46,22.22):
            for x in (2.65,7.43):
                for u in (x-.244,x+.244):cyl('rcDay',u,y,clear-.207,.274,.065,6,detail=1)
        # Front teaching screen and a bright blue cabinet.
        display(4.40,26.0,1.753,3.28,1.84,title='卫 星 工 程',tag='八一 07 星')
        inst('rc_clock',1.73,25.94,2.61,detail=1)
        inst('rc_ac',8.72,25.882,2.68,detail=1)
        for i in (0,1):
            y=14.32+7.91*i
            x=5.04
            with at(x,y,0):
                for k in (-1,1):
                    inst('satDesk',k*1.18,0,0,detail=1)
                    for j in (-1,1):
                        for q in (1,2,3):
                            u=k*(.40+.766*(q-1));v=.841*j
                            if (i,k,j,q)==(0,-1,-1,2):
                                interact('chair',u,v,.468)
                            else:
                                seat(u,v,0,pi if j==1 else 0,'satChair',
                                     i==1 and k==-1 and j==-1 and q==2)
                satellite_table.dress(i)
                if i==0:interact('book',1.685,-.258,.781,rz=-.078)
        for y in (12.5,14.5,16.5,18.5,20.5,22.5,24.5):
            box('white',10.07,y,.429,1.025,1.986,.831,solid=True,detail=1)
            box('rcCloud',10.07,y,.864,1.025,1.988,.047,detail=1)
            for i in (-1,1):
                inst('rc_case',10.046,y+i*.438,.89,-R,detail=1)
                box('steel',9.54,y+i*.116,.53,.028,.033,.215,detail=2)
        for y in (5.0,31.3):
            for x in (3.35,7.44):
                for delta in (-1.57,1.57):
                    with at(x,y+delta,0):
                        inst('rc_table',0,0,0,detail=1)
                        inst('rc_monitor',-.296,.153,.76,detail=2)
                        inst('rc_kit1',.596,-.105,.76,detail=1)
                        for u in (-.43,.43):seat(u,-.842,0,0,'rc_whitechair')
            panel_grid(2.36,y-2.99,8.33,y+2.99,0,3,3,power=183,lroom=clear)
        for y in (13.98,21.83):light(5.27,y,clear-.29,362,'#f7fcff',5.10,sy=4.2,when='always')
        view('maker','卫星创客教室',(1.51,11.38,1.62),(6.16,15.55,1.39),fov=76,area='陈冬科技馆',
             note='蓝色墙板、条形吊顶、白蓝火箭模型、卫星套装和桌面实验按 2024、2026 年参观照片搭建。')
        door_button(.163,16.46,0,-R,radius=7.7)

def exhibit_hall():
    part('陈冬科技馆 · 中庭')
    for x in lin(29.4,68.1,44):box('rcGrout',x,53.5,M+.00064,.005,33.40,.0012,detail=1)
    for y in lin(36.85,70.15,38):box('rcGrout',48.75,y,M+.00084,40.36,.005,.0016,detail=1)
    with at(0,0,M):
        g=F[1]-M-T
        # Counterpart walls and two doors connect the learning stations to the atrium.
        divider((35.90,64.08),(35.90,41.92),0,[(11.8,5.68,None)],height=g,skirt=None)
        divider((35.90,41.92),(58.,41.92),0,[(2.01,2.84,None),(20.05,2.84,None)],height=g,skirt=None)
        divider((35.90,64.08),(58.,64.08),0,[(1.10,1.76,None),(21.07,1.70,None)],height=g,skirt=None)
        divider((58.,72),(58.,35),0,[(6.1,1.69,'实验区'),(18.65,2.64,''),(30.6,1.69,'实验区')],
                height=g,style='glass',skirt=None,openfrac=.77)
        box('ivory',57.899,53.35,2.918,.052,6.89,.805,detail=1)
        with at(57.863,53.35,0,-R):
            text3d('中国青少年科普卫星工程',0,-.05,3.04,5.37,.285,'rcEnamel',font='bold',detail=1,depth=.027)
            text3d('CHINA YOUTH SCIENCE POPULARIZATION SATELLITE PROJECT',0,-.05,2.798,5.12,.087,'rcEnamel',detail=2)
            box('rcFoil',-3.32,-.051,2.36,1.18,.035,.59,bevel=.015,detail=2)
            text3d('卫星工程实践基地',-3.32,-.073,2.41,.98,.091,'rcSpace',detail=2)
            for side in (-1,1):
                for i in range(3):
                    x=(4.27+i*1.374)*side
                    box('rcEnamel',x,-.035,1.656,1.26,.052,2.008,detail=1)
                    box('ivory',x,-.071,1.40,1.19,.018,1.38,detail=1)
                    text3d(('观测','设计','验证')[i] if side<0 else ('太空','通信','遥感')[i],x,-.071,2.365,.58,.175,'white',detail=2)
                    for j in range(8):box('rcFold',x,-.089,1.914-.086*j,.935 if j%3 else .785,.011,.016,detail=2)
                    box('rcPanel',x,-.11,.945,.885,.024,.337,detail=2)
        with at(46.94,63.99,0):gallery_story()
        astronaut_gallery()
        with at(50.46,56.41,0,pi+.042):buoyancy_display()
        with at(47,42.024,0,pi):
            box('rcEnamel',0,.002,1.684,14.92,.038,3.154,detail=1)
            for i in range(4):inst('rc_cosmos',-5.511+3.674*i,-.038,1.625,detail=1)
            text3d('火 箭 家 族',0,-.101,2.732,3.433,.366,'white',font='bold',detail=1)
            box('rcCloud',0,-1.27,.155,12.12,1.87,.310,solid=True,detail=1)
            box('rcPanel',0,-1.27,.322,12.166,1.876,.036,detail=1)
            for i,x in enumerate(lin(-5.06,5.06,7)):
                sz=(1.13,1.25,1.44,1.71,1.38,1.15,1.09)[i]
                inst('rc_rocket'+str(i%2),x,-1.164,.34,scale=sz,detail=1)
                box('rcBirch',x,-1.928,.39,.59,.311,.084,rx=.187,detail=2)
                text3d('0'+str(i+1),x,-2.21,.186,.19,.142,'rcEnamel',detail=2)
        for cy in (46.35,59.88):
            with at(36.,cy,0,R):
                box('rcSpace',0,0,1.70,5.93,.031,2.35,detail=1)
                sky_dots(0,-.029,1.76,5.78,2.20,55,seed=int(cy))
                text3d('天 和  ·  问 天  ·  梦 天' if cy<50 else '中 原 号  ·  八 一 07 星',
                       0,-.059,2.51,3.80,.242,'white',font='bold',detail=1)
                for k in (-1,1):
                    cyl('rcAzure',k*1.697,-.044,1.54,.573,.035,36,rx=R,detail=1)
                    arc('rcSignal',k*1.697,-.064,1.54,.49,.009,30,axis='y',h=.245)
                    cyl('ivory',k*1.697,-.078,1.54,.182,.031,28,rx=R,detail=1)
                inst('rc_sat',0,-.237,1.60,scale=.645,detail=1)
        for i,(x,y) in enumerate(((54.55,49.45),(54.55,56.63)),2):
            with at(x,y,0,(-.24 if i%2==0 else pi+.16)):floor_exhibit(i)
        for x in (42.12,51.92):
            for y in (46.13,59.86):
                cyl('rcCeleste',x,y,2.774,.319,5.548,n=24,solid=True,detail=1)
                cyl('rcPorcelain',x,y,.076,.342,.152,n=24,detail=1)
                for i in range(13):
                    a=i*2.4
                    with at(x,y,0,a):
                        z0=.5+i*.372
                        if i%3==2:
                            outline=[(0,-.322,z0)]
                            for k in range(10):
                                r=.062 if k%2==0 else .027
                                outline.append((r*sin(k*pi/5),-.322,z0+r*cos(k*pi/5)))
                            mesh('rcWhite',outline,[(0,(k+1)%10+1,k+1) for k in range(10)],detail=2)
                        else:
                            cyl('rcWhite',0,-.318,z0,.024+.013*(i%3),.012,8,rx=R,detail=2)
                box('rcPale',x,y,5.562,1.01,1.01,.12,detail=1)
        for y in (46.13,59.86):
            box('rcPale',47,y,5.737,22.22,.419,.269,detail=1)
            box('rcDay',47,y,5.589,18.21,.097,.031,detail=1)
            for x in (42.12,51.92):
                box('rcPale',x,y,6.978,.255,.255,2.325,detail=1)
        for x in (42.12,51.92):box('rcPale',x,53,5.728,.319,22.22,.264,detail=1)
        space_plinth(46.70,53.86,0)
        gallery_chandelier()
        for x,y in ((40.3,53.1),(52.9,52.3),(47.,44.92),(47.,61.0)):
            light(x,y,5.35,527,'#fff7eb',4.9,sy=4.5,when='always')
        for x,y in ((43.75,62.28),(51.02,62.28)):
            light(x,y,4.173,137,'#fff2dc',4.3,sy=1.35,when='always')
        for x,y in ((36.75,43.4),(36.8,62.83),(56.88,43.22),(56.94,62.93)):
            inst('rc_plant',x,y,0,scale=1.059,detail=1)
        view('museum','陈冬科技馆中庭',(36.99,53.41,1.62),(46.86,54.21,3.21),fov=85,area='陈冬科技馆',
             note='展墙、悬吊行星、卫星与展柜参考校方参观照片。空间站模型、展品间距和部分装饰为推测。')
        view('vitrines','航天足迹展',(56.38,60.69,1.62),(45.1,63.1,1.68),fov=72,area='陈冬科技馆',
             note='蓝色立体字、四栏展板和橙色底座依据公开实景，柜中藏品按航天主题设计。')
        view('orbit','天和与群星',(44.52,56.27,1.62),(46.92,51.42,4.27),fov=76,area='陈冬科技馆',
             note='借悬吊模型俯看卫星与天体。模型采用展示比例。')

def museum_stair():
    with at(33.42,69.45,0,pi):
        for i,(base,top) in enumerate(((M,F[1]),(F[1],F[2]))):
            mid=(base+top)/2
            stairs((1.09,9.6,base),(1.09,4.525,mid),1.997,12 if i==0 else 13)
            deck(.03,.045,4.37,4.525,mid,m='stair',thickness=.217)
            stairs((3.31,4.525,mid),(3.31,9.6,top),1.997,12 if i==0 else 13)
            cross((.04,.085),(4.36,.085),mid,'rcPale',1.14,.165)
            for x in (.07,4.33):
                rail((x,.18,mid),(x,4.53,mid))
            box('light',2.19,1.98,mid+3.655,1.22,.131,.045,detail=1)
        rail((.054,9.6,F[2]),(2.18,9.6,F[2]))
        for x in (.03,4.37):
            cross((x,.015),(x,9.6),M,'ivory',F[3]-T-M,.145)
        for z in F[1:3]:
            rail((.03,0,z),(4.37,0,z))

def museum():
    part('陈冬科技馆 · 内院入口')
    landing_cut=(29.02,59.85,33.42,69.45)
    void=(35.90,41.92,58.,64.08)
    g=F[1]-M-T
    openings=[(39.3,35,43.4,36.8),(39.3,70.2,43.4,72)]
    deck(28.5,35,69,72,M,openings,m='rcRosestone',thickness=M+.06)
    for y0,y1 in ((35,36.80),(72,70.20)):
        stairs((41.35,y0,Z),(41.35,y1,M),4.10,4,rails='none',wall=True)
    deck(28.5,35,69,72,F[1],[void,landing_cut])
    deck(28.5,35,35.9,72,F[2],[landing_cut])
    deck(35.9,35,69,72,F[2],[void],m='roof')
    deck(28.5,35,35.9,72,F[3],m='roof')
    parapet(35.9,35,69,72,F[2],sides='es',lip=.083)
    parapet(28.5,35,35.9,72,F[3],sides='we',lip=.095)
    # Main window rhythm and low porch, directly informed by the museum stair photo.
    ribbon((28.52,72),(28.52,58),M,.88,2.99,top=g,bay=4.62)
    ribbon((28.52,46.30),(28.52,35),M,.88,2.99,top=g,bay=4.1)
    curtain_door((28.52,58),(28.52,46.30),M,5.77,2.91,h=g-.45,opened=.78)
    cross((28.52,46.3),(28.52,58),M+g-.45,'rcPorch',.45,.25)
    for y in (46.47,57.80):
        posts(28.48,y,M,F[1]-T,.45,'chalk')
    for z in F[1:3]:
        ribbon((28.52,72),(28.52,35),z,1.05,2.97,bay=4.747,pier=.268)
        box('chalk',28.51,53.5,z-.118,.24,37,.287)
    text3d('陈冬科技馆',28.349,52.34,F[1]+.323,5.90,.676,'rcNameplate',-R,font='bold',depth=.086,detail=0)
    deck(26.95,46.20,28.50,58.08,M,m='stair',thickness=M-.018)
    stairs((24.87,52.14,Z),(26.95,52.14,M),11.88,4,rails='none',wall=True)
    for x in (20.91,24.73):
        for y in (39.8,63.83):
            posts(x,y,Z,F[1]-.28,.396,'rcPorch')
    for y in (39.8,63.83):
        box('rcPorch',24.14,y,F[1]-.321,8.43,.375,.57)
        box('rcPorch',24.14,y,F[2]-.321,8.43,.375,.57)
    for x in (20.91,24.73):
        for y in (39.8,63.83):
            posts(x,y,F[1]-.28,F[2]-.29,.386,'rcPorch')
    for y in (47.22,57.92):
        inst('rc_plant',29.54,y,M,scale=1.2,detail=1)
        light(31.8,y,M+2.91,103,'#fff6e8',3.6,sy=4.5,when='always')
        inst('rc_panel',31.81,y,M+2.954,detail=1)
    light(32.42,52.23,M+3.105,181,'#fff6e6',4.83,sy=4.89,when='always')
    light(41.38,38.32,M+3.015,221,'#fff6ed',5.89,sy=4.26,when='always')
    light(41.28,69.45,M+3.01,195,'#fff6ee',6.38,sy=4.16,when='always')
    ribbon((69,35),(69,72),M,.90,2.86,top=g,glass='tint',bay=4.95)
    ribbon((69,35),(69,72),F[1],.90,3.21,glass='tint',bay=4.95)
    ribbon((35.9,35),(35.9,72),F[2],.965,3.23,bay=4.5)
    # Skylight sits over a continuous upper gallery.
    part('陈冬科技馆 · 采光顶与回廊')
    for a,b in [((35.9,41.92),(58,41.92)),((58,41.92),(58,64.08)),
                ((58,64.08),(35.9,64.08)),((35.9,64.08),(35.9,41.92))]:
        rail((*a,F[1]),(*b,F[1]),h=1.18,mat='rcCasement')
        cross(a,b,F[1]-.325,'ivory',.345,.193)
        cross(a,b,F[2]-.225,'chalk',.942,.212)
    for i in range(8):
        y=41.92+i*2.77
        box('panel',46.95,y,9.107,22.25,.158,.358,detail=0)
        box('white',46.95,y,8.928,22.29,.224,.039,detail=1)
        box('glass',46.95,y+1.385,9.231,22.14,2.761,.037)
    for x in lin(35.90,58,15):
        box('frame',x,53,9.239,.056,22.17,.112,detail=1)
    for x in lin(36,68,6):roof_vent(x,69.07,F[2])
    for x in (30.1,34.67):roof_vent(x,51.61,F[3])
    hatch(32.25,66.80,F[3])
    for x in (38.6,42.6,46.65,50.70,54.75):
        for y in (39.12,66.92):
            inst('rc_panel',x,y,F[2]-.654,detail=1)
            inst('rc_panel',x,y,F[1]-.654,detail=1)
    view('gallery','二楼星空回廊',(55.22,40.09,F[1]+1.62),(44.25,55.1,4.44),fov=75,area='陈冬科技馆',
         note='二层金属细栏、通高空间和悬挂天体见于参观照片，采光顶轮廓参考建成航拍。')
    for x in (29.6,37.15,60.40,67.7):
        for y in (35.77,70.92):inst('rc_plant',x,y,F[1],detail=1)
    part('陈冬科技馆 · 楼梯与实验室')
    museum_stair()
    for i,z in enumerate(F[1:3]):
        divider((33.59,35),(33.59,57.73),z,[(4.1,1.38,'技术实验室'),(15.63,1.38,'研习室')],style='white',glaze=True)
        for y in (46.45,57.70):
            cross((28.6,y),(33.56,y),z)
        for j,y in enumerate((40.84,52.91)):
            for k in (-3.42,0,3.42):
                inst('rc_desk',31.17,y+k,z,detail=1)
                inst('rc_monitor',31.02,y+k+.06,z+.76,detail=2)
                seat(31.16,y+k-.738,z)
            panel_grid(30.38,y-3.52,32.13,y+3.52,z,2,3,power=105)
            inst('rc_ac',31.49,46.23 if not j else 57.49,z+3.04,detail=1)
    next_pc=1
    for x in (60.17,65.19):
        for y in [38.12,43.52,48.92,54.32,59.72,65.12,69.5]:
            if 48.92<=y<=59.72 or (x<62 and y==43.52):
                furnishings.museum_machines(x+1.01,y,F[1],next_pc)
                next_pc+=8
                continue
            inst('rc_table',x+1.01,y,F[1],detail=1)
            for k in (-.5,.5):
                for j in (-1,1):seat(x+1.01+k,y+.828*j,F[1],pi if j==1 else 0,'rc_whitechair')
            inst('rc_kit0',x+1.01,y-.072,F[1]+.76,detail=1)
    divider((58.91,35.1),(58.91,71.83),F[1],[(3.51,2.25,'科学教室'),(32.24,2.25,'科学教室')],glaze=True)
    panel_grid(60.1,37.04,67.38,70.31,F[1],3,9,power=398)
    for y in (38.28,66.70):
        for x in (37.65,46.24,50.36,54.65):
            inst('rc_desk',x,y,M,detail=1)
            inst('rc_kit0' if y>60 else 'rc_kit1',x,y,M+.76,detail=1)
            seat(x,y-.80,M,0,'rc_whitechair')
    view('lab_entry','科技馆内院',(20.16,49.99,1.80),(28.66,51.91,3.435),fov=82,area='资源中心',
         note='门头、四级台阶、金属字与浅色窗带取自校园活动实景。')
    maker_lab()
    exhibit_hall()

def garden_bed(x,y,w,l,*,seed=1,m='lawn',top=.22,shrubs=True):
    rng=random.Random(seed)
    box('rcStone',x,y,top/2,w,l,top,solid=True,bevel=.022)
    box(m,x,y,top+.006,w-.24,l-.24,.016,detail=1)
    if m=='lawn':
        # Follow the rim of each existing raised bed. Leave the trim clear
        # and keep the original sequence of shrubs and other placements.
        nx,ny=max(1,round(w/2.8)),max(1,round(l/2.8))
        dx,dy=(w-.402)/nx,(l-.402)/ny
        for j in range(nx):
            for k in range(ny):
                code=(j+2*k+seed)%5
                a=x+dx*(j+.5-.5*nx);b=y+dy*(k+.5-.5*ny)
                h=.077+.006*code
                v=.1182/(h*3)
                S.setdefault('flora',[]).append(['grassfield' if code%2 else 'grassd',
                    *pt(a,b,top+.012),h,pi*(code%2),0,v*dx,3,v*dy])
    if shrubs:
        # Broken bands of leaves, with a clear patch down the middle for trees.
        for s in (-1,1):
            n=ceil(l/.58)
            for v in lin(y-l/2+.37,y+l/2-.37,n):
                u=x+s*(w/2-.388)+rng.uniform(-.07,.07)
                species=rng.choice(('boxwood','boxwood','hedge','red','sedge'))
                S.setdefault('flora',[]).append([species,*pt(u,v,top+.012),rng.uniform(.414,.669),
                    rng.uniform(0,2*pi),rng.uniform(-.072,.072),rng.uniform(.87,1.122),1])
            for u in lin(x-w/2+.868,x+w/2-.868,round(w/.443)-2):
                v=y+s*(l/2-.419)+rng.uniform(-.071,.066)
                species=rng.choice(('tuft','sedge','sedge','red'))
                S['flora'].append([species,*pt(u,v,top+.012),rng.uniform(.226,.444),rng.uniform(0,2*pi),0,1.0,2])

def stone_bench(x,y,z,angle=0):
    with at(x,y,z,angle):
        for dx in (-.743,.743):box('granite',dx,0,.184,.184,.515,.368,detail=1)
        for dy in lin(-.246,.246,5):
            box('rcOak',0,dy,.422,1.979,.106,.108,bevel=.009,detail=1)
        box('collision',0,0,.241,1.98,.586,.482,solid=True)

def public_sculpture():
    import houde_plaza
    houde_plaza.build()

def _houde_pane(a,b,base,head,tilt=0.):
    # Local y=0 at the centre of the wall. An awning opens at the lower edge.
    span=b-a
    mid=.5*(a+b)
    h=head-base
    rx=-tilt
    def at_height(d):
        return -.032-d*sin(tilt),head-d*cos(tilt)
    y,z=at_height(h/2)
    box('blueglass',mid,y,z,span-.060,.016,h-.059,rx=rx)
    for e in (a+.023,b-.023):
        box('hdReveal',e,y,z,.046,.073,h,rx=rx)
    for d in (.022,h-.022):
        u,v=at_height(d)
        box('hdReveal',mid,u,v,span-.07,.084,.046,rx=rx)
    if tilt:
        u,v=at_height(h-.021)
        box('hdLip',mid,u-.041,v,span,.017,.034,rx=rx,detail=1)
        for e in (a+.031,b-.031):
            u,v=at_height(h*.77)
            beam('rcCasement',(e,.004,head-.49*h),(e,u,v),.019,.024,detail=2)
    elif h>1.:
        box('rcCasement',a+.057,-.058,z,.017,.048,h-.079,detail=2)

def _houde_opening(a,b,z,sill,head,n,*,pivot=(),blind=False,divider=.0):
    # Each opening has its own masonry reveals. Header vents are on the two
    # bays immediately adjoining the green stair in the plaza photograph.
    width=b-a
    with at(a,20,z):
        box('collision',width/2,0,G/2,width,.226,G,solid=True)
        for lo,hi in ((0,sill),(head,G)):
            if hi>lo:
                box('hdFacadeStone',width/2,0,(hi+lo)/2,width,.228,hi-lo)
        box('hdCourse',width/2,-.035,sill-.012,width,.196,.033,bevel=.003,detail=1)
        for edge in (.072,width-.072):
            box('hdFacadeStone',edge,0,(sill+head)*.5,.144,.228,head-sill)
        s=.138
        if blind:
            s=1.023
            ww=s-.137
            box('hdReveal',.137+ww*.5,.003,(sill+head)/2,ww,.047,head-sill)
            for t in lin(sill+.052,head-.059,8):
                box('rcCasement',.137+ww*.5,-.037,t,ww-.012,.074,.046,rx=-.51,detail=1)
        q=(width-.138-s)/n
        for j in range(n):
            left=s+q*j
            if j>0 and divider:
                box('hdFacadeStone',left,0,(sill+head)/2,divider,.228,head-sill)
            x0=left+(divider/2 if j else 0)
            x1=left+q-(divider/2 if j+1<n else 0)
            angle=.322 if j in pivot else 0.
            if head-sill>1.39:
                _houde_pane(x0,x1,sill,head-.796)
                _houde_pane(x0,x1,head-.795,head,angle)
            else:
                _houde_pane(x0,x1,sill,head,angle)

def _houde_screen(x0,x1,z):
    # Narrow standing seams with a darker line at the top of each metal cheek.
    w=x1-x0
    xc=(x0+x1)*.5
    with at(0,0,z):
        box('hdFacadeStone',xc,20.034,G/2,w,.159,G,solid=True)
        box('hdRib',xc,19.924,2.029,w,.089,3.542)
        num=max(1,round(w/.108))
        for j in range(num):
            box('hdLip',x0+(j+.5)*w/num,19.863,2.029,.019,.039,3.543,detail=1)
        for x in (x0+.013,x1-.013):
            box('rcCasement',x,19.892,2.03,.027,.135,3.566,detail=1)
        box('hdReveal',xc,19.896,3.828,w,.128,.059,detail=1)

def _north_plinth(x,length,z):
    # Carry the same lightly variegated stone around the entrance reveal.
    n=round(length/.731)
    w=length/n
    box('hdDark',x,19.878,z+.177,length,.096,.354)
    for i in range(n):
        box('hdBase'+'BCABACA'[i%7],x-length/2+(i+.5)*w,19.817,z+.177,
            w-.006,.026,.349,bevel=.003,detail=1)

def _houde_trim():
    # The upper wall has flush floor bands. A continuous horizontal sunshade
    # runs across the ground floor, distinct from the single projecting balcony.
    for z in F[1:3]:
        box('hdCourse',44.218,19.852,z+.008,49.525,.249,.532,bevel=.009)
        box('rcBluestone',44.218,19.786,z-.254,49.500,.085,.020,detail=1)
    a=19.44;b=68.98
    z=F[1]-.811
    box('hdReveal',(a+b)*.5,19.790,z+.325,b-a,.077,.670)
    for t in lin(.033,.626,7):
        box('rcBaffle',(a+b)*.5,19.682,z+t,b-a,.175,.038,rx=.226,bevel=.004)
    for x in lin(a+.023,b-.023,26):
        box('hdLip',x,19.694,z+.330,.046,.219,.711,detail=1)
    for t in (-.029,.695):
        box('hdFacadeStone',(a+b)*.5,19.725,z+t,b-a+.035,.349,.102,bevel=.005)
    # Glass door and threshold remain at their original coordinates.
    deck(31.467,18.280,33.742,20,F[1],m='rcPorch',thickness=.342,soffit='concrete')
    cross((31.569,18.311),(31.569,19.876),F[1],'hdFacadeStone',1.316,.203)
    cross((31.469,18.374),(31.941,18.374),F[1],'hdFacadeStone',1.316,.188)
    box('hdCourse',31.569,19.087,F[1]+1.328,.218,1.588,.037,detail=1)
    rail((31.939,18.375,F[1]),(33.674,18.375,F[1]),1.177,mat='rcCasement',step=.109,r=.012)
    rail((33.674,18.375,F[1]),(33.674,19.888,F[1]),1.177,mat='rcCasement',step=.109,r=.012)
    # Coping and fine joints on the roof edge.
    box('hdLip',42.,19.882,F[3]+.427,54.197,.092,.045,detail=1)
    for x in lin(18.75,67.54,11):
        cyl('hdReveal',x,19.88,F[3]+.481,.041,.103,n=10,detail=1)
    box('hdFacadeStone',42.,19.871,F[3]+.061,54.321,.193,.657)
    box('hdFacadeStone',14.896,27.493,F[3]+.063,.126,15.060,.656)
    # The end of the west gallery is open where the double bridge meets it.
    for z in F[1:3]:
        box('hdCourse',15.183,32.003,z-.289,.366,4.792,.667)
        box('concrete',15.540,32.003,z-.551,.600,4.792,.515,detail=1)
        for y in (29.659,34.341):
            box('rcCasement',15.061,y,z+.602,.051,.052,1.181,detail=1)
    box('hdFacadeStone',15.078,34.827,6.355,.234,.346,12.334,solid=True)

def north_wall(z,i):
    if i==0:
        _houde_trim()
        _houde_opening(19.47,23.708,z,2.549,3.284,3)
        for a,b in ((23.708,26.914),(26.914,30.142),(30.142,33.300)):
            _houde_opening(a,b,z,.944,3.286,3)
        # This stretch has sill-height glazing in the high gate reference.
        for a,b in zip(lin(33.30,41.70,4),lin(33.30,41.70,4)[1:]):
            _houde_opening(a,b,z,.944,3.286,3)
        _north_plinth(37.50,8.446,z)
        for a,b in zip(lin(41.70,64.41,7),lin(41.70,64.41,7)[1:]):
            _houde_opening(a,b,z,.938,3.281,3)
        ribbon((64.41,20),(68.99,20),z,.595,3.19,m='rcPale',glass='tint')
        _north_plinth(26.373,13.795,z)
        _north_plinth(55.36,27.22,z)
    elif i==1:
        _houde_opening(19.47,21.973,z,2.990,3.847,1,pivot=(0,),blind=True)
        _houde_opening(21.973,24.490,z,2.990,3.847,2,pivot=(1,))
        _houde_opening(24.490,31.73,z,2.990,3.847,6)
        curtain_door((31.73,20),(33.4,20),z,.835,1.60,h=G,opened=.12)
        for a,b in zip(lin(33.40,69.,6),lin(33.40,69.,6)[1:]):
            _houde_screen(a,a+3.92,z)
            _houde_opening(a+3.92,b,z,1.068,3.840,3)
    else:
        _houde_opening(19.470,23.027,z,2.929,3.857,2,pivot=(0,),blind=True)
        _houde_screen(23.027,26.918,z)
        _houde_opening(26.918,30.084,z,1.076,3.857,2,pivot=(1,),divider=.212)
        for a,b in zip(lin(30.084,69.,6),lin(30.084,69.,6)[1:]):
            _houde_screen(a,a+4.71,z)
            _houde_opening(a+4.71,b,z,1.076,3.857,2,divider=.212)
    # Slight relief in the solid portions of the side wall.
    for y in (20.2,29.59,34.8):
        posts(68.84,y,z,z+G,.321,'rcPorch')
    ribbon((68.97,20.2),(68.97,29.43),z,.83,3.08,m='rcPale')
    if i:
        ribbon((68.97,29.43),(68.97,35.0),z,.905,3.232,m='rcPale')
    else:curtain_door((68.97,29.43),(68.97,35),z,2.64,2.62)
    box('chalk',68.95,27.5,z+G+.126,.257,15.04,.255)

def career_panel(i):
    """Original diagrams for the career-planning themes named by the school."""
    box('rcCasement',0,0,1.58,1.10,.038,1.40,detail=1)
    box('ivory',0,-.025,1.58,1.051,.014,1.345,detail=1)
    colors=('rcEnamel','#2a786d','#a45132','#4b628e','#bd9144','#68937f')
    c=colors[i]
    box(c,0,-.042,2.048,1.027,.026,.328,detail=1)
    text3d(('生涯彩虹图','梦想地图','家族职业树','学业规划书')[i],0,-.063,2.05,.846,.152,
          'white',font='bold',detail=2)
    text3d(('认识自我','探索方向','了解职业','安排行动')[i],0,-.049,1.724,.458,.097,c,detail=2)
    box('#c6d9db',0,-.048,1.313,.871,.016,.586,detail=1)
    if i==0:
        for k in range(5):
            vs=[]
            for a in lin(0,pi,18):
                for r in (.115+.048*k,.154+.048*k):
                    vs.append((r*cos(a),-.061,1.179+r*sin(a)))
            mesh(colors[(k+2)%6],vs,[(j,j+1,j+3,j+2) for j in range(0,len(vs)-2,2)],detail=2)
        box('white',0,-.068,1.154,.734,.011,.028,detail=2)
    elif i==1:
        pts=[(-.32,1.189),(-.189,1.434),(.021,1.309),(.191,1.498),(.327,1.237)]
        for p,q in zip(pts,pts[1:]):
            beam('rcCasement',(p[0],-.062,p[1]),(q[0],-.062,q[1]),.014,.018,detail=2)
        for k,(x,z) in enumerate(pts):
            cyl(colors[k],x,-.071,z,.070,.011,14,rx=R,detail=2)
            cyl('white',x,-.078,z,.038,.007,12,rx=R,detail=2)
    elif i==2:
        box('rcWalnut',0,-.062,1.309,.029,.011,.413,detail=2)
        for side in (-1,1):
            for k in range(2):
                x=side*(.173+.094*k)
                z=1.467-.135*k
                beam('rcOak',(0,-.062,z-.123),(x,-.062,z),.023,.017,detail=2)
                cyl(colors[1+2*k],x,-.072,z,.087,.016,14,rx=R,detail=2)
        cyl(colors[4],0,-.077,1.514,.063,.017,13,rx=R,detail=2)
    else:
        for k in range(4):
            z=1.155+.113*k
            box('white',-.272,-.062,z,.083,.009,.083,detail=2)
            if k>1:
                path(colors[1],[(-.308,-.073,z),(-.276,-.073,z-.024),(-.223,-.073,z+.037)],.009,6,detail=2)
            w=.419+.047*cos(2.048*k)
            box(colors[3],-.139+w/2,-.062,z,w,.011,.023,detail=2)


def corridor_displays(x0,y,z,n=4,rz=0):
    for i in range(n):
        u=(i-.5*(n-1))*1.23
        inst('rc_career'+str(i%4),x0+cos(rz)*u,y+sin(rz)*u,z,rz,detail=1)

def reading_island(x,y,z,n=3,style='rc_whitechair',seat_at=-1,action=False):
    with at(x,y,z):
        for i in range(n):
            u=(i-.5*(n-1))*2.35
            inst('rc_table',u,0,0,detail=1)
            for s in (-1,1):
                for dx in (-.559,.559):
                    if i==seat_at and s<0 and dx<0 and action:
                        interact('chair',u+dx,-.848,.463)
                    else:
                        seat(u+dx,s*.848,0,pi if s>0 else 0,style,i==seat_at and s>0 and dx>0)
            box('rcFold',u,0,.806,2.315,.083,.097,detail=2)
            box('rcCloud',u,0,1.013,.026,.026,.377,detail=2)
            box('rcCasement',u,0,1.226,1.28,.107,.064,detail=2)
            box('light',u,0,1.190,1.23,.079,.014,detail=2)
            inst('rc_book',u+.59,-.302,.768,.09,scale=.83,detail=2)
        if action:interact('book',0,.253,.783,rz=.23)

def conference_protos():
    # The exchange photo shows black mesh-backed chairs on both sides.
    with proto('rc_meshseat'):
        box('rcBlackCloth',0,0,.452,.504,.469,.085,bevel=.028,detail=1)
        box('rcSoft',0,-.211,.782,.512,.046,.566,rx=.097,bevel=.023,detail=1)
        box('rcWeave',0,-.183,.803,.462,.017,.481,rx=.097,bevel=.008,detail=1)
        box('rcWeave',0,-.238,.803,.469,.012,.484,rx=.097,bevel=.008,detail=2)
        for side in (-1,1):
            x=.242*side
            path('rcSoft',[(x,-.224,.53),(x,-.173,.639),(x,.094,.639),(x,.142,.455)],.015,n=6,detail=2)
            box('rcPiano',x,-.029,.652,.044,.293,.022,bevel=.009,detail=2)
            path('frame',[(x*.89,-.136,.418),(x*.89,-.181,.047),(x*.89,-.157,.022),(x*.89,.187,.022),
                          (x*.89,.206,.045),(x*.89,.161,.418)],.015,n=6,detail=1)
            for dy in (-.147,.155):
                box('rubber',x*.89,dy,.015,.036,.052,.029,detail=2)
        box('collision',0,-.012,.355,.487,.453,.71,solid=True)
    with proto('rc_gooseneck'):
        # Sloped control panel, push switch, flexible gooseneck and foam cap.
        box('rcPiano',0,0,.012,.139,.173,.024,bevel=.008,detail=2)
        box('rcSoft',0,.009,.029,.132,.141,.025,rx=.149,bevel=.008,detail=2)
        box('rcScreen',0,-.013,.041,.077,.046,.005,rx=.149,detail=3)
        box('rcCloud',0,-.061,.027,.051,.016,.005,detail=3)
        box('rcGreen',.049,-.059,.027,.011,.006,.005,detail=3)
        cyl('black',0,.041,.059,.015,.037,10,detail=2)
        path('rcSoft',[(0,.041,.074),(0,.029,.104),(0,-.026,.133),(0,-.206,.190)],.0054,n=7,detail=2)
        rod('dark',(0,-.178,.181),(0,-.214,.193),.008,n=8,detail=2)
        rod('rcBlackCloth',(0,-.204,.190),(0,-.287,.216),.0165,n=10,r2=.015,detail=2)
        ball('rcBlackCloth',0,-.287,.216,.015,n=8,detail=2)
    with proto('rc_hotcup'):
        cyl('ceramic',0,0,.051,.027,.102,14,r2=.039,detail=2)
        cyl('white',0,0,.102,.041,.004,16,detail=2)
        cyl('#71503b',0,0,.104,.034,.002,16,detail=2)
        cyl('rcGlassline',0,0,.065,.036,.016,12,r2=.037,detail=3)
    with proto('rc_sideaudio'):
        box('rcPiano',0,.135,0,.109,.185,.294,detail=2)
        box('rcSoft',0,0,0,.298,.231,.718,bevel=.014,detail=1)
        box('rcWeave',0,-.12,.002,.264,.018,.679,bevel=.006,detail=2)
        box('rcCloud',0,-.132,-.281,.089,.005,.024,detail=3)
        for v in (-.161,.121):
            for u in (-.109,.109):
                cyl('black',u,-.134,v,.005,.009,6,rx=R,detail=3)

def conference_screen(y):
    # Rebuild the small school facade graphic in the exchange photo as geometry.
    # A black letterbox surrounds a panoramic view of the gate under blue sky.
    with at(0,y,1.866):
        W=3.646;D=2.051
        box('rcSoft',0,.118,.0,W+.212,.229,D+.212,bevel=.012,detail=1)
        box('rcCloud',0,.022,.0,W+.176,.036,D+.182,bevel=.007,detail=1)
        box('rcPiano',0,.014,.0,W+.034,.032,D+.038,bevel=.006,detail=1)
        box('rcScreen',0,-.003,0,W,.004,D,detail=1)
        def shape(col,idx,pts):
            vs=[((u-.5)*W,-.0054-idx*.0012,(.5-v)*D) for u,v in pts]
            mesh(col,vs,[(0,j,j+1) for j in range(1,len(vs)-1)],detail=1)
        def strip(col,idx,u,v,s,h):
            shape(col,idx,[(u,v),(u,v+h),(u+s,v+h),(u+s,v)])
        for k,cl in enumerate(('rcVideo1','rcVideo2','rcVideo3','rcVideo4')):
            strip(cl,0,.002,.136+.18*k,.996,.181)
        shape('rcBrightGlass',1,[(.005,.18),(.005,.805),(.668,.705),(.668,.647)])
        shape('rcVideo4',2,[(.00,.275),(.00,.808),(.675,.697),(.66,.404),(.244,.166)])
        for k in range(4):
            v=.244+k*.147
            u=.435+k*.069
            shape('rcCloud',3,[(.006,v),(.006,v+.033),(.665,u+.026),(.665,u)])
            for j in range(8):
                a=.074+.070*j; ratio=a/.665
                strip('rcLed',4,a,v+(u-v)*ratio+.049,.040-.013*ratio,.070-.044*ratio)
        for j in range(4):strip('rcRosewood',5,.016,.353+j*.095,.035,.061)
        shape('rcVideo4',3,[(.615,.62),(.615,.725),(.961,.729),(.96,.659),(.78,.612)])
        strip('rcVideo1',4,.727,.636,.137,.043)
        for a,v in ((.909,.636),(.952,.624),(.969,.655),(.639,.625)):
            ball('rcSpruce',(a-.5)*W,-.009,(.5-v)*D,.068,sy=.003,sz=.104,n=8,detail=2)
        shape('rcBrightGlass',5,[(.0,.83),(.31,.85),(.795,.706),(.593,.704)])
        interact('screen',0,-.018,.0,w=W,h=D,slide='lesson')

def conference_room(x0,z):
    # January 2026 Jiyuan Education Bureau exchange report, first image.
    # Local +Y is the screen direction, local -X opens to the corridor.
    with at(x0,24.85,z,-R):
        w=4.61;end=14.30;h=3.700
        # Warm acoustic panels with narrow seams and a pale timber plank floor.
        box('rcAsh',0,7.27,.005,9.32,14.3,.010,detail=1)
        for x in lin(-4.46,4.46,36):
            box('rcOak',x,7.27,.011,.002,14.3,.001,detail=3)
        box('ivory',0,7.25,h+.061,9.40,14.4,.122,detail=1)
        for x in (-w,w):
            spans=[(.08,14.38)] if x>0 else [(.08,12.576),(14.046,14.38)]
            for a,b in spans:
                with at(x,(a+b)/2,0,R if x<0 else -R):
                    L=b-a
                    box('rcSand',0,.032,1.86,L,.063,3.72,detail=1)
                    box('rcOak',0,-.007,.069,L,.017,.113,detail=2)
                    for u in lin(-L/2,L/2,max(2,round(L/.965)+1))[1:-1]:
                        box('rcLinen',u,-.003,1.911,.006,.005,3.543,detail=2)
            box('rcLinen',x-(1 if x>0 else -1)*.022,7.26,h-.055,.049,14.32,.048,detail=1)
        box('rcSand',-4.602,13.311,3.053,.022,1.480,1.302,detail=1)
        box('rcSand',0,.103,1.87,9.29,.047,3.74,detail=1)
        box('rcPear',0,end+.094,1.875,9.375,.188,3.75,detail=1)
        for x in (-4.16,-3.04,-2.02,2.02,3.04,4.16):
            box('rcOak',x,end-.006,1.762,.009,.009,3.523,detail=2)
        box('rcOak',0,end-.015,.087,9.356,.036,.155,detail=2)
        box('rcSand',0,13.972,3.496,9.37,.713,.522,detail=1)
        box('rcLinen',0,13.966,3.232,9.27,.661,.012,detail=2)
        for side in (-1,1):
            inst('rc_sideaudio',4.448*side,11.33 if side<0 else 11.628,2.806,-side*(R-.24),detail=1)
        inst('rc_ac',4.471,12.94,3.207,-R,scale=1.064,detail=1)
        # Four parallel strips, central pair joined at both ends.
        for x in (-3.381,-1.468,1.468,3.381):
            box('rcCloud',x,7.286,h-.010,.085,10.80,.021,detail=1)
            box('rcDay',x,7.286,h-.023,.057,10.77,.010,detail=1)
        for y in (1.901,12.671):
            box('rcCloud',0,y,h-.010,2.89,.085,.021,detail=1)
            box('rcDay',0,y,h-.023,2.881,.057,.010,detail=1)
        for y in (4.16,10.45):
            for x in (-2.48,2.48):
                cyl('rcBaffle',x,y,h-.009,.043,.017,12,detail=2)
                cyl('rcPorcelain',x,y,h-.019,.035,.009,12,detail=2)
            light(0,y,h-.113,130,'#fff8ef',6.79,sy=4.28,when='always')
        cyl('rcCloud',0,8.24,h-.013,.075,.030,14,detail=2)
        cyl('white',0,8.24,h-.041,.059,.036,12,r2=.083,detail=2)
        conference_screen(14.178)
        # Audio rack by the front wall, illuminated channel indicators.
        box('rcPiano',3.901,13.842,.575,.716,.648,1.13,solid=True,detail=1)
        for j in range(9):
            hz=.126+.106*j
            box('rcWeave',3.901,13.504,hz,.619,.028,.093,detail=2)
            box('rcCasement',3.688,13.484,hz,.122,.015,.022,detail=2)
            box('rcSignal' if j%3==0 else 'rcGreen',4.073,13.485,hz,.069,.016,.018,detail=2)
        box('rcCase',3.901,13.459,.575,.654,.009,1.073,detail=2)
        box('rcPorcelain',-2.537,14.264,1.863,.48,.049,.346,detail=1)
        for k in range(3):
            box('rcCasement',-2.537,14.238,1.927-.064*k,.298,.006,.018,detail=2)
        furnishings.meeting()
        view('meeting','三层会议室',(.757,1.0,1.62),(-.142,10.943,.983),fov=70.45,area='厚德楼',
            note='大屏、麦克风、顶灯参照 2026 年交流实拍。桌椅和茶水柜按丰李学校大会议室采购规格绘制，楼层与摆法为推测。')

def faculty_room(x0,x1,y0,z,nx=3,ny=3,*,meeting=False,lead=False,office=None):
    if meeting:
        conference_room(x0,z)
        return
    elif office:
        import faculty
        faculty.place(x0,x1,y0,z,admin=office=='admin')
    else:
        for j,u in enumerate(lin(x0+2.10,x1-2.10,nx)):
            for k,v in enumerate(lin(y0+1.91,y0+6.77,ny)):
                inst('rc_desk',u,v,z,detail=1)
                seat(u,v-.716,z,0,'rc_armchair',lead and j==0 and k==0)
                inst('rc_monitor',u-.27,v+.075,z+.76,detail=1)
                inst('rc_book',u+.506,v-.12,z+.764,-.11,scale=.75,detail=2)
        for j,v in enumerate(lin(y0+1.8,y0+7.67,5)):
            inst('rc_stack'+str(j%3),x1-.40,v,z,-R,detail=1)
        inst('rc_plant',x0+.61,y0+8.756,z,detail=1)
        inst('rc_waste',x1-.489,y0+.65,z,detail=1)
    inst('rc_ac',x0+.217,y0+3.42,z+3.125,R,detail=1)
    inst('rc_clock',x1-.135,y0+4.92,z+3.199,-R,detail=1)
    panel_grid(x0+1.97,y0+1.993,x1-1.98,y0+7.28,z,max(2,nx),ny,power=177)

def commons(x0,x1,y0,z,variants=False):
    """Bright open lounge with alcoves, panels and a reading table."""
    for x in (x0+2.54,x1-2.54):
        for j in (-1,1):
            seat_mat='rc_sofa' if j==1 else 'rc_sofa2'
            inst(seat_mat,x,y0+3.11+j*1.16,z,pi if j==1 else 0,detail=1)
        box('rcBirch',x,y0+3.11,z+.409,1.392,.645,.065,solid=True,bevel=.015,detail=1)
        for s in (-1,1):
            box('rcStone',x+.485*s,y0+3.11,z+.19,.109,.535,.38,detail=1)
        inst('rc_book',x-.196,y0+3.11,z+.451,.35,detail=2)
        inst('rc_plant',x+1.526,y0+.972,z,detail=1)
    reading_island(.5*(x0+x1),y0+6.86,z,2 if x1-x0<12 else 3,seat_at=0,action=variants)
    if x1-x0>13:
        for j in range(5):
            inst('rc_stack'+str(j%3),x1-.398,y0+2.23+j*1.204,z,-R,detail=1)
    panel_grid(x0+1.4,y0+1.97,x1-1.4,y0+7.23,z,4,3,power=242)
    inst('rc_ac',x0+.224,y0+3.45,z+3.28,R,detail=1)

def houde_lobby():
    # The second 2026-01-16 exchange photograph shows an oak-coloured floor,
    # green folded side curtains, high windows and dark blue teacher mottos.
    box('rcAsh',0,-.08,.004,8.168,9.35,.008,detail=1)
    for j,y in enumerate(lin(-4.60,4.42,47)):
        box('rcOak',0,y,.009,8.142,.002,.001,detail=3)
        for x in (-2.5+.28*(j%5),.35+.28*(j%5)):
            box('rcOak',x,y,.009,.003,.184,.001,detail=3)
    for side in (-1,1):
        # The exchange photograph shows an opening under the blue lettering.
        # Continue into the reading area here. Its exact destination is inferred.
        spans=((-4.735,4.735),) if side==-1 else ((-4.735,-4.52),(-.12,4.735))
        for a,b in spans:
            box('ivory',side*4.050,(a+b)/2,G/2,.181,b-a,G,detail=1)
            box('rcStone',side*3.951,(a+b)/2,.065,.023,b-a,.113,detail=2)
        if side==-1:inst('rc_plant',side*3.38,-3.94,.008,scale=1.16,detail=1)
        if side==-1:inst('rc_sofa2',-3.369,1.734,.008,-R,detail=1)
        else:inst('rc_sofa2',-1.825,3.445,.008,pi,detail=1)
        # Tied-back curtain stacks stand clear of the glass door's swept area.
        for j in range(9):
            x=side*(1.699+j*.053)
            y=-4.698+.025*cos(j*pi)
            box('rcCurtain',x,y,1.256,.067,.062,2.435,rz=.20*cos(j*pi),bevel=.012,detail=2)
        box('rcCloud',side*2.726,-4.788,2.511,2.42,.084,.045,detail=2)
        box('rcCurtainTrim',side*1.907,-4.644,1.155,.507,.030,.079,detail=2)
    box('ivory',0,-4.868,2.738,8.221,.150,.372,detail=1)
    box('rcBaffle',0,-4.812,2.557,8.236,.059,.032,detail=1)
    with at(0,-4.752,0,pi):exit_sign(0,0,2.728)
    for x in lin(-3.790,3.79,8):
        box('rcBaffle',x,-4.846,3.224,.035,.036,.61,detail=2)
    box('ivory',4.050,-2.32,3.053,.181,4.40,1.774,detail=1)
    box('rcAsh',4.177,-2.32,2.172,.474,4.40,.028,detail=1)
    for v in (-4.513,-.127):
        box('rcAsh',4.177,v,1.081,.474,.023,2.162,detail=2)
    with at(3.947,-2.32,.425,-R):
        for j in range(4):
            # Shallow gilded concentric arcs on the upper-right of the sign.
            arc=[]
            for k in range(19):
                a=pi+.5*pi*k/18
                arc.append((2.18+(.352+j*.078)*cos(a),-.009,3.485+(.352+j*.078)*sin(a)))
            path('rcLinen',arc,.009,6,detail=2)
        text3d('四 有 好 老 师',0,-.021,3.143,2.794,.396,'rcSignBlue',font='bold',depth=.042,detail=1)
        for j,a in enumerate((('理想信念','道德情操'),('扎实学识','仁爱之心'))):
            for i,label in enumerate(a):
                x=-2.086+2.221*i
                h=2.621-.520*j
                path('rcSignBlue',[(x+.201*cos(k*pi/18),-.013,h+.204*sin(k*pi/18)) for k in range(36)],
                     .013,6,detail=2,closed=True)
                text3d('有',x,-.022,h,.288,.295,'rcSignBlue',font='bold',depth=.028,detail=1)
                text3d(label,x+1.005,-.024,h,1.441,.290,'rcSignBlue',font='bold',depth=.028,detail=1)
        box('rcMaple',-.043,-.014,1.764,4.58,.022,.018,detail=1)
        for i in (-1,1):
            for j in range(6):
                x=i*(2.130-.123*j)
                ball('rcLinen',x,-.008,1.779,.092,sy=.012,sz=.113-.015*j,n=10,detail=2)
    # The tea counter and timber steps are furnished by faculty_hub.py.
    for y in (-3.55,.03,3.166):
        for x in (-2.48,0,2.48):
            cyl('rcCloud',x,y,G-.032,.097,.037,12,detail=1)
            cyl('rcWhite',x,y,G-.055,.066,.014,12,detail=1)
    light(0,-.67,G-.212,176,'#fff8eb',5.44,sy=6.58,when='always')

def roof_edges(x0,y0,x1,y1,z,h,edges,wh):
    # Dark waterproof upstand, narrow drip and continuous cap with butt joints.
    for edge,a,b in [('n',(x0,y0),(x1,y0)),('e',(x1,y0),(x1,y1)),
                        ('s',(x1,y1),(x0,y1)),('w',(x0,y1),(x0,y0))]:
        if edge not in edges:continue
        L=dist(a,b)
        with frame2(a,b,z):
            box('rcFlashing',L/2,.109,.068,L,.034,.135,detail=1)
            box('rcPlinth',L/2,-.104,h-.036,L,.028,.033,detail=1)
            box('rcCloud',L/2,0,h+.056,L+.083,.105+wh,.027,detail=1)
            box('rcBaffle',L/2,-.110,h+.025,L,.021,.048,detail=2)
            n=max(1,round(L/1.98))
            for k in range(1,n):
                box('rcCasement',k*L/n,0,h+.071,.009,.105+wh,.007,detail=2)

def vent_cowl(x,y,z,paired=False):
    with at(x,y,z):
        wide=.877 if paired else .565
        box('rcFlashing',0,0,.013,wide+.143,.643,.026,detail=1)
        box('concrete',0,0,.077,wide,.516,.114,detail=1)
        for a in ((-.19,.19) if paired else (0,)):
            cyl('rcPlinth',a,0,.156,.179,.061,14,detail=1)
            cyl('rcZn',a,0,.294,.128,.27,16,detail=1)
            cyl('rcCloud',a,0,.367,.139,.034,16,detail=1)
            cyl('rcCasement',a,0,.461,.155,.18,16,detail=1)
            for j in range(4):
                cyl('rcZn',a,0,.395+.044*j,.180,.019,16,r2=.157,detail=2)
            cyl('rcBaffle',a,0,.579,.201,.057,16,r2=.129,detail=1)
            cyl('rcCloud',a,0,.614,.125,.016,16,detail=2)

def condenser():
    """A compact split-system outdoor unit on two isolation rails.
    Radiator fins and the fan guard use flat strips to keep the mesh light.
    """
    box('rcFlashing',0,0,.012,.998,.546,.023,detail=1)
    for x in (-.303,.303):
        box('rcPorch',x,0,.070,.124,.463,.096,detail=1)
        box('rcSoft',x,0,.128,.085,.378,.029,detail=2)
        box('rcBaffle',x,0,.158,.119,.416,.039,detail=1)
    box('rcHvCase',0,0,.519,.887,.389,.687,solid=True,bevel=.009)
    box('rcCloud',0,0,.873,.907,.409,.032,bevel=.004)
    box('rcPlinth',0,.006,.195,.898,.392,.042,detail=1)
    box('rcHvFin',0,.201,.527,.842,.014,.586)
    for s in (-1,1):
        box('rcHvFin',s*.449,.026,.519,.014,.289,.567)
    def strips(m,quads):
        vs=[p for q in quads for p in q]
        mesh(m,vs,[(j,j+1,j+2,j+3) for j in range(0,len(vs),4)],detail=2)
    fins=[]
    for x in lin(-.399,.399,22):
        fins.append([(x,.211,.233),(x,.211,.823),(x+.011,.211,.823),(x+.011,.211,.233)])
    for s in (-1,1):
        for z in lin(.261,.770,11):
            fins.append([(s*.457,.043-.137*s,z),(s*.457,.043+.137*s,z),
                         (s*.457,.043+.137*s,z+.012),(s*.457,.043-.137*s,z+.012)])
        box('rcHvCase',s*.462,.057,.519,.014,.024,.584,detail=2)
    strips('rcHvEdge',fins)
    for x in (-.375,0,.375):
        box('rcHvCase',x,.217,.52,.024,.016,.605,detail=2)
    # Shroud, blades, outer retaining ring and wire guard in the front plane.
    with at(-.097,-.20,.529):
        n=24
        def circle(r,depth,a):return (r*cos(a),depth,r*sin(a))
        outer=[circle(.281,0,j*2*pi/n) for j in range(n)]
        mesh('rcHvFin',outer,[(0,i,i+1) for i in range(1,n-1)],detail=1)
        fins=[];grille=[]
        for j in range(4):
            a=j*pi/2
            fins.append([circle(.034,-.003,a),circle(.227,-.003,a-.343),
                         circle(.257,-.003,a+.221),circle(.046,-.003,a+.76)])
        strips('rcHvEdge',fins)
        for r,w in [(.279,.011),(.237,.004),(.151,.004)]:
            for i in range(n):
                a=i*2*pi/n;b=(i+1)*2*pi/n
                grille.append([circle(r-w,-.012,a),circle(r,-.012,a),circle(r,-.012,b),circle(r-w,-.012,b)])
        for i in range(14):
            a=i*2*pi/14
            grille.append([circle(.042,-.013,a-.054),circle(.273,-.013,a-.009),
                           circle(.273,-.013,a+.009),circle(.042,-.013,a+.054)])
        strips('rcCloud',grille)
        cyl('rcBaffle',0,-.017,0,.053,.021,10,rx=R,detail=1)
    box('rcCloud',.239,-.203,.52,.009,.011,.627,detail=1)
    box('rcHvEdge',.343,-.204,.736,.129,.012,.044,detail=1)
    box('rcFlashing',.347,-.203,.443,.090,.009,.115,detail=2)
    # Refrigerant and condensation lines leave the service panel together.
    for i,(d,m,r) in enumerate(((.047,'rcCloud',.027),(-.031,'rcPipe',.019))):
        z=.412-.122*i
        cyl('rcFoil',.461,d,z,.031,.038,6,ry=R,detail=2)
        path(m,[(.476,d,z),(.527,d,z),(.562,d,z-.04),
                (.562,.187,.126),(.532,.391,.101),(.403,.562,.102)],r,5,detail=2)

def pipe_stack():
    box('rcFlashing',0,0,.013,.379,.379,.026,detail=1)
    cyl('rcPorch',0,0,.147,.146,.251,12,r2=.123,detail=1)
    cyl('rcPipe',0,0,.357,.085,.209,12,detail=1)
    cyl('rcCasement',0,0,.702,.054,.548,10,detail=1)
    for z in (.249,.511,.918):
        cyl('rcBaffle',0,0,z,.073,.046,10,detail=2)
    cyl('rcCloud',0,0,.990,.076,.048,12,r2=.066,detail=1)
    cyl('rcSoft',0,0,1.015,.045,.004,10,detail=2)

def hvac_roofs():
    z=F[3]
    mat('rcHvCase','d8e1e4',.41,.28,kind='metal',scale=1.4)
    mat('rcHvFin','263b40',.39,.49,kind='metal',scale=.52)
    mat('rcHvEdge','667d80',.34,.41,kind='metal',scale=.41)
    mat('rcPipe','51595c',.58,.09,kind='rubber',scale=.67)
    with proto('rc_condenser'):condenser()
    with proto('rc_riser'):pipe_stack()
    # The north-gate oblique and central-axis stills show three pairs along
    # the long parapet, then a fourth group at the junction with Houde.
    def bank(x,y,rot,offsets):
        with at(x,y,z,rot):
            start=offsets[0]-.512;end=offsets[-1]+.889
            mid=(start+end)/2
            for dx in offsets:inst('rc_condenser',dx,0,0)
            # Exposed pipework, cable tray returns and saddle clamps.
            for j,(d,r,m) in enumerate(((.533,.029,'rcCloud'),(.598,.022,'rcPipe'))):
                rod(m,(start,d,.10),(end,d,.10),r,6,detail=1)
                rod(m,(end,d,.10),(end,d,.027),r,6,detail=2)
            box('rcBaffle',mid,.701,.087,end-start,.098,.052,detail=1)
            box('rcCloud',mid,.701,.117,end-start,.101,.017,detail=2)
            for u in lin(start+.102,end-.111,max(2,ceil((end-start)/1.41)+1)):
                box('rcFlashing',u,.633,.034,.113,.312,.067,detail=2)
                box('rcBaffle',u,.633,.139,.032,.277,.016,detail=2)
            box('rcPlinth',end,.644,.029,.181,.321,.056,detail=1)
    for ay,by in ((36.731,39.745),(45.62,49.011),(57.87,61.526)):
        bank(29.489,by,-R,(0,by-ay))
    for ax,bx in ((29.594,30.749),(47.704,48.859),(56.817,57.972),(65.551,66.706)):
        bank(ax,33.486,0,(0,bx-ax))
    bank(39.788,33.486,0,(0,))
    # The shorter shadows beyond the glass atrium indicate a few more units.
    for x in (51.521,58.374,65.874):bank(x,80.966,0,(0,))
    # A narrow service run follows the inside edge, leaving the centre clear.
    for x in (30.324,30.413):
        rod('rcCloud' if x<30.4 else 'rcPipe',(x,35.13,z+.112),(x,68.80,z+.112),.035,7,detail=1)
    box('rcCasement',30.551,51.96,z+.089,.151,33.681,.061,detail=1)
    box('rcBaffle',30.551,51.96,z+.131,.164,33.681,.024,detail=1)
    for y in lin(35.26,68.23,19):
        box('rcFlashing',30.454,y,z+.039,.364,.095,.076,detail=2)
        box('rcBaffle',30.454,y,z+.155,.351,.041,.019,detail=2)
    for x in (19.16,23.59):
        inst('rc_riser',x,20.758,z)
        box('rcCloud',x,20.37,z+.057,.151,.461,.069,detail=1)
    for x,y in ((24.665,32.12),(29.685,68.371),(34.231,46.82)):
        inst('rc_riser',x,y,z,detail=1)
    # Low access covers read as warm rectangles between the front risers.
    for x,y in ((25.946,31.970),(51.976,29.306),(60.556,30.427)):
        with at(x,y,z):
            box('rcCasement',0,0,.022,1.231,.963,.044,detail=1)
            box('rcStone',0,0,.06,1.180,.926,.044,detail=1)
            for dx in (-.347,.347):box('rcCloud',dx,0,.092,.043,.201,.019,detail=2)
    # The small black slots are visible against the white corner coping.
    for y in lin(21.236,33.836,6):
        box('rcPipe',15.034,y,z+.454,.095,.721,.017,detail=1)
        for s in (-1,1):
            box('rcBaffle',15.018,y+s*.368,z+.483,.246,.036,.083,detail=2)
    # Additional caps on the high wing behind the glazed gallery.
    roof_edges(35.90,72,69,85,z,.43,'ne',.236)


def service_roofs():
    z=F[3]
    roof_edges(15,20,69,35,z,.385,'new',.27)
    roof_edges(15,20,28.5,35,z,.385,'s',.27)
    roof_edges(35.9,20,69,35,z,.385,'s',.27)
    roof_edges(28.5,35,35.9,72,z,.43,'we',.20)
    hvac_roofs()
    for x in (16.97,20.25,24.38,30.13,34.60,39.21,44.51,50.01,55.47,61.04,67.09):
        with at(x,21.175,z):
            box('rcFlashing',0,0,.017,.374,.374,.032,detail=2)
            cyl('rcZn',0,0,.099,.079,.166,12,detail=1)
            cyl('rcCasement',0,0,.355,.037,.362,10,detail=1)
            cyl('rcCloud',0,0,.547,.049,.026,10,detail=1)
    for x in lin(17.47,67.07,9):
        box('rcFlashing',x,27.43,z+.005,.017,14.51,.01,detail=2)
    for y in (24.89,29.69):
        box('rcFlashing',42.03,y,z+.005,53.44,.014,.009,detail=2)
    for y in lin(38.20,70.2,7):
        box('rcFlashing',32.20,y,z+.006,7.089,.016,.012,detail=2)
    for x in (17.10,23.54,26.82,44.97,52.86,61.74):
        vent_cowl(x,33.65,z,x>50)
    # Small air terminals around the parapet; clear the bridge ends.
    for x in (15.18,24.30,40.12,53.87,68.82):
        for y in (20.16,34.84):
            cyl('rcCasement',x,y,z+.687,.013,.587,8,detail=2)
            cyl('rcCloud',x,y,z+1.068,.006,.211,6,detail=3)
    for y in (20.235,34.765):
        for u,v in (((15.12,68.88),) if y<21 else ((15.12,28.35),(36.09,68.88))):
            rod('rcCasement',(u,y,z+.547),(v,y,z+.547),.009,n=6,detail=2)

def diagonal_facade():
    # Oblique flight photo. A blue-grey diagonal metal face caps the far end
    # of the museum court, wrapping onto the darker art-wing gallery.
    x0=15.043;split=19.871;x1=28.408
    low=F[1]+.206;mid=F[2]-.302;high=F[3]+.206
    y=71.852
    for a,b,c,d in [(x0,split,mid,high),(split,x1,low,high)]:
        box('rcDuskMetal',(a+b)/2,y,(c+d)/2,b-a,.070,d-c,detail=0)
        box('rcCasement',(a+b)/2,y-.025,c+.035,b-a,.104,.067,detail=1)
        # Continue the same sloped seams across the two-height wall.
        tangent=.753
        for k in range(-8,16):
            origin=x0+.933*k
            t0=max(c-low,(a-origin)/tangent)
            t1=min(d-low,(b-origin)/tangent)
            if t1-t0<.06:continue
            u=origin+t0*tangent;v=origin+t1*tangent
            beam('rcZincBlue',(u,y-.055,low+t0),(v,y-.055,low+t1),.056,.103,detail=1)
            beam('rcDuskJoint',(u+.058,y-.046,low+t0),(v+.058,y-.046,low+t1),.024,.018,detail=1)
            for r in (.281,.557):
                u0=origin+r;t2=max(c-low,(a-u0)/tangent);t3=min(d-low,(b-u0)/tangent)
                if t3-t2>.055:
                    beam('rcZincBlue',(u0+t2*tangent,y-.045,low+t2),(u0+t3*tangent,y-.045,low+t3),.021,.020,detail=2)
    for x in (x0,x1):
        box('rcDuskJoint',x,y-.021,(mid+high)/2,.045,.11,high-mid,detail=1)
    box('rcZincBlue',.5*(x0+x1),y-.017,high+.067,x1-x0+.10,.146,.135,detail=1)
    box('rcDuskMetal',15.014,72.07,(mid+high)/2,.18,.456,high-mid,detail=1)
    box('rcDuskJoint',24.148,y-.072,low+.156,8.548,.063,.027,detail=1)


def houde():
    part('厚德楼 · 外廊')
    for j,z in enumerate(F):
        deck(15,20,69,35,z,((15,20,19.4,29.6),(64.42,20,68.82,29.60)) if 0<j<3 else (),
             'roof' if j==3 else 'tile')
    parapet(15,20,69,35,F[3],sides='new',h=.385,lip=.046)
    parapet(15,20,28.5,35,F[3],sides='s',h=.385,lip=.205)
    parapet(35.9,20,69,35,F[3],sides='s',h=.385,lip=.205)
    steps_well(15,20,green=True)
    steps_well(64.42,20)
    for x in (19.71,28.49,38.91,48.105,59.31,66.02):
        roof_vent(x,27.5,F[3])
    hatch(65.24,29.93,F[3])
    service_roofs()
    public_sculpture()
    for i,z in enumerate(F[:3]):
        part(f'厚德楼 · {i+1}层')
        north_wall(z,i)
        if i==0:
            divider((19.48,29.65),(64.42,29.65),z,[(4.94,2.22,'成长指导室'),(18.02,8.40,None),
                    (33.41,2.26,'开放阅览室')],style='glass',glaze=True,openfrac=.58)
            cross((33.30,20.1),(33.30,29.57),z,'rcPale')
            cross((41.70,20.1),(41.70,20.46),z,'rcPale')
            cross((41.70,24.86),(41.70,29.57),z,'rcPale')
            cross((41.70,20.46),(41.70,24.86),z+2.166,'rcPale',G-2.166)
            commons(19.5,33.3,20.1,z,True)
            # The eight tables and high/low stacks are furnished in study_rooms.py.
            panel_grid(44,22,62.5,27.16,z,5,3,power=285)
            with at(37.5,24.98,z):houde_lobby()
            view('houde','厚德楼门厅',(37.054,27.491,z+1.62),(41.2,21.77,z+1.96),fov=84,area='厚德楼',
                 note='北立面、绿色楼梯间和楼名见校园照片。高窗、木地板和蓝字参考 2026 年校际交流实景，门厅位置与其他陈设为推定。')
        else:
            coords=(19.48,33.6,48.21,64.40)
            names=(('教研室','教师发展中心','综合办公室') if i==1 else ('资料室','会议室','教研室'))
            for j,(x0,x1) in enumerate(zip(coords,coords[1:])):
                if j:cross((x0,20.14),(x0,29.625),z)
                if i==1 and j!=1:
                    # Retain the corridor and its existing door positions.
                    # Three 18-place conference interiors follow in seminar.py.
                    if j==0:
                        split=26.54
                        slots=[(2.775,1.47,'小会议室'),(10.69,1.47,'教研室')]
                        faculty_room(x0,split,20.12,z,nx=2,office='teacher')
                    else:
                        split=55.32
                        slots=[(2.775,1.47,'综合办公室'),(11.78,1.47,'小会议室')]
                        faculty_room(split,x1,20.12,z,nx=2,office='admin')
                    divider((x1,29.65),(x0,29.65),z,slots,style='wood')
                    cross((split,20.14),(split,29.625),z)
                elif i==1 and j==1:
                    # Third preparation room. Interior and full door assembly
                    # are included with the teaching-room furniture.
                    divider((x1,29.65),(x0,29.65),z,[(.950,1.470,None),(10.26,1.47,names[j])],style='wood')
                    cross((40.70,20.14),(40.70,29.625),z)
                else:
                    divider((x1,29.65),(x0,29.65),z,[(1.299 if (i==2 and j==1) else 2.775,1.47,names[j])],style='wood')
                    faculty_room(x0,x1,20.12,z,meeting=(i==2 and j==1),office='teacher' if j==2 else None)
                corridor_displays((x0+x1)/2,29.767,z,3,pi)
        if i==0:
            divider((28.5,35),(69,35),z,[(12.85,4.10,None)],m='ivory',skirt=None)
        else:
            divider((28.5,35),(69,35),z,[(6.19,1.876,None),(13.36,3.4,None)] if i==1
                    else [(6.19,1.876,None)],m='ivory',skirt=None)
        # Bridge at x=15 opens the full length of the transverse service gallery.
        if i:
            rail((19.80,34.92,z),(28.43,34.92,z))
            rail((15.065,34.383,z),(15.065,34.925,z))
        for x in (19.54,28.47,37.41,46.21,55.74,64.33):
            posts(x,34.69,z,z+G,.387,'concrete')
            box('light',x-.60,32.41,z+G-.124,1.35,.164,.05,detail=1)
            box('rcPorch',x,32.31,z+G-.205,.261,5.382,.406,detail=1)
        light(40.21,32.492,z+G-.277,179,'#ffedd3',6.5,sy=1.5)
    part('厚德楼 · 科技馆外院')
    for y in (42.17,63.92):
        garden_bed(22.69,y,3.92,10.54,seed=int(y),top=.385)
        stone_bench(25.043,y,Z,R)
    for k,z in enumerate(F[:3]):
        deck(15,35,19.8,72,z,m='pave')
        if k:
            for u in (15.08,19.72):
                rail((u,35,z),(u,72,z))
        for y in lin(35.19,71.81,6):
            if k<2:
                for x in (15.34,19.46):
                    posts(x,y,z,z+G,.378,'concrete',rounds=True)
                box('rcPorch',17.4,y,z+G-.215,4.779,.315,.43)
                box('light',17.4,y,z+G-.46,1.30,.082,.037,detail=1)
    for x0,y0,x1,y1 in ((19.8,35,28.5,46.2),(19.8,46.2,24.87,58.08),(19.8,58.08,28.5,72)):
        deck(x0,y0,x1,y1,Z,m='pave')

def art_study(i):
    """Three flat paint studies and a sketch of a classroom window."""
    if i==3:
        box('#dccab3',0,-.032,0,.650,.004,.522,detail=1)
        for s in (-1,1):
            for k in range(6):
                a=s*(.16+.414*k)
                y=-.035-.0012*k
                c=('#d79568','#96433a','#ca7755','#733b45','#bf6243','#a74334')[k]
                vs=[(0,y,-.084)]
                for t in lin(-1,1,12):
                    angle=a+.36*t
                    d=.158+.109*(1-t*t)
                    vs.append((d*sin(angle),y,-.021+d*cos(angle)*.759))
                mesh(c,vs,[(0,j+1,j+2) for j in range(11)],detail=2)
        cyl('#634334',0,-.047,-.039,.063,.002,18,rx=R,detail=2)
    elif i==4:
        box('#a2c2cf',0,-.032,.06,.651,.004,.381,detail=1)
        box('#688598',0,-.032,-.191,.651,.004,.133,detail=1)
        cyl('#eedfbe',-.181,-.037,.136,.075,.003,24,rx=R,detail=1)
        for k,(u,w,h,c) in enumerate([(-.165,.146,.151,'#eae2ca'),(.037,.211,.328,'#fff2df'),(.214,.086,.17,'#c17252')]):
            y=-.04-k*.003
            p=[(u-w*.46,y,-.102),(u+w*.469,y,-.102),(u+w*.061,y,-.10+h)]
            mesh(c,p,[(0,1,2)],detail=1)
            box('#55434a',u,y,-.119,w,.0017,.014,detail=2)
            for j in range(4):
                box('#a9c4c6',u+.019*sin(3.063*j),y,-.148-.021*j,w*.75/(1+.49*j),.002,.008,detail=2)
    elif i==5:
        box('#d8dcce',0,-.032,0,.654,.004,.525,detail=1)
        for j in range(7):
            x=.020+j*.088
            p=[(-.305+x,-.037,-.221),(-.286+x,-.037,-.221),(-.265+x,-.037,.182),(-.287+x,-.037,.182)]
            mesh('#626058',p,[(0,1,2,3)],detail=1)
            for k in range(4):
                r=.051+.019*cos(j*.93+k*1.94)
                cyl(('#495f4e','#748055','#aeb466','#e6ae51')[(k+j)%4],
                    -.272+x+.034*cos(k*2.4),-.041-k*.0013,.084+.073*sin(j*.72+k*.74),r,.0017,11,rx=R,detail=1)
        box('#ad9d78',0,-.044,-.225,.648,.002,.075,detail=1)
    else:
        box('#c8d9dc',0,-.032,0,.617,.004,.503,detail=1)
        for j in range(3):
            x=-.185+j*.178
            for k in range(3):
                box('#818a8d',x,-.036,-.146+.154*k,.098,.002,.108,detail=1)
                box('#bfd0cc',x+.002,-.039,-.138+.154*k,.081,.002,.072,detail=2)
        for j in range(4):
            box('#a87541',-.274+j*.18,-.042,0,.013,.002,.502,detail=1)
            box('#98643b',0,-.043,-.23+j*.156,.587,.002,.009,detail=2)
        for k in range(5):
            cyl('#94ae65',.172+.054*cos(k*1.8),-.045-.001*k,-.117+.041*sin(k*1.8),.039,.001,12,rx=R,detail=2)
        box('#ad693c',.17,-.052,-.209,.107,.001,.072,detail=1)

def art_materials():
    # Brushes, colour box and a ridged mixing palette on the easel ledge.
    cyl('cream',.301,-.159,.888,.038,.135,16,r2=.049,detail=1)
    cyl('rcWalnut',.301,-.159,.957,.044,.004,16,detail=2)
    for j in range(5):
        p=(.299+.016*cos(j*2.4),-.16+.017*sin(j*2.4),.928)
        q=(.253+j*.022,-.175+.021*sin(j*2.4),1.017+.026*(j%3))
        rod('rcBirch' if j%2 else 'rcCherry',p,q,.0056,8,detail=2)
        rod('frame',q,(q[0],q[1],q[2]+.017),.0061,8,detail=2)
        rod('#6d3928',(q[0],q[1],q[2]+.017),(q[0],q[1],q[2]+.042),.0074,7,r2=.0006,detail=2)
    box('ceramic',-.179,-.149,.825,.299,.091,.015,detail=1)
    for j,c in enumerate(('#e1b039','#b55046','#7f9d62','#344d73','#663448','#292e36')):
        for k in (-1,1):
            cyl(c if k>0 else 'rcCloud',-.295+j*.046,-.149+.021*k,.835,.016,.006,10,detail=2)

def still_life_cloth():
    """Draped fabric, clipped to one side of the plaster study table."""
    vs=[];fs=[]
    for k in range(17):
        x=4.766+.049*k
        for j in range(14):
            t=j*.08
            r=(k-7.5)/7.5
            y=10.577-min(.65,t)+.018*cos(k*.814)
            z=.77 if t<.66 else .77-.639*(t-.66)
            if t>.56:
                y+=(.021+.14*max(0,t-.58))*sin(k*1.819)
                z+=(.013+.042*r)*cos(k*1.287)
            vs.append((x,y,z))
            if k and j:
                u=k*14+j
                fs.append((u-15,u-14,u,u-1))
    mesh('rcDrape',vs,fs,smooth=True,detail=2)


def artist_sheet(i=0):
    """Painted student studies made of model-space cut shapes."""
    with at(0,0,0):
        box('rcBirch',0,.015,0,.755,.051,.651,detail=1)
        box('ivory',0,-.019,0,.731,.022,.634,detail=1)
        if i>=3:
            art_study(i)
        elif i==0:
            # A still life.
            box('#b4bcaf',0,-.032,.064,.658,.004,.401,detail=1)
            box('#cdb09c',0,-.032,-.196,.658,.004,.12,detail=1)
            for k,m in enumerate(('#ad713d','#bc7041','#e1b756')):
                cyl(m,-.157+k*.15,-.038-k*.004,-.099-k*.031,.082-k*.003,.005,22,rx=R,detail=2)
                cyl('white',-.174+k*.15,-.041-k*.004,-.072-k*.031,.014,.004,9,rx=R,detail=2)
            box('#efe1c7',.039,-.037,.017,.178,.004,.254,detail=2)
            box('white',.039,-.037,.145,.104,.004,.085,detail=2)
        elif i==1:
            # Layered ridges.
            box('#b5cfd5',0,-.032,0,.664,.005,.529,detail=1)
            cyl('#d76e49',.154,-.039,.146,.075,.005,27,rx=R,detail=2)
            for j,m in enumerate(('#809b9d','#586f7c','#314856')):
                vs=[]
                for k in range(8):
                    x=-.332+k*.664/7
                    y=-.046-j*.005
                    vs.extend(((x,y,-.262),(x,y,.09+.069*cos((k+j)*2.5)-.09*j)))
                mesh(m,vs,[(k,k+2,k+3,k+1) for k in range(0,14,2)],detail=1)
        else:
            box('#eee1c4',0,-.033,0,.654,.004,.52,detail=1)
            for j,m in enumerate(('#c58258','#734436','#c5984a','#a64638')):
                a=2.40*j
                cyl(m,.174*cos(a),-.042-j*.004,.110*sin(a),.117,.004,6,rx=R,rz=.0,detail=1)
            cyl('rcSpace',0,-.059,-.024,.107,.004,24,rx=R,detail=1)

def easel(i):
    for k in (-1,1):
        beam('rcMaple',(.332*k,-.16,.0),(.077*k,.096,1.62),.043,.061,detail=1)
        cyl('brass',.209*k,-.132,.786,.019,.026,8,rx=R,detail=2)
    beam('rcOak',(0,.427,.02),(0,.086,1.509),.046,.047,detail=1)
    box('rcOak',0,.032,1.078,.081,.065,1.229,detail=1)
    box('rcCherry',0,-.087,.789,.767,.137,.047,detail=1)
    box('rcOak',0,-.064,1.496,.213,.119,.061,detail=2)
    box('collision',0,.031,.601,.713,.487,1.202,solid=True)
    with at(0,-.108,1.137):artist_sheet(i)
    art_materials()

def stool():
    cyl('rcMaple',0,0,.439,.182,.041,24,bevel=.006,detail=1)
    for j in range(4):
        a=pi/4+j*pi/2
        rod('frame',(.172*sin(a),.172*cos(a),.018),(.11*sin(a),.11*cos(a),.438),.014,detail=1)
    arc('steel',0,0,.176,.146,.009,18,d=2)
    cyl('collision',0,0,.229,.18,.458,12,solid=True)

def music_stand():
    cyl('rcSoft',0,0,.482,.014,.934,10,detail=1)
    for i in range(3):
        a=i*pi*2/3
        rod('rcSoft',(0,0,.149),(.237*cos(a),.237*sin(a),.017),.009,n=8,detail=1)
    box('rcSoft',0,0,1.036,.431,.018,.289,rx=-.26,detail=1)
    box('rcSoft',0,-.084,.899,.439,.097,.02,rx=-.26,detail=1)
    box('white',0,-.018,1.047,.356,.011,.228,rx=-.26,detail=2)
    box('collision',0,0,.474,.357,.167,.948,solid=True)

def microscope():
    import microscope as instrument
    instrument.build()

def laboratory_bench():
    box('rcPale',0,0,.407,2.553,1.259,.814,detail=1)
    box('rcSoft',0,0,.839,2.675,1.343,.058,bevel=.008,detail=1)
    box('collision',0,0,.43,2.667,1.336,.86,solid=True)
    for s in (-1,1):
        for j in range(4):
            x=(j-1.5)*.629
            box('rcCloud',x,s*.646,.407,.617,.04,.746,detail=1)
            box('rcCasement',x,s*.673,.713,.153,.016,.024,detail=2)
    for x in (-1.04,.338):
        box('frame',x,.037,1.161,.051,.052,.61,detail=2)
    for k in range(2):
        box('rcBaffle',-.348,.037,1.097+.311*k,1.469,.241,.034,detail=1)
        for j in range(6):
            u=-.931+.19*j;z=1.115+.311*k
            col=('rcSea','rcCase','#8f6742')[(j+k)%3]
            cyl(col,u,0,z+.061,.042,.122,12,r2=.038,detail=2)
            cyl(col,u,0,z+.135,.022,.033,12,detail=2)
            cyl('ivory',u,0,z+.16,.026,.023,12,detail=2)
            box('white',u,-.039,z+.076,.046,.011,.047,detail=3)
    box('rcBaffle',.866,.0,.878,.492,.516,.023,detail=2)
    box('rcCasement',.866,.0,.892,.410,.412,.011,detail=2)
    path('steel',[(1.142,0,.864),(1.142,0,1.186),(1.077,0,1.266),(.922,0,1.266),(.881,0,1.224)],.016,n=10,detail=2)
    rod('steel',(1.142,0,1.141),(1.142,-.101,1.141),.012,detail=2)
    cyl('blue',1.142,-.115,1.141,.034,.032,12,rx=R,detail=2)

def arts_and_lab_prototypes():
    sancai_prototypes()
    for i in range(7):
        with proto('rc_easel'+str(i)):easel(i)
        with proto('rc_art'+str(i)):artist_sheet(i)
    with proto('rc_stool'):stool()
    recital.prepare()
    with proto('rc_lectern'):music_stand()
    with proto('rc_microscope'):microscope()
    with proto('rc_lab'):laboratory_bench()
    with proto('rc_circuit'):electrical_demo()

def _sc_surface(m,loops,*,tilt=0):
    """Turn a succession of rings, preserving the inside and the pot's foot.
    The ceramic profiles and glaze maps are drawn in millimetres.
    """
    vs=[];faces=[];last=[]
    ct=cos(tilt);st=sin(tilt)
    for ring in loops:
        curr=[]
        for x,y,z in ring:
            curr.append(len(vs))
            vs.append((x*.001,(ct*y-st*z)*.001,(st*y+ct*z)*.001))
        if last:
            n=max(len(last),len(curr))
            for j in range(n):
                k=(j+1)%n
                if len(curr)==1:faces.append((last[j],last[k],curr[0]))
                elif len(last)==1:faces.append((last[0],curr[k],curr[j]))
                else:faces.append((last[j],last[k],curr[k],curr[j]))
        last=curr
    mesh(m,vs,faces,detail=1,smooth=True)

def _sc_turn(m,profile,*,n=72,tilt=0):
    rings=[]
    for r,z in profile:
        if r==0:rings.append([(0,0,z)])
        else:rings.append([(r*cos(i*2*pi/n),r*sin(i*2*pi/n),z) for i in range(n)])
    _sc_surface(m,rings,tilt=tilt)

def _sc_contour(knots):
    # Monotonic Hermite interpolation between stations of the turned body.
    slopes=[(r2-r1)/(z2-z1) for (z1,r1),(z2,r2) in zip(knots,knots[1:])]
    tangents=[slopes[0]]
    for a,b in zip(slopes,slopes[1:]):
        tangents.append(0 if a*b<=0 else 2*a*b/(a+b))
    tangents.append(slopes[-1])
    def radius(z):
        for i,((z1,r1),(z2,r2)) in enumerate(zip(knots,knots[1:])):
            if z<=z2+.00001:
                L=z2-z1;t=max(0,min(1,(z-z1)/L))
                return ((1+2*t)*(1-t)**2*r1 + t*(1-t)**2*L*tangents[i]
                    + t*t*(3-2*t)*r2 + t*t*(t-1)*L*tangents[i+1])
        return knots[-1][1]
    return radius

def _sc_glaze(radius,bands,n):
    # Each colour boundary is a continuous curve around the vessel. The
    # narrow tails below the shoulders simulate glaze flowing during firing.
    def at(a,z):return z(a) if callable(z) else z
    az=[j*2*pi/n for j in range(n)]
    def ring(zs):
        return [(radius(z)*cos(a),radius(z)*sin(a),z) for a,z in zip(az,zs)]
    low=[at(a,bands[0][2]) for a in az]
    for m,count,z in bands[1:]:
        high=[at(a,z) for a in az]
        assert min(b-a for a,b in zip(low,high))>0
        levels=[ring([a+(b-a)*i/count for a,b in zip(low,high)]) for i in range(count+1)]
        _sc_surface(m,levels)
        low=high

def _sc_drop(a,n,phase):
    u=.5+.5*sin(n*a+.92*sin(3*a+phase)+.73*sin(5*a+2*phase)+phase)
    return .28*u+.44*u**4+.28*u**10

def _sc_vase():
    n=72
    _sc_turn('rcClayFoot',[(0,-123.2),(28,-123.2),(34,-123.4),(34.8,-126.4),(36,-127),
              (42,-127),(43,-126.2),(43,-123.8),(41,-122.2),(40.6,-118.9),(42,-114)],n=n)
    radius=_sc_contour([(13,42),(33,52),(55,66),(78,74),(91,77.4),(100,77.6),
                       (114,75.6),(132,67),(145,54),(164,31),(171,25),(180,22),
                       (201,20.5),(219,21),(230,24),(237,28.5),(243,33)])
    with at(0,0,-.127):
        base=lambda t:40-19*_sc_drop(t,8,1.8)+1.9*sin(14*t+.27)
        mid=lambda t:79-26*_sc_drop(t,9,-.45)+2*sin(4*t)
        neck=lambda t:118-34*_sc_drop(t,10,1.04)+1.22*cos(13*t)
        high=lambda t:153-26*_sc_drop(t,7,2.138)+1.65*sin(11*t)
        _sc_glaze(radius,[
            (None,0,13),('rcClayFoot',5,base),('rcSienna',1,lambda t:base(t)+2.2),
            ('rcHoney',6,mid),('rcAmber',2,lambda t:mid(t)+3.1),('rcOlive',5,neck),
            ('rcCeladon',2,lambda t:neck(t)+3.8),('rcMilk',5,high),
            ('rcHoney',3,lambda t:high(t)+4.32),('rcSienna',4,165),
            ('rcMilk',4,172),('rcOlive',3,178),('rcAmber',1,180),
            ('rcPine',6,lambda t:205-10*_sc_drop(t,5,.49)),('rcCeladon',3,211),
            ('rcMilk',4,226),('rcHoney',3,234.1),('rcSienna',3,243)],n)
        _sc_turn('rcHoney',[(33,243),(34.8,244.86),(35.22,247.28),(35.1,248.8),
                  (34,251.95),(32.76,253.7),(31.2,254),(29.8,253.8)],n=n)
        _sc_turn('rcMilk',[(29.8,253.8),(28.5,251.7),(28,247),(26.8,244),
                  (22,237),(18.1,227),(16.3,218),(16,203),(17.1,189),(19,177),(22.4,169)],n=n)
        _sc_turn('rcClayInner',[(22.4,169),(28.1,162),(49.3,143),(63,128),
                  (71,112),(73.2,98),(73,90),(68,76),(59,53),(48,34),(37,19),
                  (31,16.1),(0,16.1)],n=n)
        # Tiny wheel grooves interrupt the specular reflection at the collar.
        for z in (180.4,184.1,226.7):
            r=radius(z)
            _sc_turn('rcAmber',[(r-.23,z-.81),(r+.62,z-.24),(r+.68,z+.36),(r-.21,z+.92)],n=n)

def _sc_jar():
    n=80
    radius=_sc_contour([(12,56),(21,65),(40,79),(60,89),(84,92.72),(99,91.70),(115,87),
                        (127,75),(134,62),(139,54),(145,53)])
    with at(0,0,-.0785):
        _sc_turn('rcClayFoot',[(0,3.6),(39,3.6),(45,3.2),(45.8,.62),(47,0),
                 (54,0),(55,.72),(55.3,2.32),(54.12,4.64),(54.36,8.4),(56,12)],n=n)
        low=lambda t:37.4-17.4*_sc_drop(t,10,1.14)+1.8*sin(4*t)
        a=lambda t:53-9.6*_sc_drop(t,11,.063)
        b=lambda t:118-13.4*_sc_drop(t,8,.63)+2.6*sin(6*t+.823)
        _sc_glaze(radius,[
            (None,0,12),('rcClayFoot',6,low),('rcHoney',1,lambda t:low(t)+1.7),
            ('rcOlive',4,a),('rcCeladon',1,lambda t:a(t)+2),
            ('rcMilk',2,58),('rcSienna',1,60.2),('rcAmber',1,62.15),
            ('rcHoney',6,84),('rcHoney',5,99.5),('rcSienna',2,b),
            ('rcMilk',2,lambda t:b(t)+2.75),('rcPine',4,130.64),
            ('rcOlive',6,140),('rcAmber',3,145)],n)
        _sc_turn('rcHoney',[(53,145),(53.4,147),(58.2,149.47),(59.0,151.21),
                 (58.78,153.3),(57.22,155.3),(55.12,156.71),(52,157)],n=n)
        _sc_turn('rcMilk',[(52,157),(50.04,156.9),(48.37,155.66),(48.14,151),
                 (48.32,143),(50.2,137.2),(55.4,131.8),(63.2,127.83),(72,124),
                 (79,118),(85.63,108),(88.7,98),(89,84)],n=n)
        _sc_turn('rcClayInner',[(89,84),(85.2,63.7),(76.3,45.1),(60,26),
                 (51,18),(42.68,15.67),(0,15.67)],n=n)
        # Wax-resist floral roundels follow the curvature of the belly.
        for j in range(10):
            center=2*pi*j/10-.31
            def patch(m,r,lobes,dr):
                mid=(radius(81.4)+dr)*cos(center),(radius(81.4)+dr)*sin(center),81.4
                # Concentric tessellation keeps the painted petals on the clay.
                rings=[]
                for mult in (1,.7,.42,.20):
                    loop=[]
                    for k in range(36):
                        a=k*2*pi/36
                        w=mult*r*(1+lobes*cos(6*a))
                        z=81.4+w*sin(a)
                        u=center+w*cos(a)/radius(z)
                        loop.append(((radius(z)+dr)*cos(u),(radius(z)+dr)*sin(u),z))
                    rings.append(loop)
                _sc_surface(m,rings+[[mid]])
            patch('rcMilk',14.26,.204,.43)
            patch('rcOlive' if j%2 else 'rcPine',9.87,.289,.926)
            patch('rcAmber',3.63,0,1.254)


def _sc_plate():
    """Lobed display plate. An eight-petalled peony grows from the centre."""
    tilt=1.289
    n=96
    _sc_turn('rcClayFoot',[(0,0),(64,0),(66,-5),(76,-5),(79,2),(100,4)],n=n,tilt=tilt)
    def ring(r,z,bend=0,petals=8):
        out=[]
        for i in range(n):
            a=2*pi*i/n
            d=r+bend*cos(petals*a)
            out.append((d*cos(a),d*sin(a),z))
        return out
    _sc_surface('rcHoney',[ring(100,4),ring(127,11),ring(142,17,2),
              ring(165,36,5.3),ring(181.4,43,6.4)],tilt=tilt)
    _sc_surface('rcSienna',[ring(181.4,43,6.4),ring(188,45,6.8),
              ring(189.5,48,6.8),ring(189.1,50,6.8),ring(186,52,6.8)],tilt=tilt)
    _sc_surface('rcMilk',[ring(186,52,6.8),ring(180,51,6.38),ring(173,48,5.1)],tilt=tilt)
    _sc_surface('rcOlive',[ring(173,48,5.1),ring(162,43,4.6),ring(153,34,4.18)],tilt=tilt)
    _sc_surface('rcHoney',[ring(153,34,4.18),ring(139,23.8,2.8),ring(135,21,2.1)],tilt=tilt)
    _sc_surface('rcMilk',[ring(135,21,2.1),ring(120,16),ring(100,13,15)],tilt=tilt)
    _sc_surface('rcAmber',[ring(100,13,15),ring(94,13,15)],tilt=tilt)
    _sc_surface('rcPine',[ring(94,13,15),ring(82,13,18),ring(72,13,18)],tilt=tilt)
    _sc_surface('rcMilk',[ring(72,13,18),ring(49,13,-4)],tilt=tilt)
    _sc_surface('rcOlive',[ring(49,13,-4),ring(39,13,-10)],tilt=tilt)
    _sc_surface('rcSienna',[ring(39,13,-10),ring(26,13,0)],tilt=tilt)
    _sc_turn('rcAmber',[(26,13),(16,14),(0,15)],n=n,tilt=tilt)

def sancai_prototypes():
    # Distinct clay and glaze roughness allow soft reflections on the shoulders.
    for m,c,r in [('rcClayFoot','d5ae88',.79),('rcClayInner','b98256',.63),
                  ('rcMilk','f1dd9c',.23),('rcHoney','b76518',.19),
                  ('rcSienna','733711',.22),('rcAmber','dc9628',.17),
                  ('rcPine','184c39',.20),('rcOlive','48752e',.21),
                  ('rcCeladon','91a559',.184)]:
        mat(m,c,r,.017)
    with proto('rc_sancai_vase'):_sc_vase()
    with proto('rc_sancai_jar'):_sc_jar()
    with proto('rc_sancai_plate'):_sc_plate()
    with proto('rc_sancai_blanks'):
        # A pair of unfired practice forms.
        _sc_turn('rcClayFoot',[(0,4),(31,4),(34,0),(39,0),(40,7),(44,10),(54,22),
                 (64,43),(68,64),(63,84),(49,102),(35,108),(32,121),(37,128),(37,133),
                 (30,135),(27,132),(27,111),(30,104),(42,99),(56,82),(60,64),(57,44),
                 (46,25),(31,13),(0,13)],n=36)
    with proto('rc_sancai_tools'):
        _sc_turn('rcMilk',[(0,0),(44,0),(50,6),(55,93),(54,108),(49,109),(44,104),
                 (42,19),(0,19)],n=24)
        for i in range(7):
            a=i*2.398
            v=(.071*cos(a),.071*sin(a),.218+.026*cos(i*1.62))
            w=(.011*cos(a),.011*sin(a),.036)
            rod('rcClubWood',w,v,.0047,6,detail=2)
            rod('rcBaffle',v,lerp(w,v,1.100),.0057,8,detail=2)
            rod(('rcPine','rcSienna','rcHoney')[i%3],lerp(w,v,1.10),lerp(w,v,1.21),.0068,8,r2=.00051,detail=2)

def sancai_workshop():
    """A small display based on the documented school ceramics society.
    Vessel profiles, glaze and table placement are original inferences.
    """
    with at(8.093,.993,0,pi):
        # Integrated shallow cabinet, standing back from the entrance aisle.
        box('rcClubWood',0,.494,.471,3.936,.740,.926,solid=True,bevel=.008,detail=1)
        box('rcMoulding',0,.487,.094,3.844,.720,.162,detail=1)
        box('rcAsh',0,.461,.939,4.018,.854,.036,solid=True,bevel=.011,detail=1)
        for j,x in enumerate(lin(-1.692,1.692,6)):
            box('rcMaple',x,.105,.498,.667,.031,.788,bevel=.009,detail=2)
            box('rcFoil',x,.076,.803,.104,.042,.016,detail=2)
            for s in (-1,1):
                cyl('rcMoulding',x+.034*s,.087,.803,.006,.014,8,rx=R,detail=2)
        box('rcClubWood',0,.848,1.423,3.902,.078,.939,detail=1)
        box('rcLinen',0,.804,1.439,3.828,.023,.839,detail=1)
        for x in (-1.892,-.939,.939,1.892):
            box('rcOak',x,.776,1.437,.038,.057,.886,detail=2)
        for z in (.999,1.87):
            box('rcOak',0,.781,z,3.869,.043,.033,detail=1)
        box('rcMoulding',0,.744,1.544,1.347,.073,.260,detail=1,bevel=.012)
        box('rcPine',0,.705,1.544,1.306,.011,.218,detail=1,bevel=.006)
        text3d('三 彩 陶 艺 社 团',0,.691,1.542,1.075,.136,'rcMilk',font='kai',detail=1,depth=.009)
        for t in (-1,1):
            for i in range(3):
                x=t*(.719+.068*i)
                for a in range(5):
                    b=2*pi*a/5
                    ball(('rcPine','rcHoney','rcOlive')[i],x+.018*cos(b),.782,1.545+.018*sin(b),
                         .012,sy=.006,sz=.014,ry=-b,n=7,detail=2)
        # The plate's cradle has a front notch, slanted rear and two resting pins.
        inst('rc_sancai_plate',0,.616,1.186,detail=1)
        for x in (-.083,.083):
            beam('rcWalnut',(x,.414,.970),(x,.755,.970),.024,.025,detail=1)
            beam('rcMoulding',(x,.746,.970),(x,.629,1.170),.020,.023,detail=1)
            beam('rcWalnut',(x,.452,.970),(x,.452,1.084),.024,.022,detail=1)
            beam('rcMoulding',(x,.439,1.022),(x,.566,1.038),.017,.021,detail=1)
        beam('rcMoulding',(-.083,.708,.977),(.083,.708,.977),.016,.021,detail=1)
        for x,key,title,r,h,mass,rz in [
            (-.328,'rc_sancai_vase','小口三彩瓶',.0776,.254,.568,.124),
            ( .327,'rc_sancai_jar','三彩花纹罐',.094,.157,.592,-.126)]:
            cyl('rcWalnut',x,.306,.973,.173,.032,48,solid=True,detail=1)
            cyl('rcFoil',x,.306,.993,.168,.008,48,solid=True,detail=1)
            cyl('rcAsh',x,.306,1.0175,.157,.041,48,solid=True,detail=1)
            cyl('rcSoft',x,.306,1.039,.142,.002,40,solid=True,detail=2)
            interact('artifact',x,.306,1.0405+h/2,proto=key,radius=r,height=h,mass=mass,label=title,rz=rz)
            box('rcWalnut',x,.104,.986,.175,.031,.053,rx=-.469,detail=1)
            text3d(title,x,.086,.996,.138,.031,'rcMilk',rx=-.469,font='bold',depth=.002,detail=1)
        # Glaze samples, practice pieces and a brush pot flank the finished work.
        colors=['rcMilk','rcHoney','rcAmber','rcSienna','rcPine','rcOlive','rcCeladon']
        for s in (-1,1):
            for i,col in enumerate(colors):
                x=s*(1.014+.129*i)
                box('rcClayFoot',x,.744,1.665,.102,.027,.161,bevel=.006,detail=2)
                box(col,x,.728,1.680,.096,.016,.117,bevel=.007,detail=1)
                cyl('rcMoulding',x,.718,1.742,.006,.013,8,rx=R,detail=2)
            box('rcAsh',s*1.414,.656,1.277,.924,.265,.031,detail=1)
            for i,x in enumerate((1.167,1.416,1.694)):
                inst('rc_sancai_blanks',s*x,.634,1.293,scale=1+.117*(i%2),detail=1)
                cyl('rcPale',s*x,.500,1.038,.078,.160,18,detail=1)
                cyl(colors[(3*i+int(s))%7],s*x,.5,1.127,.079,.019,18,detail=1)
                box('rcLinen',s*x,.424,1.045,.095,.011,.047,detail=2)
        inst('rc_sancai_tools',-.782,.369,.959,detail=1)
        inst('rc_sancai_blanks',.762,.411,.959,scale=1.31,detail=1)
        for i in range(4):
            rod('rcMaple',(.69,.231-.031*i,.966),(.994,.149-.023*i,.966),.006,7,detail=2)
            rod('rcSoft',(.994,.149-.023*i,.966),(1.055,.137-.023*i,.966),.007,7,r2=.004,detail=2)
        for x in (-.61,.61):
            box('rcLinen',x,.66,1.877,.071,.321,.038,detail=2)
            cyl('rcDay',x,.525,1.852,.036,.042,18,detail=2)
            light(x,.519,1.804,3.6,'#ffe8c9',.118,sy=.124,when='always')
        view('sancai','三彩陶艺',(.137,-1.014,1.620),(.013,.477,1.227),fov=61,area='艺术楼',
            note='省教育厅公示与校际交流报道均提到三彩陶艺社团。小口瓶、花纹罐和花口盘为原创造型，展柜设在三层画室，位置与作品按社团活动推测。')


def arts_studio(z,i):
    with at(19.8,85,z):
        for j in range(3):
            for k in range(3):
                x=2.597+k*3.08;y=3.14+j*2.676
                a=(k-1)*.368
                with at(x,y,0,a):
                    inst('rc_easel'+str((3*i+2*j+3*k)%7),0,0,0,detail=1)
                    inst('rc_stool',0,-.736,0,detail=1)
                    if j==1 and k==1:interact('seat',0,-.736,1.164,yaw=0)
        inst('rc_table',5.65,10.46,0,detail=1)
        still_life_cloth()
        cyl('ceramic',5.10,10.56,.984,.222,.448,32,detail=1)
        ball('white',5.76,10.381,.984,.222,n=24,detail=1)
        box('rcPale',6.285,10.54,.957,.394,.385,.394,.47,detail=1)
        cyl('ivory',4.821,10.23,.949,.195,.378,24,r2=.036,detail=1)
        for j in range(6):inst('rc_art'+str((j+2*i)%7),1.77+j*1.49,12.157,1.694,scale=1.225,detail=1)
        panel_grid(2.1,2.2,9.30,9.819,0,3,3,power=345)
        inst('rc_plant',10.622,1.107,0,detail=1)
        if i==2:
            sancai_workshop()
            view('atelier','天窗下的画室',(3.867,.965,1.62),(5.995,9.33,1.369),
                 fov=75,area='艺术楼',note='连续天窗与院落参考航拍。画架、石膏摆台和习作为按用途补绘的陈设。')

def music_room(z,i):
    with at(19.8,97.3,z):
        if i==0:
            part('艺术楼 · 琴台')
            recital.build()
            part('艺术楼 · 第1层')
        else:
            display(5.51,13.66,2.08,4.30,2.422,title='艺 术 鉴 赏',tag='音 色 与 空 间')
            inst('rc_desk',5.54,11.59,0,detail=1)
            inst('rc_monitor',5.51,11.71,.76,pi,detail=1)
        for x in (1.04,10.02):
            for j in range(3):
                box('rcMaple',x,12.88-j*.133,1.928,.825,.089,3.21,detail=1)
        for j in range(4):
            for k in range(6):
                x=(k-2.5)*1.441
                a=x*.0609
                y=2.02+j*1.667+(x**2)*.055
                with at(5.56+x,y,0,a):
                    seat(0,0,0,0,'rc_bluechair',j==2 and k==1 and i==0)
                    if i!=2:inst('rc_lectern',0,.622,0,detail=1)
        inst('rc_plant',1.04,11.773,0,detail=1)
        inst('rc_plant',10.13,11.755,0,detail=1)
        for x in (1.84,9.203):
            box('rcSoft',x,13.66,2.907,.422,.352,.687,rx=.115,detail=1)
            for v in (2.757,3.043):cyl('rcFold',x,13.458,v,.113,.05,n=18,rx=R,detail=2)
        for y in lin(1.29,12.39,9):
            box('rcOak',10.77,y,1.89,.065,.204,3.74,detail=1)
            box('rcMaple',10.72,y,1.89,.03,.121,3.74,detail=2)
        panel_grid(1.86,2.21,9.13,11.61,0,3,4,power=282)

def dance_room(z,i):
    with at(19.8,111.36,z):
        box('rcMaple',5.485,6.337,.011,10.807,12.366,.022,detail=1)
        if i==2:
            for x in (1.28,9.626):
                for j in range((2 if x<5 else 0),6):inst('rc_easel'+str(j%3),x,2.32+j*1.60,0,(-R if x<5 else R),detail=1)
            for q in (3.849,7.369):
                for j in range(4):
                    inst('rc_desk',q,2.87+j*2.235,0,detail=1)
                    seat(q,2.174+j*2.235,0,style='rc_whitechair')
        else:
            for j in range(2,7):
                box('mirror',.148,1.06+j*1.71,1.558,.05,1.686,2.704,detail=1)
                box('alu',.181,.201+j*1.71,1.558,.021,.034,2.732,detail=2)
            # Keep the door bay unobstructed.
            for x in (10.57,):
                for h in (.828,1.044):
                    rod('rcMaple',(x,1.,h),(x,11.57,h),.037,n=12,detail=1)
                for y in lin(1.,11.57,5):
                    cyl('steel',x,y,.558,.026,1.041,12,detail=1)
                    cyl('rcCasement',x,y,.068,.109,.044,12,detail=2)
            for x in (3.042,8.067):inst('rc_sofa2',x,11.923,.023,pi,detail=1)
        panel_grid(1.72,2.25,9.18,10.38,0,3,3,power=237)

def science_chart(variant,j):
    titles=(('显微世界','细胞结构','根与叶','生命系统','认识自然'),
            ('物质的量','化学键','分子结构','反应与能量','元素周期'),
            ('电荷与电场','欧姆定律','电功率','串联电路','并联电路'))[variant]
    labels=(('观察','结构','形态','联系','探索'),
            ('n = m / M','H — O — H','O = C = O','Q = cmΔT','H    C    N    O'),
            ('E = F / q','U = I R','P = U I','I = I₁ = I₂','U = U₁ = U₂'))[variant]
    hue=('#3f7266','#914f36','#2e5981')[variant]
    box('rcCasement',0,0,0,1.204,.041,1.673,detail=1)
    box('white',0,-.026,0,1.161,.033,1.625,detail=1)
    box(hue,0,-.049,.602,1.154,.012,.391,detail=1)
    text3d(titles[j],0,-.061,.61,.721,.169,'white',font='bold',detail=1)
    if '₁' in labels[j]:
        # Draw the current/voltage indices with ordinary digits below the baseline.
        # The CJK book face renders Unicode subscripts as crossed boxes.
        symbol=labels[j][0]
        for k,x in enumerate((-.316,-.051,.257)):
            text3d(symbol,x,-.057,-.365,.049 if symbol=='I' else .094,.108,hue,font='serif',detail=2)
            if k:
                text3d(str(k),x+(.056 if symbol=='I' else .079),-.057,-.415,.044,.069,hue,font='serif',detail=2)
        for x in (-.182,.132):
            text3d('=',x,-.057,-.365,.091,.039,hue,font='serif',detail=2)
    else:
        text3d(labels[j],0,-.057,-.365,.735,.108,hue,font='serif',detail=2)
    for k in range(4):
        box('rcTuft',-.109 if k==3 else 0,-.051,-.51-k*.057,.697 if k==3 else .922,.007,.013,detail=2)
    if variant==2 and j==0:
        for a in lin(0,2*pi*7/8,8):
            x=.224*cos(a);z=.224*sin(a)
            rod(hue,(x*.28,-.059,.08+z*.28),(x,-.059,.08+z),.006,6,detail=2)
            for q in (-1,1):
                rod(hue,(x,-.059,.08+z),(x*.77-q*.07*z,-.059,.08+z*.77+q*.07*x),.006,6,detail=2)
        cyl('red',0,-.071,.08,.063,.015,18,rx=R,detail=2)
        text3d('+',0,-.083,.08,.066,.066,'white',detail=2)
    elif variant==2:
        z=.083
        for xx in (-.347,.347):
            box(hue,xx,-.056,z,.011,.012,.389,detail=2)
        box(hue,0,-.056,z+.19,.694,.012,.012,detail=2)
        for xx in (-.19,.19):box(hue,xx,-.056,z-.19,.313,.012,.012,detail=2)
        for xx in (-.044,.044):box(hue,xx,-.056,z-.19,.012,.012,.092 if xx<0 else .151,detail=2)
        box('rcCeleste',-.144,-.066,z+.19,.195,.013,.071,detail=2)
        cyl('white',.149,-.068,z+.19,.075,.012,18,rx=R,detail=2)
        arc(hue,.149,-.073,z+.19,.074,.007,16,axis='y',d=2)
        text3d('A',.149,-.084,z+.19,.071,.077,hue,detail=2)
        if j==3:
            box('rcCeleste',.012,-.065,z+.19,.084,.015,.071,detail=2)
        if j==4:
            box(hue,0,-.054,z-.024,.694,.012,.012,detail=2)
            box('rcCeleste',-.125,-.065,z-.024,.185,.014,.067,detail=2)
    else:
        pts=[(.283*cos(k*2.094+.24*j),-.068,.074+.206*sin(k*2.094+.24*j)) for k in range(3)]
        for k,p in enumerate(pts):
            rod(hue,p,(0,-.062,.067),.009,8,detail=2)
            cyl(('#65a392','#417ea0','#d49a55')[k],*p,.063,.019,16,rx=R,detail=2)
        cyl(hue,0,-.072,.067,.103,.02,20,rx=R,detail=2)
        if variant==0:arc(hue,0,-.069,.077,.442,.007,30,axis='y',h=.261,d=2)

def electrical_demo():
    """Open student trainer. Its glass is separate from the animated pair."""
    box('rcMaple',0,0,.017,.426,.309,.034,bevel=.005,detail=2)
    box('rcCeleste',0,0,.042,.387,.282,.016,bevel=.004,detail=2)
    for u in (-.174,.174):
        for v in (-.124,.124):cyl('steel',u,v,.052,.006,.005,10,detail=3)
    for x,name in ((.069,'L1'),(-.059,'L2')):
        box('rcBaffle',x,.077,.066,.103,.067,.031,bevel=.003,detail=2)
        for t in (-1,1):cyl('gold',x+t*.042,.077,.087,.006,.014,10,detail=3)
        cyl('ceramic',x,.077,.090,.031,.021,18,r2=.027,detail=2)
        cyl('brass',x,.077,.108,.022,.024,18,r2=.019,detail=2)
        cyl('rcCase',x,.077,.124,.017,.021,16,r2=.020,detail=3)
        ball('rcCase',x,.077,.161,.037,sz=.043,n=18,detail=2)
        path('brass',[(x-.007,.077,.119),(x-.012,.077,.162),
             (x+.012,.077,.162),(x+.007,.077,.119)],.0015,6,detail=3)
        text3d(name,x,.042,.067,.026,.014,'white',font='bold',depth=.0006,detail=3)
    box('rcSoft',0,-.085,.063,.177,.051,.026,bevel=.004,detail=2)
    for x in (-.061,.062):
        box('gold',x,-.085,.079,.037,.032,.006,detail=3)
        for s in (-1,1):box('gold',x,-.085+s*.009,.096,.022,.004,.028,detail=2)
    cyl('brass',-.061,-.085,.097,.005,.030,10,rx=R,detail=3)
    beam('gold',(-.061,-.085,.097),(.054,-.085,.190),.013,.006,detail=2)
    box('rcSoft',.061,-.085,.208,.046,.028,.021,ry=-.680,bevel=.002,detail=2)
    # The student supply has a compact case and one fixed DC output.
    box('rcBaffle',-.322,0,.061,.156,.160,.122,bevel=.007,detail=2)
    box('rcSoft',-.322,-.081,.061,.144,.005,.108,bevel=.002,detail=2)
    text3d('6 V',-.322,-.084,.085,.063,.024,'white',font='bold',depth=.0005,detail=3)
    for t in (-1,1):
        cyl('red' if t>0 else 'black',-.322+t*.043,-.092,.037,.012,.028,12,rx=R,detail=2)
    path('red',[(-.279,-.106,.037),(-.245,-.145,.038),(-.215,-.126,.049),
         (-.154,-.090,.078),(-.072,-.085,.079)],.004,7,detail=2)
    path('red',[(.073,-.085,.079),(.132,-.085,.079),(.151,-.034,.074),
         (.149,.039,.074),(.111,.077,.089)],.004,7,detail=2)
    path('red',[(.027,.077,.089),(.016,.089,.109),(-.007,.089,.109),
         (-.017,.077,.089)],.004,7,detail=2)


def science_lab(x0,x1,z,variant=0):
    furnishings.lab(x0,x1,z,variant,display,science_chart)

def art_sawtooth():
    # Three groups of clerestories, visible from the architect's birds-eye diagram.
    for c in (89.93,103.12,116.59):
        for k in (-1,0,1):
            x0=20.17
            x1=30.92
            y=c+2.372*k
            ht=.935
            d=2.345
            z=F[3]
            with frame2((x0,y),(x1,y),z):
                transom(5.375,0,10.75,ht,'tint',.061)
            for x in (x0,x1):
                mesh('panel',[(x,y,z),(x,y,z+ht),(x,y+d,z)],[(0,1,2)],detail=0)
            beam('panel',((x0+x1)/2,y,z+ht),((x0+x1)/2,y+d,z),x1-x0+.08,.122)
            for x in lin(x0,x1,8):
                beam('rcBaffle',(x,y,z+ht+.063),(x,y+d,z+.063),.045,.038,detail=1)
            box('concrete',25.54,y+.02,z-.25,10.79,.175,.522,detail=1)
    for x in (16.423,18.51):
        for y in lin(76.93,137.21,9):
            roof_vent(x,y,F[3])

def reading_room(z,k):
    if k==0:return furnishings.library(z,panel_grid,door_button)
    furnishings.south_labs(z,display,door_button)

def cane_seat():
    """Curved oak top and an open cane back. Local +Y faces the lectern."""
    box('collision',0,.001,.428,.462,.442,.856,solid=True)
    for s in (-1,1):
        x=.205*s
        beam('rcChairOak',(s*.218,-.201,.023),(x,-.171,.461),.035,.037,detail=1)
        beam('rcChairOak',(s*.215,.194,.024),(x,.170,.45),.037,.036,detail=1)
        beam('rcChairOak',(x,-.167,.424),(s*.216,-.219,.867),.042,.036,detail=1)
        for y in (-.201,.194):
            cyl('rcSoft',s*.216,y,.013,.014,.026,8,detail=2)
        box('rcChairOak',x,0,.391,.034,.360,.076,bevel=.005,detail=2)
        box('rcChairOak',0,s*.17,.391,.411,.036,.077,bevel=.004,detail=2)
    box('rcChairOak',0,.022,.452,.464,.42,.047,bevel=.019,detail=1)
    box('rcCane',0,.025,.478,.404,.364,.012,bevel=.006,detail=2)
    box('rcChairOak',0,-.188,.535,.410,.034,.039,rx=.10,detail=1,bevel=.006)
    box('rcChairOak',0,-.216,.851,.472,.041,.041,rx=.083,detail=1,bevel=.009)
    # Both faces of the woven rectangle are visible in the close-up.
    for x in lin(-.190,.190,29):
        box('rcCane',x,-.201,.693,.009,.006,.283,rx=.091,detail=2)
    for z in lin(.560,.823,20):
        box('rcRush',0,-.204-(z-.693)*.091,z,.390,.005,.008,rx=.091,detail=2)
    for s in (-1,1):
        cyl('rcOak',s*.214,-.236,.85,.007,.006,8,rx=R,detail=3)

def club_bouquet():
    """Small pale vase with clusters of lavender-coloured blooms."""
    cyl('rcSand',0,0,.075,.068,.15,16,r2=.103,detail=1)
    cyl('rcSand',0,0,.175,.103,.05,16,r2=.062,detail=1)
    cyl('rcSoft',0,0,.20,.059,.004,16,detail=1)
    rng=random.Random(519)
    for j in range(9):
        a=j*2.399
        r=.028+.073*(j/9)**.56
        x,y=r*cos(a),r*sin(a)
        z=rng.uniform(.231,.296)-.038*j/9
        rod('#738446',(.015*cos(a),.015*sin(a),.20),(x,y,z),.004,5,detail=2)
        ball('#548051',x*.62,y*.62,.223,.061,sy=.019,sz=.008,n=7,rz=a,ry=-.22,detail=2)
        for q in range(4):
            a0=a+q*1.85
            col=rng.choice(('#976fb3','#7564a2','#b49bc8','#b294bf','#60568b'))
            ball(col,x+.017*cos(a0),y+.017*sin(a0),z+.015*q,.033,sy=.028,sz=.037,n=7,rz=a0,detail=1)

def club_tree():
    """Braided-trunk fig in the window corner."""
    rng=random.Random(712)
    cyl('rcPale',0,0,.181,.146,.35,18,r2=.204,solid=True,detail=1)
    cyl('rcCloud',0,0,.356,.218,.045,18,detail=2)
    cyl('dirt',0,0,.384,.203,.011,16,detail=1)
    for j in range(3):
        pts=[(.029*cos(i*.70+j*2.094),.029*sin(i*.70+j*2.094),.386+i*.068) for i in range(15)]
        path('rcOak',pts,.024,6,detail=1)
    for k in range(18):
        a=2.39996*k
        r=rng.uniform(.196,.383)
        z=rng.uniform(1.36,1.962)-r*.22
        branch=(r*cos(a),r*sin(a),z)
        rod('#7b7250',(0,0,z*.54+.140),branch,.011,5,r2=.005,detail=2)
        for j in range(9):
            u=a+j*2.399
            l=rng.uniform(.125,.246)
            h=rng.uniform(-.208,.135)
            base=lerp((0,0,z*.54+.140),branch,.72+.034*j)
            vs=[]
            for t in (0,.39,.74,1):
                d=t*l
                width=.042*sin(pi*t)**.64+.001
                for i in (-1,0,1):
                    vs.append((base[0]+d*cos(u)-i*width*sin(u),base[1]+d*sin(u)+i*width*cos(u),
                               base[2]+t*h+.075*sin(pi*t)-abs(i)*width*.35))
            faces=[(i,i+1,i+4,i+3) for i in range(9) if i%3!=2]
            mesh(rng.choice(('#395d33','#51743b','#6b8639','#748b46','#58712f')),
                 vs,faces,detail=1,smooth=True)

def club_case():
    """Freestanding shelves visible along the left side of the photograph."""
    rng=random.Random(717)
    # Front plane at x = -2.794. Reversed book stacks on the lounge side.
    with at(-2.794,0,0,R):
        xa=1.16;xb=7.484;d=.36
        box('collision',.5*(xa+xb),d/2,.058,xb-xa,d,.116,solid=True)
        box('rcOak',.5*(xa+xb),.345,1.343,xb-xa,.031,2.494,solid=True,detail=1)
        for u in (xa,xb):
            box('rcClubWood',u,.18,1.295,.046,d,2.590,solid=True,detail=1,bevel=.005)
        box('rcDeskEdge',.5*(xa+xb),.19,.062,xb-xa-.036,.301,.112,detail=1)
        zlevels=[.121,.591,.982,1.678,2.136,2.574]
        for z in zlevels:
            box('rcClubWood',.5*(xa+xb),.175,z,xb-xa-.045,d+.01,.032,solid=True,detail=1,bevel=.004)
        covers=('#7390a5','#c9976e','#876778','#597c73','#92746a','#f2e5c7','#c8c5c0',
                '#bdcecf','#ecd9c2','#a94734','#ded1ad','#588394','#e1dccd','#6687a6')
        for row,z in enumerate(zlevels[:-1]):
            y=z+.016;h=zlevels[row+1]-z-.032
            walls=[xa]+[xa+j*.788+(.145 if (row+j)%2 else -.145) for j in range(1,8)]+[xb]
            if row==2:walls[5]-=.222  # sightline to the purple flowers
            for u in walls[1:-1]:
                box('rcClubWood',u,.185,y+h*.5,.027,.333,h,detail=1,bevel=.003)
            for j,(u,v) in enumerate(zip(walls,walls[1:])):
                if club_activity.bay(row,j,u,v,y):continue
                code=8*row+j
                if code in (3,21,33,36):continue
                if code in (6,19,37):
                    inst('rc_plant',.5*(u+v),.18,y,scale=.324,detail=1)
                    continue
                if code in (10,20):
                    inst('rc_bouquet',.5*(u+v),.15,y,scale=1.15,detail=1)
                    continue
                if code in (2,9,13,15,22,27,31,39):
                    x=u+.22
                    with at(x,.114,y,-.062):
                        box(rng.choice(('#628aa8','#e0d0dd','#d2d5da','#e2dab2')),0,0,.147,.203,.024,.295,rx=-.157,detail=1)
                        box('rcPale',0,-.012,.187,.161,.006,.051,rx=-.157,detail=2)
                        text3d(('阅读','天文','散文','美学')[code%4],0,-.023,.190,.124,.038,'rcSoft',font='kai',depth=.002,rx=-.157,detail=2)
                        cyl(rng.choice(('#b0956d','#47787f','#987780')),0,-.028,.092,.038,.004,16,rx=R-.157,detail=2)
                        for s in (-1,1):
                            rod('rcCloud',(s*.064,-.059,0),(s*.064,.034,.149),.006,6,detail=2)
                    if v-u<.68:continue
                    u+=.35
                w=v-u-.045
                x=u+.023+(0 if code%3 else .32*w)
                last=min(v-.024,x+w*rng.uniform(.36,.984))
                while x<last-.026:
                    dx=min(last-x,rng.uniform(.022,.058))
                    ht=round(rng.uniform(.203,.319),2)
                    dy=rng.uniform(.051,.118)
                    box(rng.choice(covers),x+dx*.5,dy+.081,y+ht*.5,dx-.0015,.162,ht,detail=1)
                    if rng.random()<.61:
                        box('ivory',x+dx*.5,dy-.002,y+.039,dx-.005,.004,.031,detail=2)
                    if rng.random()<.5:
                        box('rcDeskEdge',x+dx*.5,dy-.002,y+.71*ht,.19*dx,.003,.23*ht,detail=2)
                    x+=dx
        # A slim open collection facing the secondary reading tables.
        for j in range(5):
            inst('rc_stack'+str((j+2)%3),1.864+1.196*j,.546,0,pi,detail=1)


def club_screen():
    """Rolling LED display under the three character plaques."""
    for s in (-1,1):
        x=.556*s
        for u in (-1,1):
            cyl('rcSoft',x,.120+u*.306,.048,.046,.039,10,ry=R,detail=2)
            box('rcCasement',x,.12+u*.306,.079,.059,.046,.064,detail=2)
        box('rcSoft',x,.12,.119,.082,.701,.066,bevel=.006,detail=1)
        box('rcSoft',x,.142,.889,.070,.095,1.48,detail=1)
    box('rcSoft',0,.142,1.19,1.11,.095,.065,detail=1)
    box('rcSoft',0,.064,.945,1.25,.211,.034,detail=1)
    box('collision',0,.12,.497,1.223,.669,.991,solid=True)
    with at(0,0,1.690):
        w=2.1412;h=1.2044
        box('rcPiano',0,.057,0,w+.099,.103,h+.095,solid=True,bevel=.011,detail=1)
        box('rcPale',0,.014,0,w+.013,.021,h+.013,detail=1)
        box('rcRicepaper',0,.002,0,w,.004,h,detail=1)
        box('rcSignal',.988,-.005,-.632,.018,.003,.006,detail=2)
        # A hand-drawn book and soft foothills, suggested by the event slide.
        def band(m,idx,upper,lower,n=26):
            vs=[]
            for i,x in enumerate(lin(-1,1,n)):
                vs.extend([(x*w/2,-.001-idx*.00115,y) for y in (lower(x),upper(x))])
            fs=[(2*i,2*i+2,2*i+3,2*i+1) for i in range(n-1)]
            mesh(m,vs,fs,detail=1)
        for j,m in enumerate(('rcRoseFog','rcRoseHaze','rcRoseHill')):
            def ridge(x):
                return -.202-j*.079+.156*abs(x)**1.4+.028*cos(14*x+2*j)+.037*sin(5*x+j)+.011*cos(26*x+4*j)
            band(m,j,ridge,lambda x:-.601)
        band('rcRicepaper',3,lambda x:-.474+.138*x*x+.027*sin(6*x),lambda x:-.601)
        def page(x):return -.522+.112*(1-(1-abs(x))**4)-.103*abs(x)**2
        for j,m in enumerate(('rcInkPaper','rcRoseHill','rcRoseFog','rcRicepaper')):
            band(m,j+4,lambda x:page(x)+.013*j,lambda x:page(x)+.013*j-.020)
        for i,words in enumerate(('书香润教','研思致远')):
            text3d(words,(-.398,.398)[i],-.008,.268,.652,.143,'rcInkPaper',font='bold',depth=.002,detail=1)
        text3d('洛 阳 市 第 二 高 级 中 学',0,-.009,.079,.958,.053,'rcSumi',font='sans',depth=.002,detail=1)
        interact('screen',0,-.018,0,w=w,h=h,slide='lesson')
    # Cable routing follows the back of the right upright, out of the aisle.
    path('rcSoft',[(.53,.115,1.505),(.596,.142,.812),(.60,.154,.076),(.723,.190,.016),(.908,.309,.01)],.008,6,detail=2)

def club_plaque(letter):
    """Scalloped green edging, cream core and a raised character."""
    steps=72
    contour=[]
    for j in range(steps):
        a=j*2*pi/steps
        r=1+.060*cos(9*a+.17)+.028*sin(3*a)
        contour.append((.412*r*cos(a),.277*r*sin(a)))
    vs=[(0,-.014,0)] + [(x,-.014,z) for x,z in contour]+[(x,.036,z) for x,z in contour]
    fs=[]
    for i in range(steps):
        a=i+1;b=(i+1)%steps+1
        fs.extend([(0,a,b),(a,b,b+steps,a+steps)])
    mesh('rcJade',vs,fs,detail=1)
    inside=[(0,-.018,0)]+[(x*.882,-.018,z*.853) for x,z in contour]
    mesh('rcPlacard',inside,[(0,j+1,(j+1)%steps+1) for j in range(steps)],detail=1)
    text3d(letter,0,-.026,-.006,.431,.325,'rcJade',font='brush',depth=.017,detail=1)

def club_front():
    h=3.672
    with at(0,10.690,0):
        box('collision',0,0,h/2,4.429,.093,h,solid=True)
        for k in range(72):
            x=-2.194+k*4.388/71
            box('rcClubWood',x,0,1.837,.030,.076,3.635,detail=1)
        for z in (.054,.639,1.227,1.812,2.407,3.061,3.631):
            box('rcClubWood',0,.032,z,4.437,.052,.041,detail=1)
        box('rcDeskEdge',-.062,-.070,2.903,2.578,.059,.812,bevel=.008,detail=1)
        for x in lin(-1.322,1.204,48):
            box('rcClubWood',x,-.101,2.903,.041,.022,.804,detail=1)
        for i,word in enumerate('读书会'):
            with at((i-1)*.837-.060,-.168,3.031-.154*abs(i-1)):
                club_plaque(word)
        with at(0,-.361,0):club_screen()
        for x in (-.056,1.617):
            rod('rcCloud',(x,-1.655,h),(x,-1.655,3.390),.007,6,detail=1)
        box('rcPale',.779,-1.655,3.391,2.302,.113,.053,bevel=.009,detail=1)
        box('rcDay',.779,-1.655,3.357,2.284,.093,.021,detail=1)
        light(.779,-1.655,3.319,21,'#ffedd7',2.17,sy=.157,when='always')
        cyl('rcClubWood',1.37,-.744,.37,.226,.74,18,r2=.185,solid=True,detail=1)
        cyl('rcBirch',1.37,-.744,.762,.23,.045,18,detail=1)
        inst('rc_bouquet',1.37,-.744,.786,scale=1.58,detail=1)
        inst('rc_canopy',2.780,-1.591,0,.61,scale=1.064,detail=1)
        # Slim facing-out display in the vestibule behind the screen.
        box('rcClubWood',0,.373,.415,3.617,.528,.826,solid=True,bevel=.012,detail=1)
        for i,x in enumerate(lin(-1.499,1.499,6)):
            box('rcMaple',x,.644,.430,.592,.024,.763,detail=1,bevel=.004)
            box('rcCasement',x+.189,.663,.695,.114,.019,.017,detail=2)
            if i%2:
                inst('rc_plant',x,.351,.83,scale=.469,detail=1)
            else:
                inst('rc_book',x,.398,.833,.142*i+pi,detail=1)


def club_window():
    # Courtyard-facing glazing. Upper panes hinge outward along their top edge.
    with at(3.93,0,0,R):
        length=13.59
        box('rcPorch',length/2,0,.061,length,.167,.122,solid=True)
        box('rcPorch',length/2,0,3.758,length,.184,.364,solid=True)
        box('collision',length/2,0,1.85,length,.06,3.46,solid=True)
        for x in lin(.028,length-.028,13):
            box('rcBaffle',x,0,1.846,.061,.132,3.49,detail=0)
            box('rcCasement',x,.069,1.845,.025,.011,3.42,detail=2)
        for z in (.130,2.383,3.574):
            box('rcBaffle',length/2,0,z,length,.138,.077,detail=0)
            box('rcCasement',length/2,.08,z,length,.024,.038,detail=1)
        step=(length-.056)/12
        for j in range(12):
            x=.028+(j+.5)*step
            box('glass',x,0,1.258,step-.034,.026,2.223,detail=0)
            a=-.238 if j not in (0,5,11) else 0
            hh=1.09
            y=.5*hh*sin(a)
            z=3.528-.5*hh*cos(a)
            box('glass',x,y,z,step-.099,.027,hh-.055,rx=a,detail=1)
            for t in (-1,1):
                box('rcCasement',x+t*(step-.103)/2,y,z,.035,.045,hh,rx=a,detail=1)
                box('rcBaffle',x,y+.527*sin(a)*t,z-.527*cos(a)*t,step-.099,.055,.033,rx=a,detail=1)
                if a:
                    u=x+t*.410
                    rod('alu',(u,.055,2.408),(u,1.69*y,z-.347),.012,6,detail=1)
                    rod('white',(u-.006,.079,2.905),(u-.006,1.93*y,z-.478),.008,6,detail=2)
            if a:
                rod('rcCloud',(x-.064,1.965*y,z-.5),(x+.064,1.965*y,z-.50),.011,6,detail=1)
        # A shallow continuous reading counter with edge banding and trestles.
        box('rcBirch',3.937,.404,.746,5.715,.684,.057,bevel=.007,detail=1)
        box('rcOak',3.937,.743,.736,5.72,.016,.033,detail=1)
        box('collision',3.937,.404,.378,5.72,.684,.756,solid=True)
        for j,u in enumerate(lin(1.144,6.715,5)):
            box('rcMaple',u,.401,.361,.047,.618,.722,detail=1)
            if j in (1,3):
                inst('rc_plant',u,.32,.777,scale=.394,detail=1)
            if j==2:
                inst('rc_book',u,.43,.779,pi-.19,detail=1)
        club_activity.window_rack()
        # Two short vines on white ceramic hanging rings.
        for j,u in enumerate((5.66,7.66,11.603)):
            rod('rcCloud',(u,.10,3.642),(u,.143,2.939),.004,5,detail=2)
            cyl('ceramic',u,.143,2.891,.073,.117,12,r2=.108,detail=1)
            for q in range(2):
                pts=[(u+.076*(q*2-1)+.022*sin(k*.674+j),.164+.034*sin(.51*k),2.897-k*.060) for k in range(13-3*q)]
                path('#647e3e',pts,.003,5,detail=2)
                for i,(x,y,z) in enumerate(pts):
                    s=(-1)**i
                    ball('#648042' if i%3 else '#82964a',x+.028*s,y,z-.017,.049,sy=.013,sz=.025,n=6,ry=.72*s,detail=2)
                    if (i+q+j)%5==0:
                        ball('#c77696',x+.036*s,y+.023,z-.019,.031,sy=.025,sz=.032,n=7,detail=2)
    with at(3.124,7.225,0,-.254):
        # Freestanding white air conditioner in front of the right column.
        box('white',0,0,1.052,.511,.355,2.102,solid=True,bevel=.020,detail=1)
        box('rcCasement',0,-.183,1.847,.432,.022,.351,detail=1)
        for h in lin(1.679,2.013,14):
            box('rcPale',0,-.201,h,.421,.034,.018,rx=.327,detail=2)
        box('rcCloud',0,-.193,1.593,.498,.037,.046,detail=1)
        box('rcSoft',.159,-.195,1.521,.110,.019,.050,detail=2)
        box('rcSignal',.146,-.207,1.522,.044,.004,.012,detail=2)
        box('rcPale',0,-.180,.360,.453,.017,.511,detail=2)
        for v in lin(.131,.589,22):
            box('rcBaffle',0,-.192,v,.422,.012,.005,detail=2)
        # Articulated white work lamp beside the cabinet.
        cyl('rcPale',-.514,.012,.032,.133,.044,16,detail=1)
        pts=[(-.514,.012,.05),(-.514,.012,1.717),(-.693,.012,2.316),(-.817,.012,2.253)]
        path('white',pts,.017,8,detail=1)
        for p in pts[1:3]:ball('rcCloud',*p,.031,n=9,detail=2)
        box('white',-.841,.012,2.227,.172,.089,.042,ry=-.385,detail=1)
        box('rcDay',-.835,.012,2.205,.152,.076,.012,ry=-.385,detail=1)

def club_lounge():
    # Additional seats and books kept in the pavilion's unphotographed half.
    for y in (2.974,10.183):
        with at(-7.128,y,0):
            for s in (-1,1):
                inst('rc_sofa2',0,1.362*s,0,pi if s>0 else 0,detail=1)
            box('rcMaple',0,0,.406,1.448,.689,.058,bevel=.014,detail=1)
            for s in (-1,1):
                box('rcClubWood',.525*s,0,.190,.072,.590,.381,detail=1)
            box('collision',0,0,.212,1.448,.689,.424,solid=True)
            inst('rc_book',.228,.047,.441,.306,detail=1)
            inst('rc_bouquet',-.466,-.061,.441,scale=.831,detail=1)
            inst('rc_plant',-1.978,.06,0,detail=1)
    with at(-6.891,12.937,0):
        for j in range(4):
            inst('rc_stack'+str(j%3),1.192*(j-1.5),0,0,detail=1)
    for x in (-3.74,-7.410):
        for y in (2.6,5.475,8.35,11.225):
            box('white',x,y,3.668,3.238,.083,.030,rz=-.045,detail=1)
            box('rcDay',x,y,3.647,3.215,.061,.015,rz=-.045,detail=1)
    light(-6.647,7.124,3.443,154,'#fff3e3',5.783,sy=5.214,when='always')


def book_club():
    """Public Book Club still, photograph-space camera fit in fit_reading.py.
    Apertures, furnishings and visible colours follow the school account.
    Pavilion location and the lounge behind the shelving remain estimates.
    """
    part('资源中心 · 读书会')
    mat('rcChairOak','96613e',.51,kind='wood',scale=.652)
    mat('rcCane','b0804c',.72,kind='wood',scale=.316)
    mat('rcRush','9c6e38',.68,kind='wood',scale=.341)
    mat('rcJade','004d47',.88,emit=.013)
    mat('rcPlacard','e7dfc6',.68,emit=.053)
    mat('rcRicepaper','e9cec8',.79,emit=.274)
    mat('rcRoseFog','d6b5ae',.78,emit=.261)
    mat('rcRoseHaze','c6a49b',.78,emit=.257)
    mat('rcRoseHill','997c7c',.74,emit=.197)
    mat('rcInkPaper','321e1f',.81,emit=.026)
    mat('rcSumi','513e39',.81,emit=.029)
    mat('rcSatin','929a9e',.36,.59,kind='metal',scale=1.6)
    club_activity.prepare()
    with proto('rc_bouquet'):club_bouquet()
    with proto('rc_canopy'):club_tree()
    with proto('rc_canechair'):cane_seat()
    curtain_door((44.62,109.72),(44.62,124),Z,6.50,2.536,opened=.648)
    with at(31,113.70,Z,-R):
        box('ivory',-3.171,6.782,3.769,14.243,13.55,.194,detail=1)
        club_window()
        club_lounge()
        club_case()
        club_front()
        club_activity.scene()
        for s in (-1,1):
            x=s*2.946
            cyl('rcSatin',x,7.936,1.836,.374,3.672,40,solid=True)
            for h in (.064,1.024,2.774,3.632):
                cyl('rcBaffle',x,7.936,h,.375,.007 if h>.1 else .12,40,detail=2)
            box('rcBaffle',x-.122*s,7.582,1.86,.005,.005,3.53,detail=2)
            for y in (1.685,5.494,8.916,12.574):
                cyl('rcBaffle',s*1.709,y,3.664,.093,.022,16,detail=2)
                cyl('rcWhite',s*1.709,y,3.647,.081,.016,16,detail=1)
        for j in range(-1,2):
            x=1.644*j
            with at(x,2.516,0):
                work_table(1.638,.693,.771,'rcBirch','rcCloud')
            if j:
                seat(x,1.739,0,0,'rc_canechair')
        inst('rc_book',-1.657,2.574,.775,-.079,detail=1)
        interact('book',1.613,2.495,.791,rz=.106)
        rng=random.Random(517)
        for row in range(6):
            for col in range(-3,5):
                if row>=4 and col in (-3,4):continue
                x=(col-.32)*.575
                y=3.193+row*1.029
                seat(x,y,0,rng.uniform(-.019,.019),'rc_canechair',action=(row,col) in ((0,0),(2,-3),(4,3)))
        light(.149,4.186,3.401,164,'#fff7ee',5.412,sy=4.473,when='always')
        light(-.185,9.707,3.414,93,'#fff9ed',4.646,sy=4.187,when='always')
        view('reading','读书会',(.0083,.7873,1.62),(.051,10.786,1.470),fov=75.236,area='资源中心',
             note='藤编椅、书架上的团扇和紫花、银色圆柱、木格屏风与窗边盆栽见校方活动照。房间位置、书名及装饰图案为推定。')
    part('资源中心 · 西庭')


def courtyard():
    part('资源中心 · 西庭')
    for y in (91,117):
        for x in (53,62):
            garden_bed(x,y,5.82,5.117,seed=round(x+y),top=.25)
            stone_bench(x-.61,y+(-3.016 if y>100 else 3.02),.035)
    for x,y in ((40,92.75),(37.63,106.2)):
        garden_bed(x,y,4.86,5.61,seed=round(x*y),top=.25)
        for dx in (-1.04,1.34):
            inst('rc_plant',x+dx,y,.272,scale=1.5,detail=1)
    for x in (41.74,52.31,62.82):
        for y in (101.09,106.90):
            stone_bench(x,y,.048,.13 if x>50 else 0)
    for y in (87.5,98.5,112.1,121.5):
        box('rcBluestone',50,y,.035,38,.21,.022,detail=1)
    box('rcPorch',49.98,104.50,.022,37.98,39.0,.037,solid=True)
    for x in (46,49,58.29):
        box('rcBluestone',x,104.53,.037,.153,38.88,.02,detail=1)
    # A covered court walk links the two wings and preserves the open side towards the track.
    deck(65.06,85,69,124,F[1],m='pave')
    for xx in (65.123,68.925):rail((xx,85,F[1]),(xx,124,F[1]))
    for y in lin(85.35,123.66,6):
        for xx in (65.48,68.64):
            posts(xx,y,.042,F[1]-T,.407,'concrete',rounds=True)
        box('light',67.04,y,F[1]-.335,1.48,.118,.052,detail=1)
        box('rcPorch',67.02,y+.237,F[1]-.54,3.939,.161,.55)
    for x in (65.15,68.91):box('rcPale',x,104.5,F[1]-.33,.205,39,.710)
    # Study pavilion housing the book club in the west court.
    deck(31,109.72,44.70,124,Z,m='tile')
    deck(31,109.72,44.70,124,F[1],m='roof')
    parapet(31,109.72,44.70,124,F[1],h=.34,sides='ne',lip=.124)
    book_club()
    # Stair on the edge of the court: the first flight starts inside the north arcade.
    steps_well(31.15,85,base=Z,rev=True,green=False)
    deck(31.15,85,35.55,94.6,F[3],m='roof')
    for k,z in enumerate(F[:3]):
        ribbon((35.55,94.60),(31.15,94.60),z,.87,3.22,glass='tint',bay=4.5)
    view('art_court','资源中心内院',(63.61,98.32,1.66),(37.18,112.34,4.955),fov=80,area='资源中心',
         note='由建筑设计鸟瞰和校园平面推定内院、外廊与阅览空间。')

def artwing():
    arts_and_lab_prototypes()
    part('艺术楼 · 外廊')
    for i,z in enumerate(F):
        floor='pave' if not i else 'terrazzo' if i<3 else 'roof'
        cuts=((64.44,72,68.84,81.60),) if 0<i<3 else ()
        deck(15,72,69,85,z,cuts,m=floor)
        cuts=((64.44,133.40,68.84,143),) if 0<i<3 else ()
        deck(15,124,69,143,z,cuts,m=floor)
        cuts=([(20.13,v-2.393,30.93,v+4.705) for v in (89.93,103.12,116.59)]
              if i==3 else ())
        deck(15,85,31,124,z,cuts,m=floor)
    steps_well(64.44,72)
    steps_well(64.44,133.40,rev=True)
    art_sawtooth()
    # The museum wing and art wing meet at the same roof elevation.
    # Interrupt the upstand only across the shared maintenance path.
    parapet(15,72,69,85,F[3],sides='ew',lip=.145)
    for a,b in ((15,31.218),(33.803,69)):
        parapet(a,72,b,85,F[3],sides='n',lip=.145)
    box('rcBaffle',32.51,72,F[3]+.013,2.577,.462,.026,solid=True,detail=1)
    for y in lin(71.802,72.198,8):
        box('rcCloud',32.51,y,F[3]+.027,2.560,.011,.004,detail=2)
    parapet(31,72,69,85,F[3],sides='s',lip=.128)
    parapet(15,85,31,124,F[3],sides='we',lip=.168)
    parapet(15,124,69,143,F[3],sides='sew',lip=.143)
    parapet(31,124,69,143,F[3],sides='n',lip=.132)
    for x in lin(35.43,66.29,8):
        for y in (82.28,137.63):
            roof_vent(x,y,F[3])
    for x in (37.5,47.4,57.3):
        for y in (75.6,128.61):
            box('panel',x,y,F[3]+.149,4.11,2.04,.302,detail=1)
            for k in range(6):box('rcBaffle',x,y-.816+.319*k,F[3]+.315,3.93,.027,.036,detail=2)
    # Gray metal upper story with two carved-through openings at bridge intersections.
    for p,q in ((72,78.611),(83.389,127.611),(132.389,143)):
        ribs((15.0,q),(15.0,p),F[2]-.26,4.843,step=.221,d=1)
        cross((15.109,p),(15.109,q),F[2],'ivory',G,.097)
        box('rcZn',15.0,(p+q)/2,F[2]-.325,.181,q-p,.201)
    for y in (81,130):cross((15.04,y-2.393),(15.04,y+2.393),F[2]+3.48,'panel',1.12,.204,False)
    for y in (72,143):
        ribs((15.13,y),(20.28,y),F[2],G,step=.196,d=1)
    diagonal_facade()
    for x,y,r in ((15.036,94.92,-R),):
        for i,t in enumerate('艺术楼'):
            text3d(t,x-.13,y-i*1.493,F[2]+1.98,1.195,1.129,'brass',r,font='bold',depth=.072)
    for y in (72.27,77.81,84.47,94.14,103.46,112.83,122.14,127.245,132.85,142.72):
        for z in F[:2]:
            posts(15.421,y,z,z+G,.56,'concrete',rounds=True)
            box('concrete',17.406,y,z+G-.329,4.792,.397,.657)
            box('light',17.36,y+.334,z+G-.122,1.36,.128,.054,detail=1)
            box('concrete',19.574,y,z+G*.5,.416,.476,G)
    # The 2023 visit account calls this centre 博雅艺术中心. Plaque position inferred.
    with at(19.341,94.14,Z,-R):
        box('rcOak',0,0,1.677,.329,.048,1.613,bevel=.009,detail=1)
        box('rcAsh',0,-.029,1.677,.302,.014,1.576,bevel=.004,detail=1)
        for i,c in enumerate('博雅艺术中心'):
            text3d(c,0,-.042,2.258-i*.231,.186,.187,'rcRosewood',font='kai',depth=.006,detail=1)
        for y in (.927,2.427):
            cyl('rcNameplate',0,-.039,y,.012,.009,10,rx=R,detail=2)
    for lo,hi in ((72,78.605),(83.395,127.605),(132.395,143)):rail((15.076,lo,F[1]),(15.076,hi,F[1]))
    for z in F[1:3]:
        box('rcPale',15.00,107.50,z-.284,.214,71,.579)
    courtyard()
    for i,z in enumerate(F[:3]):
        part(f'艺术楼 · 第{i+1}层')
        if i<2:
            divider((19.8,72),(69,72),z,[(14.903,1.997,None),(21.549,4.10,None)],skirt=None)
        else:
            divider((20.286,72),(35.90,72),z,[(14.403,1.964,None)],skirt=None)
            ribbon((35.9,72),(69,72),z,.978,3.119,m='rcPale')
        if i<2:
            if i==1:rail((15.01,143,z),(19.78,143,z))
        ribbon((69,143),(20.28 if i==2 else 19.85,143),z,.83,3.25,m='chalk',bay=5.381)
        if i==0:
            cross((69,124),(69,125.344),z,'rcPale',G,.23)
            ribbon((69,132.595),(69,143),z,.971,3.292,m='rcPale',bay=4.7)
        else:
            ribbon((69,124),(69,143),z,.971,3.292,m='rcPale',bay=4.7)
        ribbon((69,72),(69,85),z,.856,3.032,glass='tint')
        ribbon((30.93,85),(30.93,124),z,.898,3.012,glass='glass',bay=4.86)
        # Doors along the long gallery open into the individual art rooms.
        names=('绘画教室','音乐教室' if not i else '艺术鉴赏','形体教室' if i<2 else '造型教室')
        divider((19.8,124),(19.8,85),z,[(36.96,1.666,names[0]),(24.676,1.633,names[1]),
                        (10.55,1.653,names[2])],glaze=i==0,style='white',openfrac=.96 if i==0 else 0)
        for y in (85,97.3,111.36,124):cross((19.8,y),(30.93,y),z,'ivory')
        arts_studio(z,i)
        music_room(z,i)
        dance_room(z,i)
        part(f'资源中心 · 第{i+1}层实验区')
        for x in (19.8,33.591,43.46):cross((x,72.14),(x,78.58),z)
        divider((33.59,78.61),(19.80,78.61),z,[(2.08,1.701,'生物实验室' if i<2 else '物理实验室')],style='white',glaze=True,flip=-1)
        divider((64.44,78.61),(43.46,78.61),z,[(2.163,1.767,'实验准备区'),(18.958,1.857,('物理实验室' if i==0 else '化学实验室'))],style='white',glaze=True,flip=-1)
        science_lab(19.8,33.59,z,0 if i<2 else 2)
        science_lab(43.46,64.44,z,2 if i==0 else 1)
        if i==0:
            view('laboratory','物理实验室',(45.527,75.352,z+1.62),(58.615,75.645,z+1.331),fov=74,area='资源中心',
                 note='黑色陶瓷台面、四脚圆凳和吊装电源依照丰李学校采购文件。房间位置、仪表和电路教具按教学用途设计。')
        inst('rc_plant',37.74,73.240,z,detail=1)
        # The court-facing entrance is accessible from the bridge and from the ground.
        for x in (19.44,34.94,48.94,62.113):
            box('light',x,81.416,z+3.649,1.76,.191,.073,detail=1)
        light(45.89,81.47,z+3.347,175,size=6.73,sy=2.46,when='always')
        if i==0:
            curtain_door((69,85),(35.55,85),z,19.50,3.139,opened=.72)
        elif i==1:
            curtain_door((65.1,85),(35.55,85),z,13.83,2.52)
            curtain_door((69,85),(65.1,85),z,1.95,3.22,opened=.84)
        else:
            ribbon((69,85),(35.55,85),z,.98,3.37)
        part(f'资源中心 · 第{i+1}层阅览区')
        if i==0:
            curtain_door((31,124),(44.70,124),z,6.648,2.852)
            curtain_door((44.70,124),(69,124),z,11.81,2.92,opened=.69)
        elif i==1:
            ribbon((31,124),(65.07,124),z,.725,3.198)
            curtain_door((65.07,124),(69,124),z,1.965,3.24,opened=.75)
        else:
            ribbon((31,124),(69,124),z,.845,3.116)
        if i==0:
            curtain_door((69,125.344),(69,132.595),z,3.828,2.92,opened=.64)
        divider((31.0,132.31),(64.41,132.31),z,[(6.401,2.194,'阅览室' if i==0 else '物理实验室'),
                (25.933,2.181,'阅览室' if i==0 else '化学实验室')],
                style='glass',glaze=True,openfrac=.77 if i==0 else 0)
        cross((31.0,132.31),(31.0,142.968),z)
        cross((19.8,132.31),(19.8,143),z)
        divider((19.8,132.31),(31,132.31),z,[(5.638,1.636,'计算机教室')],glaze=True,style='wood')
        reading_room(z,i)
        for x in (22.021,28.13,34.16,43.61,51.82,60.24,65.61):
            inst('rc_panel',x,129.27,z+G-.4,detail=1)
        for x in (32.125,42.61,60.72):
            inst('rc_sofa2',x,125.126,z,detail=1)
            inst('rc_plant',x+1.408,125.126,z,detail=1)
        light(51.41,128.362,z+3.438,238,size=7.02,sy=2.304,when='always')


# The front of No. 2 lecture hall is visible in the school's 144th bulletin.
# Numbers of rows, floor risers and shell dimensions are estimates from the site plan.
def lectern():
    """Lacquered podium, routing lip, school medallion and two goosenecks."""
    box('rcRosewood',0,0,.059,.835,.692,.118,bevel=.017,detail=1)
    box('rcRosewood',0,0,.596,.623,.547,.983,bevel=.006,detail=1)
    for x in (-.313,.313):
        box('rcMoulding',x,-.272,.56,.041,.032,.938,bevel=.005,detail=1)
        box('rcRosewood',x,.019,.797,.056,.483,.598,ry=(.165 if x<0 else -.165),detail=1)
    box('rcRosewood',0,-.012,1.097,.964,.723,.088,bevel=.014,detail=1)
    box('rcRosewood',0,-.346,1.028,.985,.105,.184,bevel=.008,detail=1)
    box('rcMoulding',0,.308,1.172,.911,.035,.064,detail=2)
    box('rcLinen',0,0,1.142,.432,.287,.011,rz=-.041,detail=2)
    text3d('洛阳市第二高级中学',0,-.403,1.03,.846,.09,'white',font='kai',depth=.004,detail=2)
    for y,r,c in [(-.289,.177,'gold'),(-.302,.166,'white'),(-.315,.145,'rcCeleste')]:
        cyl(c,0,y,.487,r,.014,32,rx=R,detail=1)
    text3d('2',0,-.332,.487,.180,.222,'white',font='serif',depth=.009,detail=2)
    for s in (-1,1):
        x=.245*s
        cyl('rcSoft',x,-.182,1.154,.047,.039,14,detail=2)
        path('black',[(x,-.182,1.165),(x,-.181,1.403),(x-.112*s,-.032,1.538)],.009,8,detail=2)
        base=(x-.112*s,-.032,1.538)
        tip=(x-.149*s,.034,1.575)
        rod('rcSoft',base,tip,.018,16,detail=2)
        rod('rcRedvelvet',lerp(base,tip,.153),lerp(base,tip,.218),.019,16,detail=2)
        for t in (.31,.39,.47):
            rod('rcCasement',lerp(base,tip,t),lerp(base,tip,t+.024),.0186,16,detail=3)
        rod('rcPiano',lerp(base,tip,.542),tip,.025,16,detail=2)
        ball('rcPiano',*tip,.025,n=16,detail=2)
        cyl('rcFold',x,-.182,1.174,.036,.002,23,detail=2)
        cyl('rcRedvelvet',x,-.153,1.175,.0043,.004,10,detail=2)
        for j in range(11):
            cyl('rcSoft',x,-.181,1.315+j*.007,.0105,.004,9,detail=3)
    with at(0,0,1.148,pi-.041):
        box('ivory',0,0,0,.412,.273,.002,detail=2)
        text3d('研 讨 提 纲',0,.097,.0016,.123,.019,'rcSoft',font='serif',depth=.0003,rx=-pi/2,detail=2)
        box('rcRedvelvet',0,.077,.0015,.349,.0017,.00036,detail=2)
        for j in range(10):
            left=-.168+(.027 if j in (0,4,8) else .0)
            right=.162-(.079 if j in (3,7,9) else .0)
            for k in range(5):
                gap=(right-left)/5
                x=left+gap*(k+.5)
                box('rcFold',x,.055-.017*j,.00146,gap-.004,.0015,.00026,detail=2)
        rod('rcSoft',(-.183,-.082,.005),(-.183,.052,.005),.004,8,detail=2)
        rod('alu',(-.183,.052,.005),(-.183,.063,.005),.004,8,r2=.0008,detail=2)
    box('collision',0,0,.559,.885,.69,1.106,solid=True)

def conference_table():
    # A dark-red carved front and end treatment like the lecture photographs.
    box('rcRosewood',0,0,.769,1.336,.742,.074,bevel=.006,detail=1)
    box('rcRosewood',0,-.311,.402,1.326,.074,.678,bevel=.003,detail=1)
    box('rcMoulding',0,-.349,.409,1.188,.024,.484,detail=2)
    box('rcRosewood',0,-.356,.409,1.143,.029,.447,detail=2)
    for side in (-1,1):
        box('rcRosewood',side*.622,0,.381,.091,.685,.762,detail=1)
        for k in (-1,1):
            beam('rcMoulding',(side*.335,-.374,.408+k*.117),(side*.45,-.374,.408),.023,.023,detail=2)
    box('collision',0,0,.399,1.325,.685,.798,solid=True)
    box('rcSoft',.37,.008,.826,.145,.208,.039,bevel=.009,detail=2)
    rod('black',(.369,-.033,.831),(.174,.042,1.044),.007,6,detail=2)
    rod('dark',(.174,.042,1.044),(.126,.085,1.072),.016,10,detail=2)
    box('rcRedvelvet',0,-.219,.861,.265,.014,.119,rx=.183,detail=2)
    box('red',0,-.211,.861,.260,.008,.114,rx=-.183,detail=2)
    box('white',-.111,.101,.81,.299,.211,.006,rz=.056,detail=2)
    cyl('ceramic',-.469,.103,.877,.043,.138,14,r2=.047,detail=2)
    cyl('white',-.469,.103,.951,.049,.010,14,detail=2)
    arc('ceramic',-.526,.103,.887,.037,.008,n=8,axis='y',d=3,start=1.2,end=5.04)

def tier_chair():
    """Fixed lecture bench. Coordinate origin on the seat centreline; faces +Y."""
    box('rcFold',0,-.149,.114,.325,.249,.042,detail=1)
    box('dark',0,-.154,.22,.097,.153,.419,detail=1)
    box('rcFold',0,-.154,.022,.341,.241,.039,bevel=.009,detail=2)
    box('rcTuft',0,.041,.451,.499,.407,.041,bevel=.01,detail=1)
    box('rcCloud',0,-.182,.677,.507,.059,.429,rx=.053,bevel=.015,detail=1)
    box('rcFold',0,-.212,.614,.071,.041,.509,rx=.046,detail=1)
    box('rcLinen',0,-.152,.681,.464,.029,.371,rx=.053,bevel=.01,detail=2)
    for x in (-.222,.222):
        box('dark',x,.005,.417,.036,.381,.051,detail=2)
        cyl('alu',x,-.151,.411,.041,.068,10,ry=R,detail=2)
    box('collision',0,.009,.406,.492,.399,.812,solid=True)

def wall_speaker():
    box('black',0,0,0,.388,.317,.62,rx=-.129,bevel=.014,detail=1)
    for u in (-.124,.124):
        cyl('rcSoft',0,-.155+u*.126,u,.114,.037,16,rx=R-.129,detail=1)
        cyl('dark',0,-.177+u*.126,u,.067,.021,16,rx=R-.129,detail=2)
        cyl('rcSoft',0,-.192+u*.126,u,.036,.023,12,rx=R-.129,detail=2)
    box('dark',0,.159,0,.224,.192,.332,detail=2)

def auditorium_art():
    """Original silhouettes for the two flanking school activity posters."""
    with proto('rc_suit'):
        # Space suit with outer tethers, blue rings, pack and helmet.
        box('rcCloud',0,0,.49,.632,.028,.947,bevel=.027,detail=1)
        for s in (-1,1):
            x=s*.405
            for a,b in [((x,-.029,.673),(s*.504,-.032,.417)),
                        ((s*.504,-.032,.417),(s*.490,-.034,.133))]:
                rod('ivory',a,b,.113,12,detail=1)
            ball('rcPale',x,-.028,.669,.157,sy=.123,sz=.153,detail=1)
            for z in (.54,.28):
                rod('rcEnamel',(s*.477,-.044,z),(s*.487,-.044,z-.034),.119,10,detail=2)
            ball('white',s*.489,-.037,.109,.118,sy=.113,sz=.12,detail=2)
        box('ivory',0,-.104,.386,.645,.109,.714,bevel=.022,detail=1)
        for z,r,c in [(.761,.338,'rcScreen'),(.815,.325,'rcCloud'),(.873,.306,'white')]:
            cyl(c,0,-.096,z,r,.076,20,detail=1)
        ball('white',0,-.135,1.073,.352,sy=.192,sz=.362,n=18,detail=1)
        ball('rcSpace',0,-.241,1.068,.299,sy=.106,sz=.274,n=20,detail=1)
        ball('#94b3c0',-.085,-.34,1.198,.072,sy=.016,sz=.033,ry=-.314,detail=2)
        box('rcEnamel',0,-.166,.122,.626,.023,.065,detail=1)
        for s in (-1,1):
            cyl('rcFold',s*.178,-.191,.277,.089,.052,14,rx=R,detail=1)
            cyl('rcSoft',s*.178,-.222,.277,.056,.018,14,rx=R,detail=2)
        box('rcCeleste',.156,-.177,.598,.178,.023,.098,detail=1)
        box('red',-.143,-.178,.589,.141,.026,.091,detail=1)
        cyl('gold',-.183,-.195,.605,.012,.008,6,rx=R,detail=2)
    with proto('rc_chemistry'):
        # A simple educational relief in place of identifiable student portraits.
        for x,z,w in [(-.44,.011,.516),(.12,.067,.718),(.46,.145,.634)]:
            box('rcEnamel',x,-.022,z+.035,w,.026,.064,detail=1)
            box('white',x,-.041,z+.033,w-.047,.017,.042,detail=2)
        for x,h,c in [(-.71,.64,'#dc8964'),(-.12,.82,'#7db4c2'),(.542,.449,'#c99136')]:
            y=-.075
            p=[(x-.199,y,.211),(x+.199,y,.211),(x+.05,y,.211+h*.64),(x-.05,y,.211+h*.64)]
            mesh('rcCloud',p,[(0,1,2,3)],detail=1)
            p=[(x-.177,y-.008,.221),(x+.177,y-.008,.221),(x+.136,y-.008,.22+h*.241),(x-.136,y-.008,.22+h*.241)]
            mesh(c,p,[(0,1,2,3)],detail=1)
            box('ivory',x,y,.211+h*.813,.103,.022,.385*h,detail=1)
            box('white',x,y,.211+h,.158,.022,.052,detail=1)
            for j in range(3):
                cyl('rcWhite',x+.04*sin(j*3.57+x),y,.294+h+j*.159,.019+j*.011,.021,10,rx=R,detail=2)

def lecture_posters():
    """Flat, original illustrations for the side panels in the second hall.
    The reference shows a group taking notes and two flight suits. The faces
    and the graphic details here are anonymous reconstructions.
    """
    # The painted wings leave strips of white wall beside both speakers.
    width_ratio=.802
    def poly(m,layer,pts):
        vs=[(x*width_ratio,-.0016*layer,z) for x,z in pts]
        # Order the plane toward the audience even for mirrored sleeves.
        area=sum(p[0]*q[1]-p[1]*q[0] for p,q in zip(pts,pts[1:]+pts[:1]))
        if area<0:vs.reverse()
        mesh(m,vs,[(0,i,i+1) for i in range(1,len(vs)-1)],detail=1)
    def rectangle(m,n,x,z,w,h):
        poly(m,n,[(x-w/2,z-h/2),(x+w/2,z-h/2),(x+w/2,z+h/2),(x-w/2,z+h/2)])
    def oval(m,n,x,z,a,b,r=0,k=20):
        vs=[]
        for i in range(k):
            t=2*pi*i/k;u=a*cos(t);v=b*sin(t)
            vs.append((x+u*cos(r)-v*sin(r),z+u*sin(r)+v*cos(r)))
        poly(m,n,vs)
    def stroke(m,n,x,z,u,v,d):
        q=math.hypot(u-x,v-z);a=d*.5*(v-z)/q;b=d*.5*(x-u)/q
        poly(m,n,[(x+a,z+b),(x-a,z-b),(u-a,v-b),(u+a,v+b)])
    with proto('rc_hall_class'):
        rectangle('#865747',1,0,1.05,5.104,2.093)
        for i in range(8):
            x=-2.211+.612*i
            rectangle('#775041',2,x,1.72,.57,.69)
            rectangle('#553b32',3,x,1.72,.483,.577)
            for j in range(4):
                h=.206+.184*(.5+.5*cos(i+j*13.1))
                rectangle(('#8b5949','#cda881','#9c855f','#ad6f4a')[j],4,x+.085*j-.118,1.47+h*.5,.072,h)
        # Figures in the back row and two pale table leaves.
        for j in range(7):
            x=-2.121+j*.687
            c=('#e9b692','#c18f72','#dcac82')[j%3]
            oval('#b7b3a7',5,x,.913,.45,.58)
            oval(c,6,x,1.473,.201,.264,.19)
            oval('#352f31',7,x+.034,1.629,.229,.173,.1)
            stroke('#8b3940',8,x-.159,1.193,x+.102,1.117,.061)
        rectangle('#c7a571',9,0,.447,5.105,.307)
        rectangle('#8e593c',10,0,.091,5.106,.162)
        # Foreground pupils, looking down at their work.
        for j,x in enumerate((-1.603,-.474,.638,1.771)):
            with at(x*width_ratio,0,.006):
                c=('#d79570','#e9b18a','#e4ac81','#d29575')[j]
                hair=('#2b2020','#352626','#231b19','#2a2020')[j]
                rectangle('rcPale',12,-.43,.367,.664,.066)
                poly('#c5c2b8',14,[(-.225,.472),(-.171,1.073),(.105,1.292),(.436,1.253),(.633,1.017),(.617,.082),(.214,.025)])
                poly('#e2dcd2',15,[(-.134,1.033),(.234,1.249),(.525,1.091),(.560,.117),(.14,.178)])
                poly(c,16,[(-.126,1.254),(-.015,1.484),(.180,1.357),(.182,1.144),(.025,1.044)])
                poly('#9e4443',17,[(-.126,1.196),(.021,1.062),(.223,1.231),(.298,1.156),(.061,.980),(-.16,1.11)])
                oval(c,18,-.084,1.41,.261,.324,-.49)
                oval(hair,19,.031,1.58,.314,.273,-.07)
                oval(hair,20,-.232,1.655,.165,.128,.31)
                oval(c,21,.068,1.367,.055,.079,.38)
                stroke('#604339',22,-.284,1.302,-.216,1.279,.016)
                if j%2:
                    oval(hair,22,.267,1.542,.111,.145,.11)
                    oval(hair,22,.343,1.373,.078,.254,.374)
                poly('#acb0ae',23,[(.192,1.172),(.432,1.193),(.607,.957),(.578,.602),(.306,.594),(.181,.873)])
                poly('#e9e6dc',24,[(.243,1.158),(.441,1.167),(.582,.984),(.535,.651),(.283,.722),(.179,.902)])
                stroke('#1f4259',25,.293,.744,.533,.679,.049)
                stroke('#9b4142',25,.282,.691,.525,.627,.034)
                poly(c,26,[(.327,.677),(.503,.599),(.372,.404),(-.342,.353),(-.417,.456),(.229,.503)])
                oval('#ebbd98',27,-.428,.424,.115,.075,.23)
                stroke('#4a5763',28,-.502,.35,-.424,.622,.024)
                rectangle('#e5dfcd',29,-.554,.344,.272,.020)
                stroke('#c7c4b3',30,-.232,.022,-.109,.18,.024)
    with proto('rc_hall_flight'):
        # Tinted visor and ribbed collar. No portrait or photographed pixels.
        rectangle('#112e57',1,0,1.041,5.094,2.067)
        for j in range(57):
            x=2.47*cos(j*5.49);z=1.039+.97*sin(j*1.715)
            oval('#8facca',2,x,z,.008+.005*(j%4),.008+.005*(j%4),k=6)
        for j,x in enumerate((-1.654,.07,1.754)):
            with at(x*width_ratio,0,.017):
                for s in (-1,1):
                    oval('#b1bfc3',4,.529*s,.596,.278,.433,-s*.157)
                    oval('#e3e7e4',5,.618*s,.491,.217,.397,-s*.115)
                    oval('#c8cccb',6,.608*s,.159,.19,.147)
                    for k in range(3):stroke('#26344b',7,s*.462,.319+k*.069,s*.791,.382+k*.069,.023)
                    stroke('#aa4241' if s>0 else '#3768a1',8,s*.48,.764,s*.735,.708,.085)
                poly('#e9e8dc',9,[(-.507,.016),(-.491,.941),(-.382,1.10),(.378,1.10),(.491,.941),(.507,.016)])
                for n,m,a,b,z in [(10,'#435566',.540,.269,1.032),(11,'#d5dcda',.485,.196,1.078),
                                      (12,'#8a9ba5',.447,.447,1.459),(13,'#efeee4',.416,.439,1.51),
                                      (14,'#254471',.357,.303,1.501),(15,'#121f35',.334,.266,1.474)]:
                    oval(m,n,0,z,a,b,k=26)
                oval('#859ba6',16,-.108,1.61,.124,.032,.263)
                for s in (-1,1):
                    stroke('#71899c',17,s*.413,1.00,s*.396,.172,.047)
                    stroke('#3a4763',18,s*.33,.86,s*.292,.027,.041)
                    for k,m,r in [(19,'#788491',.118),(20,'#333a40',.087),(21,'#b9c1c8',.028)]:
                        oval(m,k,s*.156,.314,r,r)
                rectangle('#be3431',19,.146,.768,.221,.143)
                rectangle('#e6ae3c',20,.089,.803,.034,.034)
                oval('#39619a',19,-.146,.727,.087,.091)
                oval('#dce7de',20,-.146,.727,.046,.047)
                rectangle('#233858',22,0,.103,.705,.053)

def lecture_remote():
    box('ivory',0,0,.013,.066,.153,.026,bevel=.007,detail=2)
    box('rcSoft',0,.031,.026,.047,.046,.004,bevel=.003,detail=2)
    for u in (-.015,0,.015):
        for v in (-.006,-.026,-.046):
            cyl('rcDeskEdge',u,v,.027,.0047,.003,7,detail=2)
    cyl('rcRedvelvet',-.017,.061,.027,.007,.003,8,detail=2)


def hall_prototypes():
    lecture_posters()
    mat('rcDaisBack','151b22',.81)
    with proto('rc_clicker'):lecture_remote()
    with proto('rc_darkchair'):front_chair('rcDaisBack',executive=True)
    with proto('rc_rostrum'):lectern()
    with proto('rc_demo'):work_table(2.116,.577,.76,top='rcHallDesk',frame='dark')
    with proto('rc_cherrytable'):conference_table()
    with proto('rc_tierchair'):tier_chair()
    with proto('rc_audio'):wall_speaker()


def forum_screen(y,top,w,h,num):
    """Projection as seen at the August 2026 teaching workshop."""
    with at(0,y,top-h/2):
        box('black',0,.092,0,w+.112,.18,h+.12,bevel=.013)
        box('rcScreen',0,-.005,0,w,.014,h)
        box('rcForum',0,-.013,0,w-.032,.008,h-.032,detail=1)
        if num==2:
            # Broad blue gradient and the dark title mark visible on the slide.
            for k in range(22):
                amt=(k+.5)/22
                tone='%02x%02x%02x'%(round(5+3*amt),round(86-42*amt),round(165-41*amt))
                m=mat('rcForum'+str(k),tone,.829,emit=.154)
                box(m,0,-.01753,(amt-.5)*(h-.032),w-.032,.00056,(h-.032)/22,detail=1)
            box('rcSoft',-.074*w,-.023,.412*h,.415,.004,.078,bevel=.002,detail=1)
        for side in (-1,1):
            vs=[];fs=[]
            for row in range(17 if num==2 else 13):
                for col in range(41):
                    u=(col+.5)/41
                    v=(row+.5)/(17 if num==2 else 13)
                    x=side*(.204+u*.285+.054*(1-v)*(.54-u))*w
                    if num==2:
                        x=side*(.125+u*.354+.061*(1-v)*(.559-u))*w
                        z=(-.118-.259*v-.109*(1-u)+(.126+.047*v)*u*u)*h
                    else:z=(-.121-.236*v*(.413+u*.556)-.061*(1-u)+.064*u*u)*h
                    r=(.003+.006*v+.012*v*v if num==2 else .003+.005*v+.009*v*v)
                    if abs(x)+r>w*.493 or abs(z)+r>h*.49:continue
                    i=len(vs)
                    vs.extend([(x-r,-.018,z-r),(x+r,-.018,z-r),(x+r,-.018,z+r),(x-r,-.018,z+r)])
                    fs.append((i,i+1,i+2,i+3))
            mesh(mat('rcForumWave','268ecb',.69,emit=.096) if num==2 else 'rcForumInk',vs,fs,detail=1)
        def line(txt,x,z,span,height):
            text3d(txt,x*w,-.022,z*h,span*w,height,'rcWhite',font='sans',depth=.002,detail=1)
        if num==2:
            line('2026年洛阳市教师攀升体系建设',-.313,.431,.315,.123)
            line('河 洛 名 师 说',0,.238,.471,.461)
            line('（第一期）',0,.128,.108,.175)
            line('高中生物名师工作室',0,-.001,.423,.279)
            for j,(a,b) in enumerate([('主办单位','洛阳市教育局'),('承办单位','洛阳市教师发展中心'),('协办单位','洛阳市第二高级中学')]):
                line(a,-.126,-.114-j*.061,.078,.147)
                line(b,-.057+.0096*len(b),-.114-j*.061,.0192*len(b),.147)
            line('2026年8月28日',0,-.335,.17,.153)
        else:
            line('航天科普进校园',-.355,.427,.209,.143)
            line('科 学 与 梦 想',0,.141,.453,.463)
            line('洛阳市第二高级中学',0,-.113,.344,.247)
        interact('screen',0,-.031,0,w=w,h=h,slide='stars')


def hall_stage(w,depth,h,num):
    """Local origin at the middle of the rear wall, front in positive Y."""
    edge=depth-3.83
    a=.318
    span=w-2.01
    with at(0,edge,0):
        rect('rcMaple',-span*.5,0,span*.5,3.704,0,a,True,0)
        rect('rcCherry',-span*.5,-.379,span*.5,0,0,a/2,True)
        box('rcMaple',0,-.189,a/2-.009,span,.379,.019,detail=1)
        for y,z in ((-.37,a/2),(.01,a)):
            box('brass',0,y,z+.002,span-.033,.018,.004,detail=2)
        # A six-position conference bench, podium, microphones and presentation laptop.
        for j in range(6):
            u=(j-2.5)*1.336+(.124 if num==2 else 0)
            inst('rc_cherrytable',u,1.319,a,detail=1)
            seat(u,2.154,a,pi,'rc_darkchair' if num==2 else 'rc_armchair',j==2 and num==2)
        xr=-4.461 if num==2 else -4.725
        inst('rc_rostrum',xr,1.245,a,detail=1)
        box('rcSoft',3.844,1.26,a+.825,.37,.242,.023,detail=2)
        box('rcSoft',3.844,1.131,a+.944,.37,.022,.235,rx=.216,detail=1)
        if num==1:inst('rc_plant',5.462,2.34,a,scale=1.307,detail=1)
        if num==2:
            view('lectern','讲台视角',(xr,2.132,1.62+a),(-1.722,-6.64,1.78),fov=86,area='二号报告厅',
                note='讲台、深色会议长桌和浅灰阶梯桌参照校内集体备课实景。')
    screenw=8.51 if num==2 else 8.164
    screenh=screenw*.484
    top=h-.418
    # The school image has a broad black frame, a bright screen and two panels.
    box('rcSoft',0,depth-.172,top-screenh/2,screenw+.256,.149,screenh+.228,bevel=.025)
    forum_screen(depth-.414,top,screenw,screenh,num)
    for s in (-1,1):
        bw=4.166 if num==2 else (w-screenw-.23)*.5
        x=s*(screenw*.5+.056+bw*.5)
        y=depth-.162
        hh=2.115
        z=top-hh/2+.024
        box('rcEnamel',x,y,z,bw,.061,hh+.153,detail=1)
        box('rcPanel' if s>0 else '#8e4e38',x,y-.044,z,bw-.038,.021,hh,detail=1)
        if num==2:
            inst('rc_hall_flight' if s>0 else 'rc_hall_class',x,y-.062,z-hh*.495,detail=1)
        elif s>0:
            sky_dots(x,y-.064,z,bw,hh,44,seed=num+2,d=2)
            for dx in (1.017,2.626):
                inst('rc_suit',screenw*.5+dx,y-.148,z-hh*.492,scale=1.279,detail=1)
        else:
            inst('rc_chemistry',-screenw*.5-1.418,y-.104,z-hh*.442,scale=1.281,detail=1)
            for dx in (-1,1):
                cyl('#d09859',x+dx*1.251,y-.063,z+.444,.081,.014,16,rx=R,detail=1)
                cyl('#ecc397',x+dx*1.382,y-.066,z+.276,.056,.014,16,rx=R,detail=2)
        inst('rc_audio',s*(w*.5-.57),depth-.411,top-2.498,detail=1)
        ax=s*6.615 if num==2 else s*(w*.5-.45)
        # The condenser sits on the wooden stage, which stops short of the side wall.
        az=a if abs(ax)<span*.5 else 0
        box('ivory',ax,depth-.385,az+1.017,.603,.52,2.034,detail=1,solid=True)
        box('rcSoft',ax,depth-.649,az+1.772,.512,.016,.381,detail=1)
        box('rcFold',ax,depth-.649,az+.917,.512,.016,.086,detail=1)
        box('rcPale',ax,depth-.649,az+1.403,.134,.018,.072,detail=1)
        for k in range(8):
            box('rcBaffle',ax,depth-.662,az+1.933-.043*k,.484,.023,.016,detail=2)
        for k in range(7):
            box('rcBaffle',ax,depth-.662,az+.812-.044*k,.482,.023,.018,detail=2)
        exit_sign(s*(5.815 if num==2 else w*.5-1.232),depth-.149,.722)
        if num==2:
            for u in (5.258,5.392):
                box('ivory',s*u,depth-.137,.75,.105,.022,.109,detail=1)
                for j in (-1,1):
                    box('dark',s*u+j*.012,depth-.151,.750,.005,.004,.018,detail=2)
    if num==2:
        path('rcSoft',[(3.968,depth-2.51,1.137),(4.175,depth-2.374,.978),
                       (4.243,depth-2.123,.419),(4.203,depth-1.963,.328),
                       (4.122,depth-1.84,.328),(4.189,depth-.87,.328),
                       (4.677,depth-.428,.328),(5.154,depth-.251,.346),
                       (5.255,depth-.171,.747)],.009,6,detail=2)
    # A freestanding teaching bench in front of the stage.
    for x in (-3.24,3.24):
        inst('rc_demo',x,depth-4.551,0,detail=1)
        inst('rc_book',x-.284,depth-4.601,.764,scale=.75,detail=2)
        if x<0:inst('rc_microscope',x+.316,depth-4.575,.76,detail=2)
        else:inst('rc_monitor',x+.338,depth-4.589,.76,pi+.39 if num==2 else pi,detail=2)
    light(0,depth-2.029,h-.489,377,'#f7f4ed',7.644,sy=2.721,when='always')

def hall_seating(w,depth,num):
    """Stepped audience area. The aisles and chair rows share each tread."""
    nrows=10 if num==2 else 14
    counts=(6,8,6) if num==2 else (5,6,5)
    pitch=(depth-6.033-1.219)/nrows
    lane=1.227
    width=.712 if num==2 else .704
    span=sum(counts)*width+2*lane
    rise=.147 if num==2 else .136
    end=depth-6.033
    rear=rise*(nrows-1)
    rect('rcStone',-w*.5+.096,.083,w*.5-.096,1.219,0,rear)
    for i in range(nrows):
        y=end-(i+1)*pitch
        z=rise*i
        x=-span/2
        if i:
            rect('rcStone',-w*.5+.097,y,w*.5-.097,y+pitch,0,z)
        box('rcPale',0,y+pitch-.021,z+.003,w-.359,.042,.006,detail=1)
        for j,n in enumerate(counts):
            length=n*width
            # Near-constant bench widths but several continuous desk sections.
            box('rcFold',x+length/2,y+pitch-.248,z+.748,length-.038,.422,.044,bevel=.006,solid=True,detail=1)
            box('rcHallDesk',x+length/2,y+pitch-.248,z+.774,length-.046,.404,.014,detail=1)
            box('rcBirch',x+length/2,y+pitch-.46,z+.76,length-.045,.008,.033,detail=2)
            box('rcFold',x+length/2,y+pitch-.098,z+.495,length-.076,.033,.369,detail=1)
            box('collision',x+length/2,y+pitch-.097,z+.373,length-.084,.127,.728,solid=True)
            for k in range(n+1):
                u=x+k*width
                if k%2==0 or k==n:
                    if k==0:u+=.053
                    if k==n:u-=.053
                    box('dark',u,y+pitch-.159,z+.366,.055,.082,.731,detail=1)
                    box('rcFold',u,y+pitch-.23,z+.029,.079,.343,.052,detail=2)
                elif k<n:
                    box('rcFold',u,y+pitch-.248,z+.782,.006,.396,.002,detail=2)
                if k==n:continue
                u=x+(k+.5)*width
                inst('rc_tierchair',u,y+.28,z,detail=1)
                if i in (0,4,nrows-1) and j==1 and k in (0,n-1):
                    interact('seat',u,y+.323,z+1.18,yaw=0)
                if num==2 and j==1 and i==0 and k==3:
                    inst('rc_clicker',u+.081,y+pitch-.246,z+.782,.411,detail=2)
                if (3*k+5*i+7*j)%23==0:
                    inst('rc_book',u+.053,y+pitch-.227,z+.788,.117*sin(k*1.216+i),scale=.718,detail=2)
            x+=length+lane
        for s in (-1,1):
            if i>0:
                box('rcDay',s*(w*.5-.412),y+pitch+.006,z-.079,.171,.016,.026,detail=2)
    if num==2:
        view('lecture','二号报告厅',(.12,.659,1.62+rear),(-.3056,depth-1.849,2.7037),fov=41.766,area='二号报告厅',
             note='校内教研照片可见大屏、挂图、红木色会议桌和阶梯桌椅。展板内容为重绘，位置和排数按建筑体量估算。')
    else:
        x=-span/2+width*counts[0]+lane/2
        row=nrows-4
        view('lecture_one','一号报告厅',(x,end-(row+.5)*pitch,1.62+row*rise),(.554,depth-2.037,2.331),fov=74,area='一号报告厅',
             note='校园附图可辨报告厅位置。室内参考同校二号报告厅，排布按体量推测。')
    return rear


def hall_fabric(w,d,h,num):
    """Acoustic panels, cast ribs, linear lighting and the front ceiling cove."""
    for side in (-1,1):
        # The door sits between the first row and the stage on the left.
        intervals=[(.13,d-.094)] if side>0 else [(.13,d-6.28),(d-3.79,d-.094)]
        for y0,y1 in intervals:
            x=side*(w*.5-.125)
            ht=2.543
            box('rcBirch',x,(y0+y1)/2,ht*.5,.045,y1-y0,ht,detail=1)
            box('rcOak',x-side*.025,(y0+y1)/2,ht,.036,y1-y0,.039,detail=1)
            box('rcWalnut',x-side*.024,(y0+y1)/2,.064,.038,y1-y0,.128,detail=1)
            for y in lin(y0,y1,round((y1-y0)/.208)+1):
                box('rcOak',x-side*.029,y,ht*.5,.012,.008,ht,detail=2)
        for y in (4.52,d-8.23):
            x=side*(w*.5-.217)
            box('concrete',x,y,h*.5,.231,.463,h)
            box('rcBirch',x-side*.082,y,1.324,.146,.496,2.648,detail=1)
        if num==2:
            # Visible paired oak trims. The left entry and its moving leaves stay
            # as built. The opposite side is a fixed wall panel, with no exit.
            with at(side*(w*.5-.177),d-5.035,0,-side*R):
                box('rcBirch',0,.012,2.480,2.698,.062,.211,detail=1)
                box('rcOak',0,-.015,2.373,2.696,.052,.063,detail=1)
                box('rcOak',0,-.013,2.572,2.697,.049,.024,detail=1)
                for f in (-1,1):
                    box('rcOak',f*1.266,-.003,1.175,.107,.065,2.35,detail=1)
                    box('rcBirch',f*1.286,-.038,1.182,.031,.016,2.30,detail=2)
                    if side>0:
                        box('oak',f*.601,.004,1.175,1.19,.038,2.318,detail=1)
                        box('rcOak',f*.599,-.021,1.873,.183,.017,.642,detail=2)
                        box('rcPale',f*.599,-.033,1.873,.126,.015,.583,detail=1)
                        box('rcNameplate',f*.121,-.022,1.064,.082,.017,.321,detail=2)
                        box('rcWalnut',f*.601,-.024,.071,1.188,.021,.117,detail=2)
                if side>0:
                    box('rcWalnut',0,.002,1.175,.016,.018,2.318,detail=2)
        if side<0:
            # Facing into the room from the door head.
            with at(-w*.5+.151,d-5.035,0,R):exit_sign(0,0,2.68,.561)
        else:
            inst('rc_clock',w*.5-.176,d-4.915,2.972,-R,detail=1)
    # Front cove. Narrow light channels follow the stage edge.
    box('ceiling',0,d-2.074,h-.129,w-.194,3.924,.258)
    for y in (d-.743,d-2.719,d-3.887):
        box('rcBaffle',0,y,h-.26,w-.518,.143,.051,detail=1)
        box('rcDay',0,y,h-.291,w-.561,.088,.016,detail=1)
    for i,y in enumerate(lin(.321,d-4.127,5 if num==2 else 6)):
        box('concrete',0,y,h-.293,w-.151,.269,.589)
        if i>0:
            box('ceiling',0,y-.168,h-.233,w-.482,.047,.422,detail=1)
        if y>1:
            for x in lin(-w*.5+2.617,w*.5-2.617,5):
                box('rcBaffle',x,y-1.581,h-.179,.187,2.011,.084,detail=1)
                box('rcDay',x,y-1.581,h-.228,.134,1.964,.02,detail=1)
    for side in (-1,1):
        box('concrete',side*w*.237,(d-4.092)*.5,h-.219,.248,d-4.201,.431)
        light(side*w*.226,(d-3.777)*.5,h-.713,463,'#f9f8f3',w*.41,sy=d-5.174,when='always')
    for x in (-.18*w,.18*w):
        y=d-3.806
        box('rcSoft',x,y,h-.445,.306,.329,.175,bevel=.011,detail=1)
        rod('rcSoft',(x,y-.142,h-.458),(x,y-.242,h-.478),.051,10,detail=2)
        rod('blueglass',(x,y-.242,h-.478),(x,y-.259,h-.484),.041,10,detail=2)

def theatre(w,d,h,num):
    """Hall envelope occupies the broad part of each upper floor."""
    hall_stage(w,d,h,num)
    rear=hall_seating(w,d,num)
    hall_fabric(w,d,h,num)
    # Four banks of sound absorbers and a rear-wall projection camera.
    for j,x in enumerate(lin(-w*.5+2.925,w*.5-2.925,5)):
        box('rcTuft',x,.185,rear+1.38,1.715,.103,1.98,detail=1)
        for z in (rear+.898,rear+1.432):
            box('rcPale',x,.245,z,1.708,.032,.024,detail=2)
    box('rcSoft',0,.304,rear+2.386,.382,.174,.191,detail=2)
    rod('rcPiano',(0,.389,rear+2.341),(0,.488,rear+2.341),.065,12,detail=2)

def lecture_level(width,depth,num):
    name='二号报告厅' if num==2 else '一号报告厅'
    part(name+' · 二层')
    hall_x=4.90
    h=5.746 if num==2 else 5.912
    z=F[1]
    deck(0,0,width,depth,z,((.20,.16,4.60,9.76),),m='tile')
    # Main wall. The vestibule side is solid above the 3 m door transom.
    divider((hall_x,depth),(hall_x,0),z,[(5.035,2.49,name)],height=3.074,glaze=False,style='wood',
            skirt=None,flip=-1,openfrac=.74)
    cross((hall_x,depth),(hall_x,0),z+3.074,'ivory',h-3.074)
    ribbon((0,0),(hall_x,0),z,.577,3.666,m='chalk',top=h,bay=4.98)
    ribbon((0,depth),(0,0),z,.685,3.688,m='chalk',top=h,bay=5.017)
    if num==2:
        ribbon((hall_x,depth),(0,depth),z,.717,3.698,m='chalk',top=h,bay=5.22)
    else:
        curtain_door((hall_x,depth),(0,depth),z,2.426,2.55,h=G,opened=.697)
        cross((0,depth),(hall_x,depth),z+G,'chalk',h-G,.226)
    cross((hall_x,0),(width,0),z,'chalk',h,.226)
    cross((width,0),(width,depth),z,'chalk',h,.226)
    cross((width,depth),(hall_x,depth),z,'chalk',h,.226)
    # White folded side cheek, a few measured horizontal reveals and a soft downstand.
    for a,b in [((hall_x,0),(width,0)),((width,0),(width,depth)),((width,depth),(hall_x,depth))]:
        with frame2(a,b,z):
            length=dist(a,b)
            for i in range(1,5):
                box('panel',length*.5,-.119,h*i/5,length,.021,.014,detail=1)
            for u in lin(.124,length-.124,round(length/1.21)+1):
                box('panel',u,-.119,.5*h,.013,.021,h,detail=1)
            box('concrete',length*.5,-.144,.164,length,.084,.328)
    # The design bird's-eye shows a single long strip on the north pavilion roof.
    roof=z+h+T
    if num==2:
        deck(0,0,width,depth,roof,((2.98,3.572,4.362,14.814),),m='roof')
        parapet(0,0,width,depth,roof,h=.438,lip=.084)
        for x in (2.949,4.394):box('rcBaffle',x,9.18,roof+.196, .067,11.345,.393)
        for y in (3.541,14.83):box('rcBaffle',3.669,y,roof+.196,1.46,.061,.393)
        rect('tint',2.981,3.572,4.362,14.814,roof+.393,.047,True)
        for y in lin(3.55,14.819,12):
            box('alu',3.669,y,roof+.444,1.406,.042,.054,detail=1)
    else:
        deck(0,0,width,depth,roof,m='roof')
        parapet(0,0,width,depth,roof,h=.393,lip=.077)
        for x in (3.873,8.984,14.44):
            for y in (1.923,depth-1.79):roof_vent(x,y,roof)
    # Upper stair lobby. Doors are clear even when the leaves swing into the lobby.
    for x in (.226,4.546):
        cross((x,.158),(x,9.76),F[2]-T,'chalk',h-G,.152)
    for y in (10.846,depth-1.093):
        inst('rc_plant',.711,y,z,detail=1)
    for y in lin(11.024,depth-2.173,3):
        inst('rc_panel',2.406,y,z+h-.396,detail=1)
    light(2.374,depth-4.821,z+h-1.1,143,'#fff4eb',3.62,sy=4.26,when='always')
    with at((width+hall_x)/2,0,z):
        theatre(width-hall_x,depth,h,num)


def seminar_room(a,b,z,kind):
    """Ground-level small group rooms. Leave enough room behind the back pair."""
    center=(a+b)*.5
    w=b-a
    inst('rc_plant',b-.65,9.131,z,detail=1)
    inst('rc_ac',a+.205,4.451,z+2.926,R,detail=1)
    panel_grid(a+1.215,1.814,b-1.275,7.946,z,2,3,power=205)
    if kind==0:
        for j in (0,1):
            y=3.107+3.491*j
            reading_island(center,y,z,2 if w>7 else 1,'rc_whitechair',seat_at=0 if not j else -1)
        inst('rc_clock',b-.132,3.202,z+2.836,-R,detail=1)
    elif kind==1:
        for i in (-1,1):
            x=center+(w*.22)*i
            for j in (0,1,2):
                y=2.188+2.044*j
                inst('rc_desk',x,y,z,detail=1)
                for s in (-1,1):
                    seat(x+s*.402,y+.697,z,pi,'rc_bluechair')
                inst('rc_book',x+.403,y+.088,z+.768,pi-.073,scale=.68,detail=2)
        for j in (0,1):
            inst('rc_stack'+str(j),a+.356,7.313+j*1.189,z,R,detail=1)
        inst('rc_monitor',center-w*.22-.342,2.039,z+.76,pi,detail=1)
    else:
        for s in (-1,1):
            for j in (0,1,2):
                x=center+1.284*s
                y=2.27+j*2.229
                inst('rc_easel'+str((j+1)%3),x,y,z,pi+.226*s,detail=1)
                inst('rc_stool',x,y+.778,z,detail=1)
        for j in range(4):
            inst('rc_art'+str(j%3),a+.127,2.252+j*1.699,z+1.611,R,detail=1)

def report_ground(width,d,num):
    name='二号报告厅' if num==2 else '一号报告厅'
    part(name+' · 首层')
    w=width
    z=Z
    deck(0,0,w,d,z,m='terrazzo')
    steps_well(.2,.16,count=1)
    c=13.994 if num==2 else 12.271
    a,b=c-1.563,c+1.563
    # Entries from both flanks, and a glazed entry through the central passage.
    ribbon((0,0),(a,0),z,.603,3.389)
    curtain_door((a,0),(b,0),z,b-c,2.61,opened=.765)
    ribbon((b,0),(w,0),z,.608,3.383)
    ribbon((0,d-8.014),(0,0),z,.812,3.336)
    curtain_door((0,d),(0,d-8.014),z,4.443,2.692,opened=.653)
    ribbon((w,0),(w,d-8.014),z,.792,3.434)
    curtain_door((w,d-8.014),(w,d),z,3.534,2.688,opened=.691)
    curtain_door((w,d),(0,d),z,w-2.643,2.728,opened=.724)
    # Piers, canopy and signage at the main entry. The canopy is shallow and column-free.
    for x in (a-.308,b+.308):
        posts(x,0,z,z+G,.466,'rcPorch')
    box('chalk',c,-.724,z+3.177,5.779,1.716,.232)
    box('panel',c,-1.583,z+3.348,5.777,.038,.564)
    for x in (c-.966,c+.966):
        inst('rc_spot',x,-.85,z+3.052,detail=1)
    text3d(name,c,-1.622,z+3.348,3.232,.397,'brass',font='bold',depth=.049,detail=0)
    for a0,b0 in [((0,0),(w,0)),((w,0),(w,d)),((w,d),(0,d)),((0,d),(0,0))]:
        with frame2(a0,b0,z):
            length=dist(a0,b0)
            box('chalk',length/2,0,H-.128,length+.077,.311,.259)
            box('rcBaffle',length/2,-.156,H-.201,length+.077,.023,.048,detail=1)
    for x in (a,b):
        cross((x,.069),(x,9.732),z,'ivory')
    for x0,x1,title,k in ((4.601,a,'研习室' if num==2 else '社团教室',0 if num==2 else 1),
                           (b,w,'活动室' if num==2 else '创作室',1 if num==2 else 2)):
        divider((x1,9.752),(x0,9.752),z,[((x1-x0)/2,1.723,title)],style='white',glaze=True,openfrac=.52)
        seminar_room(x0,x1,z,k)
    for x in (a+.51,b-.51):
        inst('rc_plant',x,1.803,z,detail=1)
    for x in (a+.093,b-.093):
        corridor_displays(x,5.39,z,n=3,rz=R if x<c else -R)
    panel_grid(c,2.274,c,8.03,z,1,3,power=127)
    # Foyer information wall, sofas and a clear path from the flank doors to the stair.
    for j,x in enumerate((7.11,w-3.878)):
        posts(x,d-1.134,z,z+G,.404,'concrete',rounds=True)
        inst('rc_sofa2' if j else 'rc_sofa',x,d-1.925,z,pi,detail=1)
        inst('rc_plant',x+1.411,d-1.531,z,detail=1)
        inst('rc_plant',x-1.291,d-1.535,z,detail=1)
        if d>20:
            inst('rc_sofa2',x,11.114,z,detail=1)
    panel_grid(1.842,11.524,w-1.629,d-1.277,z,5,3,power=247)
    inst('rc_waste',4.966,10.222,z,detail=1)
    light(2.338,4.656,z+H+3.061,97,'#fff5de',2.102,sy=5.606,when='always')
    # School event display below the stair; inset letters above a narrow shelf.
    box('rcEnamel',2.395,9.857,z+3.031,3.148,.054,.512,detail=1)
    text3d(name+'    2F',2.395,9.892,z+3.031,2.628,.252,'white',pi,font='bold',depth=.006,detail=1)
    for x in (1.006,3.775):
        rod('rcCasement',(x,9.857,z+3.288),(x,9.857,z+G),.012,8,detail=2)


def lecture_hall():
    hall_prototypes()
    for x,y,w,d,num in [(-14,223,24,18,2),(-15,251,21,22,1)]:
        with at(x,y,0):
            report_ground(w,d,num)
            lecture_level(w,d,num)
            if num==1:
                student_center()


def growth_gallery():
    """A career-planning exhibition around the two-storey commons."""
    with at(10.487,39.892,Z,0):
        # Freestanding display. Two slatted oak cheeks support a full-width name strip.
        posts(-3.58,0,0,3.512,.189,'rcOak')
        posts(3.58,0,0,3.512,.189,'rcOak')
        box('rcBirch',0,0,1.738,7.152,.231,3.474,solid=True)
        for x in lin(-3.395,3.395,46):
            box('rcOak',x,-.123,1.749,.027,.037,3.499,detail=2)
        box('rcSpace',0,-.142,2.957,6.637,.046,.722,detail=1)
        text3d('学 生 成 长 中 心',0,-.175,2.96,4.416,.375,'white',font='bold',depth=.013,detail=1)
        corridor_displays(0,-.179,0)
        corridor_displays(0,.166,0,rz=pi)
        for i in (-1,1):inst('rc_plant',i*4.117,-.098,0,detail=1)
    # Low mixed seating with writing desks. Preserve centre passage through the exhibition.
    for x,y in [(3.021,32.471),(3.021,38.869),(17.834,31.215),(17.834,39.651)]:
        with at(x,y,Z):
            for s in (-1,1):
                inst('rc_sofa2' if s<0 else 'rc_sofa',0,s*.993,0,0 if s<0 else pi,detail=1)
            box('rcOak',0,0,.426,1.376,.56,.083,bevel=.019,solid=True,detail=1)
            for s in (-1,1):
                box('rcWalnut',s*.482,0,.193,.105,.481,.386,detail=1)
            inst('rc_book',.176,.017,.48,.329,scale=.86,detail=2)
    for x,angle in ((6.038,R),(14.937,-R)):
        for j in range(5):
            if angle==R and j>=3:continue
            inst('rc_stack'+str(j%3),x,32.719+j*1.189,Z,angle,detail=1)
    # A ring of wood-and-opal light pendants, under the atrium clerestory.
    for i in range(7):
        x=10.536+3.866*cos(2*pi*i/7)
        y=35.402+2.764*sin(2*pi*i/7)
        z=5.048+.674*sin(i*1.717)+.156*i
        cyl('rcCloud',x,y,8.952,.142,.046,12,detail=2)
        rod('rcCasement',(x,y,z+.062),(x,y,8.949),.009,6,detail=1)
        for c,r,a,b in [('rcOak',.217,.388,0),('rcDay',.277,.184,-.166)]:
            cyl(c,x,y,z+b,r,.179,24,r2=a,detail=1)
    light(10.527,35.714,6.416,372,'#fff1df',5.359,sy=4.776,when='always')
    view('growth','学生成长中心',(10.848,30.558,Z+1.62),(10.311,39.497,Z+2.864),fov=82,area='学生成长中心',
         note='生涯展板和左手书架上的两本心理调适手册取自教育报刊的文字记录。封面、展架和中庭布局按用途设计。')

def center_glazing():
    # Raised central rooflight around the light pendants.
    z=F[2]
    for x in (5.095,15.898):
        box('panel',x,35.518,z+.198,.162,8.203,.401)
    for y in (31.452,39.563):
        box('panel',10.501,y,z+.198,10.864,.159,.398)
    rect('tint',5.102,31.461,15.907,39.551,z+.396,.068,True)
    for y in lin(31.458,39.556,8):
        box('rcBaffle',10.499,y,z+.286,10.873,.079,.459)
    for x in lin(5.110,15.901,9):
        box('panel',x,35.497,z+.465,.061,8.202,.079)
    # Raised end cheek echoes the pale folded roof in the architect's perspective.
    slope=2.41/9.8
    for x in (.022,20.974):
        mesh('chalk',[(x,43.2,z),(x,52.998,z+2.41),(x,52.998,z)],[(0,1,2)])
        beam('chalk',(x,43.2,z),(x,53,z+2.41),.231,.219)
    beam('roof',(10.5,43.2,z+.066),(10.5,53,z+2.476),21.131,.163)
    for x in lin(.214,20.734,20):
        beam('panel',(x,43.19,z+.149),(x,53,z+2.559),.031,.044,detail=1)
    cross((0,52.998),(21,52.998),z,'chalk',2.423,.193)
    for x in (3.26,9.272,15.183):
        box('rcCasement',x,53.111,z+1.257,3.273,.085,.689,detail=1)
        for i in range(6):
            box('rcCloud',x,53.17,z+.979+.107*i,3.184,.096,.047,rx=-.317,detail=2)
    for x in (1.797,19.102):
        for y in (30.512,36.812,41.421):roof_vent(x,y,F[2])

def student_center():
    """Southern part of the central pavilions. A shaded walk separates the buildings."""
    part('学生成长中心 · 连廊')
    deck(0,22,4.872,28,F[1],m='pave')
    deck(0,22,4.872,28,F[2],m='roof')
    for x in (.076,4.795):
        rail((x,22.066,F[1]),(x,27.933,F[1]))
        box('chalk',x,25,F[2]-.163,.187,6,.53)
        box('chalk',x,25,F[1]-.165,.187,6,.52)
        for y in (22.36,27.62):
            posts(x,y,.0,F[2]-T,.267,'concrete',rounds=True)
    for z in F[1:3]:
        inst('rc_panel',2.49,25,z-.576,detail=1)
    part('学生成长中心 · 中庭')
    import wellbeing
    wellbeing.prepare()
    deck(0,28,21,53,Z,m='terrazzo')
    deck(0,28,21,53,F[1],((.2,43.2,4.60,52.80),(4.932,31.306,16.073,39.771)),m='terrazzo')
    deck(0,28,21,53,F[2],((5.095,31.452,15.898,39.563),),m='roof')
    parapet(0,28,21,43.2,F[2],sides='new',h=.384,lip=.106)
    center_glazing()
    for x in (4.865,16.139):
        rail((x,31.263,F[1]),(x,39.817,F[1]))
        for y in (31.241,39.831):
            posts(x,y,Z,F[2]-T,.429,'concrete',rounds=True)
            for z in F[1:3]:
                box('chalk',x,35.535,z-.317,.274,8.611,.624)
    for y in (31.241,39.831):
        rail((4.869,y,F[1]),(16.136,y,F[1]))
        for z in F[1:3]:
            box('chalk',10.499,y,z-.349,11.31,.258,.686)
    steps_well(.2,43.2,count=1,rev=True)
    for j,z in enumerate(F[:2]):
        curtain_door((0,28),(4.902,28),z,2.493,2.594,opened=.752)
        if j==0:
            curtain_door((4.902,28),(21,28),z,5.611,2.832,opened=.792)
            curtain_door((21,28),(21,43.22),z,7.275,2.78,opened=.746)
            curtain_door((0,43.22),(0,28),z,7.955,2.78)
        else:
            ribbon((4.902,28),(21,28),z,.332,3.561)
            ribbon((21,28),(21,43.22),z,.411,3.575)
            ribbon((0,43.22),(0,28),z,.411,3.575)
        ribbon((0,53),(0,43.22),z,.807,3.415)
        ribbon((21,43.22),(21,53),z,.807,3.415)
        ribbon((21,53),(0,53),z,.91,3.278,m='chalk')
        cross((12.842,43.224),(12.842,52.935),z)
        names=('沙盘室','音乐放松室') if j else ('成长课堂','研讨室')
        divider((4.60,43.206),(21,43.206),z,[(4.147,1.716,names[0]),(12.351,1.854,names[1])],glaze=True,
                style='white',openfrac=.53 if not j else .948)
        with at(0,43.20,0):
            if j:
                wellbeing.upstairs(panel_grid)
            else:
                seminar_room(4.60,12.842,z,0)
                seminar_room(12.842,21,z,1)
        for x in (2.301,18.662):
            panel_grid(x,30.338,x,41.362,z,1,4,power=117)
        for y in (29.717,41.66):
            panel_grid(5.824,y,15.876,y,z,4,1,power=101)
        for a,b in [((0,28),(21,28)),((21,28),(21,53)),((21,53),(0,53)),((0,53),(0,28))]:
            with frame2(a,b,z):
                box('chalk',dist(a,b)*.5,0,H-.149,dist(a,b),.309,.299)
    box('chalk',10.524,27.231,Z+3.236,6.017,1.725,.267)
    box('panel',10.524,26.360,Z+3.398,6.017,.044,.592)
    text3d('学生成长中心',10.524,26.315,Z+3.398,3.852,.439,'brass',font='bold',depth=.053,detail=0)
    for x in (7.747,13.213):
        posts(x,27.999,Z,F[1]-T,.421,'concrete')
    growth_gallery()
    for x,s in ((1.921,1),(19.093,-1)):
        for j,y in enumerate((30.254,35.618,40.472)):
            inst('rc_sofa2' if j!=1 else 'rc_sofa',x,y,F[1],-R*s,detail=1)
            inst('rc_plant',x,y+1.435,F[1],detail=1)
    for x in (7.61,13.614):
        inst('rc_plant',x,28.611,F[1],detail=1)


if __name__=='__main__':
    build()
    report()

