"""Final camera passes. Time and distance are seconds and metres.
High crane on a circular track → lower canopy → pedestrian → micro → evening.
Render the elements at 24 frames/s. The jet macro uses 96 Hz source time.
"""
from pathlib import Path
from sequence import Take,D,A,B,FPS
from insert import edit as firstcut
from math import pi,cos,sin,radians
# Names used only by special physical cameras refer to an existing object.
alias={'cascade':'spring','glassfall':'sash','distant':'aerial_axis'}
inserts=[
    ('intro',Take('overall',8.5,A,56.8,(396,-15,236),(295,-70,171),(7,163,4),(6,123,8),.684,cue='sky',arch=(8.,-5.,3.3),absolute=True)),
    ('overall',Take('roofs',5,A,64,(-123,-67,72),(-76,-48,51),(-4,92,5),(3,65,9),.855,cue='sky',arch=(-2.16,-1.6,1.62),absolute=True)),
    ('spring',Take('cascade',3,D,33,(2.093,11.11,.52),(2.256,11.446,.301),(1.421,11.76,.583),(1.443,11.746,.223),.687,4.,(.968,.876),cue='water',arch=(.022,-.012,.042),absolute=True)),
    ('bike',Take('houde_plaza',3.5,D,71,(-2.35,-.42,-.052),(-.09,-1.02,.122),(.723,.228,.227),(.521,.527,.186),.803,5.6,(7.6,6.98),cue='court',arch=(-.041,-.15,-.022))),
    ('teach_match',Take('teach_bridge',4,D,74,(-.86,2.31,1.34),(-5.34,-1.57,-.17),(2,2,.56),(12,-5.3,-2.74),.861,cue='gallery',arch=(.29,.11,-.11))),
    ('teach_corridor',Take('classcard',2.5,D,62,(-.454,.013,-.094),(.176,.073,-.036),(-.226,.005,.016),(.082,.02,-.025),1.022,4.8,(1.431,1.15),cue='gallery')),
    ('class_window',Take('director',3.5,D,72,(-.42,.171,-.09),(.25,-.424,.221),(-.27,-.14,.02),(1.26,.437,.07),1.11,6.7,(.915,3.1),cue='room')),
    ('prep',Take('tea',2.5,D,47,(35.023,23.674,1.498),(34.749,24.101,1.329),(33.984,24.139,1.181),(33.981,24.593,1.202),.881,4.8,(1.17,.908),cue='room',absolute=True,arch=(.032,.023,-.025))),
    ('laboratory',Take('lab_taps',3,D,53.2,(49.007,72.933,5.828),(48.762,73.615,5.336),(48.712,73.792,5.232),(48.617,73.787,5.386),1.046,10.2,(1.094,.258),cue='room',arch=(-.081,-.042,.093),absolute=True)),
    ('sancai',Take('piano',3.5,D,59,(-.648,.213,-.47),(.418,.156,-.341),(-.231,-.023,.022),(.13,-.059,-.008),1.026,3.4,(1.18,1.244),cue='room',arch=(.08,-.155,-.072))),
    ('lecture',Take('growth',3.5,D,70,(-.638,-1.857,-.24),(.87,1.652,.12),(1.156,-.76,-.664),(-.163,-.6,.153),.838,cue='court',arch=(-.15,-.045,.109))),
    ('growth',Take('sandplay',2.75,D,42,(-.062,-.121,-.263),(-.188,.264,-.374),(.043,-.12,.014),(.072,.038,-.069),1.03,4.1,(1.371,.872),cue='room')),
    ('teach_open',Take('glassfall',3.25,'rain',52.6,(-46.897,38.916,10.108),(-46.531,39.007,9.961),(-46.886,39.201,10.104),(-46.524,39.201,9.961),1.03,5.4,(.285,.194),cue='rain',arch=(-.001,.031,.002),absolute=True)),
    ('arena',Take('commencement',3.5,A,45,(-.08,-.318,-.471),(.377,.441,-.208),(-.351,.12,-.226),(.193,-.14,.158),1.097,5.6,(4.283,3.471),cue='sport',arch=(.23,.05,.01))),
    ('track',Take('stand_match',3.5,A,37.4,(-1.249,-1.67,-.241),(1.611,1.922,.066),(-.396,-.636,-.151),(1.56,.419,.652),.897,cue='field')),
    ('aerial_axis',Take('distant',4.5,B,62,(-1,-59,40),(-7,-92,58),(0,79,-7),(0,101,-9),.975,cue='evening',arch=(1.27,.2,1.6),absolute=True))
]
shots=[s for _,s in inserts]
def timeline():
    frame=0
    for i,s in enumerate(shots):
        yield i,s,frame,frame+s.count
        frame+=s.count
def edit():
    collection={'film':Path('film/finaltakes')}
    tail={key:t for (key,_),t in zip(inserts,timeline())}
    t=0
    for n,s,_,_,directory,original in [(None,None,None,None,None,None)]+list(firstcut()):
        anchor='intro'
        if s:
            anchor=s.name
            yield n,s,t,t+s.count,directory,original
            t+=s.count
        while anchor in tail:
            j,extra,start,stop=tail[anchor]
            yield 200+j,extra,t,t+extra.count,collection['film'],start
            t+=extra.count
            anchor=extra.name
def master():
    for k,s,x,y,_,_ in edit():yield k,s,x,y
if __name__=='__main__':
    result=list(master())
    assert (len(result),result[-1][-1])==(58,5760)
    for i,s,start,end in result:print(i,s.name,s.mode,start/FPS,end/FPS)
