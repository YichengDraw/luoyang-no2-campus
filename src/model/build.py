"""Assemble the authored scene, including physics props."""
from geom import *
import importlib, importlib.util
from pathlib import Path
def props():
    # Appearance at rest; real-time app uses the same prototypes as its rigid bodies.
    mat('sp_leather','#C26329',.73,kind='rubber',scale=.17)
    mat('sp_stitch','#261E1B',.65)
    mat('sp_soccer','#E7E5DE',.68,kind='rubber',scale=.35)
    mat('sp_stripe','#26364C',.55)
    with proto('basketball'):
        ball('sp_leather',0,0,0,.12,n=32)
        for ring in range(4):
            vs=[]
            for i in range(49):
                t=2*pi*i/48;R=.12025
                if ring==0:v=(R*cos(t),R*sin(t),0)
                if ring==1:v=(0,R*cos(t),R*sin(t))
                if ring>=2:
                    a=(1 if ring==2 else -1)*(.49+.29*cos(2*t))
                    v=(R*cos(a)*cos(t),R*sin(a),R*cos(a)*sin(t))
                vs.append(v)
            path('sp_stitch',vs,.0018,n=5,detail=3)
    with proto('football'):
        ball('sp_soccer',0,0,0,.1099,n=26)
        # Twelve geodesic panels around the vertices of an icosahedron.
        from math import acos
        for k in range(12):
            a=k%5*2*pi/5+(0 if k<5 else pi/5)
            phi=0 if k==10 else pi if k==11 else acos(1/sqrt(5)) if k<5 else acos(-1/sqrt(5))
            def map_pt(x,y):
                h=sqrt(.11045**2-x*x-y*y)
                return (cos(a)*(cos(phi)*x+sin(phi)*h)-sin(a)*y,sin(a)*(cos(phi)*x+sin(phi)*h)+cos(a)*y,-sin(phi)*x+cos(phi)*h)
            vs=[map_pt(0,0)];fs=[]
            n=15
            for j in range(1,5):
                for i in range(n):
                    aa=i//3*math.tau/5;ab=aa+math.tau/5
                    dx,dy=lerp((cos(aa),sin(aa)),(cos(ab),sin(ab)),i%3/3)
                    vs.append(map_pt(dx*.04*j/4,dy*.04*j/4))
                    v=1+(j-1)*n+i;nextv=1+(j-1)*n+(i+1)%n
                    fs.append([0,v,nextv] if j==1 else [v-n,v,nextv,nextv-n])
            mesh('sp_stripe',vs,fs,smooth=True,detail=2)
    with proto('book'):
        box('cream',0,0,0,.184,.254,.024,bevel=.002)
        for z in [-.013,.013]:box('blue',0,0,z,.19,.26,.002,bevel=.001)
        box('blue',-.093,0,0,.006,.258,.026)
        for i in range(3):box('white',-.02,.085-i*.012,.0142,.104-i*.018,.003,.0004)
        box('yellow',.028,-.071,.0142,.064,.056,.0004)
    with proto('box'):
        box('#B39162',0,0,0,.34,.294,.30,bevel=.004)
        box('#BCA681',0,0,.151,.051,.294,.001)
        box('#EEECE5',.051,-.1471,.023,.117,.0008,.07)
    with proto('chair'):
        box('oak',0,0,-.02,.4,.40,.035,bevel=.013)
        for x in [-.16,.16]:
            for y in [-.15,.15]:rod('steel',(x*1.1,y*1.09,-.46),(x,y,-.03),.013)
            rod('steel',(x,-.16,-.03),(x,-.22,.381),.014)
        box('oak',0,-.22,.31,.4,.027,.164,rx=.12,bevel=.009)
    with proto('fan'):
        cyl('white',0,0,-.01,.133,.115,32,bevel=.02)
        cyl('frame',0,0,-.04,.136,.016,24)
        for i in range(3):
            with at(0,0,0,2*pi*i/3):
                box('white',.528,0,0,.924,.14,.012,rx=.10,bevel=.005)
                box('alu',.16,0,-.012,.09,.087,.015,detail=2)
                for y in [-.022,.022]:cyl('steel',.175,y,-.022,.006,.008,n=6,detail=3)
def build(parts):
    props()
    for mod in parts:
        if importlib.util.find_spec(mod):
            print('Building',mod,flush=True);importlib.import_module(mod).build()
        else:print('pending',mod)
    for a in S['actions']:
        k=a['kind']
        if k in ('book','chair','box','basketball','football','fan'):
            a.setdefault('proto',k)
            a['scale']=a.get('radius',.68) if k=='fan' else 1
    import sportsball
    sportsball.attach()
    # New views can be created in any building without reassigning print or frame numbers.
    from pathlib import Path
    order=Path(__file__).with_name('view_order.txt').read_text().split()
    pos={key:i for i,key in enumerate(order)}
    S['views'].sort(key=lambda x:pos.get(x['id'],len(pos)))
    ids=set()
    for v in S['views']:
        if v['id'] in ids:raise ValueError('Duplicate view '+v['id'])
        ids.add(v['id'])
    if os.environ.get('ONLY'):S['parts']={n:p for n,p in S['parts'].items() if os.environ['ONLY'] in n}
    save(os.environ.get('OUT','model.json'))
if __name__=='__main__':build(sys.argv[1:] or ['campus','teaching','resource','gym','canteen','dorm','sports','garden','bikes','context','experience','finishes','closeups','computer','furnishings','seminar','study_rooms','studio','observations'])
