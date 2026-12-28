"""An original campus film, master timing in frames at 24 fps.
The camera coordinates are in the model's local metres. Relative moves are
specified relative to the calibrated still, preventing scene/film drift.
"""
from dataclasses import dataclass
from math import sin,pi
FPS=24
Z=(0.,0.,0.)
@dataclass
class Take:
    name:str
    duration:float
    mode:str
    fov:float
    a:tuple=Z
    b:tuple=Z
    c:tuple=Z
    d:tuple=Z
    ev:float=.76
    aperture:float=0
    focus:tuple=()
    cue:str='court'
    arch:tuple=Z
    absolute:bool=False
    @property
    def count(self):return round(self.duration*FPS)

D='day';A='gold';B='blue'
# Camera start, end, points of interest at both ends, exposure compensation.
# All work is animated in world space with a real lens.
shots=[
 Take('gate_drone',7,A,78,(-10.2,-10.8,5.8),(3.2,.6,-1.5),(-4,-1,3),(1,0,-.8),.92,cue='sky',arch=(0,.75,1.22)),
 Take('wall',4,D,55,(-2.31,.18,.15),(1.32,-.21,.32),(-1.,.22,-.23),(1.15,.49,.18),.76,5.6,(14,14),cue='entry'),
 Take('arrival',5.5,D,75,(-2.65,-8.07,1.39),(-1.17,1.59,1.85),(-2.65,14.6,2.02),(.72,20.2,3.19),.86,cue='gate',absolute=True),
 Take('motto',4.5,D,73,(1.55,.54,.09),(-2.35,-.83,.37),(.86,-.43,-.15),(-.61,1.41,.16),.78,cue='springfar'),
 Take('spring',3.5,D,51,(.39,-.63,-.79),(-.23,.86,-.65),(.23,.16,.00),(-.86,.64,.07),.80,2.3,(2.52,3.07),cue='water'),
 Take('axis',5,D,74,(-2.12,-1.2,-.20),(-2.3,12.7,.18),(2.06,0,-.25),(2.17,25,1.72),.87,cue='springfar'),
 Take('teach_match',5,D,70,(-.27,5.4,1.64),(.83,-11.,-2.64),(1.6,18.,-6.2),(9.2,-23.,4.5),.76,cue='court',arch=(-.25,0,.48)),
 Take('teach_corridor',4,D,68,(1.72,.15,-.22),(-4.1,-.28,.21),(3.4,-1.1,-.4),(-2.6,1.57,.37),.92,cue='gallery'),
 Take('class_front',5,D,67,(-.41,-.36,-.46),(1.62,.52,.06),(-.24,-.31,.11),(.31,.43,.52),.898,5.6,(7.1,6.37),cue='room'),
 Take('class_notes',4,D,37,(-.17,.08,-.28),(.10,-.035,-.16),(-.08,-.02,.012),(.07,-.04,-.008),1.14,4.,(.922,1.03),cue='page'),
 Take('class_window',4.5,D,67,(.25,.09,.04),(1.95,.66,-.11),(-.9,.18,.19),(1.01,-.35,-.35),.873,3.5,(4.42,5.4),cue='room'),
 Take('bridge',4.5,D,71,(-1.17,-.01,.03),(3.11,-.18,-.03),(-1.,-7,-.31),(2,2,1.43),.8,cue='court'),
 Take('prep',3.5,D,72,(-.07,-.05,-.13),(-.62,.19,.043),(-.27,-.24,.06),(.23,.22,.11),1.04,cue='room'),
 Take('museum',4.5,D,77,(.0,-.55,-.33),(3.73,.57,.14),(.08,-.81,-.51),(1.2,.43,.22),1.08,cue='hall'),
 Take('globe',4.5,D,51,(.07,-.64,-.085),(.23,.46,-.36),(.04,-.16,-.04),(0,.08,.18),1.09,3.5,(1.66,1.45),cue='earth',arch=(.05,-.03,.13)),
 Take('cradle',3.5,D,53,(-.07,.04,-.34),(.37,-.17,-.39),(-.13,.061,.005),(.061,.1,.006),1.28,5.,(1.32,1.48),cue='cradle'),
 Take('laboratory',3.5,D,69,(-.18,-.34,-.30),(1.64,.27,-.17),(-.1,-.1,.46),(.38,-.69,.31),1.12,3.5,(6.,5.),cue='room'),
 Take('sancai',3.5,D,59,(-.164,.03,-.15),(.156,.09,-.07),(-.081,0,.026),(.059,-.034,.029),.89,4.4,(1.47,1.47),cue='room'),
 Take('reading',4,D,67,(-.23,-.49,-.29),(1.27,.61,-.03),(-.06,-.66,.11),(.2,.3,.12),.88,4.2,(8.1,7.6),cue='room'),
 Take('lecture',4,D,47,(.67,-.13,.41),(-.7,1.22,-.38),(.11,.61,.22),(-.45,-.27,-.18),1.18,cue='hall'),
 Take('love',4,D,65,(2.4,.51,-.26),(-1.77,-1.28,.46),(.31,-.12,-.36),(-.21,.74,.42),.71,cue='court'),
 Take('dorm',3.5,D,81,(1.36,2.63,-.21),(-1.41,-.19,.65),(-.54,.24,-.91),(.11,-.33,.49),.73,cue='court'),
 Take('dining',3.5,D,68,(.07,-2.77,-.13),(3.28,1.91,.41),(-.43,.27,-.06),(.46,.1,.53),.79,cue='court'),
 Take('food',4,D,70,(-1.28,.24,-.32),(1.24,-.32,.02),(-.39,-.34,-.08),(.56,.37,.12),1.28,cue='dining'),
 Take('gym',4,A,68,(-1.1,2.,-.12),(4.7,-.74,1.42),(-.78,-.24,.41),(.49,.31,2.15),.92,cue='court'),
 Take('gym_high',4.5,A,72,(-.27,.11,-.13),(2.8,-.67,.11),(.0,-.68,-.21),(-.47,.24,.24),1.34,cue='hall'),
 Take('arena',4,A,66,(.82,-.67,-.63),(2.91,2.1,.01),(-1.15,-.58,-.02),(.08,-1.69,.84),1.26,cue='sport'),
 Take('hoops',4,A,62,(39.52,233.54,1.22),(41.32,234.64,1.10),(46.1,236.9,2.96),(46.1,237.5,1.44),1.19,5.6,(7.1,5.42),cue='hoops',absolute=True),
 Take('track',4.5,A,72,(.94,-1.7,-1.18),(-.17,12.83,.05),(-1.17,1.52,-1.91),(.04,14.42,5.22),.95,cue='field'),
 Take('field_match',5.5,A,67,(1.29,-.48,.53),(9.62,-7.4,14.71),(-.98,-.23,2.57),(-2.6,-11.5,1.7),.92,cue='field',arch=(.11,.16,-1.32)),
 Take('returning',6,A,67,(26,3,19),(-8,-8,-6),(28,12,-14.7),(17.21,6,-12.83),.88,cue='sky',arch=(1.7,-.4,1.08)),
 Take('class_south',4.5,B,65,(-.66,-.31,-.21),(.01,-.02,.05),(-.32,1.,.52),(.33,.39,.4),1.242,cue='eveningroom'),
 Take('aerial_axis',7,B,64,(.31,6.06,.19),(-1.04,-26.54,10.81),(-.35,9.44,.38),(.86,-9.56,-13.83),1.15,cue='evening',arch=(.32,-.45,-1.17))
]
def timeline():
    start=0
    for index,shot in enumerate(shots):
        yield index,shot,start,start+shot.count
        start+=shot.count
if __name__=='__main__':
    import sys,json
    print(json.dumps([dict(shot=i,key=sh.name,sound=sh.cue,mode=sh.mode,start=a,end=b) for i,sh,a,b in timeline()]))
