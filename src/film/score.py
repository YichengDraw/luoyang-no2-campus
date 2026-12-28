"""Mix a 24 fps edit. The three original 80-second Sound deliveries are continuations.
The natural recording and effects can also be heard as a separate cinema track.
"""
import json,subprocess,re
import numpy as np
from scipy.ndimage import gaussian_filter1d as smooth
from scipy.io import wavfile
from pathlib import Path
from flight import master,FPS
root=Path('film/audio')
hz=48000
def read(name):
    rate,x=wavfile.read(root/(name+'.wav'))
    assert rate==hz and x.dtype==np.int16 and x.shape[1]==2
    return x.astype('f')/32768.
def gain(control,n,h=hz):
    x,y=zip(*control)
    return np.interp(np.arange(n,dtype='f')/h,x,y)
def db(g):
    return (10.**(.05*np.asarray(g,dtype='f')))
def measure(path):
    p=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',str(path),'-af','loudnorm=I=-16.0:LRA=14:TP=-1.6:print_format=json','-f','null','-'],stderr=subprocess.PIPE,check=True,text=True)
    data=json.loads(re.findall(r'\{[^}]*\}',p.stderr)[-1]);i=float(data['input_i'])
    print(path.name,'LUFS',i,'peak',data['input_tp'],'LRA',data['input_lra'],flush=True)
    return i
def master_audio(x,key,loudness):
    src=root/('float-'+key+'.wav');out=root/(key+'.wav')
    wavfile.write(src,hz,x.astype('f'))
    boost=loudness-measure(src)
    for pass_no in range(2):
        filt=f'volume={boost:.4f}dB,aresample=192000,alimiter=limit=0.814:attack=7:release=140:level=0:latency=1,aresample=48000'
        subprocess.run(['ffmpeg','-v','error','-y','-i',str(src),'-af',filt,'-c:a','pcm_s24le',str(out)],check=True)
        level=measure(out)
        if abs(loudness-level)<.25:break
        boost+=loudness-level
    src.unlink()
def mix():
    ambient=read('master-natural')
    parts=[read('music-80s-'+key) for key in ('cf9c86e80d34','cd75d8ae9ba2','d09fd85b3ca8')]
    music=np.concatenate(parts,axis=0)
    n=len(music)
    cues={s.name:(x/FPS,y/FPS) for i,s,x,y in master()}
    assert n==11520000==len(ambient) and max(v[1] for v in cues.values())==n/hz
    # Keep the sound of the continuous take. Only correct a sub-millisecond
    # discontinuity if the generated extension began at a new sample value.
    for f in (hz*80,hz*160):
        d1=music[f]-music[f-1]
        d0=(music[f+1]-music[f]+music[f-1]-music[f-2])*.5
        if np.max(abs(d1-d0))>.005:
            music[f:f+64]-=(d1-d0)[None,:]*np.linspace(1,0,64)[:,None]**2
    # Broad gain rides in dB. Average on a 6-second programme window.
    rate=20
    p=np.mean(music.reshape(-1,2*hz//rate)**2,axis=-1)
    rms=10*np.log10(np.maximum(1.e-9,smooth(p,2.8*rate)))
    pads=np.clip((-21.-rms)*.81,-1.5,16.0)
    mood=gain([(0,1.),(13,1.5),(22,-.4),(29,.61),(38,-.6),(43,.4),(52,1.6),(67,1.4),
               (77,1.95),(89,2.4),(102,1.),(105,-1.7),(109,1.9),(114,1.55),(117,-.2),(121,2.21),
               (128,3.23),(132,3.96),(139,3.27),(151,2.2),(158,3.),(166,1.72),(174,.56),(178,-.6),
               (184,2.4),(198,1.68),(201,-1.67),(204,.13),(211,1.68),(221,2.18),(230,1.35),(240,1.3)],len(rms),rate)
    ride=smooth(pads+mood,.86*rate)
    music*=np.interp(np.arange(n)/hz*rate,np.arange(len(ride))+.5,db(ride)).astype('f')[:,None]
    music[:9600]*=np.sin(np.linspace(0,np.pi/2,9600))[:,None]**2
    music[-hz:]*=np.cos(np.linspace(0,np.pi/2,hz))[:,None]**2
    # Let brief physical events come through at their actual frame.
    bed=gain([(0,-6.6),(12,-9.65),(21,-7.7),(25,-4.4),(30,-6.3),(38,-5.3),(41,-5.5),
              (48,-7.42),(62,-6.2),(75,-5.44),(90,-7.16),(104,-5.51),(105,-3.5),
              (109,-5.5),(113,-4.84),(117,-3.86),(121,-6.35),(132,-5.65),(145,-5.62),
              (149,-5.19),(165,-6.47),(173,-7.34),(178,-4.79),(184,-5.67),(197,-7.33),
              (200,-4.73),(204,-4.87),(208,-7.83),(220,-7.4),(230,-6.6),(236,-5.89),(240,-5.2)],len(rms),rate)
    env=np.interp(np.arange(n)/hz*rate,np.arange(len(bed)),db(smooth(bed,.36*rate))).astype('f')
    film=ambient*env[:,None]+music
    master_audio(film,'cinema',-16.)
    master_audio(ambient,'location',-19.)
if __name__=='__main__':mix()
