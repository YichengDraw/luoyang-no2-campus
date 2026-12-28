"""Close-up viewpoints for physical interactions, plus architectural foregrounds."""
from geom import *
def build():
    view('lesson_book','手边的课本',(-48.720,33.846,10.2),(-48.10485,34.582,9.355),fov=52,
         area='求真楼 · 三层',note='抬起桌上的书，放到旁边的桌子上。书名、封面和课文为场景创作。')
    view('lesson_light','门旁开关',(-42.837,32.425,10.2),(-43.457,31.436,9.802),fov=60,
         area='求真楼 · 三层',note='按开关，再转身看教室照明。暮蓝时分的变化最明显。')
    view('lesson','互动大屏',(-43.153,33.881,10.2),(-41.719,35.25,10.296),fov=82,
         area='求真楼 · 三层',note='点亮大屏后可继续换页。课件以高中课程为主题制作。')
    view('class_review','课间复习',(-49.746,33.847,10.2),(-48.990,34.582,9.355),fov=43,
         area='求真楼 · 三层',note='从最后一排看摊开的物理课本和练习。桌椅参照课堂实拍，学习资料为创作。')
    view('class_podium','讲台教案',(-42.021,35.173,10.2),(-42.602,35.072,9.800),fov=61,
         area='求真楼 · 三层',note='讲台上的教案、文具及电脑以公开课室照片为基础补绘。')
    view('spring','喷泉池畔',(3.48,11.45,1.615),(1.26,11.9,.593),fov=77,
         area='迎宾广场',note='北门航拍里能看到方池与水柱。对准喷头可以切换水流。')
    view('assembly','毕业典礼',(40.378,239.63,1.8),(45.824,248.1,4.778),fov=92,
         area='体育馆',note='舞台大屏与讲台参考 2025 年毕业典礼照片绘制。地板和球架保留在日常训练状态。')
    # Give the three play views a useful backward step and a slightly wider
    # angle. Their action is immediately in reach on screen at the same time
    # as the target across the court.
    for v in S['views']:
        if v['id']=='hoops':v.update(eye=[46.11,231.99,1.827],target=[46.101,239.02,.255],fov=94,note='脚边的篮球可以拿起。对准篮筐定点投篮，或自行蓄力出手。')
        if v['id']=='basket':v.update(eye=[100.70,94.27,1.66],target=[100.24,102.24,-.027],fov=94,note='沿罚球线拿起篮球，抬头看篮筐。场地数量与颜色参考设计院鸟瞰图。')
        if v['id']=='football':v.update(eye=[125.14,239.605,1.668],target=[126.27,251.88,-2.577],fov=90,note='在足球旁面向球门即可起脚。球门和标线按场地比例估算。')
    for v in S['views']:
        if v['id']=='gate':v['note']='金属字的轮廓取自校门实景。沿着石墙向右，就能走到校门。'
        if v['id']=='class_front':v['note']='双侧黑板、中央大屏与成排吊灯参照开学时的教室实拍。书本和板书为场景设计。'
    # A granular border along the cut stone curb and engraved metal covers.
    hardscape()
def hardscape():
    part('门前 · 石材与铺装细部')
    rnd=random.Random(654)
    u=rnd.uniform
    mat('darkiron','454442',.72,.36,kind='metal',scale=.515)
    mat('grate','585954',.66,.39,kind='steel',scale=.47)
    mat('seam','4F5354',.72,.18,kind='asphalt',scale=.93)
    mat('sandlip','B1A48B',.79,kind='dirt',scale=.76)
    with proto('ironCover'):
        cyl('darkiron',0,0,.0,.402,.007,48)
        cyl('grate',0,0,.004,.354,.006,48)
        for r in [.364,.335,.118]:
            path('darkiron',[(r*cos(a),r*sin(a),.008) for a in lin(0,math.tau,49)],.006,5,detail=2)
        for j in range(-8,9):
            for i in range(-9,10):
                x=i*.036;y=j*.04
                if .129<hypot(x,y)<.322:
                    box('darkiron',x,y,.008,.004,.025,.004,rz=pi/4*(-1 if i%2 else 1),detail=2)
        for a in [0,pi]:
            box('black',cos(a)*.213,0,.010,.024,.054,.003,detail=2)
        text3d('雨水',0,0,.009,.152,.069,'darkiron',rx=-pi*.5,depth=.001,detail=2)
    for x,y in [(-7.03,-11.31),(8.8,-9.73),(-19.55,5.76),(2.77,44.14),(-13.34,51.1),(13.07,96.5),(-24.33,166.42),(19.47,177.32)]:
        inst('ironCover',x,y,.0002 if y<0 else .006,u(-pi,pi),detail=1)
    for x in (-24.98,19.456):
        for j in range(9):
            y=-1.8-j*1.0
            box('darkiron',x,y,.083,.148,.006,.003,detail=2)
    for l in range(20):
        x=-27.46+l*.719
        box('sandlip',x,-2.436,.092,.686,.049,.031,rz=u(-.016,.016),detail=2,bevel=.006)
    for k,c in enumerate(('D3C5A9','8A8172','695B43','9D8F79','4D4B3F')):
        mat('chip'+str(k),c,.85,kind='stone',scale=.113)
    for i in range(560):
        r=u(.005,.018);t=i%4
        x,y=(u(-27.636,-13.287),u(-2.454,-1.376)) if t>0 else (u(-25.03,-24.86),u(-10.515,-2.54))
        z=.084 if t>0 else .0007
        ball('chip'+str(i%5),x,y,z,r,sy=u(.45,1.12)*r,sz=r*u(.26,.61),n=5,detail=3)
