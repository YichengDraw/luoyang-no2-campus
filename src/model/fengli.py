"""Scenic infill in the existing plots beyond the school.

The north-gate photograph shows a pale high-rise corner alternating narrow
wall returns and dark, divided openings. Public aerials and Sentinel scenes
inform the general crop colours and tree lines. Individual lights, gables,
roof equipment, parked cars and strips within the fields are interpretations.
Dimensions and positions of the residential blocks come from context.py.
"""
from geom import *

def palette():
    # Relatively cool returns distinguish the concrete from the buff plaster
    # of the school. These materials are limited to the housing estate.
    for name,color,kind in (
        ('face0','89877F','plaster'),('face1','85837C','plaster'),
        ('face2','8D8678','plaster'),('cream','A19D92','plaster'),
        ('slab','858178','concrete'),('liner','394249','metal'),
        ('reveal','2A3237','plain'),('ledge','777673','concrete'),
        ('sash','555954','metal'),('roof','7C7D77','concrete'),
        ('cap','CBC5B7','concrete'),('coat','665F53','plaster'),
        ('seam','555550','metal'),('cool0','344551','glass'),
        ('cool1','435766','glass'),('cool2','5D707A','glass'),
        ('curtain','76736A','plain'),('grille','4B5152','metal'),
        ('grout','AAADA8','concrete'),('pipe','ACACA6','metal'),
    ):
        mat('ctx_apt_'+name,color,.278 if kind=='glass' else .655 if kind=='metal' else .818,
            .231 if kind=='glass' else .11 if kind=='metal' else .0,kind=kind,scale=3.1)
    for i,(color,power) in enumerate((('846D50',3.69),('74533C',2.89),('8A806B',5.05),('788387',2.81))):
        mat('ctx_room'+str(i),color,.641,.02,emit=power)
    for name,color,kind,scale in (
        ('earthline','605638','dirt',5.22),('track','907F58','dirt',8.5),
        ('stubble','817048','grass',6.33),('lowhedge','3D5128','grass',3.4),
        ('verge2','576337','grass',6.62),('weed','465631','grass',5.17),
        ('rutdark','464B4F','asphalt',2.95),('rub','4B5056','asphalt',3.67),
        ('repave','484C50','asphalt',3.58)):
        mat('ctx_'+name,color,.869,kind=kind,scale=scale)

def endwall(quads,key,levels,width,depth,sign):
    """West/east gables. A stack of inset windows, the shaded service bay
    and the concrete edge all cast their own shadows at the roof camera."""
    rng=random.Random(111071+key*199+sign)
    h=levels*3.015
    out=width/2
    def face(m,d,y,z,w,a):
        x=sign*(out+d)
        q=((x,y-w/2,z),(x,y+w/2,z),(x,y+w/2,z+a),(x,y-w/2,z+a))
        quads.setdefault('ctx_'+m,[]).append(q if sign>0 else q[::-1])
    def piece(m,d,y,z,l,w,a):
        box('ctx_apt_'+m,sign*(out+d),y,z,l,w,a)
    # Two repeated vertical openings on the end wall, plus a narrower
    # return in the stair core. The block in the gate photo keeps its
    # broader returns on the outer edge of the cantilevered balconies.
    opening=(2.94,2.55,3.36,2.67,2.89,3.39,2.39)[key]
    bays=[(-.271*depth,opening),(.206*depth,opening+.17)]
    if key not in (3,6):
        bays.insert(1,(-.048*depth,1.47 if key in (1,2) else 1.88))
    for i,(y,w) in enumerate(bays):
        small=w<2.
        d=.413 if small else (.644,.462,.794,.368,.492,.668,.542)[key]
        piece('reveal',.035,y,h*.5+1.72,.1,w,h-3.44)
        for s in (-1,1):
            piece('liner',.105,y+s*(w/2-.066),h*.5+1.72,.128,.135,h-3.44)
            piece('slab' if small else 'cream',d*.5,y+s*(w/2+.105),h*.5+1.73,d,.26,h-3.46)
        for j in range(1,levels):
            z=j*3.015+.49
            pane='apt_'+rng.choice(('cool0','cool0','cool1','cool2','cool1','curtain','reveal'))
            lit=rng.random()<(.045 if small else .117)
            if lit:pane='room'+str(rng.randrange(4))
            face(pane,.108,y,z+.176,w-.26,1.752 if small else 1.993)
            face('apt_liner',.113,y,z+1.472,w-.245,.069)
            face('apt_liner',.118,y-w*.111,z+.115,.104,2.013)
            # Protruding floor slab and irregular panels in front of it.
            lip='slab' if j%7 else 'cream'
            piece(lip,d*.5,y,z+.014,d+.114,w+.121,.208)
            if not small:
                face('apt_seam',d-.134,y,z+.212,w-.058,.54)
                face('apt_ledge',d+.026,y,z+.975,w-.03,.082)
                if rng.random()<.49:
                    side=rng.choice((-1,1))
                    face('apt_pipe',d+.082,y+side*w*.301,z+.136,w*.281,.642)
                    face('apt_grille',d+.088,y+side*w*.307,z+.227,w*.223,.458)
                elif rng.random()<.26:
                    face('apt_grille',d+.08,y-.023,z+2.139,w-.078,.458)
            else:
                face('apt_grille',.196,y,z+2.174,w-.017,.582)
        piece('cream',d*.5,y,h-.13,d+.145,w+.58,.353)
    for k in (2,levels-2):
        piece('ledge',.075,0,k*3.015+.41,.204,depth-.13,.263)
    for s in (-1,1):
        piece('cream',.125,s*(depth*.5-.439),h*.5,.35,.89,h)
        piece('seam',.041,s*(depth*.5-.973),h*.5,.116,.098,h)
    # Shallow drainpipes and a small inset louvred shaft at the flank.
    y=.382*depth
    piece('slab',.091,y,h*.5,.233,1.174,h)
    piece('pipe',.223,y-.493,h*.5,.23,.13,h)
    for j in range(2,levels):
        face('apt_grille',.217,y+.119,j*3.015+.732,.635,1.363)

def roof(key,levels,w,d):
    h=levels*3.015
    for sign in (-1,1):
        box('ctx_apt_ledge',sign*(w*.5+.026),0,h+.96,.268,d+.447,.99)
        box('ctx_apt_cap',sign*(w*.5+.026),0,h+1.483,.297,d+.6,.084)
        box('ctx_apt_pipe',sign*(w*.5-1.43),0,h+1.21,.153,d-.261,.16)
        box('ctx_apt_ledge',0,sign*(d*.5+.004),h+1.464,w+.296,.318,.154)
    # Two service housings already stand over the lift cores.
    for cx in (-w*.274,w*.274):
        for s in (-1,1):
            box('ctx_apt_liner',cx+s*1.123,-3.841,h+1.945,1.251,.095,1.265)
            box('ctx_apt_liner',cx+s*3.111,.872,h+2.13,.17,2.268,1.161)
        box('ctx_apt_pipe',cx+1.712,-.31,h+4.027,1.531,2.247,1.019)
        box('ctx_apt_grille',cx+1.712,-.31,h+4.572,1.333,2.089,.086)
    for j in range(3):
        x=-w*.369+.234*key+j*3.21
        box('ctx_apt_grille',x,d*.35,h+1.242,2.21,.284,.781,rx=-.472)
        box('ctx_apt_pipe',x,d*.379,h+1.707,2.135,.433,.376)
    for s in (-1,1):
        x=(w*.39-1.2)*s
        box('ctx_apt_pipe',x,-d*.32,h+1.811,.167,.17,2.268+key*.18)
    if key in (0,3,5):
        box('ctx_apt_pipe',-w*.21,.04,h+4.65,.22,.22,4.34)

def block_finish(key):
    # Restrict this palette to housing. The school and the village keep
    # their previous paint selection, including the brighter public halls.
    replacements={'ctx_white':'cap','ctx_sand':'face'+str((key+1)%3),
                  'ctx_cream':'face'+str(key%3),'ctx_wall':'slab','roof':'roof',
                  'lowWindow':'cool0','upWindow':'cool1'}
    for p in S['protos']['ctx_block'+str(key)]:
        if p[1] in replacements:p[1]='ctx_apt_'+replacements[p[1]]

def town_windows():
    # A few of the existing rooms overlook the fields. Reuse the exact
    # window extents of these exterior-only silhouettes.
    rng=random.Random(691314)
    for k in range(24):
        slots=S['protos']['homestead'+str(k)]
        for p in slots:
            if p[1] in ('upWindow','lowWindow') and rng.random()<.085:
                p[1]='ctx_room'+str(rng.randrange(4))

def headlands(v,typ,poly):
    """Break the straight ends of nearby crop strips with slightly raised,
    irregular banks and paired wheel tracks. Retain each parcel boundary."""
    x,y,z=v[0]
    if max(abs(x),abs(y-70))>697:return
    if max(c[2] for c in v)-min(c[2] for c in v)>.16:return
    r=random.Random(round(2317*x)+round(1347*y)+typ)
    if r.random()<.5:v=v[1:]+v[:1]
    width,depth=dist(v[0],v[1]),dist(v[0],v[-1])
    if min(width,depth)<13:return
    def point(u,t,z):
        x,y,h=lerp(lerp(v[0],v[1],u/width),lerp(v[3],v[2],u/width),t/depth)
        return (x,y,h+z)
    dry=typ in (6,7,8,11)
    for side in range(1+(r.random()<.7)):
        run=width if side==0 else depth
        def p(a,b,h):return point(a,b,h) if not side else point(b,a,h)
        n=max(3,round(run/6.2))
        grass=r.choice(('ctx_lowhedge','ctx_verge2','ctx_weed'))
        if dry and r.random()<.43:grass='ctx_stubble'
        h=r.uniform(.16,1.33);w=r.uniform(.88,2.44)
        soil=r.choice(('ctx_stubble','ctx_earthline','ctx_weed','ctx_earth'))
        for i in range(n+1):
            a=run*i/n
            edge=.136 if i==0 or i==n else 1.
            e=r.uniform(.62,1.35)*w*edge
            b=p(a,-.24,.051)
            c=p(a,e*.319,r.uniform(.56,1.19)*h*edge)
            d=p(a,e,.046)
            t=p(a,e*r.uniform(1.115,1.586),.041)
            if i:
                poly(grass,b0,b,c,c0)
                poly(grass,c0,c,d,d0)
                poly(soil,d0,d,t,t0)
            b0,c0,d0,t0=b,c,d,t
    if r.random()<.49:
        x0=width*r.uniform(.16,.87);t0=depth*.092
        shift=r.uniform(-1.83,1.41)
        for gap in (-.73,.73):
            prev=None
            for j in range(6):
                f=j*.2
                a=x0+gap+shift*f*f
                b=t0+depth*.839*f
                w=r.uniform(.088,.274)
                l,rgt=point(a-w,b,.051),point(a+w,b,.051)
                if prev:poly('ctx_earthline' if not dry else 'ctx_track',prev[0],prev[1],rgt,l)
                prev=l,rgt

def roads(primary,poly):
    """Restrict worn wheel paths, short repairs and standing traffic to the
    outer streets. The four junctions keep their own surfaces and markings."""
    part('校外 · 道路车辙和路侧停靠')
    junctions=((-147.5,-23.8),(178.6,-36.7),(-143,382.2),(237.7,410.2))
    rng=random.Random(61058)
    for k,(line,w) in enumerate(primary):
        n=(6,8,4,6)[k]
        for i,(a,b) in enumerate(zip(line,line[1:])):
            L=dist(a,b)
            az=atan2(b[1]-a[1],b[0]-a[0]);cx,sy=cos(az),sin(az)
            top=-.013+.001*i-(.005 if k>1 else 0)
            cuts=[]
            for x,y in junctions:
                t=(x-a[0])*cx+(y-a[1])*sy
                if abs((y-a[1])*cx-(x-a[0])*sy)<21:cuts.append((t-42,t+42))
            if k==0:cuts.append((-72-a[0],65-a[0]))
            def clear(start,end):
                return all(end<l or start>u for l,u in cuts)
            # Slight brightness changes in the wheel paths and an occasional
            # patch of renewed surfacing. Keep the line paint above them.
            with at(*a,top,az):
                steps=max(4,round(L/14.))
                for lane in range(n):
                    centre=(lane+.5)*w/n-w*.5
                    bias=rng.uniform(-.176,.176)
                    dark=rng.choice(('ctx_rutdark','ctx_rub','ctx_rub'))
                    for j in range(steps):
                        start=L*j/steps;end=L*(j+1)/steps
                        if not clear(start,end):continue
                        for off in (bias-.756,bias+.756):
                            v=centre+off
                            dy=.387 if lane not in (0,n-1) else .267
                            poly(dark,pt(start,v-dy,.0018),pt(end,v-dy,.0018),
                                 pt(end,v+dy,.0018),pt(start,v+dy,.0018))
                        if rng.random()<.022:
                            s=(start+end)*.5
                            e=rng.uniform(1.81,4.66)
                            poly('ctx_repave',pt(s-e,centre-1.51,.0029),pt(s+e,centre-1.53,.0029),
                                 pt(s+e,centre+1.373,.0029),pt(s-e,centre+1.372,.0029))
                for side in (-1,1):
                    edge=side*(w*.5-.609)
                    for s in lin(14.,L-14.,max(1,round(L/33.))):
                        if clear(s-2,s+2):
                            box('ctx_apt_grille',s,edge,.006,.812,.366,.012)
            # Stationary vehicles occur only in scattered kerbside groups.
            for road,segment,at_s,side,count in (
                (0,0,245,1,2),(0,0,323,1,2),(0,0,448,-1,1),
                (1,0,235,1,2),(1,1,76,-1,2),(1,1,246,-1,1),
                (2,1,97,1,3),(2,1,271,1,2),(2,1,337,-1,1),
                (3,1,135,-1,2),(3,1,310,-1,1),(3,1,363,1,1)):
                if k!=road or segment!=i:continue
                for j in range(count):
                    t=at_s+j*6.17+rng.uniform(-.247,.247)
                    if not clear(t-3,t+3):continue
                    d=(w*.5-rng.uniform(1.24,1.56))*side
                    inst('ctx_auto'+str(rng.choice((0,0,1,1,2,2,2,3,4))),
                         a[0]+cx*t-sy*d,a[1]+sy*t+cx*d,top+.006,
                         az+(pi if side>0 else 0)+rng.uniform(-.024,.022),scale=rng.uniform(.932,1.086))

def frontage(x):
    """Reduce the unbroken bright strip along the north side of the estate."""
    r=random.Random(11871+x)
    box(r.choice(('ctx_apt_ledge','ctx_apt_roof','ctx_tile')),0,0,7.106,28.87,9.77,.095)
    for s in (-1,1):
        box('ctx_apt_ledge',14.45*s,0,7.247,.236,10.07,.42)
        box('ctx_apt_ledge',0,s*4.97,7.247,29.04,.248,.42)
        for z in (1.982,5.26):
            box('ctx_apt_cool0',s*14.419,-.268,z,.111,7.48,2.12)
            for y in (-3.,-.62,2.73):
                box('ctx_apt_grout',s*14.514,y,z,.142,.277,2.34)
    for i in range(r.randrange(2,6)):
        a=(i-2)*5.038+r.uniform(-.52,.84)
        b=r.choice((-2.852,2.717))
        box('ctx_apt_pipe',a,b,7.588,2.058,1.337,.968)
        box('ctx_apt_grille',a,b,8.104,1.77,1.092,.126)
    for j in range(6):
        a=(j-2.5)*4.69
        box('ctx_apt_cool0',a,4.941,5.184,3.16,.147,1.69)
        box('ctx_apt_coat',a,4.954,1.454,3.38,.122,2.93)
        box('ctx_apt_ledge',a,5.169,3.04,3.623,.673,.232)
        box('ctx_apt_ledge',a,-5.109,4.129,4.34,.467,.291)

def walkup(typ,w,h,levels):
    """Small village silhouettes seen between the ridge and the farm belt."""
    r=random.Random(9931+typ)
    for side in (-1,1):
        x=side*(w*.5+.046)
        for floor in range(levels):
            z=1.8+floor*3.19
            for y in (-2.29,1.99):
                m='ctx_room1' if r.random()<.129 else 'ctx_apt_cool1'
                box(m,x,y,z,.127,1.84,1.775)
                box('ctx_apt_cream',x+side*.163,y,z-.975,.486,2.083,.189)
            box('ctx_apt_ledge',x+side*.081,0,z+1.252,.278,11.3,.197)
        box('ctx_apt_seam',x,3.646,h*.5,.216,.212,h)
        box('ctx_apt_coat',0,side*5.682,h+.843,w+.06,.229,.525)
    for j in range(round(w*.167)):
        x=(j+.50)*4.-w*.429
        box('ctx_apt_liner',x,-2.268,h+1.104,2.163,1.374,.133,rx=.41)
        box('ctx_apt_pipe',x,-1.524,h+1.484,2.133,.383,.419)
    if typ==2:
        box('ctx_ash',w*.24,1.937,h+1.53,3.73,4.28,2.056)
        box('ctx_apt_ledge',w*.24,1.937,h+2.62,4.228,4.848,.269)

def orchard_edge(ground,ribbon,crown):
    """Join the two existing walkups to the village. Keep the farm in front
    of them, and stay inside the low-rise belt south of Yiluo West Road."""
    part('校外 · 田边院落与入村小道')
    r=random.Random(782)
    ribbon([(-169.,681.3),(-171.2,645.),(-220.5,632.1),(-261.,620.),(-313.,629.7),(-362.,644.)],
           3.62,'ctx_rut',.124)
    ribbon([(-263.4,619.),(-268.6,651.),(-268.7,678.6)],3.97,'ctx_alleys',.137)
    for x,y in ((-245,635),(-201,647)):
        with at(x,y,ground(x,y)+.177,.042):
            box('ctx_alleys',0,3.,-.08,36.,30.88,.156)
            for c in (-1,1):
                box('ctx_ash',c*17.84,3.,.77,.276,30.63,1.59)
                box('ctx_ash',c*10.23,-12.32,.82,15.12,.239,1.67)
                box('ctx_apt_ledge',c*2.53,-12.33,1.111,.569,.461,2.28)
            box('ctx_ash',0,18.376,.828,35.89,.27,1.71)
            box('ctx_ash',-8.54,13.,1.76,15.,7.79,3.62)
            box('ctx_zinc',-8.54,13.,3.651,15.58,8.21,.232,rx=.061)
            box('ctx_apt_reveal',-8.54,9.08,1.9,12.7,.17,1.32)
        for i in range(16):
            a=x+r.uniform(-14.9,15.2)
            b=y+17.+r.uniform(-4.64,3.587)
            if a<x-.7:b+=6.13
            h=r.uniform(3.984,11.664)
            crown(a,b,h,h*r.uniform(.241,.451),r.randrange(5),base=1.035)
    for i in range(27):
        x=-328.+i*5.96+r.uniform(-2.1,2.1)
        if -274<x<-262:continue
        y=608.+(x+330)*.094+r.uniform(-2,1.98)
        h=r.uniform(1.32,5.74)
        crown(x,y,h,r.uniform(.89,2.67),r.randrange(5),base=.284)
