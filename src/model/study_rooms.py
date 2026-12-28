"""Houde open reading room and two additional computer classrooms.

Fengli furniture tender pp. 88–91, items 63–66, and the seven-school
computer classroom tender pp. 32, 36, 41. See research/plan/gaps.md.
The 2025 photo shows one room. The two extra rooms repeat that layout
in the bays above/below it. Floor assignments, reading-room arrangement
and the two teaching exercises are interpretive. No extra bookmarks.

Run after resource, computer and furnishings. The enclosing walls, doors,
glazing and slabs are all owned by resource.py.
"""
from geom import *
import computer as pc
import furnishings as fn

R=pi/2
LOUNGE='厚德楼 · 一层开放阅览室'
ROOMS=(('资源中心 · 一层计算机教室',.18,True),
       ('资源中心 · 三层计算机教室',8.58,False))


def spines(index):
    # Bottom-centred 335 mm set. The shallow shelf has two 135 mm runs.
    rng=random.Random(50400+index)
    palette=('fnSea','fnBlue','rcPale','rcCherry','rcSpruce','fnPaper',
             'fnDenim','fnStraw','fnCream','rcWater','fnInk')
    x=-.167
    while x<.14:
        dx=min(.167-x,rng.uniform(.021,.047))
        h=rng.uniform(.168,.260)
        depth=rng.uniform(.114,.137)
        u=x+dx*.5
        m=rng.choice(palette)
        box(m,u,0,h*.5,dx-.0016,depth,h,detail=2)
        if rng.random()<.85:
            box('fnPaper',u,-depth*.5-.0008,.032,dx*.85,.0018,.018,detail=3)
        if rng.random()<.53:
            box('fnCream' if m!='fnCream' else 'fnBlue',u,-depth*.5-.0008,h*.714,
                min(.008,dx*.48),.0017,h*.29,detail=3)
        x+=dx


def stacks(tall,variant):
    # Abutting cabinets. Alternate 2/3 cubbies as in the schedule illustration.
    h,n=(2.10,5) if tall else (.90,2)
    box('collision',0,0,h*.5,1.20,.32,h,solid=True)
    box('fnBack',0,.151 if tall else 0,h*.5,1.148,.017,h-.05,detail=1)
    box('fnEdge',0,0,.03,1.165,.273,.06,detail=1)
    for s in (-1,1):
        box('fnAsh',.587*s,0,h*.5,.026,.32,h,detail=1)
    gap=(h-.084)/n
    for j in range(n+1):
        z=.058+j*gap
        box('fnAsh',0,0,z+.013,1.148,.318,.026,detail=1)
        if j==n:break
        cuts=2+j%2
        inner=(1.148+.025)/cuts
        for k in range(1,cuts):
            box('fnAsh',(k-cuts*.5)*inner,0,z+.013+gap*.5,.025,.313,gap-.026,detail=1)
        for f in range(1 if tall else 2):
            with at(0,0,z+.026,pi*f):
                for k in range(cuts):
                    a=(17*variant+7*j+5*k+11*f+(2 if tall else 0))
                    if a%9==6:continue
                    u=(k+.5-cuts*.5)*inner
                    x=u+(.072*cos(a*2.59) if cuts==2 else 0)
                    if a%8==3:
                        # Face-out book on a lightly inclined display stand.
                        with at(x,-.074,0):
                            box('fnEdge',0,.031,.050,.114,.020,.100,rx=-.18,detail=2)
                            box('fnPaper',0,0,.114,.161,.028,.229,rx=-.145,detail=2)
                            box('fnSea' if a%3 else 'rcCherry',0,-.016,.117,.164,.005,.231,rx=-.145,detail=2)
                            box('fnCream',0,-.013,.176,.108,.004,.016,rx=-.145,detail=3)
                            box('fnStraw',0,-.024,.094,.066,.005,.066,rx=-.145,detail=3)
                    else:
                        inst('sr_spines'+str(a%6),x,-.079 if not tall else -.048,0,detail=2)
    if tall:
        box('fnBlue',0,-.163,1.609,.238,.008,.060,detail=2)
        text3d(('文学','自然科学','历史')[variant],0,-.169,1.609,.155,.032,
               'fnPaper',font='bold',depth=.001,detail=2)


def lamp():
    # Shared, slim reading light. The support leaves two clear writing areas.
    box('fnAluminium',0,0,.008,.181,.112,.016,bevel=.005,detail=2)
    box('fnAluminium',0,0,.211,.028,.028,.396,detail=2)
    box('fnCream',0,0,.429,.985,.062,.046,bevel=.007,detail=2)
    for s in (-1,1):
        box('light',s*.252,0,.403,.451,.049,.006,detail=2)
    box('fnInk',0,-.016,.055,.015,.003,.022,detail=3)


def reading():
    fn.ensure_assets()
    for i in range(6):
        with proto('sr_spines'+str(i)):spines(i)
    for i in range(3):
        with proto('sr_high'+str(i)):stacks(True,i)
        with proto('sr_low'+str(i)):stacks(False,i)
    with proto('sr_lamp'):lamp()
    with proto('sr_movable'):
        # Dynamic chairs use the seat as the rigid-body origin.
        inst('fn_reader0',0,0,-.463)
    part(LOUNGE)
    z=.18
    # Back walls only. The west end leaves the wide opening to the lobby.
    for x,y0,n,yaw in ((42.02,25.68,3,R),(64.116,21.82,5,-R)):
        for j in range(n):
            inst('sr_high'+str((j+int(x))%3),x,y0+j*1.201,z,yaw,detail=1)
    for x in (45.42,60.11):
        for j in range(3):
            inst('sr_low'+str((j+int(x))%3),x,23.57+j*1.201,z,R,detail=1)
    # The central aisle stays aligned with the existing paired doors at x=52.89.
    # Eight tables. One of the sixteen white chairs can be picked up.
    for row,y in enumerate((23.07,26.91)):
        for col,x in enumerate((48.90,50.94,54.84,56.88)):
            inst('fn_long',x,y,z,detail=1)
            inst('sr_lamp',x,y,z+.7601,detail=2)
            for side in (-1,1):
                for dx in (-.454,.454):
                    u=x+dx
                    v=y+side*.635
                    yaw=pi if side>0 else 0
                    color=(row+col+int(dx>0)+int(side<0))%2
                    if row==0 and col==1 and side<0 and dx<0:
                        interact('chair',u,v,z+.463,proto='sr_movable')
                    else:
                        fn.chair_at(u,v,z,yaw,color)
            if (row,col)==(0,1):
                interact('book',x+.565,y+.126,z+.7761,rz=pi+.179,proto='te-handbook')
            elif (row+col)%3!=0:
                side=1 if col%2 else -1
                inst('rc_book',x+side*.496,y+side*.149,z+.7602,
                     (pi if side>0 else 0)+.157*cos(col*7+row),scale=.864,detail=2)
    inst('rc_plant',42.403,20.970,z,scale=1.11,detail=1)
    inst('rc_plant',63.659,28.900,z,scale=.939,detail=1)


def orbit(phase):
    # Thin planar orbit arc, drawn as one strip rather than many rods.
    verts=[]
    for a in lin(0,2*pi,41):
        for r in (.219,.230):
            verts.append((r*cos(a),0,r*sin(a)))
    mesh('pcMint',verts,[(j,j+1,j+3,j+2) for j in range(0,80,2)],detail=2)
    cyl('pcDisplay',0,-.0006,0,.131,.001,24,rx=R,detail=2)
    cyl('pcMint',-.024,-.0014,.032,.065,.0008,15,rx=R,detail=2)
    cyl('pcMint',.045,-.0014,-.063,.043,.0008,15,rx=R,detail=2)
    with at(.225*cos(phase),-.0014,.225*sin(phase),0):
        box('fnPaper',0,0,0,.043,.001,.045,detail=2)
        for s in (-1,1):
            box('fnStraw',s*.061,0,0,.063,.001,.029,detail=2)


def bars(style):
    # Each pair is n+1. The alternate monitor view fills in the reversed row.
    for i in range(7):
        x=(i-3)*.061
        h=.048*(i+1)
        box('pcMint',x,0,-.195+h/2,.051,.001,h,detail=2)
        if style:
            box('fnStraw',x,0,h*.5-.006,.051,.001,.378-h,detail=2)
    box('pcPage',0,0,-.208,.468,.001,.007,detail=2)


def card(space):
    w,h=1.706,.962
    box('pcInkboard',0,0,0,w,.006,h,detail=1)
    box('pcMint',-.693,-.004,.282,.116,.001,.013,detail=2)
    text3d('上机练习',-.438,-.005,.282,.258,.054,'pcMint',font='bold',depth=.001,detail=2)
    text3d('近地卫星的圆轨道' if space else '等差数列求和',-.285,-.005,.059,
           .904 if space else .819,.104,'fnCream',font='bold',depth=.001,detail=1)
    text3d('改变轨道高度，比较周期' if space else '把首项与末项配成一组',
           -.329,-.005,-.142,.740,.052,'pcPage',depth=.001,detail=2)
    with at(.491,-.005,.022):
        if space:orbit(.972)
        else:bars(True)
    # course.js assigns the level-three bay to the arithmetic-series lesson.
    interact('screen',0,-.011,0,w=w+.003,h=h+.003,slide='stars' if space else 'lesson')


def terminal(space,variant):
    # Keep the monitor bezel and number sticker of the photographed room.
    box('pcInkboard',0,-.0145,.311,.496,.0007,.269,detail=2)
    box('pcEdge',0,-.0151,.432,.494,.0004,.024,detail=2)
    box('pcCyan',-.139,-.0156,.432,.188,.0004,.009,detail=2)
    for i in range(6):
        box('pcPage' if i==variant+2 else 'pcDisplay',-.163,-.0151,.390-.031*i,
            (.083,.068,.088,.056,.084,.054)[i],.0004,.008,detail=3)
    inst(('sr_space' if space else 'sr_sum')+str(variant),.059,-.0154,.304,scale=.389,detail=2)


def computers():
    for name,z,space in ROOMS:
        prefix='sr_space' if space else 'sr_sum'
        for variant in (0,1):
            with proto(prefix+str(variant)):
                if space:orbit(.861+variant*2.424)
                else:bars(variant)
            with proto(prefix+'_pc'+str(variant)):terminal(space,variant)
        part(name)
        with at(19.80,138.84,z,-R):
            pc.floor()
            pc.hall_wall()
            pc.window_side()
            pc.ceiling()
            pc.front_wall()
            pc.board(lambda:card(space))
            pc.tools_by_entry()
            pc.teacher_desk()
            pc.desks(prefix+'_pc')


def build():
    reading()
    computers()
