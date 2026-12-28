"""Spatial, non-repeating wear on the gate apron and the two planted beds.

The photo sets give the general appearance. Tyre tracks, bare patches, cracks
and other individual marks are synthesized, not observations of damage.
Run from the source root with the normal Python environment to rebuild.
"""
from pathlib import Path
import math
L,B,W,H=-36.,-18.,64.,32.
def generate():
    import numpy as np
    from PIL import Image,ImageDraw,ImageFilter
    f=np.float32
    sx,sy=6144,3072
    P=sx/W
    x=(np.arange(sx,dtype=f)[None,:]+.5)/P+L
    y=B+H-(np.arange(sy,dtype=f)[:,None]+.5)/P
    dest=Path('maps');dest.mkdir(exist_ok=True)
    rng=np.random.default_rng(110389)
    def clip(x):return x.clip(0,1)
    def field(freq,stretch=1):
        arr=rng.normal(0.,1.,(max(3,round(H*freq)),max(3,round(W*freq*stretch)))).astype(f)
        im=Image.fromarray(arr).resize((sx,sy),Image.Resampling.BICUBIC)
        return np.asarray(im)
    def save(name,rgb):
        # The image encodes a colour multiplier from 0 to 2. Neutral is 50%.
        Image.fromarray(np.uint8(np.clip(rgb*127.5,0,255))).save(dest/(name+'.jpg'),quality=94,subsampling=0)
    def dashed(q,c):return np.float32(.5+.5*np.sin(c*q))
    def pen(curves,radius):
        im=Image.new('L',(sx,sy),0)
        g=ImageDraw.Draw(im)
        for a,width,gain in curves:
            coords=[((u-L)*P,(H+B-v)*P) for u,v in a]
            g.line(coords,fill=round(255*gain),width=max(1,round(width*P)),joint='curve')
        if radius:im=im.filter(ImageFilter.GaussianBlur(radius*P))
        return np.asarray(im,dtype=f)/255
    jitter=.55*field(7)+.32*field(26)+.18*field(44)
    bound=clip((32-np.abs(x+4))*.34)*clip((16-np.abs(y+2))*.36)
    # Parallel drive-through passes leave smooth, uneven pairs of arcs.
    tracks=[];tracks2=[];cracks=[]
    for i in range(29):
        angle=rng.uniform(.71,1.835)
        pos=rng.uniform(-3.58,-.63)
        rad=rng.uniform(7.3,14.6)
        side=-1 if i%5<3 else 1
        head=rng.uniform(-2.7,2.01)
        for axle in (-.78,.78):
            span=rad+axle
            line=[(head+side*(rad-span*math.cos(t)),pos-span*math.sin(t)) for t in np.linspace(0,angle,71)]
            line=[(head-axle*side,pos+14)]+line
            tracks.append((line,rng.uniform(.49,.79),rng.uniform(.15,.78)))
            tracks2.append((line,rng.uniform(.08,.2),rng.uniform(.2,.71)))
    for i in range(7):
        xs=rng.uniform(-26.,14.2);ys=rng.uniform(-12.8,-.73)
        a=rng.uniform(0,6.28);line=[]
        for t in range(rng.integers(12,65)):
            a+=rng.normal(0,.37)
            line.append((xs,ys))
            xs+=math.cos(a)*rng.uniform(.015,.14)
            ys+=math.sin(a)*rng.uniform(.015,.14)
        cracks.append((line,rng.uniform(.003,.016),rng.uniform(.18,.65)))
    # Small changes in mix and roller pressure. Keep fine aggregate normal maps.
    roller=field(.38,1.4)*.026+field(.43,18)*.028+field(.089,2.5)*.06
    grit=.042*field(31)+.009*field(87)+.029*field(8)
    k=pen(tracks,.19)*.22+pen(tracks2,.024)*(.062+.057*jitter)
    tar=pen(cracks,.004)*.53
    grain=1+(roller+grit-k-tar-.017)*bound
    # Narrow ochre dust, flecks at the thresholds, partly washed-in grit.
    verge=np.minimum(np.abs(x+24.92),np.abs(x-19.36))
    a=clip((y+11.05)*2)*clip((.22-y)*2)*np.exp(-verge/.236)
    b=clip((x+28.)*6)*clip((-13-x)*7)*np.exp(-np.abs(y+2.58)/.114)
    door=clip((x-11.19)*6)*clip((18.6-x)*7)*np.exp(-np.abs(y+.984)/.152)
    dirt=clip((a+b+door)*np.maximum(.01,.643+jitter*.69))
    # Swept and splashed sections just inside the rail line.
    rail=np.maximum(0,.23-np.abs(y-.23))/.23*clip(x+13.44)*clip(8.25-x)
    grain*=1-.146*rail
    out=np.empty((sy,sx,3),dtype=f)
    for j,w in enumerate((.475,.285,.131)):out[:,:,j]=grain+dirt*w
    save('gate_apron',out)
    del k,tar,roller,grit,dirt,grain,door,rail,out
    # A tuft can be either cool, damp green or sun-bleached stubble. Browning
    # is shared across adjacent tufts, most pronounced next to the stone.
    field1=field(.72)*.74+field(2.46)*.57+field(5.86)*.46
    small=field(18)*.37+field(42)*.41+field(9.1)*.25
    edge=clip((y+10.9)*1.57)*clip((.49-y)*1.83)*np.exp(-np.maximum(0,verge-.041)/.196)
    dryness=clip(edge*1.42+.379*field1+.47*small-.178+.325*jitter)
    light=1+.163*field1+.184*small+.104*jitter
    lawn=np.empty((sy,sx,3),dtype=f)
    for j,k in enumerate((1.97,1.12,.973)):lawn[:,:,j]=1+bound*(light*(1+(k-1)*dryness)-1)
    save('gate_lawn',lawn)

def modulate(g,p,which,source,wire,node,texture):
    path=Path('maps')/(which+'.jpg')
    if not path.is_file():return
    pos=node(g,'NewGeometry',-1261,-911)
    tr=node(g,'VectorMath',-1047,-904,'北门路面与草地')
    tr.operation='MULTIPLY_ADD'
    tr.inputs[1].default_value=(1/W,1/H,0.)
    tr.inputs[2].default_value=(-L/W,-B/H,0.)
    wire(g,pos.outputs['Position'],tr.inputs[0])
    im=texture(g,path,-818,-900,tr.outputs[0],'Non-Color')
    im.extension='EXTEND'
    n=node(g,'VectorMath',-508,-856)
    n.operation='SCALE';n.inputs['Scale'].default_value=1.992
    wire(g,im.outputs[0],n.inputs[0])
    mul=node(g,'MixRGB',-170,-757);mul.blend_type='MULTIPLY'
    mul.inputs[0].default_value=1.
    if source:wire(g,source,mul.inputs[1])
    else:mul.inputs[1].default_value=p.inputs['Base Color'].default_value
    wire(g,n.outputs[0],mul.inputs[2])
    wire(g,mul.outputs[0],p.inputs['Base Color'])
if __name__=='__main__':generate()
