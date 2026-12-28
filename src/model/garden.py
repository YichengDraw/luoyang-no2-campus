"""Ground plane, planted courts, tree alignments, city blocks and road furnishings."""
from geom import *
from pathlib import Path
from math import *
R=random.Random(7562);r=R.random;u=R.uniform;choose=R.choice
site=json.loads(Path(__file__).with_name('site.json').read_text())
def palette():
    mat('bark','66513B',.86,0,kind='bark',scale=1.45)
    mat('supportWood','695537',.84,0,kind='wood',scale=.67)
    mat('cityGreen','4B6534',.83,0,kind='grass',scale=3.42)
    mat('tuftShade','6A7C4A',.86,0,kind='grass',scale=3.12)
    mat('bank','78734C',.91,0,kind='dirt',scale=3.52)
    mat('campusWalk','B8B6AA',.76,0,kind='paving',scale=2.16)
    mat('road2','51555A',.85,0,kind='asphalt',scale=2.95)
    mat('roadLine','D6D2C0',.75,0,kind='rubber',scale=1.52)
    mat('roadStripe','D7AD42',.67,0,kind='rubber',scale=1.18)
    mat('fence','717475',.41,.48,kind='metal')
    mat('metro','5D6161',.39,.52,kind='metal')
    mat('shadeplinth','888677',.67,.04,kind='stone',scale=.97)
    mat('edgekerb','BFBFB3',.68,.02,kind='stone',scale=1.536)
    mat('graniteSeat','AAA599',.58,.12,kind='stone',scale=1.4)
    mat('roofPale','BABBB2',.76,.21,kind='concrete',scale=3.)
    mat('upWindow','73828A',.27,.42,kind='glass')
    mat('lowWindow','414E4F',.26,.29,kind='glass')
    mat('putty','E2D7C4',.76,0,kind='plaster',scale=2.52)
    mat('fieldGreen','617045',.87,0,kind='grass',scale=4.3)
    if 'roadLight' not in S['mats']:mat('roadLight','FFF3DA',.38,.01,emit=3.46)
    mat('grille','373B3E',.52,.42,kind='metal')
    with proto('plantSupport'):
        for z in [1.09,1.31]:
            cyl('rubber',0,0,z,.144,.132,16,detail=1)
        for i in range(3):
            a=i*tau/3
            rod('supportWood',(.83*cos(a),.83*sin(a),0),(.018*cos(a+.3),.018*sin(a+.3),1.47),.036,8,r2=.029,detail=1)
            rod('black',(.691*cos(a),.691*sin(a),.247),(.76*cos(a),.76*sin(a),.259),.028,6,detail=2)
            rod('dark',(.693*cos(a),.693*sin(a),.255),(.46*cos(a),.46*sin(a),0),.022,6,detail=2)
    with proto('stoneSeat'):
        box('graniteSeat',0,0,.223,2.716,.526,.424,bevel=.035,solid=True)
        box('plinth',0,0,.105,2.829,.581,.204,bevel=.035)
        for i in range(4):box('pine',0,-.213+i*.138,.458,2.712,.116,.046,bevel=.014,detail=1)
    with proto('lampPost'):
        cyl('plinth',0,0,.083,.195,.157,16)
        cyl('metro',0,0,2.419,.068,4.68,12,r2=.054,solid=True)
        cyl('metro',0,0,4.644,.068,.044,16,r2=.067)
        cyl('roadLight',0,0,4.824,.17,.316,16,r2=.209)
        cyl('metro',0,0,4.973,.223,.026,16,detail=1)
        # Cap ring, finial and access hatch.
        cyl('metro',0,0,5.070,.055,.025,12,detail=1)
        box('frame',0,-.066,.743,.063,.009,.239,bevel=.002,detail=2)
        for zz in (.642,.845):cyl('steel',0,-.073,zz,.005,.006,8,rx=pi*.5,detail=2)
        cyl('metro',0,0,5.016,.248,.092,16,r2=.17)
        for j in range(4):
            x=.184*cos(j*pi/2);y=.184*sin(j*pi/2)
            cyl('metro',x,y,4.823,.014,.347,8,detail=2)
    for doub in [0,1]:
        with proto('pole'+str(doub)):
            cyl('metro',0,0,4.42,.107,8.84,16,r2=.067,solid=True)
            cyl('metro',0,0,.522,.141,1.026,16,r2=.129)
            cyl('dark',0,0,.14,.163,.293)
            for s in ([1,-1] if doub else [1]):
                rod('metro',(0,0,8.72),(s*1.39,0,9.44),.066,10,r2=.042)
                rod('metro',(s*1.39,0,9.44),(s*2.26,0,9.47),.043)
                box('metro',s*2.26,0,9.487,1.107,.336,.123,bevel=.028)
                box('roadLight',s*2.26,0,9.413,.818,.282,.026,detail=1)
    # The east-road fittings are dark, compact forks with two lamps.
    # Height and spacing are inferred by projecting their heads in the
    # athletics photo onto the two roadside verges.
    mat('parkLantern','383F45',.48,.36,kind='metal')
    with proto('dongpoTwin'):
        cyl('parkLantern',0,0,5.557,.158,11.114,12,r2=.116,solid=True)
        cyl('parkLantern',0,0,.543,.182,1.064,12,r2=.17)
        cyl('dark',0,0,.142,.208,.284,12)
        cyl('parkLantern',0,0,11.047,.148,.214,12,r2=.161)
        for s in (-1,1):
            rod('parkLantern',(0,0,11.04),(s*.315,0,11.565),.105,8,r2=.073)
            rod('parkLantern',(s*.308,0,11.547),(s*.814,0,11.86),.08,8,r2=.062)
            box('parkLantern',s*1.031,0,11.903,.791,.323,.146,ry=-s*.218,bevel=.058)
            box('roadLight',s*1.057,0,11.842,.626,.288,.023,ry=-s*.218,detail=1)
    # In the high-angle gate photograph the nearer lamp has a broad,
    # almost black shaft and two unequal, swept arms. The top-facing
    # housing is open between its rails. LED details are inferred.
    mat('northIron','2A353A',.51,.44,kind='metal')
    mat('northLip','647271',.32,.58,kind='metal')
    with proto('northFork'):
        cyl('northIron',0,0,.066,.289,.138,12,r2=.263)
        cyl('northIron',0,0,.288,.247,.39,12,r2=.207,detail=1)
        cyl('northIron',0,0,4.803,.186,9.435,12,r2=.151,solid=True)
        for i in range(6):
            a=i*pi/3
            cyl('steel',.27*cos(a),.27*sin(a),.153,.018,.031,6,detail=1)
        for z in (.46,1.264,8.227,9.196):
            cyl('northLip',0,0,z,.207 if z<2 else .172,.043,12,detail=1)
        box('northIron',.181,0,.944,.029,.151,.45,bevel=.014,detail=1)
        for z in (.76,1.104):
            cyl('northLip',.197,0,z,.009,.012,8,ry=pi/2,detail=2)
        for side,base,inside,deep,high in ((1,9.27,.984,1.24,10.468),(-1,9.154,.962,1.12,9.966)):
            # A box-section arm, curved outwards along the roadside.
            vs=[];fs=[]
            for k in range(21):
                q=k/20;a=q*pi*.5
                y,z=side*inside*(1-cos(a)),base+(high-base)*sin(a)
                dy,dz=side*inside*sin(a),(high-base)*cos(a)
                f=hypot(dy,dz);w=.124-.049*q;h=.141-.082*q
                # One swept, chamfered section with no gaps at the bends.
                for u,v in [(w,h-.014),(w-.014,h),(-w+.014,h),(-w,h-.014),
                            (-w,-h+.014),(-w+.014,-h),(w-.014,-h),(w,-h+.014)]:
                    vs.append((u,y+v*dz/f,z-v*dy/f))
                if k:
                    for j in range(8):
                        c=8*(k-1)+j;d=8*(k-1)+(j+1)%8
                        fs.append((c,d,d+8,c+8))
            mesh('northIron',vs,fs+[list(range(7,-1,-1)),list(range(160,168))])
            mid=side*(inside+.5*deep)
            for edge in (-1,1):
                box('northIron',edge*.184,mid,high,.059,deep,.145,bevel=.013)
                box('northIron',0,mid+edge*(deep*.5-.044),high,.403,.104,.145,bevel=.012)
                box('northLip',edge*.159,mid,high+.021,.011,deep-.16,.065,bevel=.002,detail=1)
            for i in (-1,0,1):
                yc=mid+i*(deep-.22)/3
                box('northLip',0,yc,high-.01,.331,(deep-.23)/3-.021,.072,bevel=.009,detail=1)
                box('roadLight',0,yc,high-.053,.308,(deep-.23)/3-.045,.019,bevel=.004)
                for j in range(5):
                    box('northIron',(j-2)*.066,yc,high+.046,.017,(deep-.23)/3-.062,.047,detail=2)
    with proto('walkBins'):
        for i in [-1,1]:
            with at(i*.22,0,0):
                box('steel',0,0,.423,.424,.424,.832,bevel=.044)
                box('green' if i==1 else 'blue',0,-.213,.327,.38,.022,.527,detail=1)
                box('dark',0,-.218,.684,.322,.021,.142)
                text3d('回收' if i!=1 else '其他',0,-.23,.38,.16,.063,'white',detail=2)
                box('steel',0,0,.845,.423,.435,.026,bevel=.007)
        box('collision',0,0,.43,.856,.431,.857,solid=True)
    with proto('fenceUnit'):
        box('fence',-1.455,0,1.145,.096,.103,2.274)
        box('steel',-1.455,0,2.296,.128,.135,.041,detail=1)
        for z in [.357,1.896,2.075]:box('fence',0,0,z,2.93,.052,.045)
        for x in lin(-1.32,1.36,22):
            box('fence',x,0,1.187,.029,.032,1.981,detail=1)
        box('plinth',0,0,.103,2.935,.364,.206)
        box('edgekerb',0,0,.216,2.937,.417,.041)
def flora(s,x,y,z,h,wide=1,tilt=0,detail=1,rz=None):
    S.setdefault('flora',[]).append([s,x,y,z,h,u(0,tau) if rz is None else rz,tilt,wide,detail])
def tree(x,y,h=7,s=None,z=.10,spread=1,props=False,far=False):
    if s is None:s=choose(['column','ash','crown','oak'])
    tilt,rz=u(-.046,.046),u(0,tau)
    # The wall photo resolves just the outer fine branches of the left
    # canopy. Fit those tips in the close view and keep the lower, wider
    # second crown behind them in the gate aerial. Tree centres stay fixed.
    if -31.6<x<-25 and -11.48<y<-.03:
        if abs(y+5.88)<.001:
            x,y,h,spread,rz,tilt=-27.68,-4.796,6.52,1.792,5.982,-.035
        elif y>-4.9:
            x,h,spread,rz,tilt=-30.036,5.32,2.4,3.043,.058
        else:x,y=-36.631,-2.35
    elif 19.7<x<24.5 and -9<y<-2:
        # One taller crown frames the reception and the lower shoots
        # leave a clear view of the entrance apron.
        if y>-4:h,spread=6.52,1.82
        elif y>-6:h,spread=4.72,.93
        else:h,spread=3.87,.84
    flora(s,x,y,z,h,spread,tilt,0 if not far else 1,rz=rz)
    if not far:
        cyl('collision',x,y,z+1.71,.139,3.412,solid=True)
        if props:inst('plantSupport',x,y,z,u(0,tau),scale=u(.904,1.135),detail=1)
        if r()<.70:
            cyl('dirt',x,y,z+.006,u(.25,.421),.021,12,detail=1)
            for j in range(3):
                a=u(0,tau)
                flora('tuft',x+.23*cos(a),y+.23*sin(a),z+.021,u(.12,.193),detail=2)
def _street_tree(x,y,h,s,z,a,track=False):
    # Match younger trees opposite the bleachers and the gaps visible
    # through to the low construction bank in the athletics photograph.
    # A separate generator leaves every other position and prop unchanged.
    r0=random.Random(round(x*37019+y*24053))
    k=sin(.076*y-.037*x)+.53*cos(.121*y+.059*x)
    scale=.926+.135*k
    wide=r0.uniform(.83,1.39)
    offset=r0.uniform(-1.24,1.24)
    if track or (154<x<242 and -12<y<294):
        if y>142:
            scale=r0.uniform(.36,.74) if y>176 else r0.uniform(.48,.89)
            wide*=r0.uniform(.69,1.)
            if track and 153<y<161:
                h,scale,s,wide=12.6,1.,'column',.53
        else:
            scale*=r0.uniform(.68,1.13)
    elif r0.random()<.146:scale*=.55
    # Jitter stays on the same planted verge. Keep clear of the north
    # entrance and its sight line in the photographed forecourt.
    if -70<x<60 and -57<y<8:offset=0.;scale=1.;wide=1.
    tree(x+cos(a)*offset,y+sin(a)*offset,h*scale,s,z,spread=wide,far=True)

def clump(x,y,z=.18,s='hedge',h=.6,w=1):
    flora(s,x,y,z,h,w,u(-.1,.1),2)
def grass(x0,y0,x1,y1,z,step=3,near=True,grid=None):
    if not near:return
    # Fit the full bed, including the fractional strip at the end of each row.
    # The blades are about 11.8 cm at full height on a three-metre tile.
    nx=max(1,int((x1-x0+.11)/step));ny=max(1,int((y1-y0+.11)/step))
    if grid is not None:nx,ny=grid
    dx=(x1-x0)/nx;dy=(y1-y0)/ny
    for j in range(nx):
        for i in range(ny):
            k=choose(['grassfield','grassd']);h=u(.108,.116)
            theta=choose([0,pi,pi/2,3*pi/2])
            b,c=(dx,dy) if theta<1 or abs(theta-pi)<.1 else (dy,dx)
            scale=.1182/(h*3)
            S.setdefault('flora',[]).append([k,x0+dx*(j+.5),y0+dy*(i+.5),z,h,theta,0,b*scale,3,c*scale])
def plot(x0,y0,x1,y1,z=0,*,density=1,trees=True,height=6.8,near=False,grass_grid=None):
    dx=x1-x0;dy=y1-y0
    m=choose(['lawn','tuftShade','lawn'])
    box(m,(x0+x1)/2,(y0+y1)/2,z+.057,dx,dy,.104)
    for a in (x0,x1):box('edgekerb',a,(y0+y1)/2,z+.067,.144,dy+.124,.116,bevel=.009)
    for a in (y0,y1):box('edgekerb',(x0+x1)/2,a,z+.067,dx-.10,.144,.116,bevel=.009)
    if trees:
        step=8/density
        for yy in lin(y0+2,y1-2,max(1,round(dy/step))):
            for xx in lin(x0+2,x1-2,max(1,round(dx/step))):
                tree(xx+u(-.63,.63),yy+u(-.63,.63),u(.71,1.21)*height,z=z+.11,props=r()<.285)
    if near:grass(x0+.1,y0+.1,x1-.10,y1-.1,z+.105,grid=grass_grid)
    for i in range(int((dx+dy)*.43*density)):
        a=u(x0+.61,x1-.61);b=u(y0+.55,y1-.55)
        clump(a,b,z+.109,choose(['boxwood','hedge','red','sedge']),u(.40,1.06))
def shade():
    part('景观 · 迎宾大道')
    # Match the handrail-free grass strips in the aerial and the young-stake plantings.
    for side in (-1,1):
        x=side*5.85
        for y0,y1 in [(21.4,49.85),(54.,76.),(86.,107.),(111.,125.1),(135.,154.)]:
            grass(x-1.40,y0+.15,x+1.4,y1-.2,.101,2.78)
            for y in lin(y0+2.16,y1-2.55,max(2,int((y1-y0)/6.5))):
                if min(abs(y-yy) for yy in [32,81,130])>3.75:
                    tree(x+u(-.33,.33),y,h=u(4.6,7.5),s=choose(['sap','ash','crown']),z=.114,props=True,spread=u(.84,1.12))
            for y in lin(y0+1.19,y1-1.02,6):
                clump(x+u(-1,1),y,.09,choose(['tuft','border']),u(.18,.33))
        for y in [45.,68.83,99.4,119.32,149.43]:
            inst('lampPost',side*6.83,y,.097)
            inst('stoneSeat',side*9.457,y,.0,pi/2)
            interact('seat',side*9.457,y,1.195,yaw=-pi/2 if x>0 else pi/2)
        for y in (25.43,74.,121.17,154.91):
            if side==1 and y==25.43:
                # Paired bins against the dark wainscot at the Houde stair.
                inst('walkBins',14.566,24.407,.007,-pi/2,detail=1)
            else:
                inst('walkBins',side*9.415,y,0,-pi/2 if x>0 else pi/2,detail=1)
    # Hand-fit the clumps and gaps below the school inscription to the
    # low wall photo. The 48 original plants still consume the same seed.
    beds=[(-27.52,-26.33,5,.35),(-26.,-24.86,7,.43),(-24.64,-24.14,3,.264),
          (-23.75,-23.2,4,.426),(-22.96,-22.75,2,.227),(-22.23,-21.91,2,.246),
          (-21.62,-20.63,5,.396),(-20.12,-19.83,2,.263),(-19.59,-18.1,7,.373),
          (-17.99,-17.26,3,.19),(-16.63,-15.28,6,.336),(-14.66,-14.23,2,.143)]
    for x0,x1,count,high in beds:
        for xx in lin(x0,x1,count):
            yy=u(-2.118,-1.645)
            kind=choose(['tuft','sedge','border'])
            height=u(.615,1.087)*high
            if any(abs(xx-lamp)<.238 for lamp in (-24.6,-20.35,-16.10)):yy=max(yy,-1.816)
            clump(xx,yy,.083,kind,height,min(1.31,.269/height))
    # The photo resolves a handful of thin seed stems above the leaves.
    pen=random.Random(32771)
    for x,y in [(-25.16,-1.996),(-24.34,-1.857),(-23.49,-1.798),(-21.05,-1.987),
                (-20.66,-1.75),(-18.77,-1.905),(-18.34,-1.831),(-16.3,-1.712)]:
        for j in range(pen.randrange(4,10)):
            dx=pen.uniform(-.119,.158);dy=pen.uniform(-.094,.086);h=pen.uniform(.37,.658)
            a=(x+dx*.28,y+dy*.26,.076)
            b=(x+dx*.65,y+dy*.55,.082+h*.74)
            c=(x+dx,y+dy,.082+h)
            rod('bank',a,b,.0044,4,r2=.0029,detail=2)
            rod('bank',b,c,.0029,4,r2=.0017,detail=2)
            if j%2==0:rod('tuftShade',lerp(b,c,.72),c,.006,5,r2=.0024,detail=2)
    for i in range(33):
        for k in [-1,1]:
            clump(-5.15+i*.318,9.26+k*.684,.226,choose(['boxwood','red','red','hedge']),u(.285,.46),.98)
    # Preserve the positions of the other, independently calibrated trees.
    before=R.getstate()
    grass(-5.57,6.968,5.57,8.234,.068,1.37)
    for s in (-1,1):
        for j in range(18):
            clump(s*5.432,8.212+j*.111,.072,'border',u(.085,.175),.94)
        for i in range(31):
            clump(-5.+i*.33,9.26+s*u(.663,.782),.222,choose(['red','hedge','red']),u(.225,.362),1.198)
        for y in lin(8.5,10.02,8):
            clump(5.101*s,y,.222,choose(['red','boxwood','hedge']),u(.256,.413),.929)
    for j in range(68):
        clump(u(-5.45,5.45),u(7.51,8.252),.066,choose(['tuft','border']),u(.059,.14),.92)
    R.setstate(before)
    for y in [10.63,15.]:
        for x in [28,36,44,52,60,68]:
            height,kind=u(4.8,6.40),choose(['sap','ash','crown'])
            if x==28 and y==10.63:height,kind=8.384,'oak'
            tree(x,y,height,kind,.026,props=True)
        for x in [31.67,47.77,63.44]:
            inst('stoneSeat',x,y,.0,pi*.5)
    for xx in [53,62]:
        for yy in [91,117]:tree(xx,yy,u(5.1,6.7),'crown',.18)
    part('景观 · 北门外与院落')
    # Main stone wall left and reception right are framed by locusts.
    for x0,y0,x1,y1 in [(-121,4.1,-32.,9.71),(-119,-10.6,-25,.11),(19.44,-11.0,117.,-3.71)]:
        plot(x0,y0,x1,y1,-.041,height=6.9,near=True)
    for x,y in [(-30.3,-1.76),(-29.90,-5.88),(21.54,-3.01),(23.94,-5.14)]:
        tree(x,y,6.7,'crown',z=.075,spread=1.64)
    for x in [-36,-56,-75,-102]:
        inst('lampPost',x,10.5,0)
    for x in [20,39,57,75,92,112,134]:
        inst('lampPost',x,2.26,.006)
    for y in (56.5,105.5):
        # Retain three trees, 13 shrubs and 8 by 3 grass tiles per bed.
        # The shortened bed leaves an open walk beside the light-well wing.
        for x0,x1,density in [(-94.32,-67.54,.88),(-61.56,-43.46,1.12)]:
            for y0,y1 in [(y-11.83,y-2.41),(y+2.41,y+11.83)]:
                plot(x0,y0,x1,y1,.18,density=density,height=6.4,near=True,grass_grid=(8,3))
                for x in lin(x0+2.42,x1-2.44,3):
                    clump(x,(y0+y1)/2,.289,'red',.714)
            inst('stoneSeat',x0+6.114,y+1.757,.18)
            inst('stoneSeat',x0+17.1,y-1.741,.18)
            inst('lampPost',x0+3.02,y+3.08,.29)
    part('景观 · 生活区')
    for rect in site['landscaping_recommendations']:
        x,y,w,h=rect
        if x in [84,139]:continue
        if x==74:
            plot(79.,20.,96.,62.,density=1.21,near=True)
            plot(101.,20.,118.,62.,density=1.09,near=True)
        else:plot(x,y,w,h,density=.96,near=True)
    for x0,y0,x1,y1 in [(-105.,168.,-73.7,179.31),(-61.,168.,-28.4,179.32),(-17.,168.,-1.3,179.31),(3.91,168.,17.31,179.3),(37.42,169.42,66.73,180.77),(-25.,315.,-14.4,345.),(1.413,315.0,12.84,345.),(111.9,345.34,124.21,355.62)]:
        plot(x0,y0,x1,y1,height=7.42,near=True)
    # Heart monument set in grass in front of the cantilever.
    plot(19.0,180.9,31.5,185.55,trees=False,near=True)
    for x,y in [(19.95,187.5),(23.84,187.3),(28.83,187.38),(33.95,187.32),(37.89,187.37)]:
        tree(x,y,u(5.25,7.18),'column',.04,props=True)
    for x in [-100.,-93.45,-85.85,-78.86,-60.65,-52.40,-45.55,-36.57,-29.44,-18,-8,4,12,24,36,47,60]:
        box('dirt',x,188.112,.019,1.496,1.574,.036)
        tree(x,188.112,u(5.8,7.04),'ash',.038,props=True)
    for y in lin(25,343,38):
        if not 155<y<192:tree(-121.28,y,u(6.8,9.35),'column',.002,far=True)
    for xx in [-36.14,14.52,75.1]:
        for yy in [158.,189.,213.,244.,268.,294.,318.,347.]:
            if xx==75.1 and 195<yy<245:continue
            x=-35.32 if (xx,yy)==(-36.14,318.) else xx  # clear the staff gallery
            inst('lampPost',x,yy,.0)
    for y in lin(16.88,264.15,36):
        x=160.127+.142*(y-12)
        if y<75:x+=1.28
        _street_tree(x-1.2,y,u(6.64,9.13),choose(['column','ash','crown']),.087,atan2(1,.142),True)
    for y in [191.1,204.5,235.,251.,277.,301.,325.,344.]:
        for x in [20.91,76.91]:
            if x==76.91 and 195<y<245:continue
            inst('walkBins',x,y,0,detail=1)
    for x in lin(-96,82,23):
        tree(x,358.+.078*x,u(6.55,8.91),'column',.089,far=True)
    for x,y in [(26,264),(32,264),(39,264),(45,264),(50,264),(69,264),(37,345),(45,345),(55,345),(65,345)]:
        box('lawn',x,y,.04,1.96,1.86,.092);tree(x,y,u(6.15,7.34),choose(['column','ash','oak']),.09,props=True)
    for y in lin(270.80,338.0,9):
        tree(81.0,y,u(5.3,7.16),'ash',.02,props=True)
def border():
    part('场地 · 围栏与边界')
    def fence(a,b):
        dx,dy=b[0]-a[0],b[1]-a[1];l=hypot(dx,dy)
        n=max(1,round(l/2.93));length=l/n
        rot=atan2(dy,dx)
        for i in range(n):
            x,y=lerp(a,b,(i+.5)/n)
            inst('fenceUnit',x,y,0,rot,scale=length/2.93)
        beam('collision',(*a,1.119),(*b,1.119),.183,2.225,solid=True)
    p=site['boundary']
    for i in [1,3,4,5,6]:
        fence(p[i],p[(i+1)%len(p)])
    fence(p[0],(-123.89,171.0))
    fence((-124,185.3),p[1])
    fence(p[2],(-9,360))
    fence((5,361.1),p[3])
    fence(p[7],(18.66,-.46))
    fence((-27.76,.677),p[0])
    # Secondary gateways, simplified where no close-up is available
    for a,b in [((-123.93,171.00),(-124.,185.3)),((-9,360.),(5.,361.1))]:
        L=dist(a,b)
        with at(*lerp(a,b,.5),0,atan2(b[1]-a[1],b[0]-a[0])):
            for x in (-L*.5,L*.5):box('concrete',x,0,1.706,.582,1.103,3.42,solid=True)
            box('panel',0,0,3.48,L+2.282,1.871,.33,solid=True)
            for i in range(5):
                inst('fenceUnit',(i-2)*L/5,0,0,scale=L/14.65)
            box('collision',0,0,1.11,L,.16,2.23,solid=True)
    # Paved forecourt outside each gateway, curb line and existing roads.
    box('pave',-128.715,178.01,-.04,9.57,21.19,.06)
    box('pave',-1.26,365.6875,-.032,20.87,16.625,.05)
    roads=[
        ('丰北路',[(-550,-23.36),(10.,-23.92),(179.,-36.8),(571,-68.4)],25.,6),
        ('伊洛西路',[(-487,355),(-141,382.4),(156.,403.63),(556.,435.52)],34.46,8),
        ('龙山大道',[(-151.,-260.),(-147.5,-20),(-143.,380.6),(-138.42,695.0)],21.,4),
        ('东坡路',[(151.15,-257.),(179.,-33.4),(231.,394.),(348.,678.)],25.,6)]
    import junctions
    junctions.draw(roads)
    def at_junction(x,y,road):
        # Adjacent segments otherwise plant lamp columns on the cross street.
        for key,path,width,_ in roads:
            if key==road:continue
            for (a,b),(c,d) in zip(path,path[1:]):
                u,v=c-a,d-b
                t=max(0,min(1,((x-a)*u+(y-b)*v)/(u*u+v*v)))
                if hypot(x-a-t*u,y-b-t*v)<width*.5+5.5:return True
        return False
    placed=[]
    for name,line,w,n in roads:
        first=len(S.get('flora',[]))
        part('周边 · '+name)
        sidewalk={'丰北路':4.,'龙山大道':2.5,'东坡路':2.,'伊洛西路':3.55}[name]
        for i,(aa,bb) in enumerate(zip(line,line[1:])):
            x,y=lerp(aa,bb,.5);dd=dist(aa,bb);a=atan2(bb[1]-aa[1],bb[0]-aa[0])
            with at(x,y,0,a):
                h=-.013+.001*i-(.005 if name in ('龙山大道','东坡路') else 0)
                box('road2',0,0,h-.044,dd+1.82,w,.089)
                for s in [-1,1]:
                    # Long-range roads and tree rows wrap the campus; keep intersections clear.
                    xx=-dd*.5+12.42
                    while xx<dd*.5-10:
                        gx,gy,_=pt(xx,s*(w*.5+sidewalk+.47),0)
                        if (-37.6<gx<28.65 and gy<12) or (165<gy<191 and abs(gx+130)<30) or (351<gy<402 and -12<gx<16):xx+=7.42;continue
                        if any((gx-bx)**2+(gy-by)**2<23**2 for bx,by in [(-147,-20),(179,-33),(-143,382),(231,394)]):xx+=7.42;continue
                        if min(abs(gx),abs(gx-180))<251 and -170<gy<545:
                            _street_tree(gx,gy,u(6.86,11.41),choose(['ash','crown','column','oak']),-.166,a)
                        xx+=u(6.36,9.154)
                    shoulder=s*(w*.5+.94)
                    if name=='东坡路' and i==1:
                        # Continue the measured cadence beyond the visible
                        # part of the road. The opposite rows are staggered.
                        ys=((1.3,48.4,78.1,111.2,141.,174.2,207.5,247.9,279.5,311.1,342.7,374.3) if s>0 else
                            (-9.6,41.2,95.9,142.6,186.9,236.9,280.,323.,366.))
                        for gy in ys:
                            xx=(gy-y-shoulder*cos(a))/sin(a)
                            # Only a silhouette is available. Its apparent
                            # height changes gradually along the view.
                            lamp_height=(10.72 if s>0 else 11.74)+.0066*min(208.,gy)
                            gx,gy,_=pt(xx,shoulder,0)
                            if at_junction(gx,gy,name) or any(hypot(gx-a,gy-b)<6 for a,b in placed):continue
                            placed.append((gx,gy))
                            inst('dongpoTwin',xx,shoulder,0,0,scale=lamp_height/12.055)
                    else:
                        for xx in lin(-dd*.5+12.14,dd*.5-12.84,max(1,int(dd/32))):
                            gx,gy,_=pt(xx,shoulder,0)
                            # Leave room for the gate fittings on the near kerb.
                            if -32<gx<25 and gy<12:continue
                            if name=='丰北路' and -40<gx<-32 and -17<gy<0:continue
                            if at_junction(gx,gy,name) or any(hypot(gx-a,gy-b)<6 for a,b in placed):continue
                            placed.append((gx,gy))
                            if name=='东坡路' and s>0:inst('pole1',xx,shoulder,0,pi*.5,scale=1.52)
                            else:inst('pole0',xx,shoulder,0,-s*pi*.5)
        # Cull turn pockets after planting so the rest of the tree rows
        # retain their spacing and seed, even where the road changes bearing.
        S['flora'][first:]=[v for v in S['flora'][first:] if not at_junction(v[1],v[2],name)]
    # The dark city-level lamps visible in the north-gate photograph.
    inst('northFork',-34.44,-9.66,0)
    inst('northFork',14.02,-10.92,0,.17)
    # Continue the opposite pavement's cadence past the forecourt.
    for x,y in ((-4.43,-37.32),(26.67,-38.67)):
        inst('pole0',x,y,0,pi*.5)
def far_fields():
    part('地貌 · 城市边缘与远山')
    # 31 m data at this latitude, sampled along concentric circles. Each
    # material band shares its edge with the next one. The first skirt sits
    # beneath the surrounding farms. The relief is scenic, not walkable.
    import zlib,struct
    buf=zlib.decompress(Path(__file__).with_name('relief.bin').read_bytes())
    rows,N,r0,r1=struct.unpack_from('<HHff',buf)
    z=struct.unpack_from('<%dh'%(rows*N),buf,12)
    angle=[(cos(j*tau/N),sin(j*tau/N)) for j in range(N)]
    for layer,(start,end,name,color) in enumerate([
            (0,13,'copse','455736'),(13,28,'groves','3D573D'),
            (28,42,'middleRidge','405D54'),(42,rows-1,'skyRidge','3D575A')]):
        mat(name,color,.94,kind='grass',scale=63.+layer*8.)
        V=[];F=[]
        for i in range(start,end+1):
            d=r0+(r1-r0)*i/(rows-1)
            V.extend((d*co,d*si,z[i*N+j]*.01 if i>0 else -14.) for j,(co,si) in enumerate(angle))
            if i==end:continue
            v=(i-start)*N
            for j in range(N):
                k=v+j;l=v+(j+1)%N
                F.append((k,k+N,l+N,l))
        mesh(name,V,F,smooth=True)
    # Low-rise village silhouettes, simplified context outside the perimeter.
    R.seed(1278)
    for typ in range(24):
        with proto('homestead'+str(typ)):
            floors=choose([2,2,2,3,3,4]);h=2.96*floors;w=u(7.21,12.31);l=u(7.48,12.7)
            base=choose(['putty','chalk','plinth','cream','ivory','#B7ADA1','#CEC9C0','#A69484','concrete'])
            box(base,0,0,h*.5,w,l,h)
            box(choose(['roof','plinth','shadeplinth']),0,0,h+.097,w+.44,l+.45,.208)
            if typ%3!=1:
                for s in [-1,1]:
                    box(base,0,s*(l/2-.08),h+.39,w,.2,.44)
                    box(base,s*(w/2-.08),0,h+.39,.2,l,.44)
                box(base,w*.24,l*.26,h+.89,w*.32,l*.33,1.43)
                box('roof',w*.24,l*.26,h+1.66,w*.35,l*.35,.15)
            else:
                matl=choose(['#55575A','#925749','#757D83','#576A77'])
                for s in (-1,1):box(matl,0,s*(l*.25+.07),h+.777,w+.66,l*.539,.134,rx=-s*.19)
            for z in lin(1.78,h-1.1,floors):
                for xx in lin(-w*.32,w*.32,round(w/3.04)):
                    box(choose(['lowWindow','upWindow']),xx,0,z,1.61,l+.071,1.36)
                for yy in [-l*.24,l*.24]:box('upWindow',0,yy,z,w+.07,1.68,1.23)
            if typ%5==0:box('brick',-w*.07,-l*.51,.81,w*.447,.44,1.588)
    # Slab blocks left of the school, visible only on the north-south axis.
    with proto('compound'):
        box('putty',0,0,36.,28.7,18.2,72.)
        for x in [-10.2,-2.88,3.33,10.02]:
            box('concrete',x,0,36.,5.04,18.84,72.08)
            for s in [-1,1]:
                box('lowWindow',x,9.45*s,35.91,3.647,.06,70.3)
            for z in lin(2.949,70.564,24):
                box('putty',x,0,z,5.41,19.18,.81)
        for x in [-14.37,14.37]:
            box('upWindow',x,0,36.,.178,4.3,70.3)
            for z in lin(2.949,70.564,24):box('putty',x,0,z,.18,4.451,.823)
        box('roofPale',0,0,72.58,28.91,19.68,1.379)
        box('concrete',0,0,74.23,8.92,11.63,2.05)
    box('cityGreen',-75.0,-5.31,-.081,96.7,12.2,.098)
    box('cityGreen',89.,-8.67,-.084,141.,10.59,.098)
    box('cityGreen',-132.1,165.,-.149,15.,375.,.241)
    box('cityGreen',33.21,367.12,-.141,263.,16.,.20,rz=.079)
def build():
    R.seed(7562);palette();shade();border();far_fields()
    print('trees and ground cover',len(S.get('flora',[])))
if __name__=='__main__':build();report()
