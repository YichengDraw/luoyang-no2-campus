"""Stereo location-style effects for the campus film and optional WebAudio beds.
Source stems are original generated field ambiences and location effects. There
is no music. Samples in the film mix correspond to the visual 24 fps clock.
"""
from sequence import shots,timeline,FPS
import os
if os.getenv("FINAL_RIG")=="1":from flight import master as timeline
elif os.getenv("EXPANDED","0")=="1":from insert import master as timeline
import numpy as np,json,sys,math,subprocess as sp
from pathlib import Path
from scipy.io import wavfile
from scipy import signal as ss
from math import pi,sqrt
root=Path('film/audio');root.mkdir(exist_ok=True,parents=True)
S=48000;rng=np.random.default_rng(8713)
def read(name):
    sr,a=wavfile.read(root/(name+'.wav'))
    assert sr==S
    return a.astype('f')/32768.
def sn(s):return round(S*s)
def db(n):return 10**(n*.05)
def rms(x):return max(1e-10,float(np.sqrt(np.mean(x*x))))
def norm(x,n):return x*(db(n)/rms(x))
def peak(x,n):return x*(db(n)/max(abs(x).max(),1.e-9))
def filter(x,f,t='lowpass',q=3):
    return ss.sosfilt(ss.butter(q,f,btype=t,fs=S,output='sos'),x,axis=0).astype('f')
def cut(x,a=0,b=None):return x[sn(a):sn(b) if b else None].copy()
def ramp(d):
    return np.sin(np.linspace(0,pi*.5,sn(d),dtype='f'))**2
def fade(x,d,f=None):
    o=x.copy()
    if d:o[:sn(d)]*=ramp(d).reshape((-1,)+(1,)*(x.ndim-1))
    if f is None:f=d
    if f:o[-sn(f):]*=ramp(f)[::-1].reshape((-1,)+(1,)*(x.ndim-1))
    return o
def seamless(x,d=.813):
    n=sn(d);r=ramp(d)[:,None]
    seam=x[:n]*np.sqrt(r)+x[-n:]*np.sqrt(1.-r)
    return np.vstack((x[n:-n],seam))
def overlap(x,length,offset=0):
    return x[(np.arange(length)+sn(offset))%len(x)]
def foley(name,i=0):
    a=np.fromfile(root/(name+'-'+str(i%3)+'.f32'),'<f4')
    return ss.resample_poly(a,2,1)
def reverb(y,d=.81,wet=.3,rv=.0):
    # Early reflections, then exponentially decaying late room response.
    n=sn(d);t=np.arange(n)/S
    ir=np.zeros((n,2),'f')
    for i in range(2):
        early=[(.009,.39),(.021,.34),(.034,.33),(.043,.29),(.066,.21),(.077,.163)]
        for delay,gain in early:
            ir[sn(delay*(1.+rv)*rng.uniform(.887,1.142)),i]+=gain
        diffuse=rng.normal(size=n)*np.exp(-t*(6.908/d))*np.clip((t-.017)/.047,0,1)
        diffuse=filter(diffuse,5080)
        ir[:,i]+=diffuse*(.87/np.linalg.norm(diffuse))
    response=ss.oaconvolve(y.mean(axis=1)[:,None],ir,axes=0)
    response*=wet;response[:len(y)]+=y
    return response
def stereo(x,pan=0):
    if x.ndim==1: x=x[:,None]
    return x*np.array([math.sqrt(1-pan),math.sqrt(1+pan)],'f')
def prepare():
    indoor=cut(read('room'),1.65,12.268)
    outdoor=cut(read('garden'),1.16,49.3)
    dusk=cut(read('evening'),.94,27.36)
    water=cut(read('fountain'),1.92,17.1)
    rain=cut(read('rain'),2.46,26.02)
    beds={}
    for label,x,l,h,d in [('air',outdoor,85,13500,1.363),('room',indoor,58,6500,1.415),
                  ('wet',water,148,12100,1.25),('dusk',dusk,78,13000,1.538),('rain',rain,72,14000,1.169)]:
        x=filter(x,[l,h],'bandpass')
        if label=='room':x[:,1]=np.roll(x[:,1],361)
        beds[label]=norm(seamless(x,d),-28)
    return beds
def mp3(beds):
    target=Path('web/assets');target.mkdir(exist_ok=True,parents=True)
    for name,x in beds.items():
        # Use 32 kHz for the streaming ambience. Resampling does not affect the film.
        volume=-20 if name in ('air','room','dusk') else -27
        x=norm(x,volume)
        x=.78*np.tanh(x/.78)
        sp.run(['ffmpeg','-loglevel','error','-y','-f','f32le','-ar',str(S),'-ac','2',
                '-i','-','-map_metadata','-1','-ar','32000','-c:a','libmp3lame','-b:a','112k',
                str(target/('bed-'+name+'.mp3'))],input=x.astype('<f').tobytes(),check=True)
def movie(beds):
    times=list(timeline())
    shots={x.name:a/FPS for _,x,a,b in times}
    duration=times[-1][-1]/FPS
    audio=np.zeros((sn(duration),2),'f')
    def add(x,at):
        start=sn(at);end=min(len(audio),start+len(x));audio[max(0,start):end]+=x[max(0,-start):end-start]
    def fx(x,at,n,pan=0,r=0,g=.3,depth=.0):
        y=stereo(peak(x,n),pan)
        add(reverb(y,r,g,depth) if r>0 else y,at)
    # Each entry is outdoor RMS, room RMS, fountain, distant bird filter.
    cues={
      'rain':(-44,-67,-70,4106),'sky':(-32,-65,-66,2216),'entry':(-29,-66,-59,10770),'gate':(-28,-56,-46,11633),
      'court':(-29,-69,-64,10435),'springfar':(-31,-56,-32,10222),'water':(-35,-69,-26.6,10378),
      'gallery':(-31,-36,-58,5492),'room':(-39,-32,-72,3135),'page':(-40,-32,-72,2816),
      'hall':(-43,-31,-70,2402),'cradle':(-46,-32,-70,1716),'earth':(-42,-31,-71,2639),
      'dining':(-39,-31,-72,3576),'sport':(-40,-31,-72,2840),'hoops':(-43,-32.7,-72,2187),
      'field':(-29,-64,-67,9713),'eveningroom':(-38,-33,-71,2975),'evening':(-32,-63,-66,4780)
    }
    for order,(i,x,a,b) in enumerate(times):
        u=a/FPS;v=b/FPS;cue=x.cue
        amt,inside,spring,cutoff=cues[cue]
        left=.37 if order else 0;right=.37 if order<len(times)-1 else 0
        mixStart=u-left;n=sn(v-u+left+right)
        y=np.zeros((n,2),'f')
        # Phase-continuous sources across adjacent cuts avoid the doubling of birds.
        ambient=beds['dusk'] if x.mode=='blue' or i in (0,20,21,22,23,24,25,26,27,28,29) else beds['air']
        src=overlap(ambient,n,mixStart+1.36)
        air=filter(src,cutoff)
        air*=db(amt+28)
        y+=air
        room=overlap(beds['room'],n,mixStart)
        y+=room*db(inside+28)
        if i in (2,3,4,5,202):
            t=np.arange(n,dtype='f')/S-left
            # The lens draws near the pool, then moves away under the bridges.
            envelope=np.interp(t,[.0,(v-u)*.48,v-u],{
                2:[-48,-41,-34],3:[-34,-32,-30],4:[-27,-25.6,-26],202:[-26,-24.3,-25.3],5:[-32.5,-40,-48]
            }[i])
            water=overlap(beds['wet'],n,mixStart+1.876)
            if i==202:water=filter(water,[130,6150],'bandpass')
            elif i!=4:water=filter(water,5714 if i==3 else 3730)
            y+=stereo(water,-.14 if i==3 else .087)*(10**((envelope+28)*.05))[:,None]
        if x.name=='lab_taps':
            # Filter the tap stream to the bowl, delay its reflection by 2.7 ms.
            splash=filter(overlap(beds['wet'],n,mixStart+.37),[540,11450],'bandpass')
            k=sn(.0027)
            splash[k:]+=splash[:-k]*.43
            gain=np.interp(np.arange(n)/S-left,[0,.2,.61,2.42,2.74,3.0],[.02,.15,.84,.96,.64,.13])
            y+=stereo(norm(splash,-27.7),-.16)*gain[:,None]
        if x.name=='bike':
            water=filter(overlap(beds['wet'],n,mixStart+1.876),4917)
            envelope=np.interp(np.arange(n)/S-left,[0.,(v-u)*.47,v-u],[-32.5,-38.5,-34.2])
            y+=stereo(water,-.31)*(10**((envelope+28)*.05))[:,None]
        if cue=='rain':
            drizzle=overlap(beds['rain'],n,mixStart)
            y+=norm(filter(drizzle,6672 if x.name=='teach_open' else 9422),-28.289)
        if cue in ['sky','evening','field']:
            extra=filter(overlap(beds['air'],n,mixStart+14.7),[99,1198],'bandpass')
            y+=norm(extra,-33.2 if cue=='sky' else -37.78)
        if cue in ['room','hall','earth','cradle','gallery','hoops','sport','dining','eveningroom','page']:
            filtered=filter(overlap(beds['dusk'],n,mixStart+7.19),[123,1220 if i!=23 else 2675],'bandpass')
            y+=norm(filtered,-37.4 if i in (13,14,18,23) else -40.1)
        if cue=='dining':
            t=np.arange(n)/S
            y+=norm(filter(room,333),-34.6)*(1.+.238*np.sin(t*2*pi*4.088))[:,None]
        add(fade(y,left*2,right*2),mixStart)
    # Sliding leaves open at t=.21 s and reach the stop at t=3.12 s.
    gate=cut(read('gateSound'),.579,3.91);t=np.arange(len(gate))/S
    gate*=np.interp(t,[0,.22,.63,1.04,1.67,3.2],[.193,.193,.643,1.6,1.6,1.0])[:,None]
    fx(fade(gate,.048,.102),shots['arrival']+.069,-15,.05,.66,.19)
    for j in range(3):
        fx(foley('slide',j),shots['arrival']+.599+.737*j,[-28,-23,-26][j],[.08,-.09,.11][j],.63,.17)
    fx(foley('slide',2),shots['arrival']+2.866,-25,.153,.49,.17)
    for key,j,z in [('wall',1,-29),('axis',2,-28.5),('dorm',0,-27),('dining',1,-29),('track',1,-28)]:
        fx(foley('leaves',j),shots[key]+.364,z,.31*(-1)**j)
    for i,t in enumerate(np.arange(0.1,3.7,.479)):
        fx(foley('drip',i),shots['spring']+t+rng.uniform(-.137,.14),-31+i%3,.37*(-1)**i)
    if 'circuit' in shots:
        hit=json.loads(Path('src/film/contact.json').read_text())['hit']
        if 'lab_taps' in shots:
            for j,start in enumerate((.22,.52,1.08,1.83,2.51,2.72,2.95)):
                fx(foley('drip',j),shots['lab_taps']+start,-33+(j%3)*1.5,(-1)**j*.17,.49,.36)
            for j,start in enumerate((.082,.618,1.133,1.915,2.753,3.114)):
                fx(foley('drip',j),shots['glassfall']+start,-34+j%3,(-1)**j*.38,.31,.14)
        fx(foley('switch',1),shots['circuit']+hit,-19,-.044,.43,.23)
    if 'computer' in shots:
        # Quiet movement from another desk.
        fx(foley('book',2)[sn(.122):],shots['computer']+1.857,-35,.55,.69,.37)
        fx(foley('wood',1),shots['stackstair']+2.111,-34,-.37,.63,.55)
        room_air=fade(filter(overlap(beds['room'],sn(6.2),4.821),342),.57,1.18)
        fx(room_air,shots['dorm_room']+.36,-31,.012,.67,.21)
        for i,tx in enumerate((.29,1.817,2.195,2.82,4.015,6.216,7.132)):
            fx(foley('drip',i),shots['teach_open']+tx,-37+(i%4)*1.85,(-1)**i*.319,.17,.12)
    # Slight page friction and an off-axis footstep in the long corridors.
    fx(foley('book',0)[sn(.118):],shots['class_notes']+1.438,-27,-.36,.71,.37)
    for j in range(4):
        fx(foley('stone',j),shots['teach_corridor']+.698+j*.611,-29-.97*j,.4,.96,.69)
    for j in range(3):
        fx(foley('wood',j),shots['reading']+1.295+j*.647,-32-j,-.52,.80,.49)
    # The filmed cradle is analytic. Impact occurs at each zero of cos(omega t).
    omega=sqrt(9.80665/.381);offset=shots['cradle']
    for i in range(6):
        k=(pi*.5+pi*i)/omega
        fx(foley('cradle',i),offset+k+.004,-17.2-.614*i,(-1)**i*.128,1.33,.49,.17)
    # Motion replay uses the simulator's 90 Hz collision record, including the net.
    rec=json.loads(Path('src/film/basket.json').read_text());at=shots['hoops']
    fx(foley('throw'),at+.006,-24,.38,1.6,.394)
    raw=read('swish')
    sw=fade(filter(cut(raw,.0,.213),[412,7900],'bandpass'),.008,.121)
    fx(sw,at+rec['wave']-.043,-28,-.17,1.33,.37)
    fx(foley('swish',0),at+rec['wave']-.047,-16,-.15,1.71,.45)
    hits=read('floorSound')
    for j,(t,vel) in enumerate(rec['hits'][:2]):
        work=cut(hits,[0,2.303][j],[.863,3.153][j])
        start=np.argmax(np.max(abs(work),axis=1)>.16*np.max(abs(work)))/S
        strength=20*math.log10(vel/7.44)
        fx(fade(work,.013,.17),at+t+.014-start,-10.2+strength,.108+j*.19,1.667,.628,.2)
        fx(foley('ball',j),at+t+.013,-21+strength,.108+j*.19,1.514,.344)
    for j in range(4):
        fx(foley('cricket',j),shots['aerial_axis']+.15+j*1.6,-39-j*.71,(-1)**j*.47)
    audio=fade(filter(audio,47,'highpass'),.72,1.876)
    # Gentle linked soft knee with 1 dB of full-scale headroom.
    audio=.897*np.tanh(audio*db(5.45)/.897)
    print('duration',duration,'RMS',round(20*np.log10(rms(audio)),2),'peak',round(20*np.log10(np.max(abs(audio))),2))
    wavfile.write(root/('master-natural.wav' if os.getenv('FINAL_RIG')=='1' else 'master-extended.wav' if os.getenv('EXPANDED')=='1' else 'master.wav'),S,np.int16(np.clip(audio,-1,1)*32767))
if __name__=='__main__':
    src=prepare()
    if '--mix-only' not in sys.argv:mp3(src)
    if '--web-only' not in sys.argv:movie(src)
