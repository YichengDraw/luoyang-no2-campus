"""Interpretation of the small square fountain visible in the aerial photographs.

Model metres. Joints, fastening, wet well, recirculation grates, exit radius,
LEDs and the shallow pan depth are engineering assumptions, not surveyed details.
"""
from geom import *
def turned(m,profile,n=64,detail=1):
    # Radial cross-section traverses the body up its outside, down the bore.
    v=[];faces=[];k=len(profile)
    for i in range(n):
        theta=2*pi*i/n;c,s=cos(theta),sin(theta)
        v.extend((c*r,s*r,z) for r,z in profile)
        for j in range(k-1):
            a=i*k+j;b=(i+1)%n*k+j
            faces.append((a,b,b+1,a+1))
    mesh(m,v,faces,detail=detail)
def materials():
    for k,c,rough,metal in [
        ('poolInox','adb4b2',.204,.892),('jetBand','767e81',.298,.856),
        ('jetBore','555451',.315,.65),('jetRubber','262e32',.482,.03),
        ('strainer','8c8f8d',.388,.821),('jetDrain','18232b',.57,.123)]:
        mat(k,c,rough,metal,kind='steel' if metal>.5 else 'plain',scale=.293)
    for j,c in enumerate(['515b5b','404a4e','39474a','484f51','4d5354','3e4b4e']):
        mat('slateBed'+str(j),c,.284,.043,kind='stone',scale=.68+.11*j)
    mat('jetIce','cee9ee',.18,.04,emit=.62)
    mat('rillTrim','9d9e96',.543,.014,kind='stone',scale=1.25)
    mat('rillSlit','464946',.315,.144)
    mat('jetOptic','abcfca',.078,.097,kind='glass',alpha=.23)
def assembly():
    with proto('spoutSteel'):
        # Recessed annular intake slots. The spokes are short, wide and flush.
        cyl('jetDrain',0,0,.071,.116,.004,48,detail=1)
        turned('strainer',[(.117,.070),(.117,.074),(.115,.075),(.106,.075),(.105,.074),(.105,.072)])
        for r in [.093,.083,.073,.063,.053]:
            turned('strainer',[(r+.003,.071),(r+.003,.074),(r+.002,.075),(r-.002,.075),(r-.003,.073),(r-.003,.071)],56,2)
        for i in range(16):
            t=(i+.5)*pi/8
            box('strainer',.079*cos(t),.079*sin(t),.073,.055,.0037,.0027,t,detail=2)
        turned('jetBand',[(.058,.070),(.058,.082),(.055,.083),(.052,.089),(.052,.097),(.05,.099),(.045,.099),(.044,.098),(.044,.091)])
        turned('jetRubber',[(.045,.089),(.045,.097),(.026,.097),(.026,.089)])
        turned('poolInox',[(.027,.075),(.027,.098),(.028,.099),(.028,.103),(.025,.104),(.024,.116),(.023,.128),(.023,.134),(.022,.135),(.0187,.135),(.0185,.134),(.0185,.121)])
        turned('jetBore',[(.0185,.122),(.0185,.079)])
        cyl('jetDrain',0,0,.078,.0186,.003,36,detail=1)
        turned('jetBand',[(.0255,.103),(.0255,.109),(.0248,.110),(.023,.110),(.023,.107)],48)
        for i in range(8):
            a=i*pi/4
            x,y=.0361*cos(a),.0361*sin(a)
            cyl('poolInox',x,y,.0972,.0065,.0016,14,detail=2)
            cyl('jetIce',x,y,.0982,.0054,.001,14,detail=2)
            ball('jetOptic',x,y,.0986,.0053,sz=.0027,n=10,detail=2)
            t=a+pi/8
            x,y=.111*cos(t),.111*sin(t)
            cyl('poolInox',x,y,.075,.0032,.001,10,detail=2)
            cyl('jetBore',x,y,.07553,.0015,.0004,6,detail=2)
def build(x,y):
    materials();assembly()
    # Stone cap over a 70 mm high slab. The 16.5 mm water column shares its
    # floor with the ball collision surface, the SPH model and the wave field.
    box('whiteTrim',x,y,.0265,6.79,4.9,.053,bevel=.003,solid=True)
    box('wetrock',x,y,.0585,6.25,4.61,.017,solid=False)
    box('collision',x,y,.058,6.07,4.43,.024,solid=True)
    box('jetDrain',x,y,.0668,6.07,4.43,.001)
    r=random.Random(416);w=6.07/13;d=4.43/10
    for i in range(13):
        for j in range(10):
            u=x+w*(i-6);v=y+d*(j-4.5)
            box('slateBed'+str(r.randrange(6)),u,v,.0681,w-.004,d-.004,.0038,bevel=.0011)
    # Contrasting 6 mm return slit under bevel_lip around the eroded stone edge.
    for side in (-1,1):
        with at(x,y,0,0 if side>0 else pi):
            for offset,length,segments,thick,a,b,theta in [
                (2.215,6.07,13,.235,0,2.215,0),(3.035,4.90,10,.36,-3.035,0,pi/2)]:
                with at(a,b,0,theta):
                    box('rillSlit',0,.015,.072,length,.031,.043,solid=False)
                    box('collision',0,thick*.5,.071,length,thick,.047,solid=True)
                    for i in range(segments):
                        u=((i+.5)/segments-.5)*length
                        box('whiteTrim',u,thick*.5+.0105,.073,length/segments-.003,thick-.021,.047,bevel=.002)
                        box('rillTrim',u,.006,.075,length/segments-.002,.012,.042,bevel=.001)
    # The top of the offline and GPU surfaces is at 0.0865 m.
    box('poolwater',x,y,.082,6.07,4.43,.009)
