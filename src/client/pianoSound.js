// Modal response of one hammer strike. No clock, playback or note sequencer.
// The campus bus supplies the room, limiter, and the user's master switch.
export class PianoSound {
    constructor(audio) {
        this.audio=audio;
        this.voices=new Set();
        this.pedal=false;
    }
    strike(midi,force) {
        const {ctx:c,enabled,bus}=this.audio;
        if(!enabled||!c||c.state==='closed'||!bus)return;
        if(c.state==='suspended')c.resume().catch(()=>{});
        const t=c.currentTime,f=440*2**((midi-69)/12);
        // Re-striking a string transfers most of its residual energy to
        // the new vibration. Steal the oldest lifted note before a held key.
        for(const v of this.voices)if(v.midi===midi)this.damp(v,.022);
        if(this.voices.size>=18)this.damp([...this.voices].find(v=>!v.held)||this.voices.values().next().value,.009);

        const gate=c.createGain(),pan=c.createStereoPanner();
        pan.pan.value=.011*(midi-64);
        gate.connect(pan);pan.connect(bus);
        const v={midi,force,held:true,gate,sources:[]};
        this.voices.add(v);
        const bass=Math.min(1,114/f),stiffness=.000075+.00013*(64/f)**1.3+.00023*(f/920)**1.5;
        const strike=.128-.043*Math.min(1,f/1340);
        const cutoff=(810+3900*force**2)*(.71+.29*Math.min(1,f/290));
        const attack=.002+.0037*(1-force)+bass*.0032;
        const life=Math.min(13,7.8*(220/f)**.48);
        const ceiling=Math.min(c.sampleRate*.45,15500);
        // A hammer's contact point suppresses certain modes. Shorter contact
        // at high velocity excites more upper partials. Bias the soundboard
        // toward the middle register and let high modes decay more rapidly.
        for(let n=1;n<=18;n++) {
            const hz=f*n*Math.sqrt((1+stiffness*n*n)/(1+stiffness));
            if(hz>ceiling)break;
            const width=Math.min(1,hz/94)**.62;
            const shape=Math.abs(Math.sin(Math.PI*n*strike))/Math.sin(Math.PI*strike);
            const power=(.028+.164*force**1.65)*shape*width/n**1.38/Math.sqrt(1+(hz/cutoff)**3.4);
            const decay=life/(1+.18*(n-1)**1.18);
            // One wound string in the bass, two or three nearly tuned strings
            // above it. Resolve their beats in the strongest modes only.
            const count=n>3||midi<32?1:midi<45?2:3;
            for(let j=0;j<count;j++) {
                const src=c.createOscillator(),amp=c.createGain(),a=amp.gain;
                // Unequal coupling keeps unison beats from cancelling entirely.
                const weight=count===1?1:count===2?[.64,.36][j]:[.19,.56,.25][j];
                const spread=count===1?0:count===2?[0,1.17][j]:[-.89,0,1.07][j];
                const delta=spread*(.15+.00038*f)*n;
                src.frequency.value=hz+delta;
                src.connect(amp);amp.connect(gate);
                const peak=power*weight,top=t+attack/n**.25;
                a.setValueAtTime(0,t);
                a.linearRampToValueAtTime(peak,top);
                a.exponentialRampToValueAtTime(peak*(.50+.14/n),top+decay*.045);
                a.exponentialRampToValueAtTime(peak*.00035,top+decay);
                src.start(t);src.stop(top+decay+.01);
                v.sources.push(src);
            }
        }
        // A few milliseconds of filtered felt and key-bed noise at impact.
        if(!this.felt||this.felt.sampleRate!==c.sampleRate){
            this.felt=c.createBuffer(1,Math.ceil(c.sampleRate*.034),c.sampleRate);
            const x=this.felt.getChannelData(0);
            for(let i=0;i<x.length;i++)x[i]=(Math.random()*2-1)*Math.exp(-i/(c.sampleRate*.0045));
        }
        const hammer=c.createBufferSource(),low=c.createBiquadFilter(),amp=c.createGain();
        hammer.buffer=this.felt;low.frequency.value=600+force*2900;low.Q.value=.4;
        amp.gain.value=.11*force**1.6;
        hammer.connect(low);low.connect(amp);amp.connect(gate);hammer.start(t);
        v.sources.push(hammer);
        v.sources[0].onended=()=>{
            this.voices.delete(v);gate.disconnect();pan.disconnect();
        };
    }
    release(midi) {
        for(const v of this.voices)if(v.midi===midi){
            v.held=false;
            // The top register of a grand has no individual dampers.
            if(!this.pedal&&midi<89)this.damp(v);
        }
    }
    sustain(down) {
        this.pedal=down;
        if(!down)for(const v of this.voices)if(!v.held&&v.midi<89)this.damp(v);
    }
    damp(v,tau=.019+.043*2**((35-v.midi)/30)) {
        const t=v.gate.context.currentTime;
        v.gate.gain.setTargetAtTime(0,t,tau);
        for(const src of v.sources)src.stop(t+tau*6);
        this.voices.delete(v);
    }
    silence() {
        this.pedal=false;
        for(const v of this.voices)this.damp(v,.008);
    }
}
