"""The two wings appear in the 2025 ceremony and the 2026 festival rehearsal.

The wooden strip pattern, split red drapes, black panels and silver channels
follow the photographs. The actual grid, mounts and battens are estimated.
The festival's temporary front truss and carpet are NOT at the graduation.
"""
from geom import *


def platform():
    # Preserve the exact playing surface and collision height of the original.
    # The five groups of coplanar maple boards share one tightly fitted bed.
    box('collision',46.36,247.61,.60,25.35,5.624,.84,solid=True)
    box('gm_parquet',46.36,247.61,.596,25.35,5.624,.832,bevel=.007)
    mat('gmGEnd','A57750',.443,.015,kind='wood',scale=1.42)
    tones=('C99F74','D1A67A','CCA276','C49B71','CBA176')
    for i,c in enumerate(tones):mat('gmGDeck'+str(i),c,.412+i*.013,.017,kind='wood',scale=1.38+i*.075)
    # The edge strips turn around the corners and cover the exposed end grain.
    for x in (33.746,58.974):
        box('gmGEnd',x,247.61,1.012,.122,5.624,.016,bevel=.003,detail=1)
    for y in (244.838,250.382):
        box('gmGEnd',46.36,y,1.012,25.106,.080,.016,bevel=.0025,detail=1)
    # Use local random state, leaving props and the other rooms unchanged.
    rand=random.Random(20260429)
    groups=[([],[]) for _ in tones]
    a,b=33.807,58.913
    count=56
    for row in range(count):
        y0=244.878+5.464*row/count+.00033
        y1=244.878+5.464*(row+1)/count-.00033
        start=a
        while start<b-.0005:
            end=start+rand.uniform(.94,1.56) if start>a else a+.369+.941*((row*.567+rand.uniform(-.09,.094))%1)
            if end>b-.473:end=b
            vs,fs=groups[rand.randrange(len(groups))]
            x0,x1=start+.00027,end-.00027
            k=len(vs)
            vs.extend([(x0,y0,1.02),(x1,y0,1.02),(x1,y1,1.02),(x0,y1,1.02)])
            fs.append((k,k+1,k+2,k+3))
            start=end
    for i,(vs,fs) in enumerate(groups):mesh('gmGDeck'+str(i),vs,fs,detail=1)


def _screen_support():
    # The central LED modules are visible from backstage. The bottom transverse
    # beam, plinth and mount share the outline of the main display in plan.
    box('gmGDark',46.36,248.403,1.454,16.305,.18,.868,solid=True,bevel=.005,detail=1)
    box('gmPFlat',46.36,248.298,1.131,16.318,.041,.22,detail=1)
    box('gmGAlloy',46.36,248.3,1.837,16.321,.05,.085,bevel=.003,detail=1)
    for j in range(21):
        x=38.2+j*.816
        box('gmGEdge',x,248.503,5.691,.016,.018,7.599,detail=2)
        if j%5==0:
            box('gmGDark',x,248.529,5.273,.065,.072,8.5,detail=1)
            box('gmGAlloy',x,248.568,5.293,.023,.014,8.413,detail=2)
            box('gmGAlloy',x,248.522,1.038,.17,.14,.036,bevel=.004,detail=2)
    for i in range(11):
        z=1.88+.762*i
        box('gmGEdge',46.36,248.506,z,16.278,.022,.017,detail=2)
    # The lower rows have shallow handles, twist locks and linked connectors.
    with proto('gmGJoin'):
        box('gm_sound',0,.0,.0,.185,.025,.05,bevel=.005,detail=2)
        box('gmGAlloy',0,.014,.005,.13,.006,.018,detail=2)
        for s in (-1,1):
            cyl('gmPChrome',s*.069,.014,.0,.007,.008,8,rx=pi/2,detail=3)
        box('gmGEdge',0,0,.259,.183,.025,.128,bevel=.006,detail=2)
        for j in (-1,1):
            cyl('gmGAlloy',.052*j,.023,.26,.024,.034,12,rx=pi/2,detail=3)
            cyl('gm_sound',.052*j,.039,.26,.012,.013,8,rx=pi/2,detail=3)
        path('gmPBraid',[(-.052,.047,.26),(-.05,.055,.218),(-.028,.056,.186),
                       (.018,.054,.181),(.047,.051,.201),(.052,.047,.26)],.0055,6,detail=3)
    for i in range(20):
        x=38.608+i*.816
        for j in range(2):
            inst('gmGJoin',x,248.507,1.979+j*.762,detail=2)
    # Steel crossbar, hangers and hoist pick-ups come up to the roof chord.
    box('gmGDark',46.36,248.433,9.569,16.382,.21,.14,detail=1)
    for i in range(5):
        x=38.27+4.045*i
        for s in (-1,1):
            rod('gmGAlloy',(x+s*.062,248.413,9.622),(x,248.942,13.565),.016,8,detail=1)
        box('gmGEdge',x,248.417,9.618,.192,.124,.147,bevel=.008,detail=2)


def _valance():
    # Matte side flats, red split curtains and silver battens in the 2026
    # rehearsal view. Keep both stair landings and the rear crossing open.
    for s in (-1,1):
        mid=46.36+s*10.31
        x=46.36+s*10.411
        box('gmGDark',x,249.305,6.853,4.40,.119,11.666,solid=True,detail=1)
        for z in (3.352,4.81,9.463):
            box('gmGAlloy',x,249.214,z,4.383,.081,.063,detail=1)
        for j in range(5):
            box('gmGJoint',x+.866*(j-2),249.237,6.848,.015,.027,11.65,detail=2)
        for dx in (-.791,1.209):
            u=x+s*dx
            # A narrow return of the red cloth can be seen within the wing.
            n=28
            verts=[]
            for j in range(n+1):
                t=j/n
                for h in (0,.17,.67,1):
                    verts.append((u+(t-.5)*(.28+.165*h),249.064+(.022+h*.014)*sin(t*7*pi),
                                12.748-h*(11.695+.013*cos(t*2*pi))))
            mesh('gm_curtain',verts,[(4*k+j,4*k+j+1,4*k+j+5,4*k+j+4)
                for k in range(n) for j in range(3)],smooth=True,detail=1)
        # Exposed channel just inside the front drape, with two lipped edges.
        u=mid-s*2.087
        box('gmGZinc',u,247.573,6.923,.115,.073,11.778,detail=1)
        for dx in (-.05,.05):box('gmGAlloy',u+dx,247.526,6.921,.015,.032,11.767,detail=2)
        for z in lin(1.184,5.133,9):
            box('gmGJoint',u,247.532,z,.078,.008,.068,bevel=.003,detail=2)
            for dx in (-.026,.026):cyl('gmPChrome',u+dx,247.525,z,.008,.011,8,rx=pi/2,detail=3)
        # Additional thin uprights between the drape and the dark screen surround.
        for dx in (-.061,.000):
            u=mid-s*(2.096+dx)
            box('gmGZinc',u,247.846+dx,6.812,.048,.044,8.124,detail=1)
        for y,w in ((247.478,4.376),(249.067,4.399)):
            rod('gmGAlloy',(mid-w*.5,y,12.834),(mid+w*.5,y,12.834),.043,12,detail=1)
            for dx in (-1.904,0,1.904):
                rod('gmGEdge',(mid+dx,y,12.811),(mid+dx,248.98,13.553),.026,8,detail=1)
            if y<248:
                for u in lin(mid-2.027,mid+2.027,22):
                    box('gmGEdge',u,y,12.796,.045,.044,.135,detail=2)
    # The dark return outside the left red drape and its high-level conduit
    # are also visible to the left of the lectern in the 2025 close-up.
    box('gmGJoint',30.393,250.403,6.207,6.541,.076,12.042,solid=True,detail=1)
    for z in (2.763,3.421):
        box('gmGDark',30.393,250.315,z,6.541,.135,.189,detail=1)
    for x in (28.172,30.342,32.527):
        box('gmGEdge',x,250.368,6.238,.041,.035,11.98,detail=2)


def wings():
    mat('gmGJoint','282932',.69,.03,kind='panel',scale=1.04)
    mat('gmGDark','16151B',.75,.024,kind='textile',scale=.61)
    mat('gmGAlloy','3F4045',.40,.64,kind='steel',scale=.44)
    mat('gmGEdge','111217',.415,.238,kind='metal',scale=.24)
    mat('gmGZinc','9D9D98',.35,.73,kind='steel',scale=.39)
    _screen_support()
    _valance()

