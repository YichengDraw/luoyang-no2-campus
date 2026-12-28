// Metres, seconds, millilitres. Origin at the drain. The two slopes below
// describe dorm.py's enamel cavity and the inset lab PP basin respectively.
const {PI,sqrt,abs,max,min,exp,sin,cos,hypot,cbrt}=Math;
const g=9.80665, speed=1.08, forward=.094,rate=98; // 5.88 L/min preset
const tau=2*PI, clip=x=>max(0,min(1,x));
export const slices=36;
// Inner PP walls in the common drain frame. The boundary plane sits at
// minus the droplet radius. Resolve overshoot in the remaining fraction of
// this step with a dissipative normal impulse, leaving tangential motion.
function wetWall(p,r,e){
    const left=-.135+r,right=.315-r,near=-.220+r,far=.140-r;
    let hit=false;
    if(p.x<left||p.x>right){
        const b=p.x<left?left:right;
        p.x=b+(b-p.x)*e;p.vx=(b===left?1:-1)*abs(p.vx)*e;hit=true;
    }
    if(p.y<near||p.y>far){
        const b=p.y<near?near:far;
        p.y=b+(b-p.y)*e;p.vy=(b===near?1:-1)*abs(p.vy)*e;hit=true;
    }
    return hit;
}
export function bowl(x,y){
    const s=max(abs(x)/.245,abs(y)/.170);
    if(s<.128)return 0;
    if(s<.805)return .005*(s-.128)/.677;
    if(s<.937)return .005+.024*(s-.805)/.132;
    if(s<1)return .029+.097*(s-.937)/.063;
    return .126+.023*clip((s-1)/.006);
}
export function labBowl(x,y){
    // Four sloping planes meet a 75 mm flat under the 72 mm drain trim.
    const a=x<0?.135:.315,b=y<0?.220:.140;
    const s=max(abs(x)/a,abs(y)/b);
    if(s<.92)return .0082*max(0,(abs(x)-.0375)/(.92*a-.0375),(abs(y)-.0375)/(.92*b-.0375));
    if(s<1)return .0082+.0095*(s-.92)/.08;
    return .0177+.243*clip((s-1)/.014);
}

// Kinematic thin film. Liquid enters with radial momentum from an impinging
// jet. Viscous resistance and gravity along the bed deflect it back toward
// the outlet. No volume leaves until a parcel actually reaches the strainer.
class Sheet {
    constructor(lab){
        this.floor=lab?labBowl:bowl;this.lab=lab;
        this.particles=[];this.mass=0;this.angle=0;this.drained=0;
        this.pulses=[];
        this.radius=lab?.023:.0186;
    }
    parcel(x,y,vx,vy,vol,gas){
        if(vol<=0)return;
        const q={x,y,vx,vy,vol,gas,age:0};
        if(this.lab)wetWall(q,.00025,.08);
        this.particles.push(q);this.mass+=vol;
    }
    pulse(x,y,energy){
        this.pulses.push({x,y,energy,age:0});
    }
    impact(x,y,volume,velocity,jet=1){
        if(volume<=0)return;
        const launch=(.383+.058*jet)*min(3.9,velocity);
        const n=volume>.088?5:volume>.008?3:1;
        // Interleave successive angular samples so the spreading front is
        // independent of frame rate and doesn't retain radial spokes.
        this.angle=(this.angle+2.39996323)%tau;
        for(let i=0;i<n;i++){
            const a=this.angle+i*tau/n,dx=cos(a),dy=sin(a);
            const v=launch*(.925+.114*cos(4.3*a+this.drained*.21));
            this.parcel(x+.0028*dx,y+.0028*dy,dx*v,dy*v,volume/n,jet*velocity*.32);
        }
    }
    step(dt){
        const points=this.particles,base=this.floor;
        const loss=1-exp(-dt*18.5);
        let k=0;
        for(const q of points){
            q.age+=dt;
            const x=q.x,y=q.y,r2=x*x+y*y;
            if(r2<this.radius*this.radius&&q.age>.012){
                this.drained+=q.vol;this.mass-=q.vol;
                continue;
            }
            const r=sqrt(r2+.00009);
            const sx=(base(x+.0004,y)-base(x-.0004,y))*1250;
            const sy=(base(x,y+.0004)-base(x,y-.0004))*1250;
            // A low-head sink term approximates the inward surface pressure
            // gradient outside the impingement region. Gravity acts along
            // the modelled floor profile. All constants are illustrative.
            const pull=(.808+.112*this.lab)*(1-exp(-q.age*18.7))/r;
            const downhill=g*dt/(1+sx*sx+sy*sy);
            q.vx-=loss*(q.vx+x*pull)+downhill*sx;
            q.vy-=loss*(q.vy+y*pull)+downhill*sy;
            q.x+=dt*q.vx;q.y+=dt*q.vy;
            if(this.lab)wetWall(q,.00025,.08);
            points[k++]=q;
        }
        points.length=k;
        if(!k)this.mass=0;
        for(const p of this.pulses)p.age+=dt;
        while(this.pulses[0]?.age>.243)this.pulses.shift();
    }
}
export class TapFlow{
    constructor(a,seed=151){
        const {spout:p,sink:b}=a;
        this.lab=!!a.lab;this.sheet=new Sheet(this.lab);
        this.x=p[0]-b[0];this.y=p[1]-b[1];this.z=p[2]-b[2];
        this.ux=this.lab?-.063:0;this.uy=this.lab?.014:-forward;
        this.elapsed=0;this.remainder=0;this.seed=seed>>>0;
        this.water=new Float64Array(slices+1);
        this.drops=[];this.stream=[];this.spray=0;this.plops=0;
        this.open=false;this.lever=0;this.closing=-1;this.tail=0;
        this.emitted=0;this.received=0;this.pendant=0;this.fragments=0;
        this.splashes=0;this.contacts=0;this.lastArrival=-1;
        let h=0,t=0;
        for(let j=0;j<8;j++){
            t=(sqrt(speed*speed+2*g*(this.z-h))-speed)/g;
            h=this.sheet.floor(this.x+this.ux*t,this.y+this.uy*t);
        }
        this.flight=t;this.tick=t/slices;
        for(let j=0;j<=slices;j++){
            const u=this.tick*j,v=speed+g*u;
            const radius=sqrt(rate*1e-6/(PI*hypot(v,this.ux,this.uy)));
            this.stream.push({x:this.x+this.ux*u,y:this.y+this.uy*u,z:this.z-speed*u-.5*g*u*u,radius,velocity:v});
        }
        this.hit=this.stream[slices];
    }
    random(){this.seed=(Math.imul(1664525,this.seed)+1013904223)>>>0;return this.seed/4294967296;}
    set(open){
        if(open===this.open)return;
        if(open&&this.pendant>0)this.detach(false);
        this.open=open;
        this.closing=(!open&&this.water[0]>.23)?0:-1;
        this.tail=0;
    }
    get film(){return this.sheet.mass;}
    get drained(){return this.sheet.drained;}
    get active(){return this.open||this.lever>0||this.film>0||this.drops.length>0||
        this.closing>=0||this.pendant>0||this.water.some(q=>q>0);}
    get inFlight(){
        let v=this.pendant;
        for(let j=0;j<slices;j++)v+=this.water[j]*rate*this.tick;
        for(const p of this.drops)v+=p.volume;
        return v;
    }
    drop(x,y,z,vx,vy,vz,volume,last=false,fragment=false){
        const r=cbrt(.75e-6*volume/PI);
        this.drops.push({x,y,z,vx,vy,vz,volume,r,last,fragment,age:0});
    }
    detach(last=true){
        const r=cbrt(this.pendant*.75e-6/PI);
        if(r>0)this.drop(this.x,this.y,this.z-r*1.43,.13*this.ux,.13*this.uy,-.042,this.pendant,last,!last);
        this.pendant=0;
    }
    drainNozzle(dt){
        if(this.closing<0)return;
        this.closing+=dt;
        const start=this.tail?.452:.206,stop=this.tail?.685:.33;
        const fraction=clip((this.closing-start)/(stop-start));
        // Residual water in the spout accumulates into a pendant cap at the
        // lip. The same mass is transferred to the falling bead on release.
        const vol=(this.tail?.084:.134)*fraction*(2-fraction);
        this.emitted+=vol-this.pendant;this.pendant=vol;
        if(this.closing>=stop){
            this.detach();if(++this.tail===2)this.closing=-1;
        }
    }
    sprayAt(q){
        const h=this.hit;
        this.spray+=this.tick*137*q;
        let volume=0;
        while(this.spray>=1){
            this.spray-=1;
            const r=.00034+.00132*this.random()**1.62;
            const a=tau*this.random(),v=(.097+.558*this.random())*sqrt(q);
            const vz=.093+.722*this.random()**1.48;
            const vol=4*PI*r**3*1e6/3;
            if(volume+vol>q*this.tick*rate*.38)continue;
            const ca=cos(a),sa=sin(a);
            this.drop(h.x+.004*ca,h.y+.004*sa,h.z+.0026,v*ca,v*sa,vz,vol);
            volume+=vol;this.splashes++;
        }
        return volume;
    }
    landing(dt){
        let n=0;
        for(const p of this.drops){
            p.age+=dt;
            p.x+=dt*p.vx;p.y+=dt*p.vy;p.z+=dt*(p.vz-.5*g*dt);p.vz-=g*dt;
            if(this.lab&&wetWall(p,p.r,.18))this.contacts++;
            const floor=this.sheet.floor(p.x,p.y);
            if(p.vz<0&&p.z<=floor+p.r*.66){
                if(p.last)this.plops++;
                if(p.last||p.fragment)this.received+=p.volume;
                this.sheet.pulse(p.x,p.y,min(1,sqrt(p.volume*.0025)*abs(p.vz)*25));
                this.sheet.impact(p.x,p.y,p.volume,-p.vz,p.last?.36:.17);
            }else this.drops[n++]=p;
        }
        this.drops.length=n;
    }

    breakup(){
        // A dwindling circular jet breaks up once capillary perturbations
        // grow to the local radius. Growth is scaled by sqrt(sigma/rho r^3).
        // The rising pressure front is supported by the fuller upstream jet.
        if(this.open&&this.lever<.99)return;
        const w=this.water;
        for(let j=2;j<slices;j++){
            const q=w[j];
            if(!q||q>.26)continue;
            const b=this.stream[j],r=b.radius*sqrt(q),age=j*this.tick;
            const growth=.343*age*sqrt(.072/(998.2*r*r*r));
            if(growth<4.65)continue;
            const volume=q*rate*this.tick;
            this.drop(b.x,b.y,b.z,this.ux,this.uy,-b.velocity,volume,false,true);
            w[j]=0;this.fragments++;
        }
    }
    _step(){
        const dt=this.tick,w=this.water;
        this.elapsed+=dt;
        this.sheet.step(dt);this.landing(dt);
        this.lever=clip(this.lever+dt*(this.open?1/.196:-1/.148));
        const target=this.lever*this.lever*(3-2*this.lever);
        let q=target+(w[0]-target)*exp(-dt/(this.open?.033:.023));
        if(abs(q-target)<.00045)q=target;
        // The valve changes the open area. Each travelling cell carries
        // the actual water released during that one interval of time.
        w.copyWithin(1,0,slices);w[0]=q;
        this.emitted+=q*dt*rate;
        this.drainNozzle(dt);this.breakup();
        const landing=w[slices],deposit=landing*dt*rate;
        if(deposit>0){
            const h=this.hit;
            this.received+=deposit;
            const splash=this.sprayAt(landing);
            this.sheet.impact(h.x,h.y,deposit-splash,h.velocity,landing);
            if(this.lastArrival<0||this.elapsed-this.lastArrival>.039){
                this.sheet.pulse(h.x,h.y,landing);this.lastArrival=this.elapsed;
            }
        }
    }
    update(seconds){
        if(!this.active||!(seconds>0))return;
        this.remainder+=seconds;
        while(this.remainder+1e-12>=this.tick){
            this.remainder-=this.tick;this._step();
            if(!this.open&&!this.active){this.remainder=0;break;}
        }
    }
}
