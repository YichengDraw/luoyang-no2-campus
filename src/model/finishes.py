"""Close-range, inferred street fittings, grass fringe and seasonal debris.
These details show a typical day. Their individual positions are artistic.
"""
from geom import *
from math import tau
R=random.Random(133498);u=R.uniform
def dropleaf(name,col):
    with proto(name):
        vv=[(-.53,.02,.029),(-.17,.202,.066),(.147,.159,.098),(.502,.028,.183),(.135,-.163,.116),(-.241,-.128,.069),(.021,.007,.012)]
        mesh(col,vv,[(6,(i+1)%6,i) for i in range(6)],detail=2)
        rod('#66543A',(-.662,-.013,.083),(-.31,.011,.015),.008,n=3,detail=3)
def strip(a,b,n,z,wide=0.,bias=.0):
    dx,dy=b[0]-a[0],b[1]-a[1];L=hypot(dx,dy)
    for i in range(n):
        t=R.random();q=wide*R.betavariate(.831,1.932)+bias
        x=a[0]+dx*t-q*dy/L;y=a[1]+dy*t+q*dx/L
        inst('leafDrop'+str(R.randrange(6)),x,y,z+u(.0004,.002),u(0,tau),scale=u(.029,.116),detail=2)
def disk():
    # Stormwater access covers. Thin solid rings, tread grids and pick holes.
    with proto('weatherCover'):
        cyl('ironDark',0,0,.002,.373,.008,48)
        cyl('ironWear',0,0,.0067,.358,.003,48)
        cyl('ironDark',0,0,.0082,.337,.003,48)
        cyl('ironWear',0,0,.009,.332,.0033,48)
        for r in (.064,.301):
            path('ironRim',[(r*cos(a),r*sin(a),.011) for a in lin(0,tau,53)],.0036,5,detail=2)
        for i in range(6):
            a=pi*i/3
            rod('ironRim',(.067*cos(a),.067*sin(a),.011),(.301*cos(a),.301*sin(a),.011),.0033,5,detail=2)
        for r,n in ((.111,12),(.18,18),(.258,24)):
            for j in range(n):
                a=tau*j/n
                box('ironRim',r*cos(a),r*sin(a),.011,.024,.024,.003,a+pi*.25,detail=2)
        for s in [-1,1]:
            box('ironDark',s*.223,0,.012,.035,.021,.005,detail=1)
        for a in (0,pi/2,pi,pi*1.5):
            cyl('ironDark',.346*cos(a),.346*sin(a),.009,.007,.004,7,detail=2)
def build():
    part('景观 · 石材拼缝与井盖')
    mat('ironDark','313132',.712,.42,kind='metal',scale=.48)
    mat('ironWear','565250',.823,.21,kind='metal',scale=.86)
    mat('ironRim','68625B',.686,.31,kind='metal',scale=.43)
    mat('paleDry','687238',.92,.02,kind='grass',scale=1.88)
    disk()
    for x,y,z in [(-8.484,-7.9,-.001),(-.44,4.67,.002),(-10.12,57.6,.005),(11.2,123.74,.005),
                  (-43.12,166.62,.004),(11.3,190.6,.004),(16.38,289.31,.006),(-14.74,217.9,.004)]:
        inst('weatherCover',x,y,z,u(0,pi),detail=1)
    # Dried grass in front of the lettering is visible in the later entrance view.
    box('paleDry',0,7.648,.023,10.57,1.091,.042)
    for x in (-5.341,5.341):
        box('granite',x,7.68,.032,.11,1.133,.066,bevel=.005,detail=1)
    for x in lin(-4.97,4.97,14):
        box('granite',x,7.066,.024,.706,.09,.054,bevel=.004,detail=1)
    import garden
    garden.grass(-5.24,7.119,5.24,8.213,.039,2.65)
    for i in range(28):garden.flora(R.choice(('tuft','sedge','border')),u(-5.17,5.17),8.14+u(-.092,.04),.044,u(.08,.19),u(.71,1.36),detail=2)
    part('景观 · 路缘和落叶')
    for i,c in enumerate(('72613D','B59A62','93804A','928C39','9A8047','62693C')):
        dropleaf('leafDrop'+str(i),'#'+c)
    for s in (-1,1):
        for a,b in [(21.41,49.83),(54,76),(86,107),(111,125.1),(135,154)]:
            y=a+.313
            while y<b:
                for xx in (4.31,7.39):
                    box('shadeplinth',s*xx,y,.123,.112,.005,.005,detail=2)
                y+=.863
            y0,y1=(a,b) if s>0 else (b,a)
            strip((s*4.18,y0),(s*4.18,y1),int((b-a)*.91),-.001,1.45)
            strip((s*7.52,y1),(s*7.52,y0),int((b-a)*1.3),-.001,1.77)
    for y in lin(-10.6,-.03,13):
        for x in (-25,19.44):
            box('shadeplinth',x,y,.085,.137,.006,.006,detail=2)
    strip((-25.15,-2.18),(-25.15,-10.48),38,.072,-.86)
    strip((-24.907,-2.21),(-24.907,-10.65),21,.002,2.61)
    strip((-13.3,-2.64),(-24.33,-2.64),19,.002,.96)
    strip((-27.33,-1.37),(-13.31,-1.37),50,.087,-.92)
    strip((19.13,-10.84),(19.13,-3.36),29,.001,1.2)
    strip((5.28,6.83),(-5.27,6.83),16,.003,.735)
    strip((-5.21,7.44),(5.21,7.44),43,.047,.686)
    for y in (164.21,186.,259.24):
        strip((-24.23,y),(18.56,y),33,.006,1.08)
    for x in (-9.18,-4.91,4.37,8.38):
        strip((x,.36),(x+1.41,.36),4,.004,.53)
    for x in (27,37,47,57,67):
        strip((x-3.44,10.18),(x+3.48,10.18),11,.006,1.69)
    # Caps and bolts at the base of the angled posts and along the visible reveal.
    part('北门 · 柱脚与钢板收边')
    for x,yy,dx,h in [(-19.395,.652,.210,.031),(7.819,-.263,.210,.031),
                      (7.819,1.012,.210,.031),(-18.130,.072,.249,.052),(-18.130,1.128,.249,.052)]:
        for i in (-1,1):
            for j in (-1,1):
                xx=x+i*dx;cy=yy+j*.202
                cyl('gateDark',xx,cy,h+.004,.029,.008,14,detail=2)
                cyl('gateTrim',xx,cy,h+.020,.021,.024,6,detail=2)
    for x in lin(-22.55,21.91,31):
        box('gateMetal',x,.60,5.267,.010,4.92,.003,detail=2)
    for yy in (-.61,.60,1.81):
        box('gateMetal',-.32,yy,5.267,44.5,.009,.003,detail=2)
    for k in range(16):
        x=-27.63+k*.95
        garden.flora('sedge',x,u(-2.383,-1.66),.083,u(.21,.395),u(1.04,1.25),detail=2)

    # Yard and street fixtures below the actual heads. The ground lights
    # at the name wall and the level of illumination are interpretations.
    posts=[r for ps in S['parts'].values() for r in ps if r[0]=='i'
           and r[1] in ('lampPost','pole0','pole1','dongpoTwin','northFork')]
    part('庭院 · 步道灯与校名照明')
    for _,kind,x,y,z,sc,_,_,az,*_ in posts:
        if x < -172 or x>256 or y < -54 or y>427:continue
        if kind=='northFork':
            with at(x,y,z,az):
                light(0,1.604,10.392,246,'#ffe8c8',.297,sy=1.021,when='garden')
                light(0,-1.522,9.890,282,'#ffe8c8',.297,sy=.896,when='garden')
        elif kind=='lampPost':
            # Two opposite sectors of the same diffuser, clear of the shaft.
            for side in (-1,1):
                light(x+side*.115*sc,y,z+4.651*sc,27,'#ffdfb3',.082*sc,sy=.106*sc,when='garden')
        else:
            twin=kind=='dongpoTwin'
            reach,high=(1.057,11.735) if twin else (2.26,9.361)
            power=(211 if twin else 276)*sc**2
            for side in ([1] if kind=='pole0' else [1,-1]):
                with at(x,y,z,az):
                    light(side*reach*sc,0,high*sc,power,'#ffe4bd',
                          (.57 if twin else .791)*sc,sy=.231*sc,when='garden')
    for x in (-24.6,-20.35,-16.10):
        light(x,-2.16,.143,14.1,'#ffeaca',.137,sy=.097,when='uplight')
