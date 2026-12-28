"""Student canteen reconstructed from the two-storey glazed hall photograph and
the People's Daily Henan photograph of the numbered food counters."""
from geom import *
from math import *
R=random.Random(6313)
G=.45
H=5.43
A=5.88
T=11.31
def colors():
    for k,c,r,m,t,s in [
        ('dinerAlu','9B9C98',.39,.54,'metal',.82),
        ('dinerMesh','85858A',.53,.43,'metal',.63333),
        ('dinerMeshEdge','8E8F8C',.49,.32,'steel',1.5),
        ('dinerFascia','E3E2DC',.42,.24,'panel',1.28),
        ('dinerQuartz','EFEDE5',.28,.12,'stone',1.03),
        ('dinerBenchy','F6BC2D',.36,.05,'plain',1),
        ('dinerBencho','E0782F',.36,.04,'plain',1),
        ('dinerBenchg','67A479',.39,.03,'plain',1),
        ('dinerBlue','275fa3',.39,.07,'plain',.6),
        ('dinerBase','61686B',.36,.44,'steel',.7),
        ('dinerFloor','D6CCB9',.317,.04,'tile',2.72),
        ('dinerGrout','A99B84',.67,.01,'plain',1.),
        ('dinerTile','E3E3DE',.21,.06,'tile',1.39),
        ('dinerWood','CE9D66',.45,0,'wood',1.88),
        ('dinerWoodDark','80624A',.49,0,'wood',1.48)
    ]:mat(k,c,r,m,kind=t,scale=s)
    mat('dinerMilk','FFFAEE',.28,.07,emit=.52)
    mat('dinerTint','9BBDC4',.09,.136,kind='glass',alpha=.25)
    mat('dinerTea','D0C09B',.11,.23,kind='glass',alpha=.19)
    mat('dinerGlass','A4B9CA',.16,.20,kind='glass',alpha=.33)
    mat('dinerBaseLED','7E2419',.32,.09,emit=.64)
    mat('dinerLetters','FFAA67',.38,.06,emit=.97)
    mat('dinerOver','332821',.52,.07)
    mat('dinerSteel','CDD0D1',.24,.88,kind='steel',scale=.39)
def meal():
    """Pressed steel tray, rice, vegetables, a small tomato dish, soup and chopsticks.
    Ingredients and food are illustrative details, not the actual school meal plan.
    """
    box('dinerSteel',0,0,.01,.388,.28,.019,bevel=.008,detail=2)
    for d in (-1,1):
        box('dinerSteel',d*.187,0,.026,.01,.269,.027,bevel=.004,detail=2)
        box('dinerSteel',0,d*.135,.026,.371,.01,.027,bevel=.004,detail=2)
        rod('steel',(d*.189,-.133,.039),(d*.189,.133,.039),.0031,6,detail=2)
        rod('steel',(-.188,d*.136,.039),(.188,d*.136,.039),.0031,6,detail=2)
    box('dinerSteel',.019,0,.026,.012,.263,.019,bevel=.004,detail=2)
    box('dinerSteel',-.085,-.032,.026,.202,.012,.019,bevel=.004,detail=2)
    # The large food shapes are smoothly triangulated mounds. Finer ingredients
    # share meshes by material instead of creating a draw call per rice grain.
    rnd=random.Random(1718)
    def mound(col,x,y,a,b,base,rise,rough):
        ring=17;vs=[(x,y,base+rise)]
        fs=[]
        for i in range(1,6):
            d=i/5
            for j in range(ring):
                t=j*tau/ring
                rad=d*(1+rnd.uniform(-.053,.053))
                z=base+rise*(1.-d*d)**.63+rnd.uniform(-rough,rough)*d
                vs.append((x+a*rad*cos(t),y+b*rad*sin(t),z))
                k=len(vs)-1;l=k+1 if j<ring-1 else k-ring+1
                if i==1:fs.append((0,k,l))
                else:fs.append((k-ring,k,l,l-ring))
        mesh(col,vs,fs,smooth=True,detail=2)
    chips={}
    def flake(c,x,y,z,a,b,h,r,level=2):
        vs,fs=chips.setdefault((c,level),([],[]))
        i=len(vs)
        for j in range(6):
            t=tau*j/6
            u,v=a*cos(t),b*sin(t)
            vs.append((x+u*cos(r)-v*sin(r),y+u*sin(r)+v*cos(r),z-h*.51))
            fs.append((i+j,i+(j+1)%6,i+6))
        vs.append((x,y,z+h*.52))
    mound('#efe7d4',-.081,.047,.088,.064,.0208,.042,.002)
    mound('#93412a',-.082,-.084,.089,.036,.021,.013,.001)
    mound('#42632a',.102,.003,.073,.118,.021,.014,.001)
    for i in range(107):
        r=sqrt(rnd.random())*.99;t=rnd.uniform(0,tau)
        x=-.081+.087*r*cos(t);y=.047+.064*r*sin(t)
        z=.021+.042*(1-r*r)**.63
        flake(rnd.choice(['#fcf9ef','#e3d7be','#F9F4E6']),x,y,z,.005,.0025,.0047,rnd.uniform(0,pi),3)
    for i in range(18):
        t=R.uniform(0,tau);r=sqrt(R.uniform(.027,.94))
        x=-.082+.076*r*cos(t);y=-.084+.024*r*sin(t)
        c=('#b94c25','#efb638','#b84129','#e28e36')[i%4]
        flake(c,x,y,.032+(1-r)*.009,.017,.011,rnd.uniform(.012,.026),2*t)
        flake('#55812e',x+.009,y+.001,.039+(1-r)*.009,.006,.0036,.005,1.3*t,3)
    for i in range(33):
        r=sqrt(rnd.random());t=rnd.uniform(0,tau)
        x=.100+.053*r*cos(t);y=.003+.091*r*sin(t)
        z=.029+.019*(1-r*r)
        c=('#93A63B','#44712B','#629029','#2B5323','#8C9C2E')[i%5]
        flake(c,x,y,z,.023,.011,.016,t+.405)
        flake('#9fc364',x,y,z+.005,.011,.0028,.004,t+.405,3)
        if i%4==2:flake('#DC6A22',x-.004,y+.005,z+.006,.015,.005,.010,t+1.366)
    for x in (.158,.171):
        # Set both ends on the raised lip.
        rod('dinerWood',(x,-.143,.046),(x+.006,.146,.045),.0038,n=8,r2=.00245,detail=2)
        for v in (-.113,-.106):
            rod('dinerWoodDark',(x+.0005,v,.046),(x+.00061,v+.002,.046),.00396,n=8,detail=3)
    # The liquid remains below the rolled steel rim.
    cyl('dinerSteel',-.272,0,.055,.045,.107,28,r2=.076,detail=2)
    cyl('steel',-.272,0,.111,.078,.007,28,r2=.080,detail=2)
    cyl('#bb864d',-.272,0,.115,.074,.003,32,detail=2)
    path('dinerSteel',[(-.272+.077*cos(t),.077*sin(t),.117) for t in lin(0,tau,27)],.0037,6,detail=2)
    for i in range(26):
        r=sqrt(rnd.random())*.062;t=rnd.uniform(0,tau)
        flake(('#bfd06d','#ddd098','#598a42','#f6dba6')[i%4],-.272+r*cos(t),r*sin(t),.117,
              .006,.0035,.0032,3*t,2 if i<12 else 3)
    for (col,level),(verts,faces) in chips.items():mesh(col,verts,faces,smooth=True,detail=level)

def furniture():
    for clr in 'yog':
        with proto('diner4'+clr):
            box('dinerQuartz',0,0,.737,1.452,.761,.041,solid=True,bevel=.013)
            box('dinerSteel',0,0,.704,1.411,.728,.042,bevel=.006,detail=1)
            for sg in [-1,1]:
                x=sg*.536
                box('dinerBase',x,0,.079,.073,1.555,.056,bevel=.009,detail=1)
                box('dinerBase',x,0,.393,.098,.129,.595,detail=1)
                box('dinerSteel',x,0,.658,.141,.653,.064,detail=1)
                for q in [-1,1]:
                    box('dinerBase',x,.61*q,.235,.075,.081,.337,bevel=.007,detail=1)
                    box('dinerSteel',x,.61*q,.388,.084,.204,.044,detail=1)
                    box('rubber',x,.728*q,.032,.112,.13,.063,bevel=.012,detail=2)
                    for h in (.103,.344):
                        cyl('steel',x+sg*.041,.61*q,h,.012,.016,8,ry=pi/2,detail=3)
                box('dinerBench'+clr,0,sg*.61,.444,1.451,.296,.063,bevel=.018)
                box('dinerSteel',0,sg*.61,.401,1.37,.21,.041,bevel=.009,detail=1)
            box('collision',0,0,.355,1.431,1.46,.704,solid=True)
    with proto('dinerMeal'):meal()
    with proto('dinerBottle'):
        cyl('#478160',0,0,.108,.042,.21,14,detail=2)
        cyl('ivory',0,0,.123,.0428,.08,16,detail=2)
        cyl('green',0,0,.226,.044,.029,16,r2=.022,detail=2)
        for z in (.057,.071,.173,.188):
            cyl('#55876b',0,0,z,.0426,.004,16,detail=3)
        for z in (.086,.159):
            cyl('#bc8b36',0,0,z,.0431,.005,16,detail=2)
        cyl('ivory',0,0,.238,.024,.005,16,detail=2)
        cyl('white',0,0,.249,.023,.022,16,detail=2)
    with proto('dinerBag'):
        box('#313740',0,0,.128,.25,.285,.195,bevel=.064,detail=2)
        box('#4B5B6A',0,.15,.139,.21,.047,.128,bevel=.023,detail=2)
        for x in (-.071,.071):
            path('black',[(x,.03,.2),(x,-.07,.245),(x,-.224,.108),(x,-.14,.06)],.014,detail=2)
def dish_picture(kind):
    """Small original overhead illustrations on the menu boards.
    A dark table, a porcelain rim and individually arranged ingredients.
    """
    rnd=random.Random(3801+kind)
    box('dinerWoodDark',0,.009,0,.963,.026,.965,detail=1)
    def ellipse(m,x,z,w,h,d,angle=0,n=12,detail=1):
        c=cos(angle);s=sin(angle)
        v=[(x+w*cos(t)*c-h*sin(t)*s,-d,z+w*cos(t)*s+h*sin(t)*c) for t in [2*pi*i/n for i in range(n)]]
        mesh(m,v,[(0,j,j+1) for j in range(1,n-1)],detail=detail)
    ellipse('#332117',.014,-.020,.452,.433,.011,n=28)
    ellipse('dinerMilk',0,0,.431,.430,.013,n=32)
    ellipse('#b79c7f',0,0,.396,.395,.015,n=28)
    ellipse('#f7f2da',0,0,.387,.386,.017,n=28)
    base,palette=[
        ('#ba6222',['#e18428','#eeaf53','#9c4b1a','#ab3018','#66953b']),
        ('#9ca233',['#56792a','#8eab38','#70a840','#c1cc68','#b42813']),
        ('#eab94d',['#bd2b0d','#ec511e','#fecb59','#ffdd6d','#fa9a14']),
        ('#b0732b',['#8c3e1d','#a5502c','#c36a25','#52792b','#d49739']),
        ('#efd8a8',['#fbf5d5','#fff0cd','#e6c777','#d2bb72','#c76132']),
        ('#c38d49',['#e0b054','#f7cf85','#a33d12','#51892a','#ee8c32'])][kind]
    ellipse(base,0,.003,.337,.333,.018,n=25)
    if kind==5:
        for j in range(12):
            w=.016+rnd.random()*.006
            rr=.07+.014*j
            vs=[]
            for u in lin(0,pi*1.583,16):
                t=u+j*1.347
                for d in (-w,w):
                    r=rr+d+.041*sin(2.8*t+j)
                    vs.append((r*cos(t),-.019-j*.0005,r*sin(t)))
            mesh('#efd999',vs,[(i,i+1,i+3,i+2) for i in range(0,len(vs)-2,2)],detail=2)
    else:
        for i in range(28):
            a=i*2.399;r=.272*sqrt(i/28)
            x=r*cos(a);z=r*sin(a)
            w=rnd.uniform(.050,.107);h=rnd.uniform(.043,.093)
            if kind==1:w*=1.42;h*=.664
            ellipse(rnd.choice(palette),x,z,w,h,.019+i*.00033,rnd.uniform(-1.6,1.6),7,detail=2)
    if kind in (0,5):
        ellipse('#fff0cd',-.146,-.016,.145,.121,.030,-.18,n=12)
        ellipse('#eb8d24',-.139,-.026,.079,.077,.031,n=10)
        ellipse('#ffca5a',-.119,.007,.033,.021,.032,n=8,detail=2)
    elif kind==4:
        for i in range(6):
            t=i*2.399;r=.158*sqrt(i/6)
            ellipse('#fff1d0',r*cos(t),r*sin(t),.124,.099,.030+i*.0003,t,13,detail=2)
    for i in range(16):
        x=rnd.uniform(-.212,.219);z=rnd.uniform(-.211,.219)
        ellipse(rnd.choice(('#54893c','#6b9e25','#29591b','#d94516','#ecba2e')),
                x,z,.040,.019,.034+i*.00021,rnd.uniform(-pi,pi),6,detail=2)

def canteen_fittings():
    mat('dinerColumn','dfebf0',.31,.13)
    mat('dinerMenuInk','1d4881',.61,emit=.124)
    mat('dinerDisplay','17262c',.41,.09)
    mat('dinerMint','64e0b7',.48,emit=1.15)
    mat('dinerChili','f94428',.48,emit=.89)
    mat('dinerSoup','f6a547',.39,emit=.17)
    mat('dinerClear','77d8c6',.22,.037,kind='glass',alpha=.47)
    for j in range(6):
        with proto('dinerDish'+str(j)):dish_picture(j)
    with proto('dinerWallLED'):
        box('dinerBase',0,.027,.00,1.724,.117,.814,bevel=.023,detail=1)
        box('dinerDisplay',0,-.041,0,1.673,.022,.774,detail=1)
        text3d('光 盘 行 动',0,-.059,.145,1.088,.194,'dinerMint',font='bold',detail=1)
        text3d('珍惜粮食    按需取餐',0,-.059,-.144,1.441,.153,'dinerChili',font='bold',detail=1)
        for s in (-1,1):
            rod('frame',(s*.491,.04,.394),(s*.491,.04,1.403),.021,6,detail=1)
            box('dinerAlu',s*.491,.039,1.394,.173,.129,.034,detail=2)
        path('dinerBase',[(.504,.07,.287),(.601,.143,.553),(.517,.074,.93),(.521,.072,1.390)],.009,5,detail=2)
    with proto('dinerStock'):
        cyl('dinerSteel',0,0,.183,.203,.359,18,r2=.212,detail=1)
        cyl('steel',0,0,.363,.223,.033,18,r2=.197,detail=1)
        cyl('dinerAlu',0,0,.395,.067,.039,12,r2=.041,detail=2)
        for s in (-1,1):
            path('dinerBase',[(.193*s,-.069,.301),(.262*s,-.069,.301),(.262*s,.069,.301),(.193*s,.069,.301)],.014,5,detail=2)
    with proto('dinerBowls'):
        for i in range(6):
            cyl('dinerQuartz' if i%2==0 else 'white',0,0,.051+.023*i,.045,.086,16,r2=.081,detail=2)
            cyl('dinerAlu',0,0,.094+.023*i,.080,.005,16,detail=2)
        cyl('white',0,0,.214,.081,.012,16,detail=1)
    with proto('dinerCondiment'):
        box('dinerWood',0,0,.016,.228,.138,.032,bevel=.007,detail=2)
        for i,c in enumerate(('#ad4336','#956237','#ba7e36')):
            x=(i-1)*.071
            cyl(c,x,0,.084,.029,.112,10,detail=2)
            cyl('white',x,0,.149,.029,.021,10,r2=.014,detail=2)
            cyl('ivory',x,0,.167,.011,.025,8,r2=.005,detail=2)
            cyl('cream',x,0,.080,.030,.044,10,detail=2)
    with proto('dinerFlask'):
        cyl('dinerClear',0,0,.100,.038,.188,16,detail=1)
        cyl('dinerClear',0,0,.206,.038,.025,14,r2=.025,detail=2)
        cyl('#218776',0,0,.058,.035,.093,14,detail=2)
        cyl('#20968b',0,0,.227,.029,.031,14,detail=1)
        cyl('white',0,0,.212,.029,.006,14,detail=2)
        for i in range(4):
            cyl('#66b8a4',0,0,.073+.011*i,.039,.003,14,detail=2)

# Serving and collection equipment. The Luoyang seven-school schedule,
# https://oss.ly.gov.cn/ueditor/upload/file/20230414/1681442655669041854.pdf
# pp. 41–43, gives nominal sizes. Counts and placement are estimates.
def steel_lip(x,y,h,r,t=.014,depth=.009,n=32,material='dinerSteel'):
    loops=[(r+t,h-depth),(r+t,h),(r+t*.82,h+.003),
           (r+.003,h+.003),(r,h),(r,h-depth)]
    v=[(x+d*cos(i*tau/n),y+d*sin(i*tau/n),z) for d,z in loops for i in range(n)]
    mesh(material,v,[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i)
                     for j in range(len(loops)-1) for i in range(n)],
         detail=2,smooth=True)


def stainless_feet(w,d,h,tube=.019,casters=False):
    for i in (-1,1):
        for j in (-1,1):
            x=(w/2-.062)*i;y=(d/2-.062)*j
            if casters:
                # Four inch swivel wheel, swivel pin, fork and axle cap.
                cyl('rubber',x,y,.051,.0508,.032,20,ry=pi/2,detail=2)
                cyl('dinerAlu',x,y,.051,.031,.035,16,ry=pi/2,detail=2)
                cyl('dinerSteel',x,y,.051,.008,.057,10,ry=pi/2,detail=3)
                for s in (-1,1):
                    box('dinerAlu',x+.022*s,y+.006,.081,.005,.033,.069,rx=-.17,detail=3)
                cyl('dinerSteel',x,y,.118,.035,.017,12,detail=2)
            else:
                cyl('rubber',x,y,.011,tube*1.35,.021,12,detail=2)
                cyl('dinerBase',x,y,.036,tube*.68,.043,12,detail=3)
                cyl('dinerSteel',x,y,.5*(h+.052),tube,h-.052,14,detail=2)


def pan_stack(n=7):
    for i in range(n):
        top=.009+.018*i
        m='dinerSteel' if i%3 else 'dinerAlu'
        box(m,0,0,top,.389,.282,.017,bevel=.006,detail=2)
        box('dinerSteel',0,0,top+.007,.393,.284,.005,bevel=.002,detail=3)
    for x,y,w,d in ((.100,0,.146,.243),(-.081,-.081,.181,.077),(-.081,.054,.181,.132)):
        box('dinerBase',x,y,top+.009,w,d,.004,bevel=.002,detail=2)
        box('dinerAlu',x,y,top+.011,w-.009,d-.010,.004,bevel=.002,detail=2)


def drain_panel(x):
    """One 750 mm half of a double station. The chute is open to its bin."""
    y=-.051;r=.172
    n=10
    corners=[(.375,.350),(-.375,.350),(-.375,-.350),(.375,-.350)]
    outer=[]
    for p,q in zip(corners,corners[1:]+corners[:1]):
        for i in range(n):
            u,v=lerp(p,q,i/n)
            outer.append((x+u,v))
    n=len(outer)
    arcs=[(x+r*cos(atan2(v-y,u-x)),y+r*sin(atan2(v-y,u-x))) for u,v in outer]
    vs=[(u,v,z) for pts,z in [(outer,.762),(outer,.800),(arcs,.800),(arcs,.685),(arcs,.659)]
        for u,v in pts]
    fs=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(4) for i in range(n)]
    mesh('dinerSteel',vs,fs,detail=1)
    steel_lip(x,y,.800,r-.0005,.015)
    # Inside the return box a smaller dark base and a deeper wall provide
    # real parallax through the rim. The bucket stops below the chute.
    cyl('dinerInside',x,y,.178,.184,.012,32,detail=2)
    v=[(x+d*cos(i*tau/28),y+d*sin(i*tau/28),z)
       for d,z in [(.182,.164),(.229,.627),(.215,.627),(.177,.183)] for i in range(28)]
    mesh('dinerBin',v,[(j*28+i,j*28+(i+1)%28,(j+1)*28+(i+1)%28,(j+1)*28+i)
        for j in range(3) for i in range(28)],detail=2,smooth=True)
    steel_lip(x,y,.626,.214,.019,.032,n=28,material='dinerBin')
    for s in (-1,1):
        path('dinerBin',[(x+s*.205,y-.048,.558),(x+s*.258,y-.036,.558),
             (x+s*.258,y+.036,.558),(x+s*.205,y+.048,.558)],.013,6,detail=2)


def return_station():
    # Same boundary as the previous unit. Dirty trays collect on the
    # adjacent rack. Serving trolleys stay over by the clean service line.
    box('collision',0,0,.411,2.51,.767,.822,solid=True)
    box('collision',-.472,.176,1.257,1.500,.347,.038,solid=True)
    box('collision',.762,0,1.218,.884,.657,.035,solid=True)
    with at(-.472,0,0):
        for i in (-1,1):drain_panel(i*.375)
        stainless_feet(1.50,.70,.765)
        box('dinerSteel',0,0,.144,1.427,.632,.034,bevel=.005,detail=2)
        for side in (-1,1):
            box('dinerAlu',side*.737,0,.455,.019,.662,.612,detail=1)
        box('dinerAlu',0,.333,.453,1.474,.016,.615,detail=1)
        box('dinerAlu',0,-.342,.620,1.489,.016,.266,detail=1)
        for s,title in [(-1,'厨余'),(1,'汤汁')]:
            box('green' if s<0 else 'dinerBlue',s*.375,-.353,.625,.358,.010,.175,detail=2)
            text3d(title,s*.375,-.360,.623,.223,.094,'white',font='bold',depth=.002,detail=2)
        for i in (-1,1):
            for j in (-1,1):
                cyl('dinerSteel',i*.719,.178+j*.139,1.021,.017,.445,12,detail=2)
        box('dinerSteel',0,.176,1.257,1.50,.347,.037,bevel=.004,detail=1)
        box('dinerAlu',0,.336,1.306,1.47,.017,.065,detail=2)
        for i in (-1,1):
            inst('dinerPans',i*.463,.174,1.276,detail=2)
        inst('dinerBowls',0,.181,1.276,detail=2)
    with at(.762,0,0):
        for h in (.162,.690,1.218):
            box('dinerSteel',0,0,h,.884,.657,.034,bevel=.005,detail=1)
            for s in (-1,1):
                box('dinerAlu',.428*s,0,h+.046,.013,.637,.062,detail=2)
        stainless_feet(.884,.657,1.219,.021)
        for x in (-.210,.210):
            for h in (.179,.707):inst('dinerPans',x,.04,h,detail=2)
        for y in (-.16,.16):
            inst('dinerBowls',-.205,y,1.235,detail=2)
            inst('dinerPans',.149,y,1.235,detail=2)
        box('dinerBlue',0,-.327,.999,.709,.016,.171,detail=1)
        text3d('餐盘回收',0,-.339,1.001,.497,.096,'white',font='bold',depth=.002,detail=1)


def trolley(soup):
    w=.700 if soup else .500
    stainless_feet(w,w,.125,casters=True)
    box('collision',0,0,.398,w,w,.796,solid=True)
    box('dinerSteel',0,0,.442,w-.030,w-.030,.631,bevel=.012,detail=1)
    box('dinerSteel',0,0,.778,w,w,.044,bevel=.008,detail=1)
    box('dinerAlu',0,0,.150,w-.017,w-.017,.045,bevel=.004,detail=2)
    front=-w*.5
    if soup:
        # Lidded stainless 500 mm inset pot with a rolled rim and a U-pull.
        steel_lip(0,0,.802,.246,.023)
        cyl('steel',0,0,.815,.249,.025,36,r2=.199,detail=1)
        cyl('dinerSteel',0,0,.833,.198,.012,32,r2=.171,detail=2)
        path('dinerBase',[(-.065,0,.835),(-.065,0,.876),(-.057,0,.885),
             (.057,0,.885),(.065,0,.876),(.065,0,.835)],.012,8,detail=2)
        path('steel',[(-.176,.335,.631),(-.176,.395,.631),(-.158,.413,.631),
             (.158,.413,.631),(.176,.395,.631),(.176,.335,.631)],.016,10,detail=2)
        box('dinerBase',0,front+.006,.627,.382,.019,.131,bevel=.004,detail=2)
        cyl('dinerAlu',-.108,front-.015,.629,.041,.037,16,rx=pi*.5,detail=2)
        box('dinerBase',-.108,front-.036,.649,.005,.002,.019,detail=3)
        for x,m in [(.056,'dinerMint'),(.121,'dinerChili')]:
            cyl(m,x,front-.009,.625,.012,.014,10,rx=pi*.5,detail=2)
        tap=-.115
        cyl('steel',tap,front-.029,.279,.018,.092,12,rx=pi*.5,detail=2)
        cyl('dinerSteel',tap,front-.078,.256,.016,.066,12,detail=2)
        box('dinerBase',tap,front-.057,.306,.084,.020,.014,detail=2)
    else:
        # Enclosed dispenser, with a clean tray and rack behind the front window.
        box('dinerAlu',0,front+.012,.458,.432,.017,.535,bevel=.006,detail=1)
        box('dinerDisplay',0,front+.001,.477,.359,.014,.332,bevel=.003,detail=2)
        for i in range(5):
            box('frame',0,front-.009,.354+.054*i,.324,.007,.012,detail=2)
        box('dinerTint',0,front-.014,.476,.349,.004,.319,detail=2)
        box('dinerSteel',0,front-.034,.667,.164,.047,.020,bevel=.007,detail=2)
        box('dinerBlue',0,front+.002,.256,.376,.007,.068,detail=2)
        text3d('筷子消毒',0,front-.005,.258,.239,.044,'white',font='bold',depth=.002,detail=2)
        for s in (-1,1):
            for i in range(5):
                box('dinerBase',s*(w/2-.014),.042,.245+.019*i,.004,.243,.008,detail=3)
        box('dinerSteel',0,.061,.812,.381,.208,.023,bevel=.009,detail=2)
        for i in range(3):
            cyl('dinerAlu',(i-1)*.116,.058,.878,.052,.112,18,detail=2)
            for j in range(14):
                q=j*2.399
                x=(i-1)*.116+.033*cos(q);y=.058+.036*sin(q)
                rod('dinerWood',(x,y,.922),(x+.018*cos(q),y+.008*sin(q),1.028+.013*sin(q)),.0041,6,detail=3)


def warm_counter():
    # 1.80 × 0.70 × 0.80 m, with a ventilated lower shelf and thermostat.
    stainless_feet(1.80,.700,.58)
    box('dinerAlu',0,0,.67,1.752,.663,.202,bevel=.007,detail=1)
    box('dinerSteel',0,0,.781,1.800,.700,.038,bevel=.005,detail=1)
    for x in (-.82,.82):box('dinerSteel',x,0,.198,.039,.571,.038,detail=2)
    for j in range(7):box('dinerSteel',0,-.253+j*.084,.215,1.666,.024,.018,detail=2)
    for i in (-1,0,1):
        x=i*.542
        box('steel',x,0,.819,.513,.544,.038,bevel=.009,detail=2)
        box('dinerSteel',x,0,.844,.480,.501,.019,bevel=.007,detail=2)
        path('dinerBase',[(x-.062,0,.851),(x-.062,0,.889),(x+.062,0,.889),
             (x+.062,0,.851)],.009,7,detail=2)
    box('dinerDisplay',.635,-.338,.671,.338,.015,.104,detail=2)
    cyl('steel',.716,-.361,.672,.039,.044,12,rx=pi/2,detail=2)
    for j,m in enumerate(('dinerChili','dinerMint')):
        cyl(m,.527+.064*j,-.353,.671,.015,.018,10,rx=pi/2,detail=2)
    cyl('dinerSteel',-.65,-.244,.505,.023,.154,12,detail=2)
    box('dinerBase',-.65,-.275,.505,.119,.014,.019,detail=2)


def cupboard():
    stainless_feet(1.20,.50,.145,.032)
    box('dinerAlu',0,0,.954,1.20,.473,1.692,bevel=.012,detail=1)
    for j in (-1,1):
        for x in (-.293,.293):
            z=.961+j*.414
            y=-.235 if x<0 else -.245
            box('dinerSteel',x,y,z,.585,.017,.805,bevel=.006,detail=1)
            u=x+copysign(.207,x)
            box('dinerBase',u,y-.010,z,.041,.009,.176,bevel=.004,detail=2)
            box('dinerAlu',u,y-.017,z,.017,.011,.152,detail=2)
    for z in (.126,.957,1.788):box('steel',0,-.24,z,1.2,.022,.019,detail=2)


def rack():
    # Four shelves carrying lidded pots and nested serving bowls.
    for s in (-1,1):
        for t in (-1,1):
            cyl('dinerSteel',s*.561,t*.211,.779,.024,1.538,12,detail=1)
    for i,h in enumerate((.129,.591,1.053,1.515)):
        box('dinerSteel',0,0,h,1.20,.5,.039,bevel=.006,detail=1)
        if i in (0,2):
            inst('dinerStock',-.262,.010,h+.020,scale=.966,detail=2)
            inst('dinerStock',.244,.023,h+.020,scale=.795,detail=2)
        else:
            for j in range(-2,3):inst('dinerBowls',j*.210,-.018,h+.021,detail=2)


def kitchen_fittings():
    mat('dinerBin','426158',.59)
    mat('dinerInside','222821',.81)
    for k,f in [('dinerPans',pan_stack),('dinerReturn',return_station),
                ('dinerWarm',warm_counter),('dinerCabinet',cupboard),('dinerRack',rack)]:
        with proto(k):f()
    with proto('dinerCaddy'):trolley(False)
    with proto('dinerSoupCart'):trolley(True)



def food_long_tables():
    # The school photograph looks down a broad aisle between groups of
    # paired tops. Keep the structural columns clear of both seats and tops.
    rnd=random.Random(1382)
    for j,y in enumerate((315.284,318.963,322.520,326.893)):
        for i,x in enumerate((31.24,33.070,34.824,37.176,39.173,41.084,43.09,
                              45.86,47.687,49.51,51.337,54.08,55.912,57.747,59.574)):
            if j==0 and i in (0,2,5,8,10):continue
            for k in (-1,1):
                v=y+k*.741
                if any(abs(x-u)<1.223 and abs(v-c)<1.225 for u in (36,45,54,63) for c in lin(274.8,334.2,9)):continue
                color='o' if (i//3+j+1)%5==0 else 'y'
                inst('diner4'+color,x,v,0,-pi/2,detail=1)
                if j in (2,3) and i in (2,4,6,10,14) and k==(-1 if j==3 else 1):
                    interact('seat',x-.617,v+.278,1.19,yaw=-pi/2)
                if (i*3+j*5+k)%13==1:
                    inst('dinerMeal',x-.11,v-.216,.760,pi*.5+rnd.uniform(-.09,.09),detail=1)
                    inst('dinerBottle',x+.19,v+.397,.759,detail=1)
                    inst('dinerBag',x+.618,v+.409,.479,-pi/2,detail=1)
                if (i*7+j*2+k)%13==5 or (j==2 and i in (2,4) and k==-1):
                    inst('dinerFlask',x-.107,v-.259,.759,rnd.uniform(-.4,.4),detail=1)
                    inst('dinerCondiment',x+.13,v+.261,.759,-pi/2,detail=2)


def lay(level):
    for j in range(14):
        if level==0 and j>=10:continue
        v=277.43+3.63*j
        if j>6:v+=1.71
        for i,x in enumerate([31.24,33.07,36.51,38.34,42.90,44.73,48.06,49.89,54.14,55.97,59.33,61.16]):
            if i in [1,2,5,6,9,10] and j in [4,10]:continue
            # Leave the table-sized footprint under the return counter free.
            if (i,j)==(9,6):continue
            # free circulation at matching doors
            if (j in [6,7] and i<2) or (i<2 and j in (0,1)):continue
            if any((x-c)**2+(v-b)**2<1.94 for c in [36.,45.,54.,63.] for b in lin(274.8,334.2,9)):continue
            clr='y' if (j+int(i/4)*2)%5!=1 else 'o'
            if level and (j+i)%12==0:clr='g'
            inst('diner4'+clr,x,v,0,detail=1)
            if (i*7+j)%19==8 and level==0:
                inst('dinerMeal',x+.16,v-.164,.758,rz=R.uniform(-.16,.16),detail=2)
                inst('dinerBottle',x+.52,v+.181,.758,detail=2)
                inst('dinerBag',x-.405,v+.624,.478,detail=2)
            if i in [8,4] and j in [3,8,12]:interact('seat',x+.285,v+.589,1.19,yaw=pi)
    if level==0:food_long_tables()
    for x,y in ((31.98,299.13),(31.98,331.22),(56.735,299.13),(57.,331.22)):
        inst('dinerReturn',x,y,0,detail=1)
    # Clean tableware and soup are placed at seams in the service line.
    for y in (284.78,299.57,314.36,329.15):
        inst('dinerCaddy',63.241,y-.402,0,-pi/2,detail=1)
        inst('dinerSoupCart',63.204,y+.389,0,-pi/2,detail=1)


def service():
    part('餐厅 · 蓝色窗口与备餐区')
    # Long menu screens across a side of the dining hall. Menu wording is indicative.
    menu=['清汤牛肉面','汤面小食','时蔬小炒','蒸香米饭','面点杂粮','豆浆 · 粥','家常烩菜','风味盖饭','水果酸奶','面食小吃','特色套餐','手工水饺']
    with at(64.312,304.5,0,-pi/2):
        box('dinerTile',0,2.82,2.478,59.31,.241,4.932,solid=True)
        box('dinerTile',0,.008,.538,59.36,.19,1.076,solid=True)
        box('dinerTile',0,.081,3.831,59.36,.31,2.311,solid=True)
        box('dinerSteel',0,-.242,1.084,59.38,.843,.074,solid=True,bevel=.009)
        box('dinerSteel',0,-.182,2.61,59.38,.546,.094)
        box('dinerBlue',0,-.121,3.373,59.38,.125,1.193)
        for s in [-1,1]:
            box('dinerTile',s*29.5,1.45,2.43,.26,2.753,4.87,solid=True)
        box('dinerMilk',0,-.126,4.023,59.42,.144,.057)
        # White slatted canopy above the serving windows.
        box('dinerFascia',0,-.242,4.159,59.386,.374,.191,detail=1)
        box('dinerMesh',0,-1.239,4.303,59.254,1.625,.043,detail=1)
        for x in lin(-29.498,29.498,263):
            box('white',x,-1.251,4.178,.066,1.662,.164,detail=1)
        box('dinerFascia',0,-2.094,4.182,59.335,.169,.259,detail=1)
        for i in range(12):
            with at((i-5.5)*4.93,0,0):
                for s in (-1,1):
                    box('dinerTile',s*2.37,.0,1.806,.15,.29,1.761,solid=True)
                    box('steel',s*1.85,.029,1.809,.043,.075,1.42)
                box('glass',0,-.293,1.96,4.68,.012,.952)
                # Number, white menu card and two adjacent food photographs are
                # distinct elements in the press photograph. Menu text is inferred.
                cyl('dinerMilk',-1.901,-.201,3.373,.322,.043,32,rx=pi/2)
                text3d(str(i+1),-1.899,-.242,3.37,.179 if i<9 else .329,.287,'dinerMenuInk',font='bold',detail=1)
                box('dinerMilk',-.548,-.207,3.373,1.636,.035,.981,detail=1,bevel=.006)
                box('dinerMenuInk',-.550,-.236,3.476,1.409,.014,.017,detail=2)
                text3d(menu[i],-.548,-.244,3.657,1.166,.197,'dinerMenuInk',font='bold',detail=1)
                opts=(('牛肉面','鸡蛋面'),('鸡汤面','烫面角'),('青菜','豆腐'),('白米饭','杂粮饭'),
                      ('馒头','玉米'),('豆浆','小米粥'),('烩菜','时蔬'),('盖浇饭','炒饭'),
                      ('鲜果','酸奶'),('馄饨','面条'),('荤素搭配','例汤'),('素三鲜','白菜肉'))
                for row,item in enumerate(opts[i]):
                    top=3.314-row*.232
                    box('dinerMint' if row==0 else 'dinerSoup',-1.175,-.242,top,.070,.016,.087,detail=2)
                    text3d(item,-.828,-.246,top,.155*len(item),.117,'dinerBase',detail=2)
                    box('dinerFascia',-.042,-.241,top,.271,.009,.032,detail=2)
                for j in range(2):
                    inst('dinerDish'+str(((5,0,1,4,0,4,3,2,4,5,2,4)[i]+j*3)%6),
                         .836+j*.993,-.219,3.373,detail=1)
                box('dinerAlu',2.417,-.192,3.372,.019,.029,1.118,detail=1)

                box('lamp',0,.031,2.572,4.494,.081,.042)
                for j in range(6):
                    x=j*.646-1.583
                    box('steel',x,.21,1.124,.598,.452,.117,bevel=.032,detail=2)
                    box(R.choice(['#C46227','#76A043','#C18F4D','#DBBB5F']),x,.21,1.187,.553,.423,.021,bevel=.026,detail=2)
                # Behind the glass, each bay has a steel hot well, four-door
                # cupboard and a four-level rack. Alternate the rack and cupboard.
                flip=-1 if i%2 else 1
                inst('dinerWarm',-1.375*flip,2.251,0,detail=1)
                inst('dinerCabinet',(.208 if i%3 else 1.536)*flip,2.369,0,detail=1)
                inst('dinerRack',(1.536 if i%3 else .208)*flip,2.369,0,detail=1)
                box('dark',1.81,-.481,1.229,.247,.141,.21,rx=.25,detail=1)
                box('dinerBaseLED',1.81,-.564,1.242,.229,.019,.164,rx=.25,detail=2)
                # Keep the opening below the glass unobstructed.
                with at(-1.375*flip,2.337,-.349):
                    box('dinerSteel',0,0,1.973,1.828,.530,.107,bevel=.011,detail=1)
                    box('dinerMilk',0,-.176,1.912,1.672,.057,.021,detail=1)
                    for a in (-.777,.777):
                        beam('dinerAlu',(a,.361,2.338),(a,-.184,2.014),.024,.029,detail=2)
                        rod('steel',(a,.361,2.373),(a,.361,1.976),.018,10,detail=2)
                    inst('dinerStock',-.466,.014,2.027,scale=.833,detail=2)
                    for x in (.064,.309,.564):inst('dinerBowls',x,.011,2.027,detail=2)
                for a in (-1.83,1.83):
                    # Square glass clamps and the lower return of the sill.
                    for h in (1.589,2.339):
                        box('dinerSteel',a,-.295,h,.067,.051,.067,bevel=.005,detail=2)
                        cyl('dinerAlu',a,-.327,h,.011,.016,10,rx=pi/2,detail=3)
                    rod('steel',(a,-.261,1.499),(a,-.261,2.602),.013,10,detail=2)
                box('dinerAlu',0,-.297,1.483,4.677,.026,.027,bevel=.005,detail=2)
                box('dinerSteel',0,-.643,1.045,4.69,.035,.039,bevel=.004,detail=2)
                inst('dinerBowls',-2.10,-.231,1.125,detail=1)
                inst('dinerCondiment',1.187,-.351,1.125,detail=1)
                text3d('0.00',1.807,-.59,1.261,.146,.065,'dinerLetters',rx=.25,font='bold',detail=2)
    for yy in (284.934,311.942,328.129):
        inst('dinerWallLED',50.705,yy,3.516,-pi/2,detail=1)
    for xx in (36.013,54.012):
        inst('dinerWallLED',xx,300.83,3.516,0,detail=1)
    for yy in (283.,305.,326.):
        light(61.52,yy,4.44,123,'#FFF1DD',3.,sy=12.,when='always')
def facade(L,segments,doors,upper=False,*,end=0):
    dx=L/segments
    for i in range(segments):
        with at(-L*.5+(i+.5)*dx,0,0):
            box('chalk',0,.018,4.56,dx,.296,.672,solid=True)
            box('chalk',0,.0,3.201,dx,.176,.168)
            if i in doors:
                # Banks of fully glazed double doors with side lights
                box('dinerGlass',0,0,3.762,dx,.023,.917,solid=True)
                for x in lin(-dx*.5,dx*.5,6):box('dinerAlu',x,0,3.759,.079,.106,.978)
                # The round columns at x=45 and 54 cross both end facades.
                # Centre two pairs in the remaining spans on each side.
                if end:
                    size=1.120
                    axis=48.412+end*((i+.5)*dx-L*.5)
                    centres=(43.329,46.670) if axis<48.412 else (49.724,52.354)
                    centres=sorted(end*(c-axis) for c in centres)
                else:
                    size=1.232 if dx>=5.7 else 1.09
                    centres=(-size,size)
                for j,c in enumerate(centres):
                    for s in (-1,1):
                        door(c+s*(size*.5-.038),0,.03,size-.080,3.039,style='glass',
                             swing=-1,hinge='left' if s<0 else 'right',opened=.82 if not j and not upper else 0)
                    box('dinerSteel',c,0,.009,2*size-.096,.154,.018,bevel=.003,detail=1)
                for x in sorted({c+s*size for c in centres for s in (-1,1)}):
                    box('dinerAlu',x,0,1.539,.087,.123,3.078)
                    box('dinerAlu',x,.05075,1.55,.176,.0215,3.036)
                    box('rubber',x,.0355,1.55,.176,.009,3.036,detail=2)
                for x in (-dx*.5,dx*.5):box('dinerAlu',x,0,1.539,.087,.123,3.078)
                for a,b in ((-dx*.5,centres[0]-size),(centres[0]+size,centres[1]-size),
                            (centres[1]+size,dx*.5)):
                    if b-a>.090:box('dinerTint',(a+b)*.5,0,1.542,b-a-.086,.031,3.034,solid=True)
                box('dinerAlu',0,0,3.122,dx,.134,.114)
                box('green',0,.166,3.478,.589,.063,.18,detail=1)
                text3d('出口',0,.206,3.478,.231,.121,'white',pi,detail=2)
            else:
                box('cream',0,.018,.477,dx,.30,.954,solid=True)
                box('granite',0,0,.947,dx,.408,.071)
                box('dinerTint',0,0,2.604,dx,.025,3.219,solid=True)
                for x in lin(-dx*.5,dx*.5,7):
                    box('dinerAlu',x,0,2.593,.076,.121,3.207,bevel=.005)
                for z in [1.003,2.832,3.276,4.206]:
                    box('dinerAlu',0,0,z,dx,.126,.07)
                for k in [0,2,4]:
                    x=-dx*.5+(k+.5)*dx/6
                    for q in [-1,1]:box('frame',x+q*(dx/12-.068),-.062,1.913,.044,.055,1.783,detail=1)
                    box('steel',x,-.078,1.069,dx/6-.111,.052,.045,detail=2)
def ceiling_panel():
    """One thin perforated sheet, folded frame and two upper carrier rails."""
    # The mask already cuts out the openings. A box would put another sheet
    # behind it, hiding the overhead rails as soon as one looks obliquely.
    mesh('dinerMesh',[(-2.268,-3.315,4.371),(-2.268,3.315,4.371),
                       (2.268,3.315,4.371),(2.268,-3.315,4.371)],[(0,1,2,3)],detail=1)
    for u in lin(-2.257,2.257,5):
        edge=abs(u)>2.2
        box('dinerMeshEdge',u,0,4.351,.024 if edge else .018,6.66,.040,detail=1)
    for v in lin(-3.291,3.291,7):
        box('dinerMeshEdge',0,v,4.354,4.55,.020,.034,detail=1)
    for k in (-1,1):
        # Return lip on the edge and a narrow light-catching fold.
        box('dinerBase',k*2.263,0,4.398,.012,6.631,.054,detail=1)
        box('dinerAlu',k*2.263,0,4.332,.022,6.633,.005,detail=2)
        box('dinerBase',0,k*3.312,4.398,4.52,.013,.054,detail=1)
        box('dinerAlu',0,k*3.312,4.333,4.524,.021,.005,detail=2)
        # A dark purlin with three threaded suspension rods up to the slab.
        x=k*1.793
        box('dinerBase',x,0,4.401,.043,6.62,.060,detail=2)
        for v in (-2.838,0,2.838):
            box('dinerSteel',x,v,4.785,.010,.010,.708,detail=2)
            box('dinerAlu',x,v,4.441,.081,.041,.021,detail=2)
            box('dinerBase',x,v,5.131,.113,.083,.014,detail=3)

def dining_joints(z):
    # Same world origin and 3×3 tiling as the renderer. The short bevel in
    # the existing floor map remains visible on either side of each joint.
    width=.005
    pitch=S['mats']['dinerFloor'][4]/3
    x0,x1=48.451-37.717/2,48.451+37.717/2
    y0,y1=304.5-59.08/2,304.5+59.08/2
    def runs(x0,x1,y0,y1,swap):
        verts=[];faces=[]
        h=z+(.00369 if swap else .00356)
        for j in range(ceil(x0/pitch),ceil(x1/pitch)):
            c=j*pitch;u,v=c-.5*width,c+.5*width
            n=len(verts)
            pts=[(u,y0,h),(v,y0,h),(v,y1,h),(u,y1,h)]
            if swap:pts=[(b,a,h) for a,b,h in reversed(pts)]
            verts.extend(pts);faces.append((n,n+1,n+2,n+3))
        mesh('dinerGrout',verts,faces,detail=2)
    runs(x0,x1,y0,y1,False)
    runs(y0,y1,x0,x1,True)

def shell(level):
    part('餐厅 · '+('二层' if level else '首层'))
    for x in [29.4,67.42]:
        with at(x,304.5,0,-pi/2 if x<50 else pi/2):
            facade(59.42,8,[0,3,4,7] if x<50 else [],level)
    for y in (274.8,334.2):
        with at(48.412,y,0,0 if y<300 else pi):
            facade(38.06,6,[2,3],level,end=1 if y<300 else -1)
    for i,x in enumerate([25.41,36.,45.,54.,63.,70.55]):
        for j,y in enumerate(lin(274.80,334.20,9)):
            outside=i in [0,5]
            cyl('concrete' if outside else 'dinerColumn',x,y,2.597,.383 if outside else .421,5.198,32,solid=True)
            cyl('plinth' if outside else 'dinerSteel',x,y,.162,.394 if outside else .431,.324,32)
            for k in (1.25,2.86,4.23):
                cyl('cast' if outside else 'dinerQuartz',x,y,k,.386 if outside else .424,.013,32,detail=2)
            if i<5:
                xe=[36.,45.,54.,63.,70.55][i]
                box('rawbeam' if outside else 'concrete',(x+xe)/2,y,4.923,xe-x,.388,.589)
        box('concrete',x,304.5,4.877,.452,70.30,.64)
    for x in [25.41,36.,45.,54.,63.,70.55]:
        for y in [270.52,338.48]:
            if x in (36.,45.,54.,63.):
                cyl('concrete',x,y,2.589,.396,5.188,32,solid=True)
                box('cast',x,y,4.91,.388,2.29,.631)
    for y in lin(270.18,338.83,11):
        box('concrete',48,y,4.973,47.50,.241,.50)
    for x in lin(28.2,67.8,8):
        box('soffit',x,304.5,4.976,.21,70.38,.45)
    # Floating perforated acoustic ceiling panels, supports and alternating fan bays
    for i in range(7):
        for j in range(8):
            x=31.87+4.909*i;y=278.513+7.425*j
            inst('dinerGrid',x,y,0,detail=1)
            for v in [-1.966,1.966]:
                # In the serving hall photograph the long lights run across
                # the aisle, parallel to the blue menu strip.
                box('white',x,y+v,4.269,.151,2.508,.108)
                box('lamp',x,y+v,4.203,.112,2.476,.032)
                for s in (-1,1):
                    box('dinerAlu',x,y+v+s*1.238,4.246,.157,.033,.127,detail=2)
                    cyl('steel',x,y+v+s*.837,4.344,.012,.063,8,detail=2)
            if (i+2*j)%3==1:
                rod('white',(x,y,5.01),(x,y,3.752),.027,detail=1)
                cyl('ivory',x,y,4.23,.111,.134,16,r2=.165,detail=1)
                interact('fan',x,y,3.761,radius=.77)
    for x in [35,46,57]:
        for y in [281.48,296.15,311.75,326.42]:
            light(x,y,4.12,211,'#fff3dc',9.2,sy=11.32,when='always')
    for x in [28,67]:
        for y in [279,301,329]:light(x,y,4.08,133,'#ffca81',1.384,sy=5.452)
    for yy in [275.54,333.56]:
        box('dark',52.4,yy,3.786,3.36,.184,.608,detail=1)
        text3d('珍 惜 粮 食    按 需 取 餐',52.4,yy+(.10 if yy<300 else -.10),3.79,2.87,.201,'dinerLetters',pi if yy<300 else 0,detail=1)
    interact('switch',29.13,301.37,1.355,radius=41)
def terraces():
    part('餐厅 · 露台与外楼梯')
    box('stair',48,304.5,.077,49.21,72.24,.148,solid=True,bevel=.012)
    box('stair',48,304.5,.221,48.66,71.72,.148,solid=True,bevel=.016)
    box('pave',48,304.5,.373,48.05,71.08,.154,solid=True,bevel=.013)
    for y0 in [268.38,340.62]:
        for i in range(3):
            box('plinth',48,y0+(.272*i if y0<300 else -.272*i),.150*(i+1),48.17,.028,.005)
    for z in [G,A]:
        dining_joints(z)
        box('dinerFloor',48.451,304.5,z-.011,37.717,59.08,.028,solid=True)
    for z in [A,T]:
        box('concrete',48,304.5,z-.148,47.91,70.95,.288,solid=True)
        if z==T:box('roof',48,304.5,z+.041,47.76,70.84,.09)
        else:box('stair',48,304.5,z-.022,47.86,70.92,.046,solid=True)
        for x in (24.10,71.90):
            box('chalk',x,304.5,z-.304,.204,70.98,.624)
        for y in (269.1,339.9):box('chalk',48,y,z-.304,48,.193,.621)
    # Wrap the end walls with deep vertical metal fascias, keep open the two stair slots.
    for x in (24.11,71.89):
        box('dinerFascia',x,304.5,11.390,.235,71.08,.789)
        for y in [280.62,328.38]:
            box('dinerFascia',x,y,8.981,.218,23.23,5.179,solid=True)
    for y in (269.096,339.904):
        box('dinerFascia',48,y,11.36,48.03,.244,.806)
        rail((24.19,y,A),(66.94,y,A),1.11)
        rail((69.88,y,A),(71.91,y,A),1.11)
    for x in [24.158,71.842]:
        for a,b in [(269.25,298),(307.,339.92)]:rail((x,a,A),(x,b,A),1.128)
    for x,sgn in [(24.,-1),(72.,1)]:
        for j in [-1,1]:
            x0=x+sgn*1.612
            a=(x0,302.46+j*13.09,.0)
            b=(x0,302.46+j*8.175,2.973)
            c=(x0,302.46+j*6.399,2.973)
            d=(x0,302.46+j*1.5715,A)
            stairs(a,b,3.045,18,rails='both')
            stairs(c,d,3.045,18,rails='both')
            box('stair',x0,(b[1]+c[1])*.5,2.836,3.043,abs(b[1]-c[1])+.017,.274,solid=True)
            for h in (-1,1):rail((x0+h*1.45,b[1],2.973),(x0+h*1.45,c[1],2.973),1.08)
        # A short landing extends inboard from the external stair.
        box('pave',x0,302.46,A-.174,3.293,3.143,.348,solid=True)
        rail((x+sgn*3.153,300.90,A),(x+sgn*3.153,304.02,A),1.12)
    # A frontal exposed stair running parallel to each end façade.
    for y,sgn in [(269.0,-1),(340.,1)]:
        y0=y+sgn*1.395
        stairs((54.35,y0,0),(59.65,y0,2.948),2.78,18,rails='both')
        box('stair',60.67,y0,2.807,2.04,2.78,.282,solid=True)
        stairs((61.69,y0,2.948),(66.99,y0,A),2.78,18,rails='both')
        box('stair',68.41,y0,A-.16,2.91,2.835,.32,solid=True)
        rail((67.,y0+sgn*1.37,A),(69.824,y0+sgn*1.37,A),1.13)
        rail((69.824,y0+sgn*1.37,A),(69.824,y,A),1.13)
        for s in [-1,1]:rail((59.65,y0+s*1.35,2.948),(61.69,y0+s*1.35,2.948),1.12)
    for p in [(27.,274.),(27.,335.),(68.,273.),(69.,335.)]:
        for j in range(2):
            x,y=p;box('dark',x+j*.476,y,.925,.44,.39,.949,bevel=.037,solid=True)
            box('blue' if j else 'green',x+j*.476,y-.201,1.081,.381,.034,.257,detail=1)
    # Keep the plain sheet fascia seen on the admission photograph. This
    # small inferred nameplate is on the transom of the first side entrance.
    with at(29.4,304.5-3.5*59.42/8-.616,G,-pi/2):
        box('dinerBlue',0,-.102,3.287,.948,.041,.298,bevel=.006,detail=1)
        text3d('餐厅',0,-.126,3.287,.424,.181,'white',font='bold',detail=1,depth=.009)
def views():
    view('dining','学生餐厅外廊',(7.75,253.53,1.63),(35.43,286.74,4.82),area='餐厅外',fov=72,note='两层通长玻璃窗、圆柱和沿立面上升的外楼梯取自招生资料。')
    view('food','餐厅窗口',(53.30,300.24,G+1.62),(65.,305.48,G+1.91),area='学生餐厅',fov=76,note='白桌、黄橙长凳和蓝底编号按照片绘制。保温台、四门碗柜和餐车参考七校采购清单，排布、菜单和窗口数为示意。')
    view('dine','长桌与吊扇',(31.552,324.531,G+1.62),(48.798,317.564,G+1.555),area='学生餐厅',fov=85.2,note='人民网用餐照片可见成组长桌、圆柱、网格吊顶、风扇和悬挂屏幕。桌数、窗口菜名与用餐物品按场景推测。')
    view('upstairs','餐厅二层',(26.83,292.62,A+1.62),(27.0,321.,A+1.42),area='餐厅外廊',fov=78,note='外廊和玻璃开间有实景参考。二层就餐区沿用首层的餐桌和窗口，间距按楼面估算。')
def build():
    colors()
    for k,c in [('gateScript','564A40'),('soffit','ACACA5'),('rawbeam','A6A5A0')]:
        if k not in S['mats']:mat(k,c,kind='concrete')
    with proto('dinerGrid'):ceiling_panel()
    terraces()
    furniture()
    canteen_fittings()
    kitchen_fittings()
    for level in range(2):
        with at(0,0,G+level*H):
            shell(level)
            part('餐厅 · '+str(level+1)+'层桌椅')
            lay(level)
            service()
    views()
if __name__=='__main__':build();report()
