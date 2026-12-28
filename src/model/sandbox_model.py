from geom import *
def build():
    part('试样')
    box('pave',0,0,-.2,300,300,.4,solid=True)
    box('chalk',0,0,1.25,16,.42,2.5,solid=True,bevel=.035)
    text3d('洛阳市第二高级中学',0,-.247,1.31,11,.98,'brass',font='northgate',depth=.081)
    for i,m in enumerate(('concrete','plaster' if False else 'chalk','steel','glass','roof','gold','shadowglass','oak','grass' if False else 'lawn')):
        ball(m,i*1.3-5.2,-2.5,.53,.53,n=48)
    box('tint',0,3,5,12,.05,4)
    for i in range(5):cyl('concrete',i*3-6,3.2,3,.35,6,32)
    box('panel',0,3,6.3,16,4,.6)
    rail((-8,1,6.6),(8,1,6.6))
    door(-8.6,0,0,1.2,2.2,opened=.4)
    text3d('课间十分钟 18:30',0,-.222,.48,2.5,.2,'dark')
    view('test','测试',(-7,-14,2.3),(0,0,1.84),fov=68)
