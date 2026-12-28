// Linked classroom-residence taps. Model actions carry the local outlet and
// waste dimensions; the handle itself is a normal shaded campus actor.
import {TapFlow,slices} from './tapflow.js';
import {StreamMesh} from './tapwater.js';

const {min,max,sin,cos,sqrt,exp,PI}=Math;
const TAU=2*PI, clamp=x=>min(1,max(0,x));
// Aperiodic grains of entrained air mixed with a filtered jet. Both sources
// use the existing room bus, ambience switch and master volume.
const banks=new WeakMap();
function bank(ctx) {
    let b=banks.get(ctx);if(b)return b;
    let seed=5745;
    const random=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296);
    const sr=ctx.sampleRate;
    const make=(s)=>ctx.createBuffer(1,Math.ceil(s*sr),sr);
    const water=make(2.77),pop=make(.113);
    const wave=water.getChannelData(0);
    let prev=0;
    for(let i=0;i<wave.length;i++){
        const n=2*random()-1;
        prev=prev*.78+.22*n;wave[i]=.179*n+.176*prev;
    }
    function bubble(w,start,frequency,decay,volume) {
        let phase=0;
        for(let j=0;j<sr*decay*6;j++){
            const t=j/sr;
            phase+=TAU*frequency*(1+.51*t/decay)/sr;
            w[(start+j)%w.length]+=volume*sin(phase)*(1-exp(-5200*t))*exp(-t/decay);
        }
    }
    for(let k=0;k<520;k++){
        bubble(wave,Math.floor(wave.length*random()),625+2637*random(),.004+.009*random(),.016+.128*random());
    }
    const c=pop.getChannelData(0);
    bubble(c,0,784,.014,.41);bubble(c,Math.floor(.004*sr),1427,.010,.19);
    b={water,pop};banks.set(ctx,b);return b;
}

class TapAudio {
    constructor(ctx,sound,index) {
        this.ctx=ctx;
        const s=this.src=ctx.createBufferSource();
        this.bank=bank(ctx);s.buffer=this.bank.water;s.loop=true;
        const gain=this.jet=ctx.createGain(),tone=this.tone=ctx.createBiquadFilter();
        gain.gain.value=0;tone.type='bandpass';tone.Q.value=.485;
        this.mix=ctx.createGain();this.mix.gain.value=0;
        this.pan=ctx.createStereoPanner();
        s.connect(tone);tone.connect(gain);gain.connect(this.mix);
        this.mix.connect(this.pan);this.pan.connect(sound.bus);
        s.start(ctx.currentTime,(index*.9723+.03)%2.77);
    }
    update(f,level,pan,didPlop) {
        const t=this.ctx.currentTime,q=f.water[0],p=f.water[slices];
        this.pan.pan.setTargetAtTime(pan,t,.025);
        this.mix.gain.setTargetAtTime(level,t,.027);
        this.jet.gain.setTargetAtTime(.053*q+.186*p+.017*clamp(f.film/14),t,.016);
        this.tone.frequency.setTargetAtTime(1135+975*p+165*sin(f.elapsed*4),t,.035);
        this.src.playbackRate.setTargetAtTime(.92+.164*p+.031*sin(f.elapsed*8),t,.042);
        if(didPlop){
            const drop=this.ctx.createBufferSource(),g=this.ctx.createGain();
            drop.buffer=this.bank.pop;drop.playbackRate.value=f.plops%2?.92:1.21;
            g.gain.value=f.plops%2?.25:.157;drop.connect(g);g.connect(this.mix);
            drop.onended=()=>{drop.disconnect();g.disconnect();};drop.start(t);
        }
    }
    end(){
        if(this.ctx.state==='closed')return;
        const t=this.ctx.currentTime;
        this.mix.gain.setTargetAtTime(0,t,.013);
        this.src.onended=()=>{this.src.disconnect();this.mix.disconnect();this.pan.disconnect();};
        this.src.stop(t+.082);
    }
}

// A bench has one draw call for all three knobs. On the first turn, copy
// only the handle mesh of this bench. Each coloured knob rotates by 90°
// about its own spindle, with the motion tied to that valve's open area.
function turnHandles(v){
    const mesh=v.a.obj.children[0];
    if(!v.rest){
        v.rest=mesh.geometry;
        mesh.geometry=v.rest.clone();
        const sphere=mesh.geometry.boundingSphere;
        if(sphere)sphere.radius+=.052;
    }
    const src=v.rest.attributes,dst=mesh.geometry.attributes;
    const axes=v.ports;
    for(const outlet of axes){
        const angle=outlet.angle=outlet.flow.lever*PI*.5;
        outlet.s=sin(angle);outlet.c=cos(angle);
    }
    const p=src.position,n=src.normal;
    for(let k=0;k<p.count;k++){
        const y=p.getY(k),center=Math.abs(y)<.053;
        const {c,s,port}=axes[center?0:y<0?1:2];
        const [x0,y0,z0]=port.lever;
        const x=p.getX(k)-x0,dy=y-y0,z=p.getZ(k)-z0;
        const nx=n.getX(k),ny=n.getY(k),nz=n.getZ(k);
        if(center){
            dst.position.setXYZ(k,x+x0,c*dy-s*z+y0,s*dy+c*z+z0);
            dst.normal.setXYZ(k,nx,c*ny-s*nz,s*ny+c*nz);
        }else{
            dst.position.setXYZ(k,c*x-s*dy+x0,s*x+c*dy+y0,z+z0);
            dst.normal.setXYZ(k,c*nx-s*ny,s*nx+c*ny,nz);
        }
    }
    dst.position.needsUpdate=true;dst.normal.needsUpdate=true;
}

export class Taps {
    constructor(renderer,sim,sound) {
        this.R=renderer;this.sim=sim;this.sound=sound;
        this.units=(sim.byType.tap||[]).map((a,i)=>{
            const one=(p,k)=>{
                const cfg=k?{...a,spout:p.tip}:a;
                return {a:cfg,port:p,index:3*i+k,flow:new TapFlow(cfg,47+971*i+1079*k),
                    shape:null,audio:null,angle:0};
            };
            a.on=false;
            const parts=(a.ports||[null]).map(one),v=parts[0];
            v.ports=parts;v.asleep=false;v.busy=false;
            return v;
        });
        this.index=new Map(this.units.map(v=>[v.a,v]));
    }
    select(v){
        if(!v.a.ports)return v;
        // Transform the sight line to the fixture; either the coloured
        // handle or the hose tip can be addressed from both sides of a desk.
        const {eye:e,forward:d}=this.sim,{p,rz}=v.a,c=cos(rz),s=sin(rz);
        const dx=e.x-p[0],dy=e.y-p[1],z=e.z-p[2];
        const x=dx*c+dy*s,y=dy*c-dx*s;
        const tx=d.x*c+d.y*s,ty=d.y*c-d.x*s;
        let best=Infinity,target=v;
        for(const b of v.ports){
            const {tip,lever}=b.port;
            for(let j=0;j<2;j++){
                const q=j?tip:lever;
                const u=q[0]-x,w=q[1]-y,h=q[2]-z;
                const dist=u*u+w*w+h*h,proj=u*tx+w*ty+h*d.z;
                if(proj<=0)continue;
                const error=1-(proj*proj)/max(.00001,dist);
                if(error<best){best=error;target=b;}
            }
        }
        return target;
    }
    caption(a){
        const u=this.select(this.index.get(a));
        return (u.flow.open?'关闭':'打开')+(u.port?.tag||'水龙头');
    }
    toggle(action){
        const v=this.index.get(action);
        if(!v)return false;
        const b=this.select(v);
        b.flow.set(!b.flow.open);
        action.on=v.ports.some(u=>u.flow.open);
        v.asleep=false;v.busy=true;
        this.sim.play('switch',action.center,.19);
        return true;
    }
    update(dt){
        const sim=this.sim,snd=this.sound;
        for(const v of this.units){
            if(!v.busy&&!v.shape)continue;
            const a=v.a;
            const dx=a.p[0]-sim.eye.x,dy=a.p[1]-sim.eye.y,dz=a.p[2]-sim.eye.z;
            const d2=dx*dx+dy*dy+dz*dz,near=d2<81;
            if(!near&&v.asleep)continue;
            if(!near)for(const b of v.ports)if(b.shape){b.shape.dispose();b.shape=null;}
            if(!v.busy)continue;
            v.asleep=!near;
            let moved=false;
            const flows=[];
            for(const b of v.ports){
                const f=b.flow,before=f.plops,old=f.lever;
                f.update(near?dt:2.5);
                if(old!==f.lever)moved=true;
                const live=f.active;
                if(live)flows.push(f);
                if(d2<35&&live&&snd?.enabled&&snd.ctx?.state==='running'&&snd.bus){
                    if(b.audio&&b.audio.ctx!==snd.ctx){b.audio.end();b.audio=null;}
                    if(!b.audio)b.audio=new TapAudio(snd.ctx,snd,b.index);
                    const d=sqrt(d2);
                    const pan=max(-.93,min(.93,(dx*cos(sim.yaw)+dy*sin(sim.yaw))/(d+.14)));
                    const level=(1-d2/35)**2/(1+.64*max(0,d-1.21));
                    b.audio.update(f,level,pan,f.plops>before);
                }else if(b.audio){b.audio.end();b.audio=null;}
            }
            if(a.obj&&moved){
                if(a.ports)turnHandles(v);
                else if(a.lab)a.obj.rotation.set(0,1.363*v.flow.lever,a.rz,'ZYX');
                else a.obj.rotation.set(-.395*v.flow.lever,0,a.rz,'ZXY');
                this.R.moved=true;
            }
            v.busy=flows.length>0;
            if(!near)continue;
            for(const b of v.ports){
                // The primary mesh owns the common film, including when
                // only a side valve is running. Other meshes draw jets only.
                if(b===v?v.busy:b.flow.active){
                    if(!b.shape)b.shape=new StreamMesh(this.R,b.a,b===v?null:v.shape.bed);
                    b.shape.update(b.flow,this.R,flows);
                }else if(b.shape)b.shape.mesh.visible=false;
            }
        }
    }
    dispose(){
        for(const v of this.units){
            for(const b of v.ports){b.audio?.end();b.shape?.dispose();}
            if(v.rest){
                const mesh=v.a.obj.children[0];mesh.geometry.dispose();mesh.geometry=v.rest;
            }
        }
        this.units.length=0;this.index.clear();
    }
}
