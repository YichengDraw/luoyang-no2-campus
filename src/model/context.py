"""The landscape *outside* the campus, in the north gate coordinate frame.

The four roads around the site come from garden.border. The distant land use
here is interpreted from the two public Sentinel-2 true colour scenes and the
school's published oblique photographs listed in research/plan/context.md.
All buildings outside the school are scenic massing, without interiors.
"""
from geom import *
from math import tau
import fengli
from pathlib import Path

R = random.Random(14673)
u, pick, chance = R.uniform, R.choice, R.random
SITE = json.loads(Path(__file__).with_name('site.json').read_text())['boundary']

# Paired colours for the crop and the furrow. The spacing of the strips and the
# field boundaries do most of the visual work at grazing angles from a roof.
CROPS = (
    ('486136','394F30'), ('5B7137','4F652F'), ('748242','5C7038'),
    ('87914F','7D8748'), ('727F38','6B7836'), ('53663B','4E5D37'),
    ('8D8450','817746'), ('80774B','776E45'), ('917555','866A4D'),
    ('3D5B30','304D27'), ('5B7543','466332'), ('797537','656335'),
)
LEAVES = ('2A4228','324829','3B562A','455E2E','516833','5C7136')
_GREEN = (0,0,1,1,2,3,4,5,9,9,10)
_DRY = (0,1,2,3,5,6,6,7,7,8,11)
_sheets = {}
_crowns = {}
_tree_count = 0
C = random.Random(59112)

def palette():
    for i,pair in enumerate(CROPS):
        for j,value in enumerate(pair):
            mat('ctx_f%d_%d'%(i,j),value,.90,kind='grass' if i not in (6,7,8) else 'dirt',scale=6.+i*.32)
    for i,value in enumerate(LEAVES):
        mat('ctx_leaf'+str(i),value,.87,kind='grass',scale=2.1)
    for name,value,kind,rep in (
        ('loam','756948','dirt',4.1),('rut','A6936F','dirt',3.5),('grass','687341','grass',6.7),
        ('verge','53643E','grass',2.6),('ditch','3E4F33','grass',2.35),('earth','867659','dirt',6.7),
        ('gutter','75776E','concrete',3.0),('alleys','9A9587','concrete',3.6),('shoulder','898577','paving',2.65),
        ('rural','686961','asphalt',4.1),('wall','ADA699','concrete',2.4),
        ('sand','CBC4B4','plaster',3.5),('white','D9D6CC','plaster',3.8),('ash','A79E90','plaster',2.5),
        ('band','786F65','concrete',2.4),('brick','99735D','concrete',1.3),
        ('cloud','88989D','metal',3.4),('tile','696861','concrete',2.1),('oxide','86594D','metal',2.4),
        ('zinc','7D8E98','metal',2.7),('blue','4C759A','metal',2.8),('dark','444B4B','metal',1.5),
        ('reveal','3D454A','concrete',2.8),('rail','8A9192','metal',1.4),
        ('cut','9A7956','dirt',4.2),('subsoil','A68D64','dirt',5.4),
        ('recess','101820','concrete',3.6),('deck','172026','concrete',3.8),
        ('soffit','283437','concrete',2.3),('balcony','525D60','metal',2.6),
        ('cream','BEB8AA','plaster',3.2),('sill','958A79','concrete',2.7),
        ('sienna','A37743','metal',1.96),('boom','D1A561','metal',2.02),
    ):
        mat('ctx_'+name,value,.72 if kind=='metal' else .87,.16 if kind=='metal' else 0,kind=kind,scale=rep)

def poly(m,*points):
    """Combine adjacent ribbons and crop rows by material, not by object."""
    v,f=_sheets.setdefault(m,([],[]))
    n=len(v)
    if (points[1][0]-points[0][0])*(points[2][1]-points[0][1]) < (points[2][0]-points[0][0])*(points[1][1]-points[0][1]):
        points=points[::-1]
    f.append(tuple(range(n,n+len(points))))
    v.extend((round(x,3),round(y,3),round(z,4)) for x,y,z in points)

def finish_sheets():
    for m,(v,f) in _sheets.items(): mesh(m,v,f)
    _sheets.clear()

def crown(x,y,h,r,leaf,base=.0,floor=None):
    """An irregular three-ring canopy for the distant tree lines. Several
    thousand crowns share a handful of meshes and add no actor instances."""
    z=ground(x,y) if floor is None else floor
    v,f=_crowns.setdefault('ctx_leaf'+str(leaf),([],[]))
    off=len(v);n=5;angle=C.uniform(0,tau)
    dx=C.uniform(-.28,.28)*r;dy=C.uniform(-.28,.28)*r
    stretch=C.uniform(.76,1.29)
    v.append((x,y,z+base))
    for j,(hh,rr) in enumerate(((.24,.77),(.55,1.),(.827,.69))):
        for i in range(n):
            a=angle+(i+j*.37+C.uniform(-.128,.128))*tau/n
            d=r*rr*C.uniform(.78,1.21)
            v.append((x+dx*hh+cos(a)*d,y+dy*hh+sin(a)*d*stretch,z+base+(h-base)*(hh+C.uniform(-.086,.086))))
            k=off+1+j*n+i
            l=off+1+j*n+(i+1)%n
            if j==0:f.append((off,l,k))
            else:f.append((k-n,l-n,l,k))
            if j==2:f.append((k,l,off+1+n*3))
    v.append((x+dx,y+dy,z+h))
    if base>.37:
        v,f=_crowns.setdefault('bark',([],[]))
        o=len(v);rad=min(.205,h*.023)
        for dz in (-.22,base+.31*h):
            for i in range(3):
                a=i*tau/3
                v.append((x+rad*cos(a),y+rad*sin(a),z+dz))
        for i in range(3):
            a=o+i;b=o+(i+1)%3
            f.append((a,b,b+3,a+3))

def finish_crowns():
    for m,(v,f) in _crowns.items():
        if f:mesh(m,v,f,smooth=True)
    _crowns.clear()

# Mapzen Terrain Tiles / Terrarium z12, 3326/1628. Samples at 200 m intervals
# relative to the level at (0,180), rounded to metres. Rows run from +Y to -Y.
HEIGHTS = (
    (18,8,8,15,13,11,13,13,13,11,9),
    (4,4,7,8,9,8,8,10,8,9,5),
    (3,3,6,6,4,5,5,8,6,9,7),
    (2,2,2,2,2,4,5,4,4,6,7),
    (-3,0,2,6,2,-1,4,3,4,4,9),
    (-5,0,4,5,0,1,1,2,3,8,7),
    (-3,-2,1,1,2,0,1,1,1,5,3),
    (-7,-5,-1,1,0,2,1,-1,1,2,4),
    (-7,-6,-4,-5,-1,3,0,-1,0,1,3),
    (-5,-6,-6,-3,-4,-1,1,-2,-1,0,0),
    (-9,-8,-6,-5,-5,-4,-3,-7,-2,-1,0))

def _apron(x,y):
    # Smooth the transition to the four existing city roads in garden.py.
    t=max(0.,min(1.,max((abs(x)-580)/360,(-y-515)/315,(y-703)/258)))
    if not t:return -.24
    s=max(0.,min(10.,5+x/200))
    v=max(0.,min(10.,5-y/200))
    i=min(9,int(s));j=min(9,int(v));fx=s-i;fy=v-j
    near=HEIGHTS[j][i]*(1-fx)+HEIGHTS[j][i+1]*fx
    far=HEIGHTS[j+1][i]*(1-fx)+HEIGHTS[j+1][i+1]*fx
    return -.24+t*t*(3.-2.*t)*(near*(1-fy)+far*fy)

# garden.far_fields represents the visible relief of 28.4 km in 2.58 km of
# radial mesh. Sample its own triangles, including the lowered inner skirt.
# The farm apron in earth() remains the other visible surface.
def _radial_mesh():
    import struct,zlib
    data=zlib.decompress(Path(__file__).with_name('relief.bin').read_bytes())
    rows,n,r0,r1=struct.unpack_from('<HHff',data)
    h=list(struct.unpack_from('<%dh'%(rows*n),data,12))
    h[:n]=[-1400]*n
    return h,n,r0,r1,(r1-r0)/(rows-1)

_Z,_N,_R0,_R1,_DR=_radial_mesh()

def ground(x,y):
    # Match the bilinear base only on the rectangular apron. Its outer edge
    # falls away to -17 m while the polar mesh continues to the horizon.
    k=max(abs(x)/1260,-y/1140,y/1380)
    if k<=1: near=_apron(x,y)-.04
    elif k<=2: near=(_apron(x/k,y/k)-.04)*(2.-k)-17.*(k-1.)
    else: near=-100.
    r=hypot(x,y)
    if r<=_R0:return near+.04
    sector=(atan2(y,x)%tau)*_N/tau
    j=int(sector)%_N
    # Barycentric weights in a fan cell. The web mesh uses the inner-left
    # to outer-right diagonal. Split there to keep rows of trees grounded.
    a=(sector-j)*tau/_N
    along=r*sin(a)/sin(tau/_N)
    total=along+r*sin(tau/_N-a)/sin(tau/_N)
    i=min(len(_Z)//_N-2,max(0,int((total-_R0)/_DR)))
    r0=_R0+i*_DR
    t=max(0.,min(1.,(total-r0)/_DR))
    lo=i*_N+j;hi=i*_N+(j+1)%_N
    u=along/(r0+_DR)
    if u<=t:
        z=_Z[lo]*(1-t)+_Z[lo+_N]*(t-u)+_Z[hi+_N]*u
    else:
        v=(along-(r0+_DR)*t)/r0
        z=_Z[lo]*(1-t-v)+_Z[hi]*v+_Z[hi+_N]*t
    return max(near,z*.01)+.04

def xyz(p,dz=0.):
    return p[0],p[1],ground(*p)+dz


def earth():
    # Retain the farm apron below the relief. Ground samples for roads,
    # orchards and buildings follow whichever of the two surfaces is higher.
    def xyz(p,dz):return (*p,_apron(*p)+dz)
    # Join the fence to a level rectangular collar. Split both outlines at
    # the same rays, including the re-entrant corner beside the pitch.
    piv=(22,172)
    outer=[(-540,-480),(-540,660),(540,660),(540,-480)]
    def scale_on_ray(a,loop):
        dx,dy=vec(piv,a)
        for i,u0 in enumerate(loop):
            du,dv=vec(u0,loop[(i+1)%len(loop)])
            den=dx*dv-dy*du
            if abs(den)<1e-9:continue
            x,y=vec(piv,u0)
            t=(x*dv-y*du)/den
            q=(x*dy-y*dx)/den
            if t>0 and -1e-7<=q<=1.0000001:return lerp(piv,a,t)
        raise ValueError('unpaired collar vertex')
    pairs=[(p,scale_on_ray(p,outer)) for p in SITE]+[(scale_on_ray(p,SITE),p) for p in outer]
    pairs.sort(key=lambda pair:atan2(pair[0][1]-piv[1],pair[0][0]-piv[0]))
    for i,(a,b) in enumerate(pairs):
        c,d=pairs[(i+1)%len(pairs)]
        poly('ctx_grass',(*a,-.28),(*b,-.28),(*d,-.28),(*c,-.28))
    # Outer inclined fields cover the entire horizon. Their inner edge lies
    # well beyond all four on-site gates, roads and sports facilities.
    for j in range(-19,23):
        for i in range(-21,21):
            x,y=i*60,j*60
            if -540<=x<540 and -480<=y<660: continue
            v=((x,y),(x+60,y),(x+60,y+60),(x,y+60))
            poly('ctx_grass',*(xyz(p,-.04) for p in v))
    rim=[(-1260,-1140),(-1260,1380),(1260,1380),(1260,-1140)]
    for i,a in enumerate(rim):
        b=rim[(i+1)%4]
        for j in range(42):
            p=lerp(a,b,j/42);q=lerp(a,b,(j+1)/42)
            poly('ctx_grass',xyz(p,-.04),xyz(q,-.04),(q[0]*2,q[1]*2,-17.),(p[0]*2,p[1]*2,-17.))
    finish_sheets()

def P(q,s,t):
    return lerp(lerp(q[0],q[1],s),lerp(q[3],q[2],s),t)

def field(q,cols,rows,bands=_GREEN,ridges=0,bias=0):
    """Bilinear parcel grid. Adjacent parcels share the same drainage lines."""
    across=(dist(q[0],q[1])+dist(q[3],q[2]))*.5
    down=(dist(q[0],q[3])+dist(q[1],q[2]))*.5
    def boundary(n):
        return [0]+[(i+u(-.23,.23))/n for i in range(1,n)]+[1]
    U,V=boundary(cols),boundary(rows)
    for j in range(rows):
        for i in range(cols):
            dx=(1.6 if i%4==0 else .58)/across
            dy=(1.47 if j%3==0 else .64)/down
            q0=[P(q,s,t) for s,t in [(U[i]+dx,V[j]+dy),(U[i+1]-dx,V[j]+dy),
                                       (U[i+1]-dx,V[j+1]-dy),(U[i]+dx,V[j+1]-dy)]]
            typ=pick(bands)
            matl='ctx_f%d_'%typ
            elev=u(.019,.058)
            v=[xyz(p,elev) for p in q0]
            poly(matl+'0',*v)
            fengli.headlands(v,typ,poly)
            # Muted diagonal headlands, ditches and a few tractor tracks.
            if i%3!=1 or j%2==0:
                edge=pick(['ctx_verge','ctx_loam','ctx_ditch','ctx_verge','ctx_earth'])
                poly(edge,v[0],v[1],xyz(P(q0,1,-.65/max(5,dist(q0[1],q0[2]))),elev),
                     xyz(P(q0,0,-.65/max(5,dist(q0[0],q0[3]))),elev))
            if ridges<=0: continue
            if (chance()<.24) ^ bool(bias): v=v[1:]+v[:1]
            width=(dist(v[0],v[1])+dist(v[2],v[3]))*.5
            spacing=ridges*u(.86,1.17)
            n=max(2,round(width/spacing))
            density=u(.25,.47)
            def strip(s,t):
                x,y,z=P(v,s,t)
                return (x,y,z+.031)
            for k in range(n):
                s=(k+.26)/n; e=s+density/n
                if k==n//2 and chance()<.20:
                    poly('ctx_loam',strip(s,0),strip(e,0),strip(e,1),strip(s,1))
                else:
                    b=u(.015,.041)
                    poly(matl+'1',strip(s,b),strip(e,b),strip(e,1-b),strip(s,1-b))
    if cols>=4:
        for i in range(4,cols,4):
            a,b=P(q,U[i],0),P(q,U[i],1)
            ribbon([a,b],1.46,'ctx_rut',.075)

def ribbon(points,width,m='ctx_rural',z=.15,side=0.,step=30):
    """Road or planting ribbon with mitered joints and a constant crossfall."""
    normal=[]
    for a,b in zip(points,points[1:]):
        length=dist(a,b)
        normal.append(((a[1]-b[1])/length,(b[0]-a[0])/length))
    joints=[normal[0]]
    for a,b in zip(normal,normal[1:]):
        k=1/(1+a[0]*b[0]+a[1]*b[1])
        joints.append(((a[0]+b[0])*k,(a[1]+b[1])*k))
    joints.append(normal[-1])
    def edge(i,w):
        return add(points[i],(joints[i][0]*w,joints[i][1]*w))
    for i in range(len(points)-1):
        a,b=edge(i,side-width*.5),edge(i,side+width*.5)
        c,d=edge(i+1,side-width*.5),edge(i+1,side+width*.5)
        n=max(1,ceil(dist(points[i],points[i+1])/step))
        l,r=xyz(a,z),xyz(b,z)
        for j in range(1,n+1):
            q,s=xyz(lerp(a,c,j/n),z),xyz(lerp(b,d,j/n),z)
            poly(m,l,q,s,r);l,r=q,s

def cropland():
    part('校外 · 丰北路田埂和苗圃')
    # North of the photographed entrance. Large plots split by field roads.
    field([(-128,-306),(127,-306),(146,-65),(-126,-49)],5,3,(0,1,2,3,4,5,6,7,9,10),2.04)
    field([(-452,-308),(-173,-307),(-168,-50),(-435,-52)],5,3,_GREEN,3.21,1)
    field([(-698,-512),(-458,-502),(-450,-54),(-706,-87)],4,6,_DRY,4.33)
    field([(-443,-502),(149,-511),(128,-319),(-445,-318)],9,3,_DRY,4.90)
    field([(-370,-972),(139,-977),(154,-539),(-383,-524)],9,6,_DRY)
    field([(-711,-962),(-398,-965),(-392,-841),(-712,-844)],6,2,_GREEN)
    # Cultivated land, as seen looking over the track in the opening-day photo.
    field([(215,-13),(462,-37),(428,139),(238,146)],6,2,(0,0,1,2,3,4,5,5,6,7,11),2.12,1)
    field([(240,156),(441,149),(573,349),(262,371)],6,3,(0,1,3,4,5,7,9,10),2.87)
    field([(467,-16),(509,-38),(664,280),(560,267)],3,3,_DRY,3.24)
    field([(210,-449),(294,-333),(340,-202),(185,-237)],3,4,_GREEN,2.75)
    field([(506,-471),(744,-634),(687,-113),(561,-88)],4,5,_GREEN,3.68)
    field([(748,-951),(936,-942),(957,-665),(768,-641)],5,4,_DRY)
    field([(584,-48),(757,-58),(803,297),(659,320)],5,4,_GREEN,4.92)
    field([(813,25),(1068,-104),(1145,229),(852,277)],5,4,_GREEN)
    # Across Yiluo West Road: near green strip, rural lane and the village rim.
    field([(-679,388),(-166,416),(-162,491),(-693,472)],9,1,_DRY,3.58)
    field([(-118,423),(200,447),(239,500),(-117,493)],7,1,_DRY,2.95)
    field([(284,451),(556,465),(679,505),(306,501)],6,1,_GREEN,4.18)
    field([(-668,508),(-184,524),(-182,653),(-678,688)],8,2,_GREEN,4.19)
    field([(-114,530),(272,537),(319,679),(-79,704)],7,2,_GREEN,3.79)
    field([(469,535),(776,536),(924,748),(564,728)],5,3,_DRY,4.64)
    field([(835,482),(1070,376),(1178,638),(913,719)],4,4,_GREEN)
    field([(-1052,-680),(-789,-728),(-784,535),(-1054,432)],4,16,_DRY)
    field([(-653,2),(-478,9),(-484,307),(-677,285)],3,5,_DRY,4.38)
    finish_sheets()

def cut_bank():
    """The two loess benches behind the bleachers in field.jpg. Match the
    top of the cut, preserve the farm road between the two banks, and root
    patches of scrub on the local slope rather than a horizontal plane."""
    part('校外 · 东坡路外低土坡')
    for name,c in (('loess','84603F'),('bed','795838'),('dry','957552'),
                   ('clod','61472F'),('weed','55562A'),('stem','424121')):
        mat('ctx_soil_'+name,c,.97,kind='dirt',scale=2.56)
    rng=random.Random(7057)
    rnd=rng.uniform
    # Preserve the surveyed skyline. Vary the gradient and erosion fans
    # below it with slope aspect, then share the normals across the cut.
    profile=((1.,-.038),(.97,.068),(.913,.132),(.862,.201),(.831,.263),
             (.798,.332),(.754,.410),(.726,.524),(.681,.654),(.643,.738),
             (.610,.809),(.576,.915),(.522,.971),(.446,.989),(.27,.99),(.083,.988))
    for ox,oy,rx,ry,h,angle in [
            (319.4,181.3,60.5,24.5,9.88,-.035),
            (366.2,111.6,65.9,23.9,10.34,.012)]:
        n=90;rows=[]
        phase=rnd(.0,tau)
        for k,(rr,hh) in enumerate(profile):
            row=[]
            for j in range(n):
                a=j*tau/n
                rim=1.+.033*sin(6*a+phase)+.025*cos(11*a-.33*phase)+.018*sin(21*a+phase)
                r=rr*rim*(1.+.006*cos(3*a+k*.32)+rnd(-.006,.006))
                f=max(0.,1.-abs(hh-.49)/.485)
                channel=sin(11*a+phase+.76*hh)+.7*cos(17*a+3*hh)+.55*sin(29*a-1.7*hh)
                r+=f*(.0145*channel+.012*sin(5*a-1.1*hh))
                # A long flattened bench along the foot of the bluff.
                x=rx*r*math.copysign(abs(cos(a))**.73,cos(a))
                y=ry*r*math.copysign(abs(sin(a))**.80,sin(a))
                slope=.029*sin(5*a+phase)+.013*sin(12*a+.82*phase)+.009*cos(21*a)
                z=h*(hh+rr*slope+f*(.028*channel+.035*sin(7*a+hh))+rnd(-.008,.008))-.24
                row.append((ox+x*cos(angle)-y*sin(angle),oy+x*sin(angle)+y*cos(angle),z))
            rows.append(row)
        F=[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
        faces=[tuple(v+n*k for v in f) for k in range(len(rows)-1) for f in F]
        mesh('ctx_soil_loess',[p for row in rows for p in row],faces,smooth=True)
        for k,(q,r) in enumerate(zip(rows,rows[1:])):
            V=q+r
            for i,(a,b,c,d) in enumerate(F):
                def on(u,v,above=0.):
                    # Interpolate on the exact triangles, not a free-floating
                    # shrub bed. u follows a contour, v points uphill.
                    if u>=v:weights=(1.-u,u-v,v,0.)
                    else:weights=(1.-v,0.,u,v-u)
                    p=[sum(w*V[j][s] for w,j in zip(weights,(a,b,c,d))) for s in range(3)]
                    return p[0],p[1],p[2]+above
                if k in (3,6,7,8,10,11) and rng.random()<.58:
                    u=rnd(.06,.78);v=rnd(.03,.33);drift=rnd(-.042,.088)
                    span=rnd(.042,.254)
                    poly('ctx_soil_'+rng.choice(('bed','clod','dry')),
                         on(u,v,.034),on(min(.975,u+span),v,.045),
                         on(min(.98,u+span*.56+drift),.91,.029),on(u+drift,.86,.034))
                patches=.20+.16*cos(.415*i-.518*k)+.09*sin(.825*i+.26*k)
                if k not in (1,2,4,5,9,10,12,13) or rng.random()>patches:continue
                u=rnd(.11,.65);v=rnd(.16,.66)
                # Closely cropped scrub with a dark patch at its foot.
                side=rnd(.13,.31)
                poly('ctx_soil_weed',on(u-.03,v-.09,.051),on(u+side,v-.08,.043),
                     on(u+side-.033,v+.166,.042),on(u+.041,v+.18,.057))
                for _ in range(rng.choice((2,3,4))):
                    t=rnd(.02,side-.02)
                    base=on(u+t,v+rnd(-.075,.12),-.073)
                    h0=rnd(.17,.59)
                    width=rnd(.13,.35);lx=rnd(-.12,.22)
                    cap=(base[0]+lx,base[1]+.047,base[2]+h0)
                    # Tiny foliage tufts seen obliquely across the field.
                    v0=[add(base,(width*cos(tau*j/4),width*sin(tau*j/4),-.06)) for j in range(4)]
                    name=rng.choice(('ctx_soil_stem','ctx_soil_weed','ctx_leaf1','ctx_leaf2'))
                    for j in range(4):poly(name,v0[j],v0[(j+1)%4],cap)
        for j in range(n):
            poly('ctx_soil_loess',rows[-1][j],rows[-1][(j+1)%n],(ox,oy,h-.23))
    finish_sheets()
    # Slender lattice silhouette to the left of the crest. Orientation,
    # dimensions and position are fitted to the field photo only.
    with at(516.0,154.94,ground(516.,154.94),-.21):
        profile=((0.,2.74),(5.4,2.13),(10.,1.41),(14.44,.85),
                 (17.27,.67),(19.82,.60),(22.21,.52),(24.31,.21))
        def node(i,j):
            z,w=profile[i]
            return ((1,-1,-1,1)[j%4]*w,(1,1,-1,-1)[j%4]*w,z)
        for i in range(len(profile)-1):
            for j in range(4):
                beam('ctx_dark',node(i,j),node(i+1,j),.123)
                beam('ctx_rail',node(i+1,j),node(i+1,j+1),.089)
                beam('ctx_dark',node(i,j),node(i+1,j+1),.071)
                beam('ctx_rail',node(i,j+1),node(i+1,j),.067)
        for z,w in ((17.27,6.12),(19.82,4.92),(22.21,3.68)):
            beam('ctx_dark',(0,-w,z),(0,w,z),.162)
            for side in (-1,1):
                tip=(0,w*side,z)
                beam('ctx_dark',(0,0,z+1.05),tip,.115)
                beam('ctx_rail',(0,w*side*.5,z+.52),(0,w*side*.5,z),.085)
                cyl('ctx_reveal',0,w*side*.97,z-.514,.112,.92,6)


# Known road ends match garden.border. Outside that extent, bend positions,
# minor streets and lanes are interpreted from the 10-metre scenes.
EAST = [(-760,-952),(-745,-555),(-739,-236),(-741,-76),(-723,349),(-702,614),(-685,913)]
WEST = [(195,-554),(279,-451),(357,-328),(457,-169),(528,-64),(628,119),(715,290),(761,385)]
SOUTH = [(-847,465),(-716,481),(-438,496),(-145,509),(154,514),(374,522),(628,517),(864,499)]
TOWN = [(-588,770),(-323,765),(-104,754),(68,738),(215,739),(356,736),(536,763),(781,823)]
NORTH = [(-716,-529),(-414,-513),(-152,-517),(190,-532)]
ORCHARD = [(222,151),(312,148),(440,145),(529,130),(595,116)]
STREETS = [
    ([(-550,-23.36),(-622,-41),(-743,-72),(-980,-96)],25,6),
    ([(571,-68.4),(796,-84),(1034,-112)],14,4),
    ([(-487,355),(-727,343),(-942,331),(-1150,302)],34.46,8),
    ([(556,435.52),(621,421),(754,384),(873,343),(960,307),(1093,243)],34.46,8),
    ([(-151,-260),(-153,-511),(-169,-839)],21,4),
    ([(151.15,-257),(164,-362),(181,-548),(189,-677),(206,-924)],25,6),
    ([(-138.42,695),(-134,750),(-141,875)],10,2),
    ([(348,678),(365,737),(402,953)],13,2),
    (EAST,18,4),(WEST,16,4),
    ([(637,-823),(648,-620),(738,-300),(830,-47),(918,292),(995,458),(1097,738)],24,6),
]
PRIMARY = [
    ([(-550,-23.36),(10,-23.92),(179,-36.8),(571,-68.4)],25),
    ([(-487,355),(-141,382.4),(156,403.63),(556,435.52)],34.46),
    ([(-151,-260),(-147.5,-20),(-143,380.6),(-138.42,695)],21),
    ([(151.15,-257),(179,-33.4),(231,394),(348,678)],25)
]
def roadline(line,w,lanes):
    ribbon(line,w+5.8,'ctx_shoulder',.122)
    ribbon(line,w,'road2',.195)
    for side in [-1,1]:
        ribbon(line,.136,'roadStripe',.229,side*.156)
        ribbon(line,.185,'roadLine',.228,side*(w*.5-.4))
        ribbon(line,.26,'ctx_gutter',.202,side*(w*.5-.14))
    for a,b in zip(line,line[1:]):
        nx,ny=(a[1]-b[1])/dist(a,b),(b[0]-a[0])/dist(a,b)
        n=round(dist(a,b)/16)
        for j in range(1,lanes):
            if j*2==lanes: continue
            d=w*(j/lanes-.5)
            for k in range(n):
                p=lerp(a,b,(k+.24)/n);q=lerp(a,b,(k+.64)/n)
                poly('roadLine',*(xyz((v[0]+nx*s,v[1]+ny*s),.232) for v,s in ((p,d-.082),(q,d-.082),(q,d+.082),(p,d+.082))))

def line_dist(x,y,line):
    d=1e6
    for a,b in zip(line,line[1:]):
        dx,dy=vec(a,b)
        t=max(0,min(1,((x-a[0])*dx+(y-a[1])*dy)/(dx*dx+dy*dy)))
        d=min(d,hypot(x-a[0]-dx*t,y-a[1]-dy*t))
    return d

def road_clear(x,y,pad=0):
    return not any(line_dist(x,y,a[0])<a[1]*.5+pad for a in PRIMARY+STREETS)

def cafe_road():
    # A driveway in the notch beyond the south-west fence is visible in OSM.
    # Keep the real secondary access alignment. No business names are inferred.
    part('校外 · 南侧配套院落')
    loop=[(150.5,371.4),(150,343),(156,341),(179,342),(192,357),(194.3,382)]
    ribbon(loop,8.14,'ctx_alleys',.187)
    with at(168.1,340,-.16,.041):
        box('ctx_alleys',0,0,-.012,46.1,34,.092)
        box('ctx_white',0,-13,2.74,31.5,7.1,5.43)
        box('ctx_zinc',0,-13,5.54,32.14,7.65,.19)
        box('lowWindow',0,-9.4,2.83,29.7,.14,3.19)
        for x in lin(-14,14,12):box('ctx_sand',x,-9.30,2.72,.21,.12,4.03)
        box('ctx_blue',0,-8.66,4.39,32.48,1.62,.48)
        for x in (-8.9,0,8.9):
            for y in (-3.4,9.3):box('ctx_white',x,y,3.22,.66,.71,6.44)
        box('ctx_white',0,2.94,6.39,25.66,18.08,.66)
        box('ctx_blue',0,2.94,6.79,25.98,18.19,.32)
        for i in range(10):
            x=-11.87+2.62*i
            box('ctx_cloud',x,2.94,6.988,.086,18.14,.15)
        for i in range(7):
            box('roadLine',-18.1+2.85*i,14.18,.047,.093,4.81,.017)
    finish_sheets()

def network():
    part('校外 · 远处街道与乡间路')
    for p,w,n in STREETS:roadline(p,w,n)
    for p,w in [(SOUTH,6.63),(TOWN,7.16),(NORTH,5.7),(ORCHARD,3.77),
                ([(-701,-310),(-443,-310),(-126,-313),(136,-314)],4.3),
                ([(-452,-513),(-452,-270),(-446,-59)],4.5),
                ([(202,-189),(376,-189),(431,-170)],4.9),
                ([(629,124),(711,108),(780,38)],4.2),
                ([(-363,490),(-363,661),(-349,755),(-414,922)],4.81),
                ([(185,512),(189,604),(225,683),(230,739)],4.33),
                ([(441,158),(449,219),(565,351),(714,378)],3.84)]:
        ribbon(p,w+1.57,'ctx_loam',.111)
        ribbon(p,w,'ctx_alleys' if w<5 else 'ctx_rural',.144)
        if w>5:
            for s in [-1,1]:ribbon(p,.127,'roadLine',.177,s*(w*.5-.23))
    # At the north-west corner the map shows two curved turning lanes.
    for p in [[(131,-28),(146,-23),(159,-16),(171,-3),(181,18)],
              [(126,-33),(145,-44),(155,-53),(166,-66),(173,-87)]]:
        ribbon(p,6.41,'ctx_rural',.146)
        ribbon(p,.147,'roadLine',.185,2.66)
    # Low banks between the city roads and the school fence.
    ribbon([(-113,-5.4),(-70,-5.5),(-29,-5.1)],8.04,'ctx_verge',.153)
    ribbon([(28,-6.6),(81,-9.6),(128,-12.29)],9.5,'ctx_verge',.148)
    ribbon([(163.6,15),(174.7,92),(187.2,180),(199.5,270)],3.19,'ctx_verge',.159)
    # Field-side shoulders are greener, slightly lower and wider.
    for q,w in PRIMARY:
        for sign in (-1,1):
            if q[0][0] in (-550,-487) and sign==(-1 if q[0][0]==-487 else 1):continue
            if q[0][0] in (-151,151.15) and sign==(-1 if q[0][0]==-151 else 1):continue
            ribbon(q,4.17,'ctx_verge',.143,sign*(w/2+5.7))
            ribbon(q,1.28,'ctx_ditch',.142,sign*(w/2+8.49))
    finish_sheets()
    # Distant street lamps use a pair of tapered shafts, without duplicate
    # close-up poles along the photographed streets.
    with proto('ctx_roadmast'):
        cyl('metro',0,0,4.08,.108,8.21,n=6,r2=.058)
        beam('metro',(0,0,7.95),(1.62,0,8.49),.092)
        box('metro',1.95,0,8.46,1.24,.30,.108)
        box('roadLight',1.98,0,8.39,1.05,.24,.044)
    for q,w,n in STREETS:
        for a,b in zip(q,q[1:]):
            length=dist(a,b);alpha=atan2(b[1]-a[1],b[0]-a[0])
            for k in range(int(length/44)):
                sign=(-1 if k%2==0 else 1)
                x,y=lerp(a,b,(k+.5)/int(length/44))
                x-=sign*sin(alpha)*(w*.5+1.47);y+=sign*cos(alpha)*(w*.5+1.47)
                if hypot(x,y-162)>890 or not road_clear(x,y,.94):continue
                inst('ctx_roadmast',x,y,ground(x,y)+.12,alpha-sign*pi/2,scale=u(.91,1.13))
    cafe_road()


def facade(quads):
    """Batch flat window insets within a house or apartment prototype."""
    for m,windows in quads.items():
        if not windows:continue
        v=[p for q in windows for p in q]
        mesh(m,v,[(i,i+1,i+2,i+3) for i in range(0,len(v),4)])

def skyblock(idx,levels,width,depth,shade,style=None,balconies=False):
    # Long divided balconies, dark recessed window bands, narrow side-wall
    # openings and the stair core seen at the edge of the north-gate photo.
    h=levels*3.015
    design=idx
    with proto('ctx_block'+str(idx)):
        if style is not None:idx=style
        front=depth*.5
        box(shade,0,0,h*.5-.18,width,depth,h+.36)
        box('ctx_band',0,0,1.77,width+.36,depth+.52,3.7)
        box('ctx_white',0,0,3.78,width+.74,depth+.78,.33)
        box('ctx_sand',0,0,h+.25,width+.69,depth+.85,.58)
        box('roof',0,0,h+.63,width-.17,depth-.19,.29)
        for x in [-width*.274,width*.274]:
            box('ctx_sand',x,-.4,h+1.91,6.12,6.79,2.46)
            box('ctx_wall',x,-.4,h+3.23,6.55,7.18,.19)
            box('ctx_tile',x+.38,-.4,h+3.45,4.8,4.82,.28)
        quads={m:[] for m in ('lowWindow','upWindow','ctx_dark','ctx_room0','ctx_room1','ctx_room2','ctx_room3','ctx_band','ctx_wall',
                              'ctx_sand','ctx_white','ctx_reveal','ctx_rail','ctx_soffit','ctx_balcony','ctx_sill','ctx_recess','ctx_deck')}
        for sign in (-1,1):
            pitch=(width-1.62)/6
            def add_window(m,x,y,z,w,d):
                q=((x-w*.5,y,z),(x+w*.5,y,z),(x+w*.5,y,z+d),(x-w*.5,y,z+d))
                quads[m].append(q if sign<0 else q[::-1])
            if balconies and sign<0:
                # The north-gate photograph shows a bank of deeply shaded
                # openings divided by broad concrete cheeks. The deck edge
                # stands forward of the dark back wall and catches the sun.
                L=width*.5-.27
                y=-front-.052
                add_window('ctx_recess',0,y,3.87,2*L,h-3.87)
                splits=(-L,-11.92,-7.96,-4.23,-.62,2.02,4.26,7.95,12.11,L)
                for i,x in enumerate(splits):
                    broad=i in (0,7,9)
                    w=1.25 if i==7 else .46 if broad else .22
                    box('ctx_sand' if broad else 'ctx_band',x,y-.615,h*.5+1.83,w,1.364,h-3.66)
                for j in range(1,levels):
                    z=j*3.015+.63
                    if j>1:box('ctx_band',0,y-.68,z,2*L+.26,1.48,.237)
                    for i,(left,right) in enumerate(zip(splits,splits[1:])):
                        l=left+(.68 if i==7 else .18)
                        r=right-(.68 if i==6 else .18)
                        mid=.5*(l+r);span=r-l
                        if i in (2,5,8) or (j*5+i*3)%7==0:
                            add_window('ctx_deck',mid,y-.054,z+.24,span,1.93)
                        if (j*13+i*7+j*i)%37 in (4,8,18):
                            add_window('ctx_room'+str((i+j)%4),mid,y-.087,z+.69,span*.531,1.39)
                        if i in (0,4,7,8):
                            add_window('ctx_soffit',mid,y-.523,z+.17,span,.62)
                            add_window('ctx_balcony',mid,y-1.27,z+1.146,span,.079)
                            if (i+2*j)%5 in (1,3):
                                add_window('ctx_wall',mid+span*.235,y-1.291,z+.35,.49,.68)
                        else:
                            add_window('ctx_balcony',mid,y-1.27,z+1.056,span,.072)
                            add_window('ctx_sill',mid,y-1.39,z+.07,span,.119)
                box('ctx_sand',0,y-.66,h+.31,width+.21,1.51,.59)
                continue
            for k in range(6):
                x=(k-2.5)*pitch
                bay=k in (1,4)
                out=.667 if bay else .043
                if bay:
                    box('ctx_wall',x,sign*(front+out*.5),h*.5+.21,pitch-.17,out,h-.42)
                y=sign*(front+out+.05)
                tall=idx==0 or (idx==1 and k not in (0,5))
                if tall or bay:
                    add_window('ctx_reveal' if tall else 'ctx_band',x,y-sign*.028,3.92,pitch-.47,h-3.92)
                box(shade,x-pitch*.5,sign*(front+.385),h*.5,.49,.86,h)
                if k==5:box(shade,x+pitch*.5,sign*(front+.385),h*.5,.49,.86,h)
                if bay:
                    for u0 in [-pitch*.405,pitch*.405]:
                        box('ctx_sand',x+u0,y,h*.5,.15,.26,h)
                for level in range(1,levels):
                    z=level*3.015+.69
                    glass=pick(['lowWindow','lowWindow','ctx_dark','upWindow'])
                    if (11*level+19*k+design*13+sign*5+level*k*3)%31 in (3,17):glass='ctx_room'+str((5*level+7*k+design)%4)
                    pane=pitch*(.778 if tall else .756 if bay else .651)
                    add_window(glass,x,y,z,pane,2.04 if bay else 1.89)
                    if tall:
                        # The high corner slab in the gate photo has visible
                        # balcony soffits and cream concrete floor edges.
                        if idx==0:
                            add_window('ctx_soffit',x,y+sign*.062,z+1.65,pane,.349)
                            add_window('ctx_balcony',x,y+sign*.067,z+.067,pane,.58)
                            add_window('ctx_sill',x,y+sign*.104,z-.563,pitch-.47,.198)
                            if (k+level)%4==2:
                                add_window('ctx_wall',x+pane*.257,y+sign*.126,z+.24,pane*.159,.444)
                        add_window('ctx_rail',x,y+sign*.078,z+1.24,pane,.075)
                        add_window('ctx_wall',x,y+sign*.057,z-.13,pitch-.57,.123)
                        add_window('ctx_dark',x,y+sign*.034,z+.098,pane,.348)
                    if bay:
                        add_window('ctx_rail' if tall else 'ctx_band',x,y+sign*.027,z-.39,pitch-.62,.51)
                        add_window('ctx_wall',x,y+sign*.048,z+.992,pitch*.78,.091)
                    if not tall and not bay and k in (2,3):
                        add_window('ctx_white',x,y+sign*.027,z-.285,pitch-.75,.154)
                if tall:
                    for d in (-1,1):
                        add_window('ctx_rail',x+pitch*.232*d,y+sign*.07,3.96,.083,h-4.12)
                if bay or k in (2,3):
                    box('ctx_wall',x,y+sign*.067,h*.5+.3,.098,.136,h-.71)
            fengli.endwall(quads,design,levels,width,depth,sign)
            box('ctx_tile',0,sign*(front+.12),h+.82,width+.19,.29,.66)
            for k in range(4):
                add_window('lowWindow',width*(k-1.5)*.22,sign*(front+.325),.41,width*.18,2.53)
        facade(quads)
        fengli.roof(design,levels,width,depth)
    fengli.block_finish(design)

def towers():
    part('校外 · 龙山大道东侧住宅组团')
    for i,dim in enumerate([(24,32.,17.4,'ctx_sand'),(22,31.2,16.8,'ctx_cream'),
                             (18,35.2,17.5,'ctx_sand'),(16,28.9,17.,'ctx_cream')]):
        skyblock(i,*dim)
    # The October shadow immediately north of the frontage extends further
    # than the inner rows. Approximate a taller set of slabs here. Retain
    # the scale of the photographed corner and the rhythm of the other rows.
    rs=R.getstate()
    skyblock(4,27,31.6,15.94,'ctx_cream',style=1)
    skyblock(5,29,31.8,15.94,'ctx_sand',style=0)
    skyblock(6,24,32.,17.4,'ctx_sand',style=0,balconies=True)
    R.setstate(rs)
    # Shadow runs vary with acquisition time. Their order of magnitude is
    # stable, but the number, spacing and precise heights remain estimates.
    blocks=[
        (-412,39,0),(-347,48,4),(-280,48,5),(-218,42,4),
        (-414,103,1),(-353,108,0),(-294,116,1),(-237,122,1),(-188,120,2),
        (-418,166,2),(-356,170,1),(-298,183,2),(-240,181,1),
        (-186.7,225.5,0),(-412,232,2),(-350,232,2),(-289,239,2),(-231.5,243,2),
        (-310,296,3),(-236,303,3)]
    box('ctx_alleys',-308.5,163,-.211,282.3,325,.093,.023)
    # A continuous frontage at street level makes the development read as
    # one compound, with access lanes and foliage between the tower rows.
    for x,y,k in blocks:
        angle=.034+u(-.013,.014)
        # In the 1280 px entrance photograph the nearest broad face reaches
        # u≈100 and its return u≈125. The oblique corner uses that sight line.
        corner=x==-186.7
        if corner:angle=.354
        size=1.132 if corner else u(.92,1.053)
        if y<56:size={-412:.997,-347:.979,-280:1.031,-218:1.044}[x]
        box('ctx_verge',x,y-.44,-.141,46,42.5,.057,angle)
        box('ctx_alleys',x,y,-.109,40.6,25.2,.048,angle)
        inst('ctx_block'+str(6 if corner else k),x,y,-.096,angle,scale=size)
        with at(x,y,0,angle):
            for side in (-1,1):
                box('ctx_shoulder',0,side*16.78,-.086,3.18,8.86,.063)
                for i in (-1,1):
                    box('ctx_grass',i*10.59,side*16.41,-.061,15.12,5.42,.12)
                    box('ctx_leaf'+str((k+i+side)%4+1),i*10.59,side*18.98,.414,15.09,.87,.84)
                    for dx in (-4,3.8):
                        X,Y,_=pt(i*10.59+dx,side*16.13,0)
                        if X<-165.3:
                            crown(X,Y,C.uniform(4.6,7.8),C.uniform(2.09,3.08),C.randrange(1,5),base=.82)
    for x in (-446,-385,-320,-265):
        ribbon([(x,9),(x+2,272)],4.19,'ctx_rural',.131)
    for y in [14,77,143,205,267,322]:
        t=y+6 if y!=205 else 201
        ribbon([(-446,y-5),(-328,y),(-218,t),(-174,t+.8)],5.19,'ctx_rural',.178)
    for a,b in [(8,115),(128,168),(213,286),(303,325)]:
        box('ctx_wall',-164.51,(a+b)/2,1.007,.32,b-a,2.35)
        box('ctx_ash',-164.51,(a+b)/2,2.21,.49,b-a,.147)
        for y in lin(a,b,max(2,round((b-a)/6))):box('ctx_sand',-164.49,y,1.016,.55,.51,2.41)
    for x in [-404,-370,-320,-285,-238,-201]:
        with at(x,6.34,-.107,.015):
            box('ctx_ash',0,0,3.36,28.8,9.8,6.93)
            box('ctx_white',0,0,6.88,29.23,10.26,.40)
            box('lowWindow',0,-4.933,2.05,27.4,.075,3.55)
            box('upWindow',0,-4.933,5.39,26.91,.079,1.82)
            box('ctx_tile',0,-5.405,3.97,29.35,1.22,.364)
            fengli.frontage(x)
            for j in range(8):box('ctx_sand',-13.8+j*3.946,-5.039,3.24,.264,.39,6.54)
    finish_sheets()
    finish_crowns()

def estate_cars():
    # Parked in the private access lanes. A few low-detail silhouettes help
    # the scale of the further buildings read correctly from above the campus.
    part('校外 · 住宅院内停车带')
    for idx,m in enumerate(('ctx_white','ctx_dark','ctx_cloud','ctx_blue','ctx_oxide')):
        with proto('ctx_auto'+str(idx)):
            box(m,0,0,.573,4.32,1.807,.653)
            box('ctx_dark',0,0,.278,4.17,1.795,.105)
            box(m,1.673,0,.906,.97,1.763,.169,ry=.092)
            box(m,-1.787,0,.959,.633,1.79,.169,ry=-.042)
            vs=[(x,s*y,z) for s in (-1,1) for x,y,z in
                ((-1.616,.88,.864),(1.398,.88,.864),(.543,.753,1.475),(-.984,.761,1.475))]
            mesh('lowWindow',vs,[(0,1,2,3),(7,6,5,4),(1,5,6,2),(3,7,4,0)])
            box(m,-.223,0,1.475,1.68,1.54,.085)
            for s in (-1,1):
                beam(m,(-.29,.878*s,.87),(-.29,.756*s,1.46),.124,.087)
                box('ctx_white',2.166,.627*s,.685,.042,.362,.153)
                box('ctx_oxide',-2.166,.564*s,.70,.042,.545,.184)
                for x in (-1.375,1.375):
                    cyl('rubber',x,s*.824,.32,.323,.249,n=8,rx=pi*.5)
                    cyl('ctx_rail',x,s*.954,.32,.183,.017,n=8,rx=pi*.5)
    rng=random.Random(6645)
    for x,y,n,angle in [(-178.5,25.1,18,.025),(-181,281.2,10,.011),(-205.5,15.5,9,pi*.5)]:
        with at(x,y,-.155,angle):
            box('ctx_rural',0,(n-1)*1.345,-.016,5.88,n*2.69+.18,.076)
            for i in range(n+1):
                box('roadLine',0,(i-.5)*2.69,.035,5.46,.094,.02)
                if i==n or rng.random()<.374: continue
                inst('ctx_auto'+str(rng.choice((0,0,0,1,1,2,3,4))),rng.uniform(-.27,.25),i*2.69,.019,
                     rng.choice((0,pi))+rng.uniform(-.072,.072),scale=rng.uniform(.929,1.085))

def cranes():
    """Three tower cranes on the skyline in the sports-ground photograph.
    The stage of construction and their positions are specific to that view."""
    part('校外 · 远处工地的塔吊')
    with proto('ctx_crane'):
        h=33.72
        box('ctx_wall',0,0,.41,4.9,4.9,1.08)
        for s in (-1,1):
            for t in (-1,1):
                box('ctx_sienna',s*.844,t*.844,h*.5,.172,.172,h)
            for i in range(16):
                z0=i*h/16;z1=(i+1)*h/16
                q=.82*(-1 if i%2 else 1)
                beam('ctx_sienna',(q,s*.84,z0),(-q,s*.84,z1),.125)
                beam('ctx_sienna',(s*.84,-q,z0),(s*.84,q,z1),.125)
                box('ctx_sienna',0,s*.84,z1,1.79,.111,.111)
                box('ctx_sienna',s*.84,0,z1,.111,1.76,.111)
        box('ctx_sienna',0,0,h+.23,2.99,2.83,.91)
        cyl('ctx_dark',0,0,h+.84,1.47,.51,n=10)
        box('ctx_boom',0,0,h+1.32,3.96,3.09,.73)
        box('ctx_white',.91,-1.56,h+2.44,2.39,1.27,2.19)
        box('lowWindow',1.16,-1.57,h+2.75,2.02,1.31,1.28)
        with at(0,0,h+1.46):
            box('ctx_boom',-6.08,0,0,12.21,1.97,.44)
            box('ctx_dark',-5.68,0,.58,3.13,1.86,.85)
            for x in (-11.87,-10.95,-10.03,-9.11):
                box('ctx_band',x,0,-.13,.86,2.18,2.03)
            for s in (-1,1):
                beam('ctx_sienna',(0,s*.84,.08),(-.21,0,6.11),.207)
                beam('ctx_sienna',(-1.22,s*.84,.08),(-.21,0,6.11),.207)
                box('ctx_boom',25.68,.639*s,.19,51.41,.144,.18)
                for i in range(28):
                    a=i*1.828
                    z0,z1=(.21,1.74) if i%2==0 else (1.74,.21)
                    beam('ctx_boom',(a,s*.63*(1.74-z0)/1.53,z0),
                         (a+1.828,s*.63*(1.74-z1)/1.53,z1),.104)
            box('ctx_boom',25.68,0,1.74,51.41,.139,.17)
            for x,z in ((-11.2,.91),(16.3,1.72),(41.1,1.73)):
                beam('ctx_dark',(-.21,0,6.05),(x,0,z),.063)
            box('ctx_dark',32.1,0,-.083,.918,1.31,.55)
            for s in (-1,1):box('ctx_dark',32.1+.26*s,0,-6.55,.043,.043,12.77)
            box('ctx_sienna',32.1,0,-13.07,.97,.37,.72)
    with at(213,-168,-.10,-.046):
        for x,y,a,s in [(215,31,-2.57,.98),(103.44,40.41,.85,.91),(17,67.82,-2.24,.81)]:
            inst('ctx_crane',x,y,0,a,scale=s)
            box('ctx_wall',x+5.61,y-5.1,.57,5.78,1.52,1.11)
            box('ctx_blue',x+5.45,y-2.8,.48,5.92,1.64,.91)

def courtyard_library():
    # Shared compounds face a lane, with a pale yard, side-store, boundary
    # walls and a small opening in the front gate. No individual address.
    for k in range(24):
        with proto('ctx_yard'+str(k)):
            base=pick(['ctx_brick','ctx_wall','ctx_ash','ctx_sand'])
            roof=pick(['ctx_zinc','ctx_tile','ctx_oxide','ctx_cloud','ctx_blue'])
            facade_m=pick(['ctx_wall','ctx_sand','ctx_white','ctx_ash'])
            box('ctx_alleys',0,0,-.087,15.6,21.78,.31)
            inst('homestead'+str(k),0,4.67,.044,scale=u(.86,.963))
            box(base,-7.73,0,.79,.24,21.17,2.13)
            box(base,7.73,0,.79,.24,21.17,2.13)
            box(base,0,10.37,.84,15.37,.248,2.08)
            box(base,-4.88,-10.4,.91,5.76,.26,1.87)
            box(base,4.05,-10.4,.91,7.41,.26,1.87)
            box('ctx_dark',-.86,-10.39,1.31,2.47,.19,2.62)
            box(roof,-.86,-10.48,2.75,3.21,1.46,.23)
            if k%3:
                box(facade_m,5.47,-5.73,1.62,4.02,7.54,3.37)
                box(roof,5.48,-5.71,3.42,4.65,7.84,.26,ry=-.108)
            if k%4:
                box('ctx_dark',-.24,-.54,1.38,1.84,1.34,2.72)
                box(roof,0,-1.26,2.77,5.12,1.73,.196,rx=.167)
            if k%5==2:
                box('ctx_brick',-4.95,-7.75,1.61,4.16,4.49,3.33)
                box('ctx_tile',-4.95,-7.75,3.31,4.58,4.95,.33)
            if k%4==1:
                box('ctx_cloud',-.53,-4.12,.438,2.42,.92,.79)
            if k%3==2:
                box('ctx_verge',-5.83,-3.51,.153,2.07,3.43,.212)
    for typ in range(5):
        with proto('ctx_town'+str(typ)):
            floors=[3,4,3,5,4][typ];h=floors*3.19
            w=pick([20.4,24.81,27.38,32.41])
            base=['ctx_sand','ctx_white','ctx_brick','ctx_wall','ctx_white'][typ]
            box(base,0,0,h*.5-.62,w,11.11,h+1.24)
            box('ctx_wall',0,0,h+.19,w+.8,11.88,.414)
            box('ctx_sand',0,0,h+.495,w+.52,11.41,.216)
            if typ%2:box('ctx_white',w*.223,1.38,h+1.26,w*.241,5.11,1.76)
            for i in range(floors):
                z=1.79+i*3.19
                box(pick(['upWindow','lowWindow']),0,0,z,w-.82,11.224,1.71)
                box('ctx_white',0,0,z-.95,w-.42,11.43,.161)
            for x in lin(-w*.464,w*.464,round(w/3.5)):box(base,x,0,h*.5,.87,11.33,h)
            for x in lin(-w*.414,w*.414,round(w/4.73)):box('ctx_white',x,0,h*.5,.156,11.34,h)
            box('ctx_band',0,-5.989,3.41,w+.26,1.54,.46)
            box('ctx_tile',0,0,.255,w+.24,11.78,.61)
            fengli.walkup(typ,w,h,floors)


def village(x,y,count,rows,a,pitch=16.6,detached=False):
    # One rotated block with staggered houses. The rows are parallel to their
    # own lane, rather than one universal grid throughout the district.
    L=count*pitch
    with at(x,y,ground(x,y),a):
        for row in range(rows):
            v=28.6*row
            # Step each courtyard into the ground. A single level plinth
            # for the entire row used to swallow its uphill neighbours.
            ribbon([pt(-1.4,v-11.98,0)[:2],pt(L+2.18,v-11.98,0)[:2]],4.29,'ctx_rural',.66,step=14)
            for i in range(count):
                s=(i+.5)*pitch+u(-.29,.29)
                X,Y=pt(s,v,0)[:2]
                z=ground(X,Y)-ground(x,y)
                box('ctx_alleys',(i+.5)*pitch,v+1.18,z-2.53,pitch+.08,24.32,6.)
                if not road_clear(X,Y,12) or line_dist(X,Y,TOWN)<13:continue
                if chance()<.119:
                    for j in range(C.randint(2,4)):
                        px,py,pz=pt(s+C.uniform(-4.5,4.5),v+C.uniform(-4.4,5.6),z+.5)
                        crown(px,py,C.uniform(8.,16.),C.uniform(2.66,5.11),C.randrange(1,6),base=.91,floor=pz)
                    continue
                angle=u(-.04,.04)
                h=u(.915,1.006)
                if detached:
                    inst('homestead'+str(R.randrange(24)),s,v+u(-2.37,2.71),z+.414,angle,scale=u(.868,1.095))
                else:
                    inst('ctx_yard'+str(R.randrange(24)),s,v+1.19,z+.417,angle,scale=h)
                if C.random()<.57:
                    px,py,pz=pt(s+C.choice((-5.8,5.8)),v-8.4,z+.6)
                    crown(px,py,C.uniform(5.,13.7),C.uniform(2.27,4.4),C.randrange(1,5),base=1.61,floor=pz)
        x=L+2.18
        ribbon([pt(x,-14.3,0)[:2],pt(x,rows*28.6-14.3,0)[:2]],4.11,'ctx_rural',.67,step=14)
    finish_sheets()

def factory(x,y,z,w,d,h,roof='ctx_cloud',angle=0.):
    with at(x,y,z,angle):
        box('ctx_sand',0,0,(h-1.36)*.5,w,d,h+1.36)
        box('ctx_wall',0,0,.63,w+.37,d+.36,1.74)
        box('ctx_dark',0,0,h*.712,w-1.48,d+.14,h*.195)
        box('ctx_zinc',0,0,h-.55,w+.42,d+.48,1.29)
        for s in (-1,1):box(roof,0,s*(d*.25),h+d*.0196,w+1.11,d*.51,.273,rx=-s*.079)
        for i in lin(-w*.48,w*.48,round(w/6.9)):
            box('ctx_wall',i,0,h*.46,.329,d+.45,h*.89)
            box('ctx_cloud',i,0,h+d*.044,.61,d*.17,.304)
        for i in (-.27,.24):box('ctx_tile',w*i,-d*.5-.07,h*.29,w*.133,.208,h*.58)

def hamlets():
    part('校外 · 聚落和临街楼房')
    courtyard_library()
    # Long, continuous occupied patches begin roughly 650-800 m from the gate.
    village(-342,688,9,2,.036)
    village(-81,699,6,2,.005)
    village(199,671,7,2,.033)
    village(370,555,5,4,.01)
    village(421,698,6,2,.056)
    village(-357,808,11,5,.08)
    village(-97,797,12,5,-.014)
    village(110,788,12,5,.019)
    village(402,811,10,3,.138,detached=True)
    village(-601,835,11,3,-.065,detached=True)
    village(-790,866,5,3,.025,detached=True)
    village(-140,954,15,2,.071,detached=True)
    village(139,935,11,2,.044,detached=True)
    finish_crowns()
    # Sparse roadside walkups visible beyond the southern tree line.
    for x,y in [(-487,706),(-440,693),(-416,739),(-245,635),(-201,647),
                (252,555),(248,588),(480,617),(497,674),(537,633),(-533,807),
                (390,682),(-240,765),(-28,779),(163,766),(705,106)]:
        if road_clear(x,y,18):
            inst('ctx_town'+str(R.randrange(5)),x,y,ground(x,y)+.21,u(-.064,.083),scale=u(.86,1.13))
    # Smaller, lighter roofs on the other side of Fengbei Road. The function
    # of these low blocks is uncertain, so there is no identifying signage.
    with at(213,-168,-.153,-.046):
        box('ctx_alleys',108,40,-.025,231,89,.124)
        for j in range(3):
            for k in range(5):
                if (j,k) in ((1,2),(2,0)):continue
                x=17+k*43.22;y=13+j*27.41
                inst('ctx_town'+str((k+j)%3),x,y,.075,scale=u(.67,.84))
                box('ctx_ash',x,y-7.79,.7,34.7,.25,1.56)
                box('ctx_wall',x+17.3,y+2.,.65,.281,19.9,1.52)
                box(pick(['ctx_cloud','ctx_tile','ctx_oxide']),x+10.3,y+6.,3.,9.8,6.2,.45,rx=.07)
                box('ctx_sand',x+10.3,y+6.,1.47,9.48,5.96,3.13)
    part('校外 · 远处低矮厂房')
    for x,y,w,d,h,a,roof in [
        (-578,-576,235,67,10.4,.024,'ctx_cloud'),(-576,-685,232,74,11.2,.024,'ctx_sand'),
        (-578,-793,232,73,10.1,.024,'ctx_white'),(957,-379,155,47,9.3,.294,'ctx_blue'),
        (957,-449,193,52,8.2,.273,'ctx_cloud'),(976,-558,235,79,10,.266,'ctx_zinc'),
        (1038,-627,187,48,8.6,.229,'ctx_blue'),(733,153,66,44,6.4,.55,'ctx_blue'),
        (-404,677,57,31,7.2,.03,'ctx_cloud'),(-518,751,66,32,7.2,.021,'ctx_sand'),
        (-512,781,59,20,6.8,.019,'ctx_zinc'),(-597,790,61,29,5.65,.047,'ctx_tile'),
        (-618,741,81,31,7.6,.028,'ctx_sand'),(-556,676,49,38,6.34,.021,'ctx_white')]:
        factory(x,y,ground(x,y),w,d,h,roof,a)

def leafy(x,y,h,s=None,spread=1.):
    global _tree_count
    if _tree_count>=790:return
    if not road_clear(x,y,1.32):return
    if s is None:s=pick(('ash','cloud','oak','crown','column'))
    # The oblique return of the east residential slab shortens two beds.
    if -172.5<x<-168 and 108<y<132:x=-167.5
    if -210<x<-164 and 205<y<245:
        a=.354
        dx=x+186.7;dy=y-225.5
        f=dx*cos(a)+dy*sin(a);g=-dx*sin(a)+dy*cos(a)
        if abs(f)<20 and abs(g)<12:
            t=(13.64 if g>0 else -13.64)-g
            x-=sin(a)*t;y+=cos(a)*t
    S.setdefault('flora',[]).append([s,x,y,ground(x,y)+.021,h,u(0,tau),u(-.042,.042),spread,1])
    _tree_count+=1

def rowpath(q,step,lo,hi,choices,spread=(.87,1.47),skip=.13,wobble=1.15):
    for a,b in zip(q,q[1:]):
        for j in range(max(1,round(dist(a,b)/step))):
            x,y=lerp(a,b,(j+u(.13,.83))/max(1,round(dist(a,b)/step)))
            if chance()>skip:
                leafy(x+u(-wobble,wobble),y+u(-wobble,wobble),u(lo,hi),pick(choices),u(*spread))

def grove(line,h,w,leaf=None,dense=False):
    # A low understory and scattered groups of interlocking crowns. The
    # high points emerge at the scale of a few mature trees, with thinner
    # sections where the hedgerow crosses an irrigated field.
    clump=random.Random(round(line[0][0]*839-2.5*line[0][1]+77*w))
    if leaf is None:leaf=R.randrange(1,5)
    for p,q in zip(line,line[1:]):
        verts=[];faces=[]
        L=dist(p,q);vx,vy=(q[0]-p[0])/L,(q[1]-p[1])/L
        ct=max(7,round(L/(3.56 if dense else 5.92)))
        b0=u(0,tau)
        for i in range(ct+1):
            t=i/ct;start=lerp(p,q,t)
            edge=.18+.82*min(1.,t*7,(1-t)*7)
            W=w*(1+.166*sin(b0+i*.47))*u(.81,1.23)*edge
            H=h*(1+.202*cos(b0+i*.52)+.113*sin(i*1.7))*u(.825,1.21)*edge
            dx=u(-.17,.17)*w
            if h>=4:
                H*=.18+.124*cos(.24*i+b0)**2
                W*=.74+.142*sin(.6*i+b0)
            for j,(d,z) in enumerate([(-.98,-.3),(-1.,.53),(-.59,.86),(-.09,1),(.57,.82),(.98,.47),(.88,-.30)]):
                s=d*W+dx+u(-.085,.085)*W
                x=start[0]-vy*s;y=start[1]+vx*s
                verts.append((x,y,ground(x,y)+z*H*u(.84,1.13)))
                if i and j:
                    k=i*7+j
                    faces.append((k-8,k-1,k,k-7))
        faces.append(tuple(range(7)))
        faces.append(tuple(range(ct*7+6,ct*7-1,-1)))
        mesh('ctx_leaf'+str(leaf),verts,faces,smooth=True)
        if h<4:continue
        strips=2 if w>=14 else 1
        for row in range(strips):
            count=max(2,round(L/max(5.4,.76*h)))
            for i in range(count):
                t=(i+C.uniform(.11,.89))/count
                x,y=lerp(p,q,t)
                d=w*(C.uniform(-.31,.31)+.7*(row-(strips-1)/2))
                x-=vy*d;y+=vx*d
                if not road_clear(x,y,1.27):continue
                canopy=h*C.uniform(.73,1.36)*(.76+.24*min(1.,t*6,(1.-t)*6))
                rad=min(.68*h,.75*w)*C.uniform(.66,1.09)
                tone=min(5,max(0,leaf+C.choice((-2,-1,0,0,0,1))))
                wave=cos(.58*i+.92*row+b0)+.43*sin(.81*i+1.8*row+.61*b0)
                shift=w*(.34*sin(.66*i+b0)+clump.uniform(-.26,.26))
                ex,ey=x-vy*shift,y+vx*shift
                if road_clear(ex,ey,1.53):x,y=ex,ey
                canopy*=.78+.199*wave
                # Preserve the global vegetation sequence by reserving the
                # local seed for the second, overlapping layer only.
                crown(x,y,canopy,rad*clump.uniform(.54,.82),tone)
                if wave>-.7:
                    x+=vx*rad*.72+vy*clump.uniform(-.55,.47)*w
                    y+=vy*rad*.72-vx*clump.uniform(-.55,.47)*w
                    if road_clear(x,y,2.2):
                        crown(x,y,canopy*clump.uniform(.38,.84),rad*clump.uniform(.41,.82),
                              min(5,max(0,tone+clump.randrange(-1,3))))


def plantations():
    part('校外 · 道路绿带和村边林地')
    pop=('column','column','ash','column')
    broad=('oak','cloud','ash','crown')
    mixed=('column','ash','column','cloud','crown')
    # Paired clipped shrub beds in the foreground directly opposite the gate.
    for i,(a,b) in enumerate([(-414,-264),(-252,-177),(-114,-64),(-56,22),(43,121),(125,142),(215,331),(341,419)]):
        def fy(x):return -44.5-max(0.,x-10)*.0795
        q=[(a,fy(a)),(b,fy(b))]
        ribbon(q,4.56,'ctx_ditch',.194)
        ribbon(q,1.18,'ctx_grass',.199,1.12)
        count=max(3,round((b-a)/2.14))
        if -115<a<130:
            for x in lin(a,b,count):
                S.setdefault('flora',[]).append(['hedge',x,fy(x)+.62,-.073,u(.75,1.13),u(.01,.29),0,u(.93,1.37),1])
                S['flora'].append(['hedge',x,fy(x)-1.04,-.097,u(.94,1.41),u(.01,.29),0,u(1.,1.64),1])
        else:grove(q,1.48,1.43,2,True)
    finish_sheets()
    rowpath([(-116,-46),(18,-46),(142,-56)],7.1,5.5,8.9,mixed,(.95,1.32),.05,.51)
    rowpath([(-116,-52),(-3,-53),(123,-64)],12.2,4.9,8.7,broad)
    rowpath([(-427,-50),(-181,-48)],8.7,6.6,12.6,mixed)
    rowpath([(222,-60),(345,-73),(490,-86)],8.8,6.2,10.6,mixed)
    rowpath([(218,4),(245,154),(265,290),(272,362)],9.6,5.81,11.3,mixed)
    rowpath([(-204,408),(81,438),(219,448)],8.43,6.9,11.64,broad)
    rowpath([(-448,338),(-167,359)],7.74,7.32,12.62,mixed)
    rowpath([(428,6),(443,148),(540,308)],6.66,8.6,15.41,pop)
    # Mixed hedges at the outside of the sports ground. Tall tree groups in
    # the distance, view corridors near the bends and along the southern road.
    for a,b in [
        ((211,-21),(243,137)),((244,161),(268,355)),((278,-24),(475,-36)),
        ((-120,425),(57,438)),((134,450),(215,454)),((293,461),(415,465)),
        ((-417,-57),(-199,-56)),((-432,322),(-216,336))]:
        grove([a,b],u(1.35,2.81),u(1.65,3.32),R.randrange(1,5),True)
    for y in (20,83,146,211,271,319):
        rowpath([(-435,y),(-173,y+3)],18.8,5.72,9.68,broad,(.83,1.31),.13,1.79)
    rowpath([(-171,12),(-169,147)],8.7,6.93,11.16,mixed)
    rowpath([(-171,212),(-167,324)],8.7,6.93,11.16,mixed)
    rowpath([(-342,482),(-127,495),(132,500),(322,508),(629,499)],8.12,9.7,18.35,pop,(.95,1.39),.13,3.84)
    rowpath([(-432,521),(-313,514),(-45,534),(241,545),(559,534)],14.1,6.56,14.4,mixed,(1.02,1.93),.21,4.86)
    rowpath([(-6,684),(128,666),(288,644),(350,621)],13.34,8.19,15.1,broad,(1.12,1.86),.13,4.95)
    rowpath([(340,-310),(494,-50),(625,166),(744,351)],11.8,5.65,14.56,mixed)
    rowpath([(-169,-402),(-171,-161),(-166,-72)],12.7,6.4,11.7,pop)
    rowpath([(-452,-344),(-462,-115),(-466,291)],15.1,8.4,14.6,pop)
    rowpath([(259,388),(428,370),(620,358)],12.7,6.54,14.57,broad)
    # Broad, lower resolution canopy *strips* fill gaps at the distant
    # skyline. Heights, colours and densities alternate at irregular breaks.
    for q,h,w in [
        ([(-144,-508),(-347,-504),(-548,-510),(-700,-521)],7,6),
        ([(-695,-485),(-697,-37),(-688,311)],9,7),
        ([(-821,-600),(-813,-278),(-812,105),(-794,514),(-808,787)],12,21),
        ([(-765,-538),(-767,-86),(-752,310),(-741,702)],8.9,9.1),
        ([(-1050,-616),(-964,-373),(-920,-127),(-928,208),(-966,523)],14,22),
        ([(-713,458),(-534,472),(-316,487),(-175,493)],8,8),
        ([(-681,541),(-435,512),(-210,529)],9.7,8),
        ([(-94,528),(121,537),(261,544)],7.9,8.98),
        ([(346,510),(542,504),(729,485)],8.15,7.6),
        ([(472,534),(610,537),(740,525),(969,487)],12.44,10.17),
        ([(-89,628),(24,636),(112,649),(186,659)],8.7,10.8),
        ([(-677,636),(-511,612),(-403,634),(-267,618)],7.36,12.7),
        ([(-604,892),(-427,929),(-179,966)],12.76,15.11),
        ([(471,681),(666,742),(733,764)],7.36,11.16),
        ([(531,836),(707,808),(881,817)],13.15,21.13),
        ([(230,-466),(371,-257),(498,-76),(661,223),(713,292)],8.65,11.4),
        ([(519,-340),(546,-226),(644,-37),(722,70)],9.3,12.57),
        ([(622,-589),(674,-365),(777,-122),(843,106),(896,257)],11.6,11.1),
        ([(445,39),(489,143),(551,224),(596,299)],9.,11.43),
        ([(383,141),(444,213),(531,340)],6.7,6.12),
        ([(608,25),(677,86),(690,193),(752,256)],8.13,11.86),
        ([(-103,-324),(-18,-322),(78,-317),(129,-324)],4.36,3.59),
        ([(-450,-539),(-434,-678),(-419,-879)],8.59,9.17),
        ([(241,-804),(255,-576),(349,-419)],11.8,16.16),
        ([(-355,-788),(-75,-776),(149,-790)],8.,10.38),
        ([(-472,-387),(-467,-105)],8.65,8.67),
        ([(-452,34),(-469,148),(-461,306)],7.86,7.53),
        ([(-72,984),(120,992),(384,1021)],10.94,16.85),
        ([(789,445),(827,552),(918,763)],8.16,11.74),
        ([(-358,655),(-296,657),(-228,658)],12.47,6.3),
        ([(-142,679),(-56,673),(58,688),(151,661)],14.21,9.1),
        ([(195,637),(254,641),(307,625)],12.82,7.3),
        ([(372,531),(406,537),(463,538)],9.84,6.1),
        ([(-536,723),(-424,719),(-372,731)],12.1,5.6),
        ([(-125,-289),(-121,-203),(-119,-72)],6.81,3.21),
        ([(-301,-284),(-299,-182),(-297,-89)],7.37,4.36),
        ([(131,-279),(132,-194),(143,-87)],7.11,4.02),
        ([(-412,-303),(-243,-303),(-182,-302)],6.15,3.44),
        ([(34,-196),(78,-198),(130,-202)],5.92,4.32),
        ([(-421,-481),(-254,-482),(-182,-479)],8.44,4.35)]:
        grove(q,h,w,0 if h>13 else 5 if h<5 else None)
    # Small groups of shelter trees across the open fields.
    for x,y in [(29,-307),(-331,-284),(416,29),(383,152),(298,361),(-285,462),
                (-81,533),(54,571),(402,501),(474,578),(353,696),(-412,679),
                (-267,616),(556,250),(699,-2),(523,-179),(521,-486),(-638,5),
                (658,568),(-701,593),(181,699),(-574,493),(-417,-452),(-436,303)]:
        for i in range(5):
            leafy(x+u(-14,14),y+u(-9,9),u(7.48,14.47),pick(broad),u(.84,1.83))
    finish_crowns()

def _residential_garden():
    """Shared courtyards of the development opposite the school. These paths,
    planted beds and service buildings are representative exterior details."""
    part('校外 · 住宅小径与院落树阵')
    rng=random.Random(747299)
    rand=rng.uniform
    def bed(x,y,L,W,az,n):
        # Rounded clipped islands leave a clear walking strip around them.
        with at(x,y,0,az):
            points=[]
            for sign in (1,-1):
                for i in range(7):
                    a=pi*sign*.5+pi*(i/6-.5)-pi*.5
                    points.append((sign*(L-W)*.5+cos(a)*W*.5,sin(a)*W*.5))
            slab('ctx_shoulder',points,-.153,.188)
            slab('ctx_verge',[(u*.98,v*.91) for u,v in points],.032,.087)
            for j in range(n):
                t=rand(-.32,.32) if n==1 else (j/(n-1)-.5)*.71
                X,Y,_=pt(t*L,rand(-.15,.15)*W,0.)
                crown(X,Y,rand(5.2,10.5),rand(1.86,3.36),rng.randrange(1,5),base=1.63,floor=.1)
                for _ in range(2):
                    xx,yy,_=pt(t*L+rand(-1.81,1.81),rand(-.33,.33)*W,0.)
                    crown(xx,yy,rand(1.,2.76),rand(.78,1.91),rng.randrange(1,6),floor=.1)
    # The nearest gap can be seen directly across the school. Keep the
    # existing bend of the street outside the entrances and private wall.
    line=[(-165.3,179.8),(-179.,180.2),(-190.,177.),(-198.,169.6),(-203.1,158.2),(-218.9,150.)]
    ribbon(line,6.97,'ctx_shoulder',.178)
    ribbon(line,5.75,'ctx_rural',.19)
    for x,y,L,W,a,n in [
        (-172.,163.,21.,6.,1.51,3),(-184.,158.,19.,8.4,1.5,3),
        (-187.,188.,27.,9.,.25,4),(-203.,186.,21.,8.,1.17,3),
        (-195.1,60.,22.,6.7,1.48,3),(-196.3,31.,20.,5.,1.6,2),
        (-189.,300.,12.,8.,.34,2),(-202.,288.,19.,8.,1.21,3),
        (-270.,294.,36.,10.,1.55,5),(-343.,294.,41.,8.,1.45,5),
        (-412.,288.,37.,9.,.02,6),(-409.,308.,39.,8.,.08,5),
        (-377.,302.,24.,7.,1.48,3),(-272.,218.,17.,5.,1.51,3),
        (-197.,93.,21.,5.,-.13,3)]:
        bed(x,y,L,W,a,n)
    for x,y,L,W in [(-361.,292.,23.,11.7),(-212.,110.,8.1,19.),
                    (-217.,287.,7.8,19.6),(-437.5,311.,8.2,14.)]:
        with at(x,y,-.092,.036):
            box('ctx_ash',0,0,1.81,L,W,3.82)
            box('ctx_wall',0,0,3.91,L+.92,W+.83,.45)
            box('ctx_tile',0,0,4.13,L-.26,W-.26,.21)
            box('ctx_reveal',0,0,1.77,L+.12,W+.12,2.42)
            for u in lin(-L*.5,L*.5,round(L/4)+1):
                box('ctx_sand',u,0,1.89,.43,W+.32,3.94)
            for v in lin(-W*.5,W*.5,round(W/4)+1):
                box('ctx_sand',0,v,1.89,L+.38,.39,3.94)
    # Staggered parking shade along the belt beside the nearest tall blocks.
    for x,y,n,angle in [(-173.7,303.,6,.011),(-173.1,82.,3,-.04),
                        (-291.,269.,6,pi*.5),(-414.,273.,5,pi*.5)]:
        with at(x,y,-.09,angle):
            box('ctx_dark',0,0,.08,5.88,n*2.71,.106)
            for i in range(n):
                v=(i+.5-n*.5)*2.71
                box('ctx_wall',0,v-1.333,.139,5.81,.108,.03)
                if rng.random()<.64:
                    inst('ctx_auto'+str(rng.choice((0,0,1,2,4))),rand(-.31,.31),v,.135,
                         rng.choice((0,pi))+rand(-.071,.068),scale=rand(.9,1.047))
    finish_sheets()
    finish_crowns()

def _shelterbelts():
    """Long broken rows facing the gate and short orchard rows on the west.
    Slender high points interrupt the rounded lower canopy of the village."""
    part('校外 · 伊洛西路田埂与防护林')
    rng=random.Random(10285)
    rand=rng.uniform
    for line,h,space in [
        ([(-382.,561.),(-306.,569.),(-261.,565.)],19.,4.13),
        ([(-121.,552.),(-58.,546.),(-32.,549.)],17.6,3.86),
        ([(35.,619.),(98.,627.),(175.,615.)],19.8,3.88),
        ([(189.,585.),(234.,575.)],16.4,5.86),
        ([(257.,538.),(278.,540.)],21.,3.69),
        ([(291.,601.),(356.,647.)],17.8,4.11),
        ([(397.,621.),(464.,648.)],17.6,4.62),
        ([(468.,661.),(541.,701.)],19.,5.5),
        ([(-411.,729.),(-305.,727.),(-224.,744.)],15.5,5.01),
        ([(79.,711.),(121.,736.),(198.,763.)],16.,5.14),
        ([(100.,848.),(336.,869.),(505.,847.)],14.,6.12),
        ([(681.,559.),(777.,573.),(907.,587.)],13.5,5.04),
        ([(518.,117.),(582.,159.),(658.,309.)],14.1,4.41),
        ([(647.,-313.),(730.,-206.),(765.,-121.)],15.,5.48),
        ([(234.,156.),(289.,154.),(332.,149.)],8.7,4.8),
        ([(307.,226.),(348.,241.),(396.,308.)],7.6,5.2),
        ([(-550.,315.),(-487.,307.),(-422.,304.)],13.,4.68),
        ([(-656.,274.),(-641.,164.),(-630.,24.)],10.6,5.38)]:
        for a,b in zip(line,line[1:]):
            count=max(2,round(dist(a,b)/space));off=rand(0.,tau)
            for j in range(count):
                if rng.random()<.115:continue
                t=(j+rand(.13,.88))/count
                x,y=lerp(a,b,t)
                wave=sin(.39*j+off)+.58*cos(j*.87-off)
                x+=rand(-2.72,2.86)+wave*3.3
                y+=rand(-3.6,3.95)+5.69*cos(.26*j+.41*off)
                if not road_clear(x,y,2.):continue
                H=h*rand(.76,1.19)*(.81+.235*wave)
                tone=rng.choice((0,0,1,1,2,2,3))
                crown(x,y,H,rand(1.8,3.8),tone,base=rand(.8,2.6))
                if rng.random()<.76:
                    crown(x+rand(-4.,4.),y-rand(1.5,6.),H*rand(.28,.75),rand(1.86,4.2),min(5,tone+1))
    finish_crowns()


# 60 m land-cover cells, interpreted from S2C_49SFU_20260703_0_L2A.
# Contains modified Copernicus Sentinel data 2026. Upper edge is +Y.
# F f g dense to light vegetation, c crop, d e exposed soil, w hardstand,
# h H built, s large bright roof, u tall-shadow area. Dots are unsampled.
_LAND="""\
..............................................................................................................
..............................................ffccfggfcffffcffff..............................................
.........................................ffedcffccffdfffffffffffdHehH.........................................
......................................fchfffffgFfgffcgffffcfffffFfcgfchh......................................
...................................ffFFchgffffeffccfffffffffgffFfFfcffchHcf...................................
.................................FffffffwcdeffcfFffgfffgffffffggffffgfgfcHhgc.................................
...............................fffFffffgfhgeffffffffdgdffffffgffffgcfffffchHcch...............................
.............................ccffffFffccghcdcfffffffffcffffggggfggfgggffffgchhchh.............................
...........................HHcddfcfFcfccchcggfFffffffcdffgghgfgfgffggffffffFfccfhhc...........................
.........................dgchcdfcdffFFfcchgggcfffffffgffgcgfffdcggggcffffffffgfffgccg.........................
........................cccccFFfddfFfffgcghdcgFfFfgfffffffggfffffffgfcffffffcfffgfcgcg........................
......................ccccccdfFfdddFcgcffghffgfffffcgcfffFfcfffgfffffggffffffcfffFfffede......................
.....................edewcdddcFfdddfdgdcgchffdffdddgcgfFfFgcffccffffggcgfgfffcffffffgecce.....................
....................dddcdwedcdcfdddcdffgfchccdFFdddeddfFffgfFfgffggffgccdggffgcgffffgffggd....................
...................dfccdwwwwhcdgddddecffcchfgcffcdeddedfFfffFhfgffgffgdcgffffffgffffffffffd...................
..................edfcffewwwhcccdddeecfFfchcgfffccdddddfcffFFfgffffggcddccffffffgfffffggffhc..................
.................eedfgFfcwwwcchdddceecgFfhhwfcfFcdddeddccffFFfcffffffcdcccdcgfgffffffFfffggff.................
................eeecffffccgfccHHddcceecccccwcgffcdddeedgfffFfddgfffFfccccfccccgcgffgfffffcgfHc................
...............feehcffffcfccfHsHcddceefcccchcfFddccddddfcffFfeffFgFFgcccccdddccfgcccggggfcwghfg...............
..............ggeehgfffffccfFhdHchddccccdcdhgffcdcdeddcffFfFffFFgfFfccccccgHdccccfcgcfgcfgchcfff..............
.............fgeeehdfffcccccfchHHHHhcddHhgdhgFffdcddddcgcfcffFfFfFFfcfcccccccccccgggcfffdccHhffgg.............
............cgdheehdfdffdddffgHHHHHHHhHHHcdhfFfcggeffdddcfddffffFffchcccccgccccccccffgffdddccdgggg............
...........fffeeeehfcdfFddddfchHHHHHHHHHHHhwFFfccedFdeddggdedffffffcHcccccccccccgfddggdcgcwhccccggc...........
...........ffgdeehcfcffFFfeechHHHHHsHHHHHHhhFFfdeeefdddcgdceefffffffhccccdccccccffccccgcfhhhggcdggf...........
..........fgfceeehcffffFfeeeHHHHHHHHHHHHHHchfffeeeeccdddccddedffffffccccfgcccccccffgccgccccggffcggff..........
.........ffffceeehdcffgcgeefHHsHHHHHHHHHHHchgeeedeeefcdcgccceddfcgcfccccfdcgccccffgfchcccccgcffcfggfg.........
.........FFfffeeeedgggeeggcfhsHHHHHHHsHHHhdheeedccdecddcccfcddcfcFdcccccfdgggcccgfHhHHfHcccccffffggfg.........
........dcgfcdeeeedccceeeeeechHHHhHHHHHsshdhecccddeeegdccdgdcdcfcccfcccgfcfffgcccfhHhchHhdcfcgffcfgggf........
........ddfcddeeeeccffeeeeeeddchHcdHccHHHeHhecggdccdeccdcdcHddhfcdcggdcfgffggfgdgfHhHHHHHhcfggfffcffff........
.......gdfcffdededffFFeefceeeFfcwcccFFfhfehddedgfgcecgcfgcdschhwHHhggdcccdcgccfccfhcHHHHhhhcgccfggcgfff.......
.......fgccdddeeedddgfeeeeeeefgccdcfffFdfcwchdcccefdcchhhfHHdfHhHHhhcfcfdcfcdccggfgchfHhdcdcdcccggffffg.......
......FcgccfcfceedcccfffeeeeggcccfFcfcdffcwccdcchHfghhHHHHHHhhHHHhhhdcffdcffccfgfFhffhHddddcggccdcffgccg......
......FfdcfgcfcddddccgfffgfcgcccccfddfFFFghccchdcchdHsHHHHHHHHHHHHHsdddccfffgcgffffFFHhcddcdeecdcdgfgcfc......
.....FFfdddfccdeddcdcfffgffgfccfcfgFFfcfFfwcgfcdcdhhHHHHHHHHHHHHHHHHHddFdFfgccccfhhfFHceshcdeeeddgdffcccf.....
.....FFddddfgdcdddgdcffffcgfccccdeffffcfFchgfcchHHhHsHsHhHHHHHHHhghcfccddFgecddccHHHHhdHHHceeedcfgHHgcfcc.....
....FFFceedcffdedfdccgcfffgddceedcchccfFfchffcHdHHHHHHHHHHhHHHHHccfcfgdedcdddccffHHHHfdhHsceeegcfHssdfcccg....
....FFffcdddgffddcggfgdfcfcceeedcchhhdgffhfFhcccHHHHHHHHHHsHhhHHHhhccgddddcfcfchfHHHhccHhhHcgdcccHHhgfcgdf....
....fffcccdddgfcdddgfddffdcdddddedfHHgfhfhhHHhhhHssHhHHHHsHHHhHsHHHHhHfFFfcdfdcccHHshccwhdccccdccfdcccgcff....
...chhhcgcccdgfdcgcggffffcdcdcdddgfHHHHffhHHHhhhHhHsHhHHHHHHHHHHHHhHcwffFgcfcccccsHhcdhHHcccdgcccccdcgcdgff...
...hHHcdefdccfdeffccccccdeddchHhHhHHHHHcFwhhHHhhfhHHsHHHsHHsHHHHsHdcffdcgcgFceHehHHccceHhccdggcccchhcccfggf...
...hHdggcgcdegedffhhhedccdeedhHHHHHhdcccfhhHHHHhHhHHHHHHHsHHHHHHHHHcFcedgcccwHHhHHhccwHhcgdcfcgcccHgcddeccf...
..heedcfgggdddeddgcHhhfeddddgHHHHHHHdcffwwHssHHhHHHHhHHshhHHHHHHHHhffdeggchhcHhhHHcccHsHHceHHHcfcfhcHHeecchH..
..dhHhhhdhcddccdedcdhhccddchhHHHHHHhddccwfFcHHhhHH..........HshfcccceeegdeeHchhhhhHHHHHsHHHHHHddcgfccHeeddhH..
..dcHgchhHhhhccccdddcdddccHHHhhdhhhccchcwFfcHHcc..............HgcddddeeeeeeefffccfccssHHHHHsHHddcccgcgcedcch..
..HcdgchsHdccddddddhwwfhhfHcfchhchcccdhfwFFccch................cddddcccdedgcfffffdcfHHsHHHHHHHHhggcfggcchhHH..
..fhfcccHhdccccdwddccwfHffdfFfcdeccfdcFfwFfcdf..................cccddcffccccfffFfchhHHHHHHHHHHHHgfgfgccdHhHH..
.FfcfccFHehhhhdwcdhHHchhccdFFFfccccfdcffwFfff....................chddccccdgcFfFFffHssHHsHHHHsHhHcggggcdchHffh.
.ffddddcccdfhHhdhhHHsHHHHhcFfffFccfffcccwccc......................cddddcgdgfFFFFFfhHHHHHHHHHHHfccccfddddHhcff.
.gccccccccdfchcfccHHHHHhcdccccccgcddchhfcFf........................wddcdddcffFfcfFhHHHHHHHsHHhfcfffceedddedcf.
.gcggcddddccccdffhhhHHHHHHHHHhHheHssssHwffe........................hhwwdddccecccdgcfcchHhfhHHhfcfcfhHhdcedddc.
.dcdddddcdcccfcccHHHHHHHHHHHHHssHssHHsHwgg..........................ffcwwcdddfceecchHsHHfFFFHcfffFcHssHcddddd.
.ddddedddddddfdffHHHHHHHHsHHHHssHHsHHsHwff..........................fffcwhwdgcdeecchHHHHhgFFFFffFfcHHsHhedddd.
.ddedeedddcddfddhHHHHHHHHHHHHhsHHHsHHshwFf..........................fffwgccddccddcccccHhechfffFffccHHHHhddedd.
.fcddeddddcccdccHHHHHHHHHHHHHHHHHssssshwFF..........................FfgwegccddddcddwhhccfchhFFfFfccHHHHecdddd.
.ffddeddddddddddHHHHHHHHHHHHHsHHHHsssshwFF..........................fgwHhHhchdddwddddcgffccfFFFFgchdcHddeeded.
.fcddddgfffcddcfHHHHHHHHHHHssHsHsssHsshwff..........................fgwehHHsshddddddeddfcccfFffFccdddedddecce.
.FFcdcdFffHfFhdhHHHHHHHHHHHHHHssssssHHhwcc..........................gwfgHHHhHcdcddddddccdcffgfFFcceeedccdddde.
.ccfffffwwHfFhhhHHHHHHHHHHHhwhssHHHhheFwfg..........................cwfgsssssHhccccccdddddcccfFfcddeedddffcdd.
.fcfgcdcccffffwchHHHHsHHHHwHhhedgcceedFwFc..........................wfghsssssshcccccccddwddccfFdddddeddfFfddc.
.HHsshcggFFfffffchHHHHHHHhHHcdeeeedcefFwFF..........................wcwHHHHHsHccccccccccchhwdcccdccedffffffdc.
.sHsshHHHffFFfgdddhccgffhhHhhhceeecccfFwFfw........................wchcHHssHwhhccgccccccceddHHhddccdcfFFfffcc.
.sHHHHsHsHHHhddcfdcgdddcFhHHsheeddggFFFwFfw........................wchHHHHHHhcccccccccccgdccghchdddccccfccccc.
.sHssHsssssssedccehfdeecdcchHhfffgggFFFwFFcc......................wccHsHHssHHHHHHHhwcccfddcdcchhgfcddwwccfcdd.
.sHssHHHHHsssedddedceHshcfccccfFfggdFFFcFFweH....................gwccHsssssHHHHHHHHHHhccdcddfdhhcggfffwHHwccc.
..cHsHhsHHssshdeedceHssHHsHhccdffFFfcfFwFFwdss..................fgcccsssssHHHHHHHssssHHhdccdwhhhehHgfgffhcdc..
..chwwcHsHssshddedcssssHHsssshwcfffFFfFwFFgesHH................cfwffcHsssssHHHHHHsHHHHHHcddcchHHhecgfgffdhhg..
..whhhcHsHsssHcddgcHHhHHsHHHHwhFFFfffFFwfFgcHsss..............cffhffcsHssHHHHHHHHHssssHhcdcgcessHHhhcggcHHhh..
..cehwcHHHeeeHhddccwhcHccccfccHwfFFFfcewfFccHsssHd..........fgfffwgchHHssssHHHHHsssHHHHhccccfhssssssssHwHHhe..
..cHHHchwcdecdHhcccfccwfcfcccccFFfwffFfccFfwehssHddddeeedcwffFFgchhghfhHHHHHHHHHsHHHHsHdfdgcfHssssssssHcdhcd..
...hwcHcccccwchhfFfHcccwdhccccgfFFfhhhffwcghFcHHHccddeddccHfhwwwHhhwhffgffffhHHHHHHssshccdgfcHHHsssssshccgg...
...cchhwwhsHHsscfffdwhHedhccccgchhHhchfchffhfFfggccwwwhwwwHgffFfhfcfdddddhhfhHHHggchhHhcccchcHsssssHsscdcde...
...cddchhHsssHshcgfcwchwhHcchcfdHsHhhffFwfhHchhwwcedhHHgfcwcfgffhffFddedgfggchhhhhffffchcgfhsssHsHsssHhddde...
....ccdwhHsssHHHdffhwdccdccdccfhHsshfFwfhFFhFFfffdeehhHHHHhffffgwffFFfdefffffffffcchccHHwcHcHssssssHsHceee....
....dddwhHfcgcdHHgfdwdccchwcwcfhHsshfFwhhcfwcfFFfffehHHHHHwcgfffwgfFFFFddfffffgfcgFFFchhhHHcHsHssssssHweee....
....ddcwwwffgccHHffcwcwwwhwwcwchHHHfFFecwgccccgFFFcfhHHHsHhccfFfwfFFFFFcfffffccccgFFFfhhhcHhHsHHHHHsshwwHd....
.....cdhHHfcfddhHffhchdHhhHhwwcgffffffecfccfweedfFffffHHshcfcffwhFFFFFFfFfffffFfFffFfcffcchHssssssHHHccdH.....
.....HhhHHccfddHHcfhhhcchhhchhccffffffdefwdfcedcgccffcfHHdhcfffHcdeffFFfFFffcfFcfcfFfcfgfhhHssHsssssHwhsH.....
......ehsscfFfceccfchHhdhHccwhhcfggfgfhhfhcdwdcdeccgfFfffcchhdcHhcddddcFFFFfcffcfffcccfcfhchssHssssshcHH......
......hhssHHHFfhdgfcHhHchhwwHhwchggggfcefwccheccdcgcdfFfccdHhehHHhwwhwcgfFFFcffFFgddddgfghcHchwhHHHHhcHs......
.......hsHHssffhdccdcgFfhHHhhhfHHHHsssfFfwffheheccffdcgcccdhhhHhccfchwhhhwwhhffffchhcccggHhhhdcdHdHsHhH.......
.......hsHHHHchhuffffffufffffffHHsssHHfffwhwgheeccccghhcdhgccdfFFfddhhdhdcfcHhwcwwwwccdchhdhhdcwcHHshcH.......
........uuhcwffhuffffffhffffuuuuHHHHHHuucfhFfwcccghhHccggcgFfgFFFfchhhhHHhhHddcggddcwhhHHHHhHhwehsHdhc........
........fffffffuuufhuugcwcwhHHHHhHHsHuFfFfwffhhhhhhfcffgggccfcfFFfHHdhhHHhhhdchHHedddchdHHhhhhHHHHHhhh........
.........uuHHHHhhHHHHccccwwwhHhhhHuhHHfuffhchHhdfhffggggggHHgfffffHHhhHHhHcffchhcddedcecHhheddhHHhHHs.........
.........HhHhHsehHhudcgchHuucHwuhhfuwhhhwwhwFFdecfchgccccgHsHcffcfcHHHsHffFFffFFcdedggchHhHHhHhhhdcHH.........
..........hhchhghhhhdgcchssHshcuhHhwwccffFFhffwecdcccdddchHHsHccfccwHHsfffFffdgfcceegdhhHhHsHsHhhdcH..........
...........ffchfwwwhhdhHhsHsHuuhHhcfffuffffhdfchdccedcgcHHHhsssHccewhHHfFFFfffFfggeedddhhhHssssccdh...........
...........fufHghHHHhHHHwhHsuhhuhHHufucddfFwgFfHcccccghhHsHsssHHhcgcgggFfFFFffFfccceedwHwHHHHHHggce...........
............fcufwhhwhhHHddeHufuHwHHcudedddFfwFhHcdeddfhHHssssHsssHdfdfcfFFfffFFgcfgedhcHwwhwhhhhhH............
.............HhfhhwwHhHHcewwudgcuHhccdddddfFhFhHHhdcdcwHsssssHHssHhhgffcFfdfgfffffgdhwhHhwwhhhwww.............
..............HdhcduhhuhHhcchdghHhcccchHHhcfwFfhfFhhHcghsHssssHsHHHHHcdgfcfdFfcfccdwchHHhHHhwccg..............
...............fuuwuHwwuHuhhsHHHhddccdhsHwcffffgwfhHHcchHHHssssssHHsHcccfffdFcggwhhHHHhHhcgfccg...............
................HfffchdghfffuHhHHcdddccuhcefFhfgcgfgcgchHhhhuHHHsHHHHhFFfcccwhHHhwwwwcfHhfdded................
.................hhcdhcchhcguHHsHcccdcgcddedfhFFedFfffghufuufchhHgfFfffhfehHHhhffffffccHHdggf.................
..................hdhhhchHuuhHHshcdcHHcdddhdfwfFffffffdHHhuucfgggcgfcfhhhhhffFffdddcccfhHfff..................
...................ddccfhHuhuHhcHhdhhwwhhhhfFgfFfhcfgghhhHhHhccgccffwwfffffdcccggfgfggFgHff...................
....................dcccdHuuuhhwhHwhhHHuhhHhFfwfFhcgfghcHHHuHHccfhhfFcdcfgfgcgffFFffgwFfHc....................
.....................hwwhHhwhwuhhwuhHhHhhhfhFfwfFhcffgHHHHuuHHwwwcgfccddfffFgcFfFFfHwwffH.....................
......................hhhHhhhuwuhuuHHHuhhhhHffghHfhgfuHHHucHHhccccggcfgffFfFFfwHfFhhhhff......................
........................hhcuhucwhwchhhhhchchfFFwcfhffghfwhhhccfffffgffffwfffffhhgffgff........................
.........................hfcfchhhhccehuhchhhwFFwfFhdhhhhhcfdggfffffffffcffffggccggggf.........................
...........................uuffwuHccgcfcfgfchfhHhwhhhcgffFfffFfFFFffcwHffffffffccgf...........................
.............................wwcwwhhwhwwwwwwwcchccdcffcfgfffHhfhhgggchHfffffffffc.............................
...............................dwcwfffffggfgfffghcdfggchfFFffhffwHHHhffffgccccc...............................
.................................ccgccgffffFFfffhfggFhhHgfFFfgfgggddfffggcchh.................................
...................................gffffffffffgfhfFFHHhFFFFfFffffgecggcffwh...................................
......................................wFFfFfddcfhFFhhfFFFFfffggggdcfhcch......................................
.........................................ffgdccFhfffffFFFfccdeedccchc.........................................
..............................................hfwggffFffccdcdcgf..............................................
..............................................................................................................
""".splitlines()

# Project ground distance beyond the detailed hamlets into the same radial
# space as assets/foothills.py. Taper the first 60 m of correction smoothly
# from the existing uncompressed farm collar to the DEM's sampling centres.
def _radius(r):
    if r<=930:return r
    gain=_DR*57./math.log(28410./741.)
    def display(r):return _R0+gain*math.log(r/741.)-.5*_DR
    return display(r)+(930.-display(930.))*max(0.,1.-math.log(r/930.)/math.log(3100./930.))**2

def _land(x,y):
    i=int((3300.-y)//60)
    j=int((3300.+x)//60)
    return _LAND[i][j] if 0<=i<110 and 0<=j<110 else '.'

def _paint_relief():
    """Partition existing triangles by land use. No duplicate surfaces or
    extra relief triangles. Keep each parent transform and smooth shading."""
    names=('copse','groves','middleRidge','skyRidge')
    for i,c in enumerate(('2E452F','385239','435E3C','5F6E3C','786E49','856949','696C5A','77715F',
                          '334D41','455F48','49644E','496458','365052','47625B','4C6860')):
        mat('ctx_ridge'+str(i),c,.93,kind='grass',scale=35.+i*3.)
    radii={}
    for i in range(len(_Z)//_N-1):
        d=_R0+_DR*(i+.5)
        a,b=740.,3300.
        for _ in range(15):
            q=(a+b)*.5
            if _radius(q)<d:a=q
            else:b=q
        radii[i]=.5*(a+b)/d if d<_radius(3260.) else 0.
    for partname,group in S['parts'].items():
        if not partname.startswith('地貌'): continue
        result=[]
        for p in group:
            if p[0]!='m' or p[1] not in names:
                result.append(p);continue
            data={}
            vs=p[14]
            for face in p[15]:
                a,b=vs[face[0]],vs[face[2]]
                x,y,z=(p[k+2]+.5*(a[k]+b[k]) for k in range(3))
                row=int((hypot(x,y)-_R0)/_DR)
                s=radii.get(row,0.)
                idx=-1
                if s and row>=2:
                    # Small displacements soften a categorical cell edge.
                    k=_land(x*s+9*cos(y*.045+x*.029),y*s+8*sin(x*.057-y*.026))
                    idx={'F':0,'f':1,'g':2,'c':3,'d':4,'e':5,'w':6,'h':6,'H':7,'s':7,'u':6}.get(k,-1)
                elif row>=2:
                    # Beyond the surveyed patch, only a low-contrast cover
                    # variation. Use local topography and keep the crest.
                    v=sin(.017*x+.008*y+.113*z)+.72*cos(.013*y-.034*x+.21*z)+.44*sin(.044*y+.093*x)
                    if row<31:idx=8 if v<-.46 else 9 if v<.40 else 10
                    elif row<42:idx=8 if v<-.75 else 11 if v>.64 else -1
                    else:idx=12 if v<-.66 else 13 if v<.36 else 14
                name='ctx_ridge'+str(idx) if idx>=0 else p[1]
                remap,verts,faces=data.setdefault(name,({},[],[]))
                q=[]
                for v in face:
                    if v not in remap:
                        remap[v]=len(verts);verts.append(vs[v])
                    q.append(remap[v])
                faces.append(q)
            for name,(_,verts,faces) in data.items():
                q=p.copy();q[1]=name;q[14]=verts;q[15]=faces
                result.append(q)
        group[:]=result


def _outskirts():
    """Grouped low-detail rooftops and strips of foliage. The cell indicates
    the type of landscape. Roof shapes and individual plants are inferred."""
    part('地貌 · 屋顶与山脚林带')
    rng=random.Random(482093)
    rand,choose,prob=rng.uniform,rng.choice,rng.random
    groups={}
    def append(m,pts,faces):
        x,y,_=pts[0]
        sector=int((atan2(y,x)%tau)*12/tau)
        v,f=groups.setdefault((sector,m),([],[]))
        n=len(v)
        v.extend(tuple(round(t,2) for t in p) for p in pts)
        f.extend(tuple(i+n for i in face) for face in faces)
    def warp(x,y):
        r=hypot(x,y);s=_radius(r)/r
        x*=s;y*=s
        return x,y,ground(x,y),s
    def frame(x,y,a):
        c,s=cos(a),sin(a)
        return lambda u,v:warp(x+u*c-v*s,y+u*s+v*c)
    def house(x,y,w,d,h,a,roof,tower=False):
        # Project each corner separately. The angular width is preserved on
        # a compressed slope. A low plinth closes the downhill side.
        tf=frame(x,y,a);w*=.5;d*=.5
        corners=[tf(i,j) for i,j in ((-w,-d),(w,-d),(w,d),(-w,d))]
        Z=[p[2] for p in corners];s=corners[1][3]
        base=min(Z)-.55
        top=.6*max(Z)+.4*sum(Z)/4+h*s
        body='ctx_wall' if tower else choose(('ctx_wall','ctx_ash','ctx_band','ctx_ash'))
        high=[(i,j,top) for i,j,_,_ in corners]
        append(body,[(i,j,base) for i,j,_,_ in corners]+high,
               ((0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)))
        if roof in ('ctx_zinc','ctx_blue','ctx_cloud'):
            p,q=[((high[i][0]+high[j][0])*.5,(high[i][1]+high[j][1])*.5,
                  top+min(2.5,.12*d)*s) for i,j in [(0,3),(1,2)]]
            append(roof,high+[p,q],((0,1,5,4),(4,5,2,3),(0,4,3),(1,2,5)))
        else:append(roof,high,((0,1,2,3),))
        # One or two shaded, inset strips on the visible side. Detached
        # far high-rises get narrow vertical returns as well.
        side=0 if y>0 else 2
        if abs(x)>abs(y)*1.27:side=3 if x>0 else 1
        p,q=high[side],high[(side+1)%4]
        depth=hypot(q[0]-p[0],q[1]-p[1])
        dx,dy=(q[1]-p[1])*.15/depth,(p[0]-q[0])*.15/depth
        def pt(u,v):
            return (p[0]+(q[0]-p[0])*u+dx,p[1]+(q[1]-p[1])*u+dy,top-h*s*v)
        strips=(((.13,.25,.07,.94),(.43,.55,.07,.94),(.73,.87,.07,.94)) if tower else
                ((.075,.93,.23,.48),) if w>=15 else ((.12,.87,.17,.41),))
        for l,r,t,b in strips:
            append('ctx_dark',[pt(l,b),pt(r,b),pt(r,t),pt(l,t)],((0,1,2,3),))
    def copse(x,y,l,w,h,a,shade):
        # Folded canopy: varied footing, flanks and crests follow both the
        # plan and terrain. One mesh per material and 30-degree sector.
        tf=frame(x,y,a)
        pts=[];faces=[]
        phases=rand(0,tau)
        for i in range(8):
            u=(i/7-.5)*l
            v=w*(rand(-.30,.35)+.33*sin(i*.86+phases))
            edge=.19 if i in (0,7) else .84 if i in (1,6) else 1.
            r=w*rand(.63,1.22)*edge
            H=h*rand(.62,1.24)*edge*(.85+.20*cos(phases+1.13*i))
            for j,(d,dz) in enumerate(((.83,-.28),(1.,.69),(.0,1.),(-.94,.64),(-.79,-.25))):
                X,Y,Z,s=tf(u+rand(-.04,.04)*l,v+r*d)
                pts.append((X,Y,Z+H*dz*s*rand(.84,1.13)))
                if i and j:
                    k=i*5+j
                    faces.append((k-6,k-5,k,k-1))
        faces.extend(((4,3,2,1,0),(35,36,37,38,39)))
        append('ctx_leaf'+str(shade),pts,faces)
    # Bright rectangular halls in the public image. Positions are in the
    # nominal ground frame until the final projection. No named businesses.
    halls=[]
    for x,y,w,d,n,angle in [
        (-1105,32,173,61,6,.043),(-1310,69,158,55,6,.052),
        (-1527,-70,108,48,4,.081),(-1853,-581,263,91,2,.12),
        (1221,-186,353,94,2,-.12),(1372,-602,134,396,1,-.14),
        (1642,-672,352,72,5,-.14),(1849,-726,142,74,5,-.14),
        (2447,-1010,146,564,1,-.22),(2620,-1042,146,570,1,-.22),
        (-2764,-563,340,118,3,.1),(-2788,-881,267,104,2,.09),
        (-1032,1712,118,54,1,-.03),(1780,326,170,43,2,-.12)]:
        for i in range(n):
            offset=(i-(n-1)*.5)*(d+13.)
            u=x-sin(angle)*offset;v=y+cos(angle)*offset
            halls.append((u,v,w,d,angle))
            roof=choose(('ctx_zinc','ctx_cloud','ctx_sand','ctx_cloud'))
            if x>1250 and x<2040:roof=choose(('ctx_blue','ctx_blue','ctx_zinc'))
            house(u,v,w,d,rand(7.8,12.4),angle,roof)
    def occupied(x,y):
        for a,b,w,d,t in halls:
            if abs(x-a)>w*.5+d*.5+23. or abs(y-b)>w*.5+d*.5+23.:continue
            if (abs((x-a)*cos(t)+(y-b)*sin(t))<w*.5+17 and
                abs((y-b)*cos(t)-(x-a)*sin(t))<d*.5+17):return True
        return False
    # Short terraces and treelines beyond the detailed villages. Keep the
    # immediate farmyards and the drainage belt unobstructed.
    for i,row in enumerate(_LAND):
        y=3270-i*60
        for j,k in enumerate(row):
            if k=='.':continue
            x=j*60-3270
            r=hypot(x,y)
            if r<1000 or r>3150:continue
            if 780<x<1180 and -853<y<-250:continue
            if -510<x<580 and 0<y<1040:continue
            if occupied(x,y):continue
            angle=.08*sin(.006*x+.007*y)+rand(-.064,.06)
            if k in 'hHswu':
                if k=='u' and r>1830 and prob()<.67:
                    house(x,y,rand(27.,35.),rand(14.,21.),rand(39.,75.),angle,'ctx_cloud',True)
                elif k in 'hsH' and prob()<(.52 if k=='h' else .88):
                    for t in range(1+int(k=='H' and prob()<.61)):
                        roof=choose(('ctx_zinc','ctx_tile','ctx_cloud','ctx_tile','ctx_blue','ctx_band'))
                        house(x+rand(-12.,12.),y+rand(-4.,4.)+t*21.-9.,rand(11.,27.),
                              rand(8.,14.),rand(5.6,11.7),angle,roof)
                if prob()>.116:continue
            elif prob()>{'F':.78,'f':.51,'g':.28,'c':.075,'d':.03,'e':.024}[k]:continue
            a=angle+choose((0.,0.,pi*.5,pi*.5,rand(-.7,.7)))
            height=rand(6.1,12.4)*min(1.,1950/r)
            copse(x+rand(-20,20),y+rand(-21,21),rand(23,62),rand(3.8,9.2),height,
                  a+rand(-.47,.46),choose((0,0,1,1,2,3)))
    for (_,m),(v,f) in groups.items():
        mesh(m,v,f,smooth=m.startswith('ctx_leaf'))


def build():
    global _tree_count
    R.seed(14673)
    C.seed(59112)
    _tree_count=0
    _sheets.clear()
    _crowns.clear()
    if 'homestead0' not in S['protos']:
        raise RuntimeError('context.build() follows garden.build()')
    palette()
    fengli.palette()
    part('校外 · 丰李浅坡')
    earth()
    cropland()
    cut_bank()
    network()
    towers()
    estate_cars()
    fengli.roads(PRIMARY,poly)
    finish_sheets()
    hamlets()
    cranes()
    plantations()
    _residential_garden()
    _shelterbelts()
    _paint_relief()
    _outskirts()
    fengli.town_windows()
    fengli.orchard_edge(ground,ribbon,crown)
    finish_sheets()
    finish_crowns()
    print('Fengli context: %d tree instances plus distant canopy belts'%_tree_count)

if __name__=='__main__':
    import garden
    garden.palette()
    garden.far_fields()
    build()
    report()

