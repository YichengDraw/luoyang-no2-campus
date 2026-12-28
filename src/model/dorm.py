"""Residence courtyard, teacher apartments and an illustrative dorm room.

The front elevations are interpreted from photographs of 致远楼 and 雅娴楼.
The connected U form and the staff apartment are based on the school's public
site diagram and the architect's aerial. Rear elevations are reconstructed.
All measurements are model dimensions, not an architectural survey.
"""
from geom import *


G = .18
F2 = 4.23
F3 = 7.83
ROOF = 22.23


def _palette():
    mat('dr_clearMirror','#EDF4F1',.018,.995)
    for k,c,r,kind,s in (
        ('end','DCD4C4',.81,'plaster',2.4),
        ('belt','D2CCBF',.82,'plaster',2),
        ('cream','E3DCD0',.76,'plaster',2.5),
        ('shadow','887F75',.88,'plaster',2.3),
        ('inset','93887D',.81,'plaster',2.1),
        ('bay','706962',.86,'plaster',1.72),
        ('veil','9B9590',.84,'plaster',1.72),
        ('alcove','58524F',.84,'plaster',1.54),
        ('lip','BAB8AF',.73,'concrete',1.4),
        ('staff','B2A99C',.81,'plaster',2.3),
        ('plinth','918B80',.80,'concrete',1.6),
        ('seam','AAA497',.89,'plaster',2),
        ('pier','ACA69B',.83,'concrete',2),
        ('apron','CEC6BB',.63,'paving',2),
        ('railing','8E8F88',.39,'metal',1),
        ('window','5C646B',.4,'metal',1),
        ('louvre','9299A0',.46,'metal',1),
        ('rim','C7C2B7',.43,'metal',1),
        ('machine','CAC9BE',.55,'metal',1),
        ('machine_grill','41484C',.4,'metal',1),
        ('machine_trim','A7A99F',.54,'metal',1),
        ('shade','374D58',.63,'textile',2),
        ('shade_warm','514741',.85,'textile',2),
        ('drape_snow','E4E3D8',.77,'textile',.92),
        ('drape_aqua','C8DCEC',.77,'textile',.92),
        ('drape_lilac','CCB7BF',.77,'textile',.92),
        ('drape_plain','C9C9B8',.75,'textile',.92),
        ('roof','AEADA6',.82,'concrete',3.6),
        ('seal','683321',.68,'stone',.7),
        ('carving','41211D',.67,'stone',.8),
        ('boulder','D69C78',.74,'stone',3.35),
        ('bed','78654D',.89,'dirt',.67),
        ('groundcover','635937',.92,'grass',1.48),
        ('leaves','6D7737',.8,'grass',.78),
        ('shrub','43582C',.94,'grass',.78),
        ('dried','938040',.91,'grass',.64),
        ('glassline','AEB6B4',.41,'metal',2),
    ):
        mat('d_'+k,c,r,.47 if kind=='metal' else 0,kind=kind,scale=s)
    mat('d_window_glass','#AEC2CB',.108,.14,kind='glass',alpha=.264)
    mat('d_gallery_glass','#637A84',.115,.23,kind='glass',alpha=.39)
    mat('d_brushed_gold','#D6B572',.32,.63,kind='metal',scale=.69)


def _curtain(x,width,height,material,phase):
    # Closed and partially-open folds behind double glazing.
    vs=[];faces=[]
    folds=max(3,round(width/.127))
    intervals=folds*3
    for i in range(intervals+1):
        u=i/intervals
        q=x+width*(u-.5)
        d=.026*sin(phase+u*folds*2*pi)
        vs.extend([(q,.061+d,0.045+.011*cos(phase+.39*i)),(q,.061+d*.75,height-.056)])
        if i:faces.append((2*i-2,2*i,2*i+1,2*i-1))
    mesh(material,vs,faces,detail=1,smooth=True)


def _window(variant):
    # Local origin is the sill line of the module at the back wall.
    rng=random.Random(132+variant*33)
    w=2.32;h=2.17
    shade='d_shade_warm' if variant in [4,7] else 'd_shade'
    curtain=('d_drape_snow','d_drape_aqua','d_drape_plain','d_drape_aqua',
             'd_drape_snow','d_drape_lilac','d_drape_aqua','d_drape_plain')[variant]
    box(shade,0,.115,h/2,w,.03,h)
    if variant in (0,1,2,5,7):
        cover=(.28,.84,.52,.19,.95,.89,.18,.65)[variant]
        for direction in (-1,1):
            width=cover*w*.5*rng.uniform(.90,1.08)
            center=direction*((w-width)/2-.036)
            _curtain(center,width,h,curtain,rng.uniform(-.5,.5))
    else:
        # Most upper panes read dark; some have a light blind in the side light.
        if variant==3:
            box('d_drape_snow',-.79,.049,1.62,.58,.01,.98,detail=1)
            box('d_window',-.79,.032,1.13,.62,.022,.024,detail=2)
    box('d_window_glass',0,.014,h/2,w,.014,h)
    # Outside reveal, mullions, narrow transom and separate side vents.
    for x in (-w/2,w/2):
        box('d_window',x,.021,h/2,.064,.23,h+.05)
    for z in (0,h):
        box('d_window',0,.021,z,w+.064,.23,.065)
    for x in (-.584,.584):
        box('d_window',x,-.037,h/2,.055,.088,h,detail=1)
    box('d_window',0,-.04,1.66,w,.091,.049,detail=1)
    for x in (-.877,.877):
        box('d_louvre',x,-.075,.786,.563,.048,.036,detail=2)
        for sign in (-1,1):
            box('d_louvre',x+.259*sign,-.074,1.214,.027,.049,.835,detail=2)
    box('d_rim',0,-.016,-.061,w+.205,.34,.064,detail=1,bevel=.004)
    # The internal safety rail in the photos has a high, continuous top bar.
    box('d_railing',0,-.106,.46,w,.033,.035,detail=2)
    for x in lin(-1.04,1.04,15):box('d_railing',x,-.107,.225,.014,.017,.45,detail=2)


def _ac():
    box('d_machine',0,0,0,.855,.338,.618,bevel=.018)
    box('d_machine_trim',.292,-.176,.007,.205,.019,.548,detail=2)
    box('d_machine_grill',.292,-.188,.161,.126,.006,.034,detail=2)
    cyl('d_machine_grill',-.094,-.175,0,.251,.028,24,rx=pi/2,detail=1)
    cyl('d_machine_trim',-.094,-.196,0,.043,.026,12,rx=pi/2,detail=2)
    for j in range(12):
        a=j*pi/6
        rod('d_machine_trim',(-.094,-.195,0),(-.094+.248*cos(a),-.195,.248*sin(a)),.006,5,detail=2)
    for x in (-.28,.28):
        box('d_louvre',x,-.015,-.347,.054,.494,.059,detail=1)
        beam('d_louvre',(x,.181,-.72),(x,-.15,-.36),.04,.04,detail=2)
    for z in (-.128,.044):
        path('cream',[(.42,.029,z),(.493,.023,z),(.554,.102,z-.05),(.553,.238,z-.05)],.018,6,detail=2)


def _courtyard_window(slim,i):
    # Front bays have one high side-light instead of the two on the returns.
    # In the photographed narrow bays the solid pier between openings widens.
    w=1.656 if slim else 2.084
    h=2.263
    box('d_shade' if i!=3 else 'd_shade_warm',0,.116,h/2,w,.027,h)
    if i:
        shade='d_drape_aqua' if i in (1,3) else 'd_drape_snow'
        for side in (-1,1):
            a=w*((.11,.36,.440,.26)[i]+.036*side)
            _curtain(side*((w-a)/2-.034),a,h,shade,i*.62+side*.19)
    box('d_window_glass',0,.014,h/2,w,.012,h)
    for x in (-w/2,w/2):
        box('d_window',x,.006,h/2,.065,.178,h+.049)
    for z in (0,h):
        box('d_window',0,.006,z,w+.067,.178,.067)
    side=-1 if i%2 else 1
    u=side*(w/2-.612)
    v=side*(w/2-.301)
    box('d_window',u,-.035,h/2,.055,.079,h)
    box('d_window',v,-.044,1.62,.614,.069,.056,detail=1)
    for x in (v-.254,v+.254):
        box('d_louvre',x,-.066,.995,.022,.045,1.172,detail=2)
    for z in (.403,1.58):
        box('d_louvre',v,-.066,z,.535,.045,.023,detail=2)
    box('d_window',v,-.042,.355,.644,.065,.045,detail=1)
    box('d_rim',0,-.031,-.053,w+.138,.279,.061,detail=1,bevel=.004)
    box('d_railing',0,-.089,.463,w,.026,.029,detail=2)
    for x in lin(.087-w/2,w/2-.087,round(w/.15)):
        box('d_railing',x,-.089,.225,.012,.012,.452,detail=2)


def _courtyard_screen():
    # Slender angled fins continue past the equipment shelf. Keep the gaps
    # open so the grille of the condenser reads through them from the front.
    for x in (-.722,.722):
        box('d_window',x,.011,1.664,.045,.148,3.318)
    for z in (.042,1.56,3.273):
        box('d_window',0,.081,z,1.431,.047,.045,detail=1)
    for x in lin(-.63,.63,13):
        box('d_louvre',x,-.019,1.654,.030,.141,3.31,rz=.075,detail=1)
        box('d_lip',x+.0054,-.090,1.654,.028,.006,3.31,detail=2)
    box('d_alcove',0,.576,1.654,1.435,.016,3.31)


def _screen():
    # Aluminium blades mask the compressors. Their bays alternate by storey.
    for x in (-.568,.568):box('d_window',x,0,1.637,.055,.175,3.285)
    for z in (.07,1.64,3.24):box('d_window',0,.048,z,1.13,.072,.052,detail=1)
    for x in lin(-.493,.493,12):
        box('d_louvre',x,-.048,1.634,.036,.138,3.259,rz=.13,detail=1)
    # Slatted shadow at a distance.
    box('d_shadow',0,.58,1.634,1.06,.018,3.239,detail=0)


def _person_door():
    # Closed exterior leaves; no private room layout is inferred.
    box('shadowglass',0,.035,1.67,3.3,.038,3.34)
    for x in (-1.64,-1.1,0,1.1,1.64):
        box('d_window',x,-.016,1.67,.064,.117,3.34)
    for z in (.052,2.44,3.305):
        box('d_window',0,-.016,z,3.33,.117,.081)
    for s in (-1,1):
        x=.547*s
        box('d_gallery_glass',x,-.006,1.242,1.02,.022,2.28)
        box('d_louvre',x,-.069,.149,1.048,.054,.194,detail=1)
        box('d_rim',x,-.052,1.024,1.026,.018,.054,detail=1)
        for xx in (.079,1.03):
            box('d_louvre',s*xx,-.071,1.224,.046,.039,2.365,detail=1)
        rod('steel',(.157*s,-.14,.79),(.157*s,-.14,1.48),.017,10,detail=1)
        for z in (.818,1.451):rod('steel',(.157*s,-.135,z),(.157*s,-.041,z),.016,8,detail=1)
        for z in (.35,2.093):cyl('steel',s*1.049,-.096,z,.019,.141,8,detail=2)


def _pier():
    box('d_pier',0,0,1.875,.625,.656,3.75,solid=True,bevel=.011)
    box('d_plinth',0,0,.091,.655,.69,.182,detail=1)
    for z in lin(.72,3.64,5):
        box('d_plinth',0,0,z,.628,.66,.011,detail=2)
    box('d_end',0,0,3.749,.73,.791,.175,detail=1)


def _roof_fan():
    box('d_plinth',0,0,.18,1.79,1.43,.36)
    box('d_machine',0,0,.947,1.605,1.255,1.174,bevel=.025)
    for sign in (-1,1):
        box('d_machine_grill',0,.632*sign,.95,1.49,.037,.92)
        for i in range(7):
            box('d_louvre',0,.664*sign,.57+.128*i,1.47,.054,.048,detail=1)
    cyl('d_machine_grill',0,0,1.546,.513,.049,24)
    for i in range(12):
        a=i*pi/6
        rod('d_machine_trim',(0,0,1.586),(.502*cos(a),.502*sin(a),1.586),.013,5,detail=1)
    cyl('d_machine_trim',0,0,1.601,.11,.053,12,detail=1)


def _proto_defs():
    for j in range(8):
        with proto('dormWin'+str(j)):_window(j)
        with proto('dormFront'+str(j)):_courtyard_window(j>=4,j%4)
    with proto('dormAc'):_ac()
    with proto('dormScreen'):_screen()
    with proto('dormVents'):_courtyard_screen()
    with proto('dormDoor'):_person_door()
    with proto('dormPier'):_pier()
    with proto('dormRoof'):_roof_fan()



# The front room is a single illustrative bay accessed from an open colonnade.
ROOM_X=-68.4
ROOM_W=5.70
ROOM_Y=198.55
ROOM_D=14.90


def _body_box(material,x0,y0,x1,y1,z0,z1,solid=False,edge=0):
    box(material,(x0+x1)/2,(y0+y1)/2,(z0+z1)/2,x1-x0,y1-y0,z1-z0,solid=solid,bevel=edge)


def _shell(rect,staff=False):
    x0,y0,x1,y1=rect
    lo=x0+2.55;hi=x1-2.55
    n=y0+2.55;s=y1-2.55
    if staff:
        import quarters
        quarters.retained_shell(lo,n,hi,s)
    elif y0==196:
        _body_box('d_shadow',lo,n,ROOM_X-ROOM_W/2,s,G,F2-.23,True)
        _body_box('d_shadow',ROOM_X+ROOM_W/2,n,hi,s,G,F2-.23,True)
    else:
        _body_box('d_shadow',lo,n,hi,s,G,F2-.23,True)
    if not staff:_body_box('d_shadow',lo,n,hi,s,F2,F3-.24,True)
    _body_box('d_inset' if not staff else 'd_staff',x0+.65,y0+.65,x1-.65,y1-.65,F3,ROOF-.25,True)
    # Running walkway, undersides, roof membrane and service curb.
    for z,h,m in ((G,.18,'d_apron'),(F2,.27,'d_belt'),(F3,.25,'d_belt'),(ROOF,.29,'d_belt')):
        if staff and z==F2:continue  # slab with a stair opening in quarters.py
        _body_box(m,x0,y0,x1,y1,z-h,z,True)
    _body_box('d_roof',x0+.058,y0+.058,x1-.058,y1-.058,ROOF,ROOF+.073)
    for i,(x,y) in enumerate(((x0+4.0,y0+3.0),(x1-4.3,y1-3.1))):
        cyl('frame',x,y,ROOF+.308,.113,.51,14,detail=1)
        cyl('d_louvre',x,y,ROOF+.597,.18,.074,16,detail=1)


def _residence_core():
    part('致远楼 · 雅娴楼')
    _shell((-113,196,-39,216))
    _shell((-113,262,-39,282))
    # Do not duplicate appearance at shared edges of the joining wing.
    for z0,z1,y0,y1,d in ((G,F2-.23,213.45,264.55,2.55),(F2,F3-.24,213.45,264.55,2.55),
                            (F3,ROOF-.25,215.35,262.65,.65)):
        _body_box('d_shadow' if z0<F3 else 'd_inset',-59+d,y0,-39-d,y1,z0,z1,True)
    for z,h,m in ((G,.18,'d_apron'),(F2,.27,'d_belt'),(F3,.25,'d_belt'),(ROOF,.29,'d_belt')):
        _body_box(m,-59,216,-39,262,z-h,z,True)
    _body_box('d_roof',-58.942,216,-39.058,262,ROOF,ROOF+.073)
    # Small roof houses visible at the angles of the courtyard in the design.
    for y in (206,272):
        x=-49.4
        _body_box('cream',x-3.7,y-4.7,x+3.7,y+4.7,ROOF+.073,ROOF+3.38,True)
        box('d_belt',x,y,ROOF+3.43,7.68,9.72,.19)
        box('d_roof',x,y,ROOF+3.539,7.38,9.42,.028)
        for i in range(3):
            box('d_window',x-3.712,y+1.8-i*1.8,ROOF+2.24,.036,1.52,1.07,detail=1)
        box('d_window',x+3.719,y-.14,ROOF+1.227,.069,1.19,2.33)
        for j in range(2):inst('dormRoof',x-6.8-j*2.22,y-3.11,ROOF+.073)
    _body_box('cream',-106.52,264.8,-100.4,270.3,ROOF+.073,ROOF+2.35)
    box('d_roof',-103.46,267.55,ROOF+2.411,6.34,5.71,.122)


def _gallery(a,b,rng,gate=False,staff=False):
    """Shopfront-like lower return walls, recessed behind the main structure."""
    length=b-a
    if length<.8:return
    if staff and length>50:
        # Keep the two five-bay returns, with six open bays between them.
        import quarters
        _gallery(a,(a+b)*.5-quarters.W,rng,staff=True)
        _gallery((a+b)*.5+quarters.W,b,rng,staff=True)
        return
    mid=(a+b)*.5
    n=max(1,round(length/3.78))
    spacing=length/n
    main_gate=round(n*.49) if gate and n>=3 else -1
    box('d_plinth',mid,2.491,G+.173,length,.139,.346,detail=1)
    box('d_louvre',mid,2.493,F2-.34,length,.129,.179)
    for i in range(n):
        x=a+(i+.5)*spacing
        if i==main_gate and spacing>=3.35:
            inst('dormDoor',x,2.414,G)
        else:
            width=spacing-.145
            box('shadowglass',x,2.5,G+1.864,width,.068,3.197)
            for dx in (-.5,-.165,.165,.5):
                box('d_window',x+dx*width,2.446,G+1.866,.081,.128,3.244,detail=1)
            for zz in (G+.26,G+2.64,G+3.467):
                box('d_window',x,2.43,zz,width+.052,.136,.067,detail=1)
            if rng.random()<.37:
                box('d_rim',x,2.397,G+1.149,width-.091,.021,.045,detail=2)
        if not staff or i%2==0:
            box('d_window',x,2.493,F2+1.71,spacing-.171,.135,2.191)
            for s in (-1,1):
                box('blueglass',x+spacing*.223*s,2.412,F2+1.71,spacing*.428,.032,2.035)
    box('d_belt',mid,2.453,F2+.279,length,.26,.558)
    box('d_end',mid,2.461,F2+3.037,length,.232,.52)


def _lower(levelen,basekind,rng,blind,breaks,staff,sign):
    # Local x from left to right, -Y points outwards.
    # The southern gallery ends at the deep blade beside the stair window.
    # Beyond that point there are occupied floors right out to the facade.
    short=sign=='雅娴楼'
    length=11.236 if short else levelen
    pier_pitch=max(2,round((levelen-5.45)/7.4)+1)
    for j,x in enumerate(lin(2.76,levelen-2.76,pier_pitch)):
        if short and j:break
        if any(l-.26<x<h+.26 for l,h in breaks):
            continue
        inst('dormPier',x,.584,G)
        box('d_pier',x,1.438,F2-.391,.444,2.697,.314)
        deep=sign=='致远楼' and j==pier_pitch-1
        box('d_belt',x,2.07 if deep else .839,F2+1.737,.371,.406,3.474)
        box('d_plinth',x,.267,2.81,.093,.047,.284,detail=2)
        if j in (0,pier_pitch-1):
            # The shoe and clamps follow the actual column instead of the
            # overhang line. The lower bend discharges over the pavement.
            side=1 if j else -1
            xp=x+.398*side;yp=.376
            path('cream',[(xp,yp,F2-.258),(xp,yp,.413),
                          (xp,yp-.028,.342),(xp,yp-.105,.278),(xp,.071,.245)],
                 .056,12,detail=1)
            for z in (.543,1.982,3.312):
                cyl('d_louvre',xp,yp,z,.066,.038,12,detail=2)
                box('d_louvre',x+side*.343,yp,z,.083,.033,.036,detail=2)
            for z in (.418,F2-.486):
                cyl('cream',xp,yp,z,.065,.101,12,detail=1)
    # Ceiling downlights under the overhang.
    for x in lin(3.71,length-3.71,max(2,round(length/5.41))):
        cyl('frame',x,1.497,F2-.295,.117,.051,14,detail=1)
        cyl('light',x,1.497,F2-.324,.105,.018,14,detail=1)
    la=2.57
    for l,h in sorted(breaks):
        _gallery(la,l,rng,gate=False,staff=staff)
        la=h
    _gallery(la,length if short else length-2.57,rng,gate=basekind in ('front','inner'),staff=staff)
    # Gallery drop beam, painted kick rail and vertical pickets.
    drop=.821 if sign else .467
    beam_depth=.773 if sign else .510
    for level,d in ((F2,drop),(F3,beam_depth)):
        box('d_belt',length*.5,.177,level-(d+.004)/2,length-.02,.374,d-.004)
        box('d_lip',length*.5,.327,level-d+.032,length-.024,.512,.063,detail=1)
        if sign:box('d_alcove',length*.5,.616,level-d+.048,length-.026,.059,.027,detail=2)
    left=blind or (.212 if short else 0)
    right=length-(.212 if sign=='致远楼' else .035)
    rail((left,.212,F2),(right,.212,F2),h=1.112,mat='d_railing',step=.129,solid=False,r=.011)


def _elevation(start,end,*,sign='',basekind='front',breaks=(),staff=False,blank=False,seed=0):
    dx,dy=end[0]-start[0],end[1]-start[1]
    length=hypot(dx,dy)
    rng=random.Random(8719+seed)
    with at(start[0],start[1],0,atan2(dy,dx)):
        blanklen=8.94 if sign else (4.07 if blank else .0)
        blind=(blanklen+2.296) if sign=='致远楼' else .0
        _lower(length,basekind,rng,blind,breaks,staff,sign)
        # Continuous roof edge and thin coping, set back over the white band.
        box('d_belt',length/2,.126,ROOF+.26,length-.019,.252,.514)
        box('d_rim',length/2,.126,ROOF+.539,length-.007,.297,.054)
        box('d_rim',length/2,.039,ROOF+.605,length-.02,.044,.092,detail=1)
        start_x=0
        if blanklen:
            start_x=blanklen+2.296
            wallz=F2 if sign=='致远楼' else F3
            box('d_end',blanklen/2,.281,(wallz+ROOF)/2,blanklen,.721,ROOF-wallz)
            # Fine recessed joints on the signed, pale end panel.
            for z in (F3,F3+3.6,F3+7.2,F3+10.8):
                if z>wallz+.1:box('d_seam',blanklen/2,-.082,z,blanklen,.012,.187)
            for x in (blanklen*.253,blanklen*.719):
                box('d_seam',x,-.081,(wallz+ROOF)/2,.012,.012,ROOF-wallz,detail=1)
            if sign:
                north=sign=='致远楼'
                text3d(sign,3.21 if north else 3.78,-.124,8.53 if north else 12.06,
                       4.06 if north else 4.35,1.038,'d_brushed_gold',font='bold',depth=.078,detail=0)
            colx=blanklen+1.138
            for j in range(-1 if sign=='致远楼' else 0,4):
                floor=F3+j*3.60
                box('d_alcove' if sign else 'd_shadow',colx,.248,floor+.24,2.276,.547,.48)
                box('shadowglass',colx,.485,floor+1.79,2.07,.162,2.62)
                for s in (-1,0,1):
                    box('d_window',colx+s*.51,.365,floor+1.788,.047,.118,2.51,detail=1)
                if sign:
                    box('d_alcove',colx,.278,floor+3.329,2.276,.616,.545)
                    for zz in (.847,1.519,2.476):
                        box('d_window',colx,.36,floor+zz,2.074,.087,.038,detail=1)
                has_ac=j>=0 and (j+int(sign=='雅娴楼'))%2==1
                if has_ac:
                    inst('dormAc',colx-.53,.202,floor+.821,detail=1)
                    inst('dormAc',colx+.53,.202,floor+.821,detail=1)
                if sign or not has_ac:
                    depth=-.059 if has_ac else .097
                    rail((blanklen+.039,depth,floor+.426),(start_x-.072,depth,floor+.426),
                         h=.798,mat='d_railing',step=.16,solid=False,r=.011)
            box('d_cream',start_x,.238,(ROOF+F3)/2,.296,1.049,ROOF-F3+.431)
            if sign:box('d_cream',start_x,.888,(F2+F3)/2,.296,2.347,F3-F2)
        # Alternating service bays seen in the ceremonial courtyard photographs.
        n=max(1,round((length-start_x)/(3.736 if sign else 3.913)))
        pitch=(length-start_x)/n
        for floor_id in range(4):
            z=F3+3.6*floor_id
            # In the two photographs the first screen on the highest floor
            # follows two windows at 致远楼 and one at 雅娴楼.
            phase=(floor_id+int(sign=='致远楼'))%2
            slim=bool(floor_id%2)
            if sign:
                box('d_bay' if slim else 'd_veil',(start_x+length)/2,.636,z+1.822,
                    length-start_x,.023,3.428)
                box('d_lip',(start_x+length)/2,.256,z-.071,length-start_x,.831,.058,detail=1)
            box('d_belt',(start_x+length)/2,.288,z+.033,length-start_x,.792,.255)
            box('d_shadow',(start_x+length)/2,.309,z+.219,length-start_x,.661,.098,detail=1)
            for bay in range(n):
                s=1 if (phase+bay)%2 else -1
                x=start_x+(bay+.5)*pitch
                if sign:
                    fabric=rng.choice((0,0,0,1,3) if slim else (1,1,2,2,3))
                    inst('dormFront'+str(fabric+4*slim),x-(.027 if slim else .368)*s,.482,z+.479)
                else:inst('dormWin'+str(rng.randrange(8)),x-.258*s,.482,z+.612)
                if bay+1<n and s==1:
                    xx=start_x+(bay+1)*pitch
                    inst('dormVents' if sign else 'dormScreen',xx,.037,z+.15)
                    inst('dormAc',xx,.424,z+.894,detail=1)
                    box('d_rim',xx,.332,z+.407,1.291 if sign else 1.066,.573,.102,detail=1)
                elif bay+1<n:
                    box('d_seam',x+.5*pitch,.618 if sign else .644,z+1.85,.018,.018,3.16,detail=2)
            for x in (start_x+.10,length-.105):
                box('d_cream',x,.332,z+1.79,.212,.719,3.58)
        # Feathered flashing line just beneath the coping.
        box('d_cream',(start_x+length)/2,.236,ROOF-.094,length-start_x,.863,.227)


def _residences():
    _residence_core()
    part('致远楼 · 北廊与西立面')
    low=ROOM_X-ROOM_W*.5+113
    _elevation((-113,196),(-39,196),seed=1,breaks=[(low,low+ROOM_W)])
    _elevation((-39,196),(-39,282),sign='致远楼',seed=2)
    part('雅娴楼 · 南廊与东立面')
    _elevation((-39,282),(-113,282),sign='雅娴楼',seed=3)
    _south_return()
    _elevation((-113,282),(-113,262),blank=True,seed=4)
    _elevation((-113,216),(-113,196),blank=True,seed=5)
    part('学生公寓 · 内院')
    _elevation((-59,216),(-113,216),basekind='inner',seed=6,
               breaks=[(-59-ROOM_X-ROOM_W/2,-59-ROOM_X+ROOM_W/2)])
    _elevation((-113,262),(-59,262),basekind='inner',seed=7)
    _elevation((-59,262),(-59,216),basekind='inner',seed=8)
    # The recessed main room frontage is below an external upper gallery.
    for xx,yy,sign in ((ROOM_X,198.55,1),(ROOM_X,213.45,-1)):
        with at(xx,yy,F2,0 if sign>0 else pi):
            box('d_belt',0,0,1.65,ROOM_W+.083,.152,3.349)
            box('shadowglass',0,-.104,1.749,ROOM_W-.234,.067,2.513)
            for x in lin(-2.67,2.67,6):box('d_window',x,-.166,1.749,.063,.078,2.51,detail=1)
    part('教工公寓')
    _shell((-100,308,-36,324),staff=True)
    _elevation((-100,308),(-36,308),staff=True,seed=13)
    _elevation((-36,308),(-36,324),staff=True,blank=True,seed=14)
    _elevation((-36,324),(-100,324),staff=True,seed=15)
    _elevation((-100,324),(-100,308),staff=True,blank=True,seed=16)
    box('d_end',-47.55,316,ROOF+1.483,5.5,5.45,2.815)
    box('d_roof',-47.55,316,ROOF+2.97,5.91,5.83,.171)
    for x in (-52.5,-54.5):inst('dormRoof',x,317.61,ROOF+.073)



def _room_palette():
    for name,h,texture,s in (
        ('bunk','E6E6DF','metal',.65),('bunkfoot','566066','rubber',.51),
        ('deck','A9BABD','metal',.72),('locker','D4DAD8','metal',1.4),
        ('lockerDoor','98B8C7','metal',1.2),('lockerSeam','516C76','metal',.76),
        ('sheet','E9E6D6','textile',.64),('duvet','99B8C2','textile',.43),
        ('duvet2','ACBCC5','textile',.73),('piping','F3F1DE','textile',.68),
        ('rose','C2839F','textile',.56),('rosedark','A76982','textile',.61),
        ('counter','E1DFD5','terrazzo',1.34),('enamel','F6F7F1','plain',1),
        ('wetFloor','81827B','stone',.59),('wetWall','D7DFDC','plain',.69),
        ('mint','A9D1C5','plain',.3),('mintDark','6F9F91','plain',.28),
        ('glassFrame','6A7175','metal',.9),('teal','426A6B','plain',1),
        ('shoe','384958','textile',.44),('inkblue','384E5A','plain',1),
    ):
        r={'metal':.41,'plain':.37,'textile':.86,'stone':.54}.get(texture,.63)
        mat('dr_'+name,h,r,.28 if texture=='metal' else 0,kind=texture,scale=s)
    mat('dr_opaline','#C8DCD9',.23,.08,kind='glass',alpha=.68)
    mat('dr_chrome','#BEC4C7',.186,.87,kind='metal',scale=.32)


def _quilt(x,y,z,w,d,h,material,seed,*,pillow=False):
    """Superelliptic lofted cloth with edge roll, creases and stitched piping."""
    rng=random.Random(seed)
    a0=rng.uniform(0,2*pi)
    segments=44 if pillow else 56
    def power(x,p):return math.copysign(abs(x)**p,x)
    def point(t,v):
        u=power(cos(t),.32 if pillow else .20)
        q=power(sin(t),.32 if pillow else .20)
        f=power(cos(v),.53 if pillow else .35)
        r=power(sin(v),.55 if pillow else .41)
        rip=(.005*sin(q*7.7+a0)+.0031*cos(u*5.2-q*2.5+a0))*f
        height=r*(1-.105*u*u*q*q*f)
        return x+u*f*(w/2+rip), y+q*f*(d/2+rip), z+height*h/2+rip
    vertices=[];faces=[]
    rings=12
    for j,v in enumerate(lin(-pi/2+.009,pi/2-.009,rings)):
        for i in range(segments):
            vertices.append(point(2*pi*i/segments,v))
            if j>0:
                a=(j-1)*segments+i;b=(j-1)*segments+(i+1)%segments
                faces.append((a,b,b+segments,a+segments))
    base=(rings-1)*segments
    vertices.extend([(x,y,z-h/2),(x,y,z+h/2)])
    for i in range(segments):
        k=(i+1)%segments
        faces.extend([(len(vertices)-2,k,i),(len(vertices)-1,base+i,base+k)])
    mesh(material,vertices,faces,smooth=True)
    seam=[point(2*pi*i/segments,0) for i in range(segments)]
    path('dr_piping',seam,.0026,n=4,detail=3,closed=True)


# 2023 furniture tender, section 1, pp. 40–47. Two 2 m modules share
# 0.50 m storage steps. The 2.57 m version has its own steps and end post.
# Bed linen follows the clear size in the school's 2025 arrival notice.
_BED_RAILS = (.424,1.616)


def _bunk(variant=0):
    access = 1 if variant==0 else -1
    box('collision',0,0,1.,.912,2.,2.,solid=True)
    for xx in (-.415,.415):
        for yy in (-.965,.965):
            box('dr_bunk',xx,yy,1.016,.07,.07,1.954,bevel=.009)
            box('dr_bunkfoot',xx,yy,.040,.072,.072,.080,detail=1,bevel=.003)
            box('dr_bunk',xx,yy,1.994,.071,.071,.012,detail=1,bevel=.004)
            if xx>0:
                for dy in (-.016,.016):
                    box('dr_locker',.45,yy+dy,1.031,.002,.003,1.899,detail=3)
    # The headboard is opposite the storage steps. Keeping the foot free
    # allows entry to the upper bunk from the top tread.
    for tier,base in enumerate(_BED_RAILS):
        for x in (-.428,.428):
            box('dr_bunk',x,0,base,.038,1.872,.09,bevel=.004)
        for dz in (-.023,.023):
            box('dr_locker',.448,0,base+dz,.003,1.852,.004,detail=2)
        for y in (-.965,.965):
            box('dr_bunk',0,y,base,.769,.030,.060)
            cyl('steel',.452,y,base,.008,.008,8,ry=pi/2,detail=2)
        for sy in (-.742,-.246,.246,.742):
            box('pine',0,sy,base,.853,.040,.030,detail=2)
        box('pine',0,0,base+.024,.865,1.922,.016,bevel=.003)
        box('dr_sheet',0,0,base+.095,.90,1.90,.126,bevel=.039)
        _quilt(.004,-.721*access,base+.231,.652,.367,.150,'dr_piping',tier+variant*3,pillow=True)
        for j in (0,1):
            _quilt(.006+j*.01,.628*access,base+.211+j*.100,.742-.026*j,.534,.106,
                   'dr_duvet' if (tier+variant)%2==0 else 'dr_duvet2',32+variant*7+tier+3*j)
        box('dr_teal',.453,-.729*access,base,.006,.199,.056,detail=2)
        for dz in (.207,.343):
            rod('dr_bunk',(-.398,-.965*access,base+dz),(.398,-.965*access,base+dz),.012,8)
    # The pale blue pressed steel rail has a blank 120 mm circular recess.
    for sx in (-.451,.451):
        box('dr_bunk',sx,0,1.979,.025,1.884,.025,bevel=.006)
        box('dr_bunk',sx,0,1.873,.020,1.873,.020,bevel=.003)
        box('dr_lockerDoor',sx,0,1.765,.001,1.873,.203)
        for y in (-.638,.638):
            box('dr_bunk',sx,y,1.921,.020,.020,.103,detail=1)
        if sx>0:
            for y in (-.839,.839):
                box('dr_bunk',.457,y,1.818,.013,.022,.316,detail=1,bevel=.004)
            cyl('dr_locker',.453,0,1.768,.061,.004,24,ry=pi/2,detail=2)
            cyl('dr_lockerDoor',.4556,0,1.768,.055,.002,24,ry=pi/2,detail=2)


def _step_cabinet():
    # Local +X is the aisle. Four nosed treads overlap successive risers.
    rise=1.31/4
    run=(.850-.240)/3
    for i in range(4):
        x=.425-i*run
        h=(i+1)*rise
        box('dr_bunk',x-.118,0,(h-.021)/2,.208,.493,h-.021,bevel=.004)
        box('dr_bunk',x-.12,0,h-.011,.240,.500,.022,bevel=.005)
        for dx in (.056,.156):
            box('dr_locker',x-dx,0,h+.0007,.050,.354,.0014,detail=2)
        box('dr_lockerSeam',x-.012,0,h-.171,.009,.466,.278,detail=1)
        box('dr_lockerDoor',x-.008,0,h-.171,.012,.452,.269,bevel=.006)
        box('dr_chrome',x-.001,0,h-.102,.008,.135,.039,detail=1,bevel=.005)
        box('dr_lockerSeam',x+.004,0,h-.103,.005,.111,.019,detail=2)
        box('collision',x-.120,0,h/2,.24,.500,h,solid=True)


def _locker_unit():
    # One column has three separate, double-leaf compartments.
    box('dr_bunk',0,.012,1.025,.8,.576,1.95,solid=True,bevel=.006)
    for x in (-.352,.352):
        for y in (-.249,.249):
            box('dr_bunkfoot',x,y,.025,.073,.073,.050,detail=1,bevel=.004)
    for level in range(3):
        z=.375+.650*level
        box('dr_lockerSeam',0,-.278,z,.777,.009,.634)
        for s in (-1,1):
            box('dr_lockerDoor',s*.193,-.289,z,.382,.020,.626,bevel=.005)
            for dz in (-.181,.181):
                cyl('dr_chrome',s*.377,-.301,z+dz,.005,.066,7,detail=2)
            for dz in (-.024,0,.024):
                box('dr_lockerSeam',s*.254,-.300,z-.218+dz,.143,.004,.007,detail=2)
                box('dr_lockerDoor',s*.254,-.302,z-.213+dz,.149,.007,.007,detail=2)
            box('dr_chrome',s*.044,-.302,z+.017,.026,.010,.104,detail=1,bevel=.004)
            box('dr_lockerSeam',s*.044,-.308,z+.018,.016,.005,.081,detail=2)
        cyl('dr_chrome',.044,-.308,z-.070,.015,.017,10,rx=pi/2,detail=1)
        box('dr_bunk',-.282,-.303,z+.205,.134,.008,.060,detail=2)


def _shoe_unit():
    # A 1.80 × .60 × .375 m low cabinet with two lockable side bays
    # and a two-tier open rack in the middle. Front at local −Y.
    for x in (-.85,.85):
        for y in (-.261,.261):
            box('dr_bunkfoot',x,y,.016,.066,.064,.032,detail=1)
    box('dr_bunk',0,.289,.201,1.80,.022,.342)
    for z in (.041,.366):box('dr_bunk',0,0,z,1.8,.60,.018,bevel=.003)
    box('dr_bunk',0,0,.201,.619,.591,.015,bevel=.003)
    for sign in (-1,1):
        x=sign*.603
        for dx in (.310,.890):box('dr_bunk',sign*dx,0,.204,.018,.598,.308)
        box('dr_lockerSeam',x,-.278,.204,.574,.012,.306)
        box('dr_lockerDoor',x,-.288,.204,.562,.021,.293,bevel=.006)
        box('dr_chrome',sign*.394,-.302,.226,.030,.011,.086,detail=1,bevel=.004)
        box('dr_lockerSeam',sign*.394,-.308,.227,.019,.007,.062,detail=2)
        cyl('dr_chrome',sign*.395,-.305,.146,.012,.015,10,rx=pi/2,detail=1)
    for j,z in enumerate((.050,.209)):
        for x in ((-.159,-.032) if j else (.025,.147)):
            ball('dr_bunkfoot',x,-.102,z+.014,.054,sy=.145,sz=.014,n=10,detail=2)
            ball(('dr_shoe','dr_teal')[j],x,-.103,z+.049,.051,sy=.135,sz=.042,n=10,detail=2)
            ball('dr_bunkfoot',x,-.031,z+.081,.036,sy=.056,sz=.020,n=8,detail=2)


def _study_table():
    box('dr_bunk',0,0,.735,2.03,.642,.072,solid=True,bevel=.013)
    box('oak',0,0,.771,2.037,.647,.016,bevel=.006)
    for x in (-.954,0,.954):
        for y in (-.259,.259):
            box('dr_bunk',x,y,.352,.039,.044,.704,solid=True,bevel=.006)
            box('dr_bunkfoot',x,y,.029,.045,.051,.058,detail=1)
        box('dr_bunk',x,0,.114,.037,.512,.038)
    for x in (-.486,.486):
        box('dr_deck',x,.028,.647,.858,.53,.105)
        box('dr_locker',x,-.247,.644,.841,.027,.103,detail=1)
        box('dr_lockerSeam',x,-.269,.652,.153,.019,.017,detail=1)
    for x in (-.964,.965,0):
        box('dr_bunk',x,.274,1.124,.032,.044,.745)
    for z in (1.202,1.502):
        box('dr_locker',0,.145,z,2.03,.311,.025)
    for i in range(7):
        x=.045+i*.039
        box(('dr_inkblue','oak','white','brass','blue','d_drape_aqua','dr_teal')[i],
            x,.132,1.331,.037,.164,.23,detail=1)
        box('white',x,.046,1.397,.029,.006,.009,detail=2)
    cyl('dr_mint',.81,.128,.883,.063,.205,20)
    cyl('dr_mintDark',.81,.128,.989,.054,.009,20)
    for i in range(5):
        rod('oak',(.81,.128,.966),(.784+.013*i,.132+.011*cos(i),1.07+.004*i),.004,6,detail=2)


def _split_ac():
    box('white',0,.025,0,1.049,.239,.318,bevel=.039)
    box('dr_bunk',0,-.079,.023,.99,.045,.219,bevel=.016,detail=1)
    box('dr_lockerSeam',0,-.101,-.091,.938,.021,.053)
    box('dr_bunk',0,-.121,-.102,.93,.051,.009,rx=.28,detail=1)
    box('dr_inkblue',.343,-.108,.035,.177,.017,.039,detail=1)
    ball('light',.393,-.12,.026,.006,n=8,detail=2)


def _room_protos():
    for i in range(2):
        with proto('dr_bunk'+str(i)):_bunk(i)
    with proto('dr_locker'):_locker_unit()
    with proto('dr_shoes'):_shoe_unit()
    with proto('dr_steps'):_step_cabinet()
    with proto('dr_desk'):_study_table()
    with proto('dr_ac'):_split_ac()
    with proto('dr_tap'):
        # Pivot at the head of the spindle; the two mixer handles move separately.
        ball('dr_chrome',0,0,0,.025,sz=.019,n=14)
        box('dr_chrome',0,-.019,.021,.053,.095,.021,bevel=.007)
        box('dr_chrome',0,-.075,.021,.028,.076,.013,bevel=.004)
        box('dr_chrome',0,-.111,.021,.032,.018,.017,bevel=.005,detail=1)
        for x,colour in ((-.005,'blue'),(.005,'red')):
            cyl(colour,x,-.053,.0317,.0037,.0016,10,detail=2)
    with proto('dr_trolley'):_wash_trolley()



def _basin():
    # Countertop radius and bowl geometry are independent, so the cavity is real.
    dx=.245;dy=.17
    for x in (-.375,.375):box('dr_counter',x,0,.821,.26,.678,.077)
    for y in (-.2545,.2545):box('dr_counter',0,y,.821,.49,.169,.077)
    cross=((-.245,-.170),(.245,-.170),(.245,.170),(-.245,.170))
    rings=((1.006,.861),(1,.838),(.937,.741),(.805,.717),(.128,.712))
    vs=[];fs=[]
    for j,(a,z) in enumerate(rings):
        vs.extend([(a*x,a*y,z) for x,y in cross])
        if j:
            for i in range(4):
                c=4*(j-1)+i;d=4*(j-1)+(i+1)%4
                fs.append((c,d,d+4,c+4))
    fs.append((16,17,18,19))
    mesh('dr_enamel',vs,fs)
    # Flush rim and drain screen at the centre of the bowl.
    cyl('dr_chrome',0,0,.7107,.027,.004,24)
    cyl('d_machine_grill',0,0,.7129,.018,.001,18,detail=2)
    for i in range(6):
        a=i*pi/3
        cyl('ink',.011*cos(a),.011*sin(a),.7136,.0027,.0007,8,detail=2)
    cyl('dr_chrome',0,.244,.877,.043,.035,18)
    cyl('dr_chrome',0,.244,.966,.030,.175,18)
    rod('dr_chrome',(0,.24,1.022),(0,.077,1.027),.020,14)
    rod('dr_chrome',(0,.078,1.028),(0,.062,.995),.017,14)
    cyl('dr_chrome',0,.244,1.062,.025,.025,16)
    cyl('dr_chrome',0,.062,.993,.017,.018,18)
    cyl('d_machine_grill',0,.062,.984,.012,.002,14,detail=2)
    # Local metres from the moving lever pivot to the outlet and the drain.
    interact('tap',0,.244,1.075,proto='dr_tap',spout=[0,-.182,-.092],
             sink=[0,-.244,-.363])
    rod('dr_chrome',(0,0,.701),(0,0,.495),.024,12,detail=1)
    rod('dr_chrome',(0,0,.494),(0,.314,.494),.024,12,detail=1)


def _wash_station():
    # Reconstruct the photographed wall with two inset basins and a long mirror.
    with at(-2.388,12.73,0,pi/2):
        for side in (-1,1):
            with at(side*.505,0,0):_basin()
        box('dr_counter',0,-.319,.704,2.027,.048,.231,bevel=.009)
        box('dr_counter',0,.314,.922,2.019,.049,.131)
        box('dr_counter',-1.01,-.005,.457,.096,.671,.823,bevel=.009)
        box('collision',0,0,.453,2.042,.691,.906,solid=True)
        box('dr_clearMirror',0,.281,1.701,2.014,.022,1.323)
        for x in (-1.008,1.008):
            box('dr_chrome',x,.273,1.701,.016,.041,1.347,detail=1)
        for z in (1.042,2.36):
            box('dr_chrome',0,.276,z,2.029,.037,.015,detail=1)
        for x in (-.737,.596):
            for y in (.035,.244):
                for z in (1.181,1.281):
                    rod('dr_chrome',(x-.22,y,z),(x+.22,y,z),.009,9,detail=1)
            for dx in (-.219,.219):
                for z in (1.181,1.281):
                    rod('dr_chrome',(x+dx,.043,z),(x+dx,.326,z),.009,9,detail=1)
            for dx in lin(-.16,.16,4):
                path('dr_chrome',[(x+dx,.096,1.181),(x+dx,.096,1.126),(x+dx,.067,1.126),
                                  (x+dx,.067,1.151)],.005,6,detail=2)
    # Two mint stands with one shelf per resident. The first is pictured
    # beside the wash counter, the second is placed by the opposite return.
    for xx in (-2.052,-.047):
        inst('dr_trolley',xx,14.193,0)
    # Two groups of three towel hooks in the enclosed wash balcony.
    for x,y,ang in ((-2.002,11.409,pi),(-2.692,14.197,pi/2)):
        with at(x,y,0,ang):
            for dx in (-.344,0,.344):
                box('white',dx,-.008,1.758,.054,.018,.077,bevel=.006,detail=1)
                path('dr_chrome',[(dx,-.019,1.75),(dx,-.061,1.717),
                                  (dx,-.071,1.754)],.0062,7,detail=1)
    # Ceiling clothes rail and spare hangers.
    rod('dr_chrome',(-2.681,13.736,2.584),(.30,13.736,2.584),.019,12)
    for x in (-2.611,.25):
        cyl('dr_chrome',x,13.736,2.737,.015,.306,12)
        cyl('dr_chrome',x,13.736,2.893,.046,.025,12)
    for i in range(3):
        with at(-1.568+i*.109,13.736,2.557,(-.28,.15,.53)[i]):
            path('dr_mintDark',[(-.187,0,-.219),(-.192,0,-.198),(0,0,-.099),(.192,0,-.198),
                                (.187,0,-.219),(-.187,0,-.219)],.0061,7,detail=2)
            path('dr_chrome',[(0,0,-.099),(0,0,.011),(.011,0,.046),(.047,0,.046),(.062,0,.022)],
                 .004,6,detail=2)


def _wash_trolley():
    for x in (-.224,.224):
        for y in (-.184,.184):
            cyl('dr_mint',x,y,.406,.018,.752,10)
            ball('d_window',x,y,.032,.032,n=8,detail=2)
    for j in range(3):
        z=.108+j*.325
        box('dr_mint',0,0,z,.498,.42,.038,bevel=.014)
        cyl('dr_mintDark',0,0,z+.074,.149,.128,22,r2=.194)
        cyl('dr_mint',0,0,z+.143,.205,.022,22)
        cyl('dr_mintDark',0,0,z+.157,.181,.009,22)
    box('collision',0,0,.462,.512,.442,.924,solid=True)


def _wash_window():
    y=ROOM_D-.061
    # Opaque lower wall and return, through-opening above it.
    box('dr_wetWall',0,y,.261,ROOM_W,.121,.522,solid=True)
    box('dr_wetWall',0,y,3.27,ROOM_W,.121,.98,solid=True)
    for x in (-2.589,2.589):
        box('dr_wetWall',x,y,1.652,.513,.121,2.263,solid=True)
    box('glass',-.985,y,1.651,2.712,.02,2.258,solid=True)
    box('dr_opaline',1.354,y,1.651,1.966,.02,2.258,solid=True)
    for xx in (-2.337,-1.588,-.924,-.287,.366,1.353,2.337):
        box('dr_glassFrame',xx,y,1.65,.062,.109,2.321)
    for zz in (.53,2.139,2.789):
        box('dr_glassFrame',0,y,zz,4.721,.113,.068)
    box('dr_counter',0,y-.059,.495,4.826,.259,.068,bevel=.012)
    for x in lin(-2.282,2.282,34):
        cyl('dr_glassFrame',x,y-.176,.883,.008,.722,7,detail=1)
    rod('dr_glassFrame',(-2.35,y-.176,1.244),(2.35,y-.176,1.244),.019,12)
    # Heavy rose curtain placed to one side of an operable casement.
    for cx,w in ((-1.378,.859),(.19,.306)):
        verts=[];faces=[];N=ceil(w/.009)
        for i in range(N+1):
            u=i/N;x=cx+w*(u-.5)
            for j in range(7):
                v=j/6
                amt=w*.022*sin(pi*v)
                fold=sin(u*pi*2*round(w/.087)+.157*sin(v*3*pi))
                z=.393+v*2.433+.013*fold*(1-v)
                verts.append((x+(u-.5)*amt,y-.31+.046*fold-.025*(1-v),z))
                if i and j:
                    q=7*i+j;faces.append((q-8,q-1,q,q-7))
        mesh('dr_rose',verts,faces,smooth=True)
        for x in lin(cx-w/2+.026,cx+w/2-.026,ceil(w/.081)):
            rod('dr_rosedark',(x,y-.31,2.802),(x,y-.31,2.878),.009,7,detail=2)
    rod('dr_chrome',(-2.307,y-.313,2.86),(.369,y-.313,2.86),.0145,12)


def _washroom():
    box('dr_wetFloor',0,13.142,.014,5.555,3.493,.028)
    for x in lin(-2.702,2.702,10):box('d_plinth',x,13.142,.029,.006,3.46,.002,detail=2)
    for y in lin(11.493,14.493,6):box('d_plinth',0,y,.029,5.499,.006,.002,detail=2)
    for x in (-2.713,2.713):
        box('dr_wetWall',x,13.111,1.68,.038,3.382,3.36)
        for z in lin(.36,2.76,5):box('d_belt',x*.992,13.111,z,.005,3.382,.006,detail=2)
    box('ceiling',0,13.102,2.936,5.543,3.381,.08)
    for x in lin(-2.40,2.4,9):
        box('d_rim',x,13.102,2.896,.012,3.377,.007,detail=1)
    for y in lin(11.605,14.605,6):
        box('d_rim',0,y,2.896,5.513,.012,.007,detail=1)
    box('light',-.966,12.526,2.882,.571,.574,.027)
    light(-.966,12.511,2.852,40,'#f4fffd',.574,sy=.577,when='always')
    _wash_window()
    _wash_station()
    # Divided wet rooms beyond the wash counter.
    for lo,hi in ((11.395,11.741),(12.732,13.421),(14.412,14.82)):
        box('dr_wetWall',.408,(lo+hi)/2,1.453,.096,hi-lo,2.906,solid=True)
    box('dr_wetWall',.408,13.119,2.581,.096,3.397,.606,solid=True)
    box('dr_wetWall',1.574,13.066,1.447,2.245,.094,2.894,solid=True)
    for y in (12.2365,13.9165):
        door(.408,y,.029,.991,2.251,rz=-pi/2,style='white',hinge='left',opened=.14,label='开隔间门')
        box('light',1.674,y,2.884,.244,.316,.025)
        light(1.674,y,2.847,15,'#fafafa',.297,when='always')
        box('dr_chrome',1.733,y,.033,.114,.118,.008,detail=1)
        for i in range(6):box('d_window',1.697+i*.014,y,.041,.006,.082,.008,detail=2)
    # Fixtures use conservative, indicative proportions.
    with at(2.442,12.242,0,pi*.5):
        box('ceramic',0,.127,.614,.443,.227,.41,bevel=.054,solid=True)
        ball('ceramic',0,-.18,.248,.218,sy=.333,sz=.182,n=18)
        box('ceramic',0,-.081,.152,.328,.412,.264,bevel=.082,solid=True)
        cyl('dr_chrome',0,.114,.829,.033,.023,18,detail=2)
        box('ceramic',0,-.194,.415,.395,.537,.069,bevel=.027,solid=True)
    x=2.526;y=13.851
    for q in (-.09,.09):
        rod('dr_chrome',(2.711,y+q,1.075),(x,y+q,1.075),.025,12)
    rod('dr_chrome',(x,y-.14,1.075),(x,y+.14,1.075),.031,12)
    path('dr_chrome',[(x,y,1.075),(x,y,2.107),(x-.081,y,2.186),(x-.395,y,2.186),
                      (x-.421,y,2.134)],.017,10)
    cyl('dr_chrome',x-.421,y,2.119,.105,.034,22)
    cyl('d_louvre',x-.421,y,2.099,.095,.009,22,detail=2)
    path('dr_chrome',[(x,y+.05,1.073),(x-.088,y+.18,.706),(x-.097,y+.251,.644),
                      (x-.096,y+.318,.724),(x,y+.363,1.672)],.008,7,detail=2)
    box('dr_chrome',x,y+.363,1.694,.069,.091,.148,bevel=.018,detail=2)


def _threshold(y,w,*,wood=False):
    for s in (-1,1):
        box('dr_locker' if not wood else 'oak',s*(w/2+.043),y,1.151,.087,.213,2.302)
    box('dr_locker' if not wood else 'oak',0,y,2.341,w+.175,.213,.079)


def _partition(y,opening,width,*,window=False):
    for a,b in ((-2.744,opening-width/2),(opening+width/2,2.744)):
        box('ivory',(a+b)/2,y,1.147,b-a,.127,2.294,solid=True)
        box('d_plinth',(a+b)/2,y,.055,b-a,.161,.11)
    if window:
        box('dr_opaline',0,y,2.534,5.448,.025,.486,solid=True)
        for x in lin(-2.714,2.714,8):box('frame',x,y,2.537,.042,.11,.492)
        for z in (2.296,2.782):box('frame',0,y,z,5.468,.123,.038)
        box('ivory',0,y,3.263,5.488,.127,.961,solid=True)
    else:box('ivory',0,y,3.014,5.49,.127,1.44,solid=True)
    with at(opening,0,0):_threshold(y,width)


def _room():
    part('致远楼 · 六人间复原样板')
    with at(ROOM_X,ROOM_Y,G):
        box('terrazzo',0,ROOM_D/2,.003,ROOM_W,ROOM_D,.006)
        for side in (-1,1):
            x=side*(ROOM_W/2-.06)
            box('ivory',x,ROOM_D/2,1.87,.12,ROOM_D,3.74,solid=True)
            box('d_plinth',x-side*.064,ROOM_D/2,.065,.026,ROOM_D,.13)
        box('ceiling',0,ROOM_D/2,3.726,ROOM_W-.24,ROOM_D,.048)
        box('d_belt',0,.062,3.519,5.566,.124,.437,solid=True)
        for side in (-1,1):
            x=side*1.692
            box('dr_opaline',x,.041,1.677,2.078,.028,3.221,solid=True)
            for z in (.185,2.314,3.264):box('d_window',x,.038,z,2.114,.136,.075)
            for dx in (-1.037,-.354,.354,1.037):
                box('d_window',x+dx,.039,1.743,.069,.134,3.08)
            box('d_belt',x,.055,.092,2.10,.157,.184)
        _threshold(.041,1.288)
        box('dr_opaline',0,.052,2.827,1.293,.05,.895,solid=True)
        box('d_window',0,.042,3.279,1.488,.141,.073)
        door(0,.041,.008,1.288,2.298,style='glass',opened=.96,label='开宿舍门')
        _partition(3.499,0,1.20)
        door(0,3.499,.008,1.20,2.298,style='blue',opened=.96,label='开寝室门')
        _partition(11.33,-.827,1.059,window=True)
        door(-.827,11.33,.019,1.059,2.295,style='white',opened=.975,swing=-1,label='开盥洗室门')
        for i in range(2):
            y=1.347+.809*i
            inst('dr_locker',2.391,y,.006,-pi/2)
            for j in range(3):
                # Viewed from the aisle, +Y is left and +Z is up.
                text3d(f'{2*(2-j)+2-i:02d}',2.080,y+.282,.586+.650*j,
                       .090,.043,'dr_teal',-pi/2,font='mono',detail=2)
        for sign in (-1,1):
            box('dr_bunk',-1.795,1.722+sign*.643,.213,.391,.038,.416,solid=True)
        box('oak',-1.795,1.722,.448,.442,1.478,.051,solid=True,bevel=.018)
        interact('seat',-1.653,1.72,1.643,yaw=-pi/2)
        # The shared tender specifies 2,040 four-bed sets, 1,960 + 80
        # two-bed sets and 4,080 three-door cabinets. This six-place layout
        # matches that ratio; the location in this room is an interpretation.
        for j,(x,y,r) in enumerate(((-2.106,5.058,0),(-2.106,7.558,0),(2.112,5.998,pi))):
            access=1 if j!=1 else -1
            inst('dr_bunk'+str(j%2),x,y,.008,r)
            with at(x,y,.008,r):
                inst('dr_shoes',.139,0,0,pi/2)
                if j!=1:inst('dr_steps',0,1.250,0)
                if j==2:
                    for dx in (-.415,.415):
                        box('dr_bunk',dx,1.535,.790,.070,.070,1.580,bevel=.006)
                    box('dr_bunk',0,1.535,1.565,.842,.031,.030,bevel=.007)
                for level,sy in enumerate((-.603,.603)):
                    number=f'{2*j+level+1:02d}'
                    text3d(number,.442,sy,.255,.079,.044,'dr_teal',pi/2,font='mono',detail=2)
                    text3d(number,.459,-.729*access,_BED_RAILS[level],.081,.037,'white',
                           pi/2,font='mono',detail=2)
        inst('dr_desk',2.365,8.774,.006,-pi/2)
        for y in (8.31,9.295):interact('chair',1.697,y,.472,rz=-pi/2)
        interact('book',2.285,8.507,.802)
        # High wall-mounted air conditioner.
        inst('dr_ac',.94,11.107,2.775)
        path('cream',[(1.443,11.125,2.771),(1.622,11.125,2.609),
                      (1.622,11.125,2.483),(1.64,11.296,2.441)],.035,10,detail=1)
        for x,y in ((0,1.818),(0,4.80),(0,9.673)):
            box('white',x,y,3.636,1.238,.279,.102,bevel=.013)
            box('light',x,y,3.581,1.191,.246,.018)
            light(x,y,3.535,54,'#fff8e9',1.18,sy=.322,when='always')
        rod('white',(0,7.137,3.217),(0,7.137,3.70),.025,12)
        cyl('white',0,7.137,3.657,.099,.094,18)
        interact('fan',0,7.137,3.201,radius=.69)
        box('white',1.046,3.408,1.273,.16,.038,.135,detail=1)
        box('d_rim',1.046,3.376,1.273,.114,.037,.092,detail=1)
        interact('switch',1.046,3.343,1.273,radius=10)
        _dress_room()
        _washroom()
        view('dorm_room','六人间样板',(.181,3.967,1.636),(-.211,8.362,1.266),
             fov=94,area='学生公寓',note='床面按新生须知取 1.90 × 0.90 米。双连床、步梯柜和鞋架参考采购图，六人间位置与摆法为推测。')
        view('dorm_wash','双台盆盥洗区',(-.080,11.751,1.657),(-1.789,13.401,1.40),
             fov=91,area='学生公寓',note='双台盆、镜面、挂衣架、粉色布帘和置盆架参考新校区启用时的报道照片。')



def _foliage(rng,s,x,y,z,height,spread=1,detail=1):
    x,y,z=pt(x,y,z)
    S.setdefault('flora',[]).append([s,x,y,z,height,rng.uniform(0,2*pi),
                                      rng.uniform(-.035,.035),spread,detail])


def _stone():
    part('学生公寓 · 题字石')
    with at(-13.26,209.8,0,.376):
        # A slightly raised planted bed between the white pots and the rock.
        # Large curved corners of the stone stay exposed above the soil.
        box('d_plinth',-.85,-.412,.039,13.97,5.935,.078,bevel=.019,solid=True)
        levels=[(-7.79,6.09,-3.326,2.514,.079),(-6.016,5.507,-2.103,1.912,.231),
                (-5.141,4.963,-1.295,1.031,.324)]
        soil=[p for x0,x1,y0,y1,z in levels for p in
              ((x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z))]
        mesh('d_groundcover',soil,[(j*4+i,j*4+(i+1)%4,j*4+(i+1)%4+4,j*4+i+4)
                             for j in range(2) for i in range(4)]+[(8,9,10,11)],smooth=True)
        box('collision',-.21,-.09,.17,11.357,3.624,.259,solid=True)
        # Irregular granite outline as seen in the opening photograph. The polished
        # centre stays planar so the six calligraphic characters remain legible.
        outline=[(-4.041,.315),(-3.955,1.683),(-3.835,2.432),(-3.49,2.557),(-3.093,2.785),
                 (-1.7,2.869),(-.64,3.045),(.231,3.135),(1.04,3.119),(1.31,3.189),
                 (2.57,3.221),(3.41,3.184),(3.76,3.00),(3.925,2.679),(4.013,1.805),
                 (4.098,.349),(3.65,.304),(.77,.319),(-2.86,.287)]
        levels=[(-.916,.952,.947),(-.869,.985,.982),(-.759,1,1),
                (-.441,1.009,1.012),(.375,.977,.942),(.773,.927,.852)]
        vs=[];fs=[]
        rng=random.Random(1207);n=len(outline)
        for j,(y,sx,sz) in enumerate(levels):
            for i,(x,z) in enumerate(outline):
                jitter=0 if j<2 else rng.uniform(-.034,.034)
                vs.append((x*sx+jitter,y+jitter*.48,(z-.29)*sz+.29+jitter))
                if j:
                    i0=n*(j-1)+i;i1=n*(j-1)+(i+1)%n
                    fs.extend([(i0,i1,i1+n),(i0,i1+n,i0+n)])
        vs.extend([(0,-.916,1.527),(0,.773,1.51)])
        base=n*(len(levels)-1)
        for i in range(n):
            k=(i+1)%n
            fs.extend([(len(vs)-2,k,i),(len(vs)-1,base+i,base+k)])
        mesh('d_boulder',vs,fs)
        box('collision',0,-.033,1.618,7.972,1.717,2.777,solid=True)
        for x,word in ((-2.0,'真善美'),(1.005,'精气神')):
            text3d(word,x,-.923,1.655,2.525,1.083,'d_carving',font='brush',depth=.015,detail=0)
        # Oval seal and engraving below the final stroke.
        ball('d_carving',2.963,-.922,1.454,.114,sy=.016,sz=.397,n=16,detail=1)
        box('d_seal',2.963,-.942,1.183,.086,.005,.096,detail=2)
        for i in range(384):
            x=rng.uniform(-7.557,5.889);y=rng.uniform(-3.197,2.348)
            if -4.15<x<4.18 and -.995<y<.97:continue
            overlap=max((-5.14-x)/2.65,(x-4.96)/1.13,(-1.29-y)/2.02,(y-1.03)/1.48,0)
            z=.30-.238*overlap
            s=rng.choice(('tuft','sedge','border','tuft','sedge','border'))
            _foliage(rng,s,x,y,z,rng.uniform(.135,.238),rng.uniform(1.406,2.11),2)
        for x in (-6.16,-5.25,-4.72,4.65,5.14):
            _foliage(rng,'boxwood',x,.48,.208,rng.uniform(.51,.818),1.18,1)
    # Young columnar trees in the narrow bed in front of the entrance.
    for x,y,h,kind,spread in ((-24.71,202.84,6.95,'sap',.69),
                              (-22.46,205.27,5.34,'column',.67),
                              (-19.68,207.17,4.19,'cloud',1.09),
                              (-8.63,214.52,5.21,'cloud',1.26)):
        box('d_bed',x,y,.024,1.481,1.53,.045,bevel=.019)
        _foliage(rng,kind,x,y,.031,h,spread,0)
        cyl('collision',x,y,1.497,.134,2.981,solid=True)
        for k in range(3):
            a=2*pi*k/3+.37
            rod('wood',(x+.629*cos(a),y+.627*sin(a),.05),
                (x+.094*cos(a),y+.095*sin(a),1.985),.027,8,detail=1)
        for j in range(8):
            _foliage(rng,rng.choice(('border','sedge')),x+rng.uniform(-.678,.67),
                     y+rng.uniform(-.665,.668),.036,rng.uniform(.214,.382),1,2)
    for i,(x,y) in enumerate(((-25.17,201.021),(-23.716,201.79))):
        cyl('white',x,y,.232,.477,.464,24,r2=.543,solid=True)
        cyl('white',x,y,.455,.560,.034,24)
        cyl('d_bed',x,y,.477,.505,.024,24)
        rng=random.Random(2026+i)
        _foliage(rng,'hedge' if i else 'boxwood',x,y,.458,.65 if i else .576,1.23)
    view('dorm','致远楼与题字石',(-5.78,196.28,1.623),(-21.36,208.11,6.12),fov=93.64,
         area='学生公寓',note='浅色山墙、金色楼名和“真善美 精气神”题字见校园照片。位置按图估算。')
    view('yaxian','雅娴楼转角',(-34.84,302.01,1.622),(-47.63,282.26,11.151),fov=90,
         area='学生公寓',note='参考金字山墙、灰色遮阳百叶与架空柱廊的实景。其余外墙参照同组建筑补全。')



def _south_return():
    """At the corner the open second-storey gallery turns into two full
    occupied levels beneath the louvred upper wall."""
    with at(-39,282,0,pi):
        a=11.24;b=73.99;n=17;pitch=(b-a)/n
        # The ground-floor lawn starts just beyond the return wall.
        box('d_staff',(a+b)/2,1.473,4.00,b-a,1.87,7.62,solid=True)
        for j in range(2):
            z=G if j==0 else F2
            box('d_belt',(a+b)/2,.207,z+.085,b-a,.723,.245)
            for i in range(n):
                x=a+(i+.5)*pitch
                side=1 if (i+j)%2 else -1
                inst('dormFront'+str((i*3+j)%4+4*j),
                     x-(.027 if j else .368)*side,.385,z+.483)
                if i+1<n and (i+j)%2:
                    inst('dormVents',a+(i+1)*pitch,-.05,z+.14)
                    inst('dormAc',a+(i+1)*pitch,.302,z+.84,detail=1)
            for x in (a+.066,b-.066):
                box('d_belt',x,.202,z+1.819,.244,.783,3.64)
        box('d_belt',a+.18,1.237,4.036,.373,2.79,7.82,solid=True)
        box('d_belt',b-.18,1.237,4.037,.371,2.79,7.82,solid=True)
        for x in lin(a+.381,a+.957,7):
            box('d_louvre',x,-.087,1.998,.027,.134,3.343,rz=.136,detail=1)
    box('d_bed',-78.37,284.008,.08,53.23,2.335,.165)
    box('granite',-78.37,285.21,.108,53.38,.138,.22,solid=True)
    rng=random.Random(121)
    # Irregularly pruned low foliage breaks up the edge and hides the soil strip.
    for j in range(107):
        x=-104.48+j*.492
        y=283.42+rng.random()*.894
        _foliage(rng,rng.choice(('hedge','boxwood','hedge')),x,y,.159,
                 rng.uniform(.651,.948),rng.uniform(1.14,1.411),1)
        for k in range(2):
            _foliage(rng,rng.choice(('tuft','sedge','border')),x+rng.uniform(-.20,.18),
                     284.59+.208*k,.159,rng.uniform(.22,.407),1.1,2)
    for x in (-55.7,-60.81,-68.54,-76.1,-83.6,-90.38,-98.74):
        _foliage(rng,'sap',x,283.69,.156,rng.uniform(3.713,5.156),.78,1)
        cyl('collision',x,283.69,1.57,.103,2.94,solid=True)


def _dress_room():
    # Ground-room wall and floor details, including the strip of pale ceramic
    # leading from the raised gallery towards the shared washroom.
    mat('dr_grout','#ADADA5',.76,kind='plain')
    mat('dr_fibre','#C0C7C6',.87,kind='textile',scale=.29)
    mat('dr_towel','#759AA4',.9,kind='textile',scale=.28)
    mat('dr_bag','#485D6E',.79,kind='textile',scale=.24)
    mat('dr_bagPiping','#667889',.74,kind='textile',scale=.22)
    for x in lin(-2.4,2.4,9):
        box('dr_grout',x,5.681,.0067,.004,11.203,.0014,detail=2)
    for y in lin(.238,11.038,19):
        box('dr_grout',0,y,.0068,5.439,.004,.0014,detail=2)
    # A pair of fresh towels on hooks facing the wash balcony.
    for j,(x,w,h,m) in enumerate(((-2.346,.307,.669,'dr_fibre'),(-1.658,.317,.794,'dr_towel'))):
        hook_y=11.483
        vs=[];fs=[];n=18
        for i in range(n+1):
            u=i/n
            for t in range(8):
                v=t/7
                dx=(u-.5)*w*(.2+.83*math.sqrt(v))
                dy=(.007+.023*v)*sin(11*pi*u+v)*sin(pi*u)
                z=1.741-v*h+.079*sin(pi*u)*v
                vs.append((x+dx,hook_y+dy,z))
                if i and t:
                    p=8*i+t
                    fs.append((p-9,p-1,p,p-8))
        mesh(m,vs,fs,smooth=True)
    # A single pair tucked beside the foot of the bed.
    with at(-1.438,5.202,.008,.09):
        for delta in (-.071,.071):
            ball('dr_bunkfoot',delta,0,.021,.066,sy=.148,sz=.019,n=12,detail=2)
            ball('dr_shoe',delta,-.033,.055,.064,sy=.109,sz=.055,n=12,detail=2)
            ball('dr_fibre',delta,.029,.089,.048,sy=.058,sz=.014,n=10,detail=2)
            for q in (-.024,0,.024):
                rod('white',(delta-.035,q-.068,.106),(delta+.035,q-.059,.106),.0037,5,detail=2)
    # Small analogue wall clock and thin conduit.
    with at(-2.701,9.659,2.437,pi/2):
        cyl('d_window',0,0,0,.177,.047,40,rx=pi/2,detail=1)
        cyl('white',0,-.026,0,.158,.009,40,rx=pi/2,detail=1)
        for i in range(12):
            a=i*pi/6
            rod('ink',(.128*cos(a),-.034,.128*sin(a)),(.144*cos(a),-.034,.144*sin(a)),.0035,5,detail=2)
        for a,r in ((.81,.131),(2.811,.098)):
            rod('ink',(0,-.038,0),(r*cos(a),-.038,r*sin(a)),.0045,6,detail=1)
        cyl('red',0,-.043,0,.009,.01,12,rx=pi/2,detail=2)
    for x,y in ((-2.709,4.293),(-2.709,9.194),(2.709,8.52)):
        box('white',x,y,.894,.036,.161,.124,bevel=.004,detail=1)
        for dy in (-.041,.043):
            for dz in (-.015,.018):
                box('d_window',x*.992,y+dy,.894+dz,.012,.012,.006,detail=2)
    # A dark school bag hangs on the side of the desk.
    with at(2.321,9.957,.335,.154):
        box('dr_bag',0,0,0,.317,.188,.452,bevel=.065,detail=1)
        box('dr_bagPiping',0,-.099,-.071,.277,.073,.203,bevel=.032,detail=1)
        box('dr_bag',0,-.137,-.009,.208,.009,.018,detail=2)
        path('dr_bag', [(-.068,.009,.207),(-.051,.009,.287),(.051,.009,.287),(.068,.009,.207)],.013,7,detail=1)
        for x in (-.106,.106):
            path('dr_bagPiping',[(x,.085,.141),(x,.151,.081),(x,.135,-.13),(x,.086,-.19)],.013,7,detail=1)


def build():
    _palette()
    _room_palette()
    _proto_defs()
    _room_protos()
    _residences()
    _room()
    _stone()
    import quarters
    quarters.build()


if __name__=='__main__':
    build()
    report()

