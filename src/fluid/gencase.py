"""Local free-surface domain around one recirculating flush jet, SI units.
GenCase input for DualSPHysics 6. A dense SPH domain is nested in a full
basin solved separately, with a shallow weir for recirculation at its edge.
"""
from pathlib import Path
import argparse, math
from xml.etree.ElementTree import Element,SubElement as sub,indent,tostring
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('name')
parser.add_argument('--spacing',type=float,default=.005)
parser.add_argument('--height',type=float,default=.82)
parser.add_argument('--duration',type=float,default=1.75)
parser.add_argument('--fps',type=int,default=48)
parser.add_argument('--rate',type=float,default=1.)
parser.add_argument('--radius',type=float,default=.0175)
parser.add_argument('--halfwidth',type=float,default=.327)
parser.add_argument('--kernel',default='WC2')
parser.add_argument('--visco',type=float,default=1.003e-6)
parser.add_argument('--sps',default='SPS')
parser.add_argument('--pulse',action='store_true')
a=parser.parse_args()
g=9.80665
dp=a.spacing
jet=a.radius
rest=.0165
exit_z=rest+.0485
speed=math.sqrt(2*g*a.height)*a.rate
radius=round(a.halfwidth/dp)*dp
zmax=math.ceil(100*(a.height*1.28+exit_z+.16))/100
flow=speed*math.pi*jet**2
div=round(max(dp,rest-(flow/(8*radius*1.70))**(2/3))/dp)
# GenCase positions are particle centres. The nominal water level is midway
# between centres, and the two bottom layers finish one spacing below water.
h=round(rest/dp)
print(f'H={a.height:.4f} m   exit v={speed:.4f} m/s   geometric Q={flow*1000:.4f} L/s  d={dp*1000:.2f} mm  h={h} overflow={div} layers')
case=Element('case')
defs=sub(case,'casedef');const=sub(defs,'constantsdef')
sub(const,'gravity',x='0',y='0',z=str(-g))
def vals(parent,**items):
 for key,v in items.items():
    s=sub(parent,key,value=str(v))
    if key in ('gamma','rhop0','hswl','speedsystem','speedsound'):s.set('auto','false')
vals(const,rhop0=998.2,rhopgradient=1,hswl=rest,gamma=7,speedsystem=speed*1.25,coefsound=10,speedsound=max(55.,speed*12.5),coefh=1.13,cflnumber=.24)
sub(defs,'mkconfig',boundcount='16',fluidcount='16')
geom=sub(defs,'geometry');definition=sub(geom,'definition',dp=str(dp))
def vec(node,key,x,y,z):
    return sub(node,key,x=f'{x:.8f}',y=f'{y:.8f}',z=f'{z:.8f}')
vec(definition,'pointref',0,0,0)
vec(definition,'pointmin',-radius-.05,-radius-.05,-.08)
vec(definition,'pointmax',radius+.05,radius+.05,exit_z+.015)
main=sub(sub(geom,'commands'),'mainlist')
sub(main,'setdrawmode',mode='full')
def box(x0,y0,z0,x1,y1,z1):
    b=sub(main,'drawbox');sub(b,'boxfill').text='solid'
    vec(b,'point',x0,y0,z0)
    vec(b,'size',x1-x0,y1-y0,z1-z0)
sub(main,'setmkfluid',mk='0')
box(-radius+dp,-radius+dp,dp,radius-dp,radius-dp,h*dp)
sub(main,'setmkbound',mk='0')
box(-radius-2*dp,-radius-2*dp,-2*dp,radius+2*dp,radius+2*dp,0)
for s in (-1,1):
    lo,hi=sorted((s*radius,s*(radius+2*dp)))
    box(-radius-2*dp,lo,dp,radius+2*dp,hi,div*dp)
    box(lo,-radius,dp,hi,radius,div*dp)
# Housing of the LED and circular inlet. The top is kept clear of buffer layers.
box(-.034,-.034,dp,.034,.034,max(dp,exit_z-8*dp))
exe=sub(case,'execution')
ino=sub(sub(exe,'special'),'inout')
sub(ino,'memoryresize',size0=str(int(.50*speed/dp)),size=str(int(.13*speed/dp)))
sub(ino,'useboxlimit',value='true')
vals(ino,determlimit=1000,extrapolatemode=1,refillingrate=5)
zone=sub(ino,'inoutzone')
vals(zone,refilling=0,inputtreatment=2,layers=4)
circ=sub(sub(zone,'zone3d'),'circle')
vec(circ,'point',0,0,exit_z)
sub(circ,'radius',v=str(jet))
vec(circ,'direction',.0031,-.0018,1.)
vel=sub(zone,'imposevelocity',mode='1' if a.pulse else '0')
if a.pulse:
    vt=sub(vel,'velocitytimes')
    for i in range(math.ceil(60*a.duration)+2):
        t=i/60
        u=speed*(1.+.014*math.sin(12.97*t)+.009*math.sin(20.87*t+.4)+.003*math.sin(83.85*t))
        sub(vt,'timevalue',time=f'{t:.7f}',v=f'{u:.8f}')
else:sub(vel,'velocity',v=str(speed))
sub(zone,'imposerhop',mode='0')
params=sub(exe,'parameters')
for k,v in dict(Boundary='DBC',StepAlgorithm='SYM',Kernel=a.kernel,ViscoTreatment='LAM',Visco=a.visco,ViscoBoundFactor=1,Turbulence=a.sps,DensityDT='FO',DensityDTvalue=.09,Shifting='NO',CoefDtMin=.05,TimeMax=a.duration,TimeOut=1/a.fps,WrnPartsOut='N',RhopOutMin=720,RhopOutMax=1270).items():
    sub(params,'parameter',key=k,value=str(v))
domain=sub(params,'simulationdomain')
vec(domain,'posmin',-radius-.032,-radius-.032,-.032)
vec(domain,'posmax',radius+.032,radius+.032,zmax)
path=Path(a.name)
path.mkdir(exist_ok=True,parents=True)
indent(case,'  ')
(path/'Jet_Def.xml').write_bytes(tostring(case,'utf-8',xml_declaration=True))
