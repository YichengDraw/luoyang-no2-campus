import * as T from 'three';

const {sin,cos,asin,sqrt,exp,abs}=Math;
const clamp01=x=>Math.max(0,Math.min(1,x));
const ease=x=>x*x*(3-2*x);

// A regulated 6 V supply, an ideal switch and ammeter, and two lamps at
// their rated equivalent resistance. Temperature only governs visible glow.
export class SeriesCircuit{
    constructor(rig){
        this.rig=rig;
        this.request=false;
        this.closed=false;
        this.travel=0;
        this.timeToClose=.196;
        this.angle=rig.tiltOpen;
        this.current=0;
        this.power=0;
        this.indication=0;
        this.velocity=0;
        this.brightness=0;
        this.active=false;
        // Invert the smooth travel curve once. A frame that spans a contact
        // change is then integrated as two pieces with their own current.
        this.contact=.5-sin(asin(2*rig.contact/rig.tiltOpen-1)/3);
    }
    toggle(){
        this.request=!this.request;
        this.active=true;
    }
    measure(dt){
        const target=this.current;
        // Analytic response of the damped moving coil, including a zero stop.
        const omega=18.5,decay=.65*omega,wd=sqrt(omega*omega-decay*decay);
        const k=exp(-decay*dt),c=cos(wd*dt),s=sin(wd*dt)/wd;
        const e=this.indication-target,v=this.velocity;
        this.indication=target+k*(e*c+(v+decay*e)*s);
        this.velocity=k*(v*c-(omega*omega*e+decay*v)*s);
        if(this.indication<0){this.indication=0;this.velocity=0;}
        const light=+this.closed;
        this.brightness=light+(this.brightness-light)*exp(-dt/(light?.064:.092));
    }
    step(dt){
        if(!this.active)return false;
        const from=this.travel;
        this.travel=clamp01(from+(this.request?dt:-dt)/this.timeToClose);
        this.angle=this.rig.tiltOpen*(1-ease(this.travel));
        const connected=this.travel>=this.contact;
        const changed=connected!==this.closed;
        if(changed){
            const before=abs(from-this.contact)*this.timeToClose;
            this.measure(before);
            this.closed=connected;
            const {volts,ohms,bulbs}=this.rig;
            this.current=connected?volts/(bulbs.length*ohms):0;
            this.power=this.current**2*ohms;
            dt=Math.max(0,dt-before);
        }
        this.measure(dt);
        if(this.travel===+this.request&&abs(this.velocity)<.0003&&
           abs(this.indication-this.current)<.00002&&abs(this.brightness-(+this.closed))<.0009){
            this.active=false;
            this.brightness=+this.closed;
            this.indication=this.current;
            this.velocity=0;
        }
        return changed;
    }
}

function radial(){
    const n=64,pixels=new Uint8Array(4*n*n);
    for(let i=0;i<n*n;i++){
        const x=((i%n+.5)/n-.5)*2,y=((Math.floor(i/n)+.5)/n-.5)*2;
        const r2=x*x+y*y;
        pixels[4*i]=pixels[4*i+1]=pixels[4*i+2]=255;
        pixels[4*i+3]=Math.round(255*Math.max(0,1-r2)**4);
    }
    const texture=new T.DataTexture(pixels,n,n);
    texture.magFilter=texture.minFilter=T.LinearFilter;
    texture.needsUpdate=true;
    return texture;
}

export class Circuit{
    constructor(sim,a){
        this.sim=sim;
        this.rig=a;
        this.state=new SeriesCircuit(a);
        // The offline blade is also the interactive blade. Its geometry is
        // authored open relative to the hinge pin, and casts a moving shadow.
        a.obj.rotation.order='ZYX';
        const root=this.root=new T.Group();
        root.position.fromArray(a.p);
        root.rotation.z=a.rz;
        root.name='串联电路';
        sim.renderer.effects.add(root);
        a.center.fromArray(a.aim).applyQuaternion(root.quaternion).add(root.position);

        const dial=new T.Group();
        dial.position.fromArray(a.needle);
        dial.rotation.x=-a.tilt;
        root.add(dial);
        const arrow=new T.BoxGeometry(.00355,.0014,a.radiusM);
        arrow.translate(0,0,.5*a.radiusM);
        this.needle=new T.Mesh(arrow,new T.MeshBasicMaterial({color:0xe83319}));
        dial.add(this.needle);

        const common={map:radial(),transparent:true,depthWrite:false,blending:T.AdditiveBlending};
        this.hot=new T.SpriteMaterial({...common,color:new T.Color(2.98,2.11,.85)});
        this.halo=new T.SpriteMaterial({...common,color:new T.Color(1.00,.43,.12)});
        this.spill=new T.MeshBasicMaterial({...common,color:new T.Color(1.00,.42,.08)});
        const disk=new T.PlaneGeometry(.19,.17);
        this.light=new T.Group();
        root.add(this.light);
        for(const p of a.bulbs){
            const core=new T.Sprite(this.hot),halo=new T.Sprite(this.halo);
            core.position.fromArray(p);core.scale.set(.072,.076,1);core.renderOrder=4;
            halo.position.fromArray(p);halo.scale.set(.161,.161,1);halo.renderOrder=5;
            const reflection=new T.Mesh(disk,this.spill);
            reflection.position.set(p[0],p[1]-.025,a.deck+.001);
            this.light.add(core,halo,reflection);
        }
        this.paint();
        this.update(0);
    }
    get prompt(){
        return this.state.request?'断开电路':'合上刀闸';
    }
    toggle(){
        this.state.toggle();
    }
    paint(){
        const s=this.state,a=this.rig;
        a.obj.rotation.y=a.tiltOpen-s.angle;
        this.needle.rotation.y=a.sweep*(2*s.indication/a.fullScale-1);
        this.light.visible=s.brightness>.001;
        this.hot.opacity=s.brightness;
        this.halo.opacity=.69*s.brightness;
        this.spill.opacity=.32*s.brightness;
    }
    update(dt){
        this.root.visible=this.sim.eye.distanceToSquared(this.rig.center)<225;
        if(!this.state.active)return;
        const s=this.state,prior=s.angle;
        if(s.step(dt)){
            this.sim.play('switch',this.rig.center,.78);
            this.sim.notify(s.closed?'已合闸 · 电流 '+s.current.toFixed(2)+' A · 每灯 '+s.power.toFixed(2)+' W':'已断开 · 电流 0.00 A');
        }
        this.paint();
        if(prior!==s.angle&&this.root.visible)this.sim.renderer.moved=true;
    }
}
